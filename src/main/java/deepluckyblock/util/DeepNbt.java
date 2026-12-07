package deepluckyblock.util;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;

import javax.annotation.Nullable;

/**
 * DeepNbt — équivalents 1.21.1 des méthodes NBT legacy d'ItemStack supprimées.
 *
 * En 1.20.5+ la "tag" d'un ItemStack est le composant de données
 * DataComponents.CUSTOM_DATA ({@link CustomData}). Les méthodes supprimées :
 *   - stack.getTag()                    -> DeepNbt.tag(stack)
 *   - stack.hasTag()                    -> DeepNbt.hasTag(stack)
 *   - stack.setTag(tag)                 -> DeepNbt.setTag(stack, tag)   (null = suppression)
 *   - stack.getOrCreateTag()            -> DeepNbt.getOrCreateTag(stack)
 *   - stack.getOrCreateTagElement(n)    -> DeepNbt.getOrCreateTagElement(stack, n)
 *
 * Les valeurs renvoyées sont les instances VIVANTES du composant : les
 * modifications s'appliquent directement à l'item (comme en 1.20.1).
 */
public final class DeepNbt {

    private DeepNbt() {}

    /** Équivalent 1.20.1 de stack.getTag() — la compound vivante, ou null. */
    @Nullable
    public static CompoundTag tag(@Nullable ItemStack stack) {
        if (stack == null) return null;
        CustomData cd = stack.get(DataComponents.CUSTOM_DATA);
        if (cd == null || cd.isEmpty()) return null;
        return cd.getUnsafe();
    }

    /** Équivalent 1.20.1 de stack.hasTag(). */
    public static boolean hasTag(@Nullable ItemStack stack) {
        return tag(stack) != null;
    }

    /** Équivalent 1.20.1 de stack.setTag(tag) — null supprime le composant. */
    public static void setTag(ItemStack stack, @Nullable CompoundTag tag) {
        if (tag == null || tag.isEmpty()) {
            stack.remove(DataComponents.CUSTOM_DATA);
        } else {
            stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        }
    }

    /**
     * Équivalent 1.20.1 de stack.getOrCreateTag() — crée le composant si absent.
     *
     * FIX CRITIQUE : CustomData.of(tag) fait une COPIE défensive du compound
     * (tag.copy()) au moment ou il est stocke sur l'item. Si on renvoyait ici
     * l'objet local "tag" fraichement cree, toute mutation faite par l'appelant
     * APRES ce retour (ex: .putInt(...) sans rappeler setTag() ensuite) ne
     * touchait que cet objet local jetable, jamais la copie reellement stockee
     * dans le composant de l'item -> perte SILENCIEUSE de donnees (luck +100,
     * glint custom, drapeaux divers...) sur tout item fraichement cree.
     * On committe donc un tag vide, PUIS on relit la reference VIVANTE stockee
     * dans le composant (CustomData.getUnsafe() sur l'instance deja en place) :
     * toute mutation ulterieure sur l'objet retourne est alors bien visible.
     */
    public static CompoundTag getOrCreateTag(ItemStack stack) {
        CompoundTag tag = tag(stack);
        if (tag != null) return tag;
        // Le composant est absent OU present mais vide (cd.isEmpty()).
        // On (re)commite explicitement un CompoundTag vide sur le stack,
        // PUIS on relit directement le composant (sans le filtre isEmpty()
        // de tag(stack)) pour recuperer la reference VIVANTE fraichement
        // stockee sur l'item : toute mutation ulterieure sur l'objet
        // retourne est alors bien visible depuis le stack.
        stack.set(DataComponents.CUSTOM_DATA, CustomData.of(new CompoundTag()));
        CustomData cd = stack.get(DataComponents.CUSTOM_DATA);
        return cd.getUnsafe();
    }

