package deepluckyblock.enchantments;

import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ElytraItem;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.ShieldItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TieredItem;
import net.minecraft.world.item.TridentItem;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.ItemEnchantments;

import deepluckyblock.util.DeepNbt;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * T342 + T343-VOXEL-3D-FIX : Catalogue complet des 30 effets visuels uniques d'armes en style
 * 100 % Minecraft (mini-pixels / cubes voxels 3D) couvrant l'intégralité des enchantements
 * d'épées, haches, tridents, arcs, arbalètes, faux (houes) et gantelets d'arts martiaux.
 */
public enum WeaponVisualEffectId {

    // === I. TRANCHANT, ALLONGE, ÉCHO & EXÉCUTION (1..5) ===
    RAZOR_GLEAM(1,  Category.EDGE_SHARP, 35, true, DeepElement.METAL),
    SUPREME_PRISM_EDGE(2,  Category.EDGE_SHARP, 85, true, DeepElement.METAL),
    SPECTRAL_REACH(3,  Category.SPECIAL,    62, true, DeepElement.SHADOW),
    STORMCALL_JUDGMENT(4,  Category.SPECIAL,    68, true, DeepElement.THUNDER),
    GUILLOTINE_CLEAVE(5,  Category.SPECIAL,    80, false, DeepElement.BLOOD),

    // === II. COUPS CRITIQUES AMÉLIORÉS (6..8) ===
    GOLDEN_CRIT_STAR(6,  Category.CRIT,       52, true, DeepElement.LIGHT),
    FOCUSED_BULLSEYE(7,  Category.CRIT,       64, true, DeepElement.METAL),
    MJOLNIR_HAMMERFALL(8,  Category.CRIT,       88, true, DeepElement.THUNDER),

    // === III. SANG, VAMPIRISME & CARNAGE (9..12) ===
    DRIPPING_BLOOD_EDGE(9,  Category.BLOOD,      66, false, DeepElement.BLOOD),
    CRIMSON_SIPHON(10, Category.BLOOD,      84, false, DeepElement.BLOOD),
    VITAL_TRANSFUSION(11, Category.BLOOD,      60, true, DeepElement.BLOOD),
    CARNAGE_BERSERK(12, Category.BLOOD,      86, false, DeepElement.BLOOD),

    // === IV. ÉLÉMENTS, EFFETS À DISTANCE & GRANDIOSES (13..30) ===
    MOLTEN_FIRE_WAVE(13, Category.ELEMENT, 58, true, DeepElement.FIRE),
    SOUL_FIRE_CRESCENT(14, Category.ELEMENT, 76, true, DeepElement.FIRE),
    BRIMSTONE_METEOR(15, Category.ELEMENT, 92, true, DeepElement.FIRE),
    CHAIN_VOLT_ARC(16, Category.ELEMENT, 87, true, DeepElement.THUNDER),
    HYDRO_TIDAL_SURGE(17, Category.ELEMENT, 60, true, DeepElement.WATER),
    ABYSSAL_MAELSTROM(18, Category.ELEMENT, 89, true, DeepElement.WATER),
    PERMAFROST_RIME(19, Category.ELEMENT, 56, true, DeepElement.WATER),
    VENOM_BRIAR_FANG(20, Category.ELEMENT, 63, false, DeepElement.POISON),
    SEISMIC_TECTONIC(21, Category.ELEMENT, 82, false, DeepElement.EARTH),
    ZEPHYR_WIND_LANCE(22, Category.ELEMENT, 67, true, DeepElement.WIND),
    SERAPH_SKY_PILLAR(23, Category.ELEMENT, 96, true, DeepElement.LIGHT),
    WITHER_SHADOW_RIFT(24, Category.ELEMENT, 78, false, DeepElement.SHADOW),
    ASTRAL_STAR_LANCE(25, Category.RANGED, 93, true, DeepElement.LIGHT),
    VOID_WARP_SPHERE(26, Category.RANGED, 85, true, DeepElement.VOID),
    DRAGON_CHAOS_PRISM(27, Category.RANGED, 90, true, DeepElement.VOID),
    CHRONO_ETERNAL_HALO(28, Category.SPECIAL, 79, true, DeepElement.LIGHT),
    WARLORD_RALLY_SIGIL(29, Category.SPECIAL, 91, true, DeepElement.EARTH),
    ANNIHILATING_ARC(30, Category.SPECIAL, 95, true, DeepElement.METAL),

