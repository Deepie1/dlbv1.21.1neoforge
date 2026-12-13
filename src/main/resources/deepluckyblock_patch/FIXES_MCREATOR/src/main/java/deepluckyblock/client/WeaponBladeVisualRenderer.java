package deepluckyblock.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import deepluckyblock.enchantments.DeepElement;
import deepluckyblock.enchantments.WeaponVisualEffectId;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderStateShard;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * T343-VOXEL-BLADE-3D : Rendu sur l'arme tenue en main (1re personne, 3e personne, au sol, cadre)
 * 100 % en <b>vrais mini-pixels 3D cubiques</b> alignés sur la grille de texels 16x16 du modèle :
 * <ul>
 *   <li>Extrait les quads extrudés depuis {@code model.getQuads(null, null, ...)} ({@code unculledFaces})
 *       afin de détecter exactement le contour pixelisé réel de n'importe quelle épée, hache, masse,
 *       faux ({@link HoeItem}), arc ou arbalète.</li>
 *   <li>Gère nativement les coordonnées 3D exactes du {@code TridentModel} tenu en main (3 pointes + hampe).</li>
 *   <li>Chaque texel actif du tranchant et chaque goutte de sang, flammèche, cristal de givre, éclair
 *       ou étoile critique est rendu sous forme de mini-cube 3D à 6 faces ombrées, parfaitement lisible
 *       de profil en 1re personne comme de face en 3e personne (icônes GUI exclues).</li>
 * </ul>
 */
public final class WeaponBladeVisualRenderer {

    private record VoxelNode(float x, float y, float z, float nx, float ny, float progress) {}

    private static final Map<BakedModel, List<VoxelNode>> MODEL_VOXEL_CACHE =
            Collections.synchronizedMap(new WeakHashMap<>());

    private static List<VoxelNode> trident3dNodes;
    private static RenderType bladeAdditiveType;
    private static RenderType bladeTranslucentType;

    private static boolean renderingOverlay = false;

    private WeaponBladeVisualRenderer() {}

    public static RenderType getBladeAdditiveRenderType() {
        if (bladeAdditiveType == null) {
            RenderType.CompositeState state = RenderType.CompositeState.builder()
                    .setShaderState(RenderStateShard.RENDERTYPE_LIGHTNING_SHADER)
                    .setTransparencyState(RenderStateShard.LIGHTNING_TRANSPARENCY)
                    .setCullState(RenderStateShard.NO_CULL)
                    .setDepthTestState(RenderStateShard.LEQUAL_DEPTH_TEST)
                    .setWriteMaskState(RenderStateShard.COLOR_WRITE)
                    .createCompositeState(false);
            bladeAdditiveType = RenderType.create(
                    "dlb_blade_voxel_add",
                    DefaultVertexFormat.POSITION_COLOR,
                    VertexFormat.Mode.QUADS,
                    4096,
                    false,
                    false,
                    state);
        }
        return bladeAdditiveType;
    }

    public static RenderType getBladeTranslucentRenderType() {
        if (bladeTranslucentType == null) {
            RenderType.CompositeState state = RenderType.CompositeState.builder()
                    .setShaderState(RenderStateShard.RENDERTYPE_LIGHTNING_SHADER)
                    .setTransparencyState(RenderStateShard.TRANSLUCENT_TRANSPARENCY)
                    .setCullState(RenderStateShard.NO_CULL)
                    .setDepthTestState(RenderStateShard.LEQUAL_DEPTH_TEST)
                    .setWriteMaskState(RenderStateShard.COLOR_WRITE)
                    .createCompositeState(false);
            bladeTranslucentType = RenderType.create(
                    "dlb_blade_voxel_alpha",
                    DefaultVertexFormat.POSITION_COLOR,
                    VertexFormat.Mode.QUADS,
                    4096,
                    false,
                    true,
                    state);
        }
        return bladeTranslucentType;
    }