    /** Équivalent 1.20.1 de stack.getOrCreateTagElement(name). */
    public static CompoundTag getOrCreateTagElement(ItemStack stack, String name) {
        CompoundTag tag = getOrCreateTag(stack);
        // PORT 1.21.1 : plus de getOrCreateCompound.
        if (!tag.contains(name, Tag.TAG_COMPOUND)) tag.put(name, new CompoundTag());
        return tag.getCompound(name);
    }

    /**
     * FIX CRITIQUE (rapporté en jeu : "perdre un cœur élémentaire ne joue
     * JAMAIS d'animation, la régénération semble fonctionner mais avec un
     * bug, et les derniers cœurs vanilla de la barre de vie prennent
     * brièvement l'apparence d'un cœur custom") : décompilation du
     * bytecode vanilla ({@code ItemStack}, {@code PatchedDataComponentMap},
     * {@code LivingEntity}) a révélé la cause exacte.
     *
     * <p>{@link #getOrCreateTag} renvoie la référence VIVANTE du
     * {@code CompoundTag} interne au composant {@code CUSTOM_DATA}. Tout
     * code qui mute cette référence via {@code tag.putXxx(...)} SANS
     * jamais rappeler {@code stack.set(DataComponents.CUSTOM_DATA, ...)}
     * modifie l'objet EN PLACE. Or {@code ItemStack.copy()} (utilisé par
     * Minecraft pour ses "snapshots avant/après" lors de la détection de
     * changement d'équipement -- {@code LivingEntity.collectEquipmentChanges()}
     * -- et par {@code AbstractContainerMenu.broadcastChanges()} pour la
     * sync d'inventaire) ne clone PAS en profondeur ce composant : le
     * {@code PatchedDataComponentMap} copié partage la MÊME instance
     * {@code Optional<CustomData>} (copy-on-write ne clone que la
     * structure de la map de composants, jamais leurs valeurs). Résultat :
     * le "snapshot d'avant" et "l'état d'après" que Minecraft compare pour
     * décider s'il doit envoyer un paquet réseau pointent vers le MÊME
     * objet muté -- {@code ItemStack.matches(old, new)} reste TOUJOURS
     * vrai, Minecraft croit que rien n'a changé et n'envoie donc JAMAIS le
     * nouveau NBT au client.
     *
     * <p>Cette méthode DOIT être appelée après CHAQUE mutation d'un
     * {@code CompoundTag} obtenu via {@link #getOrCreateTag}/{@link
     * #getOrCreateTagElement} dont le changement doit être visible côté
     * client (typiquement tout état lu par du code purement client, comme
     * {@code ElementalHeartOverlay} lisant {@code ElementalHeartLoss}) :
     * elle force un VRAI remplacement du composant via
     * {@link #setTag}, qui appelle {@code CustomData.of(tag)} --
     * celui-ci fait un {@code tag.copy()} DÉFENSIF, créant un tout nouvel
     * objet {@code CompoundTag} totalement indépendant de tout snapshot
     * déjà pris. Le prochain {@code ItemStack.copy()} capturera alors
     * cette nouvelle instance, garantissant que la comparaison structurelle
     * suivante détecte correctement tout changement réel de contenu.
     */
    public static void commit(ItemStack stack, CompoundTag tag) {
        setTag(stack, tag);
    }

    /**
     * T331-LUCKY-ITEM-ORIGIN : Clé NBT (dans {@code DataComponents.CUSTOM_DATA}) marquant
     * tout item looté via le Lucky Block (blocs, coffres de structures, boss, événements)
     * ou généré/enchanté via une commande du mod.
     */
    public static final String LUCKY_ITEM_NBT_KEY = "dlbLuckyItem";
    /** Décision d'aura persistée au loot : false est une décision, pas une absence de données. */
    public static final String WEAPON_AURA_NBT_KEY = "dlbWeaponAura";

    /**
     * T417-SLASH : l'arme a-t-elle le droit au slash visuel ? Decide UNE FOIS au drop du
     * Lucky Block, jamais pendant la partie. Comme pour l'aura, {@code false} est une
     * decision ecrite : sans cette distinction, une arme sans la clef serait retiree au
     * sort a chaque coup et le joueur verrait son epee changer de comportement.
     */
    public static final String SLASH_VISUAL_NBT_KEY = "dlbSlashVisual";