    // === VII. T352-ELEMENT-COMPLET : 3e animation des familles qui n'en avaient que deux,
    // et les 3 signatures du nouveau élément CHAOS (sombre + multicolore) ===
    /** #31 Bois : mâchoire de ronces qui se referme autour de la cible (vert sombre). */
    THORN_MAW_ROOT(31, Category.ELEMENT, 71, false, DeepElement.WOOD),
    /** #32 Terre : main de colosse complète, cinq doigts articulés puis effritement. */
    TITAN_GRASP(32, Category.ELEMENT, 72, false, DeepElement.EARTH),
    /**
     * #41 Vent : tempête de sable — jupe de dune, trois bras spiralés, rubans et grains.
     * T374-WIND-REFONTE : la variante sort de l'archive Terre et prend son propre moteur
     * ({@code WindSignatureVfx}); elle reste hors rotation pour ne pas modifier les familles existantes.
     */
    SANDSTORM_DUNE(41, Category.ELEMENT, 72, false, DeepElement.WIND),
    /** #33 Ombre : éclipse — disque noir, voile et triple griffure (palette violet/noir T373). */
    ECLIPSE_VEIL(33, Category.ELEMENT, 74, false, DeepElement.SHADOW),
    /** #34 Vide : faille verticale qui aspire la lumière, puis se referme (gris/noir T373). */
    NULL_RIFT_FISSURE(34, Category.ELEMENT, 77, true, DeepElement.VOID),
    /** #35 Chaos : boucle kaléidoscopique multicolore sur base noire. */
    CHAOS_KALEIDO_LOOP(35, Category.SPECIAL, 83, true, DeepElement.CHAOS),
    /** #36 Chaos : sphère d'entropie — trois cercles orthogonaux qui changent de teinte. */
    ENTROPY_SPHERE(36, Category.SPECIAL, 87, true, DeepElement.CHAOS),
    /** #37 Chaos : déchirure du big bang — cœur blanc aveuglant, rayons bariolés, anneau noir. */
    BIG_BANG_SCAR(37, Category.SPECIAL, 96, true, DeepElement.CHAOS),
    /**
     * #46 Chaos : cascade de bifurcation — la carte logistique rendue visible. Une nappe
     * qui se dédouble, 1 → 2 → 4 → 8 → 16, puis se brouille. Soixante-trois coups de plus
     * en plus nombreux, de plus en plus faibles, de plus en plus rapprochés.
     */
    FEIGENBAUM_CASCADE(46, Category.SPECIAL, 88, true, DeepElement.CHAOS),
    /**
     * #47 Chaos : le grain de trop — un tas de sable critique. Sept secondes où rien ne
     * semble arriver, puis UNE avalanche. L'exact contraire de la cascade.
     */
    SANDPILE_CRITICAL(47, Category.SPECIAL, 92, true, DeepElement.CHAOS),

    // === VIII. T352b-SPLIT-ELEMENTS : Bois (brun) et Poison (vert foncé) sont désormais deux
    // familles distinctes -> chacune doit avoir ses 3 grosses animations uniques.
    /** #38 Bois : sève vive — éclats d'écorce qui éclosent en pousses, sève ambrée (brun). */
    VERDANT_SAP_BLOOM(38, Category.ELEMENT, 73, false, DeepElement.WOOD),
    /**
     * #43 Bois : l'éveil de la futaie — une seconde essence, plus large et plus basse que
     * l'arbre sacré, qui déploie sa ramure puis lâche une pluie de feuilles et de sève.
     *
     * <p>Créée le 13 novembre 2026 : le Bois n'avait que deux signatures propres, sa
     * troisième entrée historique étant ZEPHYR_WIND_LANCE, c'est-à-dire la lance de VENT.
     * En rendant cette lance à son élément (v1.5), la rotation du Bois était tombée à deux
     * animations. Celle-ci la ramène à trois, cette fois avec du bois pour de bon.</p>
     */
    WILDWOOD_AWAKENING(43, Category.ELEMENT, 74, false, DeepElement.WOOD),
    /** #39 Poison : voile de miasme — nuage vert sombre en pixels, rampe de spores. */
    MIASMA_SHROUD(39, Category.ELEMENT, 69, false, DeepElement.POISON),
    /** #40 Poison : nova venimeuse — 10 aiguillons qui jaillissent puis retombent. */
    PLAGUE_NOVA(40, Category.ELEMENT, 81, false, DeepElement.POISON),
    /**
     * #42 Vent : œil du cyclone — deux entonnoirs contra-rotatifs, anneau de calme et débris.
     * Troisième signature du vent, déclarée <b>en fin d'énumération</b> pour ne décaler aucun
     * {@code ordinal()} existant (ils servent de sel de rendu). Démontrable par {@code /dlbvfx},
     * prête pour un futur enchantement : aucun enchantement ne la déclenche aujourd'hui.
     */
    TEMPEST_EYE(42, Category.ELEMENT, 74, false, DeepElement.WIND),
    /**
     * #44 Vide : porte d'horizon — un tore posé au sol, sa membrane en spirale, un second
     * tore incliné deux blocs plus haut, et des fragments de monde qui tombent dans l'un
     * pour ressortir de l'autre.
     *
     * <p>Créée le 4 novembre 2026 avec {@link #CHAIN_COLLAPSE} : le Vide n'avait que trois
     * signatures là où le Sang en a cinq. Celle-ci est la seule forme <b>fermée à trou</b>
     * de la famille — une sphère n'a pas d'autre côté, un anneau si.</p>
     */
    HORIZON_GATE(44, Category.ELEMENT, 79, true, DeepElement.VOID),
    /**
     * #45 Vide : effondrement en chaîne — un seul corps est amorcé, il implose au bout de
     * son compte à rebours, et l'implosion amorce le corps vivant le plus proche, qui
     * implose à son tour. La chaîne court de victime en victime, chaque maillon frappant
     * plus fort et plus vite que le précédent.
     *
     * <p><b>Remplace la « constellation nulle » du 4 novembre 2026</b>, dont la trame de
     * sept nœuds et onze arêtes ne se lisait ni comme une constellation ni comme un lien :
     * des fils épais et des positions inventées, pour une mécanique (lier) déjà couverte par
     * la Sphère.</p>
     *
     * <p>Seule signature <b>SÉQUENTIELLE</b> du mod : les quatre autres du Vide traitent
     * leurs victimes en parallèle, celle-ci les traite l'une après l'autre et laisse la
     * victime courante désigner la suivante. Sa puissance dépend donc de la <b>densité et de
     * l'espacement</b> des ennemis, et non de leur nombre brut.</p>
     */
    CHAIN_COLLAPSE(45, Category.ELEMENT, 82, true, DeepElement.VOID);