    public static void renderWeaponOverlays(ItemStack stack, ItemDisplayContext displayContext,
                                            boolean leftHand, PoseStack poseStack,
                                            MultiBufferSource bufferSource, int packedLight,
                                            BakedModel model) {
        if (renderingOverlay || stack == null || stack.isEmpty()) return;
        // Icônes d'inventaire (GUI) laissées propres comme demandé
        if (displayContext == ItemDisplayContext.GUI) return;

        List<WeaponVisualEffectId.ResolvedLayer> layers = WeaponVisualEffectId.resolveLayers(stack, 2);
        // T396-ANIM-AURA : l'épée de démonstration n'a AUCUN enchantement — elle ne porte
        // que son nom de famille en NBT. Les deux filtres qui suivaient la rejetaient donc
        // coup sur coup : pas de couche résolue, puis pas d'aura de butin. Une lame qui
        // existe pour MONTRER une famille se retrouvait être la seule à n'en rien montrer
        // tant qu'on ne frappait pas. On lui fabrique sa couche à partir de sa famille.
        boolean animSword = false;
        if (layers.isEmpty()) {
            WeaponVisualEffectId animFx = animationAuraEffect(stack);
            if (animFx != null) {
                layers = java.util.List.of(new WeaponVisualEffectId.ResolvedLayer(animFx, 6));
                animSword = true;
            }
        }
        // T561 — SECONDE MOITIE DE LA REGRESSION DES CUBES.
        //
        // Le test ci-dessus SORTAIT de la methode des qu'aucune couche n'etait resolue. Or,
        // depuis T445, une arme de melee sans competence accordee ne resout AUCUNE couche —
        // meme quand elle porte un enchantement du Vide ou du Chaos. Une epee « warp » ou
        // « chaos_entropy » tombee du butin n'avait donc pas seulement perdu ses cubes : elle
        // n'entrait jamais dans le rendu. Les cubes sont un ornement d'ELEMENT, ils ne
        // peuvent pas dependre de la presence d'une animation de lame.
        final boolean voidCubes = montreElement(stack, layers, DeepElement.VOID);
        final boolean chaosCubes = montreElement(stack, layers, DeepElement.CHAOS);
        if (layers.isEmpty() && !voidCubes && !chaosCubes) return;
        // T378-NO-JITTER : la lame suit la main, et ses noeuds avancent le long du fil. Ses
        // pixels se deplacent donc en permanence dans le repere ou emitVoxelCube tire ses
        // variations. Cette classe module deja sa propre variance par l'INDICE du noeud
        // (pixelVariance) — la bonne methode ; le gel supprime celle, parasite, qui venait
        // de la position.
        boolean previousFrozen = WeaponWorldVfxManager.beginFrozenDetail();
        try {

            boolean custom3dTrident = stack.is(Items.TRIDENT)
                    && displayContext != ItemDisplayContext.GROUND
                    && displayContext != ItemDisplayContext.FIXED;

            List<VoxelNode> nodes = custom3dTrident
                    ? getTrident3dVoxelNodes()
                    : getOrBuildModelVoxelNodes(stack, model);
            if (nodes.isEmpty()) return;

            // T349-IDLE-FILTER : les « pixels lumineux constants » collés sur l'item tenu sont supprimés.
            // Seuls les éclats d'ACTION (alpha élevé : reflet qui parcourt la lame, charge d'arc, goutte qui
            // tombe...) restent visibles. Hors action, on ne garde donc que les accents animés.
            boolean armActive = isHeldWeaponActive();
            // T409-AURA-MINORITE — LA DECISION PRISE AU LOOT COMMANDE TOUT.
            //
            // Le tirage 15 % melee / 40 % distance est fait UNE FOIS a la creation de l'item
            // (DeepNbt.markLuckyBlockOrigin) et conserve en NBT : une arme a l'aura, ou ne
            // l'a pas, et cela ne change jamais.
            //
            // Ce test laissait passer TOUTE arme des que le bras bougeait : il suffisait de
            // frapper pour que chaque item lote se couvre de pixels, aura comprise, puisque
            // alphaFloor retombe a 0 pendant l'action. Comme on frappe en permanence, le
            // tirage ne servait plus a rien et la totalite du butin paraissait dotee.
            // L'intention etait « des eclats d'action pour tous, l'aura permanente pour
            // quelques-uns » ; la regle demandee est plus simple et plus lisible : une
            // MINORITE d'armes est animee, les autres restent nues en toutes circonstances.
            //
            // armActive ne decide donc plus de l'affichage, seulement de sa densite (plancher
            // d'alpha) sur les armes qui ont effectivement gagne l'aura.
            // T418-CUBES-CHARGES : les cubes du Vide et du Chaos ne repondent plus a l'aura,
            // mais a la COMPETENCE. Ils s'allument quand l'arme porte une competence de cet
            // element ET qu'elle est PRETE ; ils s'eteignent pendant la recharge. C'est le
            // meme signal que le halo, lu par la meme methode, donc les deux ne peuvent pas
            // se contredire.
            long skillNow = 0L;
            var mcLevel = Minecraft.getInstance().level;
            if (mcLevel != null) skillNow = mcLevel.getGameTime();

            // T561 — LA REGRESSION DES CUBES.
            //
            // Le defaut signale : « sur les armes qui ont des skills chaos tu as retire les
            // petits cubes uniques qui flottaient autour de l'arme », idem pour le Vide, et
            // idem pour la demo /anim chaos et /anim void.
            //
            // Cause exacte. T418 avait remplace « l'arme porte un effet du Vide / du Chaos »
            // par « l'arme porte une COMPETENCE de cet element, et elle est PRETE », lu par
            // WeaponSkill.hasChargedSkillOfElement. Or cette methode interroge allOn(), qui,
            // depuis T425/T445, ne rend plus que la competence ACCORDEE (marque
            // dlbSkillGranted). Deux consequences, toutes deux visibles a l'ecran :
            //   1. une arme du Vide ou du Chaos SANS competence accordee n'a plus aucun cube,
            //      alors que c'est precisement ces armes-la qui en portaient ;
            //   2. l'epee de demonstration /anim chaos ou /anim void n'a AUCUN enchantement —
            //      elle ne peut donc jamais satisfaire le test, et sort nue.
            // Et meme sur une arme a competence, les cubes s'eteignaient pendant toute la
            // recharge, soit 30 a 90 s : l'effet paraissait supprime, pas mis en veille.
            //
            // La regle retablie : les cubes appartiennent a l'ELEMENT QUE L'ARME MONTRE, pas
            // a l'etat d'une recharge. La competence chargee garde son mot a dire, mais en
            // DENSITE (elle passe de pleine a reduite pendant la recharge), jamais en
            // tout-ou-rien : un signal qui s'eteint une minute et demie n'est pas un signal,
            // c'est une disparition. Voir cubeChargeFactor().
            final float voidDensity =
                    cubeChargeFactor(stack, DeepElement.VOID, layers, skillNow);
            final float chaosDensity =
                    cubeChargeFactor(stack, DeepElement.CHAOS, layers, skillNow);

            // L'aura decide des PIXELS DE LAME (regle de minorite posee au loot, T409) ; la
            // famille elementaire de l'arme decide des CUBES. Une arme sans aura mais du Vide
            // garde donc sa lame nue et sort quand meme ses cubes.
            // T470 — UNE COMPETENCE ACCORDEE N'EST PLUS CENSUREE PAR LE TIRAGE D'AURA.
            //
            // Le defaut signale : « les skills crees via nos animations, je ne les retrouve
            // pas, peu importe le luck ». Cause exacte : deux tirages INDEPENDANTS devaient
            // tomber ensemble pour qu'une animation de competence soit visible — celui de la
            // competence (5 % au butin) et celui de l'aura (15 % en melee, pose par
            // DeepNbt.markLuckyBlockOrigin). Les calques ne sont rendus que si bladePixels
            // est vrai : une arme qui avait gagne sa competence mais pas l'aura restait nue.
            // Le produit donnait 0,75 % d'armes de melee animees, soit moins d'une arme
            // attendue sur trois cents blocs casses. L'animation n'etait pas absente, elle
            // etait inatteignable.
            //
            // Depuis T445, les calques d'une arme de MELEE ne peuvent venir que de la
            // competence accordee (calquesDeCompetenceAccordee) : s'il y en a, c'est qu'un
            // tirage a 5 % a eu lieu, et ce tirage se suffit a lui-meme. L'aura garde son
            // role de minorite decorative (T409) sur les armes SANS competence.
            boolean skillPixels = deepluckyblock.enchantments.WeaponSkill.grantedPath(stack) != null
                    && deepluckyblock.enchantments.WeaponSkill.retainedOn(stack) != null;
            boolean bladePixels = animSword || deepluckyblock.util.DeepNbt.hasLuckyWeaponAura(stack)
                    || skillPixels;
            if (!bladePixels && voidDensity <= 0.0f && chaosDensity <= 0.0f) return;
            WeaponWorldVfxManager.setAlphaFloor(armActive ? 0 : 172);
            WeaponWorldVfxManager.beginFrame(WeaponWorldVfxManager.smoothTimeSeconds());

            renderingOverlay = true;
            try {
                float time = WeaponWorldVfxManager.smoothTimeSeconds();
                Matrix4f mat = poseStack.last().pose();
                Vector3f tmp = new Vector3f();

                for (int i = 0; bladePixels && i < layers.size(); i++) {
                    WeaponVisualEffectId.ResolvedLayer layer = layers.get(i);
                    WeaponVisualEffectId fx = layer.effect();
                    VertexConsumer vc = bufferSource.getBuffer(
                            fx.additive && fx.element() != DeepElement.WATER
                                    ? getBladeAdditiveRenderType()
                                    : getBladeTranslucentRenderType());

                    float alphaMul = (i == 0) ? 1.0f : 0.78f;
                    if (fx.element() == DeepElement.WATER) alphaMul *= 0.68f;
                    renderBladeVoxelEffect(vc, mat, tmp, stack, nodes, custom3dTrident,
                            fx, layer.level(), time + i * 1.35f, alphaMul);
                }

                // T392 : LES CUBES D'ABYSSE DE L'ARME DU VIDE. Dessinés APRÈS toutes les
                // couches voxel, et pas entre deux : entrelacer deux RenderType non
                // « fixed » sur la même BufferSource remonte en « Not building! ».
                if (voidDensity > 0.0f) {
                    renderVoidPortalCubes(bufferSource, mat, tmp, nodes, time, voidDensity);
                }

                // T401 : LES PIXELS 3D QUI GRAVITENT AUTOUR DE L'ARME DU CHAOS. Même
                // précaution que ci-dessus — après toutes les couches voxel, jamais entre
                // deux — et pour la même raison.
                if (chaosDensity > 0.0f) {
                    renderChaosPixelOrbit(bufferSource, mat, nodes, time, chaosDensity);
                }
            } catch (Throwable ignored) {
                // Tolérance totale avec ImmediatelyFast / Sodium / Iris
            } finally {
                WeaponWorldVfxManager.setAlphaFloor(0);
                renderingOverlay = false;
            }
        } finally {
            WeaponWorldVfxManager.endFrozenDetail(previousFrozen);
        }
    }

    /** Densité plancher des cubes pendant la recharge d'une compétence de leur élément. */
    private static final float CUBE_DENSITE_RECHARGE = 0.55f;

