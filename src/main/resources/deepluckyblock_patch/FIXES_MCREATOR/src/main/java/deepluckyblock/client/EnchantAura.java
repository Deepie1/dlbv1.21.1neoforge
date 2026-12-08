package deepluckyblock.client;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;

import java.util.HashMap;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * EnchantAura — CALCUL DE L'AURA COLORÉE, porté depuis Deep's Enchantments+.
 *
 * <p><b>Différence avec le mod d'origine :</b> là-bas l'aura prend la couleur de
 * l'enchantement le plus puissant. Ici, la règle de Deep's Lucky Block est
 * différente : <b>la couleur du glint est celle du RANG tiré par
 * {@code GenerateLuckyItemProcedure}</b>.
 *
 * <p>Chaîne complète, vérifiée dans les sources :
 * <ol>
 *   <li>{@code GenerateLuckyItemProcedure} l. 1122 → {@code recolorNameToRank(finalName, profile.colorCode)}
 *       colore le NOM de l'item avec la couleur du rang ;</li>
 *   <li>{@code rankSuffix(luck)} l. 1081 ajoute {@code " §<couleurDuTier>[CODE]"} —
 *       même code couleur que le nom, donc le DERNIER {@code §} du nom porte bien
 *       la couleur du grade ;</li>
 *   <li>cette classe relit ce code, et {@code EnchantGlintTyped} construit le
 *       RenderType de glint teinté que {@code RenderTypeEnchantMixin} injecte.</li>
 * </ol>
 *
 * <p>Un item enchanté sans code couleur de rang (butin vanilla, craft externe,
 * livre d'enchantement…) renvoie 0 → <b>glint violet vanilla</b>.
 *
 * <p>Le contrat avec le moteur de rendu est inchangé par rapport au mod
 * d'origine : {@link #auraColor} renvoie {@code 0xAARRGGBB} ou {@code 0}, et les
 * mixins de rendu passent par {@link #capture}/{@link #clear}/{@link #currentRgb}.
 */
public final class EnchantAura {

    private EnchantAura() {}

    /** Mode debug : logs {@code [AURA]} / {@code [GLINT-RT]} throttlés. */
    public static boolean DEBUG = false;

    /** Traces bavardes ({@code [MIXIN]} par item, {@code [GLINT-BUILD]} pas à pas). */
    public static boolean DEBUG_VERBOSE = false;

    /**
     * Repli optionnel : si un item est enchanté mais n'a AUCUNE couleur de rang,
     * utiliser la couleur de thème de son enchantement le plus fort
     * ({@link DeepGlintColor}) au lieu du glint violet vanilla.
     * {@code false} par défaut : seuls les items rangés sont teintés.
     */
    public static boolean THEME_FALLBACK = false;

    /**
     * T310-GLINT-FLASH : Surcharge temporaire purement côté client pendant un
     * coup d'arme/outil, un tir actif ou un proc défensif d'armure. Utilise
     * directement {@link DeepGlintColor#resolveActiveFlash} + {@link EnchantGlintTyped},
     * sans aucune écriture NBT serveur (aucune saccade de ré-équipement), puis
     * restaure automatiquement la couleur précédente ({@link #auraColor}) dès
     * la fin du geste.
     */
    public static boolean ACTIVE_SWING_FLASH = true;

    // =======================================================================
    // Codes couleur Minecraft -> RGB
    // Valeurs identiques à celles de l'ancien GlintColors et aux couleurs
    // vanilla, pour que la teinte du glint corresponde au nom de l'item.
    // =======================================================================
    /** Tag posé par {@code GenerateLuckyItemProcedure.GLINT_NBT_KEY}. */
    public static final String GLINT_NBT_KEY = "dlbGlint";

    /**
     * Tag posé par la commande {@code /glint <couleur>} (voir
     * {@code deepluckyblock.procedures.GlintCommand}) : couleur FORCÉE,
     * prioritaire sur absolument tout (rang, thème d'enchantement...).
     *
     * <p>Contrairement à {@link #GLINT_NBT_KEY}, la présence du tag suffit
     * (on ne teste pas {@code != 0}) : un {@code /glint black} doit pouvoir
     * produire un halo NOIR, alors que {@code 0} sert de sentinel "aucune
     * couleur" partout ailleurs dans cette classe.
     *
     * <p>Fonctionne même sur un item totalement dépourvu d'enchantement :
     * {@code GlintCommand} pose en plus le composant vanilla
     * {@code DataComponents.ENCHANTMENT_GLINT_OVERRIDE = true}, qui force
     * {@code ItemStack.hasFoil()} à {@code true} indépendamment de
     * {@code isEnchanted()} — c'est ce composant, et non une astuce du mod,
     * qui rend le halo visible ; cette classe ne fait que le TEINTER.
     */
    public static final String GLINT_FORCE_NBT_KEY = "dlbGlintForce";

    /** T324-GLINT-TIERS : Palier de visibilité du glint coloré (1..20, défaut = 4) réglé via /glint + et /glint -. */
    public static final String GLINT_TIER_NBT_KEY = "dlbGlintTier";
    public static final int MIN_GLINT_TIER = 1;
    public static final int DEFAULT_GLINT_TIER = 4;
    public static final int MAX_GLINT_TIER = 20;

    private static final Map<Character, Integer> CODE_TO_RGB = buildCodeTable();

    private static Map<Character, Integer> buildCodeTable() {
        Map<Character, Integer> m = new HashMap<>();
        m.put('0', 0x000000); m.put('1', 0x0000AA);
        m.put('2', 0x00AA00); m.put('3', 0x00AAAA);
        m.put('4', 0xAA0000); m.put('5', 0xAA00AA);
        m.put('6', 0xFFAA00); m.put('7', 0xAAAAAA);
        m.put('8', 0x555555); m.put('9', 0x5555FF);
        m.put('a', 0x55FF55); m.put('b', 0x55FFFF);
        m.put('c', 0xFF5555); m.put('d', 0xFF55FF);
        m.put('e', 0xFFFF55); m.put('f', 0xFFFFFF);
        return m;
    }

    private static final WeakHashMap<ItemStack, long[]> AURA_COLOR_CACHE = new WeakHashMap<>();
    private static final long AURA_CACHE_TTL_NS = 150_000_000L; // 150 ms

    public static void invalidateCache(ItemStack stack) {
        if (stack == null) return;
        synchronized (AURA_COLOR_CACHE) {
            AURA_COLOR_CACHE.remove(stack);
        }
    }

    /** T339-WORN-ARMOR-GLINT : Vrai si l'item est une pièce d'armure ou élytre. */
    public static boolean isArmorPiece(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return false;
        net.minecraft.world.item.Item item = stack.getItem();
        return item instanceof net.minecraft.world.item.ArmorItem
                || item instanceof net.minecraft.world.item.ElytraItem;
    }

    /** T339-WORN-ARMOR-GLINT : Vrai si la pièce d'armure provient du Deep Lucky Block (ou commande /glint). */
    public static boolean isLuckyBlockArmor(ItemStack stack) {
        if (!isArmorPiece(stack)) return false;
        if (deepluckyblock.util.DeepNbt.isLuckyBlockOrigin(stack)) {
            return true;
        }
        try {
            CompoundTag tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag != null && (tag.getBoolean(deepluckyblock.util.DeepNbt.LUCKY_ITEM_NBT_KEY)
                    || tag.contains(GLINT_NBT_KEY, 99)
                    || tag.contains(GLINT_FORCE_NBT_KEY, 99))) {
                return true;
            }
        } catch (Throwable ignored) {}
        return false;
    }

    /**
     * T556-GLINT-RAMP : le glint monte de 2 a 18 pendant que la touche est tenue.
     *
     * Demande exacte : << tu fais commencer a glint 2 et tu finis a glint 18 en
     * maintenant appuye >>. Le palier existait deja (1..20, lu par le rendu :
     * onde, noyau, echelle) mais rien ne le faisait varier -- il ne bougeait que
     * par la commande /glint. Une commande ne decrit pas un enchantement qui
     * s'active : le palier suit maintenant l'appui, comme la couleur.
     *
     * Le hasard ne porte PAS sur le palier (fixe : 2 -> 18) mais sur la teinte,
     * tiree une seule fois par item (voir {@link #glintColor}).
     */
    /**
     * T558 : le glint part de la lueur NORMALE des items du mod (palier 4, celui
     * de tout objet donne par le DLB), pas d'un palier 2 qui n'existait pour rien.
     *
     * « on commence a glint force normale (lueur pareille que sur les items de
     * base de mon mod), et peu a peu, la puissance du glint augmente avec les
     * secondes ». Le plafond 18 vient du dev ; l'echelle du rendu va de 1 a 20.
     */
    public static final int GLINT_RAMP_START = DEFAULT_GLINT_TIER;
    public static final int GLINT_RAMP_PEAK = 18;

    /**
     * T558 : +1 palier toutes les 250 ms, donc environ 3,5 s pour aller du
     * palier 4 a 18. « avec les secondes et la vitesse cumulable » : c'est une
     * montee lente et lisible, pas un saut immediat -- l'ancienne version
     * arrivait au maximum en 16 ticks (0,8 s) et paraissait deja a 18.
     */
    private static final long RAMP_NANOS_PAR_PALIER = 250_000_000L;

    /** Cle NBT : teinte de glint tiree au hasard une seule fois, puis fixe. */
    public static final String GLINT_COLOR_NBT_KEY = deepluckyblock.util.DeepNbt.GLINT_COLOR_NBT_KEY;

    /** Item dont l'appui est en cours, et nombre de ticks deja tenus. */
    private static ItemStack rampStack = null;
    private static int rampTicks = 0;
    /** Vrai tant que la touche d'usage est maintenue sur l'item en main. */
    private static boolean rampHeld = false;
    private static long rampLastNs = 0L;

    /**
     * Appele par le rendu de l'item en main : l'appui est-il maintenu ?
     *
     * Aucune touche n'est lue ici (pas de KeyMapping, pas de paquet) : le rendu
     * sait deja si le joueur est en train d'utiliser l'item, ce qui est
     * exactement << maintenir appuye >>.
     */
    public static void setHeldRamp(ItemStack stack, boolean held) {
        if (!held || stack == null || stack.isEmpty()) {
            rampHeld = false; rampStack = null; rampTicks = 0; rampLastNs = 0L; return;
        }
        long now = System.nanoTime();
        if (!rampHeld || rampStack != stack) {
            rampHeld = true; rampStack = stack; rampTicks = 0; rampLastNs = now;
        }
        // +1 palier par TICK, pas par frame : sinon la montee dependrait du FPS.
        long deltaNs = now - rampLastNs;
        if (deltaNs >= RAMP_NANOS_PAR_PALIER) {
            int pas = (int) (deltaNs / RAMP_NANOS_PAR_PALIER);
            rampTicks = Math.min(GLINT_RAMP_PEAK - GLINT_RAMP_START, rampTicks + pas);
            rampLastNs += (long) pas * RAMP_NANOS_PAR_PALIER;
        }
    }

    /**
     * Palier effectif pendant l'appui : 2 a l'instant ou la touche descend, puis
     * +1 par tick jusqu'a 18, valeur a laquelle il reste tant que la touche est
     * maintenue. Hors appui, le palier revient a 2.
     */
    public static int rampedTier(ItemStack stack) {
        if (stack == null || stack.isEmpty() || !rampHeld || rampStack != stack) {
            return GLINT_RAMP_START;
        }
        return Math.min(GLINT_RAMP_PEAK, GLINT_RAMP_START + rampTicks);
    }

    /** Teinte deja attachee a cet item, ou 0 s'il n'en a pas encore. */
    public static int glintColor(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return 0;
        try {
            CompoundTag tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag != null && tag.contains(GLINT_COLOR_NBT_KEY, 99)) {
                return tag.getInt(GLINT_COLOR_NBT_KEY);
            }
        } catch (Throwable ignored) {}
        return 0;
    }

    /** Renvoie le palier de visibilité du glint (1..20, défaut = 4) porté par l'item. */
    public static int glintTier(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return DEFAULT_GLINT_TIER;
        try {
            CompoundTag tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag != null && tag.contains(GLINT_TIER_NBT_KEY, 99)) {
                int t = tag.getInt(GLINT_TIER_NBT_KEY);
                return Math.max(MIN_GLINT_TIER, Math.min(MAX_GLINT_TIER, t));
            }
        } catch (Throwable ignored) {}
        return DEFAULT_GLINT_TIER;
    }

    /**
     * Renvoie {@code 0} si aucun glint teinté ne doit s'appliquer (violet
     * vanilla), sinon {@code 0xAARRGGBB}.
     */
    public static int auraColor(ItemStack stack) {
        if (stack == null || stack.isEmpty() || !stack.hasFoil()) return 0;

        long nowNs = System.nanoTime();
        synchronized (AURA_COLOR_CACHE) {
            long[] cached = AURA_COLOR_CACHE.get(stack);
            if (cached != null && nowNs < cached[1]) {
                return (int) cached[0];
            }
        }

        int resolved = computeAuraColorUncached(stack);
        synchronized (AURA_COLOR_CACHE) {
            if (AURA_COLOR_CACHE.size() > 512) {
                AURA_COLOR_CACHE.clear();
            }
            AURA_COLOR_CACHE.put(stack, new long[]{resolved, nowNs + AURA_CACHE_TTL_NS});
        }
        return resolved;
    }

    private static int computeAuraColorUncached(ItemStack stack) {
        // ── COULEUR FORCÉE PAR /glint <couleur> ────────────────────────────
        // Prioritaire sur TOUT (rang, thème...) et valable même SANS aucun
        // enchantement (GlintCommand pose alors ENCHANTMENT_GLINT_OVERRIDE=true
        // pour que hasFoil() renvoie quand même true). Doit donc être testé
        // AVANT le "enchants.isEmpty() -> return 0" ci-dessous.
        try {
            CompoundTag forceTag = deepluckyblock.util.DeepNbt.tag(stack);
            if (forceTag != null && forceTag.contains(GLINT_FORCE_NBT_KEY, 99)) {
                int forced = forceTag.getInt(GLINT_FORCE_NBT_KEY) & 0xFFFFFF;
                log("aura('forcé par /glint') -> #" + Integer.toHexString(0xFF000000 | forced));
                return 0xFF000000 | forced;
            }
        } catch (Throwable t) {
            // tag illisible -> on retombe sur le comportement normal
        }

        // ── T556-GLINT-UNE-COULEUR : teinte tiree une fois, attachee a l'item ──
        // C'est la seule couleur que cet item affichera jamais : elle est posee a
        // sa creation par DeepNbt.markLuckyBlockOrigin et ne sera jamais retiree.
        // Elle passe donc avant la couleur de rang / de theme, qui variaient d'un
        // rendu a l'autre.
        try {
            CompoundTag ownTag = deepluckyblock.util.DeepNbt.tag(stack);
            if (ownTag != null && ownTag.contains(GLINT_COLOR_NBT_KEY, 99)) {
                int own = ownTag.getInt(GLINT_COLOR_NBT_KEY);
                if ((own & 0xFFFFFF) != 0) {
                    log("aura('teinte propre a l item') -> #" + Integer.toHexString(own));
                    return own;
                }
            }
        } catch (Throwable ignored) {
            // tag illisible -> on retombe sur la couleur de rang
        }
        // On lit getEnchantments() et non isEnchanted() : pour un LIVRE enchanté
        // les enchantements sont dans "StoredEnchantments" et isEnchanted() peut
        // renvoyer false. Un item non enchanté renvoie une map vide -> 0.
        Map<Enchantment, Integer> enchants;
        try {
            enchants = deepluckyblock.util.DeepEnchant.map(stack); // PORT 1.21.1
        } catch (Throwable t) {
            return 0;
        }
        if (enchants == null || enchants.isEmpty()) return 0;

        // T350-CURSE-NO-FX : les malédictions/malédictions ne brillent pas et ne génèrent aucune
        // particule custom. Si TOUS les enchantements de l'item sont des malédictions, on rend 0 :
        // l'item garde son apparence neutre, sans teinte ni VFX.
        boolean anyNonCurse = false;
        try {
            for (Enchantment e : enchants.keySet()) {
                if (e == null) continue;
                var rl = deepluckyblock.util.DeepEnchant.getKeySafe(e);
                String path = (rl == null) ? null : rl.getPath();
                if (path == null) { anyNonCurse = true; break; }
                if (!deepluckyblock.enchantments.DeepElement.isCursePath(path)) {
                    anyNonCurse = true;
                    break;
                }
            }
        } catch (Throwable ignored) {
            anyNonCurse = true;
        }
        if (!anyNonCurse) {
            log("aura('malédiction seule') -> aucune teinte (T350-CURSE-NO-FX)");
            return 0;
        }

        String name;
        try {
            name = stack.getHoverName().getString();
        } catch (Throwable t) {
            return 0;
        }

        // Le Bo' Cube de Bois garde le glint violet vanilla "subtil"
        // (comportement déjà en place dans l'ancien GlintColors).
        if (name != null && name.contains("Bo' Cube de Bois")) {
            log("aura('Bo' Cube de Bois') -> violet vanilla");
            return 0;
        }

        // ── COULEUR EXACTE (rangs hors des 16 codes vanilla) ──────────────────
        // GenerateLuckyItemProcedure rend 4 rangs (3 gris distincts + un
        // vert-jaune) via TextColor : leur nom stylé ne contient AUCUN code §,
        // donc parseColorCode ne peut pas les voir. La couleur exacte est posée
        // dans le tag NBT "dlbGlint". Prioritaire sur le parsing §.
        // Les 13 autres rangs n'ont pas ce tag : chemin hérité inchangé.
        try {
            CompoundTag tag = deepluckyblock.util.DeepNbt.tag(stack);
            if (tag != null && tag.contains(GLINT_NBT_KEY, 99)) {
                int exact = tag.getInt(GLINT_NBT_KEY) & 0xFFFFFF;
                if (exact != 0) {
                    log("aura('" + name + "') rang exact (NBT) -> #" + Integer.toHexString(0xFF000000 | exact));
                    return 0xFF000000 | exact;
                }
            }
        } catch (Throwable t) {
            // tag illisible -> on retombe sur le parsing §
        }

        int rgb = parseColorCode(name);
        if (rgb != 0) {
            int argb = 0xFF000000 | (rgb & 0xFFFFFF);
            log("aura('" + name + "') rang -> #" + Integer.toHexString(argb));
            return argb;
        }

        if (THEME_FALLBACK) {
            int themed = themeColor(enchants);
            if (themed != 0) {
                log("aura('" + name + "') sans rang -> thème #" + Integer.toHexString(themed));
                return themed;
            }
        }
        log("aura('" + name + "') aucun code couleur de rang -> violet vanilla");
        return 0;
    }

    /**
     * Relit le DERNIER code {@code §} du nom (même algorithme que l'ancien
     * {@code GlintColors.parseColorCode}) : c'est celui du suffixe de rang, donc
     * la couleur du grade. Renvoie 0 si le nom n'en porte aucun.
     *
     * <p><b>Limite connue (héritée) :</b> {@code 0} sert à la fois de « pas de
     * code couleur » et de valeur du noir pur. Un rang {@code §0} retombe donc sur
     * le glint violet vanilla, exactement comme dans l'ancien GlintColors. Les
     * rangs sombres réels ({@code §8} = 0x555555) sont teintés normalement.
     */
    public static int parseColorCode(String s) {
        if (s == null) return 0;
        for (int i = s.length() - 2; i >= 0; i--) {
            if (s.charAt(i) == '\u00a7') {
                Integer rgb = CODE_TO_RGB.get(Character.toLowerCase(s.charAt(i + 1)));
                if (rgb != null) return rgb;
            }
        }
        return 0;
    }

    /** Repli « thème d'enchantement » : le plus haut niveau, départage par ID. */
    private static int themeColor(Map<Enchantment, Integer> enchants) {
        int best = 0;
        int bestLevel = -1;
        String bestId = null;
        for (Map.Entry<Enchantment, Integer> e : enchants.entrySet()) {
            Enchantment ench = e.getKey();
            if (ench == null) continue;
            String id;
            try {
                var rl = deepluckyblock.util.DeepEnchant.getKeySafe(ench);
                if (rl == null) continue;
                id = rl.toString();
            } catch (Throwable t) {
                continue;
            }
            int lvl = e.getValue() == null ? 0 : e.getValue();
            int color = DeepGlintColor.resolve(id, lvl);
            if (color == 0xFFFFFFFF) continue;                 // pas de thème
            if (lvl > bestLevel || (lvl == bestLevel && (bestId == null || id.compareTo(bestId) < 0))) {
                best = color;
                bestLevel = lvl;
                bestId = id;
            }
        }
        return best;
    }

    // =======================================================================
    // Couleur courante, pour les mixins de rendu (contrat du mod d'origine)
    // =======================================================================
    private static int current = 0;
    private static int currentGradient = 0;
    private static int currentGradientMode = 0;

    /** T311-GLINT-INTENSE : true uniquement pendant la fenêtre active d'attaque/tir/impact. */
    private static boolean currentIntense = false;

    /** T324-GLINT-TIERS : palier de visibilité courant (1..20). */
    private static int currentTier = DEFAULT_GLINT_TIER;

    /** T339-WORN-ARMOR-GLINT : true uniquement pendant le rendu 3D d'une armure portée issue du Lucky Block (+2 crans une fois portée, sans toucher au rendu item). */
    private static boolean currentWornArmorBoost = false;

    /**
     * T349-GLINT-UNIFORM : emplacement en cours de rendu. Le modèle de plastron couvre beaucoup plus de
     * surface (torse + épaules + bras) que des bottes : à réglage identique il paraissait nettement plus
     * lumineux. On compense donc par emplacement pour que TOUTES les pièces brillent pareil.
     */
    private static net.minecraft.world.entity.EquipmentSlot currentWornSlot = null;

    /** Facteur de compensation de luminosité du glint porté, par emplacement. */
    public static float currentWornSlotFactor() {
        if (currentWornSlot == null) return 1.0f;
        return switch (currentWornSlot) {
            case CHEST -> 0.74f;   // le plastron expose ~2x plus de surface que les autres pièces
            case LEGS -> 0.88f;
            case HEAD -> 0.94f;
            case FEET -> 1.0f;
            default -> 1.0f;
        };
    }

    /** Suffixe de cache du glint porté (l'emplacement change la texture générée). */
    public static String currentWornSlotTag() {
        return currentWornSlot == null ? "-" : currentWornSlot.getName().substring(0, 1).toUpperCase();
    }

    public static int currentRgb() { return current; }
    public static int currentGradientRgb() { return currentGradient; }
    /** 0 = vertical ; 1 = roue angulaire continue. */
    public static int currentGradientMode() { return currentGradientMode; }

    public static boolean isCurrentIntense() { return currentIntense; }

    public static int currentTier() { return currentTier; }

    public static boolean isCurrentWornArmorBoost() { return currentWornArmorBoost; }

    public static void capture(ItemStack stack) {
        int v = auraColor(stack);
        applySmoothGlint(stack, v, false);
        currentIntense = false;
        currentTier = glintTier(stack);
        currentWornArmorBoost = false;
        currentWornSlot = null;
        if (DEBUG && stack != null && !stack.isEmpty()) {
            log("capture -> #" + Integer.toHexString(v) + " tier=" + currentTier);
        }
    }

    private static void applySmoothGlint(ItemStack stack, int target, boolean armorSlot) {
        current = DeepGlintColor.smoothGlint(stack, target, armorSlot);
        // T558-GLINT-UNE-SEULE-TEINTE :
        //   « je vois du violet, du bleu, du blanc, du noir en meme temps sur un
        //   item » -- et c'etait exact. smoothGlintAccent() renvoyait une SECONDE
        //   couleur, et la texture de glint etait peinte avec les deux ; les modes
        //   de degrade (ombre, vide, chaos) en melangeaient jusqu'a quatre.
        //   Le dev veut UNE teinte, qui s'intensifie. On ne teint donc plus qu'avec
        //   la couleur choisie : l'accent prend la meme valeur, et le mode de
        //   degrade n'interpole plus rien (voir plus bas).
        currentGradient = current;
        // T558-GLINT-UNE-SEULE-TEINTE (suite) : la « respiration » reintroduisait
        // une SECONDE couleur par frame (breatheAccent) ; les modes Ombre, Vide et
        // Chaos en melangeaient jusqu'a quatre d'un coup. Tout cela est retire :
        // une teinte, tiree une fois, et rien d'autre. La variation de puissance
        // vient du palier (4 -> 18), pas de la teinte.
        currentGradientMode = 0;
    }

    /**
     * T310/T311-GLINT-INTENSE : Capture la couleur du glint avec surcharge temporaire
     * HAUTE INTENSITÉ pendant l'action active (frappe en mêlée, tir arc/arbalète/trident ou
     * impact sur armure portée), puis retour immédiat à la couleur ET à l'intensité
     * normales ({@link #auraColor(ItemStack)}) dès que {@code activeAction} repasse à {@code false}.
     */
    public static void captureWithFlash(ItemStack stack, boolean activeAction,
                                        int cycleIndex, boolean defensiveArmor) {
        int base = auraColor(stack);
        int tier = glintTier(stack);
        boolean wornBoost = defensiveArmor && isLuckyBlockArmor(stack);
        if (ACTIVE_SWING_FLASH && activeAction && stack != null && !stack.isEmpty()) {
            // Respecte explicitement /glint clear (ENCHANTMENT_GLINT_OVERRIDE == false)
            Boolean override = stack.get(net.minecraft.core.component.DataComponents.ENCHANTMENT_GLINT_OVERRIDE);
            if (!Boolean.FALSE.equals(override)) {
                int flash = DeepGlintColor.resolveActiveFlash(stack, cycleIndex, defensiveArmor);
                int chosen = (flash != 0) ? flash : base;
                if (chosen != 0) {
                    // T351-SMOOTH-GLINT : on rejoint la teinte d'éclat en douceur (jamais de saut brutal).
                    applySmoothGlint(stack, chosen, defensiveArmor);
                    currentIntense = true;
                    currentTier = tier;
                    currentWornArmorBoost = wornBoost;
                    if (DEBUG) {
                        log("captureWithFlash (INTENSE) -> #" + Integer.toHexString(chosen)
                                + " (retour prévu -> #" + Integer.toHexString(base) + ")");
                    }
                    return;
                }
            }
        }
        // T351-SMOOTH-GLINT : retour à la couleur de base également progressif.
        applySmoothGlint(stack, base, defensiveArmor);
        currentIntense = false;
        currentTier = tier;
        currentWornArmorBoost = wornBoost;
        if (DEBUG && stack != null && !stack.isEmpty()) {
            log("capture -> #" + Integer.toHexString(base) + " tier=" + tier);
        }
    }

    /**
     * T333-UNIQUE-CONTEXTUAL-GLOW : Active le glint intense uniquement si au moins un
     * enchantement de {@code stack} voit sa condition contextuelle unique remplie sur {@code wearer}
     * (et garde le glint de grade pur et stable sur tous les mobs).
     */
    public static void captureContextual(net.minecraft.world.entity.LivingEntity wearer,
                                         ItemStack stack, boolean defensiveArmor) {
        captureContextual(wearer, stack, defensiveArmor, null);
    }

    public static void captureContextual(net.minecraft.world.entity.LivingEntity wearer,
                                         ItemStack stack, boolean defensiveArmor,
                                         net.minecraft.world.entity.EquipmentSlot slot) {
        currentWornSlot = slot;
        int base = auraColor(stack);
        // T556-GLINT-RAMP : le palier affiche suit l'appui (2 -> 18) ; hors appui,
        // il revient a 2. Le palier NBT de /glint reste une valeur de reference
        // pour les commandes, mais l'enchantement ne depend plus d'elle.
        int tier = rampedTier(stack);
        boolean wornBoost = defensiveArmor && isLuckyBlockArmor(stack);
        if (ACTIVE_SWING_FLASH && wearer != null && stack != null && !stack.isEmpty()) {
            Boolean override = stack.get(net.minecraft.core.component.DataComponents.ENCHANTMENT_GLINT_OVERRIDE);
            if (!Boolean.FALSE.equals(override)) {
                int flash = DeepGlintColor.resolveContextualFlash(wearer, stack, defensiveArmor);
                if (flash != 0) {
                    // T351-SMOOTH-GLINT : glint contextuel lissé, transition progressive uniquement.
                    applySmoothGlint(stack, flash, defensiveArmor);
                    currentIntense = true;
                    currentTier = tier;
                    currentWornArmorBoost = wornBoost;
                    return;
                }
            }
        }
        // T351-SMOOTH-GLINT : retour à la couleur de base également progressif.
        applySmoothGlint(stack, base, defensiveArmor);
        currentIntense = false;
        currentTier = tier;
        currentWornArmorBoost = wornBoost;
    }

    public static void clear() {
        current = 0;
        currentGradient = 0;
        currentGradientMode = 0;
        currentIntense = false;
        currentTier = DEFAULT_GLINT_TIER;
        currentWornArmorBoost = false;
        currentWornSlot = null;
    }

    // =======================================================================
    private static long lastLog = 0;

    private static void log(String msg) {
        if (!DEBUG) return;
        long now = System.currentTimeMillis();
        if (now - lastLog < 300) return;   // throttle ~3/s
        lastLog = now;
        deepluckyblock.util.DebugLog.out("[AURA] " + msg);
    }
}