    public enum Category {
        EDGE_SHARP,
        CRIT,
        BLOOD,
        ELEMENT,
        RANGED,
        SPECIAL
    }

    public record ResolvedLayer(WeaponVisualEffectId effect, int level) {}

    /**
     * T350-ELEMENT-ORDER : trie les couches pour que les animations « se suivent » de façon cohérente.
     * L'effet dominant (plus haute priorité) reste en couche 0 — c'est lui qui définit l'animation
     * principale et la couleur de l'arme — puis toutes les autres couches sont regroupées par famille
     * élémentaire, ce qui supprime l'impression que les effets sortent « n'importe quand ».
     */
    public static void sortByElement(List<ResolvedLayer> layers) {
        if (layers == null || layers.size() < 2) return;
        int bestPriority = Integer.MIN_VALUE;
        for (ResolvedLayer l : layers) {
            bestPriority = Math.max(bestPriority, l.effect().priority);
        }
        final int top = bestPriority;
        layers.sort(Comparator
                .comparingInt((ResolvedLayer l) -> (l.effect().priority == top) ? 0 : 1)
                .thenComparingInt(l -> l.effect().element.ordinal())
                .thenComparingInt(l -> -l.effect().priority));
    }

    public final int id;
    public final Category category;
    public final int priority;
    public final boolean additive;
    /** T350-ELEMENT-FAMILIES : famille élémentaire (couleur + ordre + ambiance). */
    public final DeepElement element;
    /** Les trois rôles chromatiques reprennent exactement la famille de l'effet. */
    public final int primaryRgb;
    public final int secondaryRgb;
    public final int highlightRgb;

    WeaponVisualEffectId(int id, Category category, int priority, boolean additive,
                         DeepElement element) {
        this.id = id;
        this.category = category;
        this.priority = priority;
        this.additive = additive;
        this.element = element;
        // T374-PALETTE-LOCK : aucun RGB individuel ne fuit dans une animation d'élément.
        this.primaryRgb = element.primary;
        this.secondaryRgb = element.secondary;
        this.highlightRgb = element.highlight;
    }

    public DeepElement element() {
        return element;
    }

    private static final WeaponVisualEffectId[] BY_ID = new WeaponVisualEffectId[64];
    private static final Map<String, WeaponVisualEffectId> ENCHANT_MAP = new HashMap<>(256);
    private static final Map<String, WeaponVisualEffectId> GAUNTLET_MAP = new HashMap<>(24);