    /** Lecture seule de la decision de slash : ne cree aucun NBT, ne tire aucun nombre. */
    public static boolean hasSlashVisual(@Nullable ItemStack stack) {
        CompoundTag tag = tag(stack);
        return tag != null && tag.getBoolean(SLASH_VISUAL_NBT_KEY);
    }
    private static final int LUCKY_MELEE_AURA_PERCENT = 15;
    // T451 : REMIS A 40. T449b l'avait baisse a 5 pour eteindre le halo de tete,
    // mais c'etait traiter le symptome : le halo ne doit pas dependre d'un item du
    // tout. Le lien est desormais coupe a la source (CosmeticAuraClientTicker pose
    // F_HALO_CONTINUOUS sur le masque de combos). Ce tirage ne commande donc plus
    // que les PIXELS DE LAME de WeaponBladeVisualRenderer -- un effet porte par
    // l'arme elle-meme, pas par le joueur, et jamais mis en cause. Le laisser a 5
    // aurait divise par huit une regle de minorite (T409) sans que ce soit demande.
    private static final int LUCKY_RANGED_AURA_PERCENT = 40;

    /**
     * Estampille l'item et décide UNE FOIS, à sa création, si une arme éligible possède l'aura.
     * Les tridents sont exclus pour conserver leur comportement antérieur. Aucun tirage n'a lieu
     * lors d'un équipement, d'un tick ou d'une frame : la présence du booléen bloque tout reroll.
     */
    /**
     * T556-GLINT-UNE-COULEUR : teinte de glint tiree UNE seule fois par item.
     *
     * Demande exacte : << le tout en ciblant une seule couleur random par item
     * (determinee random et assignee a l'item en question) >>. Le tirage a donc
     * lieu ici, au meme moment que les autres tirages definitifs de l'item, et
     * il est stocke dans le NBT : il ne sera jamais refait.
     */
    public static final String GLINT_COLOR_NBT_KEY = "dlbGlintColor";

    public static void stampGlintColor(CompoundTag tag) {
        if (tag.contains(GLINT_COLOR_NBT_KEY, Tag.TAG_INT)) return;
        // Teinte libre, saturation et luminosite hautes pour rester lisible sur le
        // glint. Conversion TSV -> RVB faite a la main : java.awt n'est pas garanti
        // sur un serveur dedie, et une dependance inutile a deja casse un build.
        float h = java.util.concurrent.ThreadLocalRandom.current().nextFloat();
        float sat = 0.85f;
        float val = 1.0f;
        int i = (int) (h * 6.0f) % 6;
        float f = h * 6.0f - (int) (h * 6.0f);
        float pv = val * (1.0f - sat);
        float qv = val * (1.0f - sat * f);
        float tv = val * (1.0f - sat * (1.0f - f));
        float r;
        float g;
        float b;
        switch (i) {
            case 0 -> { r = val; g = tv; b = pv; }
            case 1 -> { r = qv; g = val; b = pv; }
            case 2 -> { r = pv; g = val; b = tv; }
            case 3 -> { r = pv; g = qv; b = val; }
            case 4 -> { r = tv; g = pv; b = val; }
            default -> { r = val; g = pv; b = qv; }
        }
        int rgb = ((int) (r * 255.0f) << 16) | ((int) (g * 255.0f) << 8) | (int) (b * 255.0f);
        tag.putInt(GLINT_COLOR_NBT_KEY, 0xFF000000 | rgb);
    }