    /**
     * T561 — CETTE ARME MONTRE-T-ELLE CET ELEMENT ?
     *
     * <p>Trois sources, dans cet ordre, et la premiere qui repond oui suffit :</p>
     * <ol>
     *   <li>la couche d'animation resolue — c'est le cas normal d'une arme animee ;</li>
     *   <li>la famille {@code DlbAnimFamily} de l'epee {@code /anim <famille>}, qui n'a
     *       aucun enchantement ;</li>
     *   <li>les enchantements REELLEMENT portes, traduits par la table d'alias. C'est la
     *       regle de T392 — « toute arme portant un effet du Vide » — qui avait disparu
     *       quand T445 a reserve les couches aux seules competences accordees.</li>
     * </ol>
     *
     * <p>Le troisieme point est un ornement, pas un pouvoir : n'importe quelle arme qui
     * porte un enchantement du Vide ou du Chaos retrouve ses cubes, qu'elle ait ou non
     * gagne une competence au tirage a 5 %.</p>
     */
    private static boolean montreElement(ItemStack stack, DeepElement element,
                                         List<WeaponVisualEffectId.ResolvedLayer> layers) {
        if (element == null) return false;
        if (layers != null) {
            for (WeaponVisualEffectId.ResolvedLayer l : layers) {
                if (l != null && l.effect() != null && l.effect().element() == element) return true;
            }
        }
        // La famille NBT porte EXACTEMENT le nom d'une constante de DeepElement
        // (fire / void / chaos / wood...), renommee par AnimFamily. On la convertit donc
        // directement : passer par fromEnchantPath ferait dependre la reponse des mots-cles
        // de l'heuristique de glint (« shadow » y tombe aussi par isCursePath).
        String famille = familyOf(stack);
        if (famille != null && elementDeFamille(famille) == element) return true;
        try {
            for (net.minecraft.world.item.enchantment.Enchantment tenu
                    : deepluckyblock.util.DeepEnchant.map(stack).keySet()) {
                net.minecraft.resources.ResourceLocation loc =
                        deepluckyblock.util.DeepEnchant.getKeySafe(tenu);
                // T561 : uniquement les enchantements du MOD. La table d'alias reconnait
                // 24 enchantements vanilla (loyalty, infinity...) ; leur rouvrir les cubes
                // rejouerait exactement le defaut corrige en T445 — un arc qui « fait du
                // Vide » parce qu'il porte Fidelite.
                if (loc == null || !"deep_lucky_block".equals(loc.getNamespace())) continue;
                WeaponVisualEffectId fx = WeaponVisualEffectId.forEnchantmentLocation(loc);
                if (fx != null && fx.element() == element) return true;
            }
        } catch (Throwable ignored) {
            // Pile sans enchantements lisibles : pas de cubes, jamais d'exception en rendu.
        }
        return false;
    }

    /** Traduit une famille canonique d'{@code AnimFamily} en element, ou {@code null}. */
    private static DeepElement elementDeFamille(String famille) {
        if (famille == null) return null;
        try {
            return DeepElement.valueOf(famille.toUpperCase(java.util.Locale.ROOT));
        } catch (IllegalArgumentException ignored) {
            return DeepElement.fromEnchantPath(famille);
        }
    }

    /**
     * T561 — COMBIEN DE CUBES, ET POURQUOI.
     *
     * <p><b>Ce que faisait le test precedent.</b> {@code hasChargedSkillOfElement} repondait
     * oui/non, et « oui » exigeait une competence <i>accordee</i> par le tirage a 5 % et
     * actuellement <i>prete</i>. Une arme du Vide ou du Chaos sans competence accordee —
     * c'est-a-dire l'immense majorite de celles qui portent ces elements — n'obtenait donc
     * aucun cube. L'epee de demonstration {@code /anim chaos} et {@code /anim void} n'a
     * aucun enchantement : elle ne pouvait jamais satisfaire le test, et sortait nue.</p>
     *
     * <p><b>Ce qui decide maintenant.</b> L'element que l'arme MONTRE, c'est-a-dire celui de
     * sa couche d'animation resolue (ou celui de sa famille {@code DlbAnimFamily} pour l'epee
     * de demonstration). Il n'y a plus besoin d'enchantement ni de marque : un cube flottant
     * est un ornement d'element, pas un temoin de competence.</p>
     *
     * <p><b>Ce que la recharge fait encore.</b> Elle module la densite — pleine quand une
     * competence de cet element est chargee, reduite pendant la recharge. Un facteur, jamais
     * un interrupteur : un signal qui s'eteint une minute et demie n'est pas mis en veille,
     * il est supprime.</p>
     *
     * @return 0 si l'arme ne porte pas cet element, sinon une densite dans
     *         [{@value #CUBE_DENSITE_RECHARGE}, 1.0]
     */
    private static float cubeChargeFactor(ItemStack stack, DeepElement element,
                                          List<WeaponVisualEffectId.ResolvedLayer> layers,
                                          long gameTime) {
        if (!montreElement(stack, layers, element)) return 0.0f;

        // L'arme porte-t-elle une COMPETENCE de cet element ? Si non, il n'y a pas de
        // recharge a signaler : les cubes sont a pleine densite.
        boolean aCompetence = false;
        for (deepluckyblock.enchantments.WeaponSkill.Found f
                : deepluckyblock.enchantments.WeaponSkill.scan(stack)) {
            if (f.entry() != null && f.entry().element() == element) {
                aCompetence = true;
                break;
            }
        }
        if (!aCompetence) return 1.0f;
        return deepluckyblock.enchantments.WeaponSkill.isCharged(stack, gameTime)
                ? 1.0f : CUBE_DENSITE_RECHARGE;
    }