    static {
        for (WeaponVisualEffectId v : values()) {
            BY_ID[v.id] = v;
        }

        // #01 Reflet d'Acier Affûté
        register(RAZOR_GLEAM, "sharp_edge", "reinforced_sharpness", "new_edge", "sickle_damage",
                "haste_surge", "haste_continuation", "minecraft:sharpness", "minecraft:impaling",
                "minecraft:power", "minecraft:piercing", "minecraft:quick_charge", "minecraft:efficiency");
        // #02 Prisme Diamant Suprême
        register(SUPREME_PRISM_EDGE, "advanced_sharpness", "sharpened_sharpness", "ultra_sharpness",
                "extreme_sharpness", "supreme_sharpness", "peerless");
        // #03 Allonge Fantôme
        // Extension ne porte ni signature de combat ni degats additionnels (T563).
        register(SPECTRAL_REACH, "titans_grasp", "heavy_range", "short_reach");
        // #04 Double Rémanence d'Écho
        register(STORMCALL_JUDGMENT, "echo_strike", "combo_slash", "swift_strike", "duelists_mastery",
                "instant_shot", "ricochet", "bounce", "minecraft:multishot");
        // #05 Fil d'Exécution & Guillotine
        register(GUILLOTINE_CLEAVE, "guillotine", "decapitation", "beheading", "desperate_kill", "reapers_scythe");

        // #06 Étoile Critique Dorée
        register(GOLDEN_CRIT_STAR, "minor_crit_rate", "crit_rate", "minor_crit_amplifier", "crit_amplifier");
        // #07 Réticule Critique Focalisé
        register(FOCUSED_BULLSEYE, "focused_crit", "focused_ambush", "sense", "marked_prey",
                "point_blank_shot", "ranger");
        // #08 Surcharge Cyber-Critique
        register(MJOLNIR_HAMMERFALL, "overclocked_crit", "overcharge");

        // #09 Lame Sanglante Goutte-à-Goutte
        register(DRIPPING_BLOOD_EDGE, "blood_edge", "bloodthirst", "bloodthirsty", "predators_scent", "lingering_skewer");
        // #10 Siphon Vampirique Artériel
        register(CRIMSON_SIPHON, "blood_drinkers_edge", "leech", "devour", "blood_pact", "transfer", "soul_sacrifice_slash");
        // #11 Transfusion Vitale
        register(VITAL_TRANSFUSION, "blood_transfusion", "curse_of_mercy", "toy");
        // #12 Bain de Sang & Furie Berserk
        register(CARNAGE_BERSERK, "mass_slaughter", "berserk", "brutal", "battle_scarred", "battle_hardened", "retaliation");

        // #13 Couronne de Braise & Balayage Ardent
        register(MOLTEN_FIRE_WAVE, "fiery_sweep", "sweeping_fire", "sweeping_burn_slash", "blazing_trauma",
                "scorching_prongs", "blazing_arrow", "torch", "flint_heart", "nether_corrosion",
                "minecraft:fire_aspect", "minecraft:flame");
        // #14 Flamme d'Âme Turquoise
        register(SOUL_FIRE_CRESCENT, "blazing_soul_sweep", "blaze_sanctuary", "soul_reaping_sickle", "soul_bound");
        // #15 Déflagration Soufrée & Météore
        register(BRIMSTONE_METEOR, "brimstone", "meteor", "meteoric_slam");
        // #16 Arcs Voltaïques & Chaîne d'Éclairs
        register(CHAIN_VOLT_ARC, "thundercall_pact", "chain_lightning", "thunderstruck", "storm_strike",
                "elemental_chain", "curse_of_the_lightning_rod", "minecraft:channeling");
        // #17 Courant Marin & Choc Hydro
        register(HYDRO_TIDAL_SURGE, "hydro_shock", "ocean_current", "sea_pogo", "water_arrow", "dry_arrow", "minecraft:riptide");
        // #18 Maelström des Abysses
        register(ABYSSAL_MAELSTROM, "abyssal_undertow", "tidecaller", "harpoon", "grapple", "curse_of_the_depths");
        // #19 Givre Cristallin
        register(PERMAFROST_RIME, "heavy_slow_hit", "sluggish_weakness", "suppression_shot", "weakness_trauma",
                "weakness_wound", "exhaustion", "sighing_strike", "blunt", "weak_force", "minecraft:silk_touch");
        // #20 Croc Venimeux & Ronces
        register(VENOM_BRIAR_FANG, "poison_fang", "poison_scar", "poison_arrow", "briar_arrow",
                "minecraft:bane_of_arthropods");
        // #21 Onde Tellurique & Brise-Géant
        register(SEISMIC_TECTONIC, "seismic_strike", "giant_slayer", "titan_slayer", "guard_breaker", "mighty_strike",
                "heavy_impact", "dive_strike", "minor_dive_strike", "disarm", "interrupting_strike",
                "curse_of_tremor", "lumberjack", "tree_felling", "minecraft:knockback", "minecraft:punch");
        // #22 Lance Éolienne & Rafale Céleste
        register(ZEPHYR_WIND_LANCE, "wind_lance", "peregrine", "recoil_launch", "fan_volley", "scatter",
                "whisper", "string_snap");
        // #42 Œil du cyclone (vent) : aucun enchantement ne le déclenche encore, mais la commande
        // de test doit pouvoir le nommer comme les autres signatures.
        register(TEMPEST_EYE, "tempest", "tempete", "cyclone", "whirlwind", "eye_of_the_storm");
        // #23 Jugement du Séraphin
        register(SERAPH_SKY_PILLAR, "seraphs_judgment", "minecraft:smite");
        // #24 Lame Flétrie & Chasse d'Ombre
        register(WITHER_SHADOW_RIFT, "wither_blade", "wither_edge", "shadow_hunt", "stealth_ambush", "stealth_hunter",
                "fear", "agony_breaker", "cursed_blade", "transfer_misfortune", "undead_curse", "nether_curse",
                "overworld_curse", "end_corrosion", "minecraft:vanishing_curse");
        // #25 Percée Astrale & Tir Laser
        register(ASTRAL_STAR_LANCE, "astral_pierce", "sniper", "tracer_shot", "homing", "minecraft:infinity");
        // #26 Distorsion Spatiale & Singularité
        register(VOID_WARP_SPHERE, "warp", "teleport_arrow", "swap_arrow", "phasing_bolts", "wraith_arrow",
                "enemy_attractor", "zero_gravity_shot", "retrieval", "sincere_loyalty",
                "inverted_arrows", "curse_of_the_hostile_boomerang", "minecraft:loyalty");
        // #27 Souffle Draconique & Chaos Prismatique (le dragon reste dans la famille Vide)
        register(DRAGON_CHAOS_PRISM, "dragons_breath_arrow");

        // === T352-ELEMENT-COMPLET : 3es animations + signatures du CHAOS ===
        // #31 Bois
        register(THORN_MAW_ROOT, "thorn_maw", "briar_cage", "rooted_grasp", "overgrowth");
        // #32 Terre : les anciens déclencheurs de tempête utilisent désormais Titan's Grasp.
        register(TITAN_GRASP, "sandstorm", "dune_surge", "dust_devil", "sahara_wrath", "titan_grasp");
        // T410-SKILLS : six signatures n'avaient aucun enchantement porteur, donc aucun moyen
        // d'arriver sur une arme et aucune competence possible. On leur en donne un, de meme
        // nom que la signature. Sandstorm Dune cesse d'etre une archive inactive.
        register(SANDSTORM_DUNE, "sandstorm_dune");
        register(VERDANT_SAP_BLOOM, "verdant_sap_bloom");
        register(WILDWOOD_AWAKENING, "wildwood_awakening");
        register(MIASMA_SHROUD, "miasma_shroud");
        register(PLAGUE_NOVA, "plague_nova");
        // #33 Ombre
        register(ECLIPSE_VEIL, "eclipse_veil", "nightfall", "umbral_veil", "blackout");
        // #34 Vide
        register(NULL_RIFT_FISSURE, "null_rift", "fissure", "nullification", "unmaking");
        // #44-#45 Vide (T389) : la porte et la chaîne portent la rotation du Vide à cinq.
        register(HORIZON_GATE, "horizon_gate", "event_horizon", "void_gate", "singularity_gate");
        // Les alias historiques de la trame restent branchés : une arme déjà tirée avec
        // `null_lattice` doit continuer de jouer quelque chose plutôt que de ne rien jouer.
        register(CHAIN_COLLAPSE, "chain_collapse", "null_lattice", "void_lattice",
                "entanglement", "null_web", "cascade");
        // #35-#37 Chaos (les 4 nouveaux enchantements + l'historique `chaos`)
        register(CHAOS_KALEIDO_LOOP, "chaos_entropy", "chaos", "kaleidoscope");
        register(ENTROPY_SPHERE, "chaos_nexus", "entropy_sphere", "discord");
        register(BIG_BANG_SCAR, "chaos_rupture", "prismatic_brand", "chaos_cataclysm");
        // #46-#47 T402 : le Chaos rejoint le Sang et le Vide a cinq signatures.
        register(FEIGENBAUM_CASCADE, "feigenbaum_cascade", "bifurcation", "chaos_cascade");
        register(SANDPILE_CRITICAL, "sandpile_critical", "criticality", "chaos_avalanche");
        // #28 Aiguille Temporelle & Lame Éternelle
        register(CHRONO_ETERNAL_HALO, "chrono_mending", "basic_chrono_mending", "basic_mending",
                "eternal", "promising_blade", "delay", "unbreakable", "recycle", "minecraft:mending", "minecraft:unbreaking");
        // #29 Sceau de Commandement Martial
        register(WARLORD_RALLY_SIGIL, "army_summon", "summon_army", "leader", "cavalier", "lone_wolf",
                "plunder_wealth", "food_power_strike", "minecraft:looting", "minecraft:fortune");
        // #30 Déchirure Annihilatrice
        register(ANNIHILATING_ARC, "annihilating_sweep", "sweeping_slash", "sweeping_strike", "sweeping_enhancement",
                "reinforced_sweeping", "sickle_slash", "explosive_return", "minecraft:sweeping_edge");

        // Arts martiaux mains nues (plastrons gantelets)
        GAUNTLET_MAP.put("straight_punch_gauntlet", RAZOR_GLEAM);
        GAUNTLET_MAP.put("iron_fist_gauntlet", SEISMIC_TECTONIC);
        GAUNTLET_MAP.put("diamond_shard_gauntlet", SUPREME_PRISM_EDGE);
        GAUNTLET_MAP.put("focused_punch_gauntlet", FOCUSED_BULLSEYE);
        GAUNTLET_MAP.put("flurry_gauntlet", STORMCALL_JUDGMENT);
        GAUNTLET_MAP.put("blazing_fist_gauntlet", MOLTEN_FIRE_WAVE);
        GAUNTLET_MAP.put("frost_palm_gauntlet", PERMAFROST_RIME);
        GAUNTLET_MAP.put("thunder_palm_gauntlet", CHAIN_VOLT_ARC);
        GAUNTLET_MAP.put("venom_claw_gauntlet", VENOM_BRIAR_FANG);
        GAUNTLET_MAP.put("blood_claw_gauntlet", CRIMSON_SIPHON);
        GAUNTLET_MAP.put("shockwave_palm_gauntlet", ANNIHILATING_ARC);
        GAUNTLET_MAP.put("chi_strike_gauntlet", SERAPH_SKY_PILLAR);
    }