    public static void markLuckyBlockOrigin(@Nullable ItemStack stack) {
        if (stack == null || stack.isEmpty()) return;
        try {
            CompoundTag tag = getOrCreateTag(stack);
            boolean changed = false;
            if (!tag.contains(GLINT_COLOR_NBT_KEY, Tag.TAG_INT)) {
                stampGlintColor(tag);
                changed = true;
            }
            if (!tag.getBoolean(LUCKY_ITEM_NBT_KEY)) {
                tag.putBoolean(LUCKY_ITEM_NBT_KEY, true);
                changed = true;
            }
            boolean trident = stack.getItem() instanceof net.minecraft.world.item.TridentItem;
            if (!trident && deepluckyblock.enchantments.WeaponVisualEffectId.isWeaponItem(stack)
                    && !tag.contains(WEAPON_AURA_NBT_KEY, Tag.TAG_BYTE)) {
                int chance = stack.getItem() instanceof net.minecraft.world.item.ProjectileWeaponItem
                        ? LUCKY_RANGED_AURA_PERCENT : LUCKY_MELEE_AURA_PERCENT;
                boolean aura = java.util.concurrent.ThreadLocalRandom.current().nextInt(100) < chance;
                tag.putBoolean(WEAPON_AURA_NBT_KEY, aura);
                changed = true;
            }
            if (changed) commit(stack, tag);
        } catch (Throwable ignored) {
        }
    }

    /** Lecture seule du choix persisté; ne crée jamais de NBT et ne tire jamais de nombre aléatoire. */
    public static boolean hasLuckyWeaponAura(@Nullable ItemStack stack) {
        if (!isLuckyBlockOrigin(stack) || stack.getItem() instanceof net.minecraft.world.item.TridentItem) {
            return false;
        }
        CompoundTag tag = tag(stack);
        return tag != null && tag.getBoolean(WEAPON_AURA_NBT_KEY);
    }

    /**
     * T436-LOOT-ONLY : l'item a-t-il été DROPPÉ par le mod ? C'est la seule question qui
     * décide si les effets de style du mod (traînées, aura d'arme, traînée de flèche,
     * ornements cosmétiques) s'approprient le rendu de cet item.
     *
     * <p><b>À ne pas confondre avec {@link #isLuckyBlockOrigin}</b>, qui exige EN PLUS un
     * nom personnalisé ou un glint de grade. Ce second verrou sert à l'interface spéciale
     * du mod : une pièce gradée a toujours un nom. Mais le loot du mod, lui, est très
     * souvent une arme VANILLA portant seulement des enchantements du mod, et elle n'est
     * pas toujours nommée. Brancher le style sur {@code isLuckyBlockOrigin} ferait donc
     * disparaître les effets sur une partie du loot.</p>
     *
     * <p>Un item enchanté à l'enclume, à la table, par {@code /enchant} ou par un autre mod
     * n'a jamais cette clé : son rendu vanilla n'est pas touché.</p>
     */
    public static boolean isModLoot(@Nullable ItemStack stack) {
        if (stack == null || stack.isEmpty()) return false;
        CompoundTag tag = tag(stack);
        return tag != null && tag.getBoolean(LUCKY_ITEM_NBT_KEY);
    }

    /**
     * T333-GRADED-ORIGIN-ONLY : Retourne {@code true} UNIQUEMENT si l'item est une pièce
     * d'équipement gradée issue du Deep Lucky Block (ou d'un kit gradé {@code /dlbcombo give}).
     *
     * <p>Un item enchanté à la main (enclume, livre enchanté, table d'enchantement, {@code /enchant},
     * essence d'ombre sur un item non gradé ou autre mod) retourne strictement {@code false} :
     * l'interface spéciale du mod n'est jamais affichée hors des items gradés du Lucky Block.
     */
    public static boolean isLuckyBlockOrigin(@Nullable ItemStack stack) {
        if (stack == null || stack.isEmpty()) return false;
        if (stack.is(net.minecraft.world.item.Items.ENCHANTED_BOOK)) return false;
        CompoundTag tag = tag(stack);
        if (tag == null || !tag.getBoolean(LUCKY_ITEM_NBT_KEY)) {
            return false;
        }
        return stack.has(DataComponents.CUSTOM_NAME) || tag.contains("dlbGlint");
    }
}