    /** Famille {@code DlbAnimFamily} de l'epee de demonstration, ou {@code null}. */
    private static String familyOf(ItemStack stack) {
        try {
            var tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag == null) return null;
            String family = deepluckyblock.util.AnimFamily.canonical(tag.getString("DlbAnimFamily"));
            return (family == null || family.isEmpty()) ? null : family;
        } catch (Throwable ignored) {
            return null;
        }
    }

    /**
     * T392 — LES CUBES D'ABYSSE SUR L'ARME DU VIDE.
     *
     * <p>Le glint rose de la famille dit « cette arme est du Vide ». Il ne dit pas de quoi
     * le Vide est fait. Ces quatorze cubes le disent : ce sont les mêmes que ceux des
     * signatures, remplis par le même core shader {@code void_portal}, et on y voit les
     * quinze couches d'étoiles défiler. L'arme a littéralement des morceaux d'abysse
     * accrochés à elle.</p>
     *
     * <p><b>Pourquoi ça marche dans le repère de l'item.</b> Le shader du portail calcule
     * ses coordonnées de texture à partir de la position À L'ÉCRAN du fragment, pas d'un UV
     * de sommet ni d'une projection de face. Il est donc indifférent au repère dans lequel
     * on l'appelle : le même appel sert pour une fenêtre à trente blocs et pour un cube de
     * quatre centimètres collé à une lame.</p>
     *
     * <p><b>Le mouvement.</b> Chaque cube est ancré à un nœud du tranchant, pris en
     * sautant dans la liste selon l'angle d'or pour qu'ils se répartissent sur toute la
     * lame plutôt que de s'agglutiner. Autour de son ancre il décrit une petite lissajous
     * de période irrationnelle (0,61 contre 0,83) : la figure ne se referme jamais, donc
     * l'œil ne voit pas de boucle. L'écart reste entre 4 et 11 centièmes d'unité de
     * modèle — « collé ou presque », comme demandé, jamais un nuage détaché.</p>
     */
    /**
     * Effet représentatif d'une épée {@code /anim <famille>}, ou {@code null} si la pile
     * n'en est pas une.
     *
     * <p>On prend la PREMIÈRE signature de la famille et pas un tirage : l'aura au repos
     * doit être stable d'une image à l'autre. Le tirage, lui, reste au moment du coup —
     * c'est là qu'il a un sens.</p>
     */
    private static WeaponVisualEffectId animationAuraEffect(ItemStack stack) {
        try {
            var tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag == null) return null;
            String family = deepluckyblock.util.AnimFamily.canonical(tag.getString("DlbAnimFamily"));
            if (family == null || family.isEmpty()) return null;
            return WeaponWorldVfxManager.animationAuraEffect(family);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static void renderVoidPortalCubes(MultiBufferSource bufferSource, Matrix4f mat,
                                              Vector3f tmp, List<VoxelNode> nodes, float time,
                                              float density) {
        int count = nodes.size();
        if (count <= 0) return;
        VertexConsumer vc;
        try {
            vc = bufferSource.getBuffer(ModRenderTypes.voidPortal());
        } catch (Throwable ignored) {
            return;   // shader pas encore chargé, ou pile de rendu exotique
        }
        if (vc == null) return;

        // T561 : la densite remplace l'interrupteur. Quatorze cubes quand la competence de
        // l'element est prete, huit pendant sa recharge — jamais zero, sinon l'arme du Vide
        // redevient une arme ordinaire une minute et demie sur trois.
        final int cubes = Math.max(4, Math.round(14 * density));
        // La taille suit la densite : moins de cubes, mais un peu plus discrets, pour que la
        // recharge se lise comme un ralentissement et non comme une panne.
        final float sizeMul = 0.78f + 0.22f * density;
        for (int i = 0; i < cubes; i++) {
            // L'ancre : un nœud sur la lame, choisi par pas d'angle d'or dans la liste.
            VoxelNode anchor = nodes.get((int) ((long) i * 0.61803399 * count) % count);
            float phase = i * 2.39996f;
            float swim = time * 0.55f + phase;
            // Deux pulsations incommensurables : la trajectoire ne se referme jamais.
            float spread = 0.055f + 0.052f * (0.5f + 0.5f * Mth.sin(time * 0.37f + phase));
            float ox = Mth.cos(swim * 0.61f) * spread;
            float oy = Mth.sin(swim * 0.83f) * spread * 0.72f;
            float oz = Mth.sin(swim * 0.61f + 1.1f) * spread;
            // La taille respire, mais jamais jusqu'à disparaître : un cube qui clignote
            // ressemble à un défaut de rendu, pas à un effet.
            float half = (0.0165f + 0.0075f * (0.5f + 0.5f * Mth.sin(time * 1.9f + phase * 1.7f)))
                    * sizeMul;
            VoidPortalFx.cube(vc, mat, tmp,
                    anchor.x() + ox, anchor.y() + oy, anchor.z() + oz,
                    half, swim * 0.9f);
        }
    }

    /**
     * T401 — LES PIXELS 3D QUI GRAVITENT AUTOUR DE L'ARME DU CHAOS.
     *
     * <p>Ce sont exactement les cubes des signatures : le même core shader
     * {@code void_pixel}, le même octet vert empaqueté, les mêmes arêtes multicolores. Pas
     * une imitation peinte à la main sur l'item — le procédé est le même, donc le repos et
     * le coup se ressemblent, ce qui est tout l'intérêt d'avoir une technique maison.</p>
     *
     * <p><b>Pourquoi ça peut se dessiner ici.</b> Les Pixels 3D du monde passent par une
     * file vidée pendant la passe de niveau, où la matrice de la main n'existe plus. Ceux-ci
     * court-circuitent la file par {@link VoidPixelManager#emitCubeInto} et s'écrivent dans
     * la matrice de l'item. Le shader n'y voit rien : il ne lit que la position du fragment
     * sur sa face et les quatre octets de couleur, jamais une coordonnée monde.</p>
     *
     * <p><b>Sept trajectoires, toutes fermées, toutes différentes.</b> La demande était
     * « des mouvements uniques et en boucle », et les deux moitiés comptent. Les cubes
     * d'abysse du Vide, juste au-dessus, font le contraire par construction : deux périodes
     * incommensurables, une figure qui ne se referme jamais. Ici chaque cube parcourt une
     * courbe fermée — anneau, méridien, huit, trèfle, ellipse rétrograde — et toutes les
     * fréquences sont des multiples ENTIERS d'un même tour. La constellation entière se
     * répète donc exactement toutes les {@value #CHAOS_ORBIT_SECONDS} secondes, au pixel
     * près, et aucune trajectoire ne ressemble à sa voisine.</p>
     *
     * <p>Le rayon est lu sur les nœuds de l'item et non fixé en dur : une dague et une
     * grande épée doivent avoir le même halo RELATIF, pas la même distance absolue.</p>
     */
    private static final float CHAOS_ORBIT_SECONDS = 8.0f;

    private static void renderChaosPixelOrbit(MultiBufferSource bufferSource, Matrix4f mat,
                                              List<VoxelNode> nodes, float time, float density) {
        int count = nodes.size();
        if (count <= 0) return;
        VertexConsumer vc;
        try {
            vc = bufferSource.getBuffer(ModRenderTypes.voidPixel());
        } catch (Throwable ignored) {
            return;   // shader pas encore chargé, ou pile de rendu exotique
        }
        if (vc == null) return;

        // Le centre et l'envergure de l'item, mesurés sur ses propres nœuds.
        float sx = 0.0f, sy = 0.0f, sz = 0.0f;
        for (VoxelNode n : nodes) { sx += n.x(); sy += n.y(); sz += n.z(); }
        final float cx = sx / count, cy = sy / count, cz = sz / count;
        float spread = 0.0f;
        for (VoxelNode n : nodes) {
            float dx = n.x() - cx, dy = n.y() - cy;
            spread = Math.max(spread, dx * dx + dy * dy);
        }
        // Le plancher évite qu'un item minuscule (ou une liste de nœuds dégénérée) colle
        // les sept cubes les uns sur les autres au centre géométrique.
        final float reach = Math.max(0.24f, (float) Math.sqrt(spread) * 1.18f);

        final float tau = (float) (Math.PI * 2.0);
        // UN tour, et tout le reste en est un multiple entier : c'est ce qui ferme la boucle.
        final float turn = time * (tau / CHAOS_ORBIT_SECONDS);
        // T561 : sept trajectoires quand la competence du Chaos est prete, quatre pendant la
        // recharge. La geometrie ne change pas — seules les courbes non tirees s'effacent —
        // pour que l'arme reste lisible d'une image a l'autre.
        final int orbiters = Math.max(3, Math.round(7 * density));

        for (int i = 0; i < orbiters; i++) {
            float a = turn + i * (tau / orbiters);
            float ca = Mth.cos(a), sa = Mth.sin(a);
            float c2 = Mth.cos(a * 2.0f), s2 = Mth.sin(a * 2.0f);
            float ox, oy, oz;
            switch (i) {
                // 0 — l'anneau équatorial : le tour de taille de la lame, vu à plat.
                case 0 -> { ox = ca * reach; oy = s2 * reach * 0.06f; oz = sa * reach * 0.55f; }
                // 1 — le méridien : le même anneau basculé d'un quart de tour.
                case 1 -> { ox = ca * reach * 0.72f; oy = sa * reach; oz = 0.0f; }
                // 2 — le huit : un seul lobe de chaque côté, la vitesse change de signe au centre.
                case 2 -> { ox = ca * reach; oy = s2 * reach * 0.42f; oz = sa * reach * 0.30f; }
                // 3 — le trèfle : trois pétales, parce qu'un rayon qui respire se distingue
                //     immédiatement d'un rayon constant même du coin de l'œil.
                case 3 -> {
                    float r = reach * (0.76f + 0.28f * Mth.cos(a * 3.0f));
                    ox = ca * r; oy = sa * r * 0.78f; oz = c2 * reach * 0.22f;
                }
                // 4 — l'ellipse rétrograde : elle tourne À CONTRE-SENS des six autres.
                case 4 -> { ox = ca * reach * 0.90f; oy = -sa * reach * 0.34f - ca * reach * 0.26f;
                            oz = -sa * reach * 0.46f; }
                // 5 — la montée le long du fil : haute et étroite, elle suit la lame.
                case 5 -> { ox = ca * reach * 0.28f; oy = sa * reach * 1.06f; oz = c2 * reach * 0.26f; }
                // 6 — la grande orbite lente et presque couchée, la plus éloignée.
                default -> { ox = sa * reach * 1.12f; oy = c2 * reach * 0.19f; oz = ca * reach * 0.70f; }
            }

            // La taille respire sur le même tour : jamais jusqu'à disparaître, sinon ça
            // ressemble à un défaut de rendu plutôt qu'à un effet.
            float half = 0.0225f + 0.0062f * Mth.sin(a * 2.0f + i * 1.7f);
            // Corps sombre, arête vive : c'est l'arête qui porte la couleur, et un corps
            // clair la mangerait. Six et onze sur trente-deux crans.
            int gray = (i % 3 == 0) ? 11 : 6;
            // RAINBOW et SPECTRUM sont les deux modes franchement multicolores du jeu de
            // huit ; alterner les deux empêche les sept cubes de défiler à l'unisson.
            int mode = (i % 2 == 0) ? VoidPixelManager.MODE_RAINBOW : VoidPixelManager.MODE_SPECTRUM;
            // La roue de teintes avance lentement en plus de l'orbite : au repos, l'arme
            // change de couleur même quand on ne la bouge pas.
            float phase = (i / (float) orbiters + time * 0.055f) % 1.0f;

            VoidPixelManager.emitCubeInto(vc, mat,
                    cx + ox, cy + oy, cz + oz, half, a * 0.5f,
                    mode, gray, 0.0f, phase, 0.88f);
        }
    }

    /**
     * T349-IDLE-FILTER : vrai quand l'arme est réellement « en action » (coup en cours, arc tendu,
     * arbalète chargée, trident lancé). Dans ce cas seulement, l'épaisse couche de pixels du tranchant
     * est autorisée : sinon on se contente du reflet animé.
     */
    private static boolean isHeldWeaponActive() {
        var mc = Minecraft.getInstance();
        var player = mc.player;
        if (player == null) return false;
        if (player.swinging || player.attackAnim > 0.02f) return true;
        if (player.isUsingItem()) return true;
        return player.getTicksUsingItem() > 0;
    }

    private static void renderBladeVoxelEffect(VertexConsumer vc, Matrix4f mat, Vector3f tmp,
                                               ItemStack stack, List<VoxelNode> nodes, boolean is3dTrident,
                                               WeaponVisualEffectId fx, int level, float time, float layerMul) {
        int count = nodes.size();
        // T350-SMOOTH-COLOR : couleurs de famille élémentaire lissées dans le temps (dégradé
        // progressif, jamais de changement brutal d'un coup à l'autre).
        int pRgb = WeaponWorldVfxManager.smoothBladeColor(fx);
        int sRgb = WeaponWorldVfxManager.smoothBladeColor2(fx);
        int highlightRgb = WeaponWorldVfxManager.smoothColor(2000 + fx.id, fx.highlightRgb);

        // T431-FUSION-RETIREE : la lame porte la couleur de SON animation, point.
        //
        // Ce bloc demandait la liste des familles de l'arme et, des qu'il y en avait plus
        // d'une, remplacait les trois couleurs par le degrade aller-retour qui alternait
        // entre elles. C'etait la fusion d'elements vue sur l'objet tenu en main.
        DeepElement activeElement = fx.element();
        final boolean chaosContour = activeElement == DeepElement.CHAOS;
        // Le corps reste sombre; seuls le pourtour et les micro-accents de Chaos sont spectraux.
        final int white = chaosContour ? DeepElement.chaosEdge(time, 0.67f) : highlightRgb;
        float lvlBoost = 1.0f + Math.min(4, Math.max(0, level - 1)) * 0.08f;

        // Demi-épaisseur Z chevauchant les deux faces de la lame 2D (0.46875..0.53125 -> 0.461..0.539)
        // T358-PIXEL-GRID-HALF : la GRILLE des pixels animés est divisée par 2 sur les armes
        // (0.03125 -> 0.015625, soit des cubes deux fois plus fins), la densité de texels est
        // doublée plus bas pour que la lame reste couverte. L'épaisseur Z est conservée pour
        // que les mini-cubes continuent de chevaucher les DEUX faces de la lame 2D.
        float hz = is3dTrident ? 0.024f : 0.039f;
        float hxy = is3dTrident ? 0.011f : 0.015625f; // 1/64 de largeur : un demi mini-pixel d'origine

        // Détection tir à l'arc tendu ou arbalète chargée -> concentration de pixels 3D sur la pointe !
        float rangedCharge = computeRangedCharge(stack);

        // T358-PIXEL-MIX : couche MÉLANGÉE de pixels encore plus petits, à taille aléatoire
        // (nano 0.16 -> petit 0.90 de la grille), par-dessus les pixels réguliers : la lame
        // fourmille de grains fins au lieu d'une grille uniforme. Taille tirée par un hash
        // stable : aucun scintillement d'une frame à l'autre.
        emitBladeMicroPixels(vc, mat, tmp, nodes, hxy, hz, pRgb, sRgb, white, time, layerMul, chaosContour);

        switch (fx) {
            case RAZOR_GLEAM -> {
                // #01 Éclat d'affûtage pixel-art parcourant chaque texel du tranchant + étoile 3D en pointe
                float head = (time * 1.45f) % 1.35f;
                for (int i = 0; i < count; i++) {
                    VoxelNode n = nodes.get(i);
                    float d = Math.abs(n.progress - head);
                    float shine = Math.max(0.0f, 1.0f - d * 5.2f);
                    int a = Math.round((75.0f + 175.0f * shine * shine) * layerMul);
                    int rgb = shine > 0.45f ? white : sRgb;
                    float s = hxy * (0.82f + 0.35f * shine) * pixelVariance(i, time);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            n.x + n.nx * 0.014f, n.y + n.ny * 0.014f, n.z, s, s, hz, rgb, a);
                }
                VoxelNode tip = nodes.get(count - 1);
                float pulse = 0.55f + 0.45f * Mth.sin(time * 6.5f);
                WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp,
                        tip.x + tip.nx * 0.03f, tip.y + tip.ny * 0.03f, tip.z,
                        0.035f, 2, white, sRgb, Math.round(220 * pulse * layerMul));
            }

            case SUPREME_PRISM_EDGE -> {
                // #02 Double vague de mini-cubes diamant & or + prisme 3D au bout
                float w1 = (time * 1.75f) % 1.0f;
                float w2 = (w1 + 0.5f) % 1.0f;
                for (int i = 0; i < count; i++) {
                    VoxelNode n = nodes.get(i);
                    float d1 = Math.min(Math.abs(n.progress - w1), 1.0f - Math.abs(n.progress - w1));
                    float d2 = Math.min(Math.abs(n.progress - w2), 1.0f - Math.abs(n.progress - w2));
                    boolean first = d1 <= d2;
                    float glow = Math.max(0.0f, 1.0f - Math.min(d1, d2) * 5.0f);
                    int rgb = glow > 0.65f ? white : (first ? pRgb : sRgb);
                    int a = Math.round((115.0f + 135.0f * glow) * layerMul);
                    float s = hxy * (0.90f + 0.32f * glow) * pixelVariance(i, time);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            n.x + n.nx * 0.018f, n.y + n.ny * 0.018f, n.z, s, s, hz, rgb, a);
                }
                VoxelNode tip = nodes.get(count - 1);
                WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp,
                        tip.x + 0.03f, tip.y + 0.03f, tip.z, 0.038f, 2, white, sRgb, Math.round(235 * layerMul));
            }

            case SPECTRAL_REACH -> {
                // #03 Pointe fantôme en escalier de mini-pixels 3D prolongeant l'allonge de l'arme
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.88f, hz, pRgb, sRgb, time * 2.8f, time, 145, layerMul, chaosContour);
                VoxelNode tip = nodes.get(count - 1);
                float ext = 0.05f + 0.04f * (0.5f + 0.5f * Mth.sin(time * 4.5f));
                for (int k = 1; k <= 4; k++) {
                    float f = k * ext * 0.65f;
                    int a = Math.round((220 - k * 42) * layerMul);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            tip.x + f, tip.y + f, tip.z, hxy * (1.05f - k * 0.14f), hxy * (1.05f - k * 0.14f), hz * 0.85f,
                            (k == 1) ? white : pRgb, a);
                }
            }

            case STORMCALL_JUDGMENT -> {
                // #04 La rangée fantôme décalée illustrait la double entaille. L'arme appelle
                // maintenant l'orage : des charges REMONTENT le tranchant vers la pointe, de
                // plus en plus vives, comme l'air qui s'ionise avant le coup de foudre.
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.85f, hz, pRgb, sRgb, time * 4.0f, time, 155, layerMul, chaosContour);
                for (int i = 0; i < count; i++) {
                    float u = count <= 1 ? 0.0f : i / (float) (count - 1);
                    // Trois charges décalées d'un tiers, qui bouclent le long de la lame.
                    float lit = 0.0f;
                    for (int c = 0; c < 3; c++) {
                        float head = (time * 0.85f + c / 3.0f) % 1.0f;
                        float d = Math.abs(u - head);
                        if (d < 0.12f) lit = Math.max(lit, 1.0f - d / 0.12f);
                    }
                    if (lit <= 0.02f) continue;
                    VoxelNode n = nodes.get(i);
                    float s = hxy * (0.60f + 0.55f * lit);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp, n.x, n.y, n.z,
                            s, s, hz * 0.80f, lit > 0.65f ? pRgb : sRgb,
                            Math.round((110 + 115 * lit) * layerMul));
                }
            }

            case DRIPPING_BLOOD_EDGE, CARNAGE_BERSERK -> {
                // #09 / #12 Tranchant taché de pixels écarlates + gouttes de sang cubiques 3D tombant sous la gravité !
                boolean berserk = (fx == WeaponVisualEffectId.CARNAGE_BERSERK);
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * (berserk ? 1.08f : 0.92f), hz, pRgb, sRgb, time * 2.4f, time, berserk ? 205 : 175, layerMul, chaosContour);

                int drops = berserk ? 6 : 4;
                for (int d = 0; d < drops; d++) {
                    int idx = Math.min(count - 1, Math.max(1, ((d * 5 + 2) % count)));
                    VoxelNode anchor = nodes.get(idx);
                    float cycle = (time * (berserk ? 1.55f : 1.05f) + d * 0.27f) % 1.0f;
                    // Phase 0..0.35 : le pixel de sang gonfle sur le tranchant ; 0.35..1.0 : tombe par paliers !
                    float dropFall = (cycle < 0.35f) ? 0.0f : (cycle - 0.35f) / 0.65f;
                    float dy = -WeaponWorldVfxManager.quantize(dropFall * dropFall * 0.32f, 0.03125f);
                    float sz = hxy * (cycle < 0.35f ? (0.55f + cycle * 1.4f) : (1.04f - dropFall * 0.45f)) * pixelVariance(idx, time);
                    int alpha = Math.round(235.0f * (1.0f - dropFall * 0.75f) * layerMul);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            anchor.x + anchor.nx * 0.025f, anchor.y + dy, anchor.z,
                            sz, sz, sz, (d & 1) == 0 ? sRgb : pRgb, alpha);
                }
            }

            case CRIMSON_SIPHON -> {
                // #10 Mini-cubes de sang aspirés de la pointe vers la garde !
                float flow = 1.0f - ((time * 1.6f) % 1.0f);
                for (int i = 0; i < count; i++) {
                    VoxelNode n = nodes.get(i);
                    float d = Math.min(Math.abs(n.progress - flow), 1.0f - Math.abs(n.progress - flow));
                    float pulse = Math.max(0.0f, 1.0f - d * 4.5f);
                    float s = hxy * (0.78f + 0.45f * pulse) * pixelVariance(i, time);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            n.x + n.nx * 0.018f, n.y + n.ny * 0.018f, n.z,
                            s, s, hz, pulse > 0.4f ? sRgb : pRgb, Math.round((130 + 115 * pulse) * layerMul));
                }
            }

            case VITAL_TRANSFUSION -> {
                // #11 Mini-croix médicales 3D rubis & or s'élevant le long de l'arme
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.85f, hz, pRgb, sRgb, time * 2.2f, time, 155, layerMul, chaosContour);
                for (int c = 0; c < 3; c++) {
                    float cyc = (time * 0.95f + c * 0.33f) % 1.0f;
                    VoxelNode n = nodes.get(Math.min(count - 1, Math.round(cyc * (count - 1))));
                    WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp,
                            n.x + n.nx * 0.045f, n.y + 0.04f, n.z,
                            0.028f, 1, sRgb, pRgb, Math.round(220 * (1.0f - cyc * 0.5f) * layerMul));
                }
            }

            case MOLTEN_FIRE_WAVE, SOUL_FIRE_CRESCENT, BRIMSTONE_METEOR -> {
                // #13 / #14 / #15 Braises et flammèches cubiques 3D s'élevant depuis chaque texel !
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.98f, hz, pRgb, sRgb, time * 4.2f, time, 195, layerMul, chaosContour);
                for (int e = 0; e < 6; e++) {
                    VoxelNode base = nodes.get((e * 3 + 1) % count);
                    float cyc = (time * 1.65f + e * 0.17f) % 1.0f;
                    float rise = WeaponWorldVfxManager.quantize(cyc * 0.22f, 0.03125f);
                    float sway = ((e & 1) == 0 ? 1 : -1) * 0.03125f * (cyc > 0.5f ? 1 : 0);
                    float sz = hxy * (1.05f - cyc * 0.55f) * lvlBoost * pixelVariance(e, time);
                    int rgb = cyc < 0.3f ? white : (cyc < 0.65f ? sRgb : pRgb);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            base.x + sway, base.y + rise, base.z,
                            sz, sz, sz, rgb, Math.round(235 * (1.0f - cyc) * layerMul));
                }
            }

            case CHAIN_VOLT_ARC, MJOLNIR_HAMMERFALL -> {
                // #16 / #08 Éclairs crénelés en mini-cubes 3D sautant de la garde à la pointe !
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.85f, hz, pRgb, sRgb, time * 6.5f, time, 165, layerMul, chaosContour);
                VoxelNode start = nodes.get(0);
                VoxelNode end = nodes.get(count - 1);
                long boltSeed = (long) (time * 14.0f);
                WeaponWorldVfxManager.emitVoxelLightning(vc, mat, tmp,
                        start.x, start.y, start.z, end.x, end.y, end.z,
                        5, 0.065f, boltSeed, white, pRgb, Math.round(235 * layerMul), 0.022f);
            }

            case PERMAFROST_RIME -> {
                // #19 Dents de glace cubiques 3D hérissant le tranchant + flocons pixelisés
                for (int i = 0; i < count; i++) {
                    VoxelNode n = nodes.get(i);
                    float tooth = ((i & 1) == 0) ? 1.28f : 0.82f;
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            n.x + n.nx * 0.024f * tooth, n.y + n.ny * 0.024f * tooth, n.z,
                            hxy * tooth, hxy * tooth, hz, (i & 1) == 0 ? sRgb : pRgb, Math.round(205 * layerMul));
                }
            }

            case VENOM_BRIAR_FANG -> {
                // #20 Gouttes cubiques de venin acide vert néon suintant de la lame
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.90f, hz, pRgb, sRgb, time * 2.6f, time, 175, layerMul, chaosContour);
                for (int v = 0; v < 4; v++) {
                    VoxelNode anchor = nodes.get((v * 4 + 2) % count);
                    float cyc = (time * 1.15f + v * 0.25f) % 1.0f;
                    float dy = -WeaponWorldVfxManager.quantize(cyc * cyc * 0.26f, 0.03125f);
                    float sz = hxy * (0.95f - cyc * 0.4f) * pixelVariance(v, time);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            anchor.x + anchor.nx * 0.02f, anchor.y + dy, anchor.z,
                            sz, sz, sz, (v & 1) == 0 ? pRgb : sRgb, Math.round(225 * (1.0f - cyc * 0.7f) * layerMul));
                }
            }

            case GOLDEN_CRIT_STAR, FOCUSED_BULLSEYE, SERAPH_SKY_PILLAR, ASTRAL_STAR_LANCE -> {
                // #06 / #07 / #23 / #25 Étoiles critiques pixel-art 3D scintillant le long du tranchant
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.90f, hz, pRgb, sRgb, time * 3.2f, time, 175, layerMul, chaosContour);
                for (int s = 0; s < 3; s++) {
                    int idx = Math.min(count - 1, ((s + 1) * count) / 3 - 1);
                    VoxelNode n = nodes.get(Math.max(0, idx));
                    float tw = 0.5f + 0.5f * Mth.sin(time * 5.5f + s * 2.1f);
                    if (tw > 0.25f) {
                        WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp,
                                n.x + n.nx * 0.035f, n.y + n.ny * 0.035f, n.z,
                                0.028f * tw, 2, white, pRgb, Math.round(235 * tw * layerMul));
                    }
                }
            }

            case DRAGON_CHAOS_PRISM -> {
                // #27 Prisme du Vide : le dégradé suit uniquement les rôles validés de la famille.
                for (int i = 0; i < count; i++) {
                    VoxelNode n = nodes.get(i);
                    float phase = (n.progress * 0.7f + time * 0.12f) % 1.0f;
                    int rgb = WeaponWorldVfxManager.rampRgb(phase, sRgb, pRgb, white, pRgb);
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            n.x + n.nx * 0.02f, n.y + n.ny * 0.02f, n.z,
                            hxy * 1.02f, hxy * 1.02f, hz, rgb, Math.round(210 * layerMul));
                }
            }

            case ANNIHILATING_ARC -> {
                // #30 Couronne de plasma solaire en gros mini-cubes incandescents + étoile 3D en pointe
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 1.15f, hz * 1.12f, white, pRgb, time * 5.2f, time, 225, layerMul, chaosContour);
                VoxelNode tip = nodes.get(count - 1);
                WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp,
                        tip.x + 0.03f, tip.y + 0.03f, tip.z, 0.042f, 3, white, pRgb, Math.round(245 * layerMul));
            }

            default -> {
                // Tous les autres effets (#05, #17, #18, #21, #22, #24, #26, #28, #29) :
                // Couronne crénelée de mini-cubes 3D + satellites cubiques en orbite autour de la pointe !
                renderSteppedRimCubes(vc, mat, tmp, nodes, hxy * 0.95f, hz, pRgb, sRgb, time * 3.4f, time, 185, layerMul, chaosContour);
                VoxelNode mid = nodes.get(count / 2);
                for (int o = 0; o < 3; o++) {
                    float a = time * 3.8f + o * 2.094f;
                    float ox = WeaponWorldVfxManager.quantize(Mth.cos(a) * 0.08f, 0.03125f);
                    float oy = WeaponWorldVfxManager.quantize(Mth.sin(a) * 0.08f, 0.03125f);
                    float oz = Mth.sin(a * 1.3f) * 0.07f;
                    WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                            mid.x + ox, mid.y + oy, mid.z + oz,
                            0.026f, 0.026f, 0.026f, (o == 0) ? white : sRgb, Math.round(220 * layerMul));
                }
            }
        }

        // Si arc bandé ou arbalète chargée : convergence de mini-pixels 3D sur la pointe de la flèche !
        if (rangedCharge > 0.05f) {
            float cx = 0.68f, cy = 0.68f, cz = 0.50f;
            WeaponWorldVfxManager.emitPixelCross3D(vc, mat, tmp, cx, cy, cz,
                    0.034f * (0.6f + 0.6f * rangedCharge), 2,
                    white, pRgb, Math.round(240 * rangedCharge * layerMul));
        }
    }

    private static float computeRangedCharge(ItemStack stack) {
        if (!(stack.getItem() instanceof ProjectileWeaponItem)) return 0.0f;
        if (stack.getItem() instanceof CrossbowItem && CrossbowItem.isCharged(stack)) {
            return 1.0f;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && mc.player.isUsingItem() && mc.player.getUseItem() == stack) {
            return Mth.clamp(mc.player.getTicksUsingItem() / 20.0f, 0.15f, 1.0f);
        }
        return 0.0f;
    }

    private static void renderSteppedRimCubes(VertexConsumer vc, Matrix4f mat, Vector3f tmp,
                                              List<VoxelNode> nodes, float hxy, float hz,
                                              int pRgb, int sRgb, float wavePhase, float time,
                                              int baseAlpha, float layerMul, boolean chaosContour) {
        int count = nodes.size();
        for (int i = 0; i < count; i++) {
            VoxelNode n = nodes.get(i);
            float w = 0.5f + 0.5f * Mth.sin(n.progress * 9.0f - wavePhase);
            int rgb = chaosContour
                    ? DeepElement.chaosEdge(time, n.progress * 0.70f + (w > 0.50f ? 0.33f : 0.0f))
                    : (w > 0.72f ? WeaponWorldVfxManager.mixRgb(pRgb, sRgb, 0.35f)
                            : (w > 0.35f ? pRgb : sRgb));
            float alphaScale = chaosContour ? 0.58f + 0.24f * w : 1.0f;
            int a = Math.round((baseAlpha + 55.0f * w) * layerMul * alphaScale);
            float s = hxy * (0.82f + 0.30f * w) * pixelVariance(i, time);
            WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                    n.x + n.nx * 0.016f, n.y + n.ny * 0.016f, n.z, s, s, hz, rgb, a);
        }
    }

    // ==================== EXTRACTION EXACTE DE LA GRILLE 16x16 DE TEXELS DU MODÈLE ====================

    private static List<VoxelNode> getOrBuildModelVoxelNodes(ItemStack stack, BakedModel model) {
        if (model == null) return getFallbackBladeVoxels(stack);
        List<VoxelNode> cached = MODEL_VOXEL_CACHE.get(model);
        if (cached != null) return cached;

        List<VoxelNode> built = extractModelBoundaryTexels(stack, model);
        if (built.isEmpty()) {
            built = getFallbackBladeVoxels(stack);
        }
        MODEL_VOXEL_CACHE.put(model, built);
        return built;
    }

    private static List<VoxelNode> extractModelBoundaryTexels(ItemStack stack, BakedModel model) {
        RandomSource rand = RandomSource.create(42L);
        List<BakedQuad> allQuads = new ArrayList<>();
        try {
            allQuads.addAll(model.getQuads(null, null, rand, ModelData.EMPTY, null));
            for (Direction d : Direction.values()) {
                rand.setSeed(42L);
                allQuads.addAll(model.getQuads(null, d, rand, ModelData.EMPTY, null));
            }
        } catch (Throwable ignored) {
            return Collections.emptyList();
        }
        if (allQuads.isEmpty()) return Collections.emptyList();

        boolean isHeadWeapon = stack.getItem() instanceof AxeItem
                || stack.getItem() instanceof MaceItem
                || stack.getItem() instanceof HoeItem;
        boolean isRanged = stack.getItem() instanceof ProjectileWeaponItem;

        boolean[][] seenTexel = new boolean[16][16];
        float[][] normX = new float[16][16];
        float[][] normY = new float[16][16];

        for (BakedQuad q : allQuads) {
            Direction dir = q.getDirection();
            if (dir == Direction.NORTH || dir == Direction.SOUTH || dir == null) continue;

            int[] v = q.getVertices();
            if (v.length < 32) continue;

            float sx = 0, sy = 0, sz = 0;
            for (int k = 0; k < 4; k++) {
                int base = k * 8;
                sx += Float.intBitsToFloat(v[base]);
                sy += Float.intBitsToFloat(v[base + 1]);
                sz += Float.intBitsToFloat(v[base + 2]);
            }
            float cx = sx * 0.25f;
            float cy = sy * 0.25f;
            float cz = sz * 0.25f;

            // Ne garde que les tranches d'extrusion de texels autour du plan 0.50
            if (cz < 0.35f || cz > 0.65f) continue;

            // Recule d'un demi-texel vers l'intérieur du pixel plein
            float tx = cx - dir.getStepX() * 0.015f;
            float ty = cy - dir.getStepY() * 0.015f;
            int px = Mth.clamp((int) Math.floor(tx * 16.0f), 0, 15);
            int py = Mth.clamp((int) Math.floor(ty * 16.0f), 0, 15);

            // Filtre le manche en bois pour ne garder que la lame / tête métallique / branches d'arc
            if (isHeadWeapon) {
                if (py < 7 && px < 8) continue;
            } else if (isRanged) {
                if (px + py < 5) continue;
            } else {
                // Épée / dague : exclut le pommeau et la poignée basse-gauche
                if (px + py < 8 || (px < 4 && py < 6)) continue;
            }

            seenTexel[px][py] = true;
            normX[px][py] += dir.getStepX();
            normY[px][py] += dir.getStepY();
        }

        record RawTexel(int px, int py, float nx, float ny, float sortKey) {}
        List<RawTexel> raw = new ArrayList<>(32);
        for (int x = 0; x < 16; x++) {
            for (int y = 0; y < 16; y++) {
                if (!seenTexel[x][y]) continue;
                float nx = normX[x][y];
                float ny = normY[x][y];
                float len = Mth.sqrt(nx * nx + ny * ny);
                if (len > 0.001f) {
                    nx /= len;
                    ny /= len;
                }
                float key = isHeadWeapon ? (y * 1.2f + x * 0.8f) : (x + y);
                raw.add(new RawTexel(x, y, nx, ny, key));
            }
        }
        if (raw.size() < 3) return Collections.emptyList();

        raw.sort(Comparator.comparingDouble(RawTexel::sortKey));

        // T358-PIXEL-GRID-HALF : grille divisée par 2 -> DEUX FOIS plus de mini-cubes (44),
        // chacun deux fois plus petit : même couverture de lame, rendu bien plus fin.
        int stride = Math.max(1, raw.size() / 44);
        List<VoxelNode> result = new ArrayList<>(48);
        for (int i = 0; i < raw.size(); i += stride) {
            RawTexel rt = raw.get(i);
            float cx = (rt.px + 0.5f) / 16.0f;
            float cy = (rt.py + 0.5f) / 16.0f;
            float prog = (raw.size() <= 1) ? 1.0f : (float) i / (raw.size() - 1);
            result.add(new VoxelNode(cx, cy, 0.50f, rt.nx, rt.ny, prog));
        }
        // S'assure que le tout dernier texel de la pointe est toujours inclus !
        RawTexel last = raw.get(raw.size() - 1);
        float lx = (last.px + 0.5f) / 16.0f;
        float ly = (last.py + 0.5f) / 16.0f;
        VoxelNode tail = result.get(result.size() - 1);
        if (Math.abs(tail.x - lx) > 0.01f || Math.abs(tail.y - ly) > 0.01f) {
            result.add(new VoxelNode(lx, ly, 0.50f, last.nx, last.ny, 1.0f));
        }
        return Collections.unmodifiableList(result);
    }

    /**
     * Coordonnées exactes vérifiées du {@code TridentModel} vanilla rendu via
     * {@code BlockEntityWithoutLevelRenderer} (juste avant {@code ItemRenderer.render} {@code popPose()}):
     * 3 pointes en {@code x = 0.0f, -0.125f, +0.125f}, {@code y = -0.1875f..+0.20f}, {@code z = 0.0f}.
     */
    private static List<VoxelNode> getTrident3dVoxelNodes() {
        if (trident3dNodes != null) return trident3dNodes;
        List<VoxelNode> list = new ArrayList<>(48);
        // T358-PIXEL-GRID-HALF : 12 points par fourche au lieu de 6 (grille divisée par 2).
        // Fourche gauche (-0.125) et fourche droite (+0.125) : y = -0.0625 .. +0.1875
        for (int i = 0; i <= 11; i++) {
            float u = i / 11.0f;
            float y = Mth.lerp(u, -0.0625f, 0.1875f);
            list.add(new VoxelNode(-0.125f, y, 0.0f, -1.0f, 0.3f, 0.30f + 0.58f * u));
            list.add(new VoxelNode(0.125f, y, 0.0f, 1.0f, 0.3f, 0.30f + 0.58f * u));
        }
        // Collet supérieur + pointe centrale (dernier noeud = 1.0f au sommet exact y = +0.25f !)
        // T358-PIXEL-GRID-HALF : 20 points au lieu de 10 sur l'axe central.
        for (int i = 0; i <= 19; i++) {
            float u = i / 19.0f;
            float y = Mth.lerp(u, -0.30f, 0.25f);
            list.add(new VoxelNode(0.0f, y, 0.0f, 0.0f, 1.0f, u));
        }
        list.sort(Comparator.comparingDouble(n -> n.progress));
        trident3dNodes = Collections.unmodifiableList(list);
        return trident3dNodes;
    }

    private static List<VoxelNode> getFallbackBladeVoxels(ItemStack stack) {
        // T358-PIXEL-GRID-HALF : un point tous les DEMI-texel (21 points au lieu de 11).
        List<VoxelNode> list = new ArrayList<>(24);
        for (float p = 5.0f; p <= 15.0f; p += 0.5f) {
            float c = (p + 0.25f) / 16.0f;
            float u = (p - 5.0f) / 10.0f;
            list.add(new VoxelNode(c, c, 0.50f, -0.707f, 0.707f, u));
        }
        return Collections.unmodifiableList(list);
    }

    // ==================== T358-PIXEL-GRID : GRILLE / 2 ET VARIATIONS ====================

    /**
     * T358-PIXEL-GRID-VARIATION : facteur de taille (stable) d'un mini-cube de lame.
     *
     * <p>La grille d'origine avait des cubes tous identiques, ce qui faisait « nappe » uniforme.
     * Ici chaque texel reçoit sa propre taille : ~30 % de pixels <b>bien plus petits</b>
     * (0.42–0.69), ~50 % de <b>normaux</b> (0.80–1.15), ~20 % de <b>plus gros</b> (1.10–1.42).
     * Le facteur est dérivé d'un hash de l'index : il ne change donc JAMAIS d'une frame à
     * l'autre (aucun scintillement, règle T351), seulement d'un texel à l'autre, et il respire
     * très lentement (période ~4 s).</p>
     */
    private static float pixelVariance(int index, float time) {
        int h = index * 0x9E3779B1;
        h ^= (h >>> 15);
        h *= 0x85EBCA6B;
        h ^= (h >>> 13);
        float r = (h & 0xFFFF) / 65535.0f;
        float size;
        if (r < 0.30f) {
            size = 0.42f + r * 0.9f;                 // pixels nettement plus petits
        } else if (r < 0.80f) {
            size = 0.80f + (r - 0.30f) * 0.7f;       // taille normale
        } else {
            size = 1.10f + (r - 0.80f) * 1.6f;       // quelques gros pixels
        }
        return size * (0.94f + 0.06f * Mth.sin(time * 1.5f + index * 0.9f));
    }

    /**
     * T358-PIXEL-MIX : couche de <b>micro-pixels</b> à taille aléatoire, mélangée aux pixels
     * réguliers de la lame.
     *
     * <p>Trois familles : nano (0.16–0.39 de la grille), micro (0.40–0.60) et petit (0.60–0.90).
     * Les positions et les tailles viennent d'un hash stable : le mélange reste le même image
     * après image (pas de fourmillement nerveux), seule l'opacité ondule très lentement.</p>
     */
    private static void emitBladeMicroPixels(VertexConsumer vc, Matrix4f mat, Vector3f tmp,
                                             List<VoxelNode> nodes, float hxy, float hz,
                                             int pRgb, int sRgb, int white, float time, float layerMul,
                                             boolean chaosContour) {
        int count = nodes.size();
        if (count < 3) return;
        int passes = Math.min(18, 8 + count / 5);
        for (int k = 0; k < passes; k++) {
            int h = (k + 1) * 0x27D4EB2F;
            int idx = Math.floorMod((h >>> 9) ^ (k * 31), count);
            VoxelNode n = nodes.get(idx);
            float r1 = ((h >>> 3) & 0xFF) / 255.0f;
            float r2 = ((h >>> 11) & 0xFF) / 255.0f;
            float r3 = ((h >>> 19) & 0xFF) / 255.0f;
            float sizeFactor;
            if (r1 < 0.55f) {
                sizeFactor = 0.16f + r1 * 0.42f;                  // nano-pixel
            } else if (r1 < 0.85f) {
                sizeFactor = 0.40f + (r1 - 0.55f) * 0.67f;        // micro-pixel
            } else {
                sizeFactor = 0.60f + (r1 - 0.85f) * 2.0f;         // petit pixel
            }
            float s = hxy * sizeFactor;
            float ox = (r2 - 0.5f) * 0.045f;
            float oy = (r3 - 0.5f) * 0.045f;
            int rgb = chaosContour && (k & 1) == 0
                    ? DeepElement.chaosEdge(time, n.progress + k * 0.17f)
                    : (((k & 3) == 0) ? white : (((k & 1) == 0) ? pRgb : sRgb));
            int a = Math.round((55.0f + 120.0f * r1) * layerMul * (chaosContour ? 0.72f : 1.0f));
            WeaponWorldVfxManager.emitVoxelCube(vc, mat, tmp,
                    n.x + ox, n.y + oy, n.z, s, s, hz * 0.80f, rgb, a);
        }
    }

}