    private static void register(WeaponVisualEffectId effect, String... keys) {
        for (String k : keys) {
            ENCHANT_MAP.put(k, effect);
        }
    }

    public static WeaponVisualEffectId byId(int id) {
        return (id >= 1 && id < BY_ID.length) ? BY_ID[id] : null;
    }

    /**
     * T346-VFX-TEST : clés d'enchantement d'arme ({@code namespace:path}) qui déclenchent cet effet.
     * Sert à la commande de test {@code /dlbvfx give} pour fabriquer l'arme correspondante.
     */
    public static List<String> enchantKeysFor(WeaponVisualEffectId fx) {
        List<String> out = new ArrayList<>();
        if (fx == null) return out;
        for (Map.Entry<String, WeaponVisualEffectId> e : ENCHANT_MAP.entrySet()) {
            if (e.getValue() == fx) {
                String k = e.getKey();
                out.add(k.indexOf(':') >= 0 ? k : "deep_lucky_block:" + k);
            }
        }
        out.sort(Comparator.naturalOrder());
        return out;
    }

    /** T346-VFX-TEST : clés d'enchantement de gantelet (plastron, mains nues) mappées sur cet effet. */
    public static List<String> gauntletKeysFor(WeaponVisualEffectId fx) {
        List<String> out = new ArrayList<>();
        if (fx == null) return out;
        for (Map.Entry<String, WeaponVisualEffectId> e : GAUNTLET_MAP.entrySet()) {
            if (e.getValue() == fx) {
                out.add("deep_lucky_block:" + e.getKey());
            }
        }
        out.sort(Comparator.naturalOrder());
        return out;
    }

    public static WeaponVisualEffectId forEnchantmentLocation(ResourceLocation loc) {
        if (loc == null) return null;
        // T350-CURSE-NO-FX : aucune malédiction ne déclenche de VFX ni de glint custom.
        if (DeepElement.isCursePath(loc.getPath())) return null;
        if ("deep_lucky_block".equals(loc.getNamespace())) {
            return ENCHANT_MAP.get(loc.getPath());
        }
        return ENCHANT_MAP.get(loc.toString());
    }

    /** Vrai si l'item est une arme (épée, hache, trident, masse, arc, arbalète, faux/houe ou arme moddée). */
    public static boolean isWeaponItem(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return false;
        Item item = stack.getItem();
        if (item instanceof EnchantedBookItem
                || item instanceof ArmorItem
                || item instanceof ElytraItem
                || item instanceof ShieldItem) {
            return false;
        }
        if (item instanceof SwordItem
                || item instanceof AxeItem
                || item instanceof TridentItem
                || item instanceof MaceItem
                || item instanceof HoeItem
                || item instanceof ProjectileWeaponItem
                || item instanceof BowItem
                || item instanceof CrossbowItem) {
            return true;
        }
        return item instanceof TieredItem;
    }

    /** Résout les effets visuels de gantelet lorsque le porteur frappe à mains nues. */
    /**
     * T445 — LE GANTELET NE LANCE PLUS D'ANIMATION DE COMPETENCE.
     *
     * <p>Cette methode lisait les enchantements du PLASTRON et les traduisait en animations
     * de signature par {@code GAUNTLET_MAP} : {@code iron_fist_gauntlet} jouait
     * {@code SEISMIC_TECTONIC}, {@code blood_claw_gauntlet} jouait {@code CRIMSON_SIPHON},
     * et tout chemin contenant simplement « gauntlet » retombait sur la faille sismique.
     * C'est le meme defaut que la table d'alias des armes, pose sur l'armure : un
     * enchantement y menait a une competence.</p>
     *
     * <p>Le poing nu ne joue donc plus de signature. Les enchantements de gantelet gardent
     * tout leur JEU — degats, effets, cooldowns — qui ne passe pas par ici : seule
     * l'animation de competence qu'ils s'etaient appropriee disparait.</p>
     *
     * <p>{@code GAUNTLET_MAP} est conservee : {@code /dlbaudit} s'en sert pour lister les
     * correspondances, et la supprimer effacerait cette trace sans rien reparer de plus.</p>
     */
    public static List<ResolvedLayer> resolveBareHandGauntletLayers(LivingEntity entity, int maxLayers) {
        return List.of();
    }

    /**
     * T436-LOOT-ONLY : les effets de style ne s'approprient le rendu que si l'arme a été
     * DROPPÉE par le mod, quel que soit l'enchantement qui les déclenche.
     *
     * <p>Le loot du mod est très souvent une arme VANILLA portant des enchantements du mod :
     * c'est donc la provenance de l'ITEM qui décide, jamais le namespace de l'enchantement.
     * Une épée montée à l'enclume — même avec un enchantement du mod venu d'un livre — garde
     * ses particules vanilla. On ne dérange pas le gameplay vanilla.</p>
     *
     * <p>Ce filtre ne touche que le VISUEL : les effets de jeu des enchantements continuent
     * de s'appliquer partout où ils s'appliquaient.</p>
     */
    /**
     * T445 : arme a distance au sens de l'exception demandee — arc, arbalete, trident, et
     * toute arme a projectile moddee. Elles gardent leurs petites animations resolues par
     * alias ; ce sont les seules.
     */
    public static boolean estArmeADistance(ItemStack stack) {
        Item item = stack.getItem();
        return item instanceof BowItem
                || item instanceof CrossbowItem
                || item instanceof TridentItem
                || item instanceof ProjectileWeaponItem;
    }

    /**
     * T445 — SUR UNE ARME DE MELEE, SEULE LA COMPETENCE ACCORDEE S'ANIME.
     *
     * <p><b>Le defaut repare.</b> {@code resolveLayers} lisait les enchantements de l'arme
     * et les traduisait en animations par la table d'alias : 229 chemins, dont des
     * enchantements VANILLA ({@code minecraft:looting}, {@code minecraft:fortune},
     * {@code minecraft:mending}, {@code minecraft:sweeping_edge}...). Toute arme lootee
     * portant l'un d'eux s'appropriait l'animation d'une competence qu'elle n'avait pas.
     * Pire, le tri par priorite pouvait faire passer le calque d'un AUTRE element devant
     * celui de l'arme : une epee de feu prioritaire 76 jouait le sceau de terre prioritaire
     * 91. C'est exactement ce qui a ete signale, et ce n'etait pas un cas isole mais la
     * regle de fonctionnement.</p>
     *
     * <p><b>La regle posee.</b> Un enchantement est un enchantement, une compet est une
     * competence, et aucun des deux ne mene a l'autre. Le seul titre valable est la marque
     * {@code dlbSkillGranted}, posee par le tirage a 5 % du butin et par lui seul. Une arme
     * de melee sans competence accordee n'a donc plus AUCUNE animation de signature : ni
     * aura de lame, ni balafre, ni effet au coup porte. Une arme qui en a une ne joue que
     * celle-la, dans son propre element — un mauvais element n'est plus representable.</p>
     *
     * <p>Une seule couche est rendue, quel que soit {@code maxLayers} : il n'y a qu'une
     * competence par objet depuis T425, donc il n'y a qu'une chose a montrer.</p>
     */
    private static List<ResolvedLayer> calquesDeCompetenceAccordee(ItemStack stack, int maxLayers) {
        if (maxLayers <= 0) return List.of();
        // Lecture NBT simple d'abord : la grande majorite des armes n'a pas de competence,
        // et ce chemin est emprunte a chaque image par le rendu de la lame.
        if (WeaponSkill.grantedPath(stack) == null) return List.of();
        WeaponSkill.Found accordee = WeaponSkill.retainedFoundOn(stack);
        if (accordee == null) return List.of();
        WeaponVisualEffectId fx = accordee.entry().effect();
        if (fx == null) return List.of();
        return List.of(new ResolvedLayer(fx, Math.max(1, accordee.level())));
    }

    public static List<ResolvedLayer> resolveLayers(ItemStack stack, int maxLayers) {
        if (!isWeaponItem(stack)) return List.of();
        ItemEnchantments ench = stack.getEnchantments();
        if (ench.isEmpty()) return List.of();

        if (!DeepNbt.isModLoot(stack)) return List.of();

        // T445 — LA TABLE D'ALIAS NE S'APPLIQUE PLUS QU'AUX ARMES A DISTANCE.
        //
        // Sur une arme de melee, ce qui s'anime est une COMPETENCE : elle ne peut donc
        // venir que de la competence accordee a cette arme, jamais d'un enchantement
        // qu'elle porte. Voir calquesDeCompetenceAccordee pour le detail.
        if (!estArmeADistance(stack)) return calquesDeCompetenceAccordee(stack, maxLayers);

        // T447 — UNE ARME A DISTANCE N'A QU'UN ELEMENT, DONC QU'UNE ANIMATION.
        //
        // Le defaut signale : « un arc ne devrait pas jouer une petite animation d'eau ET de
        // poison ». La table d'alias rend une couche par enchantement reconnu, triee par
        // priorite ; onLivingHurtVisuals en consommait jusqu'a DEUX (layerBudget), prises
        // dans deux familles differentes. On tranche ici, a la source : la couche dominante
        // et elle seule. Tous les appelants en heritent -- sillage du projectile, impact sur
        // bloc, reflet de lame (qui demandait 2) et singleElementOf.
        maxLayers = 1;

        boolean isPureUtilityTool = !(stack.getItem() instanceof SwordItem
                || stack.getItem() instanceof AxeItem
                || stack.getItem() instanceof TridentItem
                || stack.getItem() instanceof MaceItem
                || stack.getItem() instanceof ProjectileWeaponItem
                || stack.getItem() instanceof BowItem
                || stack.getItem() instanceof CrossbowItem);

        Map<WeaponVisualEffectId, Integer> bestLevelPerEffect = null;
        boolean hasExplicitCombatEnchant = false;

        for (Holder<Enchantment> entry : ench.keySet()) {
            Optional<ResourceKey<Enchantment>> rk = entry.unwrapKey();
            if (rk.isEmpty()) continue;
            ResourceLocation loc = rk.get().location();
            String path = loc.getPath();

            // Sur pioche/pelle/houe, ignore efficacité/solidité/fortune vanilla seules s'il n'y a pas d'enchant d'arme
            if (isPureUtilityTool && "minecraft".equals(loc.getNamespace())
                    && (path.equals("efficiency") || path.equals("unbreaking") || path.equals("fortune")
                        || path.equals("mending") || path.equals("silk_touch"))) {
                continue;
            }

            WeaponVisualEffectId fx = forEnchantmentLocation(loc);
            if (fx == null) continue;
            int lvl = ench.getLevel(entry);
            if (lvl <= 0) continue;

            hasExplicitCombatEnchant = true;
            if (bestLevelPerEffect == null) {
                bestLevelPerEffect = new HashMap<>(8);
            }
            int effectiveLvl = boostSharpnessTierLevel(path, lvl);
            bestLevelPerEffect.merge(fx, effectiveLvl, Math::max);
        }

        if (bestLevelPerEffect == null || bestLevelPerEffect.isEmpty() || (isPureUtilityTool && !hasExplicitCombatEnchant)) {
            return List.of();
        }

        List<ResolvedLayer> all = new ArrayList<>(bestLevelPerEffect.size());
        for (Map.Entry<WeaponVisualEffectId, Integer> e : bestLevelPerEffect.entrySet()) {
            all.add(new ResolvedLayer(e.getKey(), e.getValue()));
        }
        sortByElement(all);

        // T431-FUSION-RETIREE : la troncature est redevenue un simple « les premières de la
        // liste triée ». Ce bloc répartissait auparavant les couches retenues UNE PAR FAMILLE
        // ÉLÉMENTAIRE, pour qu'une arme feu+eau montre du feu ET de l'eau : c'était la moitié
        // amont de la fusion d'éléments. Sans elle, une arme ne parle plus que d'une famille.
        return all.size() <= maxLayers ? all : new ArrayList<>(all.subList(0, maxLayers));
    }

    // =========================================================================
    // T431-FUSION-RETIREE - CE QUI A DISPARU ICI.
    //
    // Trois methodes vivaient a cet endroit et formaient le systeme de fusion
    // d'elements :
    //
    //   elementsOf(ItemStack)     la liste SANS DOUBLON des familles portees par
    //                             une arme. C'etait le moteur de la fusion : tout
    //                             le reste en decoulait.
    //   elementMaskOf(ItemStack)  ces familles empaquetees en masque de bits,
    //                             envoye au client pour qu'il MELANGE les teintes
    //                             (feu + eau = les deux ensemble).
    //   signatureFor(DeepElement) l'animation de plus haute priorite d'une famille,
    //                             qui servait a jouer une signature de CHAQUE
    //                             element de l'arme en meme temps. Elle n'avait
    //                             deja plus d'appelant depuis T429.
    //
    // Le masque de palette n'a pas disparu du protocole reseau : il porte desormais
    // au plus UN bit, pose par paletteOf a partir de l'element de l'animation
    // elle-meme. Les branches client gardees par bitCount(mask) > 1 ne se
    // declenchent donc plus jamais, sans qu'il ait fallu toucher au format des
    // paquets. singleElementOf, plus bas, remplace elementsOf partout ou un
    // appelant avait reellement besoin d'une famille - et d'une seule.
    // =========================================================================
    /** Toutes les grosses animations d'une famille (au moins 3 garanties depuis T352). */
    public static List<WeaponVisualEffectId> animationsOf(DeepElement el) {
        // Ordre de rotation Terre confirmé, indépendant des identifiants historiques de l'énumération.
        if (el == DeepElement.EARTH) {
            return new ArrayList<>(List.of(SEISMIC_TECTONIC, TITAN_GRASP, WARLORD_RALLY_SIGIL));
        }
        if (el == DeepElement.METAL) {
            return new ArrayList<>(List.of(RAZOR_GLEAM, SUPREME_PRISM_EDGE, ANNIHILATING_ARC));
        }
        // Vent : ordre de rotation explicite, comme Terre et Métal.
        if (el == DeepElement.WIND) {
            return new ArrayList<>(List.of(ZEPHYR_WIND_LANCE, SANDSTORM_DUNE, TEMPEST_EYE));
        }
        List<WeaponVisualEffectId> out = new ArrayList<>(4);
        for (WeaponVisualEffectId fx : values()) {
            if (fx.element == el) out.add(fx);
        }
        return out;
    }

    /**
     * T431 : l'élément UNIQUE d'une arme, ou {@code null}. Remplace {@code elementsOf} partout
     * où un appelant avait réellement besoin d'une famille — et d'une seule.
     *
     * <p>C'est la première couche résolue qui décide, celle de plus haute priorité après tri.
     * Aucune liste, aucun mélange : une arme a un élément ou n'en a pas.</p>
     */
    public static DeepElement singleElementOf(ItemStack stack) {
        List<ResolvedLayer> layers = resolveLayers(stack, 1);
        return layers.isEmpty() ? null : layers.get(0).effect().element;
    }

    private static int boostSharpnessTierLevel(String path, int lvl) {
        return switch (path) {
            case "supreme_sharpness" -> lvl + 8;
            case "extreme_sharpness" -> lvl + 6;
            case "ultra_sharpness" -> lvl + 4;
            case "sharpened_sharpness" -> lvl + 3;
            case "advanced_sharpness" -> lvl + 2;
            case "reinforced_sharpness" -> lvl + 1;
            default -> lvl;
        };
    }
}
