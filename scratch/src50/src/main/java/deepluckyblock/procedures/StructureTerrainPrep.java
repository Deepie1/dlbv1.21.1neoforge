package deepluckyblock.procedures;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * StructureTerrainPrep : preparation professionnelle du terrain avant/apres paste de structure.
 *
 * Phases (toutes batchees via TestProcedure.schedule) :
 *   1. SCAN TREES : detecte et sauvegarde les arbres (type + forme exacte) dans un rayon.
 *   2. CLEAR     : efface tout de Y=1 au sommet (bedrock preserve).
 *   3. SMOOTH    : Gaussian blur sur la heightmap (style Axiom), reconstruction du terrain.
 *   4. [PASTE]   : la structure est paste par le code appelant (callback onCleared).
 *   5. REPLANT   : re-colle les arbres sauves a leurs nouvelles hauteurs, par zone/type.
 *   6. NATURALIZE: herbe, fleurs, fougeres, bonemeal sur le terrain smooth.
 *
 * Bedrock (Y<=0) JAMAIS touche. La structure n'est pas touchee par le smooth/replant.
 */
public class StructureTerrainPrep {

    private static final org.slf4j.Logger LOGGER = com.mojang.logging.LogUtils.getLogger();

    /**
     * T135 : applyMcreatorPatch restaure encore le vieux cache T75 avant chaque
     * compilation. Cette garde vit donc volontairement dans CE fichier, celui
     * effectivement remplace par la livraison. L'auto-subscriber charge la classe
     * au demarrage et neutralise l'index prive avant le premier tick de warmup.
     * Reflection best-effort : compatible avec l'ancien cache restaure comme avec
     * T131, sans modifier son API publique ni le chargement A LA DEMANDE.
     */
    // T148 : le préchargement des templates ne dépend plus de cette énorme
    // classe de terrain. Il est enregistré séparément par
    // util.StructureTemplateStartupPreloader ; prepZone ne fait que consommer
    // StructureTemplateCache et peut donc démarrer immédiatement si le warmup
    // de lancement a déjà terminé.

    private static final int RING = 10;
    // Ring de modification du terrain : PROPORTIONNEL a la taille de la structure
    // (petit pour les petits builds, gros pour les gros), clampe. Plus de zone
    // titanesque carree quand le build est petit et rectangulaire : la zone suit
    // la taille et la forme (footprint rectangulaire) du build.
    private static final int SMOOTH_RING_MIN = 32;
    // T305-BRUSH + T305-COLLAR16 : collier bas force de 1 chunk (16 blocs, Y0..Y0-2 max apres smooth)
    // + jupe radiale WorldEdit sous brush de ~20 blocs (rayon organique total ~32..36 blocs, zero carre !).
    private static final int FORCED_LOW_COLLAR_RADIUS = 16;
    private static final int SMOOTH_RING_MAX = 36;
    private static final int SMOOTH_EXTRA_RING = 0;
    /** Pourcentage de taille de l'anneau : 100 = normal, 40 = -60%, 120 = +20%. */
    public static int TERRAIN_RING_SCALE_PERCENT = 100;
    // La vegetation depasse legerement la zone de terrain (~12 blocs -> ~48 blocs total).
    private static final int NATURALIZE_EXTRA_RING = 12;

    /** T492 : tours de rattrapage de l'habillage sur les colonnes dont le chunk manquait. */
    /**
     * T494 : plafond DUR du nombre de tours, et non plus le reglage principal.
     *
     * <p>T492 s'arretait a 6 tours de 40 ticks, soit 12 s -- un chiffre choisi sans
     * aucune mesure. Le releve des scans du 26/11 montre que les chunks du sud ont mis
     * bien plus longtemps que cela : ils etaient 60 absents a 2_APRES_CLEAR, encore 60 a
     * la troisieme capture d'APRES_PASTE, et 0 seulement a la quatrieme. En 12 s, le
     * rattrapage aurait expire avant leur arrivee et le sol serait reste nu.
     *
     * <p>Le nombre de tours n'est donc plus le critere : c'est le PROGRES. On continue
     * tant que chaque tour recupere des colonnes, on s'arrete des que deux tours de
     * suite n'en recuperent plus (inutile d'attendre ce qui ne vient pas), et ce plafond
     * ne sert qu'a garantir la terminaison.</p>
     */
    private static final int DRESS_RETRY_TOURS = 40;

    /** T494 : deux tours sans le moindre progres valent abandon -- rien n'arrivera plus. */
    private static final int DRESS_RETRY_STAGNATION_MAX = 2;

    /**
     * T494 : tours de GRACE avant que la stagnation puisse conclure.
     *
     * <p>Trouve en simulant le correctif avant de le livrer : une arrivee tardive (rien
     * pendant les premiers tours, puis tout d'un coup) etait abandonnee au 3e tour par
     * le compteur de stagnation -- le rattrapage serait mort juste avant que les chunks
     * arrivent. Le chargement d'un chunk a une latence : une demande part, le serveur
     * genere, et rien ne revient entre-temps. Deux tours vides au debut ne veulent donc
     * pas dire « rien ne viendra », ils veulent dire « ca n'est pas encore revenu ».
     * Pendant ces tours de grace, seules la date butoir et le plafond s'appliquent.</p>
     */
    private static final int DRESS_RETRY_GRACE_TOURS = 10;
    /** T492 : attente entre deux tours, le temps que ChunkKeeper fasse arriver les chunks. */
    private static final int DRESS_RETRY_ATTENTE_TICKS = 40;
    /** T492 : plafond de colonnes memorisees pour rattrapage (garde-fou memoire). */
    private static final int DRESS_RETRY_MAX_COLS = 300_000;
    /**
     * T507 : combien de chunks on demande par tour de rattrapage.
     *
     * <p>Le debit du chunk system est borne (REQUEST_PER_TICK cote ChunkKeeper) :
     * demander 50 000 chunks d'un coup le noierait, et c'est precisement ce qui
     * avait provoque des gels par le passe. On demande donc par petits paquets a
     * chaque tour, et le journal dit combien.
     */
    private static final int DRESS_DEMANDES_PAR_TOUR = 512;
    /** T492 : au-dela, on rend la main meme s'il reste des manques -- et on le DIT. */
    private static final long DRESS_RETRY_DEADLINE_MS = 240_000L;

    /**
     * T501 : silence du chargeur au-dela duquel le rattrapage peut conclure.
     *
     * <p>Run du 28/11, mesure : la repeinture a rendu la main en annoncant
     * « 6258 colonne(s) NON HABILLEES apres 12 tour(s) ... z 496..516 » alors que
     * ces chunks etaient TOUJOURS en generation. Douze tours de 40 ticks font 24 s ;
     * generer 180 chunks sur le PC du dev en prend davantage. Le compteur de tours
     * mesurait notre attente, jamais le travail du monde : il a donc tranche « rien
     * n'arrivera » sur un chantier en cours, et c'est exactement l'alerte « sol non
     * repeint » du joueur. On ne conclut plus sur un compteur : on regarde si
     * ChunkKeeper a fait entrer un chunk en memoire ou emis une demande recemment.
     */
    private static final long DRESS_QUIET_MS = 20_000L;
    /**
     * T501 : au-dela, on rend la main meme si le chargeur travaille encore.
     *
     * <p>Un chunk qui ne vient jamais ne doit pas retenir la finition pour
     * l'eternite : passe cette borne, le reliquat est dit a voix haute et rendu.
     * Elle est plus large que DRESS_RETRY_DEADLINE_MS parce qu'elle sert justement
     * au cas ou le monde progresse lentement -- c'est-a-dire au cas reel.
     */
    private static final long DRESS_RETRY_HARD_DEADLINE_MS = 480_000L;

    /** T492 : tours de rattrapage de la replantation sur les arbres au halo non charge. */
    /** Plafond borne du rattrapage arbre : 40 tours de 2 s, sans abandon anticipe sur stagnation. */
    private static final int REPLANT_RETRY_TOURS = 40;
    /** T492 : attente entre deux tours de replantation, en ticks. */
    private static final int REPLANT_RETRY_ATTENTE_TICKS = 40;
    /** T492 : plafond d'arbres mis de cote (garde-fou memoire). */
    private static final int REPLANT_RETRY_MAX = 20_000;

    // T305-ULTRA-5S : suivi des chunks modifies par ecriture directe LevelChunkSection
    // pour envoyer 1 seul ClientboundLevelChunkWithLightPacket par chunk en fin de chantier
    // (elimine les ~300 000 remeshes intermediaires sur GPU client integre type Intel HD 630 !).
    private static final java.util.Set<Long> MODIFIED_CHUNK_KEYS =
            java.util.Collections.newSetFromMap(new java.util.concurrent.ConcurrentHashMap<>());

    // T304 : contexte exact des blocs reellement poses par la structure (hors coins vides et sous-auvents du rectangle min..max).
    private static java.util.Set<Long> PASTED_OCCUPIED = java.util.Collections.emptySet();
    private static java.util.Set<Long> PASTED_BASE_COLS = java.util.Collections.emptySet();
    private static final it.unimi.dsi.fastutil.longs.LongOpenHashSet PASTED_NEAR_BASE_COLS =
            new it.unimi.dsi.fastutil.longs.LongOpenHashSet(4096);
    private static int PASTED_STRUCT_Y0 = Integer.MIN_VALUE;

    public static void setPastedStructureContext(java.util.Set<Long> occupied,
                                                 java.util.Set<Long> baseCols,
                                                 int structureY0) {
        PASTED_OCCUPIED = occupied != null ? occupied : java.util.Collections.emptySet();
        PASTED_BASE_COLS = baseCols != null ? baseCols : java.util.Collections.emptySet();
        PASTED_STRUCT_Y0 = structureY0;
        PASTED_NEAR_BASE_COLS.clear();
        if (!PASTED_BASE_COLS.isEmpty()) {
            // Marge de 3 blocs autour des colonnes de fondation reelles de la structure :
            // autorise les arbres dans tout l'anneau proche ET dans les coins ouverts du rectangle min..max !
            for (long ck : PASTED_BASE_COLS) {
                int bx = (int) (ck >> 32);
                int bz = (int) ck;
                for (int dx = -3; dx <= 3; dx++) {
                    for (int dz = -3; dz <= 3; dz++) {
                        if (dx * dx + dz * dz <= 10) {
                            PASTED_NEAR_BASE_COLS.add((((long) (bx + dx)) << 32) | ((bz + dz) & 0xffffffffL));
                        }
                    }
                }
            }
        }
    }

    public static void clearPastedStructureContext() {
        PASTED_OCCUPIED = java.util.Collections.emptySet();
        PASTED_BASE_COLS = java.util.Collections.emptySet();
        PASTED_NEAR_BASE_COLS.clear();
        PASTED_STRUCT_Y0 = Integer.MIN_VALUE;
    }

    public static void markChunkModified(net.minecraft.world.level.chunk.LevelChunk chunk) {
        if (chunk != null) {
            MODIFIED_CHUNK_KEYS.add(chunk.getPos().toLong());
        }
    }

    private static final java.util.EnumSet<Heightmap.Types> LIVE_HEIGHTMAPS =
            java.util.EnumSet.of(
                    Heightmap.Types.MOTION_BLOCKING,
                    Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    Heightmap.Types.OCEAN_FLOOR,
                    Heightmap.Types.WORLD_SURFACE);

    private static boolean setPaletteBlockInChunk(ServerLevel level,
                                                  net.minecraft.world.level.chunk.LevelChunk lc,
                                                  int x, int y, int z,
                                                  BlockState target,
                                                  long[] touchedSecMask) {
        if (lc == null) return false;
        int secIdx = lc.getSectionIndex(y);
        var sections = lc.getSections();
        if (secIdx < 0 || secIdx >= sections.length) return false;
        var sec = sections[secIdx];
        if (sec == null) return false;
        int lx = x & 15, ly = y & 15, lz = z & 15;
        var states = sec.getStates();
        BlockState prev = states.get(lx, ly, lz);
        if (prev == target) return false;
        if (prev.hasBlockEntity()) {
            lc.removeBlockEntity(new BlockPos(x, y, z));
        }
        states.set(lx, ly, lz, target);
        if (touchedSecMask != null && secIdx < 64) {
            touchedSecMask[0] |= (1L << secIdx);
        }
        return true;
    }

    private static void flushChunkSections(ServerLevel level,
                                           net.minecraft.world.level.chunk.LevelChunk lc,
                                           long touchedSecMask) {
        if (lc == null || touchedSecMask == 0L) return;
        var sections = lc.getSections();
        long mask = touchedSecMask;
        for (int si = 0; si < Math.min(sections.length, 64) && mask != 0L; si++) {
            if ((mask & (1L << si)) == 0L) continue;
            mask &= ~(1L << si);
            var sec = sections[si];
            if (sec == null) continue;
            sec.recalcBlockCounts();
            int secY = lc.getSectionYFromSectionIndex(si);
            level.getChunkSource().getLightEngine().updateSectionStatus(
                    net.minecraft.core.SectionPos.of(lc.getPos(), secY), sec.hasOnlyAir());
        }
        Heightmap.primeHeightmaps(lc, LIVE_HEIGHTMAPS);
        lc.setUnsaved(true);
        level.getChunkSource().getLightEngine().tryScheduleUpdate();
        markChunkModified(lc);
    }

    public static void broadcastModifiedChunks(ServerLevel level) {
        if (level == null || MODIFIED_CHUNK_KEYS.isEmpty()) return;
        java.util.List<Long> keys = new java.util.ArrayList<>(MODIFIED_CHUNK_KEYS);
        MODIFIED_CHUNK_KEYS.clear();
        broadcastChunkKeys(level, keys);
    }

    /**
     * T488 -- diffusion d'une liste de chunks FOURNIE par l'appelant.
     *
     * {@link #broadcastModifiedChunks} s'appuie sur le registre global
     * MODIFIED_CHUNK_KEYS, que prepZoneInternal() REMET A ZERO au demarrage de tout
     * chantier. Le lac carmin ne tient pas la chaine terrain et son chantier dure
     * jusqu'a 540 s : il suffit qu'une autre structure apparaisse pendant ce temps
     * pour que les chunks marques par le lac soient effaces du registre avant d'avoir
     * ete diffuses. Le joueur garde alors l'ancien terrain affiche -- exactement le
     * defaut qu'on corrige, mais de facon intermittente, donc bien pire a diagnostiquer.
     * Le lac tient donc SA PROPRE liste et la passe ici.
     */
    public static void broadcastChunkKeys(ServerLevel level, java.util.Collection<Long> keysIn) {
        if (level == null || keysIn == null || keysIn.isEmpty()) return;
        java.util.List<Long> keys = new java.util.ArrayList<>(keysIn);
        var chunkMap = level.getChunkSource().chunkMap;
        var lightEngine = level.getChunkSource().getLightEngine();
        var server = level.getServer();
        for (long ck : keys) {
            int cx = net.minecraft.world.level.ChunkPos.getX(ck);
            int cz = net.minecraft.world.level.ChunkPos.getZ(ck);
            if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
            net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
            if (lc == null) continue;
            try {
                lc.initializeLightSources();
                lightEngine.lightChunk(lc, false).whenCompleteAsync((res, err) -> {
                    if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) return;
                    net.minecraft.world.level.chunk.LevelChunk lcReady = level.getChunkSource().getChunkNow(cx, cz);
                    if (lcReady == null) return;
                    var players = chunkMap.getPlayers(lcReady.getPos(), false);
                    if (players.isEmpty()) return;
                    var pkt = new net.minecraft.network.protocol.game.ClientboundLevelChunkWithLightPacket(
                            lcReady, lightEngine, null, null);
                    for (net.minecraft.server.level.ServerPlayer sp : players) {
                        sp.connection.send(pkt);
                    }
                }, server);
            } catch (Throwable t) {
                var players = chunkMap.getPlayers(lc.getPos(), false);
                if (!players.isEmpty()) {
                    var pkt = new net.minecraft.network.protocol.game.ClientboundLevelChunkWithLightPacket(
                            lc, lightEngine, null, null);
                    for (net.minecraft.server.level.ServerPlayer sp : players) {
                        sp.connection.send(pkt);
                    }
                }
            }
        }
        lightEngine.tryScheduleUpdate();
    }

    public static void setTerrainRingScalePercent(int percent) {
        TERRAIN_RING_SCALE_PERCENT = Math.max(10, Math.min(200, percent));
    }
    private static int SMOOTH_RING = SMOOTH_RING_MAX;
    private static final int CLEAR_BATCH_COLS = 600;
    // Rayon (en sphere) du barrage en grass block autour d'un point de fuite d'eau.
    private static final int DAM_RADIUS = 8;
    // Amplitude du zigzag du barrage (en blocs) : decale le centre de chaque sphere
    // pour ne jamais faire une ligne droite rectangulaire.
    private static final int DAM_OFFSET = 2;
    // setBlock rapide, avec les BONS drapeaux (T4/T9).
    //   VALEURS VERIFIEES dans l'API 1.21.1 (Block.UPDATE_*) :
    //     1 = UPDATE_NEIGHBORS, 2 = UPDATE_CLIENTS, 4 = UPDATE_INVISIBLE,
    //     8 = UPDATE_IMMEDIATE, 16 = UPDATE_KNOWN_SHAPE, 32 = UPDATE_SUPPRESS_DROPS,
    //     64 = UPDATE_MOVE_BY_PISTON.
    //   L'ancien « 2 | 16 | 64 » contenait 64 = MOVE_BY_PISTON, or ce drapeau
    //   devient le parametre isMoving de LevelChunk#setBlockState : le chunk
    //   considere l'ecriture comme un DEPLACEMENT DE BLOC (cas piston) et ne
    //   nettoie donc pas les block entities de l'ancien bloc. Resultat mesure
    //   dans le log : « Tried to load a DUMMY block entity @ ... but found not
    //   block entity block minecraft:air » (29 a 51 fois par test), c'est-a-dire
    //   des block entities fantomes enregistrees sur des blocs devenus de l'air.
    //   On ne veut pas d'un deplacement de piston mais d'un remplacement : 32
    //   (UPDATE_SUPPRESS_DROPS) est le drapeau prevu pour ecraser un bloc sans
    //   faire tomber d'objet. On garde 2 (le client voit le changement) et 16
    //   (pas de recalcul de forme des voisins) : c'est ce qui rend le paste rapide.
    private static final int FAST_FLAG = 2 | 16 | 32;
    /**
     * OBSOLETE (T4, 20/09 ; T109, 30/09) : cette constante n'est PLUS utilisee
     * par le pipeline. Elle laissait croire a « 3 passes » alors que le
     * smooth est desormais la SERIE GRADUELLE de 10 passes a rayon croissant
     * de T109 (smoothPassGradual, noyaux 7>11>15>21>29>49>55>61>67>71). Ne pas
     * s'y fier : lire prepZoneAfterPreload() et SMOOTH_KERNEL_SCHEDULE_T109.
     */
    @Deprecated
    private static final int SMOOTH_PASSES = 3;
    // Amplitude (en blocs) du relief de rappel ajoute apres le lissage, pour que
    // la couronne ne soit pas un plan parfait. Volontairement faible : au-dela de
    // ~3 blocs on recree des bosses qui genent les abords de la structure.
    private static final int BUMP_AMPLITUDE = 2;
    // Marge de securite (en blocs) au-dessus du niveau d'eau pour la protection
    // anti-chute d'eau en bordure de plateforme.
    private static final int WATER_GUARD_MARGIN = 2;
    /** T33 : nombre de renforcements successifs d'une berge tant que l'eau fuit. */
    private static final int BANK_RETRIES = 2;
    // Kernel gaussien 5x5 (total = 273)
    private static final int[][] GAUSSIAN_5x5 = {
        {1, 4, 7, 4, 1}, {4, 16, 26, 16, 4}, {7, 26, 41, 26, 7},
        {4, 16, 26, 16, 4}, {1, 4, 7, 4, 1}
    };

    // =========================================================================
    // RECORDS
    // =========================================================================
    private record SavedBlock(int rx, int ry, int rz, BlockState state) {}
    private record SavedTree(int baseX, int baseZ, int groundY, String type, List<SavedBlock> blocks) {}

    // =========================================================================
    // ENTRY POINT
    // =========================================================================

    /**
     * Lance la preparation complete du terrain.
     *
     * @param level     Le monde serveur
     * @param min       Coin min de l'emprise de la structure
     * @param max       Coin max de l'emprise
     * @param onCleared Callback appele quand le terrain est pret (pour lancer le paste)
     * @param onDone    Callback appele quand TOUT est termine (apres replant + naturalize)
     */
    public static void prepare(ServerLevel level, BlockPos min, BlockPos max,
                                Runnable onCleared, Runnable onDone) {
        RandomSource random = level.getRandom();

        // Zone etendue (structure + ring)
        int x0 = min.getX() - RING, x1 = max.getX() + RING;
        int z0 = min.getZ() - RING, z1 = max.getZ() + RING;
        int topY = Math.min(max.getY() + 10, level.getMaxBuildHeight() - 1);

        // === PHASE 1 : SCAN TREES ===
        List<SavedTree> trees = scanTrees(level, x0, z0, x1, z1, topY);

        // === PHASE 2 : CLEAR (batche) ===
        clearArea(level, x0, z0, x1, z1, topY, () -> {
            // Terrain vide. Lancer le paste.
            if (onCleared != null) onCleared.run();

            // === PHASE 3a : SMOOTH 5x5, 3 passes ===
            smoothPass(level, min, max, 5, 3, () -> {

                // === PHASE 3b : CLEANUP - supprime le terrain qui a deborde dans la structure ===
                // (skip les chunks majoritairement air = JAMAIS vider l'air)
                cleanupOverlap(level, min, max, () -> {

                    // === PHASE 3c : SMOOTH 15x15, 2 passes ===
                    smoothPass(level, min, max, 15, 2, () -> {

                        // === PHASE 3d : VERIFY GRASS BLOCK en surface (T303-FIX : chainage asynchrone propre) ===
                        verifyGrassSurface(level, min, max, () -> {
                            // === PHASE 5 : REPLANT TREES ===
                            replantTrees(level, trees, min, max, () -> {
                                // === PHASE 6 : NATURALIZE (T77 : decoupee en tranches) ===
                                naturalize(level, min, max, random, () -> {
                                    if (onDone != null) onDone.run();
                                });
                            });
                        });
                    });
                });
            });
        });
    }

    /**
     * Lissage + herbe + replant + naturalize AUTOUR d'une structure deja poseee et carvee.
     * Pas de clearArea (le carve a deja nettoye l'interieur). L'emprise est preserveee
     * (surface mesuree), seul l'anneau est lisse pour fondre la structure dans le terrain.
     * Synchronne : peut freezer 1 tick sur les grosses structures.
     */
    public static void smoothAround(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        RandomSource random = level.getRandom();
        int topY = Math.min(max.getY() + 10, level.getMaxBuildHeight() - 1);
        List<SavedTree> trees = scanTrees(level, min.getX() - RING, min.getZ() - RING, max.getX() + RING, max.getZ() + RING, topY);
        // T240 (consigne 11/10 « tu n'as pas smooth l'exterieur vers
        // l'interieur ! faut bien inclure les bons chunks pour pas voir de
        // delimitation ») : le raccord post-pose ne se contente plus d'un
        // 5x5 x1 -- serie multi-rayons sur l'anneau (champ continu comparant la
        // surface posee au bord de l'emprise et le terrain naturel), pour
        // fondre le bord de la coupe dans le relief. L'emprise est toujours
        // protegee (aucun bloc de structure retouche), et les colonnes
        // exterieures continuent de respecter la fenetre adaptative T89 et
        // le feather T177.
        int smoothRing = terrainRing();
        int x0 = min.getX() - smoothRing, x1 = max.getX() + smoothRing;
        int z0 = min.getZ() - smoothRing, z1 = max.getZ() + smoothRing;
        int w = x1 - x0 + 1, h = z1 - z0 + 1;
        int[] schedule = {11, 21, 31, 43, 57};
        smoothPassAfterPreload(level, min, max, 0, schedule.length, 0, smoothRing,
                x0, z0, w, h, schedule, () -> {
            // T303-FIX : chainage asynchrone de verifyGrassSurface avant replantTrees/naturalize
            // (evite la course concurrente sur les blocs de surface).
            verifyGrassSurface(level, min, max, () -> {
                replantTrees(level, trees, min, max, () -> {
                    naturalize(level, min, max, random, () -> {
                        // T243 : dernier post-check visuel : aucune herbe ne doit
                        // rester snowy=true exposee (sommet gris << bug connu >>).
                        unsnowExposedGrass(level, min, max, () -> {
                            // T260 : le filet anti-gris final se rejoue APRES toute
                            // la chaine (surface/arbres/naturalize/unsnow). Avant,
                            // il tournait dans Structures5Procedure a un tick
                            // planifie +40 qui passait AVANT le raccord T240 —
                            // l'anneau gris residuel (« cadre snowy sans layer »,
                            // overlay neige gris par design vanilla, MC-181555)
                            // venait de cet ordre. Desormais dernier geste du raccord.
                            antiGrayFinalSweep(level, min, max);
                            // T241 : la liberation keeper/chaine est portee par l'appelant
                            // (decorateFinish -> onDone) : le raccord s'execute a
                            // l'interieur de la fenetre tenue, avant la liberation.
                            if (onDone != null) onDone.run();
                        });
                    });
                });
            });
        });
    }

    // Trees sauves pendant prepZone, utilises par decorate (replant).
    private static List<SavedTree> LAST_TREES = new ArrayList<>();
    /** T152 : chunks photographies/nettoyes une seule fois des leur disponibilite. */
    private static final java.util.Set<Long> STREAMED_CHUNKS = new java.util.HashSet<>();

    // Colonnes de barrage d'eau : le smooth les IGNORE (ne les aplatit pas) pour que
    // les spheres completes de grass_block survivent. Sinon le smooth (heightmap,
    // 1 hauteur/colonne) ecrase les spheres en cylindres plats. Rempli par placeWaterDams.
    private static Set<Long> DAM_COLS = new HashSet<>();

    private static long colKey(int x, int z) { return (Integer.toUnsignedLong(x) << 32) | Integer.toUnsignedLong(z); }

    // Ring de smooth proportionnel a la taille du build : la moitie de la plus
    // grande dimension, clampee entre SMOOTH_RING_MIN et MAX. Les petits builds
    // rectangulaires ne declenchent plus une modification titanesque carree : la
    // zone de terrain modifiee suit la taille (et la forme) du build.
    private static int terrainRing() {
        int baseRing = SMOOTH_RING + SMOOTH_EXTRA_RING;
        return Math.max(8, Math.round(baseRing * TERRAIN_RING_SCALE_PERCENT / 100.0f));
    }

    /** Marge de chunks requise par l'habillage + le halo de replantation autonome. */
    public static int standaloneFinishMargin(int surveyedMargin) {
        return Math.max(Math.max(0, surveyedMargin) + 16,
                terrainRing() + NATURALIZE_EXTRA_RING);
    }

    private static int computeSmoothRing(BlockPos min, BlockPos max) {
        int w = max.getX() - min.getX() + 1;
        int d = max.getZ() - min.getZ() + 1;
        return Math.max(SMOOTH_RING_MIN, Math.min(SMOOTH_RING_MAX, Math.max(w, d) / 2));
    }

    /**
     * Preparation AVANT paste (ordre demande) :
     *   1. scan arbres du ring (memorisation)
     *   2. clear footprint (au-dessus du sol, sans cratere)
     *   3. smooth ring (sur terrain NATUREL, donc la structure n'est pas perturbee)
     *   4. onReady -> le code appelant lance le paste
     */
    /** Compatibility entry point: the old foundation Y includes model offsets.
     * Never interpret it as the selected terrain floor. */
    public static void prepZone(ServerLevel level, BlockPos min, BlockPos max, int foundationBaseY, Runnable onReady) {
        prepZoneInternal(level, min, max, foundationBaseY, null, onReady);
    }

    /** groundY is the selected SOLID ground block, not the first free Y or model bottom.
     * Example: groundY=12 clears only Y>=13. Callers must pass their selection explicitly. */
    public static void prepZone(ServerLevel level, BlockPos min, BlockPos max,
                                int foundationBaseY, int groundY, Runnable onReady) {
        if (groundY < level.getMinBuildHeight() || groundY >= level.getMaxBuildHeight())
            throw new IllegalArgumentException("Selected groundY is outside build height: " + groundY);
        // T291b : demarre le chronometre du pipeline (le bilan [DLB-PERF] TACHE
        // COMPLETE est emis une seule fois, au relachement final de la chaine --
        // voir pulseStop/chainComplete). Une ligne INFO par structure : cout
        // nul, diagnostic terrain immediat.
        deepluckyblock.util.DebugLog.perfBegin();
        prepZoneInternal(level, min, max, foundationBaseY, groundY, onReady);
    }

    private record ClearancePlan(ServerLevel level, BlockPos min, BlockPos max, int groundY) {
        boolean matches(ServerLevel other, BlockPos a, BlockPos b) {
            return level == other && min.getX() == a.getX() && min.getZ() == a.getZ()
                    && max.getX() == b.getX() && max.getZ() == b.getZ();
        }
        boolean contains(ServerLevel other, int x, int z) {
            return level == other && x >= min.getX() && x <= max.getX()
                    && z >= min.getZ() && z <= max.getZ();
        }
    }
    // Accessed on the server thread under the existing terrain-chain lock.
    private static ClearancePlan CLEARANCE_PLAN;

    private static void prepZoneInternal(ServerLevel level, BlockPos min, BlockPos max,
                                         int foundationBaseY, Integer groundY, Runnable onReady) {
        // === T6 : UNE SEULE CHAINE TERRAIN A LA FOIS ===
        // Les passes partagent des champs statiques (nom de structure, arbres
        // sauves, colonnes de barrage, emprise protegee). Deux structures qui
        // preparent leur zone en meme temps se marcheraient dessus : la suivante
        // est donc REPORTEE (jamais perdue), quelques ticks plus tard.
        final String chainKey = chainTag(min, max);
        // === T10 : UNE SEULE PREPARATION PAR STRUCTURE ===
        // Le rappel « onReady » (le paste) doit partir UNE fois. prepZone est
        // re-armee volontairement quand la chaine terrain est occupee, et le
        // pipeline peut etre relance par un evenement de chargement : sans ce
        // verrou, le paste entier repartait une seconde fois (travail double =
        // gel, blocs DUMMY, chute de TPS). Le verrou est rendu des que le paste
        // est effectivement lance.
        if (PREP_STARTED.contains(chainKey)) {
            deepluckyblock.util.DebugLog.structure(
                    "{} : preparation deja en cours -- appel ignore (anti double-paste)", chainKey);
            return;
        }
        if (!deepluckyblock.util.TerrainChain.acquire(chainKey)) {
            deepluckyblock.util.DebugLog.structure(
                    "{} : chaine terrain occupee par {} -- prepZone reporte de {} ticks",
                    chainKey, deepluckyblock.util.TerrainChain.owner(), CHAIN_WAIT_TICKS);
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + CHAIN_WAIT_TICKS,
                    () -> prepZoneInternal(level, min, max, foundationBaseY, groundY, onReady));
            return;
        }
        // Ring PROPORTIONNEL au build : petit pour les petites structures (fini la
        // zone titanesque carree), gros pour les grosses. La forme suit le footprint
        // rectangulaire du build (min/max + ring).
        // T46 : calcule AVANT le ChunkKeeper et le pre-chargement -- les deux
        // doivent travailler sur EXACTEMENT la meme boite. Avant, le track()
        // utilisait l'ancien SMOOTH_RING (celui de la structure precedente) et le
        // pre-chargement le nouveau : il attendait donc des chunks de la couronne
        // que personne ne demandait jamais.
        CLEARANCE_PLAN = groundY == null ? null : new ClearancePlan(level, min.immutable(), max.immutable(), groundY);
        clearFootprintProtection();
        SMOOTH_RING = computeSmoothRing(min, max);
        // === T9 : la zone est TENUE EN MEMOIRE pendant tout le pipeline ===
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(min.getX() - (terrainRing() + NATURALIZE_EXTRA_RING), min.getY(), min.getZ() - (terrainRing() + NATURALIZE_EXTRA_RING)),
                new BlockPos(max.getX() + (terrainRing() + NATURALIZE_EXTRA_RING), max.getY(), max.getZ() + (terrainRing() + NATURALIZE_EXTRA_RING)));
        final int topY = Math.min(max.getY() + 10, level.getMaxBuildHeight() - 1);
        int buildW = max.getX() - min.getX() + 1, buildD = max.getZ() - min.getZ() + 1;

        // ===================================================================
        // ETAPE 0 : PRE-CHARGEMENT DE LA ZONE, AVANT TOUT AUTRE ACCES
        // ===================================================================
        //
        // FIX CRITIQUE (log : « citadel : 113930 blocs » puis PLUS RIEN, freeze
        // definitif -- le log s'arretait avant meme la ligne « prepZone : N
        // arbres sauves »).
        //
        // CAUSE : scanTrees() etait la toute premiere operation, et il appelle
        // deepluckyblock.util.SafeSurface.height(level, ) sur CHAQUE colonne de la zone (~25 000). Sur un
        // chunk NON CHARGE, getHeight() force sa GENERATION COMPLETE, de facon
        // SYNCHRONE, sur le thread serveur. Or une structure apparait LOIN du
        // joueur : aucun de ses ~110 chunks n'est charge. Le serveur partait
        // donc generer 110 chunks de zero en plein tick, sans aucun log, et
        // n'en revenait jamais. Le preload etale que j'avais ajoute existait
        // bien -- mais dans smoothPass(), c'est-a-dire BIEN TROP TARD.
        //
        // CORRECTIF : la zone est chargee EN PREMIER, par paquets de 8 chunks
        // par tick (preloadChunksBatched). Tout le reste du pipeline ne
        // demarre qu'une fois la zone entierement en memoire, et ne touche donc
        // plus jamais un chunk absent.
        PHASE_T0 = System.currentTimeMillis();
        // B3 : le chrono inter-etapes doit etre rearme lui aussi a chaque pipeline.
        // Sans ca, le PREMIER step() d'une structure mesurait tout le temps d'inactivite
        // ecoule depuis le DERNIER step de la structure precedente (log en jeu :
        // « 47531005 ms de temps REEL » = ~13 h d'attente entre deux evenements).
        LAST_STEP_MS = 0L;
        resetNaturalReference();   // T21 : nouvelle structure -> nouvelle reference naturelle
        // T155 : le callback chunk-local doit couvrir TOUTE la zone finale,
        // pas uniquement les 63 chunks du coeur terrain. Le test T153 montrait
        // 99 chunks suivis mais seulement 63 photographiés/nettoyés : les 36
        // chunks de couronne conservaient donc leur canopée. On demande ici la
        // même boîte finale que ChunkKeeper ; chaque arrivée FULL appelle
        // streamLoadedChunk exactement une fois via STREAMED_CHUNKS.
        int ring0 = terrainRing() + NATURALIZE_EXTRA_RING;
        int px0 = min.getX() - ring0, pz0 = min.getZ() - ring0;
        int px1 = max.getX() + ring0, pz1 = max.getZ() + ring0;
        deepluckyblock.util.DebugLog.structure(
                "prepZone 0/11 : pre-chargement de la zone {}x{} AVANT tout acces...",
                px1 - px0 + 1, pz1 - pz0 + 1);

        // T46 : le COEUR (emprise + 48 blocs) est la seule zone qu'on ATTEND.
        // L'anneau de terrain est demande en parallele mais ne bloque pas : passe
        // le budget, le pipeline demarre (les passes sautent les colonnes
        // absentes, aucune generation synchrone n'est declenchee).
        final int coreX0 = min.getX() - PRELOAD_CORE_MARGIN, coreZ0 = min.getZ() - PRELOAD_CORE_MARGIN;
        final int coreX1 = max.getX() + PRELOAD_CORE_MARGIN, coreZ1 = max.getZ() + PRELOAD_CORE_MARGIN;
        LAST_TREES = new ArrayList<>();
        STREAMED_CHUNKS.clear();
        MODIFIED_CHUNK_KEYS.clear();
        // T153 : matrice finale allouee AVANT la premiere future de chunk. Chaque
        // chunk y photographie sa part de nappe dès son arrivée; fixwater ne
        // devra plus refaire un scan d'initialisation global pour connaître l'eau.
        NW_X0 = px0; NW_Z0 = pz0; NW_W = px1 - px0 + 1; NW_H = pz1 - pz0 + 1;
        NATURAL_WATER = new boolean[NW_W][NW_H];
        NATURAL_WATER_COUNT = 0;
        // T303-PERF : au-dela de SMOOTH_RING + 6 blocs (marge de canopee maximale), le sol n'est
        // jamais modifie par le lissage : preserver les arbres vanilla intacts au lieu de les
        // raser (streamLoadedChunk) puis de les replanter (ReplantJob) divise par ~3 les deux passes en foret dense !
        int clearMargin = terrainRing() + 6;
        STREAM_CLEAR_X0 = min.getX() - clearMargin; STREAM_CLEAR_Z0 = min.getZ() - clearMargin;
        STREAM_CLEAR_X1 = max.getX() + clearMargin; STREAM_CLEAR_Z1 = max.getZ() + clearMargin;
        // T289 / T303 : la MERE de zone est installee juste AVANT le chargement —
        // damier couvrant TOUTE la zone finale tenue + halo externe de 3 chunks.
        // Mother est seule responsable des chunks de la STRUCTURE (setStructureBounds)
        // et commande tous les enfants des contours.
        ACTIVE_SNOW_SPREAD = null;
        deepluckyblock.util.TerrainMother motherInit =
                deepluckyblock.util.TerrainMother.begin(px0 >> 4, pz0 >> 4, px1 >> 4, pz1 >> 4);
        motherInit.setStructureBounds(min.getX() >> 4, min.getZ() >> 4, max.getX() >> 4, max.getZ() >> 4);
        primeMotherHalo(level, motherInit, px0 >> 4, pz0 >> 4, px1 >> 4, pz1 >> 4);
        preloadChunksBatched(level, px0, pz0, px1, pz1, px1 - px0 + 1, pz1 - pz0 + 1,
                coreX0, coreZ0, coreX1, coreZ1, PRELOAD_TOTAL_BUDGET_MS,
                cp -> streamLoadedChunk(level, cp.x, cp.z, topY), () -> {
            step("prepZone 0/11 : zone chargee, demarrage du pipeline");
            // T290 (ordre client 25/10 : « new idee, add ia to mother ») : le
            // damier vient d'etre peuple par les enfants — la mere consulte
            // SON IA en tache de fond (desactivee par defaut ; activee par
            // -Ddlb.motherAi=on et un Ollama local). Zero blocage ici : la
            // reponse est attendue une seule fois (1500 ms max) au premier
            // calcul de densite de neige ; au-dela, regime deterministe.
            deepluckyblock.util.TerrainMother m290 = deepluckyblock.util.TerrainMother.current();
            if (m290 != null) m290.startAiConsultation();
            // T103 : PREMIER GESTE APRES CHARGEMENT -- memoriser la nappe d'eau
            // VANILLA (monde encore intact) sur toute la zone chargee. fixLiquids
            // sera borne a cette base : « reprendre la meme base que vanilla et
            // l'expender », sans jamais creer de lac artificiel sur la terre.
            captureNaturalWater(level, px0, pz0, px1 - px0 + 1, pz1 - pz0 + 1);
            // === T13 : GEL DE L'EAU (guide, section 27 : « Water Damming ») ===
            // AVANT de toucher au terrain, l'eau de la zone est retiree et son
            // etat exact memorise : le smooth/carve/fill travaillent ensuite sur
            // une zone SECHE (aucune cascade, aucune eau suspendue), et l'eau est
            // restituee intelligemment a la fin du decorate. C'est le
            // remplacement SANS matiere des anciens barrages en blocs (qui
            // laissaient des spheres visibles, rapportees en jeu).
            // === T23 : L'EAU N'EST PLUS TOUCHEE DU TOUT (consigne utilisateur, 20/09 17:12) ===
            // « tu as vide l'eau, a force l'eau ds murs a ne pas s'update, a tente
            //  quelque chose mais ca rend vraiment mal ! » ; « je vois enormement
            //  d'eau pas update » ; « tu as tres mal importe le truc de barrage d'eau ».
            //
            // Decision : le pipeline ne retire plus une seule goutte d'eau et ne pose
            // plus un seul bloc de barrage. Retirer puis reposer 34 000 blocs d'eau
            // laissait des murs/des trous et restait le principal defaut visuel du
            // mod. Le relief est desormais retravaille AUTOUR de l'eau : les plans
            // d'eau sont exclus du lissage (T20), ne sont ni recreuses ni remblayes,
            // et les raccords de berge existants (guardWaterEdges, clearWaterPockets,
            // fixWaterNearStructure) suffisent. WaterDam reste disponible pour le
            // diagnostic et la commande manuelle /dlbtest water.
            deepluckyblock.util.DebugLog.setPhase("preparation du terrain (eau intacte)");
            {
            // T145 : photographie differee avant toute edition, mais seulement
            // lorsque les 99 chunks de la zone finale sont FULL.
            step("prepZone 1/11 : chunks disponibles deja photographies/nettoyes en flux");
            // T-HABILL.4 : echantillonne les palettes de surface AVANT la moindre
            // edition (invariant I1) puis les CONGELE pour la future passe
            // dressAndPlant. Aucun setBlock : mesure et journal seulement.
            {
                long tPal0 = System.currentTimeMillis();
                sampleZonePalettes(level, min, max);
                step("prepZone 1b/11 : palettes de surface echantillonnees en "
                        + (System.currentTimeMillis() - tPal0) + " ms (aucune edition)");
            }
            PREP_STARTED.add(chainKey);
            prepZoneAfterPreload(level, min, max, foundationBaseY, topY, () -> {
                // La chaine terrain est rendue au moment ou l'appelant reprend la
                // main (le paste peut alors demarrer) : la suite de terrain
                // (carve/decorate) la reprendra quand ce sera son tour.
                PREP_STARTED.remove(chainKey);
                deepluckyblock.util.TerrainChain.release(chainKey);
                if (onReady != null) onReady.run();
            });
            }   // T23 : fin du bloc "eau intacte" (ex-fin du gel WaterDam)
        });
    }

    private static void prepZoneAfterPreload(ServerLevel level, BlockPos min, BlockPos max,
                                             int foundationBaseY, int topY, Runnable onReady) {
        // T145 : le preload 63 chunks pouvait expirer puis scanTrees travaillait
        // pendant la generation des 99 chunks suivis : 6,6 s de scan + 3,9 s
        // d'attente, avec 524 demandes concurrentes. Aucune lecture terrain avant
        // que ChunkKeeper confirme la zone finale FULL. Cette attente remplace ces
        // couts, elle ne s'y ajoute pas.
        String waitKey = chainTag(min, max);
        long waitStart = FULL_WAIT_SINCE.computeIfAbsent(waitKey, k -> System.currentTimeMillis());
        if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)
                && System.currentTimeMillis() - waitStart < FULL_WAIT_MAX_MS) {
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1,
                    () -> prepZoneAfterPreload(level, min, max, foundationBaseY, topY, onReady));
            return;
        }
        boolean full = deepluckyblock.util.ChunkKeeper.zoneComplete(level);
        FULL_WAIT_SINCE.remove(waitKey);
        if (!full) deepluckyblock.util.DebugLog.structure(
                "T146 : attente zone FULL plafonnee a {} ms -- demarrage sur chunks prets, les passes rattrapent le reste",
                FULL_WAIT_MAX_MS);
        // T154 : la zone suivie est plus grande que les 63 chunks du preload.
        // Traiter ici tous les chunks finaux déjà disponibles garantit que les
        // feuilles des 36 chunks de couronne ne survivent pas au clear. Chaque
        // chunk garde son verrou STREAMED_CHUNKS : aucune double photographie.
        int finalCx0 = (min.getX() - terrainRing() - NATURALIZE_EXTRA_RING) >> 4;
        int finalCz0 = (min.getZ() - terrainRing() - NATURALIZE_EXTRA_RING) >> 4;
        int finalCx1 = (max.getX() + terrainRing() + NATURALIZE_EXTRA_RING) >> 4;
        int finalCz1 = (max.getZ() + terrainRing() + NATURALIZE_EXTRA_RING) >> 4;
        for (int cx = finalCx0; cx <= finalCx1; cx++)
            for (int cz = finalCz0; cz <= finalCz1; cz++)
                if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) // T301-B
                    streamLoadedChunk(level, cx, cz, topY);

        // T305-ULTRA-5S : streamLoadedChunk vient deja de scanner les arbres (LAST_TREES),
        // de photographier NATURAL_WATER et de peupler les palettes sur chaque chunk FULL !
        sampleZonePalettes(level, min, max);
        deepluckyblock.util.DebugLog.setPhase("prepZone A3->A4 bilan mere/enfants");
        boolean motherOrdersSmoothTmp = true;
        {
            deepluckyblock.util.TerrainMother m303 = deepluckyblock.util.TerrainMother.current();
            if (m303 != null) {
                try {
                    m303.refreshAiConsultation();
                    deepluckyblock.util.MotherAISnowDirector.SnowPlan aiP = m303.activeAiPlan();
                    deepluckyblock.util.TerrainMother.MotherVerdict v = m303.compileVerdict();
                    if (aiP != null) {
                        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-MOTHER-AI] IA mere active ({}) sur damier complet ({}/{} enfants enneiges) : "
                                        + "rayon={} chunk(s), boosts_enfants={}, latence={} ms",
                                aiP.model(), v.snowyChildren(), v.totalChildren(),
                                aiP.radiusChunks(), aiP.childAuraBoost().size(), aiP.latencyMs());
                    } else {
                        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-MOTHER-AI] IA mere (enabled={}) : damier sec ou heuristique ({}/{} enfants enneiges) -> rayon={} chunk(s)",
                                deepluckyblock.util.MotherAISnowDirector.isEnabled(),
                                v.snowyChildren(), v.totalChildren(), v.snowAuraRadiusChunks());
                    }
                    int refilledCols = v.requestRefill() ? executeContourChildRefill(level, m303, min, max) : 0;
                    // T305-COLLAR16 : on active toujours le smooth brush radial WorldEdit
                    // afin de garantir le collier bas de 1 chunk (16 blocs, Y0..Y0-2 max apres smooth) !
                    motherOrdersSmoothTmp = true;
                    deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-MOTHER] bilan enfants A3->A4 : {} enfants ouverts (coeur structure={}, contours={}), "
                                    + "Y_haut={}, ecart_inter_chunks_struct={}, saut_mur_max={}, murs={}, crevasses={}, "
                                    + "isSnowy={} (aura={} chunk(s)) -> refill={} (crevasses comblees={}), smooth={}",
                            v.totalChildren(), v.coreChildren(), v.contourChildren(),
                            v.highestGroundY(), v.worstStructureChunkGap(), v.maxStepJump(),
                            v.wallChildren(), v.crevasseChildren(), v.snowyChildren(),
                            v.snowAuraRadiusChunks(), v.requestRefill(), refilledCols, motherOrdersSmoothTmp);
                } catch (Throwable t) {
                    deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-MOTHER] bilan enfants A3->A4 interrompu sans impact pipeline : {}", t.toString());
                }
            }
        }
        final boolean motherOrdersSmooth = motherOrdersSmoothTmp;

        clearFootprint(level, min, max, topY, () -> {
            step("prepZone : chunks centraux + clearFootprint termines AVANT preparation");
            if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, min, max))
                protectFootprint(min, max);
            prefillFoundation(level, min, max, foundationBaseY, () -> {
                step("prepZone 2/11 : prefillFoundation termine");
                // T305-ULTRA-5S : streamLoadedChunk a deja retire tout le decor de surface des chunks FULL
                // en ecriture directe LevelChunkSection ; on rattrape uniquement les chunks arrives entre-temps.
                for (int cx = finalCx0; cx <= finalCx1; cx++)
                    for (int cz = finalCz0; cz <= finalCz1; cz++)
                        if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz))
                            streamLoadedChunk(level, cx, cz, topY);
                step("prepZone 3/11 : clearSurfaceDecor fusionne dans streamLoadedChunk (T305)");
                {
                    step("prepZone 7/11 : clearWaterPockets supprime (T171, fixwater seul)");
                    step("prepZone 7b/11 : fixwater pre-smooth redondant supprime (T126)");
                    Runnable afterSmoothA9 = () -> {
                        step("prepZone 5+6/11 : smooth brush radial WorldEdit + collier 1 chunk termine");
                        // T305-ULTRA-5S : suppression du verifyGrassSurface pre-paste (3,5 s ecrasees
                        // immediatement par dressAndPlant + forceSnowLayerSweep post-pose).
                        runWithoutRedundantFixWater(() -> {
                            step("prepZone : terrain pret pour paste immediat (T305 <= 5s)");
                            onReady.run();
                        });
                    };
                    if (motherOrdersSmooth) {
                        smoothPassGradual(level, min, max, afterSmoothA9);
                    } else {
                        afterSmoothA9.run();
                    }
                }
            });
        });
    }

    /**
     * Retire les poches d'eau residuelles dans le trou de la structure et dans
     * une couronne de securite de 6 blocs. On scanne toute la hauteur, et pas
     * seulement la surface : cela corrige les poches situees a Y+1, Y+2, etc.
     *
     * Version TRANCHEE (voir ColumnPass) : la variante sans callback lance la
     * passe et rend la main immediatement ; celle avec onDone enchaine une fois
     * toutes les colonnes traitees.
     */
    private static void clearWaterPockets(ServerLevel level, BlockPos min, BlockPos max) {
        clearWaterPockets(level, min, max, null);
    }

    private static void clearWaterPockets(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        final int margin = 6;
        final int y0 = Math.max(level.getMinBuildHeight(), min.getY() - 8);
        final int y1 = Math.min(level.getMaxBuildHeight() - 1, max.getY() + 8);
        final int[] removed = {0};
        startColumnPass(level, "clearWaterPockets", columnsOf(min, max, margin), 128, col -> {
            removed[0] += clearWaterColumn(level, col[0], col[1], y0, y1);
        }, () -> {
            if (removed[0] > 0)
                deepluckyblock.util.DebugLog.structure(
                        "clearWaterPockets : {} blocs d'eau retires dans la zone structure", removed[0]);
            if (onDone != null) onDone.run();
        });
    }

    /** Une colonne de clearWaterPockets : renvoie le nombre de blocs d'eau retires. */
    private static int clearWaterColumn(ServerLevel level, int x, int z, int y0, int y1) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int removed = 0;
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.contains(level, x, z))
            y0 = Math.max(y0, CLEARANCE_PLAN.groundY() + 1);
        for (int y = y1; y >= y0; y--) {
            pos.set(x, y, z);
            BlockState state = level.getBlockState(pos);
            if (state.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) {
                level.setBlock(pos, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                removed++;
            }
        }
        return removed;
    }

    // The new overload clears the whole sky column strictly ABOVE the selected floor.
    // The legacy overload deliberately retains its old behavior until its caller is migrated.
    private static void clearFootprint(ServerLevel level, BlockPos min, BlockPos max, int topY, Runnable onDone) {
        final ClearancePlan plan = CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, min, max)
                ? CLEARANCE_PLAN : null;
        new ClearFootprintJob(level, min, max, topY, plan, onDone).slice();
    }

    /**
     * T108 (consigne dev 30/09 : « on met plusieurs secondes a tout supprimer !
     * ca serait pas plus simple de set de l'air direct dans tout les chunks
     * comme ca sa supprime ? » -- 92 s mesurees sur le clear generique, 69 864
     * colonnes au run crimson) : le clear passe CHUNK PAR CHUNK et ecrit
     * DIRECTEMENT dans les palettes de sections, exactement le modele T101 du
     * clear crimson (« CLEAR COMPLETE 304 chunks » -- prouve en production).
     *
     * <p>On n'appelle PLUS JAMAIS level.setBlock() bloc par bloc : chaque
     * setBlock declenchait verification de voisins + heightmap + relumiere par
     * bloc. Desormais, par section : boucle (lx,ly,lz) bornee aux plafonds et
     * planchers PAR COLONNE (identiques a l'ancien code : MOTION_BLOCKING_NO_LEAVES
     * en plancher legacy / groundY du plan, WORLD_SURFACE-1 en plafond plan /
     * topY legacy), reecriture states.set(..., air), recalcBlockCounts,
     * updateSectionStatus, puis UNE FOIS par chunk : primeHeightmaps,
     * setUnsaved, tryScheduleUpdate. Filtres INCHANGES : L'air et la bedrock ne
     * sont jamais reecrits, et l'appelant legacy ne retire que le terrain
     * naturel (isNaturalTerrain). Les blocs-entites du volume sont liberes
     * proprement AVANT toute ecriture palette (sinon fantomes tickants). Repli
     * synchronne par chunk (ProtoChunk ou acces atypique) = ancien chemin
     * setBlock, securite d'abord, vitesse ensuite. Tranche de 40 ms par tick
     * (le budget T91 des passes terrain) : un chunk ~1-3 ms, jamais de freeze.
     */
    private static final class ClearFootprintJob {
        private final ServerLevel level;
        private final BlockPos min, max;
        private final int topY;
        private final ClearancePlan plan;
        private final Runnable onDone;
        private final int cx0, cx1, cz0, cz1;
        private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        private int cx, cz, chunksDone, fallbackChunks;
        private long removed;

        ClearFootprintJob(ServerLevel level, BlockPos min, BlockPos max, int topY,
                          ClearancePlan plan, Runnable onDone) {
            this.level = level; this.min = min; this.max = max; this.topY = topY;
            this.plan = plan; this.onDone = onDone;
            this.cx0 = min.getX() >> 4; this.cx1 = max.getX() >> 4;
            this.cz0 = min.getZ() >> 4; this.cz1 = max.getZ() >> 4;
            this.cx = cx0; this.cz = cz0;
        }

        /** Plancher de colonne = logique historique, inchangee. */
        private int columnFloor(int x, int z) {
            return plan == null
                    ? deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z)
                    : plan.groundY();
        }

        /** Plafond de colonne = logique historique, inchangee. */
        private int columnCeiling(int x, int z) {
            // T303 : clear strictement au-dessus de Y0 structure jusqu'au ciel
            // (les sections vides au-dessus de WORLD_SURFACE sont sautees en O(1) via sec.hasOnlyAir()).
            return plan == null ? topY : (level.getMaxBuildHeight() - 2);
        }

        void slice() {
            deepluckyblock.util.TerrainChain.heartbeat();
            deepluckyblock.util.ChunkKeeper.keep(level);
            if (!deepluckyblock.util.ChunkKeeper.zoneLoaded(level, min, max)) {
                deepluckyblock.util.DebugLog.setPhase("clearFootprint : attente emprise ChunkKeeper");
                resume();
                return;
            }
            deepluckyblock.util.DebugLog.setPhase("clearFootprint : edition sections");
            long deadline = System.nanoTime() + 40_000_000L;   // 40 ms : budget des passes terrain T91
            while (cx <= cx1 && System.nanoTime() < deadline) {
                var chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz); // T301-B
                if (chunk == null) {
                    deepluckyblock.util.SafeSurface.reRequest(level, cx, cz);
                    resume();
                    return;
                }
                if (chunk instanceof net.minecraft.world.level.chunk.LevelChunk lc) {
                    removed += clearChunkDirect(lc);
                } else {
                    fallbackChunks++;
                    removed += clearChunkPerColumn(chunk);
                }
                chunksDone++;
                if (++cz > cz1) { cz = cz0; cx++; }
            }
            if (cx <= cx1) { resume(); return; }
            deepluckyblock.util.SafeSurface.clearCache();
            deepluckyblock.util.DebugLog.structure(
                    "clearFootprint (T108 direct-sections): {} blocks removed on {} chunks{}; selected solid floor={} (exclusive clearance)",
                    removed, chunksDone,
                    fallbackChunks > 0 ? " (" + fallbackChunks + " via repli setBlock)" : "",
                    plan == null ? "legacy caller: not provided" : plan.groundY());
            if (onDone != null) onDone.run();
        }

        private void resume() {
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
        }

        /** Chemin rapide : ecriture directe de palette (T101/T108). */
        private long clearChunkDirect(net.minecraft.world.level.chunk.LevelChunk chunk) {
            long n = 0;
            int baseX = chunk.getPos().getMinBlockX(), baseZ = chunk.getPos().getMinBlockZ();
            int lx0 = Math.max(0, min.getX() - baseX), lx1 = Math.min(15, max.getX() - baseX);
            int lz0 = Math.max(0, min.getZ() - baseZ), lz1 = Math.min(15, max.getZ() - baseZ);
            if (lx0 > lx1 || lz0 > lz1) return 0;
            // 1) blocs-entites du volume (y compris dans la fourchette de leurs
            //    colonnes) : liberes AVANT toute ecriture palette.
            java.util.List<BlockPos> kill = null;
            for (BlockPos be : chunk.getBlockEntities().keySet()) {
                int bex = be.getX() - baseX, bez = be.getZ() - baseZ;
                if (bex < lx0 || bex > lx1 || bez < lz0 || bez > lz1) continue;
                int floor = columnFloor(be.getX(), be.getZ());
                int ceiling = columnCeiling(be.getX(), be.getZ());
                if (be.getY() > floor && be.getY() <= ceiling) {
                    if (kill == null) kill = new ArrayList<>();
                    kill.add(be.immutable());
                }
            }
            if (kill != null) for (BlockPos bp : kill) level.removeBlockEntity(bp);
            // 2) ecriture palette directe, section par section.
            BlockState air = Blocks.AIR.defaultBlockState();
            var sections = chunk.getSections();
            int minB = level.getMinBuildHeight() + 1, maxB = level.getMaxBuildHeight() - 2;
            boolean anyTouched = false;
            for (int i = 0; i < sections.length; i++) {
                net.minecraft.world.level.chunk.LevelChunkSection sec = sections[i];
                if (sec == null || sec.hasOnlyAir()) continue;
                int secY = chunk.getSectionYFromSectionIndex(i);
                int sy = secY << 4;
                if (sy > maxB || sy + 15 < minB) continue;
                var states = sec.getStates();
                boolean touched = false;
                for (int lz = lz0; lz <= lz1; lz++) {
                    for (int lx = lx0; lx <= lx1; lx++) {
                        int x = baseX + lx, z = baseZ + lz;
                        int yTop = columnCeiling(x, z);
                        int floor = columnFloor(x, z);
                        int ly0 = Math.max(Math.max(floor + 1, minB) - sy, 0);
                        int ly1 = Math.min(Math.min(yTop, maxB) - sy, 15);
                        if (ly0 > ly1) continue;
                        for (int ly = ly0; ly <= ly1; ly++) {
                            BlockState prev = states.get(lx, ly, lz);
                            if (prev.isAir() || prev.getBlock() == Blocks.BEDROCK) continue;
                            // Appelant legacy : terrain naturel seulement (filtre inchange).
                            if (plan == null && !isNaturalTerrain(prev)) continue;
                            // T175 : getBlockEntities() ne contient pas forcément
                            // encore les NBT différés d'un chunk fraîchement chargé.
                            // Nettoyer aussi par position lorsqu'un état BE est
                            // remplacé via la palette directe.
                            if (prev.hasBlockEntity())
                                chunk.removeBlockEntity(new BlockPos(x, sy + ly, z));
                            states.set(lx, ly, lz, air);
                            touched = true; n++;
                        }
                    }
                }
                if (touched) {
                    anyTouched = true;
                    sec.recalcBlockCounts();
                    level.getChunkSource().getLightEngine().updateSectionStatus(
                            net.minecraft.core.SectionPos.of(chunk.getPos(), secY), sec.hasOnlyAir());
                }
            }
            // 3) une seule fois par chunk : heightmaps + flush lumiere + sauvegarde.
            if (anyTouched) {
                net.minecraft.world.level.levelgen.Heightmap.primeHeightmaps(chunk,
                        LIVE_HEIGHTMAPS);
                chunk.setUnsaved(true);
                level.getChunkSource().getLightEngine().tryScheduleUpdate();
                markChunkModified(chunk);
            }
            return n;
        }

        /** Repli (ProtoChunk ou acces atypique) : ancien chemin colonne par colonne, setBlock. */
        private long clearChunkPerColumn(net.minecraft.world.level.chunk.ChunkAccess chunk) {
            long n = 0;
            int baseX = chunk.getPos().getMinBlockX(), baseZ = chunk.getPos().getMinBlockZ();
            int lx0 = Math.max(0, min.getX() - baseX), lx1 = Math.min(15, max.getX() - baseX);
            int lz0 = Math.max(0, min.getZ() - baseZ), lz1 = Math.min(15, max.getZ() - baseZ);
            for (int lx = lx0; lx <= lx1; lx++) {
                for (int lz = lz0; lz <= lz1; lz++) {
                    int x = baseX + lx, z = baseZ + lz;
                    int floor = columnFloor(x, z);
                    int ceiling = columnCeiling(x, z);
                    for (int y = ceiling; y > floor; y--) {
                        BlockState state = level.getBlockState(pos.set(x, y, z));
                        if (state.isAir() || state.is(Blocks.BEDROCK)) continue;
                        if (plan == null && !isNaturalTerrain(state)) continue;
                        level.setBlock(pos, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                        n++;
                    }
                }
            }
            return n;
        }
    }

    // Avant le smooth : remplit les vides SOUS la structure (emprise + 3 radius)
    // avec du grass block, du niveau de base de la structure jusqu'au premier bloc
    // solide. Garantit qu'il n'y a aucun vide sous la structure (pas de flottaison).
    // Batche via schedule.
    /** T236 : rendu visible au paquet pour le re-ancrage post-terrain de
     * Structures5Procedure (remplissage du manque sous la structure decalee). */
    /** T289 : A6 DESACTIVE sur ordre client (peut etre reactive plus tard). */
    private static final boolean PREFILL_FOUNDATION_ENABLED = false;

    static void prefillFoundation(ServerLevel level, BlockPos min, BlockPos max, int foundationBaseY, Runnable onDone) {
        // T289 (ordre client 21/10 : « pour l'instant desactive le a6, on le
        // remettra peut etre plus tard ») : le pre-remplissage de fondation
        // (grass_block sous l'emprise+3 dans les vides) est DESACTIVE — la
        // structure s'insere sur le terrain prepare par clearFootprint +
        // smooth ; tout le mecanisme reste en place ici pour reactivation.
        if (!PREFILL_FOUNDATION_ENABLED) {
            deepluckyblock.util.DebugLog.structure(
                    "prefillFoundation DESACTIVE (T289, ordre client -- A6 coupe pour reevaluation)");
            if (onDone != null) onDone.run();
            return;
        }
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int minBuild = level.getMinBuildHeight();
        int[] filled = {0};
        startColumnPass(level, "prefillFoundation", columnsOf(min, max, 0), BATCH_COLS * 4, col -> {
            int x = col[0], z = col[1];
            int surface = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
            // T154 : l'ancien test était inversé. Il remplissait les cavernes
            // sous un terrain déjà plus haut que la base (55 480 écritures sur
            // dragon), et ignorait précisément les colonnes où la base flottait.
            // Une fondation n'est requise que dans l'espace entre une base plus
            // haute et le premier sol situé dessous.
            if (foundationBaseY <= surface) return;
            int y = foundationBaseY, depth = 0;
            while (y >= minBuild && depth < 64) {
                BlockState state = level.getBlockState(mut.set(x, y, z));
                if (!state.isAir() && state.blocksMotion()) break;
                level.setBlock(mut, Blocks.GRASS_BLOCK.defaultBlockState(), FAST_FLAG);
                filled[0]++; y--; depth++;
            }
        }, () -> {
            if (filled[0] > 0) deepluckyblock.util.DebugLog.structure("prefillFoundation: {} blocks filled", filled[0]);
            if (onDone != null) onDone.run();
        });
    }

    // FIX CRITIQUE (rapporte en jeu : structure "Sylvan Citadel" spawnee a
    // moitie dans le vide, log "deltaY anormal apres smooth ... BORNE a -4").
    // Appelee en tout DERNIER recours, juste avant le paste reel, quand le
    // garde-fou MAX_POST_SMOOTH_DELTA_Y a du borner un effondrement de terrain
    // plus important que ce qu'il autorise a suivre (ravin/grotte/falaise
    // demasque par le smooth SEULEMENT APRES que verifyGrassSurface/
    // naturalize/cleanupZone de prepZone() aient deja tourne -- donc AUCUNE
    // des passes automatiques normales ne traite plus cette zone).
    //
    // CORRECTIF DEMANDE (retour utilisateur, ancien correctif juge
    // insuffisant : "il faut en dessous bien aplanir et creer la plateforme,
    // smooth le terrain en grand pour que le nouveau terrain soit
    // parfaitement blend, avec sur la stone des grass block pour rendre la
    // stone invisible, replanter si necessaire") : l'ancien backfillVoidGap
    // se contentait de boucher le trou EXACT sous l'emprise avec de la pierre
    // brute -- aucun raccord avec le relief environnant (mur vertical de
    // pierre nue a la limite de l'emprise), aucune herbe, aucune
    // replantation. Remplace par une VRAIE construction de plateforme :
    //   1. Sous l'emprise complete de la structure (+ marge de securite) :
    //      plateau plat solide (pierre en profondeur, terre pres de la
    //      surface, herbe en surface) au niveau ou la structure va etre
    //      posee -- garantit qu'aucune colonne du footprint ne reste creuse.
    //   2. Une COURONNE DE RACCORD (rampe en pente lineaire) autour du
    //      plateau, sur RAMP_RING blocs, qui descend/monte progressivement
    //      du niveau du plateau JUSQU'AU niveau REEL du terrain naturel deja
    //      mesure (realTerrainY) -- exactement le "smooth le terrain en
    //      grand pour blend" demande : plus de falaise nette, un talus doux.
    //   3. Chaque colonne traitee recoit un CAPPING D'HERBE explicite en
    //      surface (grass_block, ou neige si biome enneige) : la pierre
    //      utilisee pour combler/soutenir n'est donc JAMAIS visible.
    //   4. La replantation des arbres et la re-vegetalisation (fleurs,
    //      herbes hautes, champignons) de cette zone sont deja garanties
    //      ENSUITE par decorate() (naturalize + replantTrees, appeles apres
    //      le carve sur min/max reels de la structure + terrainRing() +
    //      NATURALIZE_EXTRA_RING, qui englobe cette couronne de raccord tant
    //      que RAMP_RING <= terrainRing()).
    private static final int PLATFORM_MAX_FILL_DEPTH = 64;
    // Largeur de la rampe de raccord (blocs) entre le plateau plat sous la
    // structure et le terrain naturel deja mesure. Volontairement <=
    // terrainRing() (14 a 48 selon la taille du build) pour que la
    // re-vegetalisation automatique de decorate() couvre bien toute la zone.
    private static final int RAMP_RING = 16;
    /** Temps maximal accorde au chargement des chunks dans backfillVoidGap. */
    private static final long BACKFILL_LOAD_BUDGET_MS = 1500;

    public static void backfillVoidGap(ServerLevel level, BlockPos pasteMin, BlockPos pasteMax, int realTerrainY) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int platformFloorY = pasteMin.getY() - 1;
        int minBuild = level.getMinBuildHeight();
        int maxBuild = level.getMaxBuildHeight() - 1;
        int ring = Math.min(RAMP_RING, terrainRing());

        int x0 = pasteMin.getX() - ring, x1 = pasteMax.getX() + ring;
        int z0 = pasteMin.getZ() - ring, z1 = pasteMax.getZ() + ring;

        // Pre-chargement des chunks de la zone (comme smoothPass) : sans ca,
        // getHeight() sur un chunk non genere renverrait une hauteur fantome.
        //
        // Cette passe tourne APRES le paste, donc les chunks du coeur sont deja
        // charges ; seules les bordures de l'anneau peuvent manquer. On borne
        // tout de meme le temps passe (meme cause de freeze que smoothPass :
        // generation synchrone loin du joueur) et on tolere un chunk manquant,
        // la colonne correspondante etant simplement laissee en l'etat.
        long loadStart = System.currentTimeMillis();
        for (int ccx = x0 >> 4; ccx <= x1 >> 4; ccx++) {
            for (int ccz = z0 >> 4; ccz <= z1 >> 4; ccz++) {
                if (System.currentTimeMillis() - loadStart > BACKFILL_LOAD_BUDGET_MS) {
                    deepluckyblock.util.DebugLog.structure(
                            "backfillVoidGap : budget de chargement ({} ms) atteint, bordures restantes ignorees",
                            BACKFILL_LOAD_BUDGET_MS);
                    ccx = (x1 >> 4) + 1;
                    break;
                }
                // T49 : demande en tache de fond, aucune generation synchrone. Un
                // chunk absent est simplement ignore pour ce passage (le budget de
                // temps redevient alors reellement respecte).
                deepluckyblock.util.SafeSurface.request(level, ccx, ccz);
                if (!deepluckyblock.util.SafeSurface.loaded(level, ccx, ccz)) continue;
            }
        }

        // Graine du bruit de rampe : stable pour un site donne.
        long rampSeed = level.getSeed() ^ ((long) pasteMin.getX() * 7311871L)
                ^ ((long) pasteMin.getZ() * 5131717L) ^ 0x2A11AL;

        int filled = 0, capped = 0, cleared = 0;
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                // FIX (rapporte en jeu : "on voit clairement des bords
                // rectangulaires terrain tout autour de la structure" et "tout
                // descend en pente parfaite").
                //
                // Cette rampe utilisait elle aussi Math.max(dx,dz) (distance de
                // Tchebychev -> lignes de niveau CARREES) avec une interpolation
                // LINEAIRE : le talus autour de chaque structure etait donc un
                // tronc de pyramide a pente constante, parfaitement geometrique.
                //
                // On applique ici le meme traitement que dans smoothPass() :
                //   - distance euclidienne (coins arrondis) ;
                //   - contour ondule par bruit coherent, avec une rampe pour ne
                //     pas creer de marche au pied de la structure ;
                //   - profil en S (smoothstep) au lieu d'une droite, pour un
                //     raccord tangent au plateau et au terrain naturel.
                int dx = x < pasteMin.getX() ? pasteMin.getX() - x : (x > pasteMax.getX() ? x - pasteMax.getX() : 0);
                int dz = z < pasteMin.getZ() ? pasteMin.getZ() - z : (z > pasteMax.getZ() ? z - pasteMax.getZ() : 0);
                double dist = Math.sqrt((double) dx * dx + (double) dz * dz);
                if (dist > 0.0) {
                    double n = valueNoise2D(rampSeed, x * 0.060, z * 0.060) * 0.70
                             + valueNoise2D(rampSeed + 4242L, x * 0.150, z * 0.150) * 0.30;
                    double rampIn = Math.min(1.0, dist / 3.0);
                    dist = Math.max(0.0, dist + n * ring * 0.22 * rampIn);
                }

                int targetY;
                if (dist <= 0.0) {
                    targetY = platformFloorY; // plateau plat, exactement sous la structure
                } else if (dist >= ring) {
                    targetY = realTerrainY; // deja raccorde au terrain naturel
                } else {
                    double t = dist / (double) ring;
                    t = t * t * (3 - 2 * t); // smoothstep : plus de pente rectiligne
                    targetY = (int) Math.round(platformFloorY + (realTerrainY - platformFloorY) * t);
                }
                targetY = Math.max(minBuild + 1, Math.min(maxBuild - 1, targetY));

                boolean snowy = isSnowyCell(level, mut.set(x, targetY, z));   // T-HABILL.3 : cache par chunk (T71)
                BlockState capBlock = Blocks.GRASS_BLOCK.defaultBlockState();

                int curSurfaceY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                if (curSurfaceY < targetY) {
                    // Trou/vide sous le niveau vise : on remonte (pierre en
                    // profondeur, terre pres du sommet, herbe en surface).
                    int y = Math.max(curSurfaceY + 1, minBuild);
                    int depth = 0;
                    while (y <= targetY && depth < PLATFORM_MAX_FILL_DEPTH) {
                        BlockState fill = (y == targetY) ? capBlock
                                : (y >= targetY - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                        level.setBlock(mut.set(x, y, z), fill, FAST_FLAG);
                        filled++; y++; depth++;
                    }
                } else if (curSurfaceY > targetY) {
                    // FIX (rapporte en jeu : « tu as encore cree un trou », et
                    // dans le log : « 229830 blocs de surplomb retires »).
                    //
                    // Cette branche RASAIT tout terrain depassant la cible.
                    // C'est elle qui creusait la cuvette : sur un site vallonne
                    // la "cible" est plus basse que le relief, et on detruisait
                    // des centaines de milliers de blocs pour forcer un plateau.
                    //
                    // backfillVoidGap est un filet de securite contre une
                    // structure SUSPENDUE : son seul travail legitime est de
                    // COMBLER ce qui manque, jamais de creuser. On ne touche
                    // donc plus rien ici -- le terrain existant est conserve
                    // tel quel, et c'est le smooth de la couronne qui fond les
                    // abords.
                    // (aucune suppression : voir le commentaire ci-dessus)
                } else {
                    // Deja au bon niveau : on s'assure juste que la pierre/terre
                    // n'est jamais visible en surface (demande explicite).
                    BlockState top = level.getBlockState(mut.set(x, targetY, z));
                    if (top.is(Blocks.STONE) || top.is(Blocks.DIRT) || top.is(Blocks.COBBLESTONE)
                            || top.is(Blocks.DEEPSLATE) || top.is(Blocks.ANDESITE) || top.is(Blocks.DIORITE) || top.is(Blocks.GRANITE)) {
                        level.setBlock(mut, capBlock, FAST_FLAG);
                        capped++;
                    }
                }

                if (snowy)
                    placeSnowOrUnsnow(level, level.getSeed() ^ 0x5EED2433L, x, targetY, z);
                // T245 : degrade + patches + epaisseur variable ; refus =
                // de-neige de l'herbe exposee (anti dessus gris, anneau externe).
            }
        }
        if (filled > 0 || capped > 0 || cleared > 0) {
            deepluckyblock.util.DebugLog.warn(LOGGER, "[STRUCT5-VOID] plateforme de secours construite (raccord blend sur {} blocs) : {} blocs combles, {} blocs herbe/neige poses en surface, {} blocs de surplomb retires",
                    ring, filled, capped, cleared);
        }
    }


    // Avant le smooth : retire TOUS les decors de surface (feuilles, herbe, fleurs,
    // neige, vignes...) sur toute la zone GIGA. Sinon le smooth abaisse le terrain
    // et ces decors se retrouvent a flotter a leur ancienne position. Batche.
    /** T79 : « cette section contient de l'air OU du decor » -- sinon aucun setBlock. */
    private static final java.util.function.Predicate<BlockState> DECOR_INTERESTING =
            s -> s.isAir() || isSurfaceDecor(s);

    /**
     * T122 : purge garantie de TOUS les chunks qui intersectent la structure.
     * Contrairement au clear rectangulaire, les bornes sont alignees sur les
     * chunks : aucun chunk central ne peut rester vierge du nettoyage. On ne
     * retire ici que la vegetation naturelle, jamais le terrain.
     */
    private static void clearVegetationInStructureChunks(ServerLevel level, BlockPos min, BlockPos max,
                                                         Runnable onDone) {
        int x0 = (min.getX() >> 4) << 4, x1 = ((max.getX() >> 4) << 4) + 15;
        int z0 = (min.getZ() >> 4) << 4, z1 = ((max.getZ() >> 4) << 4) + 15;
        java.util.List<int[]> cols = new java.util.ArrayList<>((x1 - x0 + 1) * (z1 - z0 + 1));
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) cols.add(new int[]{x, z});
        java.util.concurrent.atomic.AtomicInteger removed = new java.util.concurrent.atomic.AtomicInteger();
        startColumnPass(level, "clearVegetation STRUCTURE-CHUNKS T122", cols, BATCH_COLS * 4, col -> {
            int x = col[0], z = col[1];
            ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, x >> 4, z >> 4);
            BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
            int top = Math.min(level.getMaxBuildHeight() - 1,
                    deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) + 2);
            int bottom = Math.max(level.getMinBuildHeight(),
                    (CLEARANCE_PLAN == null ? min.getY() : CLEARANCE_PLAN.groundY()) - 64);
            for (int y = top; y >= bottom; y--) {
                LevelChunkSection sec = sectionAt(chunk, y);
                if (sec != null && (sec.hasOnlyAir() || !sec.maybeHas(DECOR_INTERESTING))) {
                    y = Math.max(bottom, (y & ~15)) - 1;
                    continue;
                }
                BlockState state = readBlock(level, chunk, mut, x, y, z);
                if (isSurfaceDecor(state)) {
                    level.setBlock(mut, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                    removed.incrementAndGet();
                }
            }
        }, () -> {
            deepluckyblock.util.SafeSurface.clearCache();
            deepluckyblock.util.DebugLog.structure(
                    "clearVegetation STRUCTURE-CHUNKS T122 : {} bloc(s) vegetal(aux) retires dans {} chunk(s) centraux (zone alignee {}..{} / {}..{})",
                    removed.get(), (x1 - x0 + 1) / 16 * ((z1 - z0 + 1) / 16), x0 >> 4, x1 >> 4, z0 >> 4, z1 >> 4);
            if (onDone != null) onDone.run();
        });
    }

    private static void clearSurfaceDecor(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        // T137 : scanTrees a deja photographie exactement chaque arbre. Rebalayer
        // 43 a 89 blocs verticaux dans 11 656 colonnes coutait 14,1 s. Retirer
        // directement les blocs photographies est exhaustif pour les arbres ;
        // clearFootprint a deja vide toute l'emprise avant cette passe. Il ne
        // reste dans la couronne que les petits decors poses sur le sol, inspectes
        // dans une fenetre de 5 blocs autour de WORLD_SURFACE.
        int removedTrees = 0;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (SavedTree tree : LAST_TREES) {
            for (SavedBlock saved : tree.blocks()) {
                BlockState now = level.getBlockState(mut.set(tree.baseX() + saved.rx(), tree.groundY() + saved.ry(), tree.baseZ() + saved.rz()));
                if (isLog(now) || isLeaf(now) || isSurfaceDecor(now)) {
                    level.setBlock(mut, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                    removedTrees++;
                }
            }
        }
        final int treeBlocksRemoved = removedTrees;
        deepluckyblock.util.SafeSurface.clearCache();
        // T140 : clearFootprint a deja vide exhaustivement toute l'emprise et
        // les arbres de la couronne viennent d'etre retires depuis la photo.
        // Le second balayage de 58 280 cellules (5 niveaux x 11 656 colonnes)
        // coutait encore 9,8 s sous charge pour ne retirer que du petit decor,
        // ensuite couvert par verifyGrassSurface et le balayage flottant.
        deepluckyblock.util.DebugLog.structure(
                "clearSurfaceDecor T140 : {} bloc(s) d'arbre retires depuis la photographie; rescan vertical redondant supprime",
                treeBlocksRemoved);
        if (onDone != null) onDone.run();
    }

    /**
     * Decoration APRES paste + carve : herbe + replant des arbres sauves + naturalize
     * + cleanup (lave, eau courante fixee, feuilles volantes).
     */
    /**
     * T39 -- PHASE TERRAIN (AVANT la pose de la structure).
     *
     * <p>Consigne dev du 23/09 : « la structure doit paste en absolu dernier,
     * apres tous les smooths ». Tout le remodelage du terrain (failles, double
     * smooth, eau, berges, passe finale, /fixwater + /fixlava) est donc execute
     * ICI, et {@code afterTerrain} (le paste de la structure) n'est appele
     * qu'une fois le terrain DEFINITIF.
     */
    public static void decorateTerrainOnly(ServerLevel level, BlockPos min, BlockPos max, Runnable afterTerrain) {
        decorateChain(level, min, max, true, afterTerrain);
    }

    /**
     * T39 -- PHASE FINITIONS (APRES la pose de la structure).
     *
     * <p>Ne contient plus AUCUN remodelage de terrain : uniquement les decors
     * thematiques, les arbres sauves, la naturalisation, le nettoyage final et
     * la porte de stabilisation. C'est ce qui rend la regle « la structure est
     * posee en dernier » verifiable dans les logs.
     */
    public static void decorateFinish(ServerLevel level, BlockPos min, BlockPos max) {
        decorateFinish(level, min, max, false);
    }

    public static void decorateFinish(ServerLevel level, BlockPos min, BlockPos max, boolean raccordT240) {
        final String chainKey = chainTag(min, max);
        if (!deepluckyblock.util.TerrainChain.acquire(chainKey)) {
            deepluckyblock.util.DebugLog.structure(
                    "decorateFinish : chaine terrain occupee par {} -- reporte de {} ticks",
                    deepluckyblock.util.TerrainChain.owner(), CHAIN_WAIT_TICKS);
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + CHAIN_WAIT_TICKS,
                    () -> decorateFinish(level, min, max));
            return;
        }
        deepluckyblock.util.DebugLog.structure(
                "decorateFinish (POST-POSE, apres TOUS les fixwater) : decors + arbres + naturalisation (aucun smooth) -- T75");
        pulseStart(level, "decorateFinish");   // T291 (B) : pouls anti-silence, eteint dans le lambda de relachement
        // T507 : LA ZONE TENUE DOIT COUVRIR TOUT CE QUE L'HABILLAGE TRAVAILLE.
        // Elle s'arretait a terrainRing() (36) alors que dressAndPlant couvre
        // terrainRing() + NATURALIZE_EXTRA_RING (48) : les 12 chunks de la bande
        // exterieure n'etaient dans AUCUNE zone tenue. Or track() ne fait
        // qu'ETENDRE un rectangle : un chunk hors rectangle n'est ni epingle, ni
        // en attente, ni demande. Le keeper n'avait donc rien a signaler sur eux,
        // et le rattrapage -- qui ne juge que sur ce que le keeper connait --
        // annoncait « 0 en attente, chargeur au repos » sans mentir sur son
        // propre perimetre. C'est la bande sud qui manquait au run du 29/11.
        final int keepMarginFinish = terrainRing() + NATURALIZE_EXTRA_RING;
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(min.getX() - keepMarginFinish, min.getY(), min.getZ() - keepMarginFinish),
                new BlockPos(max.getX() + keepMarginFinish, max.getY(), max.getZ() + keepMarginFinish));
        protectFootprint(min, max);   // keep the pasted building out of cleanup/grass passes
        // T304-ORDER-GLACIS : fusion sol/structure + glacis continu tournent EN PREMIER (AVANT habillage,
        // replantation des arbres et balayage des flottants) !
        // Avant T304, enforceGlacisGradient tournait APRES replantTrees et sweepFloatingNaturalPass :
        // il coupait les arbres fraichement replantes dans le collier d'1 chunk (souches d'1 bloc + feuilles
        // suspendues), laissait 1 672 tapis Blocks.SNOW flotter en l'air et ecrasait le sol repeint en herbe brute !
        fuseGroundToStructure(level, min, max);
        enforceGlacisGradient(level, min, max);
        StructureScatterDecor.scatter(level, min, max, LAST_STRUCTURE_NAME);              // 16
        deepluckyblock.util.DebugLog.structure("decorate 5/5 : decors (scatter) poses");
        Runnable afterContourSmooth = () -> dressOrLegacy(level, min, max, true, () -> {
            replantTrees(level, LAST_TREES, min, max, () -> {
                sweepFloatingNaturalPass(level, min, max, () -> {
                    // T280 : degel selectif de la glace en croute formee pendant le chantier
                    thawFreshIce(level, min, max);
                    // T263 / T304 : sweep-neige rapide LevelChunkSection (sans jamais epaissir une neige flottante)
                    forceSnowLayerSweep(level, min, max);
                    // T283 : audit final ciel-libre juste apres le sweep
                    finalSnowyLayerAudit(level, min, max);
                    // T305-SNOWBLOCK : remplacer tout grass_block[snowy=true] de la zone structure centrale
                    // directement par Blocks.SNOW_BLOCK (elimine tout dessus gris sous arches/escaliers/murs) !
                    replaceCentralSnowyGrassWithSnowBlocks(level, min, max);
                    // T304-FINAL-FLYING-PASS (demande explicite client : « je vois des carpet de snow dans les airs
                    // a la toute fin, donc en final ajoute une passe qui clear tout les flying snow carpet ou autre ») :
                    // purge finale exhaustive de tout tapis de neige / couvert / plante avec >= 1 bloc d'air ou support invalide dessous !
                    clearAllFlyingCoverFinalPass(level, min, max);
                    // T305-ULTRA-5S / T304-SKYLIGHT : relumiere Starlight + diffusion unique par chunk aux clients !
                    broadcastModifiedChunks(level);
                    final it.unimi.dsi.fastutil.longs.LongOpenHashSet auditOcc =
                            "1".equals(System.getenv("DLB_AUDIT_304"))
                                    ? new it.unimi.dsi.fastutil.longs.LongOpenHashSet(PASTED_OCCUPIED) : null;
                    final int auditY0 = PASTED_STRUCT_Y0;
                    pulseStop();   // T291 : le pouls s'eteint avec la chaine
                    deepluckyblock.util.TerrainChain.release(chainKey);
                    deepluckyblock.util.ChunkKeeper.release(level);
                    clearFootprintProtection();
                    CLEARANCE_PLAN = null;
                    resetNaturalReference();
                    TERRAIN_RING_SCALE_PERCENT = 100;
                    deepluckyblock.util.TerrainMother.end();   // T289 : la mere est dissoute avec la zone
                    String perf = deepluckyblock.util.DebugLog.perfSummary();
                    if (!perf.isEmpty()) deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-PERF] {}", perf);
                    step("decorate TERMINE T304 (sol repeint + arbres proches + sweep flottants + passe finale anti-flying-snow)");
                    if (auditOcc != null) {
                        TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1,
                                () -> debugAuditT304(level, min, max, auditOcc, auditY0));
                    }
                });
            });
        });
        // T305-ULTRA-5S : prepZone vient deja d'appliquer le smooth brush radial WorldEdit complet
        // (interieur + collier bas 16 blocs Y0..Y0-2 + jupe gaussienne 20 blocs) ; ne plus reconstruire
        // une 2e fois les 4 277 colonnes de la couronne (economise ~2 s et preserve le collier bas intact !).
        afterContourSmooth.run();
    }

    /**
     * T305-SNOWBLOCK (retour client 01/11 : « replace les blocs zone structure centrale
     * par des blocs de neige direct si ils sont de la grass block snowy = true ») :
     * remplace directement par {@link Blocks#SNOW_BLOCK} tout {@code grass_block[snowy=true]}
     * (ainsi que tout {@code grass_block} en zone enneigee centrale dont le dessus est occupe
     * par un bloc de structure empechant la pose d'une couche SNOW) dans la zone structure
     * centrale (+ marge de contact de 2 blocs). Ecriture directe LevelChunkSection (~1 ms).
     */
    private static void replaceCentralSnowyGrassWithSnowBlocks(ServerLevel level, BlockPos min, BlockPos max) {
        if (level == null || min == null || max == null) return;
        final int x0 = min.getX() - 2, x1 = max.getX() + 2;
        final int z0 = min.getZ() - 2, z1 = max.getZ() + 2;
        final int y0 = Math.max(level.getMinBuildHeight(), min.getY() - 8);
        final int y1 = Math.min(level.getMaxBuildHeight() - 2, max.getY() + 2);
        final int cx0 = x0 >> 4, cx1 = x1 >> 4;
        final int cz0 = z0 >> 4, cz1 = z1 >> 4;
        final BlockState snowBlock = Blocks.SNOW_BLOCK.defaultBlockState();
        final java.util.function.Predicate<BlockState> hasGrass = s -> s.is(Blocks.GRASS_BLOCK);
        int replaced = 0;
        long seed = level.getSeed();
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc == null) continue;
                long[] mask = {0L};
                int lx0 = Math.max(0, x0 - (cx << 4)), lx1 = Math.min(15, x1 - (cx << 4));
                int lz0 = Math.max(0, z0 - (cz << 4)), lz1 = Math.min(15, z1 - (cz << 4));
                int s0 = lc.getSectionIndex(y0), s1 = lc.getSectionIndex(y1);
                var sections = lc.getSections();
                for (int si = s0; si <= s1; si++) {
                    if (si < 0 || si >= sections.length) continue;
                    var sec = sections[si];
                    if (sec == null || sec.hasOnlyAir() || !sec.maybeHas(hasGrass)) continue;
                    int sy = lc.getSectionYFromSectionIndex(si) << 4;
                    int ly0 = Math.max(0, y0 - sy), ly1 = Math.min(15, y1 - sy);
                    var states = sec.getStates();
                    for (int ly = ly0; ly <= ly1; ly++) {
                        int wy = sy + ly;
                        for (int lz = lz0; lz <= lz1; lz++) {
                            int wz = (cz << 4) + lz;
                            for (int lx = lx0; lx <= lx1; lx++) {
                                BlockState s = states.get(lx, ly, lz);
                                if (!s.is(Blocks.GRASS_BLOCK)) continue;
                                int wx = (cx << 4) + lx;
                                boolean isSnowyGrass = s.getValue(BlockStateProperties.SNOWY);
                                if (!isSnowyGrass && snowCoverHere(level, seed, wx, wz)) {
                                    BlockState above = lc.getBlockState(new BlockPos(wx, wy + 1, wz));
                                    if (!above.isAir() && !above.is(Blocks.SNOW) && !above.canBeReplaced()) {
                                        isSnowyGrass = true;
                                    }
                                }
                                if (isSnowyGrass) {
                                    states.set(lx, ly, lz, snowBlock);
                                    if (si < 64) mask[0] |= (1L << si);
                                    replaced++;
                                }
                            }
                        }
                    }
                }
                if (mask[0] != 0L) {
                    flushChunkSections(level, lc, mask[0]);
                }
            }
        }
        if (replaced > 0) {
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T305-SNOWBLOCK : {} grass_block[snowy=true] remplaces directement par SNOW_BLOCK en zone structure centrale", replaced);
        }
    }

    /**
     * T304 : Vrai ssi le bloc en {@code (x, supportY, z)} peut physiquement porter une couche
     * {@link Blocks#SNOW} sans flotter : jamais l'air, jamais une autre couche SNOW, jamais
     * l'eau/lave ni aucune glace (T267/T282), jamais une fleur/plante/cloture/muret/torche ;
     * uniquement une face superieure pleine (isFaceFull UP), un feuillage (T266) ou un bloc
     * du tag vanilla {@code SNOW_LAYER_CAN_SURVIVE_ON}.
     */
    /**
     * T519 : LA NEIGE POUDREE N'A PAS PLUS DE RAISON DE FLOTTER QU'UNE COUCHE.
     *
     * <p>Consigne dev, run du 29/11 22:13:15 : « je vois toujours de la powder snow
     * en l'air ». Le balayage final la traite enfin (T515), mais un balayage final
     * arrive APRES l'habillage : ce qui flotte a deja ete vu par le joueur, et la
     * correction ne s'applique qu'aux chunks qu'il visite.
     *
     * <p>La bonne regle est celle de la couche de neige, deja ecrite juste en
     * dessous ({@link #canSupportSnowLayer}) : un bloc pose en l'air tombe ou
     * disparait. On applique donc la MEME regle a la poudree, mais DESCENDUE
     * jusqu'a son support quand il y en a un : une colonne de 1 a 3 blocs de
     * poudree sur une pente raide est remontee au lieu d'etre effacee, parce que
     * c'est un bloc solide qui appartient au relief.
     *
     * @return nombre de blocs deplace(e)s ou retires (bilan du dev)
     */
    private static int reposerNeigePoudree(ServerLevel level,
                                           net.minecraft.world.level.chunk.LevelChunk lc,
                                           BlockPos.MutableBlockPos mut, int x, int y, int z,
                                           long[] mask) {
        if (lc == null) return 0;
        int posY = y;
        int garde = 0;
        // Descendre la colonne de poudree de proche en proche jusqu'a rencontrer
        // un support valide, sans jamais traverser autre chose.
        while (posY > lc.getMinBuildHeight() + 1 && garde++ < 48) {
            BlockState dessous = lc.getBlockState(mut.set(x, posY - 1, z));
            if (canSupportSnowLayer(lc, mut, x, posY - 1, z)) return 0;      // deja pose sur du solide
            if (!dessous.isAir()) {
                // support d'un autre genre (eau, glace, decor) : on ne juge pas ici,
                // le balayage final et les passes d'eau traitent ces cas.
                return 0;
            }
            posY--;
        }
        if (posY <= lc.getMinBuildHeight() + 1) {
            // Rien en dessous de toute la colonne : elle ne peut pas se poser.
            setPaletteBlockInChunk(level, lc, x, y, z, Blocks.AIR.defaultBlockState(), mask);
            return 1;
        }
        // On a trouve une hauteur ou le support existe : on y deplace la poudree.
        BlockState poudreuse = lc.getBlockState(mut.set(x, y, z));
        setPaletteBlockInChunk(level, lc, x, y, z, Blocks.AIR.defaultBlockState(), mask);
        setPaletteBlockInChunk(level, lc, x, posY, z, poudreuse, mask);
        return 1;
    }

    private static boolean canSupportSnowLayer(ChunkAccess chunk, BlockPos.MutableBlockPos pos,
                                               int x, int supportY, int z) {
        if (chunk == null || supportY < chunk.getMinBuildHeight() || supportY >= chunk.getMaxBuildHeight()) return false;
        BlockState below = chunk.getBlockState(pos.set(x, supportY, z));
        if (below.isAir() || below.is(Blocks.SNOW) || below.is(Blocks.POWDER_SNOW)) return false;
        if (!below.getFluidState().isEmpty() || isIceFamily(below)) return false;
        if (below.is(net.minecraft.tags.BlockTags.SNOW_LAYER_CANNOT_SURVIVE_ON)) return false;
        if (below.is(net.minecraft.tags.BlockTags.LEAVES)
                || below.is(net.minecraft.tags.BlockTags.SNOW_LAYER_CAN_SURVIVE_ON)) {
            return true;
        }
        if (below.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                || below.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock
                || below.getBlock() instanceof net.minecraft.world.level.block.PinkPetalsBlock) {
            return false;
        }
        return net.minecraft.world.level.block.Block.isFaceFull(
                below.getCollisionShape(chunk, pos), net.minecraft.core.Direction.UP);
    }

    /** T519 : neige poudree flottante reposee sur son support (ou retiree faute de support). */
    static int poudreeReposee;
    /** T516 : minerais affleurants laisses en place, avec la peau repassee dessous. */
    static int levresOre;
    /** T515 : bilan de ce que la coupe detruit au-dessus de la nouvelle surface. */
    static int poudreuseCoupee, neigeCoupee, decorCoupe;
    /** T515 : remise a zero en tete de chaine (le bilan est par structure). */
    static void resetComptesCoupe() { poudreuseCoupee = 0; neigeCoupee = 0; decorCoupe = 0; levresOre = 0; }
    /** T515 : ligne de bilan, imprimee avec le reste de l'habillage. */
    static String bilanCoupe() {
        return poudreuseCoupee + " neige(s) poudree(s), " + neigeCoupee + " couche(s)/bloc(s) de neige, "
                + decorCoupe + " decor(s) detruits par l'abaissement, "
                + levresOre + " minerai(s) affleurant(s) laisse(s) a nu";
    }

    private static final java.util.function.Predicate<BlockState> HAS_FLYING_CANDIDATE = s ->
            s.is(Blocks.SNOW)
                    // T515 : la neige POUDREE manquait dans ce balayage. Elle vient d'un
                    // seau, donc aucun code ne la voyait comme un decor : quand le
                    // lissage abaissait la montagne, sa colonne de 1 a 3 blocs restait
                    // accrochee a l'air. C'est aussi un bloc SOLIDE pour le terrain
                    // (il bloque le mouvement), donc il se lisse et se soutient comme
                    // les autres -- voir POWDER_SNOW_MARKER plus bas.
                    || s.is(Blocks.POWDER_SNOW)
                    || s.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock
                    || s.getBlock() instanceof net.minecraft.world.level.block.PinkPetalsBlock
                    || s.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                    || s.getBlock() instanceof net.minecraft.world.level.block.VineBlock
                    || s.is(Blocks.SUGAR_CANE)
                    || s.getBlock() instanceof net.minecraft.world.level.block.BambooStalkBlock
                    || (s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                        && s.getValue(BlockStateProperties.SNOWY));

    /**
     * T304-FINAL-FLYING-PASS (demande explicite client 01/11 : « je vois des carpet de snow dans
     * les airs a la toute fin, donc en final ajoute une passe qui clear tout les flying snow carpet
     * ou autre » / « par flying je veux dire avec un bloc ou plus d'air en dessous ») :
     * balayage final ultra-rapide par sections de chunks (~4-8 ms sur 100+ chunks) juste avant
     * {@link #broadcastModifiedChunks(ServerLevel)} :
     * <ul>
     *   <li>supprime toute couche {@link Blocks#SNOW}, tapis ou plante/couvert hors structure
     *       ayant {@code >= 1} bloc d'air (ou un support non porteur) juste en dessous ;</li>
     *   <li>supprime toute moitie haute orpheline de plante double ({@code DoublePlantBlock}) ;</li>
     *   <li>garantit qu'aucun {@code SnowyDirtBlock[snowy=true]} ne reste gris sans neige au-dessus.</li>
     * </ul>
     */
    private static void clearAllFlyingCoverFinalPass(ServerLevel level, BlockPos min, BlockPos max) {
        if (level == null || min == null || max == null) return;
        long tic = System.currentTimeMillis();
        int margin = terrainRing() + NATURALIZE_EXTRA_RING + 16;
        int x0 = SMOOTH_WIN_SET ? Math.min(SMOOTH_WIN_X0 - 16, min.getX() - margin) : (min.getX() - margin);
        int x1 = SMOOTH_WIN_SET ? Math.max(SMOOTH_WIN_X1 + 16, max.getX() + margin) : (max.getX() + margin);
        int z0 = SMOOTH_WIN_SET ? Math.min(SMOOTH_WIN_Z0 - 16, min.getZ() - margin) : (min.getZ() - margin);
        int z1 = SMOOTH_WIN_SET ? Math.max(SMOOTH_WIN_Z1 + 16, max.getZ() + margin) : (max.getZ() + margin);
        int cx0 = x0 >> 4, cx1 = x1 >> 4;
        int cz0 = z0 >> 4, cz1 = z1 >> 4;
        int minY = level.getMinBuildHeight() + 1;
        int maxY = level.getMaxBuildHeight() - 2;
        BlockState air = Blocks.AIR.defaultBlockState();
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int clearedSnow = 0, clearedOther = 0, fixedGrey = 0;
        int diagnosticChunks = 0;
        long lastDiagnosticMs = tic;
        LOGGER.info(
                "[DLB-FINISH] purge finale demarree : chunks X {}..{}, Z {}..{} (hauteur Y {}..{}), publication client apres cette passe",
                cx0, cx1, cz0, cz1, minY, maxY);

        // Etape 1 (T304-NO-STUMPS + T305-FOOTPRINT-REPAINT) : purger toute souche solitaire d'arbre coupe
        // (1 a 2 blocs verticaux de LOGS sans feuilles ni construction adjacente) dans [min-24..max+24],
        // ET repeindre toute colonne DIRT/STONE restee a nu dans l'emprise structure [min..max].
        int sx0 = min.getX() - 24, sx1 = max.getX() + 24;
        int sz0 = min.getZ() - 24, sz1 = max.getZ() + 24;
        for (int cx = sx0 >> 4; cx <= sx1 >> 4; cx++) {
            for (int cz = sz0 >> 4; cz <= sz1 >> 4; cz++) {
                if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc == null) continue;
                long[] mask = {0L};
                int lx0 = Math.max(0, sx0 - (cx << 4)), lx1 = Math.min(15, sx1 - (cx << 4));
                int lz0 = Math.max(0, sz0 - (cz << 4)), lz1 = Math.min(15, sz1 - (cz << 4));
                for (int lx = lx0; lx <= lx1; lx++) {
                    int wx = (cx << 4) + lx;
                    for (int lz = lz0; lz <= lz1; lz++) {
                        int wz = (cz << 4) + lz;
                        if (StructureScatterDecor.isInsideDecor(wx, wz, 1)) continue;
                        int topY = deepluckyblock.util.SafeSurface.height(
                                level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, wx, wz) - 1;
                        if (topY <= minY) continue;
                        long topKey = BlockPos.asLong(wx, topY, wz);
                        if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(topKey)) continue;
                        BlockState topS = lc.getBlockState(mut.set(wx, topY, wz));
                        if (wx >= min.getX() && wx <= max.getX() && wz >= min.getZ() && wz <= max.getZ()
                                && (topS.is(Blocks.DIRT) || topS.is(Blocks.STONE)
                                    || topS.is(Blocks.COBBLESTONE) || topS.is(Blocks.DEEPSLATE))) {
                            Block paint = Blocks.GRASS_BLOCK;
                            for (net.minecraft.core.Direction hd : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                                var nlcP = level.getChunkSource().getChunkNow((wx + hd.getStepX()) >> 4, (wz + hd.getStepZ()) >> 4);
                                if (nlcP == null) continue;
                                BlockState nsP = nlcP.getBlockState(mut.set(wx + hd.getStepX(), topY, wz + hd.getStepZ()));
                                if (nsP.is(Blocks.PODZOL) || nsP.is(Blocks.SNOW_BLOCK)
                                        || nsP.is(Blocks.GRASS_BLOCK) || nsP.is(Blocks.SAND)
                                        || nsP.is(Blocks.MOSS_BLOCK) || nsP.is(Blocks.COARSE_DIRT)) {
                                    paint = nsP.getBlock();
                                    break;
                                }
                            }
                            BlockState paintSt = paint.defaultBlockState();
                            boolean snowHere = paintSt.hasProperty(BlockStateProperties.SNOWY)
                                    && isSnowyCell(level, mut.set(wx, topY + 1, wz));
                            if (snowHere) paintSt = paintSt.setValue(BlockStateProperties.SNOWY, true);
                            setPaletteBlockInChunk(level, lc, wx, topY, wz, paintSt, mask);
                            if (snowHere && lc.getBlockState(mut.set(wx, topY + 1, wz)).isAir()) {
                                setPaletteBlockInChunk(level, lc, wx, topY + 1, wz, Blocks.SNOW.defaultBlockState(), mask);
                            }
                            continue;
                        }
                        if (!topS.is(net.minecraft.tags.BlockTags.LOGS)) continue;
                        int run = 1;
                        while (run <= 3 && topY - run > minY
                                && lc.getBlockState(mut.set(wx, topY - run, wz)).is(net.minecraft.tags.BlockTags.LOGS)) {
                            run++;
                        }
                        if (run > 2) continue;
                        BlockState baseUnder = lc.getBlockState(mut.set(wx, topY - run, wz));
                        if (baseUnder.isAir() || isSurfaceDecor(baseUnder)) continue;
                        boolean partOfDecorOrTree = false;
                        for (int dy = -(run - 1); dy <= 2 && !partOfDecorOrTree; dy++) {
                            for (int dx = -1; dx <= 1 && !partOfDecorOrTree; dx++) {
                                for (int dz = -1; dz <= 1 && !partOfDecorOrTree; dz++) {
                                    if (dx == 0 && dz == 0 && dy <= 0) continue;
                                    var nlc = level.getChunkSource().getChunkNow((wx + dx) >> 4, (wz + dz) >> 4);
                                    if (nlc == null) continue;
                                    BlockState nb = nlc.getBlockState(mut.set(wx + dx, topY + dy, wz + dz));
                                    if (nb.isAir() || nb.is(Blocks.SNOW)
                                            || nb.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                                            || nb.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock) {
                                        continue;
                                    }
                                    if (dy <= 0 && isNaturalTerrain(nb)) continue;
                                    partOfDecorOrTree = true;
                                }
                            }
                        }
                        if (!partOfDecorOrTree) {
                            for (int dy = 0; dy < run; dy++) {
                                setPaletteBlockInChunk(level, lc, wx, topY - dy, wz, air, mask);
                                clearedOther++;
                            }
                            if (lc.getBlockState(mut.set(wx, topY + 1, wz)).is(Blocks.SNOW)) {
                                setPaletteBlockInChunk(level, lc, wx, topY + 1, wz, air, mask);
                                clearedSnow++;
                            }
                            if (baseUnder.is(Blocks.DIRT) || baseUnder.is(Blocks.STONE)
                                    || baseUnder.is(Blocks.COBBLESTONE) || baseUnder.is(Blocks.DEEPSLATE)) {
                                Block paint = Blocks.GRASS_BLOCK;
                                for (net.minecraft.core.Direction hd : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                                    var nlcP = level.getChunkSource().getChunkNow((wx + hd.getStepX()) >> 4, (wz + hd.getStepZ()) >> 4);
                                    if (nlcP == null) continue;
                                    BlockState nsP = nlcP.getBlockState(mut.set(wx + hd.getStepX(), topY - run, wz + hd.getStepZ()));
                                    if (nsP.is(Blocks.PODZOL) || nsP.is(Blocks.SNOW_BLOCK)
                                            || nsP.is(Blocks.GRASS_BLOCK) || nsP.is(Blocks.SAND)
                                            || nsP.is(Blocks.MOSS_BLOCK) || nsP.is(Blocks.COARSE_DIRT)) {
                                        paint = nsP.getBlock();
                                        break;
                                    }
                                }
                                BlockState paintSt = paint.defaultBlockState();
                                boolean snowOnStump = paintSt.hasProperty(BlockStateProperties.SNOWY)
                                        && isSnowyCell(level, mut.set(wx, topY - run + 1, wz));
                                if (snowOnStump) {
                                    paintSt = paintSt.setValue(BlockStateProperties.SNOWY, true);
                                }
                                setPaletteBlockInChunk(level, lc, wx, topY - run, wz, paintSt, mask);
                                if (snowOnStump && lc.getBlockState(mut.set(wx, topY - run + 1, wz)).isAir()) {
                                    setPaletteBlockInChunk(level, lc, wx, topY - run + 1, wz, Blocks.SNOW.defaultBlockState(), mask);
                                }
                            }
                        }
                    }
                }
                if (mask[0] != 0L) flushChunkSections(level, lc, mask[0]);
                diagnosticChunks++;
                long diagnosticNow = System.currentTimeMillis();
                if (diagnosticNow - lastDiagnosticMs >= 5_000L) {
                    lastDiagnosticMs = diagnosticNow;
                    LOGGER.info(
                            "[DLB-FINISH] purge souche/paint : chunk {},{}, {} chunks traites, {} blocs nettoyes / {} neige, {} ms",
                            cx, cz, diagnosticChunks, clearedOther, clearedSnow, diagnosticNow - tic);
                }
            }
        }
        LOGGER.info(
                "[DLB-FINISH] purge souche/paint terminee : {} chunks, {} ms; debut balayage des amas d'arbres",
                diagnosticChunks, System.currentTimeMillis() - tic);

        // Etape 2 (T305-FINAL-GLOBAL-TREES) : vider tout cache perime SWEEP_ANCHORED et verifier sur l'etat 3D reel final
        // que CHAQUE amas arbre/feuillage est relie globalement (26-connexite, 0-1 Deque) AU SOL ou A UNE STRUCTURE !
        // Les arbres normaux (tronc au sol + vide sous les feuilles) sont 100 % conserves ; seuls les amas reellement
        // suspendus dans les airs sans tronc au sol ni structure sont retires, AVANT le sweep final des flying snow/lianes.
        SWEEP_ANCHORED.clear();
        it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap leafFinalMasks =
                new it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap();
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc == null) continue;
                var sections = lc.getSections();
                int bx = cx << 4, bz = cz << 4;
                for (int si = sections.length - 1; si >= 0; si--) {
                    var sec = sections[si];
                    if (sec == null || sec.hasOnlyAir() || !sec.maybeHas(StructureTerrainPrep::isTreeClusterBlock)) continue;
                    int sy = lc.getSectionYFromSectionIndex(si) << 4;
                    var states = sec.getStates();
                    for (int ly = 15; ly >= 0; ly--) {
                        int wy = sy + ly;
                        if (wy < minY || wy > maxY) continue;
                        for (int lz = 0; lz < 16; lz++) {
                            int wz = bz + lz;
                            if (wz < z0 || wz > z1) continue;
                            for (int lx = 0; lx < 16; lx++) {
                                int wx = bx + lx;
                                if (wx < x0 || wx > x1) continue;
                                BlockState s = states.get(lx, ly, lz);
                                if (!isTreeClusterBlock(s)) continue;
                                long pk = BlockPos.asLong(wx, wy, wz);
                                if (SWEEP_ANCHORED.contains(pk)) continue;
                                if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(pk)) continue;
                                if (isFloatingClusterFast(level, wx, wy, wz, s, true, leafFinalMasks)) {
                                    clearedOther++;
                                }
                            }
                        }
                    }
                }
                diagnosticChunks++;
                long diagnosticNow = System.currentTimeMillis();
                if (diagnosticNow - lastDiagnosticMs >= 5_000L) {
                    lastDiagnosticMs = diagnosticNow;
                    LOGGER.info(
                            "[DLB-FINISH] balayage amas arbres : chunk {},{}, {} chunks traites, {} blocs nettoyes, {} ms",
                            cx, cz, diagnosticChunks, clearedOther, diagnosticNow - tic);
                }
            }
        }
        LOGGER.info(
                "[DLB-FINISH] balayage amas arbres termine : {} chunks visites, debut verification des couches/plantes volantes",
                diagnosticChunks);
        for (var entry : leafFinalMasks.long2LongEntrySet()) {
            long ck = entry.getLongKey();
            long m = entry.getLongValue();
            net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(
                    net.minecraft.world.level.ChunkPos.getX(ck),
                    net.minecraft.world.level.ChunkPos.getZ(ck));
            if (lc != null && m != 0L) flushChunkSections(level, lc, m);
        }

        // Etape 3 : passe finale sur tous les tapis de neige volants, tapis, plantes, lianes orphelines et snowy=true gris
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc == null) continue;
                long[] mask = {0L};
                var sections = lc.getSections();
                int bx = cx << 4, bz = cz << 4;
                for (int si = sections.length - 1; si >= 0; si--) {
                    var sec = sections[si];
                    if (sec == null || sec.hasOnlyAir() || !sec.maybeHas(HAS_FLYING_CANDIDATE)) continue;
                    int sy = lc.getSectionYFromSectionIndex(si) << 4;
                    var states = sec.getStates();
                    for (int ly = 15; ly >= 0; ly--) {
                        int wy = sy + ly;
                        if (wy < minY || wy > maxY) continue;
                        for (int lz = 0; lz < 16; lz++) {
                            int wz = bz + lz;
                            for (int lx = 0; lx < 16; lx++) {
                                BlockState s = states.get(lx, ly, lz);
                                if (s.isAir()) continue;
                                int wx = bx + lx;
                                long pk = BlockPos.asLong(wx, wy, wz);
                                if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(pk)) continue;

                                if (s.is(Blocks.SNOW)) {
                                    if (!canSupportSnowLayer(lc, mut, wx, wy - 1, wz)) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                        clearedSnow++;
                                    }
                                    continue;
                                }
                                if (s.is(Blocks.POWDER_SNOW)) {
                                    // T515 -> T519 : CE N'EST PAS UN DECOR, C'EST UN BLOC.
                                    // Il n'est jamais retire parce que « c'est de la neige ».
                                    // S'il flotte, il est REPOSE sur le premier support libre
                                    // en dessous (pente raide), et seulement retire si la
                                    // colonne n'a aucun support jusqu'au plancher.
                                    // C'est la meme regle que la couche de neige juste
                                    // au-dessus : `canSupportSnowLayer`.
                                    BlockState belowP = lc.getBlockState(mut.set(wx, wy - 1, wz));
                                    boolean neigeDessous = belowP.is(Blocks.SNOW)
                                            || belowP.is(Blocks.POWDER_SNOW) || belowP.is(Blocks.SNOW_BLOCK);
                                    if (!neigeDessous && !canSupportSnowLayer(lc, mut, wx, wy - 1, wz)) {
                                        poudreeReposee += reposerNeigePoudree(level, lc, mut, wx, wy, wz, mask);
                                    }
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock
                                        || s.getBlock() instanceof net.minecraft.world.level.block.PinkPetalsBlock) {
                                    BlockState below = lc.getBlockState(mut.set(wx, wy - 1, wz));
                                    if (below.isAir() || below.is(Blocks.SNOW) || !below.blocksMotion()) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                        clearedOther++;
                                    }
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                                    var half = s.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF);
                                    BlockState below = lc.getBlockState(mut.set(wx, wy - 1, wz));
                                    if (half == net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER) {
                                        if (!below.is(s.getBlock())) {
                                            setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                            clearedOther++;
                                        }
                                    } else {
                                        BlockState above = lc.getBlockState(mut.set(wx, wy + 1, wz));
                                        if (below.isAir() || below.is(Blocks.SNOW) || !above.is(s.getBlock())
                                                || !s.canSurvive(level, mut.set(wx, wy, wz))) {
                                            setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                            if (above.is(s.getBlock())) {
                                                setPaletteBlockInChunk(level, lc, wx, wy + 1, wz, air, mask);
                                            }
                                            clearedOther++;
                                        }
                                    }
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.BushBlock) {
                                    BlockState below = lc.getBlockState(mut.set(wx, wy - 1, wz));
                                    if (below.isAir() || below.is(Blocks.SNOW)
                                            || !s.canSurvive(level, mut.set(wx, wy, wz))) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                        clearedOther++;
                                    }
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.VineBlock) {
                                    boolean supportedVine = lc.getBlockState(mut.set(wx, wy + 1, wz)).is(Blocks.VINE)
                                            || lc.getBlockState(mut.set(wx, wy + 1, wz)).blocksMotion();
                                    if (!supportedVine) {
                                        for (net.minecraft.core.Direction hd : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                                            var nlcV = level.getChunkSource().getChunkNow((wx + hd.getStepX()) >> 4, (wz + hd.getStepZ()) >> 4);
                                            if (nlcV == null) { supportedVine = true; break; }
                                            BlockState nbV = nlcV.getBlockState(mut.set(wx + hd.getStepX(), wy, wz + hd.getStepZ()));
                                            if (!nbV.isAir() && nbV.blocksMotion()) { supportedVine = true; break; }
                                        }
                                    }
                                    if (!supportedVine) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                        clearedOther++;
                                    }
                                    continue;
                                }
                                if (s.is(Blocks.SUGAR_CANE)
                                        || s.getBlock() instanceof net.minecraft.world.level.block.BambooStalkBlock) {
                                    BlockState below = lc.getBlockState(mut.set(wx, wy - 1, wz));
                                    if (below.isAir() || below.is(Blocks.SNOW)) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz, air, mask);
                                        clearedOther++;
                                    }
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                                        && s.getValue(BlockStateProperties.SNOWY)) {
                                    BlockState above = lc.getBlockState(mut.set(wx, wy + 1, wz));
                                    if (!above.is(Blocks.SNOW) && !above.is(Blocks.SNOW_BLOCK)) {
                                        setPaletteBlockInChunk(level, lc, wx, wy, wz,
                                                s.setValue(BlockStateProperties.SNOWY, false), mask);
                                        fixedGrey++;
                                    }
                                }
                            }
                        }
                    }
                }
                if (mask[0] != 0L) {
                    flushChunkSections(level, lc, mask[0]);
                }
                diagnosticChunks++;
                long diagnosticNow = System.currentTimeMillis();
                if (diagnosticNow - lastDiagnosticMs >= 5_000L) {
                    lastDiagnosticMs = diagnosticNow;
                    LOGGER.info(
                            "[DLB-FINISH] couches/plantes volantes : chunk {},{}, {} chunks traites, {} neige / {} autres retires, {} supports snowy corriges, {} ms",
                            cx, cz, diagnosticChunks, clearedSnow, clearedOther, fixedGrey, diagnosticNow - tic);
                }
            }
        }
        LOGGER.info( "[DLB-STRUCTURE] T304-FINAL-FLYING-PASS : {} flying snow carpet(s) supprimees, {} plantes/tapis/souches supprimes, {} snowy=true gris corriges, {} neige(s) poudree(s) reposee(s) sur leur support, en {} ms",
                clearedSnow, clearedOther, fixedGrey, poudreeReposee, System.currentTimeMillis() - tic);
    }

    /**
     * T304-AUDIT (uniquement en mode test DLB_AUDIT_304=1, apres fin du pipeline) :
     * verifie directement en 3D sur les chunks reels les 4 criteres visuels demandes par l'utilisateur.
     */
    private static void debugAuditT304(ServerLevel level, BlockPos min, BlockPos max,
                                       it.unimi.dsi.fastutil.longs.LongOpenHashSet occ, int structY0) {
        int margin = terrainRing() + NATURALIZE_EXTRA_RING;
        int x0 = min.getX() - margin, x1 = max.getX() + margin;
        int z0 = min.getZ() - margin, z1 = max.getZ() + margin;
        int flyingSnow = 0, bareGreySnowy = 0, floatingLeaves = 0;
        int nearRingTrees = 0, intactTrees = 0, leaflessTrunks = 0;
        int stumps1to2 = 0, unpaintedFootprintCols = 0, paintedFootprintCols = 0;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        it.unimi.dsi.fastutil.longs.LongOpenHashSet leafVisited = new it.unimi.dsi.fastutil.longs.LongOpenHashSet();
        it.unimi.dsi.fastutil.longs.LongOpenHashSet leafAnchored = new it.unimi.dsi.fastutil.longs.LongOpenHashSet();
        java.util.ArrayDeque<Long> q = new java.util.ArrayDeque<>(256);
        it.unimi.dsi.fastutil.longs.LongOpenHashSet seen = new it.unimi.dsi.fastutil.longs.LongOpenHashSet(512);
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int cx = x >> 4, cz = z >> 4;
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc == null) continue;
                int ws = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
                int lo = Math.max(level.getMinBuildHeight() + 1, (structY0 != Integer.MIN_VALUE ? structY0 : min.getY()) - 12);
                int hi = Math.min(level.getMaxBuildHeight() - 2, ws + 2);
                boolean inBox = x >= min.getX() && x <= max.getX() && z >= min.getZ() && z <= max.getZ();
                boolean inNearRing = !inBox && x >= min.getX() - 16 && x <= max.getX() + 16
                        && z >= min.getZ() - 16 && z <= max.getZ() + 16;
                if (inBox && !StructureScatterDecor.isInsideDecor(x, z, 1)) {
                    int mbnl = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                    if (mbnl >= lo && !occ.contains(BlockPos.asLong(x, mbnl, z))) {
                        BlockState topB = lc.getBlockState(mut.set(x, mbnl, z));
                        if (topB.is(Blocks.STONE) || topB.is(Blocks.DEEPSLATE)
                                || topB.is(Blocks.COBBLESTONE) || topB.is(Blocks.DIRT)) {
                            unpaintedFootprintCols++;
                        } else if (topB.is(Blocks.GRASS_BLOCK) || topB.is(Blocks.PODZOL)
                                || topB.is(Blocks.SNOW_BLOCK) || topB.is(Blocks.SAND)
                                || topB.is(Blocks.COARSE_DIRT) || topB.is(Blocks.MOSS_BLOCK)) {
                            paintedFootprintCols++;
                        }
                    }
                }
                int logRun = 0;
                for (int y = lo; y <= hi; y++) {
                    long pk = BlockPos.asLong(x, y, z);
                    boolean isOcc = occ.contains(pk);
                    BlockState s = lc.getBlockState(mut.set(x, y, z));
                    if (!isOcc && s.is(Blocks.SNOW)) {
                        if (!canSupportSnowLayer(lc, mut, x, y - 1, z)) flyingSnow++;
                    }
                    if (!isOcc && s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                            && s.getValue(BlockStateProperties.SNOWY)) {
                        BlockState ab = lc.getBlockState(mut.set(x, y + 1, z));
                        if (!ab.is(Blocks.SNOW) && !ab.is(Blocks.SNOW_BLOCK)) bareGreySnowy++;
                    }
                    if (!isOcc && s.is(net.minecraft.tags.BlockTags.LOGS)) {
                        logRun++;
                    } else if (logRun > 0) {
                        int topLogY = y - 1;
                        if (logRun >= 4) {
                            intactTrees++;
                            if (inNearRing) nearRingTrees++;
                            // T305 : verifier qu'aucun tronc d'arbre normal (hors decor construit) n'a ete rase de ses feuilles !
                            if (!StructureScatterDecor.isInsideDecor(x, z, 2)) {
                                boolean hasCrown = false;
                                for (int dy = -2; dy <= 3 && !hasCrown; dy++) {
                                    for (int dx = -2; dx <= 2 && !hasCrown; dx++) {
                                        for (int dz = -2; dz <= 2 && !hasCrown; dz++) {
                                            var nlcC = level.getChunkSource().getChunkNow((x + dx) >> 4, (z + dz) >> 4);
                                            if (nlcC == null) { hasCrown = true; break; }
                                            BlockState cs = nlcC.getBlockState(mut.set(x + dx, topLogY + dy, z + dz));
                                            if (isLeaf(cs) || ((Math.abs(dx) > 0 || Math.abs(dz) > 0) && isLog(cs))) {
                                                hasCrown = true;
                                            }
                                        }
                                    }
                                }
                                if (!hasCrown) leaflessTrunks++;
                            }
                        } else if ((inNearRing || inBox) && logRun <= 2) {
                            BlockState underLog = lc.getBlockState(mut.set(x, topLogY - logRun, z));
                            if (!underLog.isAir() && !isSurfaceDecor(underLog)) {
                                boolean attachedToDecorOrLeaves = false;
                                for (int dy = -(logRun - 1); dy <= 2 && !attachedToDecorOrLeaves; dy++) {
                                    for (int dx = -1; dx <= 1 && !attachedToDecorOrLeaves; dx++) {
                                        for (int dz = -1; dz <= 1 && !attachedToDecorOrLeaves; dz++) {
                                            if (dx == 0 && dz == 0 && dy <= 0) continue;
                                            var nlc2 = level.getChunkSource().getChunkNow((x + dx) >> 4, (z + dz) >> 4);
                                            if (nlc2 == null) continue;
                                            BlockState nb2 = nlc2.getBlockState(mut.set(x + dx, topLogY + dy, z + dz));
                                            if (nb2.isAir() || nb2.is(Blocks.SNOW)
                                                    || nb2.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                                                    || nb2.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock) {
                                                continue;
                                            }
                                            if (dy <= 0 && isNaturalTerrain(nb2)) continue;
                                            attachedToDecorOrLeaves = true;
                                        }
                                    }
                                }
                                if (!attachedToDecorOrLeaves) stumps1to2++;
                            }
                        }
                        logRun = 0;
                    }
                    if (!isOcc && s.is(net.minecraft.tags.BlockTags.LEAVES) && !leafVisited.contains(pk)) {
                        q.clear();
                        seen.clear();
                        q.addLast(pk);
                        seen.add(pk);
                        boolean anchored = false;
                        while (!q.isEmpty() && seen.size() < 8192 && !anchored) {
                            long ck = q.removeFirst();
                            int lx = BlockPos.getX(ck), ly = BlockPos.getY(ck), lz = BlockPos.getZ(ck);
                            long downKey = BlockPos.asLong(lx, ly - 1, lz);
                            if (occ.contains(downKey) || leafAnchored.contains(downKey)
                                    || StructureScatterDecor.isInsideDecor(lx, lz, 0)) {
                                anchored = true;
                                break;
                            }
                            var clc = level.getChunkSource().getChunkNow(lx >> 4, lz >> 4);
                            if (clc == null) { anchored = true; break; }
                            BlockState belowS = clc.getBlockState(mut.set(lx, ly - 1, lz));
                            if (!belowS.isAir() && !isSurfaceDecor(belowS) && belowS.blocksMotion()) {
                                if (!isLooseSurface(belowS) || !clc.getBlockState(mut.set(lx, ly - 2, lz)).isAir()) {
                                    anchored = true;
                                    break;
                                }
                            }
                            // T305 : connexite 26 sur la globalite arbre (LOGS + LEAVES + champignons/racines) + 0-1 Deque vers le tronc/sol
                            for (int dx = -1; dx <= 1 && !anchored; dx++) {
                                for (int dy = -1; dy <= 1 && !anchored; dy++) {
                                    for (int dz = -1; dz <= 1 && !anchored; dz++) {
                                        if (dx == 0 && dy == 0 && dz == 0) continue;
                                        int nx = lx + dx, ny = ly + dy, nz = lz + dz;
                                        long nk = BlockPos.asLong(nx, ny, nz);
                                        if (occ.contains(nk) || leafAnchored.contains(nk)) { anchored = true; break; }
                                        boolean ortho = (Math.abs(dx) + Math.abs(dy) + Math.abs(dz)) == 1;
                                        if (ortho && StructureScatterDecor.isInsideDecor(nx, nz, 0)) { anchored = true; break; }
                                        var nlc = (nx >> 4 == lx >> 4 && nz >> 4 == lz >> 4)
                                                ? clc : level.getChunkSource().getChunkNow(nx >> 4, nz >> 4);
                                        if (nlc == null) { anchored = true; break; }
                                        BlockState ns = nlc.getBlockState(mut.set(nx, ny, nz));
                                        if (ns.isAir()) continue;
                                        if (ortho && !isSurfaceDecor(ns) && !isNaturalTerrain(ns) && ns.blocksMotion()) {
                                            anchored = true;
                                            break;
                                        }
                                        if (isTreeClusterBlock(ns) && seen.add(nk)) {
                                            if (isLog(ns) || dy < 0) q.addFirst(nk);
                                            else q.addLast(nk);
                                        }
                                    }
                                }
                            }
                        }
                        leafVisited.addAll(seen);
                        if (anchored || !q.isEmpty()) {
                            leafAnchored.addAll(seen);
                        } else {
                            int leafCount = 0;
                            for (long sk : seen) {
                                int sx2 = BlockPos.getX(sk), sy2 = BlockPos.getY(sk), sz2 = BlockPos.getZ(sk);
                                var slc = level.getChunkSource().getChunkNow(sx2 >> 4, sz2 >> 4);
                                if (slc != null && slc.getBlockState(mut.set(sx2, sy2, sz2)).is(net.minecraft.tags.BlockTags.LEAVES)) {
                                    leafCount++;
                                }
                            }
                            floatingLeaves += leafCount;
                        }
                    }
                }
                if (logRun >= 4) {
                    intactTrees++;
                    if (inNearRing) nearRingTrees++;
                }
            }
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[T304-AUDIT] flyingSnow={} bareGreySnowy={} floatingLeaves={} nearRingTrees={} intactTrees={} leaflessTrunks={} stumps1to2={} paintedFootprintCols={} unpaintedFootprintCols={}",
                flyingSnow, bareGreySnowy, floatingLeaves, nearRingTrees, intactTrees, leaflessTrunks, stumps1to2, paintedFootprintCols, unpaintedFootprintCols);
    }

    // ------------------------------------------------------------------
    // T278 : FUSION SOL/STRUCTURE (post-pose, regle « trou qui suit la
    // structure » du client 17/10 ~01h40)
    // ------------------------------------------------------------------
    /** La structure doit FUSIONNER avec le sol, comme avant. Passe de
     *  verification finale, APRES le raccord T240 et AVANT le sweep-neige :
     *  dans la couronne externe 1..6 de l'emprise, aucune colonne de terrain
     *  naturel ne reste sous le profil de glacis. T282 (retour client 18/10 :
     *  « une montagne qui l'encadre de retour, collee a la structure [...]
     *  faite au cours de tes 4 dernieres versions ») : le profil T278-T281
     *  partait de Y0+3 AU MUR avec un remblai borne a +16 — c'etait lui, le
     *  collet. Le glacier descend desormais DEPUIS Y0 (le sol arrive AU
     *  NIVEAU de la base, jamais au-dessus) a -2 par bloc en s'eloignant, et
     *  le remblai est borne a +4 par colonne (le gros raccord des creux est
     *  fait par la rampe longue du smooth, meme plafond — une seule pente).
     *  REMBLAI UNIQUEMENT : aucune
     *  coupe, aucun bloc de structure/decor touche, aucune colonne d'eau
     *  touchee. Une couche de neige posee sous le remblai est remontee au
     *  nouveau sommet (le sweep T263 la recouvrira ensuite si besoin). */
    private static void fuseGroundToStructure(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        if (CLEARANCE_PLAN == null || !CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T279 fusion : aucun plan de sol zero valide pour cette emprise -- etape passee");
            return;
        }
        long tic = System.currentTimeMillis();
        int y0 = CLEARANCE_PLAN.groundY();
        int raised = 0, skipDecor = 0, waterCols = 0, wetFilled = 0;   // T288 : fondations de nappe au ruban
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int x0 = structMin.getX() - 6, x1 = structMax.getX() + 6;
        int z0 = structMin.getZ() - 6, z1 = structMax.getZ() + 6;
        int top = Math.max(structMax.getY(), y0 + 8);
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int ddx = x < structMin.getX() ? structMin.getX() - x : (x > structMax.getX() ? x - structMax.getX() : 0);
                int ddz = z < structMin.getZ() ? structMin.getZ() - z : (z > structMax.getZ() ? z - structMax.getZ() : 0);
                int dd = Math.max(ddx, ddz);
                if (dd < 1) continue;                 // emprise : sol zero deja garanti par la preparation
                // T304-PERF : ne JAMAIS declencher un getBlockState synchrone sur un chunk non encore FULL (evite 850 ms de gel) !
                if (!deepluckyblock.util.SafeSurface.loaded(level, x >> 4, z >> 4)) continue;
                net.minecraft.world.level.chunk.LevelChunk lcFuse = level.getChunkSource().getChunkNow(x >> 4, z >> 4);
                if (lcFuse == null) continue;
                // T282 (retour client 18/10 : « une montagne qui l'encadre,
                // collee a la structure », presente depuis T278) : le tablier
                // montait a Y0+3 AU PIED DU MUR avec un remblai borne a +16 =
                // le collet de terre plaque a la base que le client a revu 4
                // versions de suite. Le glacier descend desormais DEPUIS Y0
                // (jamais au-dessus de la base) et le remblai est borne a +4
                // (le gros raccord est desormais fait par la rampe du smooth,
                // meme regle T282 partout : une seule pente, un seul plafond).
                int want = y0 - MAX_SLOPE_STEP * (dd - 1);
                int topSolid = -1;
                int waterTop = Integer.MIN_VALUE;
                boolean wet = false;
                // T288 (retour client run T287 21/10 : P2 « tranchees dans le
                // sol qui epousent la structure » + P4 PERMANENT « INTERDIT
                // DE CREUSER EN DESSOUS DE LA COUCHE Y SOL STRUCTURE 0 »,
                // screen 05.42.28 : fente seche sombre longeant le mur) : la
                // garde stricte T283/T286 (eau+glace+nappe = colonne SAUTEE)
                // s'executait AUSSI au ruban de contact -- la crique gelee ou
                // le creux de nappe colle aux fondations n'etait reconstruit
                // NULLE PART (smooth, planchers, fusion tous sautes) = la
                // tranchee restait beante. Ici (fenetre = ruban dd 1..6
                // strictement) la colonne de nappe devient une FONDATION :
                // on TRAVERSE l'eau/glace jusqu'a l'ancre solide, puis on
                // remonte la matiere jusqu'au profil de rampe PLAFONNE PAR LE
                // PLAN D'EAU (jamais d'emergence = zero pilier T286) ET par
                // ancre+24 (securite anti-abime). Hors cette fenetre, rien
                // n'a change : fuse ne touche pas l'eau/la glace au large.
                int colTop = Math.min(top,
                        deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) + 2);
                for (int y = colTop; y >= y0 - 40; y--) {
                    BlockState s = lcFuse.getBlockState(mut.set(x, y, z));
                    if (!s.getFluidState().isEmpty() || isIceFamily(s)) {
                        if (!wet) { waterTop = y; wet = true; }
                        continue;
                    }
                    if (s.isAir() || s.is(Blocks.SNOW) || !s.blocksMotion()) continue;
                    topSolid = y;
                    break;
                }
                if (topSolid < 0) { waterCols++; continue; }   // nappe sans ancre a portee : intacte
                if (wet || (hasNaturalWaterRef() && naturalWaterAt(x, z))) {
                    BlockState anchor = level.getBlockState(mut.set(x, topSolid, z));
                    if (!isNaturalTerrain(anchor)) { skipDecor++; continue; }
                    int wantN = want;                                  // profil rampe (Y0 au mur, -2/an)
                    if (wet) wantN = Math.min(wantN, waterTop);        // a fleur d'eau, jamais au-dessus (T286)
                    wantN = Math.min(wantN, topSolid + 24);            // anti-abime
                    waterCols++;   // colonne de nappe du ruban (vue)
                    if (wantN > topSolid) {
                        int newTop = topSolid;
                        for (int y = topSolid + 1; y <= wantN; y++) {
                            BlockState cur = level.getBlockState(mut.set(x, y, z));
                            boolean waterOrIce = isIceFamily(cur)
                                    || (!cur.getFluidState().isEmpty()
                                        && cur.getFluidState().is(net.minecraft.tags.FluidTags.WATER));
                            if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW) || waterOrIce))
                                break;   // lave ou obstacle etranger : on s'arrete dessous
                            BlockState fill = (y == wantN) ? Blocks.GRASS_BLOCK.defaultBlockState()
                                    : (y >= wantN - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                            level.setBlock(mut.set(x, y, z), fill, FAST_FLAG);
                            newTop = y;
                        }
                        if (newTop > topSolid) wetFilled++;
                    }
                    continue;
                }
                BlockState surfState = level.getBlockState(mut.set(x, topSolid, z));
                if (!isNaturalTerrain(surfState)) { skipDecor++; continue; }
                want = Math.min(want, topSolid + 4);   // T282 : mini-comblement seulement, plus de collet +16
                // T288 (P2 + P4 PERMANENT — screen client 05.42.28 : fente
                // SECHE sombre collée au mur, 10-15 bl de profond, dd <= 3)
                // : dans le COEUR du ruban (dd <= 4), un creux sec plus
                // profond que le mini-comblement T282 restait un puits
                // contre les fondations — il est FORMELLEMENT INTERDIT de
                // laisser le sol descendre sous la rampe colle a la
                // structure. Le remblai est donc porte au profil (plafond
                // ancre+24, toujours sous Y0 puisque le profil descend des
                // Y0 lui-meme) ; le cap T282 +4 continuant de regir les
                // colonies ordinaires et tout dd >= 5.
                if (want <= topSolid && dd <= 4) {
                    int wantDeep = Math.min(y0 - MAX_SLOPE_STEP * (dd - 1), topSolid + 24);
                    if (wantDeep > topSolid) want = wantDeep;
                }
                if (want <= topSolid) continue;
                boolean hadSnow = level.getBlockState(mut.set(x, topSolid + 1, z)).is(Blocks.SNOW);
                int newTop = topSolid;
                for (int y = topSolid + 1; y <= want; y++) {
                    BlockState cur = level.getBlockState(mut.set(x, y, z));
                    if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW))) break;
                    BlockState fill = (y == want) ? Blocks.GRASS_BLOCK.defaultBlockState()
                            : (y >= want - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                    level.setBlock(mut.set(x, y, z), fill, FAST_FLAG);
                    newTop = y;
                }
                if (newTop > topSolid) {
                    raised++;
                    if (hadSnow && level.getBlockState(mut.set(x, newTop + 1, z)).isAir())
                        level.setBlock(mut.set(x, newTop + 1, z), Blocks.SNOW.defaultBlockState(), FAST_FLAG);
                }
            }
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T288 fusion sol/structure : {} colonnes de la couronne remontees au glacis "
                        + "(anti-montagne T282 : max +4, jamais au-dessus de Y0 ; decors/structure sautes : {} ; "
                        + "colonnes de nappe au ruban : {} vues, {} remplissage-de-fondation poses "
                        + "(T288 P2/P4 : fente/corps de crique au pied du mur comblee a fleur d'eau et au profil "
                        + "-- plus aucune tranchee ne peut longee la structure ; pilier interdit : jamais au-dessus "
                        + "du plan d'eau)), en {} ms",
                raised, skipDecor, waterCols, wetFilled, System.currentTimeMillis() - tic);
    }

    /** T279 (retour client 17/10 ~04h13, log 04:12:33 : diagnostic T246
     *  = marches verticales p4/p12 aux anneaux d1-d2, ex. « p12 53>65 @(1005,
     *  375) d1 » — UNE colonne qui monte de 12 d'un coup ; screenshot : « fines
     *  lignes de dirt de 1 blocs de large, qui delimite les zones ») :
     *  GARANTIE FINALE DE PENTE DU GLACIS. Quel que soit l'etage qui a laisse
     *  le front (fenetre de remblai du smoothing, tablier, fusion +16), la
     *  difference de sommet entre un anneau et l'anneau interieur deja
     *  finalise est ramenee a MAX_SLOPE_STEP (2), anneau par anneau en partant
     *  de l'emprise : le front vertical devient une rampe. Deux bornes dures :
     *  plancher = hauteur NATURELLE de la colonne (jamais re-creusee : une
     *  falaise naturelle n'est pas rasee, seule la matiere AJOUTEE par le
     *  pipeline est reprise) et plafond = naturel +8 (T282 : le plafond +16
     *  du T279 participait du collet « montagne » revu par le client 18/10 ;
     *  la rampe longue est desormais faite par le smooth, ici simple garde).
     *  Colonnes d'eau,
     *  decors, arbres et blocs de structure : sautes (ils servent d'ancre de
     *  hauteur mais ne sont jamais modifies). Seuls les chunks deja tenus par
     *  le keeper sont touches : +0 chargement. */
    private static void enforceGlacisGradient(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        if (CLEARANCE_PLAN == null || !CLEARANCE_PLAN.matches(level, structMin, structMax)
                || NATURAL_REF == null) {
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T279 glacis continu : pas de plan/reference naturelle pour cette emprise -- etape passee");
            return;
        }
        long tic = System.currentTimeMillis();
        final int R = 12;
        final int G = MAX_SLOPE_STEP;   // 2
        int y0 = CLEARANCE_PLAN.groundY();
        int x0 = structMin.getX() - R, x1 = structMax.getX() + R;
        int z0 = structMin.getZ() - R, z1 = structMax.getZ() + R;
        int w = x1 - x0 + 1, h = z1 - z0 + 1;
        int[][] top = new int[w][h];
        int[][] dd = new int[w][h];
        int[][] ref = new int[w][h];
        int scanTop = Math.max(structMax.getY(), y0 + 8);
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int x = x0 + i, z = z0 + j;
                int ddx = x < structMin.getX() ? structMin.getX() - x : (x > structMax.getX() ? x - structMax.getX() : 0);
                int ddz = z < structMin.getZ() ? structMin.getZ() - z : (z > structMax.getZ() ? z - structMax.getZ() : 0);
                dd[i][j] = Math.max(ddx, ddz);
                int ri = x - NR_X0, rj = z - NR_Z0;
                ref[i][j] = (ri >= 0 && ri < NR_W && rj >= 0 && rj < NR_H)
                        ? NATURAL_REF[ri][rj] : Integer.MIN_VALUE;
                // Emprise : l'ancre est le SOL ZERO (Y0), jamais les blocs de
                // la structure — sans cela la relaxation tirerait le glacis
                // vers les toits.
                int t;
                if (dd[i][j] == 0) {
                    t = y0;
                } else {
                    t = -1;
                    net.minecraft.world.level.chunk.LevelChunk lcScan =
                            deepluckyblock.util.SafeSurface.loaded(level, x >> 4, z >> 4)
                                    ? level.getChunkSource().getChunkNow(x >> 4, z >> 4) : null;
                    if (lcScan != null) {
                        for (int y = scanTop; y >= y0 - 12; y--) {
                            BlockState s = lcScan.getBlockState(mut.set(x, y, z));
                            if (!s.getFluidState().isEmpty() || isIceFamily(s)) { t = Integer.MIN_VALUE; break; }
                            if (s.isAir() || s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW)
                                    || isLeaf(s) || isLog(s) || !s.blocksMotion()) continue;
                            t = y;
                            break;
                        }
                    }
                }
                // T286 (meme retour) : la nappe vanilla memorisee (lac/poche
                // eventuellement assechee pendant le chantier) n'est PAS un
                // ancre de terrain — ni remblai par-dessus (sinon pilier de
                // dirt emergeant de l'eau restauree), ni coupe, ni hauteur
                // tiree de son fond.
                if (t != Integer.MIN_VALUE && t >= 0
                        && hasNaturalWaterRef() && naturalWaterAt(x, z)) {
                    t = Integer.MIN_VALUE;
                }
                top[i][j] = t;
            }
        }
        long lowered = 0, raised = 0, skipped = 0;
        it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap glacisDirtyMasks =
                new it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap();
        long[] tmpMask = {0L};
        BlockState airState = Blocks.AIR.defaultBlockState();
        for (int ring = 1; ring <= R; ring++) {
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (dd[i][j] != ring) continue;
                    int t = top[i][j];
                    if (t == Integer.MIN_VALUE || t < 0) continue;         // eau / hors scan
                    if (ref[i][j] == Integer.MIN_VALUE) { skipped++; continue; }   // pas de naturel connu : jamais toucher
                    int x = x0 + i, z = z0 + j;
                    int cx = x >> 4, cz = z >> 4;
                    if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) { skipped++; continue; }
                    net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                    if (lc == null) { skipped++; continue; }
                    if (!isNaturalTerrain(lc.getBlockState(mut.set(x, t, z)))) continue; // decor/arbre/structure : ancre seulement
                    // Anneau precedent (deja finalise a cette etape) : ses
                    // sommets bornent la colonne courante.
                    int lo = Integer.MIN_VALUE, hi = Integer.MIN_VALUE;
                    for (int dx = -1; dx <= 1; dx++) {
                        for (int dz = -1; dz <= 1; dz++) {
                            int ni = i + dx, nj = j + dz;
                            if (ni < 0 || ni >= w || nj < 0 || nj >= h) continue;
                            if (dd[ni][nj] != ring - 1) continue;
                            int nt = top[ni][nj];
                            if (nt < 0 || nt == Integer.MIN_VALUE) continue;
                            lo = lo == Integer.MIN_VALUE ? nt : Math.min(lo, nt);
                            hi = hi == Integer.MIN_VALUE ? nt : Math.max(hi, nt);
                        }
                    }
                    if (hi == Integer.MIN_VALUE) lo = hi = y0;              // ancre de repli : sol zero de la structure
                    int nat = ref[i][j];
                    int want = t;
                    int cappedNat = ring <= FORCED_LOW_COLLAR_RADIUS ? Math.min(nat, y0 - 2) : nat;
                    int cutFloor = Math.max(cappedNat, glacisContactFloor(ring));
                    if (t > hi + G) want = Math.max(hi + G, cutFloor);      // jamais sous le plancher de coupe
                    else if (t < lo - G) want = Math.min(lo - G, nat + 8);  // T282 : jamais monter de plus de 8 (collet +16 supprime)
                    if (ring <= FORCED_LOW_COLLAR_RADIUS && want > y0) want = y0;
                    if (want == t) continue;
                    long ck = lc.getPos().toLong();
                    tmpMask[0] = glacisDirtyMasks.getOrDefault(ck, 0L);
                    boolean hadSnow = lc.getBlockState(mut.set(x, t + 1, z)).is(Blocks.SNOW);
                    if (want > t) {
                        if (hadSnow) {
                            setPaletteBlockInChunk(level, lc, x, t + 1, z, airState, tmpMask);
                        }
                        int newTop = t;
                        for (int y = t + 1; y <= want; y++) {
                            BlockState cur = lc.getBlockState(mut.set(x, y, z));
                            if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW) || cur.canBeReplaced())) break;
                            BlockState fill = (y == want) ? Blocks.GRASS_BLOCK.defaultBlockState()
                                    : (y >= want - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                            setPaletteBlockInChunk(level, lc, x, y, z, fill, tmpMask);
                            newTop = y;
                        }
                        if (newTop > t) {
                            top[i][j] = newTop;
                            raised++;
                            if (hadSnow && lc.getBlockState(mut.set(x, newTop + 1, z)).isAir()
                                    && canSupportSnowLayer(lc, mut, x, newTop, z)) {
                                setPaletteBlockInChunk(level, lc, x, newTop + 1, z, Blocks.SNOW.defaultBlockState(), tmpMask);
                            }
                        }
                    } else {
                        boolean clean = true;
                        for (int y = t; y > nat && y > want; y--) {
                            BlockState s = lc.getBlockState(mut.set(x, y, z));
                            if (s.isAir() || s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW) || s.canBeReplaced()) continue;
                            if (!isNaturalTerrain(s)) { clean = false; break; }
                        }
                        if (!clean) { skipped++; continue; }
                        // T304 : purger AUSSI t+1..t+2 (couches SNOW/plantes qui coiffaient l'ancien sol t)
                        // et NE PLUS sauter Blocks.SNOW dans la descente (cause des 1 672 tapis flottants !).
                        int clearTop = Math.min(level.getMaxBuildHeight() - 2, t + 2);
                        for (int y = clearTop; y > want; y--) {
                            BlockState s = lc.getBlockState(mut.set(x, y, z));
                            if (s.isAir()) continue;
                            if (y > t && !(s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW) || s.canBeReplaced())) continue;
                            setPaletteBlockInChunk(level, lc, x, y, z, airState, tmpMask);
                        }
                        BlockState topNow = lc.getBlockState(mut.set(x, want, z));
                        if (isNaturalTerrain(topNow) && !isIceFamily(topNow)
                                && !topNow.is(Blocks.GRASS_BLOCK) && !topNow.is(Blocks.PODZOL)
                                && !topNow.is(Blocks.MYCELIUM) && !topNow.is(Blocks.SAND)
                                && !topNow.is(Blocks.RED_SAND) && !topNow.is(Blocks.SNOW_BLOCK)) {
                            setPaletteBlockInChunk(level, lc, x, want, z, Blocks.GRASS_BLOCK.defaultBlockState(), tmpMask);
                            topNow = Blocks.GRASS_BLOCK.defaultBlockState();
                        }
                        if (hadSnow && canSupportSnowLayer(lc, mut, x, want, z)
                                && lc.getBlockState(mut.set(x, want + 1, z)).isAir()) {
                            setPaletteBlockInChunk(level, lc, x, want + 1, z, Blocks.SNOW.defaultBlockState(), tmpMask);
                        }
                        top[i][j] = want;
                        lowered++;
                    }
                    if (tmpMask[0] != 0L) {
                        glacisDirtyMasks.put(ck, tmpMask[0]);
                    }
                }
            }
        }
        for (var entry : glacisDirtyMasks.long2LongEntrySet()) {
            long ck = entry.getLongKey();
            long m = entry.getLongValue();
            int cx = net.minecraft.world.level.ChunkPos.getX(ck);
            int cz = net.minecraft.world.level.ChunkPos.getZ(ck);
            net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
            if (lc != null && m != 0L) flushChunkSections(level, lc, m);
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T286 glacis continu : {} colonnes abaissees, {} remontees "
                        + "(pente <= {} d'anneau en anneau sur {} blocs autour de l'emprise ; plancher = max(naturel, profil contact T284) ; "
                        + "nappe vanilla exclue T286 (jamais de talus/pilier dans le lac) ; colonnes protegees : {}), en {} ms",
                lowered, raised, G, R, skipped, System.currentTimeMillis() - tic);
    }

    /** T280 : degel selectif de la glace FRAICHE formee pendant les travaux
     *  (gelerie vanilla sur lumiere perimee des ecritures FAST_FLAG, biome
     *  froid + ciel visible). Un bloc ICE/FROSTED_ICE n'est fondu QUE si les
     *  trois signes d'une croute fraiche sont presents : (1) au moins une de
     *  ses QUATRE faces horizontales touche de l'eau LIQUIDE au meme niveau
     *  (une nappe integralement gelee au worldgen n'en montre aucune : ses
     *  blocs interieurs sont entoures de glace, son rivage touche de la terre,
     *  pas de l'eau libre), (2) le dessus est a l'air ou sous une couche de
     *  neige (gel expose au ciel — une caverne gelee naturelle est protegee),
     *  (3) jamais PACKED_ICE / BLUE_ICE (qui ne viennent jamais du gel
     *  vanilla). Deux passages max : chaque fonte expose au plus un bloc
     *  voisin supplementaire, un rivage de nappe legale ne peut donc rien
     *  perdre au-dela d'une frange de 1-2 blocs que le gel vanilla refera
     *  naturellement s'il en a les conditions. Fenetre = la meme que le
     *  coussin du sweep (+8), uniquement dans les chunks tenus par le keeper
     *  (+0 chargement). Posee en flag 3 = voisins + lumiere mis a jour (la
     *  cause du gel est corrigee localement). */
    private static final java.util.function.Predicate<BlockState> HAS_FRESH_ICE =
            s -> s.is(Blocks.ICE) || s.is(Blocks.FROSTED_ICE);

    private static boolean chunkHasAnySectionWith(ChunkAccess chunk, java.util.function.Predicate<BlockState> pred) {
        if (chunk == null) return false;
        for (LevelChunkSection sec : chunk.getSections()) {
            if (sec != null && !sec.hasOnlyAir() && sec.maybeHas(pred)) return true;
        }
        return false;
    }

    private static void thawFreshIce(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        long tic = System.currentTimeMillis();
        int x0 = structMin.getX() - 8, x1 = structMax.getX() + 8;
        int z0 = structMin.getZ() - 8, z1 = structMax.getZ() + 8;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        BlockPos.MutableBlockPos n = new BlockPos.MutableBlockPos();
        long melted = 0, scanned = 0, keptCrustless = 0, skippedChunks = 0;
        for (int pass = 0; pass < 2; pass++) {
            for (int cx = x0 >> 4; cx <= x1 >> 4; cx++) {
                for (int cz = z0 >> 4; cz <= z1 >> 4; cz++) {
                    ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
                    if (chunk == null) { skippedChunks += 256; continue; }
                    if (!chunkHasAnySectionWith(chunk, HAS_FRESH_ICE)) continue;
                    int bx0 = Math.max(x0, cx << 4), bx1 = Math.min(x1, (cx << 4) + 15);
                    int bz0 = Math.max(z0, cz << 4), bz1 = Math.min(z1, (cz << 4) + 15);
                    for (int x = bx0; x <= bx1; x++) {
                        int lx = x & 15;
                        for (int z = bz0; z <= bz1; z++) {
                            int lz = z & 15;
                            int topY = Math.min(level.getMaxBuildHeight() - 1,
                                    chunk.getHeight(Heightmap.Types.WORLD_SURFACE, lx, lz) + 1);
                            mut.set(x, topY, z);
                            while (mut.getY() > 30) {
                                BlockState bs = readBlock(level, chunk, mut, x, mut.getY(), z);
                                if (bs.blocksMotion() || !bs.getFluidState().isEmpty() || bs.is(Blocks.SNOW)) break;
                                mut.move(0, -1, 0);
                            }
                            if (mut.getY() <= 30) continue;
                            BlockState s = readBlock(level, chunk, mut, x, mut.getY(), z);
                            if (s.is(Blocks.SNOW)) {
                                mut.move(0, -1, 0);
                                s = readBlock(level, chunk, mut, x, mut.getY(), z);
                            }
                            if (!s.is(Blocks.ICE) && !s.is(Blocks.FROSTED_ICE)) continue;
                            scanned++;
                            boolean liquidNeighbor
                                    = !level.getFluidState(n.set(mut.getX() + 1, mut.getY(), mut.getZ())).isEmpty()
                                    || !level.getFluidState(n.set(mut.getX() - 1, mut.getY(), mut.getZ())).isEmpty()
                                    || !level.getFluidState(n.set(mut.getX(), mut.getY(), mut.getZ() + 1)).isEmpty()
                                    || !level.getFluidState(n.set(mut.getX(), mut.getY(), mut.getZ() - 1)).isEmpty();
                            if (!liquidNeighbor) { keptCrustless++; continue; }
                            level.setBlock(mut, Blocks.WATER.defaultBlockState(), 3);
                            melted++;
                        }
                    }
                }
            }
            if (scanned == 0) break;
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T280 degel : {} blocs de glace fraiche refondus en eau "
                        + "(croutes examinees : {} ; glace sans eau adjacente conservee : {} ; "
                        + "colonnes hors keeper sautees : {} ; 2 passages), en {} ms",
                melted, scanned, keptCrustless, skippedChunks, System.currentTimeMillis() - tic);
    }

    // ------------------------------------------------------------------
    // T263 : SWEEP NEIGE FINAL — « scanne tout a la fin, chunk par chunk »
    // ------------------------------------------------------------------
    /** T263 (client 15/10 03:52-03:54, run T261 : « le code qui demande a ce
     *  qu'il y ait TOUJOURS une layer de snow sur les blocs de grass eneiges
     *  ne fonctionne pas -- tu vas plutot scanner tout a la fin, chunk par
     *  chunk (rapidement) pour trouver tous les blocs de grass avec le skin
     *  neige -- et a EUX, tu vas forcer [pattern] une couche de neige, ou
     *  plus sur ces blocs ») : DERNIERE etape de la chaine, juste avant la
     *  liberation des chunks (keeper encore actif -> zero chargement
     *  supplementaire). Scanne chunk par chunk toutes les colonnes de la
     *  zone terrain (+ coussin du raccord), repere tout
     *  {@code grass_block[snowy=true]} et lui FORCE une couche de neige de
     *  hauteur k tiree selon les taux exacts demandes (le pattern litteral
     *  du client : 24 fois 1, 12 fois 2, 3 fois 3 = ~61/31/8 %), de facon
     *  deterministe par position (un second scan ne change plus rien).
     *  Couche existante plus fine : relevee a k. Dessus occupe par autre
     *  chose qu'air/neige (fleur, pot, obstacle) : on ne touche a rien. */
    private static final int[] T263_SNOW_PATTERN = {
            1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 3, 1, 1, 1, 1, 1, 1, 1, 1, 2,
            1, 2, 1, 2, 1, 1, 1, 2, 2, 1, 3, 3, 2, 2, 2, 1, 1, 1, 2, 1};

    private static final java.util.function.Predicate<BlockState> HAS_SNOW_OR_SNOWY_DIRT =
            s -> s.is(Blocks.SNOW)
                    || (s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                            && s.getValue(BlockStateProperties.SNOWY));
    private static final java.util.function.Predicate<BlockState> HAS_SNOW_SNOWY_OR_EARTH =
            s -> s.is(Blocks.SNOW) || isBareEarthSkin(s)
                    || (s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                            && s.getValue(BlockStateProperties.SNOWY));

    private static void forceSnowLayerSweep(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        long tic = System.currentTimeMillis();
        // T264 (run T263 du 15/10 05:01-05:29 : « pleins de chunks proche
        // structure avec des blocs de grass enneigee sans snow dessus ;
        // bande de ~4 blocs au nord, ~5 a l'ouest, ~13 a l'est, sud parfait »
        // + « tu as oublie la neige finale sur les arbres une fois pousses ») :
        // la bbox T263 (ring+4) etait TROP JUSTE — les passes herbee/snowy
        // (naturalise, replant, raccord) couvrent ring+NATURALIZE_EXTRA_RING
        // (= ring+16, cf. track/mesure finale) : la bande decouverte
        // (12 blocs en trop, d'ou le « 13 a l'est ») restait grise. Le sweep
        // balaie maintenant EXACTEMENT la fenetre traitee (+ 2 blocs de
        // coussin), donc la bordure ET le sol entre les arbres replantes.
        // Hors keeper (coussin) : chunk absent = ignore et compte (jamais de
        // chargement synchrone ajoute).
        int r = terrainRing() + NATURALIZE_EXTRA_RING + 2;
        int xMin = structMin.getX() - r, xMax = structMax.getX() + r;
        int zMin = structMin.getZ() - r, zMax = structMax.getZ() + r;
        // T273 (precision client 16/10 ~09h, run mixte T270 du 06:34 : « le
        // gris etait le GRAND CADRE qui encadre toute la grande zone, comme
        // tout a l'heure ; les 3/4 du gris etaient sans rien au dessus a part
        // de l'air ») : le cadre = des snowy nus PEINTS PAR NOS PASSES
        // (lissage multi-rayons T263/T240, naturalize/replant) un cran
        // AU-DELA de la fenetre balayee par le sweep — la faute historique du
        // bandeau T264, a nouveau le cas puisque la pose n'est plus universelle
        // mais la peinture snowy, elle, continue. Remede : le balayage gagne
        // un COUSSIN DE DE-NEIGE de +8 blocs autour de la fenetre. Dans ce
        // cadre exterieur on ne POSE JAMAIS rien (monde vierge intouchable) :
        // colonne couverte par snowCoverHere = on laisse (biome neige pur :
        // zero touche) ; colonne refusee = de-neige pleine profondeur T272,
        // comme a l'interieur. C'est ce cadre qui portait le gris.
        int r2 = r + 8;
        int xMin2 = structMin.getX() - r2, xMax2 = structMax.getX() + r2;
        int zMin2 = structMin.getZ() - r2, zMax2 = structMax.getZ() + r2;
        // T282 (retour client 18/10, points 3-4 : « les chunks exterieurs
        // ouverts temporairement pour les smooths gardent du grass_neige
        // (snowy=true) SANS couche — faut direct apres les smooths proceder
        // a la neige AVANT de refermer ces chunks (s'ils sont neigeux) ») :
        // le balayage couvre l'UNION du coussin habituel, de la fenetre
        // reelle des lissages (SMOOTH_WIN) et du rectangle ENTIER tenu par
        // le keeper. Autrement dit chaque chunk ouvert pour un smooth passe
        // par la passe neige (snowCoverHere decide, comme partout) tant
        // qu'il est encore epingle — c.-a-d. AVANT la liberation qui suit
        // immediatement ce sweep. Hors keeper : chunk absent = ignore,
        // jamais de chargement synchrone ajoute (regle T264 conservee).
        if (SMOOTH_WIN_SET) {
            xMin2 = Math.min(xMin2, SMOOTH_WIN_X0 - 8);
            zMin2 = Math.min(zMin2, SMOOTH_WIN_Z0 - 8);
            xMax2 = Math.max(xMax2, SMOOTH_WIN_X1 + 8);
            zMax2 = Math.max(zMax2, SMOOTH_WIN_Z1 + 8);
        }
        int[] held = deepluckyblock.util.ChunkKeeper.zoneBlockBounds(level);
        if (held != null) {
            xMin2 = Math.min(xMin2, held[0] - 8);
            zMin2 = Math.min(zMin2, held[1] - 8);
            xMax2 = Math.max(xMax2, held[2] + 8);
            zMax2 = Math.max(zMax2, held[3] + 8);
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        long scanned = 0, snowySeen = 0, placed = 0, raised = 0, k1 = 0, k2 = 0, k3 = 0;
        long chunkCount = 0, skippedChunks = 0, probed = 0, debugShown = 0;
        long capped = 0, skipObstacle = 0, alreadyDeep = 0, skippedNoSurf = 0;
        long waterIce = 0, inner = 0, melted = 0, unsnowed = 0;
        long frameMelted = 0, frameUnsnowed = 0, framePlaced = 0;
        long skipIceSupport = 0;   // T282 : poses/epaississements refuses (support effectif = glace)
        long skipWaterSupport = 0; // T285 : idem, support effectif = eau (l'eau ne transitionne pas non plus)
        long purgedWaterIce = 0;   // T285 : couches RETIREES d'un support eau/glace (stock herite + neige gelee vanilla)
        long strippedInner = 0, unflaggedInner = 0;   // T277 : neige dedans, pleine colonne
        deepluckyblock.util.TerrainMother mSweep = deepluckyblock.util.TerrainMother.current();
        boolean noSnowSources = (mSweep != null && !mSweep.hasSnowSources());
        for (int cx = xMin2 >> 4; cx <= xMax2 >> 4; cx++) {
            for (int cz = zMin2 >> 4; cz <= zMax2 >> 4; cz++) {
                ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz); // T301-B
                if (chunk == null) { skippedChunks++; continue; }
                chunkCount++;
                if (noSnowSources && deepluckyblock.util.ChunkKeeper.coversChunk(level, cx, cz)
                        && !chunkHasAnySectionWith(chunk, HAS_SNOW_OR_SNOWY_DIRT)) {
                    continue;
                }
                net.minecraft.world.level.chunk.LevelChunk sweepLc =
                        (chunk instanceof net.minecraft.world.level.chunk.LevelChunk lcSw) ? lcSw : null;
                long[] sweepMask = {0L};
                for (int lx = 0; lx < 16; lx++) {
                    int x = (cx << 4) + lx;
                    // T275 (screen client 16/10 08:31 : « il y a clairement
                    // encore le cadre gris, visible sous forme de lignes
                    // exterieures encadrant ») : le filtre X utilisait la
                    // fenetre INTERIEURE (xMin/xMax) alors que le filtre Z
                    // utilisait le coussin (zMin2/zMax2) => les bandes
                    // OUEST et EST du coussin +8 et les 4 COINS n'etaient
                    // JAMAIS balayes : deux raies N-S grises + le plateau
                    // terrasse gris du coin sud-ouest restaient tels quels
                    // (les 1948 poses « cadre » du run T274 ne couvraient
                    // que les bandes nord/sud). Les DEUX filtres bornent
                    // desormais au coussin ; xMin/xMax ne servent plus qu'a
                    // distinguer innerCol pour les compteurs.
                    if (x < xMin2 || x > xMax2) continue;
                    for (int lz = 0; lz < 16; lz++) {
                        int z = (cz << 4) + lz;
                        if (z < zMin2 || z > zMax2) continue;
                        scanned++;
                        boolean innerCol = x >= xMin && x <= xMax && z >= zMin && z <= zMax;
                        boolean coveredHere = snowCoverHere(level, level.getSeed(), x, z);
                        if (!coveredHere) {
                            melted++;
                            if (!innerCol) frameMelted++;
                        // T270 (plainte client 16/10 ~07h, verbatim : « si on
                        // spawn la structure hors biome neige, le terrain se
                        // fait completement enneiger et la structure aussi
                        // (comportement des biomes neiges), ce qui n'est pas
                        // normal ! les layer de snow doivent seulement
                        // apparaitre sur les biomes neiges [...] seulement en
                        // mettre dans les chunks ou de base on a detecte de la
                        // neige, et la faire spread dans les chunks autour non
                        // neige si jamais il y en a dans la zone [...] comme en
                        // spray : grosse quantite collee direct aux chunks
                        // neige deja, et de moins en moins de neige lorsqu'on
                        // rentre dans des zones chunk non neige ») : le sweep
                        // T268 universalisait la pose (quel que soit le biome)
                        // -> en plaine/savane, TOUT devenait blanc, y compris
                        // la structure. La colonne n'est desormais traitee QUE
                        // si snowCoverHere le decide : taux de neige MESURE
                        // VIERGE par chunk (primeSnowRates au stream, avant
                        // toute ecriture ; repli biome seulement si chunk
                        // illisible), couverture integrale en chunk natif,
                        // fondu bilineaire + retombee de perimetre + congeres
                        // en plaques dans les chunks non-neige voisins
                        // (mecanique T254-T259 deja validee en jeu). Auncun
                        // chunk neige dans la zone = ZERO couche, ni sur le
                        // terrain, ni sur la structure, ni sur les arbres.
                        // Et un snowy nu refuse de couche repasse en herbe
                        // normale : sinon le « gris » T267-bis reapparaitrait
                        // exactement la ou l'on refuse. Couche native SNOW :
                        // on n'y touche pas.
                            // T272 (run T270 in-game 16/10 06:34, client
                            // 06:34:55 : « OH NOOON, gros retour en arriere,
                            // on a de nouveau les bordures grises sur terrain
                            // neige ! ») : la de-neige T270 s'arretait au
                            // PREMIER corps plein — 3470 snowy nus corriges,
                            // mais tout snowy cache SOUS un obstacle (toit de
                            // la structure, canopee, tronc replante, cloture,
                            // surplomb coupe) gardait son flag => la bordure
                            // grise revenue. Descente ENTIERE de la colonne,
                            // meme regle que la passe B T269 : air/herbes/
                            // poudreuse traverses, chaque corps inspecte puis
                            // on continue. Une couche SNOW legit PROTEGE son
                            // support (rendu blanc, a garder) ; tout autre
                            // SnowyDirtBlock snowy=true repasse en herbe
                            // normale — eau, glace, roche, bois : traverses
                            // sans rien toucher.
                            int hy = chunk.getHeight(
                                    net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                                    lx, lz);
                            long protectY = Long.MIN_VALUE;
                            int y = hy + 1;
                            final int yFloor = Math.max(level.getMinBuildHeight(), hy - 48);
                            while (y >= yFloor) {
                                LevelChunkSection sec = sectionAt(chunk, y);
                                if (sec != null && (sec.hasOnlyAir() || !sec.maybeHas(HAS_SNOW_OR_SNOWY_DIRT))) {
                                    y = (y & ~15) - 1;
                                    continue;
                                }
                                pos.set(x, y, z);
                                BlockState s = readBlock(level, chunk, pos, x, y, z);
                                if (s.isAir() || s.canBeReplaced()
                                        || s.is(Blocks.POWDER_SNOW)) {
                                    y--;
                                    continue;
                                }
                                if (s.is(Blocks.SNOW)) {
                                    protectY = y - 1;   // support de la couche = neige legit, on le garde
                                    y--;
                                    continue;
                                }
                                if (y == protectY) {
                                    y--;
                                    continue;
                                }
                                if (s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                                        && s.getValue(BlockStateProperties.SNOWY)) {
                                    writeSweepBlock(level, sweepLc, pos, x, y, z,
                                            s.setValue(BlockStateProperties.SNOWY, false), sweepMask);
                                    unsnowed++;
                                    if (!innerCol) frameUnsnowed++;
                                }
                                y--;
                            }
                            continue;
                        }
                        // T274 (screen client run T273 07:29, toujours le
                        // grand cadre gris) : le skip « couverte mais hors
                        // fenetre => on ne touche pas » du T273 laissait
                        // JUSTEMENT les snowy nus de nos passes dans le
                        // coussin, la ou la congere dit neige = la ligne
                        // visible restante. Le coussin recoit le traitement
                        // COMPLET : pose comme a l'interieur quand
                        // snowCoverHere le decide (la retombee de perimetre
                        // T259 fond deja vers le taux reel du vrai dehors =
                        // pas de rectangle blanc), et de-neige quand il
                        // refuse. « Vierge intouchable » est deja garanti par
                        // les taux mesures, pas par un skip.
                        int sky = chunk.getHeight(
                                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, lx, lz);
                        // T267 (run T266 12:51-12:56 : « TOUTE la zone structure
                        // a le sol en grass snow, mais 0 layer » + « le grand
                        // contour aussi, par tous les cotes » alors que le log
                        // disait 16 770 poses) : la sonde T265 (sky+2..sky-12)
                        // ne descendait PAS ASSEZ quand NO_LEAVES vise le haut
                        // d'un obstacle : toit/murs de la structure (15-40 bl au
                        // dessus du sol interieur) ou tronc des GRANDS sapins
                        // replantes (les feuilles sont ignorees par NO_LEAVES,
                        // pas les troncs) -> le snowy du sol n'etait jamais
                        // atteint = skip SILENCIEUX, non compte, non pose -> les
                        // seules poses etaient les zones degagees et les petits
                        // arbres (d'ou le damier visible la ou ca passait). La
                        // sonde descend desormais jusqu'a sky-48 : le 1er
                        // SnowyDirtBlock snowy rencontre en descendant EST le
                        // sol (la structure n'en contient jamais), et les
                        // colonnes sans aucun snowy sont COMPTEES (skippedNoSurf).
                        // T268 (run T267 15/10 23:27, client : « encore le gris
                        // = dirt version snow buggee ou tu n'as pas mis la layer
                        // de snow dessus ») — DEUX sources de gris, meme racine
                        // « pas de couche » : (1) un grass_block (meme snowy=true)
                        // SANS couche rend son DESSUS en herbe teintee biome
                        // (gris-sauge) — le blanc vanilla = la COUCHE au-dessus,
                        // pas le dessus du bloc — et verifyGrassColumn repeint
                        // le sol en GRASS_BLOCK snowy=false nu ; (2) pierre,
                        // gravier, podzol, chemin, sable exposes par les coupes
                        // du lissage ne sont PAS des SnowyDirtBlock : le sonde
                        // T267 les classait « sans snowy » (les 6097 colonnes,
                        // 29 % du balayage !) et n'y posait rien. Le scan
                        // s'arrete desormais au 1er CORPS PLEIN (tout solide
                        // opaque, plus seulement snowy=true) et la couche vise
                        // TOUT sol expose au ciel : herbe, terre, pierre,
                        // gravier, podzol, sable, chemin, bloc de neige,
                        // canopee (feuilles), troncs, toits, vitres. Restent
                        // INTOUCHABLES et COMPTEES : toute eau/lave et TOUTE
                        // glace de surface (ICE/PACKED/BLUE/FROSTED — consigne
                        // client T267 « ice = eau, on ne modifie pas sa
                        // surface »), et aucune couche n'est posee si le bloc
                        // cible est occupe (recoltes/fleurs du village restent).
                        int wsTop = chunk.getHeight(
                                net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, lx, lz);
                        int surfY = -1;
                        boolean wetCol = false;
                        for (int y = Math.max(sky + 2, wsTop); y >= sky - 48; y--) {
                            pos.set(x, y, z);
                            BlockState s = chunk.getBlockState(pos);
                            if (s.isAir() || s.canBeReplaced()
                                    || s.is(Blocks.POWDER_SNOW)
                                    || s.getBlock() instanceof net.minecraft.world.level.block.BushBlock) {
                                continue;   // vide, herbes, fleurs, poudreuse : on descend
                            }
                            if (!s.getFluidState().isEmpty()) {
                                wetCol = true;   // eau (ou lave) : intouchable
                                break;
                            }
                            if (s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE)
                                    || s.is(Blocks.BLUE_ICE) || s.is(Blocks.FROSTED_ICE)) {
                                wetCol = true;   // glace = eau : intouchable (T267)
                                break;
                            }
                            if (s.is(Blocks.SNOW)) {
                                // T304 : si ce tapis SNOW flotte dans l'air ou sur un support invalide,
                                // on le purge immediatement et on CONTINUE de descendre jusqu'au vrai sol !
                                if (!canSupportSnowLayer(chunk, pos, x, y - 1, z)) {
                                    writeSweepBlock(level, sweepLc, pos, x, y, z, Blocks.AIR.defaultBlockState(), sweepMask);
                                    continue;
                                }
                                surfY = y - 1;   // couche legit : base = son vrai support porteur
                            } else {
                                surfY = y;       // 1er corps plein = surface
                            }
                            break;
                        }
                        // T268 / T259 : si la base retenue est de la GLACE (cas
                        // couche de neige existante posee sur un lac gele :
                        // surfY = y-1 = ICE, jamais vu par le wetCol du scan),
                        // l'ELEVER reviendrait a epaissir la neige sur glace =
                        // spread interdit. La colonne est classee eau/glace,
                        // comptee, intouchee.
                        if (!wetCol && surfY >= 0) {
                            pos.set(x, surfY, z);
                            BlockState base = chunk.getBlockState(pos);
                            if (base.is(Blocks.ICE) || base.is(Blocks.PACKED_ICE)
                                    || base.is(Blocks.BLUE_ICE) || base.is(Blocks.FROSTED_ICE)) {
                                wetCol = true;
                            }
                        }
                        if (wetCol) {
                            waterIce++;
                            // T285 (retour client run T284 21/10, screens
                            // 23.08.22/.57 : damier de couches de neige
                            // PERSISTANT dans le lac gele / l'eau libre —
                            // « la glace ne transitionne pas ») : garde a la
                            // pose ETENDU eau+glace desormais, mais il faut
                            // aussi PURGER le stock : couches posees par les
                            // sprays d'avant T282, neige meteo vanilla gelee
                            // sur la banquise, tapis herites d'anciens runs.
                            // On retire les couches SNOW qui coiffent la
                            // colonne eau/glace, SANS jamais toucher ni l'eau
                            // ni la glace elles-memes (intouchables T267) ni
                            // la poudreuse legit.
                            for (int y = sky + 2; y >= sky - 48; y--) {
                                pos.set(x, y, z);
                                BlockState s4 = chunk.getBlockState(pos);
                                if (s4.isAir() || s4.canBeReplaced()
                                        || s4.is(Blocks.POWDER_SNOW)) continue;
                                if (!s4.is(Blocks.SNOW)) break;   // corps eau/glace : stop
                                writeSweepBlock(level, sweepLc, pos, x, y, z, Blocks.AIR.defaultBlockState(), sweepMask);
                                purgedWaterIce++;
                            }
                            continue;
                        }
                        if (surfY < 0) {
                            skippedNoSurf++;
                            if (debugShown < 12) {
                                pos.set(x, sky - 1, z);
                                debugShown++;
                                deepluckyblock.util.DebugLog.structure(
                                        "T268 sweep debug-skip col {},{} : aucun corps plein entre {} et {} (block(sky-1)={})",
                                        x, z, sky - 48, sky + 2, chunk.getBlockState(pos));
                            }
                            continue;
                        }
                        if (surfY != sky - 1) probed++;
                        snowySeen++;
                        // T277 (run T275 client 17/10 ~01h14-01h20 : « encore
                        // de la neige dans ma structure » + « tu n'as fait qu'en
                        // un seul Y, pas jusqu'en haut », « une layer basse ») :
                        // motionY = la TOITURE de la colonne (premier bloc qui
                        // bloque le mouvement depuis le ciel, feuilles exclues
                        // = la canopee laisse encore passer la neige, conforme
                        // T269 « sol sous la canopee couvert »). Un toit de la
                        // structure (pierre/bois/verre) compte : tout ce qui
                        // est SOUS motionY est « dedans » et ne doit JAMAIS
                        // recevoir ni garder de neige, sur TOUTE la colonne,
                        // pas seulement la layer basse.
                        int motionY = chunk.getHeight(
                                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                                lx, lz);
                        // T269 : le 1er corps etait-il lui-meme le sol en
                        // herbe ? Si oui, la passe A l'a deja couche et la
                        // passe B (sol interieur, en fin de colonne) est
                        // inutile ; sinon (toit, surplomb, canopee), B
                        // redescendra chercher la peau herbe en dessous.
                        boolean firstWasSnowy = chunk.getBlockState(pos.set(x, surfY, z)).getBlock()
                                instanceof net.minecraft.world.level.block.SnowyDirtBlock;
                        // T267 (run T266, client 12:48 : « tu repetes trop
                        // parfaitement ton pattern de snow » + « je t'ai donne
                        // des TAUX, pas un pattern exact a repeter betement, ca
                        // se voit ») : le couple tableau 39 valeurs + mix
                        // lineaire produisait des stries/diagonales. MEMES TAUX
                        // EXACTS qu'ordonnes (24x1 / 12x2 / 3x3 sur 39 ≈
                        // 61,5 / 30,8 / 7,7 %), mais k est desormais tire d'un
                        // hash fort (splitmix64) de la colonne : aucune structure
                        // spatiale visible, deterministe (un re-run donne le
                        // meme tapis), taux identiques en moyenne.
                        deepluckyblock.util.TerrainMother mLayer = deepluckyblock.util.TerrainMother.current();
                        int k;
                        if (mLayer != null) {
                            k = terrainSnowLayers(mLayer, level.getSeed(), x, z);
                        } else {
                            long h = (long) x * 0x9E3779B97F4A7C15L;
                            h += (long) z + 0x9E3779B97F4A7C15L + (h << 6) + (h >>> 2);
                            h ^= h >>> 30; h *= 0xBF58476D1CE4E5B9L;
                            h ^= h >>> 27; h *= 0x94D049BB133111EBL;
                            h ^= h >>> 31;
                            double u = (h >>> 11) * 0x1.0p-53;
                            k = (u < 24.0 / 39.0) ? 1 : (u < 36.0 / 39.0) ? 2 : 3;
                        }
                        pos.set(x, surfY + 1, z);
                        BlockState above = chunk.getBlockState(pos);
                        // T277 : JAMAIS remplacer une recolte (CropBlock) — la
                        // neige passait au travers des choux client (screen
                        // 01.18.47-01.18.34, couches posees au milieu des
                        // cultures). Seules les plantes sauvages restent
                        // remplacables comme la neige meteo.
                        if (above.isAir() || (above.canBeReplaced()
                                && !(above.getBlock() instanceof net.minecraft.world.level.block.CropBlock))) {
                            // T266 : canBeReplaced (herbe haute, petite plante) =
                            // la neige tombe et remplace, comme la neige meteo.
                            // T282 (« interdit de poser de la neige sur de la
                            // glace », client 18/10) + T285 (« tout comme l'eau,
                            // la glace ne transitionne pas », client 21/10) :
                            // garde ABSOLU a la pose — support effectif glace OU
                            // eau (a travers les couches SNOW) = jamais de
                            // couche, quelle que soit la branche.
                            int skA = snowSupportBlockKind(chunk, pos, x, surfY + 1, z);
                            if (skA != 0) {
                                if (skA == 1) skipIceSupport++; else skipWaterSupport++;
                            } else if (!canSupportSnowLayer(chunk, pos, x, surfY, z)) {
                                skipObstacle++;
                            } else {
                            if (above.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                                BlockState up2 = readBlock(level, chunk, pos, x, surfY + 2, z);
                                if (up2.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                                    writeSweepBlock(level, sweepLc, pos, x, surfY + 2, z, Blocks.AIR.defaultBlockState(), sweepMask);
                                }
                            }
                            BlockState baseSurf = readBlock(level, chunk, pos, x, surfY, z);
                            if (baseSurf.hasProperty(BlockStateProperties.SNOWY) && !baseSurf.getValue(BlockStateProperties.SNOWY)) {
                                writeSweepBlock(level, sweepLc, pos, x, surfY, z,
                                        baseSurf.setValue(BlockStateProperties.SNOWY, true), sweepMask);
                            }
                            writeSweepBlock(level, sweepLc, pos, x, surfY + 1, z,
                                    Blocks.SNOW.defaultBlockState().setValue(
                                            net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k), sweepMask);
                            placed++;                            if (!innerCol) framePlaced++;
                            if (k == 1) k1++; else if (k == 2) k2++; else k3++;
                            }
                        } else if (above.is(Blocks.SNOW)
                                && above.getValue(net.minecraft.world.level.block.SnowLayerBlock.LAYERS) < k) {
                            int skR = snowSupportBlockKind(chunk, pos, x, surfY + 1, z);
                            if (skR != 0) {
                                if (skR == 1) skipIceSupport++; else skipWaterSupport++;
                            } else if (!canSupportSnowLayer(chunk, pos, x, surfY, z)) {
                                writeSweepBlock(level, sweepLc, pos, x, surfY + 1, z, Blocks.AIR.defaultBlockState(), sweepMask);
                            } else {
                            BlockState baseSurf = readBlock(level, chunk, pos, x, surfY, z);
                            if (baseSurf.hasProperty(BlockStateProperties.SNOWY) && !baseSurf.getValue(BlockStateProperties.SNOWY)) {
                                writeSweepBlock(level, sweepLc, pos, x, surfY, z,
                                        baseSurf.setValue(BlockStateProperties.SNOWY, true), sweepMask);
                            }
                            writeSweepBlock(level, sweepLc, pos, x, surfY + 1, z,
                                    above.setValue(net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k), sweepMask);
                            raised++;                            if (!innerCol) framePlaced++;
                            if (k == 1) k1++; else if (k == 2) k2++; else k3++;
                            }
                        } else if (above.is(Blocks.SNOW)) {
                            alreadyDeep++;
                        } else {
                            int capY = -1;
                            for (int y = surfY + 2; y <= sky + 40; y++) {
                                pos.set(x, y, z);
                                BlockState up = readBlock(level, chunk, pos, x, y, z);
                                if (up.isAir() || (up.canBeReplaced()
                                        && !(up.getBlock() instanceof net.minecraft.world.level.block.CropBlock))) {
                                    // T304 : ne JAMAIS poser SNOW au-dessus d'une fleur/buisson/cloture/air !
                                    if (canSupportSnowLayer(chunk, pos, x, y - 1, z)) {
                                        capY = y;
                                    }
                                    break;
                                }
                            }
                            if (capY >= 0) {
                                int skC = snowSupportBlockKind(chunk, pos, x, capY, z);
                                if (skC != 0) {
                                    skipObstacle++;
                                    if (skC == 1) skipIceSupport++; else skipWaterSupport++;
                                } else {
                                    BlockState capPrev = readBlock(level, chunk, pos, x, capY, z);
                                    if (capPrev.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                                        BlockState up2 = readBlock(level, chunk, pos, x, capY + 1, z);
                                        if (up2.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                                            writeSweepBlock(level, sweepLc, pos, x, capY + 1, z, Blocks.AIR.defaultBlockState(), sweepMask);
                                        }
                                    }
                                    BlockState capBase = readBlock(level, chunk, pos, x, capY - 1, z);
                                    if (capBase.hasProperty(BlockStateProperties.SNOWY) && !capBase.getValue(BlockStateProperties.SNOWY)) {
                                        writeSweepBlock(level, sweepLc, pos, x, capY - 1, z,
                                                capBase.setValue(BlockStateProperties.SNOWY, true), sweepMask);
                                    }
                                    writeSweepBlock(level, sweepLc, pos, x, capY, z,
                                            Blocks.SNOW.defaultBlockState().setValue(
                                                    net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k), sweepMask);
                                    capped++;                                    if (!innerCol) framePlaced++;
                                    if (k == 1) k1++; else if (k == 2) k2++; else k3++;
                                }
                            } else {
                                // Si above est une fleur/plante sur un grass_block snowy=true sans neige, oter le gris !
                                BlockState baseSurf = readBlock(level, chunk, pos, x, surfY, z);
                                if (baseSurf.hasProperty(BlockStateProperties.SNOWY) && baseSurf.getValue(BlockStateProperties.SNOWY)) {
                                    writeSweepBlock(level, sweepLc, pos, x, surfY, z,
                                            baseSurf.setValue(BlockStateProperties.SNOWY, false), sweepMask);
                                }
                                skipObstacle++;
                            }
                        }
                        if (!firstWasSnowy) {
                            for (int y = surfY - 1; y >= sky - 48; y--) {
                                if (y < motionY) break;   // T277 : sous la toiture = dedans, stop
                                pos.set(x, y, z);
                                BlockState s2 = readBlock(level, chunk, pos, x, y, z);
                                if (s2.isAir() || s2.canBeReplaced()
                                        || s2.is(Blocks.POWDER_SNOW) || s2.is(Blocks.SNOW)) {
                                    continue;   // poches d'air / neige fine : on continue
                                }
                                if (s2.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock) {
                                    pos.set(x, y + 1, z);
                                    BlockState a2 = readBlock(level, chunk, pos, x, y + 1, z);
                                    if (a2.isAir() || (a2.canBeReplaced()
                                            && !(a2.getBlock() instanceof net.minecraft.world.level.block.CropBlock))) {
                                        if (!s2.getValue(BlockStateProperties.SNOWY)) {
                                            writeSweepBlock(level, sweepLc, pos, x, y, z,
                                                    s2.setValue(BlockStateProperties.SNOWY, true), sweepMask);
                                        }
                                        writeSweepBlock(level, sweepLc, pos, x, y + 1, z,
                                                Blocks.SNOW.defaultBlockState().setValue(
                                                        net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k), sweepMask);
                                        placed++; inner++;                                        if (!innerCol) framePlaced++;
                                    } else if (a2.is(Blocks.SNOW)
                                            && a2.getValue(net.minecraft.world.level.block.SnowLayerBlock.LAYERS) < k) {
                                        if (!s2.getValue(BlockStateProperties.SNOWY)) {
                                            writeSweepBlock(level, sweepLc, pos, x, y, z,
                                                    s2.setValue(BlockStateProperties.SNOWY, true), sweepMask);
                                        }
                                        writeSweepBlock(level, sweepLc, pos, x, y + 1, z,
                                                a2.setValue(net.minecraft.world.level.block.SnowLayerBlock.LAYERS, k), sweepMask);
                                        raised++; inner++;                                        if (!innerCol) framePlaced++;
                                    }
                                }
                                break;   // 1er corps sous le 1er corps : traite ou non, on s'arrete
                            }
                        }
                        int yC = motionY - 1;
                        final boolean nearStructRoof = x >= structMin.getX() - 4 && x <= structMax.getX() + 4
                                && z >= structMin.getZ() - 4 && z <= structMax.getZ() + 4;
                        final int yCFloor = Math.max(level.getMinBuildHeight(),
                                motionY - (nearStructRoof ? 49 : 8));
                        while (yC >= yCFloor) {
                            LevelChunkSection secC = sectionAt(chunk, yC);
                            if (secC != null && (secC.hasOnlyAir() || !secC.maybeHas(HAS_SNOW_OR_SNOWY_DIRT))) {
                                yC = (yC & ~15) - 1;
                                continue;
                            }
                            pos.set(x, yC, z);
                            BlockState s3 = readBlock(level, chunk, pos, x, yC, z);
                            if (s3.is(Blocks.SNOW)) {
                                writeSweepBlock(level, sweepLc, pos, x, yC, z,
                                        Blocks.AIR.defaultBlockState(), sweepMask);
                                strippedInner++;
                                yC--;
                                continue;
                            }
                            if (s3.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock
                                    && s3.getValue(BlockStateProperties.SNOWY)) {
                                writeSweepBlock(level, sweepLc, pos, x, yC, z,
                                        s3.setValue(BlockStateProperties.SNOWY, false), sweepMask);
                                unflaggedInner++;
                            }
                            yC--;
                        }
                    }
                }
                if (sweepLc != null && sweepMask[0] != 0L) {
                    flushChunkSections(level, sweepLc, sweepMask[0]);
                }
            }
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T285 sweep-neige natif+spray (union lissages+keeper, garde EAU+GLACE) : "
                        + "{} chunks (skippes hors keeper : {}), "
                        + "{} colonnes scannees, {} corps de surface trouves (dont {} via probe), "
                        + "{} colonnes fondues hors neige native (spray T254) dont {} snowy nus repeints vert "
                        + "(cadre+8 : {} fondues, {} repeintes, {} posees), "
                        + "-> {} posees "
                        + "+ {} relevees + {} sur-obstacle (arbres/structure) + {} sol-interieur (T269), "
                        + "{} couches dedans retirees pleine colonne (T277) + {} snowy dedans effaces, "
                        + "{} deja-epais, "
                        + "{} skips-obstacle (trop haut), {} poses REFUSEES support glace + {} REFUSEES support eau "
                        + "(garde T285 : l'eau comme la glace ne transitionnent JAMAIS), "
                        + "{} colonnes eau/glace : {} couches PURGEES dessus (stock herite + neige gelee vanilla), "
                        + "{} colonnes vides (rien de plein jusqu'a -48), "
                        + "(taux 1/2/3 poses = {}/{}/{}), en {} ms",
                chunkCount, skippedChunks, scanned, snowySeen, probed, melted, unsnowed,
                frameMelted, frameUnsnowed, framePlaced,
                placed, raised, capped, inner, strippedInner, unflaggedInner,
                alreadyDeep, skipObstacle, skipIceSupport, skipWaterSupport,
                waterIce, purgedWaterIce, skippedNoSurf, k1, k2, k3,
                System.currentTimeMillis() - tic);
    }

    private static void writeSweepBlock(ServerLevel level,
                                        net.minecraft.world.level.chunk.LevelChunk lc,
                                        BlockPos.MutableBlockPos pos,
                                        int x, int y, int z,
                                        BlockState state,
                                        long[] mask) {
        if (lc != null) {
            setPaletteBlockInChunk(level, lc, x, y, z, state, mask);
        } else {
            level.setBlock(pos.set(x, y, z), state, FAST_FLAG);
        }
    }

    /** T283 (retour client 20/10, capture du run T282 : dans la zone
     *  structure on trouve encore des grass_block snowy=true SANS couche de
     *  neige, « generalement en y+3 structure » = rebords d'herbe ouverts au
     *  ciel que le sweep n'a pas recouverts) : PASSE FINALE d'audit, tournee
     *  APRES forceSnowLayerSweep, sur la MEME fenetre union (+ coussin). Pour
     *  chaque colonne OUVERTE AU CIEL (descente depuis
     *  MOTION_BLOCKING_NO_LEAVES : air, herbes et neige fine traverses, le
     *  premier corps rencontre est le seul audite — un toit, un tronc, un
     *  feuillage ou un decor au-dessus = « pas ciel libre », on n'y touche
     *  PAS, la regle T277 « zero neige dedans » reste inviolable), si ce corps
     *  est un SnowyDirtBlock snowy=true au dessus libre (air ou bloc
     *  remplacable non-SNOW, cultures preservees) : snowCoverHere decide =
     *  pose d'UNE couche de neige ; snowCoverHere refuse = le flag snowy
     *  repasse en herbe normale (plus jamais de gris nu). Garde T282 intact :
     *  support effectif = glace => pose refusee, bloc conserve tel quel.
     *  Deterministe : repasser le scan ne change plus rien. */
    private static void finalSnowyLayerAudit(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        long tic = System.currentTimeMillis();
        int r2 = terrainRing() + NATURALIZE_EXTRA_RING + 2 + 8;
        int xMin2 = structMin.getX() - r2, xMax2 = structMax.getX() + r2;
        int zMin2 = structMin.getZ() - r2, zMax2 = structMax.getZ() + r2;
        if (SMOOTH_WIN_SET) {
            xMin2 = Math.min(xMin2, SMOOTH_WIN_X0 - 8);
            zMin2 = Math.min(zMin2, SMOOTH_WIN_Z0 - 8);
            xMax2 = Math.max(xMax2, SMOOTH_WIN_X1 + 8);
            zMax2 = Math.max(zMax2, SMOOTH_WIN_Z1 + 8);
        }
        int[] held = deepluckyblock.util.ChunkKeeper.zoneBlockBounds(level);
        if (held != null) {
            xMin2 = Math.min(xMin2, held[0] - 8);
            zMin2 = Math.min(zMin2, held[1] - 8);
            xMax2 = Math.max(xMax2, held[2] + 8);
            zMax2 = Math.max(zMax2, held[3] + 8);
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        long chunkCount = 0, skippedChunks = 0, seenSnowy = 0;
        long fixedPlaced = 0, fixedUnsnow = 0, alreadyLayered = 0, refuseIce = 0, skipObstacle = 0;
        long refuseWater = 0, bareEarthSeen = 0;   // T285 : garde eau + peau terreuse nue
        deepluckyblock.util.TerrainMother mAudit = deepluckyblock.util.TerrainMother.current();
        boolean noSnowSources = (mAudit != null && !mAudit.hasSnowSources());
        for (int cx = xMin2 >> 4; cx <= xMax2 >> 4; cx++) {
            for (int cz = zMin2 >> 4; cz <= zMax2 >> 4; cz++) {
                ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz); // T301-B
                if (chunk == null) { skippedChunks++; continue; }
                chunkCount++;
                if (noSnowSources && deepluckyblock.util.ChunkKeeper.coversChunk(level, cx, cz)
                        && !chunkHasAnySectionWith(chunk, HAS_SNOW_OR_SNOWY_DIRT)) {
                    continue;
                }
                for (int lx = 0; lx < 16; lx++) {
                    int x = (cx << 4) + lx;
                    if (x < xMin2 || x > xMax2) continue;
                    for (int lz = 0; lz < 16; lz++) {
                        int z = (cz << 4) + lz;
                        if (z < zMin2 || z > zMax2) continue;
                        int hy = chunk.getHeight(
                                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, lx, lz);
                        int lo = Math.max(level.getMinBuildHeight(), hy - 64);
                        for (int y = hy + 1; y >= lo; y--) {
                            pos.set(x, y, z);
                            BlockState s = chunk.getBlockState(pos);
                            if (s.isAir() || s.canBeReplaced() || s.is(Blocks.POWDER_SNOW)) continue;
                            if (s.is(Blocks.SNOW)) { alreadyLayered++; break; }      // couche plein-ciel deja presente
                            if (!(s.getBlock() instanceof net.minecraft.world.level.block.SnowyDirtBlock)
                                    || !s.getValue(BlockStateProperties.SNOWY)) {
                                // T285 (retour client run T284 21/10, screen
                                // 23.08.43 : bande d'herbe/dirt NUE grise
                                // collee a la structure en pleine zone neige
                                // native — « neige grass grise sans sa couche »
                                // — jamais recouverte : remodelage glacis
                                // tardif, grass repeint APRES le sweep par
                                // verifyGrass, chunk saute... ce corps-la
                                // n'etant pas snowy=true, l'audit T283 le
                                // sautait silencieusement) : la couche decidee
                                // par snowCoverHere se pose AUSSI sur la peau
                                // terreuse saine (grass/dirt/podzol/mycelium)
                                // ouverte au ciel, garde eau/glace compris —
                                // exactement ce que le sweep aurait fait s'il
                                // avait vu la colonne en l'etat final.
                                if (isBareEarthSkin(s)
                                        && snowCoverHere(level, level.getSeed(), x, z)) {
                                    bareEarthSeen++;
                                    BlockState above2 = chunk.getBlockState(pos.set(x, y + 1, z));
                                    if (above2.isAir() || (above2.canBeReplaced()
                                            && !(above2.getBlock() instanceof net.minecraft.world.level.block.CropBlock))) {
                                        int skB = snowSupportBlockKind(chunk, pos, x, y + 1, z);
                                        if (skB == 1) { refuseIce++; break; }
                                        if (skB == 2) { refuseWater++; break; }
                                        level.setBlock(pos.set(x, y + 1, z),
                                                Blocks.SNOW.defaultBlockState().setValue(
                                                        net.minecraft.world.level.block.SnowLayerBlock.LAYERS, 1), FAST_FLAG);
                                        fixedPlaced++;
                                    } else {
                                        skipObstacle++;
                                    }
                                }
                                break;  // couvert/dedans/decor : T277, stop
                            }
                            seenSnowy++;
                            BlockState above = readBlock(level, chunk, pos, x, y + 1, z);
                            if (above.is(Blocks.SNOW)) { alreadyLayered++; break; }
                            if (!above.isAir() && !(above.canBeReplaced()
                                    && !(above.getBlock() instanceof net.minecraft.world.level.block.CropBlock))) {
                                skipObstacle++;   // dalle/mobilier/torche... : meme regle que le sweep, on laisse
                                break;
                            }
                            if (!snowCoverHere(level, level.getSeed(), x, z)) {
                                level.setBlock(pos.set(x, y, z),
                                        s.setValue(BlockStateProperties.SNOWY, false), FAST_FLAG);
                                fixedUnsnow++;
                                break;
                            }
                            int skF = snowSupportBlockKind(chunk, pos, x, y + 1, z);
                            if (skF == 1) { refuseIce++; break; }        // T282 : jamais sur glace
                            if (skF == 2) { refuseWater++; break; }      // T285 : jamais dans l'eau non plus
                            level.setBlock(pos.set(x, y + 1, z),
                                    Blocks.SNOW.defaultBlockState().setValue(
                                            net.minecraft.world.level.block.SnowLayerBlock.LAYERS, 1), FAST_FLAG);
                            fixedPlaced++;
                            break;
                        }
                    }
                }
            }
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T285 audit final snowy nu + peau terreuse (fenetre union identique au sweep, ciel libre seulement) : "
                        + "{} chunks (skippes hors keeper : {}), {} snowy herbeux ciel-libre inspectes "
                        + "+ {} corps terreux nus zones-neige (T285 : herbe/dirt grise sans couche) "
                        + "-> {} couches posees, {} repeints vert (pas de neige native) ; "
                        + "{} deja couverts, {} poses REFUSEES support glace + {} REFUSEES support eau "
                        + "(garde T285 EAU+GLACE), {} sur-obstacle laisses, en {} ms",
                chunkCount, skippedChunks, seenSnowy, bareEarthSeen, fixedPlaced, fixedUnsnow,
                alreadyLayered, refuseIce, refuseWater, skipObstacle, System.currentTimeMillis() - tic);
    }

    /** Chaine historique complete (terrain PUIS finitions) : appelee par l'appelant
     *  historique (lac de crimson). Les deux pipelines principaux utilisent
     *  desormais {@link #decorateTerrainOnly} puis {@link #decorateFinish}. */
    public static void decorate(ServerLevel level, BlockPos min, BlockPos max) {
        decorateChain(level, min, max, false, null);
    }

    private static void decorateChain(ServerLevel level, BlockPos min, BlockPos max,
                                      boolean terrainPhase, Runnable afterTerrain) {
        // T6 : meme verrou que prepZone (voir le commentaire la-bas).
        final String chainKey = chainTag(min, max);
        if (!deepluckyblock.util.TerrainChain.acquire(chainKey)) {
            deepluckyblock.util.DebugLog.structure(
                    "decorate : chaine terrain occupee par {} -- reporte de {} ticks",
                    deepluckyblock.util.TerrainChain.owner(), CHAIN_WAIT_TICKS);
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + CHAIN_WAIT_TICKS,
                    () -> decorateChain(level, min, max, terrainPhase, afterTerrain));
            return;
        }
        // T159 : prepZone vient déjà d'effectuer, dans cet ordre, photographie,
        // clear, eau, smooth joint, naturalisation du sol et cleanup. Rejouer ici
        // tout le terrain ajoutait 7+ secondes (sweep 5,4 s, eau, berges,
        // sealWaterLeaks) avant le paste et contredisait le pipeline à passage
        // unique. En phase terrain, le paste est donc réellement l'étape suivante.
        if (terrainPhase) {
            deepluckyblock.util.TerrainChain.release(chainKey);
            step("decorate TERRAIN T159 : passes redondantes supprimées, paste immédiat");
            if (afterTerrain != null) afterTerrain.run();
            return;
        }

        // ================================================================
        // T291 (A) : PRE-TIR DE CHAUFFE de la zone complete de travail.
        // Mesure de la campagne serveur T290 (10/10 runs, depot
        // ci/results-t290-server) : le goulot d'attente n'est PAS dans les
        // passes de terrain elles-memes (toutes < 0,2 s) mais dans les
        // attentes de generation de chunks du pourtour, serrees entre les
        // passes -- jusqu'a 13 min de silence total en fin de chaine sur un
        // serveur charge (2 CPU). Seule l'emprise structure etait pre-
        // chauffee (T242) ; or les passes qui suivent (habillage, replant,
        // nettoyage, sweeps et audits neige) scannent l'emprise ELARGIE de
        // terrainRing() + NATURALIZE_EXTRA_RING (+ marge d'audit).
        // On demande ici, en tache de fond et SANS attendre, tous les chunks
        // de cette zone de travail complete : la generation chevauche les
        // premieres passes au lieu d'etre appelee a la demande entre elles.
        // Aucun changement fonctionnel : les passes savent deja sauter un
        // chunk absent ; elles le trouvent en general deja present.
        // ================================================================
        try {
            // T302-F (correctif T291) : l'ancien +32 lancait SafeSurface.requestZone sur 168 chunks (+88 chunks hors keeper
            // non annulables !), saturant les 2 workers pendant 8-12 s et provoquant un gel [DLB-LAGPROBE] de 5 s.
            // On maintient uniquement la boite ChunkKeeper (terrainRing + NATURALIZE_EXTRA_RING = 80 chunks) et on
            // photographie tout chunk externe arrive en parallele pendant smooth/PasteJob.
            deepluckyblock.util.ChunkKeeper.keep(level);
            int warm = terrainRing() + NATURALIZE_EXTRA_RING;
            int cx0 = (min.getX() - warm) >> 4, cx1 = (max.getX() + warm) >> 4;
            int cz0 = (min.getZ() - warm) >> 4, cz1 = (max.getZ() + warm) >> 4;
            int topYDec = Math.min(max.getY() + 10, level.getMaxBuildHeight() - 1);
            for (int cx = cx0; cx <= cx1; cx++)
                for (int cz = cz0; cz <= cz1; cz++)
                    if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz))
                        streamLoadedChunk(level, cx, cz, topYDec);
        } catch (Throwable ignored) {
        }
        // T291 (B) : pouls de phase -- plus jamais de silence dans le journal.
        pulseStart(level, "decorate");

        // T23 : les vegetaux rendus flottants par le remodelage sont retires
        // AVANT le reste du decor (consigne « des cocoa qui volent »).
        SWEPT.set(0);
        SWEEP_ANCHORED.clear();
        CLUSTER_TIMEOUTS.set(0);
        sweepFloatingDecor(level, min, max, 8, () -> {
        deepluckyblock.util.DebugLog.structure(
                "balayage des vegetaux flottants : {} bloc(s) de nature retire(s) "
                        + "(cacao, vignes, bamboos, feuilles sans support)", SWEPT.get());

        // ===================================================================
        // ORDRE POST-PASTE IMPOSE PAR L'UTILISATEUR
        //   14 cleanupZone
        //   15 eau (clearWaterPockets + guardWaterEdges + fixWaterNearStructure)
        //   -- re-analyse du terrain vu de haut : failles / marches
        //   5+6 double smooth (emprise de la structure PROTEGEE)
        //   12 (deja fait : la structure est posee)
        //   -- boucle anti-fuite d'eau jusqu'a etancheite
        //   5+6 smooth cible sur la zone lac, hors structure
        //   15 eau a nouveau
        //   16 decors (9-16, dont 3-7 naturels)
        //   17 arbres   18 naturalisation   19 cleanup final
        // ===================================================================

        // L'emprise du batiment ne doit JAMAIS etre lissee : le smooth raisonne
        // en heightmap et raboterait la structure. Protection active pour tous
        // les smooths de cette phase.
        // T6/T9 / T303-PERF : conserver la totalite du halo terrainRing() + NATURALIZE_EXTRA_RING
        // (et non reduire a terrainRing() seul, ce qui desepinglait la couronne externe sur Citadel).
        int keepMargin = terrainRing() + NATURALIZE_EXTRA_RING;
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(min.getX() - keepMargin, min.getY(), min.getZ() - keepMargin),
                new BlockPos(max.getX() + keepMargin, max.getY(), max.getZ() + keepMargin));

        // T39 : en phase TERRAIN (avant la pose) rien n'est protege -- la structure
        // n'existe pas encore et le sol doit etre lisse PARTOUT (c'est ce qui
        // supprime la couture « terrain colle a la structure »). En phase
        // post-pose (appel historique complet), l'emprise reste intouchable.
        // An explicitly cleared footprint must not grow a mountain again before paste.
        if (terrainPhase && (CLEARANCE_PLAN == null || !CLEARANCE_PLAN.matches(level, min, max)))
            clearFootprintProtection();
        else protectFootprint(min, max);

        // FIX (meme cause que prepZone : passes synchrones sans log = freeze
        // invisible). Chaque groupe est desormais enchaine sur la fin reelle de
        // la passe precedente, et chaque etape s'annonce dans le log.
        // ORDRE ET OPERATIONS INCHANGES.
        cleanupZone(level, min, max, () ->                  // 14
        clearWaterPockets(level, min, max, () ->            // 15
        guardWaterEdges(level, min, max, () ->
        runWithoutRedundantFixWater(() -> {

        deepluckyblock.util.DebugLog.structure(
                "decorate 1/5 : cleanup + eau (14/15) termines");

        // Re-analyse vue de haut : comble les failles laissees par le carve et
        // adoucit toute marche de plus de 2 blocs (« pas de tas qui perdent
        // d'un coup 3 blocs »).
        deepluckyblock.util.DebugLog.structure("decorate 2/5 : fillGapsAndSteps debut");
        startGapStepPass(level, min, max, 2, () -> {
        deepluckyblock.util.DebugLog.structure("decorate 2/5 : fillGapsAndSteps termine");

        postPasteSmooth(level, min, max, 7, 50, () ->       // 5
            postPasteSmooth(level, min, max, 15, 12, () -> { // 6

                deepluckyblock.util.DebugLog.structure("decorate 3/5 : double smooth termine");

                // Boucle anti-fuite : endigue, vidange, refixe, recommence
                // jusqu'a ce que plus rien ne coule (8 iterations max).
                deepluckyblock.util.DebugLog.structure("decorate 3/5 : sealWaterLeaks debut");
                startSealLeaksPass(level, min, max, 8, () -> {
                deepluckyblock.util.DebugLog.structure("decorate 3/5 : sealWaterLeaks termine");

                // Smooth cible sur la zone d'eau, structure toujours protegee.
                postPasteSmooth(level, min, max, 7, 50, () ->
                    postPasteSmooth(level, min, max, 15, 12, () -> {

                        deepluckyblock.util.DebugLog.structure("decorate 4/5 : smooth cible eau termine");

                        clearWaterPockets(level, min, max, () ->     // 15 (rappel)
                        guardWaterEdges(level, min, max, () ->
                        runWithoutRedundantFixWater(() -> {

                        // T33 : PASSE FINALE -- la toute derniere operation sur le
                        // terrain, sur le SOL uniquement, une fois l'eau et les
                        // berges faites (consigne en jeu : « le smooth global n'a
                        // pas ete fait en dernier sur le terrain sol uniquement »).
                        // ============================================================
                        // T39 : LA PASSE FINALE EST ATTENDUE, PUIS LE TERRAIN EST FIGE
                        // ============================================================
                        // Avant T39, cette passe etait lancee sans rappel de fin : les
                        // decors et les arbres se posaient PENDANT qu'elle rabotait
                        // encore le sol -- d'ou des mini-structures flottant de 1-2
                        // blocs (FINAL_MAX_DELTA = 2 !). Elle est desormais attendue.
                        // T134 : le balayage vertical complet est redondant avec
                        // clearSurfaceDecor (zone entiere) puis sweepFloatingDecor
                        // (emprise + halo), tous deux deja termines depuis la derniere
                        // operation susceptible de laisser l'ancien decor en l'air.
                        // T133 a relu 18 544 colonnes pendant 6,5 s pour seulement
                        // quatre blocs. Ne pas relire une troisieme fois la zone.
                        deepluckyblock.util.DebugLog.structure(
                                "balayage etendu fusionne avec clearSurfaceDecor + balayage emprise (T134)");
                        // T40 : HOLE FILLER -- tunnels, failles et cavites
                        // rebouches AVANT la passe finale (donc avant la structure).
                        sealUndergroundGaps(level, min, max, () ->
                        finalGroundPass(level, min, max, 6, () -> {
                        if (terrainPhase) {
                            // Derniere operation sur le terrain : /fixwater + /fixlava
                            // (T38), puis la main passe au paste de la structure.
                            fixLiquidsPass(level, min, max, () -> {
                                // T44 : la chaine terrain est RENDUE avant le paste (le
                                // ChunkKeeper reste actif : la pose le renouvelle a chaque
                                // tick). Sans cette liberation, la phase post-pose
                                // (decorateFinish, en fin de carve) se reportait
                                // indefiniment : « chaine terrain occupee par ... ».
                                Runnable terrainReady = () -> {
                                    deepluckyblock.util.TerrainChain.release(chainKey);
                                    step("decorate TERRAIN TERMINE : terrain fige, la structure peut etre posee (T39)");
                                    if (afterTerrain != null) afterTerrain.run();
                                };
                                if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, min, max))
                                    clearFootprint(level, min, max, level.getMaxBuildHeight() - 1, terrainReady);
                                else terrainReady.run();
                            });
                            return;
                        }

                        // ============================================================
                        // BRANCHE POST-POSE (appel historique complet) : finitions
                        // uniquement, plus aucun smooth ni passe de terrain.
                        // ============================================================
                        protectFootprint(min, max);

                        StructureScatterDecor.scatter(level, min, max, LAST_STRUCTURE_NAME); // 16
                        deepluckyblock.util.DebugLog.structure("decorate 5/5 : decors (scatter) poses");

                            // FIX (rapporte en jeu : « la surface du trou est de
                            // pierre etc, je ne vois plus du tout la partie re
                            // naturalisation, pas de grass block au sol, pas de
                            // plantes... sauf aux chunks colles a la structure »).
                            //
                            // CAUSE : naturalize() ne pose de la vegetation QUE
                            // sur une colonne dont la surface est deja un
                            // GRASS_BLOCK. Or les smooths post-paste
                            // reconstruisent le terrain en STONE/DIRT : sur
                            // toute la couronne remodelee la surface n'etait
                            // plus de l'herbe, donc naturalize la sautait
                            // entierement. Seuls les abords immediats, non
                            // reconstruits, gardaient leur herbe -- exactement
                            // les « chunks colles a la structure » decrits.
                            //
                            // verifyGrassSurface() ne tournait que dans
                            // prepZone, AVANT le paste. On le rejoue ici, juste
                            // avant de semer : la surface redevient herbeuse sur
                            // toute la zone, et la naturalisation peut operer
                            // partout.
                            // T-HABILL.8 : dressAndPlant + repose des sauvees
                            // REMPLACENT le couple verifyGrassSurface/naturalize quand le
                            // drapeau est leve (chemins historiques conserves sinon, D9).
                            // T92 (B13) : le dress passe AVANT le replant (sol
                            // grass/dirt requis par les arbres vanilla ; le raz
                            // exclusif du footprint expose la stone).
                            // T98 : PRE-POSE ici (terrainPhase / chaine deco) --
                            // l'exemption colonne decouverte reste permise car les
                            // colonnes sont encore du terrain naturel rase.
                            dressOrLegacy(level, min, max, false, () -> {
                        replantTrees(level, LAST_TREES, min, max, () -> {                    // 17
                                cleanupZone(level, min, max, () -> {                         // 19
                                    // === T13 : DEGEL DE L'EAU (guide, section 27, etape 11) ===
                                    // Le relief est definitif : l'eau gelee est restituee
                                    // maintenant, dans la bonne configuration (source la ou
                                    // c'etait une source, deplacement au nouveau sol la ou le
                                    // smooth a creuse). La fenetre DLB-CLAMP est encore
                                    // OUVERTE, donc les ticks de fluide restent neutralises
                                    // pendant la remise en place : aucune cascade possible.
                                    // L'emprise de la structure est exclue : l'eau du NBT
                                    // (fontaines, blocs waterlogged) n'est jamais ecrasee.
                                    // T23 : plus de degel non plus (l'eau n'a jamais ete
                                    // retiree) -- on passe directement a la mesure finale
                                    // puis a la porte de stabilisation.
                                    {
                                    // T291 : borne de fin mesurable -- la campagne T290 a montre que le
                                    // silence s'ouvrait quelque part APRES le dernier log utile ; on
                                    // rend ici le triptyque de fin explicite (mesure/sweep/audit puis
                                    // porte de stabilisation) pour que le journal dise toujours ou l'on
                                    // en est.
                                    step("decorate 12/13 : finitions terminees -- mesure finale, sweep et audit neige");
                                    // === T16 : PORTE DE STABILISATION (guide, sections 30/31/45) ===
                                    // Mesure en jeu du 20/09 (observatoire @400, monde neuf) :
                                    // « decorate TERMINE » n'a JAMAIS pu s'ecrire -- le serveur est
                                    // mort AVANT, sur un tick de 60,27 s, apres une phase pourtant
                                    // journalisee comme finie. On ne rend donc plus la zone au chunk
                                    // system des la derniere passe : on attend que le monde soit
                                    // REELLEMENT retombe (aucune entite de chute en vol, moteur de
                                    // lumiere au repos) avant de declarer la structure terminee.
                                    // T21 : MESURE FINALE honnete -- de combien le
                                    // terrain livre s'ecarte-t-il du terrain NATUREL
                                    // (hors emprise de la structure et hors plans
                                    // d'eau) ? C'est la reponse chiffree a « le
                                    // paysage est-il detruit ? ».
                                    logTerrainDelta(level, min, max);
                                    // T263 : idem decorateFinish -- le sweep
                                    // neige final pendant la fenetre tenue,
                                    // avant la porte de stabilisation (la
                                    // lumiere se stabilisera dedans).
                                    forceSnowLayerSweep(level, min, max);
                                    // T283 : meme audit final ciel-libre
                                    // apres le sweep (snowy nus ouverts au
                                    // ciel dans la zone structure, retour
                                    // client 20/10) -- gardes T277/T282.
                                    finalSnowyLayerAudit(level, min, max);
                                    replaceCentralSnowyGrassWithSnowBlocks(level, min, max);
                                    broadcastModifiedChunks(level);
                                    step("decorate 13/13 : porte de stabilisation (relachement des chunks au retour au calme)");
                                    deepluckyblock.util.DebugLog.setPhase("stabilisation puis relachement des chunks");
                                    deepluckyblock.util.SettleGate.wait(level, min, max, () -> {
                                    // Fin de chaine : le terrain est definitif et la
                                    // zone peut etre rendue au chunk system.
                                    pulseStop();   // T291 : le pouls s'eteint avec la chaine
                                    deepluckyblock.util.TerrainChain.release(chainKey);
                                    deepluckyblock.util.ChunkKeeper.release(level);
                                    clearFootprintProtection();
                                    CLEARANCE_PLAN = null;
                                    resetNaturalReference();
                                    TERRAIN_RING_SCALE_PERCENT = 100;
                                    deepluckyblock.util.TerrainMother.end();   // T289
                                    step("decorate TERMINE (failles, smooths, fuites, decors, arbres, naturalisation)");
                                    });
                                    }   // T23 : fin du bloc "eau intacte" (ex-fin du degel)
                                });
                            });
                        });
                        }));
                        })));
                    }));
            });   // fin de la continuation sealWaterLeaks
            }));
        });       // fin de la continuation fillGapsAndSteps
        }))));
        });   // T23 : fin du balayage des vegetaux flottants
    }

    /**
     * Nom de la structure en cours, memorise pour que decorate() puisse choisir
     * le theme du decor sans changer sa signature (appelee depuis plusieurs
     * procedures).
     */
    private static String LAST_STRUCTURE_NAME = null;

    public static void setStructureName(String name) { LAST_STRUCTURE_NAME = name; }


    /** Cleanup final sur la zone GIGA : retire la lave, fixe l'eau courante en
     *  source (fixwater), supprime les feuilles/bois volants laisses par le smooth. */
    public static void cleanupZone(ServerLevel level, BlockPos min, BlockPos max) {
        cleanupZone(level, min, max, null);
    }

    private static void cleanupZone(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        final int[] counters = {0, 0};   // [0] = removed (lave/feuilles volantes), [1] = eau fixee
        // T120 : 419 tranches mesurees ; lot double, resultat identique.
        startColumnPass(level, "cleanupZone", columnsOf(min, max, terrainRing()), 192, col -> {
            cleanupColumn(level, col[0], col[1], counters);
        }, () -> {
            if (counters[0] > 0 || counters[1] > 0)
                deepluckyblock.util.DebugLog.structure(
                        "cleanupZone : {} blocs retires (lave/feuilles volantes), {} eau fixee",
                        counters[0], counters[1]);
            if (onDone != null) onDone.run();
        });
    }

    /** Une colonne de cleanupZone (met a jour counters[removed, waterFixed]). */
    private static void cleanupColumn(ServerLevel level, int x, int z, int[] counters) {
        if (isProtected(x, z) || StructureScatterDecor.isInsideDecor(x, z, 1)) return;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int minB = level.getMinBuildHeight();
        int surfY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
        int top = Math.min(surfY + 25, level.getMaxBuildHeight() - 1);
        int bot = Math.max(surfY - 25, minB);
        it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap dirtyMasks = null;
        for (int y = top; y >= bot; y--) {
            BlockState s = level.getBlockState(mut.set(x, y, z));
            if (s.isAir()) continue;
            if (s.is(Blocks.LAVA)) { level.setBlock(mut, Blocks.AIR.defaultBlockState(), FAST_FLAG); counters[0]++; continue; }
            if (s.is(Blocks.WATER)) {
                int lvl = s.getOptionalValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.LEVEL).orElse(0);
                if (lvl > 0) { level.setBlock(mut, Blocks.WATER.defaultBlockState(), FAST_FLAG); counters[1]++; }
                continue;
            }
            // T305 : NE JAMAIS juger les feuilles/buches d'un arbre par le vide en dessous (isFloatingFoliage) !
            // Un arbre normal a du vide sous son houppier mais est relie globalement a son tronc/sol ou a une structure.
            if (isTreeClusterBlock(s)) {
                long pk = BlockPos.asLong(x, y, z);
                if (!SWEEP_ANCHORED.contains(pk)) {
                    if (dirtyMasks == null) dirtyMasks = new it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap(4);
                    if (isFloatingClusterFast(level, x, y, z, s, false, dirtyMasks)) {
                        counters[0]++;
                    }
                }
                continue;
            }
            if (isDecoration(s) && !isLooseSurface(s) && isFloatingFoliage(level, mut, x, y, z)) {
                level.setBlock(mut.set(x, y, z), Blocks.AIR.defaultBlockState(), FAST_FLAG); counters[0]++;
            }
        }
        if (dirtyMasks != null && !dirtyMasks.isEmpty()) {
            var it = dirtyMasks.long2LongEntrySet().fastIterator();
            while (it.hasNext()) {
                var e = it.next();
                long cKey = e.getLongKey();
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(
                        net.minecraft.world.level.ChunkPos.getX(cKey), net.minecraft.world.level.ChunkPos.getZ(cKey));
                if (lc != null) flushChunkSections(level, lc, e.getLongValue());
            }
        }
    }

    // Sphere PLEINE de grass_block radius DAM_RADIUS, centree avec un decalage en
    // ZIGZAG (cellules de 4 blocs). COMPLETE : remplit l'air ET l'eau dans la sphere
    // (0 poche d'eau = 0 fuite). Au-dessus de la ligne d'eau on ne bouche pas le ciel
    // au-dessus du lac. Posee AVANT le smooth : le smooth IGNORE ces colonnes (DAM_COLS)
    // pour ne PAS ecraser les spheres en cylindres plats.
    private static int placeDamBank(ServerLevel level, int cx, int cy, int cz) {

        // Spheres de barrage placees deux blocs plus haut.
        int centerY = cy + 5;
        int placed = placeFullSphere(level, cx, centerY, cz, DAM_RADIUS);

        // Entre 1 et 6 spheres secondaires de rayon 5, collees a la sphere principale.
        int secondaryCount = 1 + level.getRandom().nextInt(6);
        int[] directions = new int[]{0, 1, 2, 3, 4, 5};
        shuffleDirections(directions, level.getRandom());

        int touchingDistance = DAM_RADIUS + 5;

        for (int i = 0; i < secondaryCount; i++) {
            int direction = directions[i];
            int sx = cx;
            int sz = cz;

            switch (direction) {
                case 0 -> sx += touchingDistance;
                case 1 -> sx -= touchingDistance;
                case 2 -> sz += touchingDistance;
                case 3 -> sz -= touchingDistance;
                case 4 -> {
                    sx += 10;
                    sz += 5;
                }
                case 5 -> {
                    sx -= 10;
                    sz -= 5;
                }
                default -> { }
            }

            placed += placeFullSphere(level, sx, centerY, sz, 5);
        }

        return placed;
    }

    /** Place une sphere pleine voxelisee, comme WorldEdit //br sphere. */
    private static int placeFullSphere(ServerLevel level, int cx, int cy, int cz, int radius) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int radiusSquared = radius * radius;
        int count = 0;
        int minBuild = level.getMinBuildHeight();
        int maxBuild = level.getMaxBuildHeight() - 1;

        for (int dx = -radius; dx <= radius; dx++) {
            for (int dy = -radius; dy <= radius; dy++) {
                for (int dz = -radius; dz <= radius; dz++) {
                    if (dx * dx + dy * dy + dz * dz > radiusSquared) continue;

                    int x = cx + dx;
                    int y = cy + dy;
                    int z = cz + dz;

                    if (y < minBuild || y > maxBuild) continue;

                    pos.set(x, y, z);
                    level.setBlock(pos, Blocks.GRASS_BLOCK.defaultBlockState(), FAST_FLAG);
                    DAM_COLS.add(colKey(x, z));
                    count++;
                }
            }
        }

        return count;
    }

    private static void shuffleDirections(int[] values, RandomSource random) {
        for (int i = values.length - 1; i > 0; i--) {
            int j = random.nextInt(i + 1);
            int temp = values[i];
            values[i] = values[j];
            values[j] = temp;
        }
    }

    // Barrages d'eau : AVANT le smooth. Scanne la zone pour les points de fuite (eau
    // qui touche de l'air) et place des spheres PLEINES de grass_block. Comme c'est
    // avant le smooth, le smooth passe ensuite dessus et arrondit les spheres en
    // berges naturelles (au lieu de domes crus trop spheriques).
    public static void placeWaterDams(ServerLevel level, BlockPos min, BlockPos max) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        BlockPos.MutableBlockPos mut2 = new BlockPos.MutableBlockPos();
        int damRing = terrainRing();
        int x0 = min.getX() - damRing, x1 = max.getX() + damRing;
        int z0 = min.getZ() - damRing, z1 = max.getZ() + damRing;
        int minB = level.getMinBuildHeight();
        int placed = 0;
        DAM_COLS.clear();  // reset des colonnes de barrage (le smooth les ignorera)
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int surfY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
                int top = Math.min(surfY + 25, level.getMaxBuildHeight() - 1);
                int bot = Math.max(surfY - 25, minB);
                for (int y = top; y >= bot; y--) {
                    BlockState waterState = level.getBlockState(mut.set(x, y, z));
                    if (!waterState.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) continue;
                    boolean leak = false;
                    for (int[] dir : new int[][]{{1,0},{-1,0},{0,1},{0,-1}}) {
                        if (level.getBlockState(mut2.set(x + dir[0], y, z + dir[1])).isAir()) { leak = true; break; }
                    }
                    if (leak) placed += placeDamBank(level, x, y, z);
                }
            }
        }
        if (placed > 0) deepluckyblock.util.DebugLog.structure("placeWaterDams (AVANT smooth, zone elargie ring={}) : {} blocs de grass_block places", damRing, placed);
    }

    // Feuilles/bois volants : rien de solide dans les 3 blocs en dessous.
    private static boolean isFloatingFoliage(ServerLevel level, BlockPos.MutableBlockPos m, int x, int y, int z) {
        for (int dy = 1; dy <= 3; dy++) {
            BlockState b = level.getBlockState(m.set(x, y - dy, z));
            if (!b.isAir() && b.blocksMotion()) return false;
        }
        return true;
    }

    // =========================================================================
    // PHASE 1 : SCAN TREES
    // =========================================================================

    // T76 : les anciennes bornes de balayage (rayon 10, hauteur 40, 1200 blocs)
    // ont ete retirees -- le tronc seul suffit, aucun plafond n'est necessaire.

    /**
     * T76 : vrai si ce bloc est du TERRAIN, c'est-a-dire la fin de la recherche
     * d'un tronc dans une colonne.
     *
     * <p>Liste volontairement large (tags vanilla plutot qu'enumeration) : herbe,
     * terre, pierre et leurs variantes, sable, gravier, argile, terracotta,
     * neige pleine, glace. Tout bloc ABSENT de cette liste fait continuer la
     * lecture -- c'est le choix sur : au pire on relit 48 blocs comme avant,
     * jamais on ne manque un arbre.
     */
    private static boolean isGroundStop(BlockState s) {
        return s.is(net.minecraft.tags.BlockTags.DIRT)
                || s.is(net.minecraft.tags.BlockTags.SAND)
                || s.is(net.minecraft.tags.BlockTags.TERRACOTTA)
                || s.is(net.minecraft.tags.BlockTags.BASE_STONE_OVERWORLD)
                || s.is(net.minecraft.tags.BlockTags.STONE_ORE_REPLACEABLES)
                || s.is(net.minecraft.tags.BlockTags.DEEPSLATE_ORE_REPLACEABLES)
                || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY) || s.is(Blocks.SNOW_BLOCK)
                || s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE) || s.is(Blocks.BLUE_ICE)
                || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE)
                || s.is(Blocks.MUD) || s.is(Blocks.PACKED_MUD);
    }

    /**
     * T152 — micro-programme unique d'un chunk. Appelé sur le thread serveur au
     * premier tick exact où getChunkNow devient non-null, pendant que ChunkKeeper
     * demande déjà les suivants. Photographie les arbres puis enlève immédiatement
     * tout l'ancien décor au-dessus du premier vrai sol. L'eau libre est laissée
     * intacte et les blocs moddés de terrain sont acceptés s'ils sont solides et
     * ne sont ni feuilles, ni logs, ni végétaux.
     */

    /**
     * T289 — SCOUT D'UN ENFANT (ordre client mere/enfants). Mesures FIGEES sur
     * le chunk encore sain, juste apres la photographie palette/neige et avant
     * le moindre retrait de decor :
     * <ul>
     *  <li>y de surface min/max/median par un echantillon 4x4 de la heightmap
     *      locale (MOTION_BLOCKING_NO_LEAVES = le vrai sol, jamais les cimes) ;</li>
     *  <li>mur/crevasse interne = etendue > 24 blocs (trop raide : pas une
     *      montagne douce, une cassure — signalee pour la mere) ;</li>
     *  <li>ratio neige VIERGE = snowRateCell (mesure T259 deja primee) ;</li>
     *  <li>eau/glace : colonne marquee nappe (NATURAL_WATER, photo T103) et
     *      croute de glace a la colonne centrale (SafeSurface.columnIcy).</li>
     * </ul>
     * Toutes les questions de la mere se repondent ensuite depuis ces champs,
     * sans relire le monde.
     */
    /**
     * T303 : renseigne le halo externe de 3 chunks autour de la fenetre Mother SANS
     * jamais charger ni generer de chunk : si le chunk est deja en memoire on lit son
     * taux vierge, sinon on interroge le biome bruit (getNoiseBiome) en < 0,05 ms.
     * Evite toute troncature au bord externe du chantier (zero ligne epaisse au rang 15).
     */
    private static void primeMotherHalo(ServerLevel level, deepluckyblock.util.TerrainMother mother,
                                        int gx0, int gz0, int gx1, int gz1) {
        if (mother == null) return;
        final int h = deepluckyblock.util.TerrainMother.HALO_CHUNKS;
        for (int cx = gx0 - h; cx <= gx1 + h; cx++) {
            for (int cz = gz0 - h; cz <= gz1 + h; cz++) {
                if (cx >= gx0 && cx <= gx1 && cz >= gz0 && cz <= gz1) continue;
                int wx = (cx << 4) + 8, wz = (cz << 4) + 8;
                if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) {
                    ChunkAccess haloChunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
                    if (haloChunk == null) continue;
                    // T305 : le potentiel du halo est echantillonne en continu, pas classe neige/sec par chunk.
                    int icyOrWet = 0, snowCount = 0, valid = 0;
                    for (int lx = 2; lx <= 14; lx += 4) {
                        for (int lz = 2; lz <= 14; lz += 4) {
                            int px = (cx << 4) + lx, pz = (cz << 4) + lz;
                            if (deepluckyblock.util.SafeSurface.columnIcy(level, px, pz)
                                    || deepluckyblock.util.SafeSurface.columnWet(level, px, pz)) { icyOrWet++; continue; }
                            valid++;
                            int y = deepluckyblock.util.SafeSurface.height(level,
                                    Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, px, pz) - 1;
                            if (y > level.getMinBuildHeight()) {
                                BlockState surface = haloChunk.getBlockState(new BlockPos(px, y, pz));
                                if (surface.is(Blocks.SNOW) || surface.is(Blocks.SNOW_BLOCK)) snowCount++;
                            }
                        }
                    }
                    float land = (16 - icyOrWet) / 16f;
                    float source = valid > 0 ? (snowCount / (float) valid) : noiseBiomeSnowPotential(level, wx, wz);
                    mother.setHaloLandWeight(cx, cz, land);
                    mother.setHaloSnowPotential(cx, cz, source);
                } else {
                    mother.setHaloLandWeight(cx, cz, 1f);
                    mother.setHaloSnowPotential(cx, cz, noiseBiomeSnowPotential(level, wx, wz));
                }
            }
        }
    }

    /** Lecture purement bruit : 2 = ocean/riviere (glace ou eau, neutre T305), 1 = biome neigeux terrestre, 0 = sec. */
    private static int noiseBiomeSnowState(ServerLevel level, int x, int z) {
        try {
            var gen = level.getChunkSource().getGenerator();
            var rs = level.getChunkSource().randomState();
            var bh = gen.getBiomeSource().getNoiseBiome(x >> 2, 16, z >> 2, rs.sampler());
            var key = bh.unwrapKey();
            if (key.isEmpty()) return 0;
            String p = key.get().location().getPath().toLowerCase();
            if (p.contains("ocean") || p.contains("river")) {
                return 2; // eau/glace exclue du signal terrestre de neige
            }
            // Reprendre la vraie regle vanilla (temperature/altitude), pas le nom
            // du biome : le nom omet des biomes froids et classait a 0 leur sol.
            return bh.value().coldEnoughToSnow(new BlockPos(x, 64, z)) ? 1 : 0;
        } catch (Throwable t) {
            return 0;
        }
    }

    /** Fraction de biomes froids parmi les 16 echantillons terrestres (regle vanilla). */
    private static float noiseBiomeSnowPotential(ServerLevel level, int x, int z) {
        int snow = 0, land = 0;
        for (int dx = 2; dx <= 14; dx += 4) for (int dz = 2; dz <= 14; dz += 4) {
            int state = noiseBiomeSnowState(level, (x & ~15) + dx, (z & ~15) + dz);
            if (state != 2) { land++; if (state == 1) snow++; }
        }
        // La fraction eau/glace est appliquee separement comme poids terrestre.
        // Normaliser ici par les echantillons terrestres evite de penaliser deux fois
        // les chunks mixtes (signal puis poids dans TerrainMother).
        return land == 0 ? 0f : snow / (float) land;
    }

    private static boolean isSnowyNoiseBiome(ServerLevel level, int x, int z) {
        return noiseBiomeSnowState(level, x, z) == 1;
    }

    private static void scoutChild(ServerLevel level, deepluckyblock.util.TerrainMother mother,
                                   int cx, int cz, int savedTreeCount) {
        deepluckyblock.util.TerrainMother.Child child = mother.child(cx, cz);
        if (child == null) return;
        ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
        if (chunk == null) chunk = level.getChunk(cx, cz);
        int[] hm = new int[256];
        int[] ys = new int[256];
        int n = 0;
        final int minBuild = level.getMinBuildHeight();
        for (int lz = 0; lz < 16; lz++) {
            for (int lx = 0; lx < 16; lx++) {
                int hy = chunk.getHeight(
                        net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, lx, lz);
                hm[(lz << 4) | lx] = hy;
                if (hy > minBuild) ys[n++] = hy;
            }
        }
        if (n > 0) {
            java.util.Arrays.sort(ys, 0, n);
            child.surfaceYMin = ys[0];
            child.surfaceYMax = ys[n - 1];
            child.surfaceYMedian = ys[n / 2];
            int maxStep = 0;
            int crevasses = 0;
            for (int lz = 0; lz < 16; lz++) {
                for (int lx = 0; lx < 16; lx++) {
                    int h0 = hm[(lz << 4) | lx];
                    if (h0 <= minBuild) continue;
                    if (lx + 1 < 16) {
                        int he = hm[(lz << 4) | (lx + 1)];
                        if (he > minBuild) maxStep = Math.max(maxStep, Math.abs(h0 - he));
                    }
                    if (lz + 1 < 16) {
                        int hs = hm[((lz + 1) << 4) | lx];
                        if (hs > minBuild) maxStep = Math.max(maxStep, Math.abs(h0 - hs));
                    }
                    if (lx > 0 && lx < 15 && lz > 0 && lz < 15) {
                        int avg4 = (hm[(lz << 4) | (lx - 1)] + hm[(lz << 4) | (lx + 1)]
                                  + hm[((lz - 1) << 4) | lx] + hm[((lz + 1) << 4) | lx]) >> 2;
                        if (avg4 - h0 >= 4 || child.surfaceYMedian - h0 >= 6) crevasses++;
                    }
                }
            }
            child.maxStepJump = maxStep;
            child.crevasseColumns = crevasses;
            child.steep = maxStep >= 5 || (child.surfaceYMax - child.surfaceYMin) > 20;
            child.savedTrees = savedTreeCount;
        } else {
            child.present = false;   // rien de mesurable : enfant muet
            return;
        }
        // Eau / glace photographiees sur grille 4x4 du chunk (R4 : glace/eau ne rayonnent pas de neige)
        int wetSamples = 0, iceSamples = 0;
        for (int lx = 2; lx <= 14; lx += 4) {
            for (int lz = 2; lz <= 14; lz += 4) {
                int wx = (cx << 4) + lx, wz = (cz << 4) + lz;
                if (deepluckyblock.util.SafeSurface.columnIcy(level, wx, wz)) iceSamples++;
                else if (deepluckyblock.util.SafeSurface.columnWet(level, wx, wz)) wetSamples++;
            }
        }
        child.waterRatio = wetSamples / 16f;
        child.iceRatio = iceSamples / 16f;
        // Reponse franche =isSnowy (true / false) de l'enfant : neige vierge photographiee OU biome neige sur terre seche
        child.snowyRatio = Math.max(0f, Math.min(1f, snowRateCell(level, cx, cz)));
        boolean biomeSnow = isSnowyCell(level, new BlockPos((cx << 4) + 8, 64, (cz << 4) + 8));
        float biomePotential = noiseBiomeSnowPotential(level, (cx << 4) + 8, (cz << 4) + 8);
        // Le biome froid est une source reelle du champ, meme si le decor de surface
        // a deja ete retire avant cette mesure. L'ancien coefficient 0.25 abaissait
        // tout le champ sous le seuil utile de couverture : le sol restait nu.
        // Le signal reste fractionnaire aux ecotones; un chunk entier froid vaut 1.
        child.snowyRatio = Math.max(child.snowyRatio, biomePotential);
        boolean childSnowy = (child.waterRatio < 0.65f && child.iceRatio < 0.65f)
                && (child.snowyRatio >= 0.45f || biomeSnow);
        child.setSnowy(childSnowy);
        mother.markSnowSourceDataChanged();
    }

    /**
     * T303-E : Execution concrete des ordres Mere -> Enfants sur les chunks de CONTOUR
     * signalant des crevasses profondes ({@code !c.structureCore && c.needsRefill()}).
     * Comble uniquement les fissures etroites seches (>= 4 blocs sous la moyenne 4-voisins)
     * hors emprise structure et hors eau/glace (R4), avant le lissage global A9.
     */
    private static int executeContourChildRefill(ServerLevel level, deepluckyblock.util.TerrainMother mother,
                                                 BlockPos structMin, BlockPos structMax) {
        java.util.List<deepluckyblock.util.TerrainMother.Child> targets = mother.contourRefillTargets();
        if (targets.isEmpty()) return 0;
        int minBuild = level.getMinBuildHeight();
        int maxBuild = level.getMaxBuildHeight() - 2;
        int refilledCols = 0;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int[] hm = new int[256];
        for (deepluckyblock.util.TerrainMother.Child c : targets) {
            ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, c.cx, c.cz);
            if (chunk == null || !deepluckyblock.util.SafeSurface.isReallyGenerated(chunk)) continue;
            SurfacePalette pal = paletteAt(level, c.cx, c.cz);
            Block topBlock = (pal != null && pal.top() != null) ? pal.top() : Blocks.GRASS_BLOCK;
            Block fillerBlock = fillerFor(topBlock);
            if (fillerBlock == null) {
                fillerBlock = (topBlock == Blocks.GRASS_BLOCK || topBlock == Blocks.PODZOL || topBlock == Blocks.MYCELIUM)
                        ? Blocks.DIRT : topBlock;
            }
            int x0 = c.cx << 4, z0 = c.cz << 4;
            for (int lz = 0; lz < 16; lz++) {
                for (int lx = 0; lx < 16; lx++) {
                    hm[(lz << 4) | lx] = deepluckyblock.util.SafeSurface.height(
                            level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x0 + lx, z0 + lz) - 1;
                }
            }
            for (int lz = 1; lz < 15; lz++) {
                int wz = z0 + lz;
                for (int lx = 1; lx < 15; lx++) {
                    int wx = x0 + lx;
                    if (wx >= structMin.getX() - 1 && wx <= structMax.getX() + 1
                            && wz >= structMin.getZ() - 1 && wz <= structMax.getZ() + 1) continue;
                    if (hasNaturalWaterRef() && naturalWaterAt(wx, wz)) continue;
                    int h0 = hm[(lz << 4) | lx];
                    if (h0 <= minBuild) continue;
                    int hW = hm[(lz << 4) | (lx - 1)], hE = hm[(lz << 4) | (lx + 1)];
                    int hN = hm[((lz - 1) << 4) | lx], hS = hm[((lz + 1) << 4) | lx];
                    if (hW <= minBuild || hE <= minBuild || hN <= minBuild || hS <= minBuild) continue;
                    int avg4 = (hW + hE + hN + hS) >> 2;
                    if (avg4 - h0 < 4) continue;
                    BlockState surf = readBlock(level, chunk, mut, wx, h0, wz);
                    if (!surf.getFluidState().isEmpty() || isIceFamily(surf)) continue;
                    int fillTop = Math.min(maxBuild, Math.min(avg4 - 1, h0 + 10));
                    if (fillTop <= h0) continue;
                    boolean wrote = false;
                    for (int y = h0 + 1; y <= fillTop; y++) {
                        BlockState cur = readBlock(level, chunk, mut, wx, y, wz);
                        if (!cur.getFluidState().isEmpty() || isIceFamily(cur)) break;
                        if (!cur.isAir() && !isSurfaceDecor(cur) && !cur.is(Blocks.SNOW)) continue;
                        Block b = (y == fillTop) ? topBlock : (y >= fillTop - 3 ? fillerBlock : Blocks.STONE);
                        level.setBlock(mut.set(wx, y, wz), b.defaultBlockState(), FAST_FLAG);
                        wrote = true;
                    }
                    if (wrote) refilledCols++;
                }
            }
        }
        if (refilledCols > 0) {
            deepluckyblock.util.SafeSurface.clearCache();
        }
        return refilledCols;
    }

    private static int STREAM_CLEAR_X0 = 1, STREAM_CLEAR_Z0 = 1, STREAM_CLEAR_X1 = 0, STREAM_CLEAR_Z1 = 0;

    private static void streamLoadedChunk(ServerLevel level, int cx, int cz, int topY) {
        long ck = ((long) cx << 32) ^ (cz & 0xffffffffL);
        if (STREAMED_CHUNKS.contains(ck)) return;
        int x0 = cx << 4, z0 = cz << 4;
        boolean hasClearBox = STREAM_CLEAR_X1 >= STREAM_CLEAR_X0;
        int cxLo = hasClearBox ? Math.max(x0, STREAM_CLEAR_X0) : x0;
        int cxHi = hasClearBox ? Math.min(x0 + 15, STREAM_CLEAR_X1) : (x0 + 15);
        int czLo = hasClearBox ? Math.max(z0, STREAM_CLEAR_Z0) : z0;
        int czHi = hasClearBox ? Math.min(z0 + 15, STREAM_CLEAR_Z1) : (z0 + 15);
        boolean intersectsClear = (cxLo <= cxHi && czLo <= czHi);
        List<SavedTree> saved = intersectsClear
                ? scanTrees(level, cxLo, czLo, cxHi, czHi, topY)
                : java.util.Collections.emptyList();
        LAST_TREES.addAll(saved);
        // Palette calculée une seule fois tant que le chunk naturel est intact.
        // paletteAt conserve le résultat confiant dans son cache mod-wide.
        paletteAt(level, cx, cz);
        // T259 (retour client 14/10 ~00:58 : « les verifications de type de
        // sol tu les fait TROP TARD, apres nos modifs » ; rectangle vert dans
        // la neige en vue aerienne) : photographier AUSSI le taux de neige
        // VIERGE de ce chunk, dans le meme moment d'intactite. Sans ce prime,
        // le taux etait mesure PARESSEUSEMENT apres l'habillage (chaine
        // deja tondue) -> ~0 % dans toute la zone -> fondu refuse partout,
        // herbes snowy desenneigees en masse puis recoiffe d'un rectangle
        // sans neige lisible depuis le ciel.
        primeSnowRates(level, cx, cz);
        // T289 (MERE/ENFANTS — ordre client 21/10 : « on analyse les chunks de
        // maniere individuelle ET croisee ; les enfants repondent instantane,
        // la mere regroupe ») : ce chunk devient un ENFANT — cerveau fige
        // AVANT toute edition de ce chunk (mesures sur le monde encore sain :
        // y surface median/min/max d'apres la heightmap locale, ratio neige
        // vierge via snowRateCell deja prime, eau/glace sondes). La mere le
        // conserve actif dans sa grille ; le veto A1 (eclat de zone) et le
        // fondu de neige lisse liront CES reponses, plus jamais le monde.
        deepluckyblock.util.TerrainMother mother289 = deepluckyblock.util.TerrainMother.current();
        if (mother289 != null) {
            try {
                scoutChild(level, mother289, cx, cz, saved.size());
            } catch (Throwable t) {
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] T289 scout enfant {},{} en echec ({}) -- enfant ignore", cx, cz, t.toString());
            }
        }
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        int removed = 0, wet = 0;
        ChunkAccess streamChunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
        int minBuild = level.getMinBuildHeight();
        // Photographie T103 locale avant la moindre écriture de ce chunk (lecture directe LevelChunkSection).
        for (int x = x0; x <= x0 + 15; x++) for (int z = z0; z <= z0 + 15; z++) {
            int i = x - NW_X0, j = z - NW_Z0;
            if (i < 0 || j < 0 || i >= NW_W || j >= NW_H) continue;
            int sy = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) - 1;
            // T301 : meme regle qu'en captureNaturalWater -- glace = nappe d'eau.
            BlockState surf301 = readBlock(level, streamChunk, m, x, sy, z);
            boolean nappe301 = surf301.is(Blocks.WATER) || isIceFamily(surf301);
            if (!nappe301 && (surf301.is(Blocks.SNOW) || surf301.is(Blocks.POWDER_SNOW))
                    && sy > minBuild) {
                BlockState under301 = readBlock(level, streamChunk, m, x, sy - 1, z);
                nappe301 = under301.is(Blocks.WATER) || isIceFamily(under301);
            }
            if (nappe301 && !NATURAL_WATER[i][j]) {
                NATURAL_WATER[i][j] = true;
                NATURAL_WATER_COUNT++;
                wet++;
            }
        }
        if (intersectsClear) {
        net.minecraft.world.level.chunk.LevelChunk streamLc =
                (streamChunk instanceof net.minecraft.world.level.chunk.LevelChunk lc0) ? lc0 : null;
        long[] touchedMask = {0L};
        BlockState airState = Blocks.AIR.defaultBlockState();
        int maxClearY = level.getMaxBuildHeight() - 2;
        for (int x = cxLo; x <= cxHi; x++) for (int z = czLo; z <= czHi; z++) {
            int ws = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
            int mbnl = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            // T304 : ne JAMAIS tronquer a topY — un sapin/arbre culminant au-dessus de topY gardait
            // sa cime et sa neige suspendues dans le ciel ! On nettoie jusqu'au vrai sommet WORLD_SURFACE.
            int top = Math.min(maxClearY, ws);
            if (ws <= mbnl && top - 1 > minBuild) {
                BlockState topSolid = readBlock(level, streamChunk, m, x, top - 1, z);
                if (isGroundStop(topSolid) || topSolid.is(Blocks.WATER) || topSolid.is(Blocks.LAVA)) continue;
            }
            int floor = minBuild;
            for (int y = top - 1; y > minBuild; y--) {
                BlockState state = readBlock(level, streamChunk, m, x, y, z);
                if (state.is(Blocks.WATER) || state.is(Blocks.LAVA)) { floor = y; break; }
                // T304 : exclure Blocks.SNOW (layers >= 2 a blocksMotion() == true !), POWDER_SNOW, BEE_NEST, COCOA, VINE
                // pour qu'une neige epaisse ou une ruche en haut d'un sapin ne stoppe jamais la purge de l'arbre !
                boolean moddedGround = state.blocksMotion() && !state.is(net.minecraft.tags.BlockTags.LOGS)
                        && !state.is(net.minecraft.tags.BlockTags.LEAVES)
                        && !state.is(Blocks.SNOW) && !state.is(Blocks.POWDER_SNOW)
                        && !state.is(Blocks.BEE_NEST) && !state.is(Blocks.COCOA)
                        && !state.is(Blocks.VINE) && !state.is(Blocks.MANGROVE_ROOTS)
                        && !(state.getBlock() instanceof net.minecraft.world.level.block.BushBlock)
                        && !isGroundPlant(state)
                        && !state.is(Blocks.PUMPKIN) && !state.is(Blocks.MELON)
                        && !state.is(Blocks.JACK_O_LANTERN)
                        && !(state.getBlock() instanceof net.minecraft.world.level.block.HugeMushroomBlock);
                if (isGroundStop(state) || moddedGround) { floor = y; break; }
            }
            if (top - 1 <= floor) continue;
            // T305 : dans la frange externe de 5 blocs de STREAM_CLEAR, si la colonne ne contient AUCUN tronc,
            // ne pas trancher au couteau les feuilles en surplomb (y >= floor + 3) d'arbres normaux situes juste
            // a l'exterieur de STREAM_CLEAR ! Si ces feuilles appartenaient a un tronc interieur supprime,
            // sweepFloatingNaturalPass constatera que la globalite n'a plus de tronc et retirera l'amas proprement.
            boolean inOuterBorderRim = hasClearBox && (x < STREAM_CLEAR_X0 + 5 || x > STREAM_CLEAR_X1 - 5
                    || z < STREAM_CLEAR_Z0 + 5 || z > STREAM_CLEAR_Z1 - 5);
            boolean hasLogInCol = false;
            if (inOuterBorderRim) {
                for (int y = floor + 1; y < top; y++) {
                    if (isLog(readBlock(level, streamChunk, m, x, y, z))) {
                        hasLogInCol = true;
                        break;
                    }
                }
            }
            for (int y = top - 1; y > floor; y--) {
                BlockState state = readBlock(level, streamChunk, m, x, y, z);
                if (state.is(Blocks.WATER) || state.is(Blocks.LAVA)) continue;
                if (inOuterBorderRim && !hasLogInCol && y >= floor + 3) {
                    if (isLeaf(state)) continue;
                    if (state.is(Blocks.SNOW) && isLeaf(readBlock(level, streamChunk, m, x, y - 1, z))) continue;
                }
                if (!state.isAir()) {
                    if (streamLc != null) {
                        if (setPaletteBlockInChunk(level, streamLc, x, y, z, airState, touchedMask)) removed++;
                    } else {
                        level.setBlock(m.set(x, y, z), airState, FAST_FLAG);
                        removed++;
                    }
                }
            }
        }
        if (streamLc != null && touchedMask[0] != 0L) {
            flushChunkSections(level, streamLc, touchedMask[0]);
        }
        }
        STREAMED_CHUNKS.add(ck);
    }

    private static List<SavedTree> scanTrees(ServerLevel level, int x0, int z0, int x1, int z1, int topY) {
        List<SavedTree> trees = new ArrayList<>();
        Set<Long> visited = new it.unimi.dsi.fastutil.longs.LongOpenHashSet(512);
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int lastCx = Integer.MIN_VALUE, lastCz = Integer.MIN_VALUE;
        ChunkAccess cachedChunk = null;
        boolean cachedLoaded = false;
        int maxScanY = level.getMaxBuildHeight() - 2;

        for (int x = x0; x <= x1; x++) {
            int cx = x >> 4;
            for (int z = z0; z <= z1; z++) {
                int cz = z >> 4;
                long streamCk = ((long) cx << 32) ^ (cz & 0xffffffffL);
                if (STREAMED_CHUNKS.contains(streamCk)) continue;
                if (cx != lastCx || cz != lastCz) {
                    lastCx = cx;
                    lastCz = cz;
                    cachedLoaded = deepluckyblock.util.SafeSurface.loaded(level, cx, cz);
                    cachedChunk = cachedLoaded ? deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz) : null;
                }
                if (!cachedLoaded || cachedChunk == null) continue;
                int ws = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
                int mbnl = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                // T304-PERF : court-circuit O(1) sur les colonnes de prairie/neige sans arbre (ws <= mbnl + 1 et sommet non-log)
                if (ws <= mbnl + 1 && mbnl > level.getMinBuildHeight() + 1) {
                    BlockState topGround = readBlock(level, cachedChunk, mut, x, mbnl - 1, z);
                    if (!isLog(topGround) && isGroundStop(topGround)) {
                        if (ws > mbnl) {
                            BlockState ab = readBlock(level, cachedChunk, mut, x, mbnl, z);
                            if (isRescuable(ab)) noteRescue(x, z, ab);
                        }
                        continue;
                    }
                }
                int colTop = Math.min(maxScanY, ws);
                int colGround = Math.min(maxScanY, mbnl + 1) - 2;
                int colBottom = Math.max(1, colTop - 48);
                for (int y = colTop; y >= colBottom; y--) {
                    long key = BlockPos.asLong(x, y, z);
                    if (visited.contains(key)) continue;

                    BlockState s = readBlock(level, cachedChunk, mut, x, y, z);
                    if (isRescuable(s) && (y <= colBottom
                            || readBlock(level, cachedChunk, mut, x, y - 1, z).getBlock() != s.getBlock()))
                        noteRescue(x, z, s);
                    // Le tronc est teste AVANT l'arret : cime d'epicea, tronc sous
                    // un couvert vegetal, tronc d'un arbre voisin -- tous sont lus
                    // avant que le sol ne soit atteint.
                    if (isLog(s)) {
                    } else {
                        if (y <= colGround && isGroundStop(s)) break;
                        continue;
                    }

                    // Trouve un arbre : flood-fill depuis le bas du tronc
                    int trunkBaseY = y;
                    while (trunkBaseY > 1 && isLog(level.getBlockState(mut.set(x, trunkBaseY - 1, z)))) {
                        trunkBaseY--;
                    }
                    // T302-C : ignorer les branches suspendues (buche sur feuille/air) des grands chenes :
                    // avant, chaque colonne de branche etait enregistree comme un arbre distinct (990 arbres
                    // replantes sur 126x156 = 1,6 s + mur artificiel de troncs). Un vrai tronc repose sur du sol.
                    BlockState trunkSupport = level.getBlockState(mut.set(x, trunkBaseY - 1, z));
                    if (trunkSupport.isAir() || isLeaf(trunkSupport)) {
                        visited.add(BlockPos.asLong(x, trunkBaseY, z));
                        continue;
                    }

                    // T76 : collecte BORNEE (voir collectTree). L'ancien flood-fill
                    // empilait jusqu'a 100 entrees par bloc collecte : ~7 millions
                    // d'insertions et autant d'allocations pour 148 arbres, mesure
                    // in-game 9,43 s de gel sur un seul tick.
                    List<SavedBlock> treeBlocks = collectTree(level, x, trunkBaseY, y, z, visited, mut);

                    String type = treeTypeOf(treeBlocks.isEmpty() ? Blocks.OAK_LOG.defaultBlockState()
                            : treeBlocks.get(0).state());
                    trees.add(new SavedTree(x, z, trunkBaseY, type, treeBlocks));
                }
            }
        }
        if (TREE_CHECK) verifyTreesAgainstLegacy(level, x0, z0, x1, z1, topY, trees);
        return trees;
    }

    /**
     * T76 : verification a la demande. Aucun cout sinon.
     *
     * <p>Deux entrees : -Ddlb.treeCheck=1 (ligne de commande du JVM) et
     * DLB_TREE_CHECK=1 (variable d'environnement). La seconde est indispensable :
     * JAVA_TOOL_OPTIONS n'est PAS transmis au JVM du jeu par runServer -- la
     * premiere version de cette verification n'a jamais tourne pour cette raison.
     */
    private static final boolean TREE_CHECK = Boolean.getBoolean("dlb.treeCheck")
            || "1".equals(System.getenv("DLB_TREE_CHECK"));

    /**
     * T76 : compare les troncs trouves par le balayage borne a ceux de l'ancien
     * flood-fill, sur la MEME zone et dans le MEME run -- la seule facon de
     * comparer deux comptages alors que l'emprise (rotation aleatoire du
     * schematic) change d'un run a l'autre.
     */
    private static void verifyTreesAgainstLegacy(ServerLevel level, int x0, int z0, int x1, int z1,
                                                 int topY, List<SavedTree> nouveau) {
        long t0 = System.currentTimeMillis();
        List<SavedTree> ancien = scanTreesLegacy(level, x0, z0, x1, z1, topY);
        java.util.Set<String> a = new java.util.HashSet<>(), b = new java.util.HashSet<>();
        for (SavedTree t : nouveau) a.add(t.baseX() + "," + t.baseZ() + "," + t.type());
        for (SavedTree t : ancien) b.add(t.baseX() + "," + t.baseZ() + "," + t.type());
        java.util.Set<String> oublies = new java.util.HashSet<>(b); oublies.removeAll(a);
        java.util.Set<String> enTrop = new java.util.HashSet<>(a); enTrop.removeAll(b);
        java.util.Set<String> communs = new java.util.HashSet<>(a); communs.retainAll(b);
        deepluckyblock.util.DebugLog.structure(
                "VERIF ARBRES (T76) : nouveau={} ancien={} identiques={} OUBLIES_PAR_LE_NOUVEAU={} EN_TROP={} "
                        + "(ancien algorithme rejoue sur la meme zone en {} ms)",
                a.size(), b.size(), communs.size(), oublies.size(), enTrop.size(),
                System.currentTimeMillis() - t0);   // temps de calcul : horloge reelle, PAS de chantier (t0 est reelle ici)
        if (!oublies.isEmpty()) {
            int i = 0;
            for (String s : oublies) {
                deepluckyblock.util.DebugLog.structure("VERIF ARBRES (T76) : tronc manque -> {} ; trace de la colonne : {}",
                        s, traceColumn(level, s));
                if (++i >= 8) break;
            }
        }
    }

    /**
     * T76 : trace d'une colonne du haut vers le bas, avec la borne d'arret du
     * nouveau balayage -- pour comprendre, preuve a l'appui, pourquoi un tronc
     * n'a pas ete vu.
     */
    private static String traceColumn(ServerLevel level, String trunk) {
        try {
            String[] p = trunk.split(",");
            int x = Integer.parseInt(p[0]), z = Integer.parseInt(p[1]);
            int colTop = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING, x, z) + 1;
            int colGround = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) + 1 - 2;
            StringBuilder sb = new StringBuilder("colTop=").append(colTop).append(" colGround=").append(colGround).append(" -> ");
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            for (int y = colTop; y > colTop - 26 && y > level.getMinBuildHeight(); y--) {
                BlockState bs = level.getBlockState(m.set(x, y, z));
                sb.append(y).append(':').append(bs.getBlock().getName().getString());
                if (isLog(bs)) sb.append("(BUCHES)");
                else if (isLeaf(bs)) sb.append("(feuilles)");
                else if (y <= colGround && isGroundStop(bs)) sb.append("(ARRET)");
                if (y > colTop - 25) sb.append(" | ");
            }
            return sb.toString();
        } catch (Throwable t) {
            return "trace indisponible : " + t;
        }
    }

    /**
     * T76 : ANCIENNE implementation, conservee telle quelle pour la verification.
     * Flood-fill a 100 voisins par noeud, mesure in-game 9,43 s de gel sur un
     * seul tick pour 148 arbres : c'est elle qui est remplacee par le balayage
     * borne + arret au sol de {@link #scanTrees}. Ne jamais l'appeler sans
     * TREE_CHECK : c'est du diagnostic, pas du jeu.
     */
    private static List<SavedTree> scanTreesLegacy(ServerLevel level, int x0, int z0, int x1, int z1, int topY) {
        List<SavedTree> trees = new ArrayList<>();
        Set<Long> visited = new HashSet<>();
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int colTop = Math.min(topY, deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING, x, z) + 1);
                int colBottom = Math.max(1, colTop - 48);
                for (int y = colTop; y >= colBottom; y--) {
                    long key = BlockPos.asLong(x, y, z);
                    if (visited.contains(key)) continue;
                    BlockState s = level.getBlockState(mut.set(x, y, z));
                    if (!isLog(s)) continue;
                    int trunkBaseY = y;
                    while (trunkBaseY > 1 && isLog(level.getBlockState(mut.set(x, trunkBaseY - 1, z)))) {
                        trunkBaseY--;
                    }
                    List<SavedBlock> treeBlocks = new ArrayList<>();
                    Set<Long> treeSet = new HashSet<>();
                    java.util.Queue<int[]> queue = new java.util.ArrayDeque<>();
                    queue.add(new int[]{x, trunkBaseY, z});
                    while (!queue.isEmpty() && treeBlocks.size() < 500) {
                        int[] p = queue.poll();
                        long pk = BlockPos.asLong(p[0], p[1], p[2]);
                        if (treeSet.contains(pk)) continue;
                        treeSet.add(pk);
                        visited.add(pk);
                        BlockState bs = level.getBlockState(mut.set(p[0], p[1], p[2]));
                        if (!isLog(bs) && !isLeaf(bs)) continue;
                        treeBlocks.add(new SavedBlock(p[0] - x, p[1] - trunkBaseY, p[2] - z, bs));
                        for (int dx = -2; dx <= 2; dx++)
                            for (int dy = -1; dy <= 2; dy++)
                                for (int dz = -2; dz <= 2; dz++) {
                                    if (dx == 0 && dy == 0 && dz == 0) continue;
                                    queue.add(new int[]{p[0] + dx, p[1] + dy, p[2] + dz});
                                }
                    }
                    String type = treeTypeOf(treeBlocks.isEmpty() ? Blocks.OAK_LOG.defaultBlockState()
                            : treeBlocks.get(0).state());
                    trees.add(new SavedTree(x, z, trunkBaseY, type, treeBlocks));
                }
            }
        }
        return trees;
    }

    /**
     * T76 : collecte le TRONC de l'arbre, rien d'autre.
     *
     * <p>POURQUOI SEULEMENT LE TRONC -- ce n'est pas une optimisation a
     * l'aveugle, c'est la consequence directe de la facon dont les arbres sauves
     * sont reutilises : {@code replantTrees} relit uniquement
     * {@code baseX/baseZ/type} et fait pousser une feature d'arbre vanilla sous
     * le nouveau sol. La liste de blocs n'a donc qu'un seul usage :
     * {@code treeTypeOf(treeBlocks.get(0).state())}, et son premier element
     * etait toujours le bloc de tronc de base (la file de l'ancien flood-fill
     * partait de {x, trunkBaseY, z}).
     *
     * <p>Carre 3x3 horizontal x hauteur du tronc : couvre les troncs 2x2 du
     * chene noir et du jungle (une colonne voisine non marquee serait detectee
     * comme un SECOND arbre et replantee a un bloc du premier). Les feuilles, les
     * branches et surtout les troncs des arbres VOISINS ne sont plus ni lus ni
     * marques : c'est ce marquage qui, avec un rayon de 10, faisait disparaitre
     * de la liste des arbres a replanter tout un voisinage.
     */
    private static List<SavedBlock> collectTree(ServerLevel level, int x, int baseY, int topLogY, int z,
                                                Set<Long> visited, BlockPos.MutableBlockPos mut) {
        List<SavedBlock> blocks = new ArrayList<>();
        int yTop = Math.max(topLogY, baseY);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                // T301-D (R8) : pendant streamLoadedChunk, un tronc en bord de chunk
                // (lx=0/15, lz=0/15) deborde sur le chunk voisin encore PENDING ;
                // level.getBlockState forcait alors getChunk(..., FULL, true) en
                // synchrone sur le thread serveur (tick de 2,2 a 5,5 s mesure par LAGPROBE).
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x + dx, z + dz)) continue;
                for (int wy = baseY; wy <= yTop && wy < level.getMaxBuildHeight(); wy++) {
                    BlockState bs = level.getBlockState(mut.set(x + dx, wy, z + dz));
                    if (!isLog(bs)) continue;
                    visited.add(BlockPos.asLong(x + dx, wy, z + dz));
                    blocks.add(new SavedBlock(dx, wy - baseY, dz, bs));
                }
            }
        }
        return blocks;
    }

    // =========================================================================
    // PHASE 2 : CLEAR (batche)
    // =========================================================================

    private static void clearArea(ServerLevel level, int x0, int z0, int x1, int z1, int topY, Runnable onDone) {
        List<int[]> cols = new ArrayList<>();
        for (int x = x0; x <= x1; x++)
            for (int z = z0; z <= z1; z++)
                cols.add(new int[]{x, z});

        int total = (cols.size() + CLEAR_BATCH_COLS - 1) / CLEAR_BATCH_COLS;
        if (total == 0) { if (onDone != null) onDone.run(); return; }

        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int b = 0; b < total; b++) {
            final int bi = b, bt = total;
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + b + 1, () -> {
                int start = bi * CLEAR_BATCH_COLS, end = Math.min(start + CLEAR_BATCH_COLS, cols.size());
                deepluckyblock.util.DebugLog.setPhase("clearArea " + (bi + 1) + "/" + bt);
                for (int i = start; i < end; i++) {
                    int cx = cols.get(i)[0], cz = cols.get(i)[1];
                    for (int y = 1; y <= topY; y++) {
                        BlockState s = level.getBlockState(mut.set(cx, y, cz));
                        if (!s.isAir() && !s.is(Blocks.BEDROCK))
                            level.setBlock(mut, Blocks.AIR.defaultBlockState(), 2);
                    }
                }
                if (bi == bt - 1 && onDone != null) onDone.run();
            });
        }
    }

    // =========================================================================
    // PHASE 3a/3c : SMOOTH PASS (Gaussian sur heightmap, taille et passes parametrables)
    // =========================================================================

    /**
     * Smooth the surrounding heightmap while preserving the structure footprint.
     * Use rounded averages instead of repeatedly truncating heights downwards.
     */
    private static void smoothPass(ServerLevel level, BlockPos structMin, BlockPos structMax,
                                    int kernelSize, int passes, Runnable onDone) {
        int half = kernelSize / 2;
        int smoothRing = terrainRing();
        int x0 = structMin.getX() - smoothRing, x1 = structMax.getX() + smoothRing;
        int z0 = structMin.getZ() - smoothRing, z1 = structMax.getZ() + smoothRing;
        int w = x1 - x0 + 1, h = z1 - z0 + 1;

        // PRE-CHARGEMENT des chunks de la zone (force-gen) - already handled by prepZone
        smoothPassAfterPreload(level, structMin, structMax, kernelSize, passes,
                half, smoothRing, x0, z0, w, h, null, onDone);
    }

    /**
     * T109 (35aine de consignes dev 30/09, verbatim) : « encore en faire,
     * monter a 10, les montagnes sont pas assez smooths » · « plus tu fais de
     * smooths plus tu aggrandit le rayon » · « minimum smooths en 3*3 chunks a
     * partir du 6e smooth » · « on est graduel » · « prendre la zone structure
     * + zone exterieure dans un meme smooth, sinon les deux se distinguent
     * encore plus ! » · « ensuite on remet la structure, puis naturalize ».
     *
     * <p>Serie de 10 noyaux STRICTEMENT CROISSANTS : les 5 premiers montent
     * progressivement (fin -> moyen -> large), puis du 6e au 10e smooth chaque
     * noyau fait AU MOINS 49 blocs de cote (> 48 = 3*3 chunks, borne du 6e
     * smooth respectee) en continuant d'augmenter. Toutes les passes s'appliquent
     * SUR UN SEUL ET MEME champ de hauteurs (capture + reconstruction uniques,
     * cout nul en O(1)/colonne grace a la somme glissante) couvrant la zone
     * structure + exterieure ensemble -- jamais separees. Apres le lissage, le
     * pipeline remet la structure (paste) puis naturalize : l'ordre demande.
     */
    // T185 : exactement DEUX passes larges après le clear. Elles travaillent
    // chacune sur l'emprise + toute la couronne dans un champ continu : la
    // première (49) efface la coupe, la seconde (71) fond le raccord lointain.
    // T240 (consigne 11/10 « tu as oublié les smooths qui prennent plusieurs
    // rayons en meme temps pour fondre les chunks entre eux ») : retour a la
    // serie graduelle COMPLETE documentee par T109 -- avec seulement {49, 71}
    // les terrasses du lissage restaient visibles en terrain vallonne (log
    // “lissage bride : 1870 colonnes”, run dragon du 11/10). Cout mesure en
    // lab : ~0,3-0,5 s de plus par structure, sur un champ deja capture.
    private static final int[] SMOOTH_KERNEL_SCHEDULE_T109 = {7, 11, 15, 21, 29, 49, 55, 61, 67, 71};

    private static void smoothPassGradual(ServerLevel level, BlockPos structMin, BlockPos structMax, Runnable onDone) {
        int smoothRing = terrainRing();
        int x0 = structMin.getX() - smoothRing, x1 = structMax.getX() + smoothRing;
        int z0 = structMin.getZ() - smoothRing, z1 = structMax.getZ() + smoothRing;
        int w = x1 - x0 + 1, h = z1 - z0 + 1;
        step("smooth graduel T109 : " + SMOOTH_KERNEL_SCHEDULE_T109.length + " passes, noyaux "
                + Arrays.toString(SMOOTH_KERNEL_SCHEDULE_T109)
                + " (rayon croissant, >=3*3 chunks des le 6e, une seule zone structure+exterieur)");
        smoothPassAfterPreload(level, structMin, structMax, 0, SMOOTH_KERNEL_SCHEDULE_T109.length,
                0, smoothRing, x0, z0, w, h, SMOOTH_KERNEL_SCHEDULE_T109, onDone);
    }

    /** Nombre de chunks generes par tick pendant le pre-chargement etale. */
    // 4 et non 8 : generer un chunk VIERGE coute ~45 ms (bruit, carving,
    // features). A 8/tick on depassait 350 ms par tick, soit 7x la duree d'un
    // tick normal (50 ms) -- le serveur accumulait du retard pendant tout le
    // preload. A 4/tick on reste sous ~180 ms au pire, et la plupart des chunks
    // sont deja en cache donc quasi gratuits.
    private static final int PRELOAD_CHUNKS_PER_TICK = 4;

    // ==================================================================
    // T46 : PRE-CHARGEMENT BORNE DANS LE TEMPS (mesure in-game du 23/09)
    // ==================================================================
    // Sur le Crimson Lake (zone 406x444 = 783 chunks, monde neuf) le
    // pre-chargement a tourne 24 MINUTES sans finir : 2 chunks livres toutes les
    // 30 s. Le curseur contigu (voir preloadStep) ne comptait que des chunks
    // consecutifs et restait bloque sur un chunk de la couronne exterieure que
    // personne ne demandait, pendant qu'aucune borne de temps n'arretait
    // l'attente. Desormais : comptage de COUVERTURE + budgets stricts.
    /** Marge (blocs) autour de l'emprise : le COEUR, la seule partie qu'on attend. */
    // T133 : le coeur bloquant n'a pas a recopier le rayon de smooth complet.
    // Emprise + un vrai halo de chunk suffit ; le reste est demande en parallele.
    public static final int PRELOAD_CORE_MARGIN = 16;
    /**
     * T130 : scanTrees et la photographie T103 lisent toute la zone de facon
     * synchrone. Les lancer sur des chunks absents a produit un tick de 30,1 s
     * en T129. La barriere initiale est donc restauree : elle attend les lectures
     * requises au lieu de transformer une attente asynchrone en generation dans
     * le thread serveur. Le plafond reste strict.
     */
    // T133 : une attente de chunks ne peut plus consommer davantage que le
    // budget TOTAL de 20 s. Les passes reprenables rattrapent les rares absents.
    private static final long PRELOAD_CORE_BUDGET_MS = 1_200L;
    private static final long PRELOAD_RING_BUDGET_MS = 250L;
    public static final long PRELOAD_TOTAL_BUDGET_MS = 1_500L;
    private static final long PRELOAD_CORE_FORCE_AFTER_MS = 1_000L;
    // T47 : zones GEANTES (> 512 chunks, ex. Crimson Lake 783) -- le repli
    // synchrone est desactive et les budgets raccourcis : sur une zone de cette
    // taille, bloquer le thread serveur coute ~15 s par chunk (mesure in-game du
    // 23/09 : 2 chunks / 30 s et Can't keep up de 26 s).
    private static final long PRELOAD_CORE_BUDGET_BIG_MS = 12_000L;
    private static final long PRELOAD_RING_BUDGET_BIG_MS = 4_000L;
    private static final long PRELOAD_TOTAL_BUDGET_BIG_MS = 15_000L;
    /** Intervalle des rapports d'avancement pendant l'attente. */
    private static final long PRELOAD_REPORT_MS = 5_000L;
    /** Au-dela de ce nombre de ticks sans progression, on force la generation. */
    /**
     * T10 : structures dont la preparation (prepZone) est deja en cours.
     * Empeche un second lancement du meme pipeline pour la meme emprise, donc
     * un paste en double (travail double, cascade de blocs, gel).
     */
    private static final java.util.Set<String> PREP_STARTED =
            java.util.Collections.newSetFromMap(new java.util.concurrent.ConcurrentHashMap<>());
    /** T146 : attente FULL bornee; ne jamais retenir 29-67 s tout le pipeline. */
    private static final java.util.concurrent.ConcurrentHashMap<String, Long> FULL_WAIT_SINCE =
            new java.util.concurrent.ConcurrentHashMap<>();
    private static final long FULL_WAIT_MAX_MS = 0L;

    /**
     * T15 — PLAFOND DU REPLI FORCE DU PRE-CHARGEMENT (correctif de gel mesure).
     *
     * <p>Quand le chunk system ne livre rien pendant {@link #PRELOAD_MAX_STALL_TICKS},
     * le pre-chargement passe en « repli force » : il demande la generation du
     * chunk de facon SYNCHRONE. Or il le faisait jusqu'a
     * {@code PRELOAD_CHUNKS_PER_TICK} chunks DANS LE MEME TICK, et une generation
     * de chunk complete coute facilement 1 a 10 secondes : mesure du 20/09
     * (observatoire a 400,90,400, monde neuf) -> 40 secondes sans une seule ligne
     * de log, puis « A single server tick took 60.08 seconds » et le Watchdog a
     * tue le serveur. C'est la cause des Watchdogs de 60 s de la session
     * precedente.
     *
     * <p>Le repli reste (il garantit que le pipeline ne reste jamais coince) mais
     * il est desormais BORNE a {@link #PRELOAD_FORCE_PER_TICK} chunks par tick :
     * le tick peut encore depasser les 50 ms, mais il ne peut plus avaler la
     * minute entiere.
     */
    private static final int PRELOAD_FORCE_PER_TICK = 2;
    private static final int PRELOAD_MAX_STALL_TICKS = 600;   // 30 s avant repli force

    /**
     * T52 : autorise (ou non) le repli synchrone du pre-chargement.
     *
     * <p>Desactive par defaut : voir la mesure in-game du 23/09 (un getChunk FULL bloquant =
     * ~15 s de gel sur un monde neuf). Restaurable par -Ddlb.sync=1 pour un diagnostic.
     */
    public static final boolean SYNC_FALLBACK_ALLOWED = Boolean.getBoolean("dlb.sync");
    /**
     * T34 : temps maximal (en ticks, soit 10 s) pendant lequel le pre-chargement
     * attend que TOUS les chunks atteignent le statut complet apres avoir
     * parcouru la liste. Passe ce delai, on continue le pipeline et le paste
     * differera simplement les blocs concernes (sans jamais bloquer le tick).
     */
    private static final int PRELOAD_VERIFY_EXTRA_TICKS = 200;

    // === T18 : REPLI FORCE PILOTE PAR LE BUDGET DE TICK (mesure 20/09) ===
    // Le repli force du pre-chargement genere les chunks SYNCHRONEMENT. Le
    // compteur seul (T15 : 2/tick) ne suffit pas : la sonde [DLB-LAGPROBE] a
    // mesure, sur ce serveur de test (2 vCPU) et sur un monde NEUF, des ticks
    // de 3 791 ms pour 2 generations -- soit ~1,9 s par chunk, alors que le
    // chien de garde du jeu tue le serveur a 60 s (et que le serveur est deja
    // a la peine a 1 s). Le meme compteur, sur une machine de bureau, coute
    // ~100-200 ms : c'est le TEMPS qui doit piloter le repli, pas le nombre.
    // Politique : on n'engage une generation forcee que si le cumul du tick
    // reste sous ce budget ; sinon le repli s'arrete pour ce tick, la
    // generation en tache de fond continue, et on reprend au tick suivant.
    private static final long PRELOAD_FORCE_BUDGET_MS = 900L;

    /**
     * Pre-chargement de la zone -- version T9, NON BLOQUANTE.
     *
     * AVANT : la boucle appelait SafeSurface.primeChunkAbs() sur chaque chunk,
     * donc getChunk(..., requireChunk = true) : le serveur GENERAIT sur place et
     * le tick partait en vrille des que la structure tombait loin du joueur, en
     * terrain jamais visite (mesure en jeu : un tick de 19 200 ms -- 19,2 s de
     * gel -- et un Watchdog a 60 s sur la mise en place d'un everest).
     *
     * MAINTENANT : on avance chunk par chunk en ne touchant QUE les chunks deja
     * charges ; les autres sont demandes en tache de fond (ChunkKeeper pose des
     * tickets + getChunkFuture, jamais bloquant) et on revient les chercher au
     * tick suivant. Le monde se genere donc EN PARALLELE, a la vitesse du moteur,
     * sans jamais figer le tick. Le repli bloquant n'existe plus que si le moteur
     * n'a rien livre au bout de {@link #PRELOAD_MAX_STALL_TICKS} ticks (20 s) :
     * la on force, pour ne jamais rester coince.
     *
     * Le passage par SafeSurface est conserve (FIX T7, cause racine des structures
     * refusees) : c'est lui qui garantit qu'un chunk livre par le moteur a une
     * heightmap utilisable -- un chunk charge par le moteur peut arriver avec une
     * heightmap vide, et toute la zone serait alors lue a -64.
     */
    /**
     * T11 : PRE-CHARGEMENT D'UNE BOITE, SANS AUCUNE MODIFICATION DE TERRAIN.
     *
     * <p>Utilise en amont du pipeline (recherche de la zone d'accueil d'une
     * structure) : le scan de placement mesure des candidats puis VERIFIE le
     * meilleur en forcant la generation du chunk correspondant. Sur une zone
     * jamais generee, cette verification generait un chunk complet dans le
     * tick courant -- mesure en jeu (everest, monde neuf, 20/09) :
     * « Can't keep up! Running 2387ms or 47 ticks behind » entre les lignes
     * « Taille : 174x123x278 » et « -> pos=... », soit 2,4 s de gel pour une
     * seule structure.
     *
     * <p>Ici la boite est chargee par paquets, sans generation synchrone, et
     * reste tenue en memoire (ChunkKeeper) pendant tout le pipeline : le scan,
     * le paste et le post-traitement ne declenchent donc plus aucune
     * generation de chunk.
     */
    /** Pin every edited terrain column; the untouched liquid halo is explored on demand. */
    public static void preloadEditedTerrain(ServerLevel level, BlockPos min, BlockPos max,
                                             BlockPos heightAnchor, Runnable onReady) {
        SMOOTH_RING = computeSmoothRing(min, max);
        int margin = terrainRing() + NATURALIZE_EXTRA_RING;
        BlockPos loadMin = min.offset(-margin, 0, -margin);
        BlockPos loadMax = max.offset(margin, 0, margin);
        // The configurable offset may put the height anchor outside the build. Pin
        // that single chunk too, without generating a corridor to the footprint.
        deepluckyblock.util.ChunkKeeper.track(level, loadMin, loadMax);
        deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, heightAnchor.getX() >> 4, heightAnchor.getZ() >> 4);
        // preloadBox adds eight blocks itself; the requested halo already includes them.
        preloadBox(level, loadMin.offset(8, 0, 8), loadMax.offset(-8, 0, -8), () -> {
            if (deepluckyblock.util.ChunkKeeper.zoneLoaded(level, loadMin, loadMax)) {
                if (onReady != null) onReady.run();
            } else {
                // A time budget is not permission to skip the unloaded border.
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1,
                        () -> preloadEditedTerrain(level, min, max, heightAnchor, onReady));
            }
        });
    }

    public static void preloadBox(ServerLevel level, BlockPos min, BlockPos max, Runnable onReady) {
        preloadBox(level, min, max, PRELOAD_TOTAL_BUDGET_MS, onReady);
    }

    /**
     * T46 : variante avec budget de temps. Utilisee juste avant un paste (T43) :
     * la zone est deja en memoire, on ne veut donc pas y passer 25 s.
     */
    public static void preloadBox(ServerLevel level, BlockPos min, BlockPos max, long budgetMs, Runnable onReady) {
        // Marge VOLONTAIREMENT modeste (8 blocs) : cette boite est celle de la
        // RECHERCHE, elle est deja large (rayon de recherche + demi-taille du
        // build) et chaque chunk supplementaire est epingle en memoire pendant
        // tout le pipeline. Le ring de terrain, lui, sera ajoute par le
        // prepZone() normal quand la position finale sera connue.
        int px0 = min.getX() - 8, pz0 = min.getZ() - 8;
        int px1 = max.getX() + 8, pz1 = max.getZ() + 8;
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(px0, Math.max(min.getY() - 64, level.getMinBuildHeight()), pz0),
                new BlockPos(px1, Math.min(max.getY() + 64, level.getMaxBuildHeight() - 1), pz1));
        deepluckyblock.util.DebugLog.structure(
                "preloadBox : pre-chargement non bloquant de {}x{} blocs ({} chunks) avant le scan de placement",
                px1 - px0 + 1, pz1 - pz0 + 1, ((px1 >> 4) - (px0 >> 4) + 1) * ((pz1 >> 4) - (pz0 >> 4) + 1));
        // T46 : ici la boite demandee EST le coeur (l'appelant veut cette zone).
        preloadChunksBatched(level, px0, pz0, px1, pz1, px1 - px0 + 1, pz1 - pz0 + 1,
                px0, pz0, px1, pz1, budgetMs, () -> {
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.DebugLog.structure("preloadBox : zone prete, suite du pipeline (aucune generation synchrone)");
            if (onReady != null) onReady.run();
        });
    }

    /**
     * T46 : ETAT DU PRE-CHARGEMENT. Plus de curseur contigu (il se bloquait sur
     * un seul chunk) : on mesure la COUVERTURE reelle, avec une distinction
     * COEUR / ANNEAU et des budgets de temps.
     */
    private static final class PreloadState {
        final ServerLevel level;
        final List<long[]> chunks = new ArrayList<>();   // {cx, cz, core(0/1)}
        final Runnable onReady;
        final java.util.function.Consumer<net.minecraft.world.level.ChunkPos> onChunkReady;
        final java.util.Set<Long> delivered = new java.util.HashSet<>();
        final long budgetMs;
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)
        int total, coreTotal;
        long lastReport;
        long coreDoneAtMs = 0L;
        int forced;
        // T47 : budgets calibres sur la TAILLE de la zone + repli synchrone autorise ou non.
        long coreBudgetMs = PRELOAD_CORE_BUDGET_MS;
        long ringBudgetMs = PRELOAD_RING_BUDGET_MS;
        boolean forceAllowed = true;
        PreloadState(ServerLevel level, long budgetMs, java.util.function.Consumer<net.minecraft.world.level.ChunkPos> onChunkReady, Runnable onReady) {
            this.level = level; this.budgetMs = budgetMs; this.onChunkReady = onChunkReady; this.onReady = onReady;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
        }
        /** T47 : applique un budget de temps recalibre (zone geante). */
        PreloadState withBudget(long ms) {
            PreloadState c = new PreloadState(this.level, ms, this.onChunkReady, this.onReady);
            c.chunks.addAll(this.chunks);
            c.total = this.total;
            c.coreTotal = this.coreTotal;
            c.coreBudgetMs = this.coreBudgetMs;
            c.ringBudgetMs = this.ringBudgetMs;
            c.forceAllowed = this.forceAllowed;
            return c;
        }
    }

    private static void preloadChunksBatched(ServerLevel level, int x0, int z0, int x1, int z1,
                                             int w, int h,
                                             int coreX0, int coreZ0, int coreX1, int coreZ1,
                                             long budgetMs, Runnable onReady) {
        preloadChunksBatched(level, x0, z0, x1, z1, w, h, coreX0, coreZ0, coreX1, coreZ1, budgetMs, null, onReady);
    }

    private static void preloadChunksBatched(ServerLevel level, int x0, int z0, int x1, int z1,
                                             int w, int h, int coreX0, int coreZ0, int coreX1, int coreZ1,
                                             long budgetMs, java.util.function.Consumer<net.minecraft.world.level.ChunkPos> onChunkReady,
                                             Runnable onReady) {
        PreloadState st = new PreloadState(level, budgetMs, onChunkReady, onReady);
        for (int ccx = x0 >> 4; ccx <= x1 >> 4; ccx++)
            for (int ccz = z0 >> 4; ccz <= z1 >> 4; ccz++) {
                // T302-F (correctif T46/T133) : coreX0..coreX1 vaut deja min-16..max+16 (les 48 chunks du SMOOTH_RING).
                // L'ancien `- 16` / `+ 16` supplementaire englobait accidentellement les 32 chunks externes de NATURALIZE_EXTRA_RING !
                boolean core = ccx >= (coreX0 >> 4) && ccx <= (coreX1 >> 4)
                        && ccz >= (coreZ0 >> 4) && ccz <= (coreZ1 >> 4);
                st.chunks.add(new long[]{ccx, ccz, core ? 1L : 0L});
                if (core) st.coreTotal++;
            }
        st.total = st.chunks.size();
        if (st.total == 0) { if (onReady != null) onReady.run(); return; }
        // T47 : zone GEOANTE (> 512 chunks, ex. Crimson Lake 783) = on ne bloque
        // plus du tout le thread serveur : budgets courts et repli synchrone
        // INTERDIT. Le repli synchrone (getChunk FULL bloquant) etait le tueur du
        // log du 23/09 : ~15 s par chunk, 2 chunks toutes les 30 s, avec des
        // « Can't keep up! 26381 ms ». Les demandes asynchrones (getChunkFuture)
        // generent e n parallele et rendent ce blocage inutile.
        boolean big = st.total > 512;
        // T52 : plus AUCUN repli synchrone, meme pour une zone normale. Un seul
        // appel bloquant coute jusqu'a ~15 s de gel sur un monde neuf (mesure in-game) :
        // il est absurde de le payer pour recuperer quelques colonnes alors que les
        // passes savent deja sauter les colonnes non chargees.
        st.forceAllowed = SYNC_FALLBACK_ALLOWED && !big;
        st.coreBudgetMs = big ? PRELOAD_CORE_BUDGET_BIG_MS : PRELOAD_CORE_BUDGET_MS;
        st.ringBudgetMs = big ? PRELOAD_RING_BUDGET_BIG_MS : PRELOAD_RING_BUDGET_MS;
        long effective = big ? Math.min(budgetMs, PRELOAD_TOTAL_BUDGET_BIG_MS) : budgetMs;
        st = st.withBudget(effective);
        deepluckyblock.util.DebugLog.structure(
                "pre-chargement : {} chunks (zone {}x{}, coeur {}) -- demandes en tache de fond, budget {} s{}"
                        + (SYNC_FALLBACK_ALLOWED ? " (repli synchrone ACTIF : -Ddlb.sync=1)" : " (T52 : aucun secours synchrone)") + "{}",
                st.total, w, h, st.coreTotal, effective / 1000,
                big ? " (zone geante : coeur " + st.coreBudgetMs / 1000 + " s + anneau "
                        + st.ringBudgetMs / 1000 + " s)" : "", "");
        preloadStep(st);
    }

    /**
     * T46 : un pas de pre-chargement, pilote par la COUVERTURE et borne par le
     * TEMPS.
     *
     * <p>Avant, la progression etait un curseur CONTIGU : il n'avançait que sur
     * des chunks consecutifs charges, donc un seul chunk capricieux (typiquement
     * dans la couronne exterieure, hors de la zone que le ChunkKeeper demandait)
     * gelait le compteur pendant des minutes alors que des centaines de chunks
     * etaient deja en memoire. On compte desormais simplement les chunks charges.
     */
    private static void preloadStep(PreloadState st) {
        deepluckyblock.util.ChunkKeeper.keep(st.level);
        deepluckyblock.util.TerrainChain.heartbeat();
        // T509 : le pre-chargement a lui aussi une deadline inter-ticks. En solo,
        // il lisait le temps REEL : une pause du jeu (menu, alt-tab) le faisait
        // expirer sans qu'un seul chunk ne soit demande, et tout le reste du
        // chantier travaillait ensuite sur un monde decharge -- exactement ce
        // qui se voit comme « le sud n'est pas fini ». Horloge de chantier.
        long now = deepluckyblock.util.ModeJeu.maintenantMs(st.level);
        long elapsed = now - st.tChantier;

        int ready = 0, coreReady = 0;
        long[] firstCoreMissing = null;
        // T301-D (R8) : borner les livraisons onChunkReady (streamLoadedChunk) a 25 ms
        // par tick pour ne jamais cumuler ~20 scans de chunks en un seul tick.
        final long streamSliceDeadline = System.nanoTime() + 48_000_000L;
        boolean streamDeferred = false;
        for (long[] c : st.chunks) {
            // T301-B (R8) : jamais de getChunkNow() brut sur un chunk potentiellement PENDING
            if (deepluckyblock.util.SafeSurface.loaded(st.level, (int) c[0], (int) c[1])) {
                ready++;
                long ck = (c[0] << 32) ^ (c[1] & 0xffffffffL);
                if (st.onChunkReady != null && !st.delivered.contains(ck)) {
                    if (System.nanoTime() < streamSliceDeadline) {
                        st.delivered.add(ck);
                        st.onChunkReady.accept(new net.minecraft.world.level.ChunkPos((int) c[0], (int) c[1]));
                    } else {
                        streamDeferred = true;
                    }
                }
                if (c[2] == 1L) coreReady++;
            } else if (c[2] == 1L && firstCoreMissing == null) {
                firstCoreMissing = c;
            }
        }
        deepluckyblock.util.DebugLog.setPhase("pre-chargement des chunks " + ready + "/" + st.total);
        if (streamDeferred) {
            TestProcedure.schedule(st.level, TestProcedure.currentTick(st.level) + 1, () -> preloadStep(st));
            return;
        }

        // T130 : `st.total` est exactement la zone que captureNaturalWater et
        // scanTrees vont lire. ChunkKeeper suit volontairement une couronne plus
        // grande pour les phases futures : attendre cette autre zone ici ajoutait
        // des secondes sans proteger les lectures immediates.
        if (ready >= st.total) {
            preloadDone(st, ready, coreReady, elapsed, true);
            return;
        }

        boolean coreDone = coreReady >= st.coreTotal
                || (elapsed >= 180L && st.coreTotal > 0 && coreReady * 4 >= st.coreTotal * 3);
        if (coreDone && st.coreDoneAtMs == 0L) st.coreDoneAtMs = now;
        boolean totalDeadline = elapsed >= st.coreBudgetMs + st.ringBudgetMs
                || elapsed >= st.budgetMs
                || (elapsed >= 450L && ready * 2 >= st.total);
        // T302-F / T304-PERF : des que le coeur SMOOTH_RING est en RAM (STRUCT5-GROUND a deja valide
        // 100% de l'emprise !), demarrer immediatement pendant que ChunkKeeper finit l'anneau externe (T82).
        boolean ringDeadline = (coreReady >= st.coreTotal && ready * 4 >= st.total * 3)
                || (coreDone && (now - st.coreDoneAtMs >= 15L || elapsed >= 180L));

        // T86 (B5) : la deadline est DURE a nouveau. Elle avait ete relachee en
        // « simple diagnostic -- on attend la couverture complete », ce qui a
        // reintroduit l'attente indeterminee : everest en jeu, 74,6 s de pre-
        // chargement (45 % des 164,3 s totales) sur une zone de 920 chunks, en
        // boucles de reports toutes les 5 s -- la « lenteur inadmissible » de B5.
        // Depuis T82, les passes de terrain ne PERDENT plus jamais une colonne
        // dont le chunk manque : elles la re-enregistrent pour chargement et la
        // traitent a son arrivee (30 s max). Tenir le pipeline entier en otage en
        // attendant le dernier chunk ne gagne donc RIEN : on demarre avec ce qui
        // est en memoire, le reste arrive en tache de fond et est rattrape.
        if (totalDeadline || ringDeadline) {
            deepluckyblock.util.DebugLog.structure(
                    "preload target exceeded: demarrage quand meme ({}/{} chunks, coeur {}/{}) -- "
                            + "le reste sera rattrape par les passes (T82), jamais perdu (T86)",
                    ready, st.total, coreReady, st.coreTotal);
            preloadDone(st, ready, coreReady, elapsed, ready >= st.total);
            return;
        }

        // Repli SYNCHRONE : reserve au COEUR, 1 chunk par tick au maximum.
        // C'est la seule zone ou attendre a de la valeur (le paste, le carve et
        // les decors y travaillent). 20 s de generation synchrone en un tick
        // etaient la cause des Watchdogs : ici le cout est borne a un chunk.
        if (st.forceAllowed && !coreDone && firstCoreMissing != null
                && elapsed >= PRELOAD_CORE_FORCE_AFTER_MS) {
            st.forced++;
            deepluckyblock.util.SafeSurface.request(st.level, (int) firstCoreMissing[0], (int) firstCoreMissing[1]);
        }

        if (now - st.lastReport >= PRELOAD_REPORT_MS) {
            st.lastReport = now;
            deepluckyblock.util.DebugLog.structure(
                    "pre-chargement : {}/{} chunks en {} s (coeur {}/{}) -- demandes en tache de fond, tick libre",
                    ready, st.total, elapsed / 1000, coreReady, st.coreTotal);
        }
        TestProcedure.schedule(st.level, TestProcedure.currentTick(st.level) + 1, () -> preloadStep(st));
    }

    private static void preloadDone(PreloadState st, int ready, int coreReady, long elapsed, boolean complete) {
        deepluckyblock.util.DebugLog.structure(
                "pre-chargement TERMINE en {} s : coeur {}/{}, zone {}/{}{}",
                elapsed / 1000.0, coreReady, st.coreTotal, ready, st.total,
                complete ? " (zone complete)"
                         : " -- " + (st.total - ready) + " chunk(s) non charges (rattrapes par les passes, T82 ; "
                           + st.forced + " chunk(s) de coeur demande(s) en tache de fond)");
        if (st.onReady != null) st.onReady.run();
    }

    /**
     * T46 : PRE-CHAUFFAGE d'une future structure. A appeler des qu'on connait la
     * position et qu'il reste du temps (typiquement les 60 s d'annonce du
     * Crimson Lake) : la zone est demandee tout de suite, donc les chunks VIERGES
     * se generent en parallele pendant que le joueur attend -- a l'heure du
     * build, prepZone n'attend plus rien.
     */
    // ==================================================================
    // T51 : PRE-CHAUFFAGE BORNE EN MEMOIRE
    // ==================================================================
    /**
     * Nombre maximal de chunks pre-chauffes. Reglable par -Ddlb.preheat=N.
     *
     * <p>POURQUOI UNE BORNE : chaque chunk genere occupe de la memoire tant que le
     * chunk system ne l'a pas decharge (~0,5 a 1 Mo). Demander les 754 chunks du
     * lac d'un seul coup a fait exploser la memoire du serveur de test (OOM avant
     * meme la fin du compte a rebours). 256 chunks suffisent a couvrir le coeur
     * d'une grosse structure pendant les 60 s d'annonce ; le reste est charge par
     * le pre-chargement borne du pipeline (12 s de coeur + 4 s d'anneau, T46/T47),
     * qui genere en parallele lui aussi.
     */
    public static final int PREHEAT_MAX_CHUNKS = Integer.getInteger("dlb.preheat", defaultPreheatCap());

    /**
     * T51 : plafond par DEFAUT, adapte a la memoire reellement disponible.
     *
     * <p>Un chunk genere occupe ~0,5 a 1 Mo tant que le chunk system ne l'a pas
     * decharge : demander 384 chunks avec un tas de 2 Go met le serveur en OOM.
     * On borne donc le pre-chauffage sur le tas de la JVM :
     * maximale du tas &gt;= 4 Go -&gt; 384 chunks, &gt;= 3 Go -&gt; 256, &gt;= 2 Go -&gt; 160,
     * sinon 64. Dans tous les cas la suite est prise en charge par le
     * pre-chargement borne du pipeline, donc rien ne casse : seul le confort de
     * la premiere seconde change.
     */
    private static int defaultPreheatCap() {
        long mb = Runtime.getRuntime().maxMemory() / (1024L * 1024L);
        if (mb >= 4096) return 384;
        if (mb >= 3072) return 256;
        if (mb >= 2048) return 160;
        return 64;
    }
    /** Chunks demandes par vague (non bloquant). */
    private static final int PREHEAT_WAVE = 16;
    /** Une vague toutes les N ticks. */
    private static final int PREHEAT_EVERY_TICKS = 5;
    /** Etat du pre-chauffage, par monde. */
    private static final java.util.Map<ServerLevel, java.util.List<long[]>> PREHEAT =
            new java.util.IdentityHashMap<>();
    private static final java.util.Map<ServerLevel, Integer> PREHEAT_CURSOR =
            new java.util.IdentityHashMap<>();

    /**
     * T46/T51 : pre-chauffe la zone pendant les 60 s d'annonce.
     *
     * <p>Les chunks sont demandes en TACHE DE FOND (getChunkFuture), du plus
     * proche du centre au plus loin, par vagues de 16 toutes les 5 ticks, et
     * plafonnes a {@link #PREHEAT_MAX_CHUNKS}. Aucun maintien en memoire, aucun
     * blocage : si le joueur bouge ou si la zone est enorme, rien ne s'effondre.
     */
    public static void warmZone(ServerLevel level, BlockPos min, BlockPos max, int ring) {
        BlockPos a = new BlockPos(min.getX() - ring, level.getMinBuildHeight(), min.getZ() - ring);
        BlockPos b = new BlockPos(max.getX() + ring, level.getMaxBuildHeight() - 1, max.getZ() + ring);
        int cx0 = a.getX() >> 4, cx1 = b.getX() >> 4, cz0 = a.getZ() >> 4, cz1 = b.getZ() >> 4;
        double mx = (min.getX() + max.getX()) / 2.0, mz = (min.getZ() + max.getZ()) / 2.0;
        int total = (cx1 - cx0 + 1) * (cz1 - cz0 + 1);

        java.util.List<long[]> list = new java.util.ArrayList<>(Math.min(total, PREHEAT_MAX_CHUNKS));
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;   // deja la
                long dx = (long) ((cx << 4) - mx), dz = (long) ((cz << 4) - mz);
                list.add(new long[]{cx, cz, dx * dx + dz * dz});
            }
        }
        list.sort((p, q) -> Long.compare(p[2], q[2]));
        int asked = Math.min(list.size(), PREHEAT_MAX_CHUNKS);
        java.util.List<long[]> sub = new java.util.ArrayList<>(list.subList(0, asked));
        PREHEAT.put(level, sub);
        PREHEAT_CURSOR.put(level, 0);
        deepluckyblock.util.DebugLog.structure(
                "pre-chauffage : {} chunk(s) demandes des maintenant sur {} (zone {}x{}, plafond memoire {}) -- "
                        + "ils se generent pendant l'annonce, en tache de fond et sans maintien en memoire ; "
                        + "le reste sera charge par le pre-chargement borne du pipeline",
                asked, total, b.getX() - a.getX() + 1, b.getZ() - a.getZ() + 1, PREHEAT_MAX_CHUNKS);
        for (int i = 0; i < 180; i++) {
            final int k = i;
            deepluckyblock.procedures.TestProcedure.schedule(level,
                    deepluckyblock.procedures.TestProcedure.currentTick(level) + k * PREHEAT_EVERY_TICKS,
                    () -> preheatStep(level));
        }
    }

    /** T51 : une vague de demandes (non bloquant). */
    private static void preheatStep(ServerLevel level) {
        java.util.List<long[]> list = PREHEAT.get(level);
        if (list == null) return;
        Integer cur = PREHEAT_CURSOR.get(level);
        int i = cur == null ? 0 : cur;
        int sent = 0;
        while (i < list.size() && sent < PREHEAT_WAVE) {
            long[] c = list.get(i++);
            if (deepluckyblock.util.SafeSurface.loaded(level, (int) c[0], (int) c[1])) continue;
            deepluckyblock.util.SafeSurface.request(level, (int) c[0], (int) c[1]);
            sent++;
        }
        PREHEAT_CURSOR.put(level, i);
        if (i >= list.size()) {
            PREHEAT.remove(level);
            PREHEAT_CURSOR.remove(level);
            deepluckyblock.util.DebugLog.structure("pre-chauffage : toutes les demandes sont parties (generation en cours en tache de fond)");
        }
    }


    // =====================================================================
    // EXECUTEUR DE PASSES LONGUES (une tranche par tick)
    // =====================================================================
    //
    // FIX (rapporte en jeu : « tout freeze, aucune nouvelle dans les logs, et ca
    // dure a l'infini » -- l'utilisateur a attendu 43 minutes avant d'arreter).
    //
    // PREUVE dans les logs fournis :
    //   16/09 05:40:11  prepZone demarre ... PUIS PLUS RIEN jusqu'a l'arret
    //                   manuel a 06:23:57 (43 min 46 s de log vide).
    //   16/09 06:35:13  idem jusqu'a l'arret a 06:57:35 (22 min 22 s).
    //   18/09 13:57:38  idem : « citadel : 113930 blocs » (STRUCT5, l.1167) puis
    //                   plus aucune ligne jusqu'a l'arret a 14:01:23.
    //
    // CAUSE : guardWaterEdges / clearWaterPockets / verifyGrassSurface /
    // cleanupZone / fixWaterNearStructure etaient des boucles SYNCHRONES sur
    // toute la zone (getHeight + getBlockState + setBlock : plusieurs millions
    // d'acces, plusieurs secondes a dizaines de secondes), executees DANS LE
    // MEME tick et SANS le moindre log avant la fin. Un seul tick avalait donc
    // tout le travail, et rien ne permettait de savoir ou ca bloquait.
    //
    // CORRECTIF : chaque passe est decoupee en tranches de quelques centaines de
    // colonnes, UNE tranche par tick (le planificateur TestProcedure reprend la
    // main entre deux tranches, donc le serveur reste reactif), et chaque passe
    // annonce son debut, sa fin et un eventuel retard de file dans le log.
    // Les blocs poses et l'ordre des operations sont STRICTEMENT identiques.

    /** Grains de colonnes : on avance par paquets de cette taille avant de regarder l'horloge. */
    // T304-FAST / T305-ULTRA-5S : releve le plafond fixe par tranche (1024 faisait dormir
    // unsnowExposedGrass/dressAndPlant pendant 44 ticks = 2,2 s pour < 15 ms CPU reel !).
    // Le vrai garde-fou MSPT reste sliceBudgetMs(level) dans ColumnPass.slice().
    private static final int BATCH_COLS = 4096;
    /**
     * Budget de temps par tranche (millisecondes). Une tranche s'arrete des
     * qu'elle l'a depasse (au grain pres) et se replanifie pour le tick suivant.
     * Le tick n'est donc jamais monopolise, mais la passe avance autant que
     * possible : une passe de 40 000 colonnes se termine en quelques secondes
     * (reparties sur le temps de jeu) au lieu de bloquer un seul tick.
     */
    // T91 (B12, consigne dev 29/09 : « faut au moins diviser les temps de paste
    // par 5 ! ») : budget de base porte de 12 a 18 ms et plafond adaptatif de
    // 24 a 32 ms. Le regulateur T9 ci-dessous LEVE TOUJOURS le pied sur un
    // serveur charge (facteur 0,5 a 0,25 au-dela de 55 mspt) : l'acceleration
    // ne joue que sur un serveur sain (facteur 1,75, soit ~31 ms/tranche).
    private static final long SLICE_BUDGET_MS = 18;
    /** Colonnes capturees d'un coup lors d'une lecture de heightmap (jamais tout d'un bloc). */
    private static final int BAND_COLUMNS = 4096;

    /**
     * BUDGET DE TRANCHE ADAPTATIF (T9).
     *
     * Une tranche de 8 ms par tick est confortable sur une machine au repos,
     * mais si le serveur est DEJA en retard (MSPT eleve : worldgen, explosion,
     * sauvegarde...), continuer a consommer 8 ms par tick aggrave le retard et
     * cree une "chaine de lags" -- un pic provoque un retard, le retard
     * provoque le pic suivant. On reduit donc le budget quand le serveur est
     * deja en difficulte, et on l'augmente quand il respire (le travail finit
     * plus vite sur une machine puissante).
     */
    private static long sliceBudgetMs(ServerLevel level) {
        double mspt = 50.0;
        try {
            // 1.21.1 : MinecraftServer#getCurrentSmoothedTickTime() renvoie le
            // MSPT lisse en millisecondes (l'ancien getAverageTickTime() a
            // disparu de l'API, tout comme getAverageTickTimeNanos qui est en ns).
            mspt = level.getServer().getCurrentSmoothedTickTime();
        } catch (Throwable ignored) { }
        // T302-C : getCurrentSmoothedTickTime() est une moyenne glissante sur 100 ticks :
        // juste apres le pre-chargement worldgen, elle restait vers 55-65 ms et bridait
        // toutes les passes (replantTrees, naturalize, balayage etendu) a 2-4 ms/tick,
        // gaspillant ~2,5 s d'attente a vide alors que la generation etait finie.
        // Conformement a R8 (18-40 ms/tick), on utilise 28 ms/tick hors surcharge aigue (>=90 ms).
        long ms = mspt >= 180.0 ? 22L : (mspt >= 120.0 ? 34L : 44L);
        return Math.max(18L, Math.min(45L, ms));
    }

    /** Etiquette unique d'une chaine terrain (nom de structure + zone). */
    static String chainTag(BlockPos min, BlockPos max) {
        return (LAST_STRUCTURE_NAME == null ? "structure?" : LAST_STRUCTURE_NAME)
                + "@" + min.getX() + "," + min.getZ();
    }

    /** Nombre de ticks pendant lesquels on accepte d'attendre la fin d'une autre chaine. */
    private static final int CHAIN_WAIT_TICKS = 20;
    private static final String CHAIN_LOG = "[DLB-CHAIN]";
    /** Au-dela de ce retard sur la file du planificateur, on previent dans le log. */
    private static final int SCHEDULER_LAG_WARN_TICKS = 200;

    /** Travail unitaire d'une passe : une colonne (x, z), ou (passe, x, z). */
    private interface ColumnAction { void run(int[] col); }

    /** Une passe longue, avancee d'une tranche par tick. */
    private static final class ColumnPass {
        final ServerLevel level;
        final String label;
        final List<int[]> cols;
        final int perSlice;
        final ColumnAction action;
        final Runnable onDone;
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)
        int cursor = 0;
        int scheduledTick = 0;
        boolean warned = false;

        ColumnPass(ServerLevel level, String label, List<int[]> cols, int perSlice,
                   ColumnAction action, Runnable onDone) {
            this.level = level; this.label = label; this.cols = cols;
            this.perSlice = perSlice; this.action = action; this.onDone = onDone;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
        }

        /** Report tant que la zone suivie n'est pas entierement chargee (borne). */
        private int deferred = 0;
        private int skippedCols = 0;
        /** T68 : colonnes anormalement couteuses (mesure + comptage). */
        private int slowCols = 0;
        private long slowColMs = 0;
        private long worstColMs = 0;
        // === T70 : colonnes REPORTEES (chunk absent) au lieu d'etre perdues ===
        // Mesure en jeu (everest, zone de 667 chunks, pre-chargement borne) :
        // 43 321 colonnes du balayage et 45 737 du hole filler n'ont PAS ete
        // traitees parce que leur chunk n'etait pas encore charge -- elles
        // etaient comptees puis jetees. Desormais elles sont gardees et
        // reprises des que le chunk arrive (l'ancien comportement perdait du
        // travail en silence, le nouveau le rattrape).
        private final java.util.List<int[]> missed = new java.util.ArrayList<>();
        private boolean recovery = false;
        private int missRetries = 0;
        /** T96 : colonnes dont l'action a leve une exception -- avant : avalees
         *  en silence, une colonne végétale cassée restait visible sans la moindre
         *  trace dans le log. */
        private int errored = 0;

        private boolean zoneReady() {
            if (deepluckyblock.util.ChunkKeeper.zoneComplete(level)) return true;
            // 60 s d'attente au lieu de 30 : le chargement est NON bloquant, laisser
            // le chunk system finir coute infiniment moins cher qu'une colonne sautee.
            if (deferred >= 1200) return true;
            if (deferred == 0 || deferred % 100 == 0) {
                deepluckyblock.util.DebugLog.structure(
                        "{} : zone pas encore entierement chargee -- tranche reportee (le chunk system charge, le serveur n'est pas bloque)",
                        label);
            }
            deferred++;
            return false;
        }

        void slice() {
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.TerrainChain.heartbeat();
            // T16 : fil rouge de phase, avec l'avancement reel de la passe.
            deepluckyblock.util.DebugLog.setPhase(label + " " + cursor + "/" + cols.size());
            // T130 : les lectures synchrones initiales sont protegees par LEUR
            // preload exact. Ici, ne pas attendre la couronne plus grande du
            // ChunkKeeper : chaque colonne absente est deja mise dans `missed`
            // puis reprise par T70/T82. Cela conserve l'exhaustivite sans barriere
            // sans rapport avec la zone propre de cette passe.
            int now = TestProcedure.currentTick(level);
            int lag = now - scheduledTick;
            if (lag >= SCHEDULER_LAG_WARN_TICKS && !warned) {
                warned = true;
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] {} : file du planificateur saturee ({} ticks de retard) "
                        + "-- la passe continue par tranches, les autres taches du mod ne sont plus "
                        + "bloquees derriere elle.", label, lag);
            }
            long sliceT0 = System.currentTimeMillis();
            long budget = sliceBudgetMs(level);

            // T70 : mode rattrapage -- on ne traite plus que les colonnes dont le
            // chunk manquait, pour ne rien perdre.
            if (recovery) {
                int recovered = 0;
                for (java.util.Iterator<int[]> it = missed.iterator(); it.hasNext(); ) {
                    int[] col = it.next();
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, col[0], col[1])) continue;
                    try { action.run(col); } catch (Throwable t) { errored++; }
                    skippedCols--;
                    recovered++;
                    it.remove();
                    if (System.currentTimeMillis() - sliceT0 >= budget) break;
                }
                // === T82 : PLUS JAMAIS DE PASSE FERMEE AVEC DES COLONNES NON TRAITEES ===
                // L'ancien arret anticipe T70b se fondait sur zoneComplete(), qui prouve
                // seulement que la FILE DE DEMANDES du ChunkKeeper est videe -- ni que le
                // chunk d'une colonne est reellement en memoire (eviction apres epinglage,
                // ticket tombe entre deux rafraichissements), ni qu'on l'a seulement DEMANDE
                // (colonne hors zone tenue : a everest le balayage couvrait un anneau
                // plus grand que la zone traquee -> 22817 colonnes fermees en l'etat, leur
                // vieux terrain (sable/dirt/stone/plantes) restait visible autour et dans
                // la structure -- visible PRECISEMENT parce que T73 ne pose plus d'air
                // exterieur). Desormais chaque colonne manquante est re-enregistree pour
                // chargement a chaque reprise (hors zone -> trackAdditionalChunk l'ajoute
                // a la zone ; epinglee mais evincee -> reRequest la redemande) et on
                // reteste jusqu'au plafond T70 ; l'attente est productive au lieu d'etre
                // abandonnee.
                if (!missed.isEmpty()) reregisterMissedColumnChunks(level, missed, label, missRetries);
                if (missed.isEmpty()) {
                    finishPass();
                } else if (++missRetries >= MAX_MISS_RETRIES) {
                    deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] {} : {} colonne(s) restent non traitees "
                                    + "(chunk jamais charge apres {} tentatives) -- le reste est termine.",
                            label, missed.size(), missRetries);
                    finishPass();
                } else {
                    scheduledTick = TestProcedure.currentTick(level) + MISS_RETRY_TICKS;
                    TestProcedure.schedule(level, scheduledTick, this::slice);
                }
                return;
            }

            while (cursor < cols.size()) {
                int next = Math.min(cursor + perSlice, cols.size());
                int stop = cursor;
                for (int i = cursor; i < next; i++) {
                    int[] col = cols.get(i);
                    stop = i + 1;
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, col[0], col[1])) { skippedCols++; missed.add(col); }
                    else { try { action.run(col); } catch (Throwable t) { errored++; } }
                    if ((i & 7) == 0 && System.currentTimeMillis() - sliceT0 >= budget) break;
                }
                cursor = stop;
                if (System.currentTimeMillis() - sliceT0 >= budget) break;
            }
            if (cursor < cols.size()) {
                scheduledTick = TestProcedure.currentTick(level) + 1;
                TestProcedure.schedule(level, scheduledTick, this::slice);
            } else if (!missed.isEmpty()) {
                // T70 : toutes les colonnes ont ete parcourues mais certaines
                // n'etaient pas chargees : on entre en rattrapage au lieu de les
                // perdre (borne par MAX_MISS_RETRIES).
                recovery = true;
                deepluckyblock.util.DebugLog.structure(
                        "{} : {} colonne(s) en attente de chunk -- reprise automatique des que la zone est chargee",
                        label, missed.size());
                scheduledTick = TestProcedure.currentTick(level) + MISS_RETRY_TICKS;
                TestProcedure.schedule(level, scheduledTick, this::slice);
            } else {
                finishPass();
            }
        }

        /** T70 : cloture de la passe (une seule fois, quel que soit le chemin). */
        private void finishPass() {
            if (!RUNNING_PASSES.remove(label)) return;
            if (skippedCols > 0) {
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] {} : {} colonnes non traitees (chunk absent) -- "
                                + "elles n'ont pas ete traitees, a relancer si le rendu le justifie",
                        label, skippedCols);
            }
            if (slowCols > 0) {
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] {} : {} colonne(s) lente(s) (> {} ms chacune, "
                                + "pire {} ms, {} ms au total) -- elles ont ete traitees, mais ce sont elles "
                                + "qui allongent les tranches",
                        label, slowCols, SLOW_COLUMN_MS, worstColMs, slowColMs);
            }
            if (errored > 0) {
                // T96 : rendu VISIBLE des colonnes cassees -- avec la position de
                // la premiere pour permettre la verification en jeu. Si le dev
                // revoit des arbres/feuillages, ce compte doit etre a 0 sur toutes
                // les passes de nettoyage ; sinon le log dit ou chercher.
                int[] first = cols.isEmpty() ? null : cols.get(0);
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] {} : {} colonne(s) ont leve une exception pendant le traitement "
                                + "-- elles peuvent rester en l'etat (premiere colonne vers x={}, z={}).",
                        label, errored, first != null ? first[0] : 0, first != null ? first[1] : 0);
            }
            // T96 : bilan COMPLET de passe (rattrapages inclus) -- fini le doute
            // « passes qui sautent » : chaque passe annonce ce qu'elle a couvert.
            deepluckyblock.util.DebugLog.structure(
                    "{} : fini ({} colonnes{}{}{}, {} ms)",
                    label, cols.size(),
                    missed.isEmpty() ? ", 0 non traitee" : ", " + missed.size() + " NON TRAITEE(S) (voir WARN)",
                    missRetries > 0 ? ", rattrapage chunk en " + missRetries + " reprise(s)" : "",
                    errored > 0 ? ", " + errored + " erreur(s) (voir WARN)" : "",
                    deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier);   // idem : duree de la passe mesuree en calcul, horloge reelle
            if (onDone != null) onDone.run();
        }
    }

    /**
     * T21 : ecart du terrain LIVRE par rapport au terrain NATUREL de reference,
     * hors emprise de la structure (plateau voulu) et hors plans d'eau.
     * Echantillonnage 1 colonne sur 4 : mesure representative et gratuite.
     */
    private static void logTerrainDelta(ServerLevel level, BlockPos min, BlockPos max) {
        int[][] ref = NATURAL_REF;
        if (ref == null) return;
        int ring = terrainRing();
        long sum = 0; int n = 0, worst = 0, worstX = 0, worstZ = 0, near = 0, over = 0;
        int digs = 0, fills = 0, worstDig = 0, worstFill = 0;
        for (int x = min.getX() - ring; x <= max.getX() + ring; x += 4) {
            for (int z = min.getZ() - ring; z <= max.getZ() + ring; z += 4) {
                int i = x - NR_X0, j = z - NR_Z0;
                if (i < 0 || j < 0 || i >= NR_W || j >= NR_H) continue;
                if (isProtected(x, z) || (x >= min.getX() && x <= max.getX()
                        && z >= min.getZ() && z <= max.getZ())
                        || StructureScatterDecor.isInsideDecor(x, z, 1)) continue;
                int surf = groundSurfaceY(level, new BlockPos.MutableBlockPos(), x, z);
                if (surf == Integer.MIN_VALUE) continue; // measure only exposed natural ground
                int delta = surf - ref[i][j];
                int d = Math.abs(delta);
                sum += d; n++;
                if (d <= 2) near++;
                if (delta > MAX_SMOOTH_RISE || delta < -MAX_SMOOTH_DROP) over++;
                if (d > worst) { worst = d; worstX = x; worstZ = z; }
                // T23 : distinction CREUSE / REMBLAYE -- la reponse directe a
                // « tu creuses encore des trous autour de la structure, WTF ! ».
                if (delta < -1) { digs++; if (-delta > worstDig) worstDig = -delta; }
                else if (delta > 1) { fills++; if (delta > worstFill) worstFill = delta; }
            }
        }
        if (n == 0) return;
        double avg = sum / (double) n;
        deepluckyblock.util.DebugLog.structure(
                "terrain final vs terrain NATUREL : ecart moyen {} blocs, maximal {} (en {},{}), "
                        + "{} % des colonnes a 2 blocs ou moins, {} colonnes au-dela de la borne (+{}/-{}) "
                        + "(echantillon de {} colonnes, emprise et plans d'eau exclus) -- dont {} colonne(s) "
                        + "CREUSEE(S) de plus de 1 bloc (pire : -{}) et {} REMBLAYEE(S) (pire : +{})",
                String.format("%.2f", avg), worst, worstX, worstZ, (100 * near) / n, over, MAX_SMOOTH_RISE, MAX_SMOOTH_DROP, n,
                digs, worstDig, fills, worstFill);
        if (avg > 6.0) {
            deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] le terrain livre s'ecarte en moyenne de {} blocs du terrain naturel "
                            + "(max {} en {},{}) : verifier le rendu, la zone a ete fortement remodelee",
                    String.format("%.2f", avg), worst, worstX, worstZ);
        }
    }

    /** Colonnes (x, z) d'un rectangle min/max, marge incluse. */
    private static List<int[]> columnsOf(BlockPos min, BlockPos max, int margin) {
        List<int[]> cols = new ArrayList<>();
        for (int x = min.getX() - margin; x <= max.getX() + margin; x++)
            for (int z = min.getZ() - margin; z <= max.getZ() + margin; z++)
                cols.add(new int[]{x, z});
        return cols;
    }

    /**
     * Demarre une passe decoupee en tranches. La premiere tranche s'execute tout
     * de suite (comportement identique a avant des le premier tick), les
     * suivantes sont planifiees une par tick.
     *
     * Garde-fou : une seule passe d'un meme type peut tourner a la fois. Les
     * passes d'eau sont relancees par plusieurs chemins (sealWaterLeaks,
     * decorate, prepZone) ; sans ce garde, chacune empilerait sa propre file.
     * Une passe etant idempotente (elle re-balaye toutes les colonnes), sauter
     * le doublon est sans effet sur le resultat.
     */
    private static void startColumnPass(ServerLevel level, String label, List<int[]> cols,
                                        int perSlice, ColumnAction action, Runnable onDone) {
        if (cols.isEmpty()) { if (onDone != null) onDone.run(); return; }
        if (!RUNNING_PASSES.add(label)) {
            deepluckyblock.util.DebugLog.structure("{} : deja en cours, doublon ignore", label);
            if (onDone != null) onDone.run();
            return;
        }
        deepluckyblock.util.DebugLog.structure("{} : debut sur {} colonnes ({} tranches)",
                label, cols.size(), (cols.size() + perSlice - 1) / perSlice);
        ColumnPass pass = new ColumnPass(level, label, cols, perSlice, action, onDone);
        pass.scheduledTick = TestProcedure.currentTick(level);
        pass.slice();
    }

    /** T70 : intervalle des reprises; 1 s limite le balayage/redemande repetes sous forte charge. */
    private static final int MISS_RETRY_TICKS = 20;
    /** T82 : budget de rattrapage borne a 90 s avant une alerte explicite de manques residuels. */
    private static final int MAX_MISS_RETRIES = 90;

    /**
     * T82 : re-enregistre chaque chunk encore manquant (pas chaque colonne) pour chargement.
     * <ul>
     *   <li>Chunk hors zone tenue ({@code trackAdditionalChunk} ouvre l'accueil)
     *       : il rejoint la file du ChunkKeeper, qui le demandera, l'epinglera,
     *       puis la passe le rattrapera.</li>
     *   <li>Chunk deja epingle mais evince de la memoire ({@code reRequest}) :
     *       nouvelle demande individuelle sans casser les futures en vol.</li>
     * </ul>
     * Journalise par grappes (toutes les 6 reprises, puis une alerte aux
     * deux tiers du plafond) pour garder les logs lisibles.
     */
    private static void reregisterMissedColumnChunks(ServerLevel level, java.util.List<int[]> missed,
                                                     String label, int retry) {
        int joinedZone = 0, reRequested = 0;
        java.util.Set<Long> seenChunks = new java.util.HashSet<>();
        for (int[] col : missed) {
            int cx = col[0] >> 4, cz = col[1] >> 4;
            long key = net.minecraft.world.level.ChunkPos.asLong(cx, cz);
            if (!seenChunks.add(key)) continue;
            if (deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, cx, cz)) joinedZone++;
            else { deepluckyblock.util.SafeSurface.reRequest(level, cx, cz); reRequested++; }
        }
        if (retry == 0 || retry % 10 == 0 || retry == MAX_MISS_RETRIES - 1) {
            deepluckyblock.util.DebugLog.structure(
                    "{} : T82 -- {} colonne(s), {} chunk(s) uniques attendent ({} ajout(s) zone, {} re-demande(s)) -- reprise {}/{}",
                    label, missed.size(), seenChunks.size(), joinedZone, reRequested, retry + 1, MAX_MISS_RETRIES);
        }
    }

    // ==================================================================
    // T71 : LECTURE PAR SECTIONS (16 blocs d'un coup)
    // ==================================================================
    /** Predicat « cette section contient au moins un bloc d'air ». */
    private static final java.util.function.Predicate<BlockState> HAS_AIR = BlockState::isAir;

    /** T71 : lecture d'un bloc par le chunk deja resolu (une recherche de chunk en moins). */
    private static BlockState readBlock(ServerLevel level, ChunkAccess chunk,
                                        BlockPos.MutableBlockPos mut, int x, int y, int z) {
        mut.set(x, y, z);
        return chunk != null ? chunk.getBlockState(mut) : level.getBlockState(mut);
    }

    /** T71 : section contenant la couche y, ou null si le chunk n'est pas disponible. */
    private static LevelChunkSection sectionAt(ChunkAccess chunk, int y) {
        if (chunk == null) return null;
        int i = chunk.getSectionIndex(y);
        if (i < 0) return null;
        LevelChunkSection[] secs = chunk.getSections();
        return (i < secs.length) ? secs[i] : null;
    }

    /** T71 : premiere couche traitee de la section qui contient y (borne par la limite). */
    private static int sectionLow(int y, int floorLimit) {
        return Math.max(floorLimit + 1, y & ~15);
    }

    /**
     * T71 : predicat « cette section peut contenir quelque chose qui interesse le
     * balayage » -- de l'air, ou un decor naturel susceptible de flotter (un bloc
     * plein ordinaire ne declenche aucun traitement). Sert a sauter 16 blocs d'un
     * coup dans les sections homogenes (sol plein, ciel vide).
     */
    private static final java.util.function.Predicate<BlockState> SWEEP_INTERESTING =
            s -> s.isAir() || isSweepableNatural(s);

    /** T68 : au-dela de ce cout, une colonne est declaree « lente » (journalisee). */
    private static final long SLOW_COLUMN_MS = 50;

    /** Libelle des passes actuellement en cours (voir startColumnPass). */
    private static final Set<String> RUNNING_PASSES = java.util.concurrent.ConcurrentHashMap.newKeySet();

    // ==================================================================
    // T-HABILL.1 : ZONE ORDONNEE PAR CHUNK + NEIGE PAR CHUNK (scaffolding)
    // ==================================================================
    // Programme d'habillage de surface (docs/GUIDE_COMPLET_TERRAIN_ET_SURFACE.md,
    // livres IV et VIII, commits 1 et 2 du plan). Ce bloc est du SCAFFOLDING :
    // rien n'est encore appele, aucun comportement ne change. Deux ecarts
    // ASSUMES par rapport au texte du guide (consignes dans le journal du
    // 27/09) : (1) pas de nouvelle classe ChunkPass -- les gardes du mod
    // (ChunkKeeper.keep, TerrainChain.heartbeat, zoneReady, reprise T70,
    // budget adaptatif) vivent dans ColumnPass/startColumnPass, qui pilotera
    // l'habillage avec la liste chunk-major ci-dessous ; (2) pas de
    // WORLD_SURFACE_WG pour l'habillage post-edition -- c'est un instantane
    // de worldgen, on garde SafeSurface (garde T7).

    /**
     * Region d'habillage ordonnee PAR CHUNK : la zone (etendue de outerRing,
     * centre-inclus) est decoupee en 256-colonnes par chunk, dans l'ordre
     * x/z croissant. Le guide motive l'ordre chunk-major par (a) la lisibilite
     * des compteurs au grappe, (b) les caches par chunk (palette D5, neige,
     * plantes sauvees) -- une action par colonne de startColumnPass y accede
     * en O(1). Jamais d'attente : un chunk absent est simplement saute (pile).
     */
    private static final class ChunkMajorZone {
        final ServerLevel level;
        final BlockPos centre;
        final int outerRing;
        final int x0, z0, x1, z1;
        private final List<int[]> chunkMajorCols = new ArrayList<>();
        private final Map<Long, List<int[]>> byChunk = new LinkedHashMap<>();

        ChunkMajorZone(ServerLevel level, BlockPos centre, BlockPos min, BlockPos max, int outerRing) {
            this.level = level; this.centre = centre; this.outerRing = outerRing;
            x0 = Math.min(centre.getX(), min.getX() - outerRing);
            z0 = Math.min(centre.getZ(), min.getZ() - outerRing);
            x1 = Math.max(centre.getX(), max.getX() + outerRing);
            z1 = Math.max(centre.getZ(), max.getZ() + outerRing);
            int cx0 = x0 >> 4, cz0 = z0 >> 4, cx1 = x1 >> 4, cz1 = z1 >> 4;
            for (int cx = cx0; cx <= cx1; cx++)
                for (int cz = cz0; cz <= cz1; cz++) {
                    // Inclure aussi les chunks encore absents : dressAndPlant les
                    // enregistre pour rattrapage; ChunkKeeper les charge en parallele.
                    // Les omettre ici les rendait invisibles aux 16+ tours suivants.
                    java.util.List<int[]> cols = new ArrayList<>(256);
                    for (int bx = 0; bx < 16; bx++)
                        for (int bz = 0; bz < 16; bz++) {
                            int x = (cx << 4) | bx, z = (cz << 4) | bz;
                            if (x < x0 || x > x1 || z < z0 || z > z1) continue;
                            int[] c = {x, z};
                            cols.add(c);
                            chunkMajorCols.add(c);
                        }
                    if (!cols.isEmpty()) byChunk.put(net.minecraft.world.level.ChunkPos.asLong(cx, cz), cols);
                }
        }

        /** Colonnes de la zone, ordre chunk-major (pour startColumnPass). */
        List<int[]> chunkMajorColumns() { return chunkMajorCols; }
        /** Découpe par chunk (cle = ChunkPos.asLong), pour les compteurs par chunk. */
        Map<Long, List<int[]>> byChunk() { return byChunk; }
        int size() { return chunkMajorCols.size(); }
        boolean isInside(int x, int z) { return x >= x0 && x <= x1 && z >= z0 && z <= z1; }
    }

    /**
     * T-HABILL.2 : neige prise une seule fois par CHUNK puis servie du cache
     * (le guide chiffre le cout de l'ancienne lecture a ~37 microsecondes par
     * colonne, soit ~1,05 s sur 28 444 colonnes -- la dette T71). Utilise
     * coldEnoughToSnow (API 1.21.1 verifiee) ; l'ile aux champignons reste
     * un cas special (biome froid sans neige). Cache memoire d'une visite :
     * invalide (clearSnowCellCache) entre deux passes d'habillage.
     */
    private static final Map<Long, Boolean> SNOWY_CELL_CACHE = new java.util.concurrent.ConcurrentHashMap<>();

    private static boolean isSnowyCell(ServerLevel level, BlockPos pos) {
        long key = net.minecraft.world.level.ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4);
        Boolean cached = SNOWY_CELL_CACHE.get(key);
        if (cached != null) return cached;
        boolean snowy;
        try {
            // T304-PERF : ne JAMAIS appeler level.getBiome(pos) sur un chunk halo/coussin non charge
            // (declenchait getChunk(BIOMES, create=true) synchrone sur le thread serveur = ~1,6 s de gel !).
            int cx = pos.getX() >> 4, cz = pos.getZ() >> 4;
            int qx = pos.getX() >> 2, qy = pos.getY() >> 2, qz = pos.getZ() >> 2;
            net.minecraft.core.Holder<net.minecraft.world.level.biome.Biome> biome;
            net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
            if (lc != null) {
                biome = lc.getNoiseBiome(qx & 3, qy, qz & 3);
            } else {
                biome = level.getChunkSource().getGenerator().getBiomeSource()
                        .getNoiseBiome(qx, qy, qz, level.getChunkSource().randomState().sampler());
            }
            snowy = !biome.is(net.minecraft.world.level.biome.Biomes.MUSHROOM_FIELDS)
                    && biome.value().coldEnoughToSnow(pos);
        } catch (Throwable t) {
            snowy = false;   // pile : jamais planter sur un biome illisible
        }
        SNOWY_CELL_CACHE.put(key, snowy);
        return snowy;
    }

    private static void clearSnowCellCache() {
        // T304-PERF : le biome d'un chunk ne change pas entre dressAndPlant et forceSnowLayerSweep ;
        // conserver SNOWY_CELL_CACHE evite ~10 000 recalculs sur le coussin d'audit.
    }

    /** T259 : photographie le taux de neige d'un chunk VIERGE (appele depuis
     *  streamLoadedChunk, avant la moindre ecriture) et invalide les
     *  voisinages qui auraient deja consomme un repli biome de ce chunk. */
    private static void primeSnowRates(ServerLevel level, int cx, int cz) {
        long key = (((long) cx) << 32) | (cz & 0xffffffffL);
        SNOW_RATE_CACHE.remove(key);          // ecrase tout repli anterieur
        snowRateCell(level, cx, cz);          // mesure vierge -> cache
    }

    // ==================================================================
    // T243 (retour client 12/10, test T242 en jeu) : NEIGE FONDUE EN
    // DEGRADE + PATCHES, et bug connu du « grass block snowy gris ».
    //
    // T254 (retour client 13/10, test T253 en jeu — consignes verbatim) :
    //  « tu as mis de la neige partout, alors que la moitié de la zone etait
    //   dans un biome non neige [...] vérifie bien quels chunks contiennent
    //   quoi EN TOP, calcule la moyenne, et la reproduis » + « spread un peu
    //   plus les gradients quand on change de type de terrain ».
    //  => DECISION PAR CONTENU REEL DESORMAIS : le taux de neige est MESURE
    //  sur les blocs du dessus de chaque chunk voisin (snowRateCell), PAS
    //  deduit du biome ; la couverture d'un chunk = interpolation bilineaire
    //  des 4 taux voisins (fondu plein chunk 16 blocs, jamais geometrique
    //  grace aux patches deterministes). Biome neigeux entoure = 100 % comme
    //  avant ; biome « moitie neige » = ~la moyenne reelle, plus de zone
    //  encadree de neige ni de chunk oublie.

    /** Voisinage neigeux RÉEL d'un chunk (une fois par chunk). [0]=N(z-), [1]=S(z+), [2]=O(x-), [3]=E(x+). */
    /** T254 : taux REEL de neige en surface d'un chunk (blocs du dessus lus
     *  reellement) : SNOW layer au-dessus du sol ou SNOW_BLOCK. Repli sur le
     *  froid du biome si le chunk est indisponible (jamais de generation). */
    private static final Map<Long, Float> SNOW_RATE_CACHE = new java.util.concurrent.ConcurrentHashMap<>();
    private static float snowRateCell(ServerLevel level, int cx, int cz) {
        long key = (((long) cx) << 32) | (cz & 0xffffffffL);
        Float cached = SNOW_RATE_CACHE.get(key);
        if (cached != null) return cached;
        BlockPos.MutableBlockPos probe = new BlockPos.MutableBlockPos();
        float rate;
        ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
        int snow = 0, valid = 0;
        if (chunk != null) {
            for (int lx : WITNESS) {
                for (int lz : WITNESS) {
                    int x = (cx << 4) + lx, z = (cz << 4) + lz;
                    int y = deepluckyblock.util.SafeSurface.height(
                            level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                    if (y < 1) continue;
                    BlockState top = readBlock(level, chunk, probe, x, y, z);
                    // T279 (meme retour client : 8 145 fondues / 2 682 verts
                    // en foret d'epiceas bordee de mer gelee) : EAU et GLACE
                    // sortent du DENOMINATEUR — la neige n'existe pas dessus
                    // en surface naturelle mesuree, les compter abaissait le
                    // taux de tout chunk cotier ou lac gele et faisait
                    // basculer le spread/fondu en « hors neige » (la cote
                    // ouest de la zone devenait un rectangle vert). Un chunk
                    // toute-glace retombe proprement sur le repli biome
                    // (mer gelee = froide -> taux 1, couverture pleine).
                    if (!top.getFluidState().isEmpty() || top.is(Blocks.ICE)
                            || top.is(Blocks.PACKED_ICE) || top.is(Blocks.BLUE_ICE)
                            || top.is(Blocks.FROSTED_ICE)) continue;
                    // T279 : descente SOUS LA CANOPEE — NO_LEAVES bute sur le
                    // HAUT DES TRONCS : en foret dense, la moitie des 16
                    // sondes lisaient un bloc de bois au sommet et comptaient
                    // « nu » le sol blanc cache en dessous. On traverse bois,
                    // feuilles, neige et air jusqu'au premier corps plein et
                    // on retient TOUTE neige rencontree en chemin (couche au
                    // sol sous les arbres comprise).
                    boolean snowCol = top.is(Blocks.SNOW) || top.is(Blocks.SNOW_BLOCK);
                    for (int guard = 0; guard < 48; guard++) {
                        boolean passThrough = top.isAir() || top.is(Blocks.SNOW)
                                || top.is(Blocks.POWDER_SNOW)
                                || top.is(net.minecraft.tags.BlockTags.LOGS)
                                || top.is(net.minecraft.tags.BlockTags.LEAVES);
                        if (!passThrough || y <= 1) break;
                        y--;
                        top = readBlock(level, chunk, probe, x, y, z);
                        if (top.is(Blocks.SNOW) || top.is(Blocks.SNOW_BLOCK)) snowCol = true;
                    }
                    if (!snowCol && readBlock(level, chunk, probe, x, y + 1, z).is(Blocks.SNOW))
                        snowCol = true;
                    valid++;
                    if (snowCol) snow++;
                }
            }
        }
        if (valid >= 6) rate = (float) snow / (float) valid;
        else rate = noiseBiomeSnowPotential(level, (cx << 4) + 8, (cz << 4) + 8);
        SNOW_RATE_CACHE.put(key, rate);
        return rate;
    }

    // ==================================================================
    // T306 : SPREAD DE NEIGE — moteur et décisions dans TerrainPrep.
    // ==================================================================
    private static final float SNOW_FULL_COVERAGE_AURA = 0.78f;
    private static final double SNOW_FIELD_RADIUS_BLOCKS = 47.0;
    private static volatile SnowSpreadField ACTIVE_SNOW_SPREAD;

    private static final class SnowSpreadField {
        final deepluckyblock.util.TerrainMother mother;
        final long seed, revision;
        final int qx0, qz0, qw, qh;
        final float[] quarter;
        final boolean allZero, allOne;

        SnowSpreadField(deepluckyblock.util.TerrainMother mother, long seed) {
            this.mother = mother;
            this.seed = seed;
            this.revision = mother.snowInputRevision();
            int hx0 = mother.snowGridMinChunkX(), hz0 = mother.snowGridMinChunkZ();
            int hw = mother.snowGridWidth(), hh = mother.snowGridHeight();
            this.qx0 = hx0 * 4; this.qz0 = hz0 * 4;
            this.qw = hw * 4; this.qh = hh * 4;
            int known = mother.knownSnowSourceChunks();
            if (known == 0 && !mother.hasSnowSources()) {
                quarter = null; allZero = false; allOne = false;
                deepluckyblock.util.DebugLog.info(LOGGER,
                        "[DLB-SNOW] champ TerrainPrep indisponible : aucun chunk source mesure (grille {}x{})",
                        hw, hh);
                return;
            }

            float[] potential = new float[hw * hh];
            float[] land = new float[hw * hh];
            boolean anyLand = false, anySource = false, allSource = true;
            int sourceChunks = 0;
            float maxSource = 0f;
            deepluckyblock.util.MotherAISnowDirector.SnowPlan plan = mother.activeAiPlan();
            for (int j = 0; j < hh; j++) {
                int cz = hz0 + j;
                for (int i = 0; i < hw; i++) {
                    int cx = hx0 + i, idx = j * hw + i;
                    float w = clamp01(mother.snowLandWeightAtChunk(cx, cz));
                    float p = clamp01(mother.snowSourceAtChunk(cx, cz));
                    if (plan != null && p > 0f) {
                        Float boost = plan.childAuraBoost().get((((long) cx) << 32) | (cz & 0xffffffffL));
                        if (boost != null) p = clamp01(p * boost);
                    }
                    land[idx] = w;
                    potential[idx] = p;
                    anyLand |= w > 0f;
                    if (w > 0f) {
                        if (p > 0f) sourceChunks++;
                        maxSource = Math.max(maxSource, p);
                        anySource |= p > 0f;
                        allSource &= p >= 0.999f && w >= 0.999f;
                    }
                }
            }
            allZero = !anySource;
            allOne = allSource && anyLand && plan == null;
            deepluckyblock.util.DebugLog.info(LOGGER,
                    "[DLB-SNOW] champ TerrainPrep : {}x{} chunks source, {} connus, {} sources terrestres, max={}; etat={}",
                    hw, hh, known, sourceChunks, String.format(java.util.Locale.ROOT, "%.3f", maxSource),
                    allZero ? "ZERO" : (allOne ? "PLEIN" : "continu"));
            if (allZero) {
                quarter = new float[qw * qh];
            } else if (allOne) {
                quarter = new float[qw * qh];
                java.util.Arrays.fill(quarter, 1f);
            } else {
                final int fHx0 = hx0, fHz0 = hz0, fHw = hw, fHh = hh;
                quarter = deepluckyblock.util.BiomeEcotoneSpread.buildScatteredSnowField(
                        seed, qx0, qz0, qw, qh, SNOW_FIELD_RADIUS_BLOCKS,
                        (wx, wz) -> {
                            int cx = Math.floorDiv(wx, 16) - fHx0;
                            int cz = Math.floorDiv(wz, 16) - fHz0;
                            if (cx < 0 || cx >= fHw || cz < 0 || cz >= fHh) return -1f;
                            return potential[cz * fHw + cx];
                        },
                        (wx, wz) -> {
                            int cx = Math.floorDiv(wx, 16) - fHx0;
                            int cz = Math.floorDiv(wz, 16) - fHz0;
                            if (cx < 0 || cx >= fHw || cz < 0 || cz >= fHh) return 0f;
                            return land[cz * fHw + cx];
                        });
            }
        }

        float density(int x, int z) {
            if (quarter == null) return -1f;
            if (allZero) return 0f;
            if (allOne) return 1f;
            double sampleX = x + 0.5, sampleZ = z + 0.5;
            double wx = deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                    seed ^ 0x6A09E667F3BCC909L, x / 22.0, z / 22.0) * 7.5
                    + deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                    seed ^ 0xBB67AE8584CAA73BL, x / 9.5, z / 9.5) * 2.8;
            double wz = deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                    seed ^ 0x3C6EF372FE94F82BL, x / 22.0 + 19.1, z / 22.0 - 13.7) * 7.5
                    + deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                    seed ^ 0xA54FF53A5F1D36F1L, x / 9.5 - 7.3, z / 9.5 + 11.9) * 2.8;
            sampleX += wx; sampleZ += wz;
            double fx = (sampleX - 2.0) * 0.25 - qx0;
            double fz = (sampleZ - 2.0) * 0.25 - qz0;
            double cx = Math.max(0.0, Math.min(qw - 1.0001, fx));
            double cz = Math.max(0.0, Math.min(qh - 1.0001, fz));
            int ix = (int) Math.floor(cx), iz = (int) Math.floor(cz);
            int ix1 = Math.min(qw - 1, ix + 1), iz1 = Math.min(qh - 1, iz + 1);
            float tx = quintic((float) (cx - ix)), tz = quintic((float) (cz - iz));
            float a = quarter[iz * qw + ix], b = quarter[iz * qw + ix1];
            float c = quarter[iz1 * qw + ix], d = quarter[iz1 * qw + ix1];
            float top = a + (b - a) * tx, bottom = c + (d - c) * tx;
            return clamp01(top + (bottom - top) * tz);
        }
    }

    private static float clamp01(float value) {
        if (!Float.isFinite(value)) return 0f;
        return Math.max(0f, Math.min(1f, value));
    }

    private static float quintic(float t) {
        t = clamp01(t);
        return t * t * t * (t * (t * 6f - 15f) + 10f);
    }

    private static SnowSpreadField snowSpreadField(
            deepluckyblock.util.TerrainMother mother, long seed) {
        if (mother == null) return null;
        long revision = mother.snowInputRevision();
        SnowSpreadField field = ACTIVE_SNOW_SPREAD;
        if (field != null && field.mother == mother && field.seed == seed && field.revision == revision)
            return field;
        synchronized (StructureTerrainPrep.class) {
            field = ACTIVE_SNOW_SPREAD;
            revision = mother.snowInputRevision();
            if (field == null || field.mother != mother || field.seed != seed || field.revision != revision) {
                field = new SnowSpreadField(mother, seed);
                // If scouting changed sources during the build, do not publish a stale field.
                if (field.revision != mother.snowInputRevision()) field = new SnowSpreadField(mother, seed);
                ACTIVE_SNOW_SPREAD = field;
            }
            return field;
        }
    }

    private static float terrainSnowDensity(deepluckyblock.util.TerrainMother mother, long seed, int x, int z) {
        SnowSpreadField field = snowSpreadField(mother, seed);
        return field == null ? -1f : field.density(x, z);
    }

    private static boolean terrainShouldPlaceSnow(
            deepluckyblock.util.TerrainMother mother, long worldSeed, long decisionSeed, int x, int z) {
        // Le champ est toujours lie a la graine du monde. decisionSeed ne sert qu'a
        // decorreler les plaques; sinon snowCoverHere alternait de graine avec
        // plantOnSection/snowInfluenceNear et reconstruisait le champ entier a chaque colonne.
        float aura = terrainSnowDensity(mother, worldSeed, x, z);
        if (aura < 0f || aura <= 0f) return false;
        if (aura >= SNOW_FULL_COVERAGE_AURA) return true;
        float t = Math.max(0f, Math.min(1f, aura / SNOW_FULL_COVERAGE_AURA));
        float probability = t * t * (3f - 2f * t);
        return deepluckyblock.util.BiomeEcotoneSpread.warpedPatchSigned(
                decisionSeed ^ 0xD217F00D5EEDL, x, z) + 0.5f < probability;
    }

    private static int terrainSnowLayers(
            deepluckyblock.util.TerrainMother mother, long seed, int x, int z) {
        float aura = terrainSnowDensity(mother, seed, x, z);
        if (aura < 0.46f) return 1;
        double drift = 0.5 * (1.0 + 0.68 * deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                seed ^ 0x9E3779B97F4A7C15L, x / 13.0, z / 13.0)
                + 0.32 * deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                seed ^ 0xBF58476D1CE4E5B9L, x / 5.5, z / 5.5));
        if (aura < 0.72f) return drift < 0.58 ? 1 : 2;
        return drift < 0.52 ? 1 : (drift < 0.71 ? 2 : 3);
    }

    /** Source locale de proximité; hors chaîne, on conserve uniquement la règle biome vanilla. */
    private static boolean snowInfluenceNear(ServerLevel level, int x, int z) {
        deepluckyblock.util.TerrainMother mother = deepluckyblock.util.TerrainMother.current();
        if (mother != null) {
            float density = terrainSnowDensity(mother, level.getSeed(), x, z);
            if (density >= 0f) return density > 0f;
        }
        return isSnowyCell(level, new BlockPos(x, 64, z));
    }

    private static boolean snowCoverHere(ServerLevel level, long seed, int x, int z) {
        // Garantie physique: eau/glace jamais enneigées; test à la colonne réelle, jamais au chunk.
        if (deepluckyblock.util.SafeSurface.columnWet(level, x, z)
                || deepluckyblock.util.SafeSurface.columnIcy(level, x, z)) return false;
        // T306 : tant que la MERE de la chaine est active, son decisionneur continu
        // prime TOUJOURS sur l'appartenance au ChunkKeeper. Le vieux test Keeper en
        // premier court-circuitait les chunks nouvellement charges ou presents dans
        // l'anneau de finition, et reimposait alors le biome en binaire par chunk :
        // c'est la couverture en blocs-carres observee au run du 27/11.
        deepluckyblock.util.TerrainMother mother = deepluckyblock.util.TerrainMother.current();
        if (mother != null) {
            long worldSeed = level.getSeed();
            if (terrainSnowDensity(mother, worldSeed, x, z) >= 0f) {
                return terrainShouldPlaceSnow(mother, worldSeed, seed, x, z);
            }
        }
        // Hors chaine active, conserver la neige vanilla du biome seulement pour
        // les chunks hors fenetre tenue; ne jamais court-circuiter le champ actif.
        if (!deepluckyblock.util.ChunkKeeper.coversChunk(level, x >> 4, z >> 4)
                && isSnowyCell(level, new BlockPos(x, 64, z))) {
            return true;
        }
        // Repli sans MERE ou avant le premier enfant source disponible.
        return isSnowyCell(level, new BlockPos(x, 64, z));
    }

    /** T257 : bruit de valeur 2D coherent (interpolation smoothstep entre
     *  cellules de 8 blocs) en [0,1) — support des congeres. */
    private static double snowDriftNoise(long seed, int x, int z) {
        final int CELL = 8;
        int gx = Math.floorDiv(x, CELL), gz = Math.floorDiv(z, CELL);
        double fx = (x - gx * CELL) / (double) CELL, fz = (z - gz * CELL) / (double) CELL;
        fx = fx * fx * (3.0 - 2.0 * fx);
        fz = fz * fz * (3.0 - 2.0 * fz);
        double v00 = driftHash01(seed, gx, gz);
        double v10 = driftHash01(seed, gx + 1, gz);
        double v01 = driftHash01(seed, gx, gz + 1);
        double v11 = driftHash01(seed, gx + 1, gz + 1);
        double lo = v00 + (v10 - v00) * fx;
        double hi = v01 + (v11 - v01) * fx;
        return lo + (hi - lo) * fz;
    }

    private static double driftHash01(long seed, int gx, int gz) {
        long h = seed ^ ((long) gx * 0x9E3779B97F4A7C15L) ^ ((long) gz * 0xC2B2AE3D27D4EB4FL);
        h ^= h >>> 33; h *= 0xff51afd7ed558ccdL; h ^= h >>> 33;
        return ((h >>> 11) & 0xFFFFFL) / 1048576.0;
    }

    /** T257 : zone courante (emprise + anneau) pendant les passes neige, pour
     *  la retombee du fondu a 0 au perimetre (cf. snowCoverHere). Positionnee
     *  par verifyGrassSurface / dressAndPlant ; null hors chaine. */
    private static BlockPos SNOW_ZONE_MIN = null;
    private static BlockPos SNOW_ZONE_MAX = null;
    private static int SNOW_ZONE_RING = 1;

    /**
     * T245 : couche de neige a EPAISSEUR VARIABLE (1, 2 ou 3 couches),
     * deterministe par colonne. Consigne client 12/10, biomes de neige :
     * « ajouter des snow carpet a differentes hauteurs » sur herbe enneigee
     * comme sur simple grass block — la neige vanilla n'est jamais plane.
     * Repartition : 55 % a 1 couche, 30 % a 2, 15 % a 3 (jamais plus :
     * le rendu reste un tapis, pas un muret).
     */
    private static BlockState snowVaried(ServerLevel level, long seed, int x, int z) {
        deepluckyblock.util.TerrainMother m303 = deepluckyblock.util.TerrainMother.current();
        if (m303 != null && terrainSnowDensity(m303, level.getSeed(), x, z) >= 0f) {
            int layers = terrainSnowLayers(m303, level.getSeed(), x, z);
            return Blocks.SNOW.defaultBlockState()
                    .setValue(BlockStateProperties.LAYERS, layers);
        }
        long h = seed ^ ((long) x * 0xA24BAED4963EE407L) ^ ((long) z * 0x9FB21C651E98DF25L);
        h ^= h >>> 33; h *= 0xC4CEB9FE1A85EC53L; h ^= h >>> 33;
        int r = (int) (((h >>> 0) % 100 + 100) % 100);
        int layers = r < 55 ? 1 : (r < 85 ? 2 : 3);
        return Blocks.SNOW.defaultBlockState()
                .setValue(BlockStateProperties.LAYERS, layers);
    }

    // ==================================================================
    // T246 : FONDU UNIVERSEL DE BORD (spec client 12/10 ~06:40)
    // ==================================================================
    // « Faut le faire tout le temps tout seul, peu importe l'environnement :
    //  on detecte le type de bloc en surface moyen dans le chunk d'apres, et
    //  on effectue un degrade de 90 a 0 % de notre bloc sol zone modifiee
    //  jusqu'au sol type detecte dans le chunk d'a cote... tout autour de la
    //  box : la bordure west qui regarde vers west devant lui, north vers
    //  le chunk au nord devant lui, etc. »
    //
    // Pour chaque colonne de l'anneau travaille (jamais l'emprise protegee) :
    //  1. cote « facing » = le depassement dominant de la boite-emprise
    //     (W/E/N/S, les coins obeissent au 45°, rien n'est rectangulaire a
    //     l'oeil puisque la probabilite suit la distance) ;
    //  2. le SOL EXTERIEUR est echantillonne 1 chunk au-dela de la bordure
    //     modifiee, DANS LA DIRECTION DU COTE (cache par segment de 16) ;
    //  3. p(notre sol) = 90 % x (1 - d/R) : colle a l'emprise -> 90 %,
    //     bord externe -> 0 % ; patches deterministes (posNoise), aucune
    //     ligne droite.
    private static final int SALT_FADE = 0x5A71;
    /** Cache (cote, segment de 16) -> bloc de sol detecte au-dela du bord. */
    private static final java.util.Map<Long, Block> OUTSIDE_SOIL_CACHE = new java.util.HashMap<>();
    /** T246 : part de notre sol colle a l'emprise (decroit lineairement
     *  jusqu'a 0 % au bord externe de l'anneau). */
    private static final float BORDER_FADE_MAX = 0.90f;

    /** Sol exterieur detecte pour ce cote/segment : 16 sondes dans le chunk
     *  situe au-dela de la bordure modifiee, suivant la normale du cote.
     *  Retourne le bloc naturel dominant, ou null si aucune sonde valide
     *  (chunk absent, eau, batiment...) : dans ce doute, garder notre sol. */
    private static Block outsideSoilForSide(ServerLevel level, BlockPos min, BlockPos max,
                                            int ring, int side, int tangent) {
        int seg = tangent >> 4;
        long key = ((long) side << 40) | ((long) seg & 0xFFFFFFFFL);
        if (OUTSIDE_SOIL_CACHE.containsKey(key)) return OUTSIDE_SOIL_CACHE.get(key);
        int ox = 0, oz = 0;   // point de depart juste au-dela du bord
        if (side == 0)      { ox = min.getX() - ring - 1; oz = seg << 4; }        // west : chunks a -X
        else if (side == 1) { ox = max.getX() + ring + 1; oz = seg << 4; }        // east : chunks a +X
        else if (side == 2) { ox = seg << 4; oz = min.getZ() - ring - 1; }        // north : chunks a -Z
        else                { ox = seg << 4; oz = max.getZ() + ring + 1; }        // south : chunks a +Z
        java.util.Map<Block, Integer> counts = new java.util.HashMap<>();
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        final int[] norm = {2, 6, 10, 14};      // 4 profondeurs dans le chunk voisin
        final int[] tang = {3, 7, 11, 15};      // 4 points le long de la bordure
        for (int n : norm) {
            for (int t : tang) {
                int px = side <= 1 ? ox + (side == 1 ? n : -n) : ox + t;
                int pz = side <= 1 ? oz + t : oz + (side == 3 ? n : -n);
                ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, px >> 4, pz >> 4);
                if (chunk == null) continue;
                int y = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, px, pz) - 1;
                if (y < 1) continue;
                BlockState s = readBlock(level, chunk, mut, px, y, pz);
                // T305-NO-ICE : INTERDICTION ABSOLUE d'utiliser ICE / PACKED_ICE / BLUE_ICE / FROSTED_ICE
                // ou la neige fine comme sol de fondu inter-chunks !
                if (!isNaturalTerrain(s) || !s.blocksMotion() || isIceFamily(s) || s.is(Blocks.SNOW)) continue;
                counts.merge(s.getBlock(), 1, Integer::sum);
            }
        }
        Block best = null; int bestN = 0;
        for (java.util.Map.Entry<Block, Integer> e : counts.entrySet())
            if (e.getValue() > bestN) { bestN = e.getValue(); best = e.getKey(); }
        OUTSIDE_SOIL_CACHE.put(key, best);
        return best;
    }

    /**
     * T246 / T305-NO-ICE / T306-ECOTONE : fondu organique du perimetre exterieur vers TOUS
     * les sols terrestres valides hors anneau (glace et eau strictement exclues !).
     * Remplace le tirage pixel 1x1 (posNoise) sur tout l'anneau par un fondu fBm Simplex
     * multi-octaves a domaine distordu sur les 20 derniers blocs de la jupe :
     *  - 100 % coherent en langues et ilots de 5 a 14 blocs (zero damier 1x1, zero coin carre) ;
     *  - si 3 cotes sont terrestres/neigeux et 1 cote est en ICE, le cote ICE a un poids 0 %
     *    et les 3 cotes terrestres assurent le fondu entrant.
     */
    private static Block borderFadePick(ServerLevel level, BlockPos min, BlockPos max,
                                        int ring, int x, int z, Block our) {
        if (our == null || isIceFamily(our.defaultBlockState())) return our;
        int dxW = Math.max(0, min.getX() - x);
        int dxE = Math.max(0, x - max.getX());
        int dzN = Math.max(0, min.getZ() - z);
        int dzS = Math.max(0, z - max.getZ());
        int dxEuc = Math.max(dxW, dxE);
        int dzEuc = Math.max(dzN, dzS);
        double dRad = Math.hypot(dxEuc, dzEuc);
        final double featherBand = Math.min(20.0, Math.max(8.0, ring * 0.45));
        double bandStart = Math.max(0.0, (double) ring - featherBand);
        if (dRad <= bandStart || dRad >= ring) return our;

        float[] sideW = {
                dxW > 0 ? (float) dxW / (float) ring : 0f,
                dxE > 0 ? (float) dxE / (float) ring : 0f,
                dzN > 0 ? (float) dzN / (float) ring : 0f,
                dzS > 0 ? (float) dzS / (float) ring : 0f
        };
        Block[] sideBlock = new Block[4];
        float validSum = 0f;
        boolean anyDiffFromOur = false;
        for (int s = 0; s < 4; s++) {
            if (sideW[s] <= 0.02f) { sideW[s] = 0f; continue; }
            Block b = outsideSoilForSide(level, min, max, ring, s, s <= 1 ? z : x);
            if (b == null || isIceFamily(b.defaultBlockState())) {
                sideW[s] = 0f; // T305 : cote glace/eau ignore -> les 3 autres cotes terrestres prennent le relais !
                continue;
            }
            sideBlock[s] = b;
            if (b != our) anyDiffFromOur = true;
            float t = Math.min(1f, sideW[s]);
            sideW[s] = t * t * (3f - 2f * t);
            validSum += sideW[s];
        }
        if (validSum <= 0f || !anyDiffFromOur) return our;

        // Selection spatialement coherente du cote exterieur dominant (aucun bruit blanc 1x1)
        long seed = level.getSeed() ^ 0x5A71306EL;
        Block extBlock = our;
        float bestSideScore = -1f;
        for (int s = 0; s < 4; s++) {
            if (sideW[s] <= 0f || sideBlock[s] == null) continue;
            float jitter = 1.0f + 0.22f * (float) deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                    seed + s * 0x9E3779B97F4A7C15L, x * 0.045, z * 0.045);
            float sc = sideW[s] * jitter;
            if (sc > bestSideScore) {
                bestSideScore = sc;
                extBlock = sideBlock[s];
            }
        }
        if (extBlock == our) return our;

        // Progression C2 quintique dans la bande externe [bandStart .. ring] : 0 -> 1 vers l'exterieur
        double u = Math.max(0.0, Math.min(1.0, (dRad - bandStart) / Math.max(1.0, featherBand)));
        double wExt = u * u * u * (u * (u * 6.0 - 15.0) + 10.0);
        double env = 4.0 * wExt * (1.0 - wExt);
        double patch = deepluckyblock.util.BiomeEcotoneSpread.warpedPatchSigned(seed ^ 0x6C8E9CF5L, x, z);
        double effExt = wExt + 0.44 * env * patch;

        // Coussin d'ecotone discontinu au coeur de la frange si les deux sols sont contrastes
        if (env > 0.72 && Math.abs(effExt - 0.5) < 0.09) {
            double meso = deepluckyblock.util.BiomeEcotoneSpread.simplex2(seed ^ 0x2F1A93B7L, x * 0.09, z * 0.09);
            Block cushion = resolveEcotoneCushionBlock(our, extBlock, meso);
            if (cushion != null) return cushion;
        }
        return effExt >= 0.5 ? extBlock : our;
    }

    /**
     * T246 : filet VISUEL final, planifie apres TOUT le pipeline (post-process
     * inclus) : le gris « dessus d'herbe neigeuse exposee » peut reapparaitre
     * via les passes tardives (correctFinalColumn, fix eau, scatter...).
     * Balayage charge-SEUL (chunk absent -> colonne saute, jamais de
     * generation), renvoyee a 2 flag petit. Retour client 12/10 : « l'anneau
     * exterieur avec la texture buggee est toujours presente ».
     */
    public static void antiGrayFinalSweep(ServerLevel level, BlockPos min, BlockPos max) {
        final int ringAll = terrainRing() + NATURALIZE_EXTRA_RING;
        int x0 = min.getX() - ringAll, x1 = max.getX() + ringAll;
        int z0 = min.getZ() - ringAll, z1 = max.getZ() + ringAll;
        final int[] fixed = {0};
        final int[] covered = {0};
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) continue;
                int surfY = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                if (surfY < 1) continue;
                BlockState s = level.getBlockState(mut.set(x, surfY, z));
                if (!s.is(Blocks.GRASS_BLOCK) || !s.getValue(BlockStateProperties.SNOWY)) continue;
                BlockState above = level.getBlockState(mut.set(x, surfY + 1, z));
                if (above.is(Blocks.SNOW)) continue;      // deja couvert : rien a faire
                if (above.isAir()) {
                    // T256 (consigne client 13/10 ~20:49 : « IF bloc de dirt
                    // neige trouve, alors on pose TOUJOURS dessus une petite
                    // couche de neige min ») : on ne DE-peint plus jamais une
                    // herbe snowy exposee a ciel ouvert — on la COUVRE d'une
                    // couche unique (le « min »).
                    level.setBlock(mut, Blocks.SNOW.defaultBlockState(), 3);
                    covered[0]++;
                } else {
                    // dessus occupe par autre chose que de la neige (tronc,
                    // dalle...) : la face serait invisible/grise — anti-gris
                    // historique conserve dans ce seul cas.
                    level.setBlock(mut.set(x, surfY, z),
                            s.setValue(BlockStateProperties.SNOWY, false), 2);
                    fixed[0]++;
                }
            }
        }
        if (covered[0] > 0 || fixed[0] > 0)
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] anti-gris final T256 : {} dirt(s) neige COUVERTE(S) d'une couche min (consigne 13/10), {} snowy en zone occupee desenneigee(s)", covered[0], fixed[0]);
    }

    // T257 : l'invalidation par ecriture du T256 est SUPPRIMEE — re-mesurer
    // un chunk APRES peinture faisait courir la couverture (la poussiere
    // posee gonflait le taux mesure -> plus de poussiere). Regle desormais :
    // taux figes depuis le debut de la chaine (clearDressingCaches en tete
    // de prepZone), symetriques par construction.

    /**
     * T245 : applique la regle degrade + patches T243 AVEC epaisseur
     * variable, OU — en cas de refus du degrade — des-neige definitivement
     * un support herbe expose. Cause racine de « l'anneau exterieur avec les
     * blocs de terre enneigee bugges, dessus gris » (client 12/10) : le
     * refus du degrade T243 ne replacait PAS la couche enlevee avant le
     * lissage, et l'herbe heritee snowy=true restait a ciel ouvert — or un
     * grass_block snowy=true SANS neige affiche un dessus SANS teinte biome
     * (gris, « bug connu » vanilla). Regle vie du mod : une herbe exposee
     * sans couche est TOUJOURS snowy=false.
     *
     * @return 1 = couche posee, 0 = emplacement occupe (rien fait),
     *         2 = refus degrade sans support a corriger (ou eau/glace),
     *         3 = refus degrade HORS contexte neigeux, herbe exposee
     *         repassee a snowy=false.
     */
    private static int placeSnowOrUnsnow(ServerLevel level, long seed, int x, int surfY, int z) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        BlockState s = level.getBlockState(mut.set(x, surfY, z));
        // T259 (consigne client 14/10 ~01:01 : « on ne spread JAMAIS la
        // glace ou l'eau ») : une colonne d'eau — ouverte ou gelee — ne
        // recoit JAMAIS de couche du fondu. Le spread ne concerne que le
        // sol ferme.
        if (s.is(Blocks.WATER) || s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE)
                || s.is(Blocks.BLUE_ICE) || s.is(Blocks.FROSTED_ICE)) return 2;
        // T285 (meme interdit, rappel client 21/10 « l'eau comme la glace ne
        // transitionnent pas ») : garde sur le support EFFECTIF — sans lui,
        // une couche deja posee sur un lac gele (neige meteo vanilla) se
        // faisait EPAISSIR ici (le test ci-dessus ne voyait que la couche
        // SNOW, pas la glace en dessous) : c'etait un des leaks du damier
        // « fondu dans la glace » vu au run T284 (screens 23.08.22/.57).
        if (snowSupportBlockKind(level, mut, x, surfY + 1, z) != 0) return 2;
        if (!level.getBlockState(mut.set(x, surfY + 1, z)).isAir()) return 0;
        if (snowCoverHere(level, seed, x, z)) {
            if (s.hasProperty(BlockStateProperties.SNOWY) && !s.getValue(BlockStateProperties.SNOWY)) {
                level.setBlock(mut.set(x, surfY, z), s.setValue(BlockStateProperties.SNOWY, true), FAST_FLAG);
            }
            level.setBlock(mut.set(x, surfY + 1, z), snowVaried(level, seed, x, z), FAST_FLAG);
            return 1;
        }
        if (s.is(Blocks.GRASS_BLOCK) && s.getValue(BlockStateProperties.SNOWY)) {
            if (snowInfluenceNear(level, x, z)) {
                level.setBlock(mut.set(x, surfY + 1, z), Blocks.SNOW.defaultBlockState(), FAST_FLAG);
                return 1;
            }
            level.setBlock(mut.set(x, surfY, z), s.setValue(BlockStateProperties.SNOWY, false), FAST_FLAG);
            return 3;
        }
        return 2;
    }

    // ==================================================================
    // T-HABILL.4 : PALETTE DE SURFACE (guide, LIVRE IV -- invariant I1)
    // ==================================================================
    // Bloc de surface dominant + sous-sol, echantillonnes AVANT toute edition
    // du terrain (pre-marrons, pre-smooth) puis CONGELES jusqu'a la fin de la
    // chaine : apres le lissage on ne lirait que de la pierre reconstruite et
    // la palette vaudrait « stone » partout. Ce commit ne fait qu'ECHANTILLONNER
    // et JOURNALISER (aucun setBlock, aucun appel d'habillage) : c'est la mesure
    // de la future passe dressAndPlant, qui s'en servira pour decider a quoi
    // ressemble le sol naturel de chaque chunk.
    // Adaptation assumee au code du guide : lectures via readBlock (T71) et
    // SafeSurface (garde T7) au lieu du getChunk brut ; le witness y4=14 reste
    // a l'interieur des bords du chunk.

    /** Palette d'un chunk : bloc de surface dominant + sous-sol associe. */
    private record SurfacePalette(Block top, Block filler, int samples, boolean confident) { }

    /** Cache par chunk (cle ChunkPos.asLong), vide entre deux chaines. */
    private static final Map<Long, SurfacePalette> PALETTE = new HashMap<>();
    /** Replis sur voisin (echantillon maigre) -- journalise : taux eleve = trop tard. */
    private static int PALETTE_FALLBACKS = 0;
    /** Temoins : grille 4x4, evite les bords du chunk (derniers biomes mixtes). */
    private static final int[] WITNESS = { 2, 6, 10, 14 };
    /** Témoins exploitables minimum pour se declarer confiant. */
    private static final int PALETTE_MIN_SAMPLES = 8;

    /** Sous-sol associe a une surface. null = sol inconnu (modde) : conserver dessous. */
    private static Block fillerFor(Block top) {
        if (top == Blocks.SAND)          return Blocks.SANDSTONE;
        if (top == Blocks.RED_SAND)      return Blocks.RED_SANDSTONE;
        if (top == Blocks.GRASS_BLOCK)   return Blocks.DIRT;
        if (top == Blocks.PODZOL)        return Blocks.DIRT;
        if (top == Blocks.MYCELIUM)      return Blocks.DIRT;
        if (top == Blocks.COARSE_DIRT)   return Blocks.DIRT;
        if (top == Blocks.MOSS_BLOCK)    return Blocks.DIRT;
        if (top == Blocks.GRAVEL)        return Blocks.STONE;
        if (top == Blocks.SNOW_BLOCK)    return Blocks.DIRT;
        return null;                      // inconnu : CONSERVER l'existant
    }

    /** Un bloc qui compte comme « sol » pour la palette. */
    private static boolean isGroundCandidate(BlockState s) {
        return s.blocksMotion() && isNaturalTerrain(s)
                && !isLog(s) && !isLeaf(s)
                && !s.is(Blocks.SNOW_BLOCK) && !isIceFamily(s);
    }

    /** Couverture a traverser sans conclure : air, eau, neige fine, vegetation. */
    private static boolean isSkippableCover(BlockState s) {
        // T508 : la neige poudree BLOQUE le mouvement, donc `!blocksMotion()` ne la
        // voyait pas : l'echantillonneur de palette s'arretait sur elle sans rien
        // conclure, et la colonne perdait son vote de sol. C'est une couverture,
        // exactement comme la neige fine deja listee.
        return s.isAir() || s.is(Blocks.WATER) || s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW)
                || isLeaf(s) || isLog(s) || !s.blocksMotion();
    }

    /**
     * Echantillonne le sol naturel d'un chunk (16 témoins, descente borne par le
     * plancher). A APPELER AVANT TOUTE EDITION. Jamais de getChunk sur un chunk
     * absent : repli grass/dirt non confiant (pile : jamais attendre).
     */
    private static SurfacePalette samplePalette(ServerLevel level, int cx, int cz) {
        long key = net.minecraft.world.level.ChunkPos.asLong(cx, cz);
        SurfacePalette cached = PALETTE.get(key);
        if (cached != null) return cached;
        if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, cx << 4, cz << 4)) {
            // T145 : un repli provisoire ne doit jamais empoisonner le cache.
            // Quand le chunk devient FULL, dressAndPlant doit pouvoir lire son vrai
            // biome/sol et fondre correctement la frontiere entre deux chunks.
            return new SurfacePalette(Blocks.GRASS_BLOCK, Blocks.DIRT, 0, false);
        }
        ChunkAccess chunk = level.getChunk(cx, cz);
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        Map<Block, Integer> tally = new HashMap<>();
        int used = 0;
        int floor = level.getMinBuildHeight() + 8;
        for (int lx : WITNESS) {
            for (int lz : WITNESS) {
                int x = (cx << 4) + lx, z = (cz << 4) + lz;
                int y = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                while (y > floor) {
                    BlockState s = readBlock(level, chunk, mut, x, y, z);
                    if (isGroundCandidate(s)) { tally.merge(s.getBlock(), 1, Integer::sum); used++; break; }
                    if (!isSkippableCover(s)) break;   // bloc non-sol et non traversable
                    y--;
                }
            }
        }
        Block top = Blocks.GRASS_BLOCK;
        int best = 0;
        for (Map.Entry<Block, Integer> e : tally.entrySet())
            if (e.getValue() > best) { best = e.getValue(); top = e.getKey(); }
        SurfacePalette pal = new SurfacePalette(top, fillerFor(top), used,
                used >= PALETTE_MIN_SAMPLES);
        PALETTE.put(key, pal);
        return pal;
    }

    /** Palette CONFIANTE la plus proche (spirale, rayon 3 chunks). Point d'entree unique. */
    private static final java.util.Map<Long, SurfacePalette> PALETTE_RESOLVED =
            new java.util.concurrent.ConcurrentHashMap<>();
    private static final SurfacePalette[] NO_DIFF_NEIGHBORS = new SurfacePalette[0];
    private static final java.util.Map<Long, SurfacePalette[]> CHUNK_NB_PALETTES =
            new java.util.concurrent.ConcurrentHashMap<>();

    private static SurfacePalette paletteAt(ServerLevel level, int cx, int cz) {
        long rKey = net.minecraft.world.level.ChunkPos.asLong(cx, cz);
        SurfacePalette cachedResolved = PALETTE_RESOLVED.get(rKey);
        if (cachedResolved != null) return cachedResolved;
        SurfacePalette p = samplePalette(level, cx, cz);
        if (p.confident()) {
            PALETTE_RESOLVED.put(rKey, p);
            return p;
        }
        // T97/C3 (rapporte en jeu : « un damier 1 chunk sable / 1 chunk dirt,
        // sans fondu ») : l'ancienne regle « premier chunk confiant dans la
        // spirale » choisissait un voisin QUELCONQUE, different d'un chunk a
        // l'autre -> alternance au chunk (5 568 replis mesures sur dragon). On
        // elit desormais la MAJORITE des palettes confiantes de l'anneau le plus
        // proche qui en possede (egalite : premiere dans l'ordre de balayage,
        // deterministe grace a LinkedHashMap). Une zone continue obtient alors
        // la meme palette de repli sur toute sa largeur -- plus de damier ; le
        // fondu interieur (pickGround/edgeP) fait le reste.
        for (int r = 1; r <= 3; r++) {
            java.util.Map<SurfacePalette, Integer> votes = new java.util.LinkedHashMap<>();
            SurfacePalette best = null; int bestCount = 0;
            for (int dx = -r; dx <= r; dx++)
                for (int dz = -r; dz <= r; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;   // anneau seul
                    SurfacePalette q = samplePalette(level, cx + dx, cz + dz);
                    if (!q.confident()) continue;
                    int c = votes.merge(q, 1, Integer::sum);
                    if (c > bestCount) { bestCount = c; best = q; }
                }
            if (best != null) {
                PALETTE_FALLBACKS++;
                PALETTE_RESOLVED.put(rKey, best);
                return best;
            }
        }
        PALETTE_RESOLVED.put(rKey, p);
        return p;   // rien de confiant a 3 chunks : on garde le defaut
    }

    /** Vide la palette en fin de chaine (avec la neige). */
    private static void clearPaletteCache() {
        PALETTE.clear();
        PALETTE_RESOLVED.clear();
        CHUNK_NB_PALETTES.clear();
        PALETTE_FALLBACKS = 0;
        clearEcotoneSurfaceCaches();
    }

    // ==================================================================
    // T306-ECOTONE : PHOTOGRAPHIE SUB-CHUNK PRE-EDITION & CONVOLUTION
    // HEXAGONALE DISPERSEE SANS GRILLE (KdotJPG CC0 + Simplex fBm 3 octaves)
    // ==================================================================
    private static final java.util.List<Block> ECOTONE_ID_TO_BLOCK = new java.util.ArrayList<>();
    private static final java.util.Map<Block, Integer> ECOTONE_BLOCK_TO_ID = new java.util.HashMap<>();
    /** Photographie 4x4 (QuartPos) du sol terrestre naturel prise AVANT toute edition. */
    private static final java.util.Map<Long, Integer> PRE_EDITION_QUART_SURFACE = new java.util.HashMap<>();
    /** Cache leger (pas 2 blocs) du sol terrestre naturel hors zone modifiee. */
    private static final java.util.Map<Long, Integer> LIVE_EXTERIOR_GROUND_CACHE = new java.util.HashMap<>();
    /** Surface 16x16 resolue par chunk (256 IDs + indicateur fastSingleBiome a l'indice 256). */
    private static final java.util.Map<Long, int[]> ECOTONE_CHUNK_SURFACE = new java.util.HashMap<>();
    private static boolean ECOTONE_SNAPSHOT_READY = false;
    private static int ECOTONE_MOD_MIN_X = 0, ECOTONE_MOD_MAX_X = -1;
    private static int ECOTONE_MOD_MIN_Z = 0, ECOTONE_MOD_MAX_Z = -1;

    private static void clearEcotoneSurfaceCaches() {
        ECOTONE_ID_TO_BLOCK.clear();
        ECOTONE_BLOCK_TO_ID.clear();
        PRE_EDITION_QUART_SURFACE.clear();
        LIVE_EXTERIOR_GROUND_CACHE.clear();
        ECOTONE_CHUNK_SURFACE.clear();
        ECOTONE_SNAPSHOT_READY = false;
        ECOTONE_MOD_MIN_X = 0; ECOTONE_MOD_MAX_X = -1;
        ECOTONE_MOD_MIN_Z = 0; ECOTONE_MOD_MAX_Z = -1;
    }

    private static long packGridKey(int gx, int gz) {
        return (((long) gx) << 32) ^ (gz & 0xFFFFFFFFL);
    }

    private static int ecotoneIdOf(Block b) {
        if (b == null || b == Blocks.AIR || b == Blocks.WATER || b == Blocks.LAVA || b == Blocks.SNOW) {
            return -1;
        }
        if (isIceFamily(b.defaultBlockState())) return -1; // T305-NO-ICE : poids strictement nul !
        Integer id = ECOTONE_BLOCK_TO_ID.get(b);
        if (id != null) return id;
        int next = ECOTONE_ID_TO_BLOCK.size();
        ECOTONE_ID_TO_BLOCK.add(b);
        ECOTONE_BLOCK_TO_ID.put(b, next);
        return next;
    }

    private static Block ecotoneBlockOf(int id) {
        if (id < 0 || id >= ECOTONE_ID_TO_BLOCK.size()) return null;
        return ECOTONE_ID_TO_BLOCK.get(id);
    }

    /**
     * T306-ECOTONE : lit le vrai sol terrestre SEC a (x, z) sans jamais plonger
     * sous l'eau ni sous la glace (ICE/WATER -> null => poids 0 dans le melangeur !),
     * et ignore la terre nue directement sous un tronc d'arbre (cicatrice sous buche).
     */
    private static Block sampleDryGroundBlockAt(ServerLevel level, ChunkAccess chunk,
                                                BlockPos.MutableBlockPos mut, int x, int z) {
        if (chunk == null) return null;
        int floor = level.getMinBuildHeight() + 8;
        int y = deepluckyblock.util.SafeSurface.height(
                level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        boolean sawLog = false;
        int steps = 0;
        while (y > floor && steps < 28) {
            steps++;
            BlockState s = readBlock(level, chunk, mut, x, y, z);
            if (s.isAir() || s.is(Blocks.SNOW)) { y--; continue; }
            if (isLog(s)) { sawLog = true; y--; continue; }
            if (isLeaf(s) || !s.blocksMotion()) { y--; continue; }
            // T305-NO-ICE : ni la glace ni un lit de lac/riviere sous l'eau ne comptent comme sol terrestre !
            if (s.is(Blocks.WATER) || s.is(Blocks.LAVA) || isIceFamily(s)) return null;
            if (s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.POWDER_SNOW)) {
                return Blocks.SNOW_BLOCK;
            }
            if (isGroundCandidate(s)) {
                if (sawLog && s.is(Blocks.DIRT)) return null; // cicatrice sous tronc : laisser parler la foret autour
                return s.getBlock();
            }
            return null;
        }
        return null;
    }

    /**
     * T306-ECOTONE : photographie sub-chunk (pas de 4 blocs = QuartPos) du sol terrestre
     * naturel AVANT la premiere edition de bloc, jusqu'a +32 blocs au-dela de outerRing.
     * Preserve les courbes exactes des biomes vanilla a l'interieur meme des chunks !
     */
    private static void capturePreEditionQuartSurface(ServerLevel level, BlockPos min, BlockPos max) {
        clearEcotoneSurfaceCaches();
        int outerRing = terrainRing() + NATURALIZE_EXTRA_RING;
        ECOTONE_MOD_MIN_X = min.getX() - outerRing;
        ECOTONE_MOD_MAX_X = max.getX() + outerRing;
        ECOTONE_MOD_MIN_Z = min.getZ() - outerRing;
        ECOTONE_MOD_MAX_Z = max.getZ() + outerRing;

        final int halo = 32;
        int qx0 = (ECOTONE_MOD_MIN_X - halo) >> 2;
        int qx1 = (ECOTONE_MOD_MAX_X + halo) >> 2;
        int qz0 = (ECOTONE_MOD_MIN_Z - halo) >> 2;
        int qz1 = (ECOTONE_MOD_MAX_Z + halo) >> 2;

        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int lastCx = Integer.MIN_VALUE, lastCz = Integer.MIN_VALUE;
        ChunkAccess chunk = null;

        for (int qx = qx0; qx <= qx1; qx++) {
            int wx = (qx << 2) + 2;
            int cx = wx >> 4;
            for (int qz = qz0; qz <= qz1; qz++) {
                int wz = (qz << 2) + 2;
                int cz = wz >> 4;
                if (cx != lastCx || cz != lastCz) {
                    lastCx = cx; lastCz = cz;
                    chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
                }
                if (chunk == null) continue;
                Block b = sampleDryGroundBlockAt(level, chunk, mut, wx, wz);
                if (b != null) {
                    int id = ecotoneIdOf(b);
                    if (id >= 0) PRE_EDITION_QUART_SURFACE.put(packGridKey(qx, qz), id);
                }
            }
        }
        ECOTONE_SNAPSHOT_READY = true;
    }

    /**
     * T306-ECOTONE : coussin ecologique discontinu entre deux sols contrastes
     * (jamais une bande continue artificielle — uniquement des poches naturelles).
     */
    private static Block resolveEcotoneCushionBlock(Block a, Block b, double mesoSigned) {
        if (a == null || b == null || a == b) return null;
        if (isIceFamily(a.defaultBlockState()) || isIceFamily(b.defaultBlockState())) return null;
        boolean grassInvolved = (a == Blocks.GRASS_BLOCK || b == Blocks.GRASS_BLOCK);
        Block other = (a == Blocks.GRASS_BLOCK) ? b : a;
        if (grassInvolved) {
            if (other == Blocks.SAND || other == Blocks.RED_SAND || other == Blocks.TERRACOTTA) {
                return Blocks.COARSE_DIRT;
            }
            if (other == Blocks.PODZOL) {
                return mesoSigned > 0.05 ? Blocks.MOSS_BLOCK : Blocks.COARSE_DIRT;
            }
            if (other == Blocks.MYCELIUM) {
                return mesoSigned > 0.0 ? Blocks.PODZOL : Blocks.COARSE_DIRT;
            }
            if (other == Blocks.GRAVEL || other == Blocks.STONE || other == Blocks.SNOW_BLOCK) {
                return Blocks.COARSE_DIRT;
            }
        }
        if ((a == Blocks.PODZOL && (b == Blocks.SAND || b == Blocks.GRAVEL || b == Blocks.STONE || b == Blocks.SNOW_BLOCK))
                || (b == Blocks.PODZOL && (a == Blocks.SAND || a == Blocks.GRAVEL || a == Blocks.STONE || a == Blocks.SNOW_BLOCK))) {
            return Blocks.COARSE_DIRT;
        }
        return null;
    }

    /** Echantillonneur de point terrestre pour la grille hexagonale dispersee (poids 0 sur ICE/WATER). */
    private static int sampleEcotoneGroundId(ServerLevel level, BlockPos.MutableBlockPos mut, int wx, int wz) {
        boolean outsideModified = !ECOTONE_SNAPSHOT_READY
                || wx < ECOTONE_MOD_MIN_X || wx > ECOTONE_MOD_MAX_X
                || wz < ECOTONE_MOD_MIN_Z || wz > ECOTONE_MOD_MAX_Z;
        if (outsideModified) {
            int hx = wx >> 1, hz = wz >> 1;
            long hKey = packGridKey(hx, hz);
            Integer cached = LIVE_EXTERIOR_GROUND_CACHE.get(hKey);
            if (cached != null) return cached;
            Integer pre = PRE_EDITION_QUART_SURFACE.get(packGridKey(wx >> 2, wz >> 2));
            if (pre != null) {
                LIVE_EXTERIOR_GROUND_CACHE.put(hKey, pre);
                return pre;
            }
            ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, wx >> 4, wz >> 4);
            if (chunk == null) return -1;
            Block b = sampleDryGroundBlockAt(level, chunk, mut, wx, wz);
            int id = (b != null) ? ecotoneIdOf(b) : -1;
            LIVE_EXTERIOR_GROUND_CACHE.put(hKey, id);
            return id;
        }
        Integer pre = PRE_EDITION_QUART_SURFACE.get(packGridKey(wx >> 2, wz >> 2));
        if (pre != null) return pre;
        // Si ce quart etait initialement sous un arbre ou l'eau, ne repli sur la palette du chunk
        // QUE si ce chunk avait de vrais echantillons terrestres confiants (evite les carres 16x16 de defaut).
        SurfacePalette raw = samplePalette(level, wx >> 4, wz >> 4);
        if (raw.confident()) return ecotoneIdOf(raw.top());
        return -1;
    }

    /**
     * T306-ECOTONE : calcule (1 seule fois par chunk !) la carte 16x16 des surfaces
     * melangees sans grille ni bruit 1x1 via BiomeEcotoneSpread.
     */
    private static int[] ecotoneChunkSurfaceAt(ServerLevel level, int cx, int cz) {
        long cKey = net.minecraft.world.level.ChunkPos.asLong(cx, cz);
        int[] cached = ECOTONE_CHUNK_SURFACE.get(cKey);
        if (cached != null) return cached;

        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        long seed = level.getSeed() ^ 0x306EC0704EL;
        int fallbackId = ecotoneIdOf(paletteAt(level, cx, cz).top());
        int[] raw256 = deepluckyblock.util.BiomeEcotoneSpread.blendChunkSurface(
                seed, cx, cz, fallbackId,
                deepluckyblock.util.BiomeEcotoneSpread.DEFAULT_SURFACE_CONFIG,
                (wx, wz) -> sampleEcotoneGroundId(level, mut, wx, wz),
                (pId, sId, meso) -> {
                    Block cushion = resolveEcotoneCushionBlock(
                            ecotoneBlockOf(pId), ecotoneBlockOf(sId), meso);
                    return cushion != null ? ecotoneIdOf(cushion) : -1;
                });

        int[] packed = new int[257];
        int first = raw256[0];
        boolean allSame = first >= 0;
        for (int i = 0; i < 256; i++) {
            int id = raw256[i];
            if (id < 0) id = fallbackId;
            packed[i] = id;
            if (id != first) allSame = false;
        }
        packed[256] = allSame ? 1 : 0;
        ECOTONE_CHUNK_SURFACE.put(cKey, packed);
        return packed;
    }

    /**
     * T-HABILL.4 (mesure seule) : echantillonne les chunks de la zone et JOURNALISE
     * la repartition des dominants. Aucun setBlock. Appele au tout debut de
     * prepZone, juste apres scanTrees -- AVANT le premier setBlock de la chaine.
     */
    private static void clearDressingCaches() {
        resetComptesCoupe();   // T515 : le bilan de coupe est par structure
        poudreeReposee = 0;    // T519 : le bilan de poudree est par structure, lui aussi
        clearPaletteCache();
        clearSnowCellCache();
        RESCUE.clear();
        rescueTotal = 0;
        OUTSIDE_SOIL_CACHE.clear();   // T246 : sols detectes hors bordure
    }

    // ==================================================================
    // T-HABILL.7 : SAUVETAGE DES PLANTES NON COUVERTES (guide, LIVRE VII)
    // ==================================================================
    // naturalize ne refait ni cactus, ni canne a sucre, ni plantes doubles
    // (tournesols, roses, pivoines), ni lichen, ni plantes moddees : elles
    // etaient detruites par le remodelage sans remplacement. Le sauvetage
    // est un INVENTAIRE (Block, quantite) par chunk, rempli au fil de
    // scanTrees (sur des blocs deja lus) puis repose a la fin de la passe
    // d'habillage, a des emplacements VALIDES — la seule validite etant
    // canSurvive, jamais une table sol↔plante ecrite a la main.

    /** Inventaire par chunk (cle ChunkPos.asLong) : espece -> quantite sauvee. */
    private static final Map<Long, Map<Block, Integer>> RESCUE = new HashMap<>();
    private static int rescueTotal = 0;
    private static final int RESCUE_MAX_PER_CHUNK = 64;
    private static final int RESCUE_MAX_TOTAL = 20_000;
    private static final int RESCUE_MAX_TRIES = 512;   // par espece et par chunk

    /** Plantes que l'ancien naturalize savait poser — exclues du sauvetage. */
    private static Set<Block> knownByNaturalize() {
        Set<Block> s = new HashSet<>();
        s.add(Blocks.SHORT_GRASS);  s.add(Blocks.TALL_GRASS);
        s.add(Blocks.FERN);          s.add(Blocks.LARGE_FERN);
        s.add(Blocks.DANDELION);     s.add(Blocks.POPPY);
        s.add(Blocks.BROWN_MUSHROOM); s.add(Blocks.RED_MUSHROOM);
        s.add(Blocks.DEAD_BUSH);
        return s;
    }

    /** Plante qui pousse sur le sol (par opposition a mur / plafond / eau). */
    private static boolean isGroundPlant(BlockState s) {
        if (!s.getFluidState().isEmpty()) return false;                  // aquatique
        if (s.is(net.minecraft.tags.BlockTags.CLIMBABLE)) return false;  // lianes, echelles
        Block b = s.getBlock();
        if (b == Blocks.SPORE_BLOSSOM || b == Blocks.HANGING_ROOTS) return false;
        if (b == Blocks.CACTUS || b == Blocks.SUGAR_CANE || b == Blocks.BAMBOO
                || b == Blocks.DEAD_BUSH || b == Blocks.SWEET_BERRY_BUSH) return true;
        if (b instanceof net.minecraft.world.level.block.DoublePlantBlock) return true;
        // Filet general, couvre les mods : une BushBlock se pose sur un sol.
        return b instanceof net.minecraft.world.level.block.BushBlock;
    }

    /** Une plante de SOL que naturalize ne sait pas refaire. */
    private static boolean isRescuable(BlockState s) {
        Block b = s.getBlock();
        if (knownByNaturalizeStatic().contains(b)) return false;      // deja couvert
        if (!isGroundPlant(s)) return false;                          // mur / plafond / eau
        // Moities HAUTES des plantes doubles : on ne compte que la moitie basse,
        // sinon chaque tournesol serait compte DEUX fois.
        if (b instanceof net.minecraft.world.level.block.DoublePlantBlock
                && s.getValue(net.minecraft.world.level.block.DoublePlantBlock.HALF)
                   == net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER)
            return false;
        return true;
    }

    private static volatile Set<Block> KNOWN_NATURALIZE = null;
    private static Set<Block> knownByNaturalizeStatic() {
        Set<Block> s = KNOWN_NATURALIZE;
        if (s == null) { s = knownByNaturalize(); KNOWN_NATURALIZE = s; }
        return s;
    }

    /** Comptabilise, avec les deux plafonds de securite. */
    private static void noteRescue(int x, int z, BlockState s) {
        if (rescueTotal >= RESCUE_MAX_TOTAL) return;
        long key = net.minecraft.world.level.ChunkPos.asLong(x >> 4, z >> 4);
        Map<Block, Integer> inv = RESCUE.computeIfAbsent(key, k -> new HashMap<>());
        int already = 0;
        for (int v : inv.values()) already += v;
        if (already >= RESCUE_MAX_PER_CHUNK) return;
        inv.merge(s.getBlock(), 1, Integer::sum);
        rescueTotal++;
    }

    /** Ordre de visite deterministe mais disperse (permutation bijective par chunk). */
    private static int scramble(int n, int cx, int cz) {
        int k = (int) (posNoise(cx, cz, 0x2C1B) * 251) | 1;   // impair -> bijection
        return (n * k + (cx * 7 + cz * 13)) & 255;
    }

    /** Pose une plante sauvee si l'emplacement la supporte (gere piles et doubles). */
    private static boolean tryPlaceRescued(ServerLevel level, BlockPos.MutableBlockPos mut,
                                           Block plant, int x, int surfY, int z) {
        mut.set(x, surfY + 1, z);
        if (!level.getBlockState(mut).isAir()) return false;
        BlockState base = plant.defaultBlockState();
        if (!base.canSurvive(level, mut)) return false;      // LA seule verification

        if (plant instanceof net.minecraft.world.level.block.DoublePlantBlock) {
            mut.set(x, surfY + 2, z);
            if (!level.getBlockState(mut).isAir()) return false;
            // FAST_FLAG (pas de mise a jour de voisinage) : sans lui, poser la
            // moitie basse declenche une mise a jour qui la casse aussitot.
            level.setBlock(mut.set(x, surfY + 1, z), base.setValue(
                    net.minecraft.world.level.block.DoublePlantBlock.HALF,
                    net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER), FAST_FLAG);
            level.setBlock(mut.set(x, surfY + 2, z), base.setValue(
                    net.minecraft.world.level.block.DoublePlantBlock.HALF,
                    net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), FAST_FLAG);
            return true;
        }

        // Plante en pile : cactus, canne a sucre, bambou. Hauteur deterministe,
        // jamais au-dela de la hauteur naturelle.
        int height = 1;
        if (plant == Blocks.CACTUS || plant == Blocks.SUGAR_CANE)
            height = 1 + (int) (posNoise(x, z, SALT_STACK) * 3);        // 1..3
        else if (plant == Blocks.BAMBOO)
            height = 2 + (int) (posNoise(x, z, SALT_STACK) * 6);        // 2..7
        for (int h = 0; h < height; h++) {
            mut.set(x, surfY + 1 + h, z);
            if (!level.getBlockState(mut).isAir()) break;
            level.setBlock(mut, base, FAST_FLAG);
        }
        return true;
    }

    /**
     * Repose les plantes sauvees d'un chunk a des emplacements VALIDES,
     * jamais a leur position d'origine (le terrain a change).
     * Le CACTUS passe en DERNIER : il casse si un bloc solide apparait a
     * cote apres sa pose (guide, section 52.2).
     */
    private static int replantRescued(ServerLevel level, int cx, int cz) {
        long key = net.minecraft.world.level.ChunkPos.asLong(cx, cz);
        Map<Block, Integer> inv = RESCUE.get(key);
        if (inv == null || inv.isEmpty()) return 0;
        List<Map.Entry<Block, Integer>> ordered = new ArrayList<>(inv.entrySet());
        ordered.sort((a, b) -> Boolean.compare(a.getKey() == Blocks.CACTUS,
                                               b.getKey() == Blocks.CACTUS));
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int placed = 0;
        for (Map.Entry<Block, Integer> e : ordered) {
            Block plant = e.getKey();
            int wanted = e.getValue();
            int tries = 0;
            for (int n = 0; n < 256 && wanted > 0 && tries < RESCUE_MAX_TRIES; n++) {
                int idx = scramble(n, cx, cz);
                int lx = idx & 15, lz = idx >> 4;
                int x = (cx << 4) + lx, z = (cz << 4) + lz;
                int surfY = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                if (surfY < 1) continue;
                tries++;
                if (tryPlaceRescued(level, mut, plant, x, surfY, z)) { wanted--; placed++; }
            }
        }
        RESCUE.remove(key);
        return placed;
    }

    /**
     * Passe de repose globale : un « colonne » synthetique par chunk porteur,
     * pilotee par startColumnPass (gardes du mod). Appelee APRES dressAndPlant,
     * donc APRES les decors disperses et les arbres replantes (ordre voulu
     * par le guide : le cactus est pose en tout dernier).
     */
    private static void replantAllRescued(ServerLevel level, Runnable onDone) {
        List<int[]> carriers = new ArrayList<>();
        for (long key : RESCUE.keySet()) {
            int cx = net.minecraft.world.level.ChunkPos.getX(key);
            int cz = net.minecraft.world.level.ChunkPos.getZ(key);
            carriers.add(new int[]{cx, cz});
        }
        if (carriers.isEmpty()) { if (onDone != null) onDone.run(); return; }
        final int[] placed = {0};
        startColumnPass(level, "repose des plantes sauvees", carriers, 8, col -> {
            placed[0] += replantRescued(level, col[0], col[1]);
        }, () -> {
            if (placed[0] > 0) deepluckyblock.util.DebugLog.structure(
                    "repose des plantes sauvees : {} replantees sur {} chunks porteurs",
                    placed[0], carriers.size());
            RESCUE.clear();
            rescueTotal = 0;
            if (onDone != null) onDone.run();
        });
    }

    /**
     * Chemin unique du couple habillage + vegetation (LIVRE IX) :
     * dressAndPlant + repose des sauvees quand le drapeau est leve ;
     * verifyGrassSurface + naturalize historiques sinon. Meme onDone.
     */
    private static void dressOrLegacy(ServerLevel level, BlockPos min, BlockPos max,
                                      boolean postPaste, Runnable onDone) {
        if (dressingEnabled()) {
            dressAndPlant(level, min, max, postPaste, () -> replantAllRescued(level, onDone));
            return;
        }
        verifyGrassSurface(level, min, max,
                () -> naturalize(level, min, max, level.getRandom(), onDone));
    }

    /**
     * T-HABILL.4 (mesure seule) : echantillonne les chunks de la zone et JOURNALISE
     * la repartition des dominants. Aucun setBlock. Appele au tout debut de
     * prepZone, juste apres scanTrees -- AVANT le premier setBlock de la chaine.
     */
    private static void sampleZonePalettes(ServerLevel level, BlockPos min, BlockPos max) {
        int ring = terrainRing() + NATURALIZE_EXTRA_RING;
        int cx0 = (min.getX() - ring) >> 4, cz0 = (min.getZ() - ring) >> 4;
        int cx1 = (max.getX() + ring) >> 4, cz1 = (max.getZ() + ring) >> 4;
        int chunks = 0, confident = 0, fallbacksBefore = PALETTE_FALLBACKS;
        Map<Block, Integer> dominants = new HashMap<>();
        for (int cx = cx0; cx <= cx1; cx++)
            for (int cz = cz0; cz <= cz1; cz++) {
                SurfacePalette p = paletteAt(level, cx, cz);
                chunks++;
                if (p.confident()) confident++;
                dominants.merge(p.top(), 1, Integer::sum);
            }
        // T306-ECOTONE : photographie sub-chunk (4x4) du sol naturel AVANT la premiere edition !
        capturePreEditionQuartSurface(level, min, max);
        if (!deepluckyblock.util.DebugLog.STRUCTURE) return;   // journal desactive : ne pas construire la ligne
        StringBuilder sb = new StringBuilder();
        dominants.entrySet().stream()
                .sorted((a, b) -> b.getValue() - a.getValue())
                .forEach(e -> sb.append(net.minecraft.core.registries.BuiltInRegistries.BLOCK
                        .getKey(e.getKey()).getPath()).append('(').append(e.getValue()).append(") "));
        deepluckyblock.util.DebugLog.structure(
                "palette : {} chunks echantillonnes, {} confiants, {} repli, {} quarts pre-edition, dominants = {}",
                chunks, confident, PALETTE_FALLBACKS - fallbacksBefore,
                PRE_EDITION_QUART_SURFACE.size(), sb.toString().trim());
    }

    // ==================================================================
    // RUNS 7-9/10 : PASS x2 puis FAIL machine-lente (everest 29,4/29,8/36,0).
    // BILAN 27/09 (tests 5-6/10, CI memes seed/coords) : dressAndPlant 0,2-0,3 s
    // par structure (budget guide 1 s), fixtures ALL PASS x4, latence des
    // structures = bruit machine (+-20 %), preload vanille 60-93 % du chrono.
    // ==================================================================
    // T-HABILL.5 : dressAndPlant -- HABILLAGE + VEGETATION EN UNE PASSE
    // ==================================================================
    // Programme du guide (docs/a-lire-guide-complet.txt, LIVRES IV a VIII).
    // Remplace verifyGrassSurface + naturalize : la DECISION se fonde sur le
    // bloc de surface REELLEMENT pose (palette echantillonnee avant edition,
    // degrade trame probabiliste en bande bordee, warping de la frontiere),
    // et la vegetation (densites de gout + canSurvive) est posee dans la MEME
    // descente de colonne.
    //
    // Cette etape livre la MACHINERIE COMPLETE, derriere un FASTFLAG
    // (dressingEnabled()). Avec le drapeau coupe, RIEN ne s'execute —
    // dressAndPlant ne sera branche en lieu et place de verifyGrassSurface +
    // naturalize qu'a l'etape suivante, apres mesure de recette (les 20
    // controles du guide, LIVRE XI).
    //
    // Adaptations assumees au texte du guide (journal du 27/09) :
    //  - pas de nouvelle classe ChunkPass : startColumnPass/ColumnPass pilote
    //    deja ChunkKeeper.keep, heartbeat, zoneReady, reprise T70, budget
    //    adaptatif — la liste chunk-major vient de ChunkMajorZone ;
    //  - pas de WORLD_SURFACE_WG (instantane worldgen) : SafeSurface ;
    //  - neige via coldEnoughToSnow (T-HABILL.2) au lieu de la chaine ;
    //  - le cri de posNoise est celui du guide, eprouve par ses mesures
    //    (moyenne 0,4985, aucun motif en bande, aucune periodicite).

    /** PALETTE_FALLBACKS lit dans le journal dressAndPlant. */
    private static int paletteFallbacksSoFar() { return PALETTE_FALLBACKS; }

    /** Drapeau de branchement de l'habillage (T-HABILL, programme du guide,
     *  v1.0 du 27/09/2026 : palette + degrade trame + warping + vegetation
     *  decidee par le sol final + sauvetage). FALSE = chemin historique intact. */
    private static boolean dressingEnabled() {
        return DRESSING_FASTFLAG;
    }
    private static final boolean DRESSING_FASTFLAG = true;

    // ---- Tramage : hash de position (guide §39, qualite mesuree) ----
    private static final int SALT_GROUND = 0x51D0;
    private static final int SALT_PLANT  = 0x91A7;
    private static final int SALT_PICK   = 0x3C29;
    private static final int SALT_STACK  = 0x7B41;
    private static final int SALT_WARP   = 0x6A19;

    /** Hash de position -> [0,1). Deterministe, sans allocation. */
    private static float posNoise(int x, int z, int salt) {
        int h = x * 0x27d4eb2d ^ z * 0x85ebca6b ^ salt * 0x165667b1;
        h ^= h >>> 15; h *= 0x2545f491; h ^= h >>> 13;
        return (h & 0x00ffffff) / (float) 0x01000000;
    }

    // ---- Degrade entre deux sols (guide §35-§36) ----
    private static final int BLEND_BAND = 5;

    /** Probabilite de prendre le voisin, selon la distance au bord. */
    private static float edgeP(int distance) {
        if (distance <= 0 || distance > BLEND_BAND) return 0f;
        return (BLEND_BAND + 1 - distance) * 0.5f / BLEND_BAND;   // 1 -> 50 %, 5 -> 10 %
    }

    // ---- Warping de la frontiere (guide §43, contrainte WARP_AMP+BLEND_BAND<=16) ----
    private static final int   WARP_CELL = 12;
    private static final float WARP_AMP  = 4.0f;

    private static float dressSmoothstep(float t) { return t * t * (3f - 2f * t); }

    /** Bruit de valeur 2D interpole -- basses frequences, sans allocation. */
    private static float dressValueNoise(int x, int z, int cell, int salt) {
        int gx = Math.floorDiv(x, cell), gz = Math.floorDiv(z, cell);
        float fx = dressSmoothstep(Math.floorMod(x, cell) / (float) cell);
        float fz = dressSmoothstep(Math.floorMod(z, cell) / (float) cell);
        float n00 = posNoise(gx,     gz,     salt), n10 = posNoise(gx + 1, gz,     salt);
        float n01 = posNoise(gx,     gz + 1, salt), n11 = posNoise(gx + 1, gz + 1, salt);
        return (n00 * (1 - fx) + n10 * fx) * (1 - fz) + (n01 * (1 - fx) + n11 * fx) * fz;
    }

    /** Distance au bord PERTURBEE : la frontiere serpente au lieu d'etre droite. */
    private static float effectiveDistance(int d, int x, int z, int salt) {
        return d - (dressValueNoise(x, z, WARP_CELL, salt) - 0.5f) * 2f * WARP_AMP;
    }

    /**
     * UN SEUL tirage sur TOUS les voisins reellement differents (guide §40).
     * Indices NOMMES dans nb (jamais ecrits a la main).
     */
    private static Block pickGround(SurfacePalette local, SurfacePalette[] nb,
                                    int x, int z, int lx, int lz) {
        // Ordre de remplissage : dx = -1..1 puis dz = -1..1, centre exclu :
        //   0 (-1,-1)   1 (-1, 0) OUEST   2 (-1,+1)
        //   3 ( 0,-1) NORD                4 ( 0,+1) SUD
        //   5 (+1,-1)   6 (+1, 0) EST     7 (+1,+1)
        final int W = 1, N = 3, S = 4, E = 6;
        float dW = effectiveDistance(lx + 1,  x, z, SALT_WARP);
        float dE = effectiveDistance(16 - lx, x, z, SALT_WARP + 1);
        float dN = effectiveDistance(lz + 1,  x, z, SALT_WARP + 2);
        float dS = effectiveDistance(16 - lz, x, z, SALT_WARP + 3);
        float pWest  = nb[W] != null ? edgeP(Math.round(dW)) : 0f;
        float pEast  = nb[E] != null ? edgeP(Math.round(dE)) : 0f;
        float pNorth = nb[N] != null ? edgeP(Math.round(dN)) : 0f;
        float pSouth = nb[S] != null ? edgeP(Math.round(dS)) : 0f;
        float total = pWest + pEast + pNorth + pSouth;
        if (total <= 0f) return local.top();
        if (total > 1f) {                       // coin : renormalisation
            pWest /= total; pEast /= total; pNorth /= total; pSouth /= total;
            total = 1f;
        }
        float r = posNoise(x, z, SALT_GROUND);
        if (r < pWest)                   return nb[W].top();
        if (r < pWest + pEast)           return nb[E].top();
        if (r < pWest + pEast + pNorth)  return nb[N].top();
        if (r < total)                   return nb[S].top();
        return local.top();
    }

    // ---- Vegetation ordinaire & colonies botaniques coherentes (guide §45-§47 + T306-ECOTONE) ----

    /** Table de GOUT : quantite de vegetation par sol final. 0,00 = jamais deviner. */
    private static float densityFor(Block ground) {
        if (ground == Blocks.GRASS_BLOCK) return 0.30f;
        if (ground == Blocks.MOSS_BLOCK)  return 0.26f;
        if (ground == Blocks.PODZOL)      return 0.20f;
        if (ground == Blocks.MYCELIUM)    return 0.15f;
        if (ground == Blocks.COARSE_DIRT) return 0.10f;
        if (ground == Blocks.SAND)        return 0.02f;
        if (ground == Blocks.RED_SAND)    return 0.02f;
        return 0f;   // gravier, neige, inconnu : rien — ne jamais deviner
    }

    /** Table de GOUT : lesquelles, par sol final. null = rien ici. */
    private static BlockState pickPlant(Block ground, float r, float colony) {
        if (ground == Blocks.GRASS_BLOCK) {
            if (r < 0.44f) return Blocks.SHORT_GRASS.defaultBlockState();
            if (r < 0.58f) return Blocks.FERN.defaultBlockState();
            if (r < 0.69f) return Blocks.TALL_GRASS.defaultBlockState();
            if (r < 0.77f) return Blocks.LARGE_FERN.defaultBlockState();
            // T185 + T306-ECOTONE : les fleurs sont regroupees en colonies botaniques
            // coherentes (~11 blocs via BiomeEcotoneSpread.flowerColonySelector) au lieu
            // d'un melange chaotique de 9 especes differentes sur 9 blocs adjacents.
            if (colony < 0.16f) return Blocks.DANDELION.defaultBlockState();
            if (colony < 0.31f) return Blocks.POPPY.defaultBlockState();
            if (colony < 0.43f) return Blocks.OXEYE_DAISY.defaultBlockState();
            if (colony < 0.55f) return Blocks.AZURE_BLUET.defaultBlockState();
            if (colony < 0.67f) return Blocks.CORNFLOWER.defaultBlockState();
            if (colony < 0.77f) return Blocks.ALLIUM.defaultBlockState();
            if (colony < 0.86f) return Blocks.RED_TULIP.defaultBlockState();
            if (colony < 0.94f) return Blocks.BLUE_ORCHID.defaultBlockState();
            return Blocks.LILY_OF_THE_VALLEY.defaultBlockState();
        }
        if (ground == Blocks.MOSS_BLOCK) {
            if (r < 0.48f) return Blocks.SHORT_GRASS.defaultBlockState();
            if (r < 0.78f) return Blocks.FERN.defaultBlockState();
            if (r < 0.90f) return Blocks.TALL_GRASS.defaultBlockState();
            return colony < 0.5f ? Blocks.AZURE_BLUET.defaultBlockState()
                                 : Blocks.OXEYE_DAISY.defaultBlockState();
        }
        if (ground == Blocks.PODZOL) {
            if (r < 0.50f) return Blocks.FERN.defaultBlockState();
            if (r < 0.78f) return Blocks.LARGE_FERN.defaultBlockState();
            return Blocks.BROWN_MUSHROOM.defaultBlockState();
        }
        if (ground == Blocks.COARSE_DIRT) {
            if (r < 0.55f) return Blocks.SHORT_GRASS.defaultBlockState();
            if (r < 0.82f) return Blocks.FERN.defaultBlockState();
            return Blocks.DEAD_BUSH.defaultBlockState();
        }
        if (ground == Blocks.MYCELIUM)
            return colony < 0.52f ? Blocks.BROWN_MUSHROOM.defaultBlockState()
                                  : Blocks.RED_MUSHROOM.defaultBlockState();
        if (ground == Blocks.SAND || ground == Blocks.RED_SAND)
            return Blocks.DEAD_BUSH.defaultBlockState();
        return null;
    }

    /**
     * Pose une plante ordinaire si le sol final l'accepte ; la validite est
     * tranchee par canSurvive (jamais par une table sol↔plante, guide §46).
     * T306-ECOTONE : densite modulee en clairieres/bosquets naturels (Simplex fBm)
     * et especes florales regroupees en colonies coherentes.
     */
    private static boolean plantOn(ServerLevel level, BlockPos.MutableBlockPos mut,
                                   int x, int surfY, int z, Block ground, long vegSeed,
                                   float densityScale) {
        float baseDensity = densityFor(ground);
        if (baseDensity <= 0f) return false;
        float clump = deepluckyblock.util.BiomeEcotoneSpread.vegetationClumpFactor(vegSeed, x, z);
        float snowTaper = 1.0f;
        deepluckyblock.util.TerrainMother m306 = deepluckyblock.util.TerrainMother.current();
        if (m306 != null) {
            float sd = terrainSnowDensity(m306, level.getSeed(), x, z);
            if (sd > 0.05f) snowTaper = Math.max(0.22f, 1.0f - 0.65f * sd);
        }
        float target = baseDensity * Math.max(0f, Math.min(1.35f, densityScale * clump * snowTaper));
        if (posNoise(x, z, SALT_PLANT) > target) return false;
        float colony = deepluckyblock.util.BiomeEcotoneSpread.flowerColonySelector(vegSeed, x, z);
        BlockState plant = pickPlant(ground, posNoise(x, z, SALT_PICK), colony);
        if (plant == null) return false;
        mut.set(x, surfY + 1, z);
        if (!level.getBlockState(mut).isAir()) return false;
        if (!plant.canSurvive(level, mut)) return false;
        if (plant.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
            BlockPos lower = mut.immutable();
            BlockPos upper = lower.above();
            if (!level.getBlockState(upper).isAir()) return false;
            net.minecraft.world.level.block.DoublePlantBlock.placeAt(level, plant, lower, FAST_FLAG);
        } else {
            level.setBlock(mut, plant, FAST_FLAG);
        }
        return true;
    }

    /** Couche de neige au-dessus de la surface, si le biome est enneige.
     *  T245 : epaisseur variable (1-3 couches) au lieu d'une couche plane. */
    private static void applySnowLayer(ServerLevel level, BlockPos.MutableBlockPos mut,
                                       int x, int surfY, int z) {
        mut.set(x, surfY + 1, z);
        if (level.getBlockState(mut).isAir())
            level.setBlock(mut, snowVaried(level, level.getSeed(), x, z), FAST_FLAG);
    }

    // ---- Passe principale ----

    /**
     * HABILLAGE + VEGETATION en UNE passe par colonne (guide §61),
     * pilote par startColumnPass (gardes du mod) sur la liste chunk-major.
     *
     * @return la passe ; appelee SEULEMENT si dressingEnabled().
     */
    /**
     * T92 (B13) : TRUE si une colonne PROTEGEE (emprise de la structure) est en
     * fait restee A CIEL OUVERT au-dessus d'un sol NATUREL — donc habillable
     * (dressAndPlant) et plantable (replantTrees).
     *
     * <p>Cause racine du « tu as oublie de remettre de la terre sur le dessus
     * du terrain original / de replanter arbres, plantes, vegetations »
     * (crimsonlake, 29/09) : le ras du footprint est EXCLUSIF (stone exposee
     * partout) et le lac de crimson ne couvre qu'une fraction de son enorme
     * rectangle (243 x 292) : tout le reste du rectangle restait nu et sans
     * vegetation, parce que l'emprise protegee etait entierement sautee par
     * dressAndPlant et replantTrees.
     *
     * <p>Discriminant, sans generation de chunk :
     * <ol>
     *   <li>{@code mb} = plus haut bloqueur (hors feuilles). Si ce bloc n'est
     *       PAS un terrain naturel (planches, brique, vitre...), la colonne
     *       porte de la STRUCTURE -> false ;</li>
     *   <li>tous les blocs entre {@code mb} et le sommet WORLD_SURFACE doivent
     *       etre de l'air, de la vegetation ou de la neige fine ; un bloc
     *       d'eau (lac reel) ou tout autre masse -> false.</li>
     * </ol>
     */
    private static boolean footprintColumnDressable(ServerLevel level, ChunkAccess chunk,
                                                    BlockPos.MutableBlockPos mut, int x, int z) {
        int mb = deepluckyblock.util.SafeSurface.height(
                level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        if (mb < 1) return false;
        // T304 : descendre sous une eventuelle souche naturelle d'1-2 buches ou couche de neige
        int gY = mb;
        for (int step = 0; step < 3 && gY > 1; step++) {
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, gY, z))) return false;
            BlockState gs = readBlock(level, chunk, mut, x, gY, z);
            if (isSurfaceDecor(gs) || gs.isAir()) { gY--; continue; }
            break;
        }
        BlockState ground = readBlock(level, chunk, mut, x, gY, z);
        if (!isNaturalTerrain(ground) || !ground.blocksMotion()) return false;
        int ws = Math.min(mb + 48,
                deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) - 1);
        for (int y = gY + 1; y <= ws; y++) {
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, y, z))) return false;
            BlockState s = readBlock(level, chunk, mut, x, y, z);
            if (s.isAir() || isSurfaceDecor(s) || s.is(Blocks.SNOW)) continue;
            return false;   // eau, decor construit, structure : pas une colonne a habiller
        }
        return true;
    }

    private static boolean plantOnSection(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk lc,
                                          BlockPos.MutableBlockPos mut, long[] chunkMask,
                                          int x, int surfY, int z, Block ground, long vegSeed,
                                          float densityScale) {
        float baseDensity = densityFor(ground);
        if (baseDensity <= 0f) return false;
        float clump = deepluckyblock.util.BiomeEcotoneSpread.vegetationClumpFactor(vegSeed, x, z);
        float snowTaper = 1.0f;
        deepluckyblock.util.TerrainMother m306 = deepluckyblock.util.TerrainMother.current();
        if (m306 != null) {
            float sd = terrainSnowDensity(m306, level.getSeed(), x, z);
            if (sd > 0.05f) snowTaper = Math.max(0.22f, 1.0f - 0.65f * sd);
        }
        float target = baseDensity * Math.max(0f, Math.min(1.35f, densityScale * clump * snowTaper));
        if (posNoise(x, z, SALT_PLANT) > target) return false;
        float colony = deepluckyblock.util.BiomeEcotoneSpread.flowerColonySelector(vegSeed, x, z);
        BlockState plant = pickPlant(ground, posNoise(x, z, SALT_PICK), colony);
        if (plant == null) return false;
        mut.set(x, surfY + 1, z);
        if (lc != null) {
            if (!lc.getBlockState(mut).isAir()) return false;
            if (!plant.canSurvive(level, mut)) return false;
            if (plant.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) {
                if (surfY + 2 >= level.getMaxBuildHeight() - 1) return false;
                if (!lc.getBlockState(mut.set(x, surfY + 2, z)).isAir()) return false;
                BlockState lower = plant.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF,
                        net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
                BlockState upper = plant.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF,
                        net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER);
                setPaletteBlockInChunk(level, lc, x, surfY + 1, z, lower, chunkMask);
                setPaletteBlockInChunk(level, lc, x, surfY + 2, z, upper, chunkMask);
            } else {
                setPaletteBlockInChunk(level, lc, x, surfY + 1, z, plant, chunkMask);
            }
            return true;
        }
        return plantOn(level, mut, x, surfY, z, ground, vegSeed, densityScale);
    }

    /**
     * T507 : les chunks d'une colonne et de son halo, tels que la zone d'habillage
     * les definit -- et dont le chargement MANQUE.
     *
     * <p>Run du 29/11 (2e passe T506) : la repeinture a de nouveau abandonne
     * 50408 colonnes « z 336..513 » avec « 0 en attente, chargeur au repos ».
     * T506 avait rendu visibles les chunks EPINGLES absents ; il restait un trou
     * plus bete : {@code ChunkKeeper.track()} ne fait QUE ETENDRE un rectangle.
     * Si une colonne de l'habillage tombe hors de ce rectangle, son chunk n'est
     * ni epingle, ni en attente, ni demande -- il sort donc du monde de
     * ChunkKeeper, et le keeper n'a strictement rien a dire sur lui. C'est ce
     * troisieme cas que cette methode rend visible : les chunks que PERSONNE ne
     * tient et qui manquent.
     */
    private static java.util.List<long[]> missingHaloChunks(ServerLevel level, int x, int z, int halo) {
        java.util.List<long[]> out = new java.util.ArrayList<>(9);
        int cx0 = (x - halo) >> 4, cx1 = (x + halo) >> 4;
        int cz0 = (z - halo) >> 4, cz1 = (z + halo) >> 4;
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) continue;
                out.add(new long[]{cx, cz});
            }
        }
        return out;
    }

    /**
     * T507 : DEMANDE EXPLICITE DU CHUNK D'UNE COLONNE QUI VIENT D'ECHOUER.
     *
     * <p>Un chunk hors de la zone tenue n'est jamais demande par ChunkKeeper --
     * il ne le connait pas. Quand une colonne de l'habillage a ete sautee faute
     * de chunk, on demande donc son chunk NOUS-MEMES, et on l'ajoute a la zone
     * pour que les tours suivants le suivent. Sans ca, le rattrapage attend un
     * chunk que personne n'a jamais demande : exactement les 50408 colonnes du
     * run du 29/11.
     */
    private static boolean demanderChunkDeColonne(ServerLevel level, int x, int z) {
        boolean auKeeper = false;
        int cx = x >> 4, cz = z >> 4;
        // trackAdditionalChunk ajoute a `pending` si la zone ne le connait pas ; il
        // rend false quand elle le connait deja (epingle ou en attente).
        if (deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, cx, cz)) {
            // Nouveau pour le keeper : il passera dans `pending` au prochain keep().
            // On ne l'appelle PAS ici -- keep() balaie toute la zone, l'appeler
            // pour chaque colonne couterait des milliers de balayages par tour.
            auKeeper = true;
        } else {
            // Connu mais absent : c'est un epingle evince, T506 le redemande.
            deepluckyblock.util.SafeSurface.reRequest(level, cx, cz);
        }
        // true : le chunk vient d'entrer dans la zone, il faut un balayage keep()
        // pour qu'il passe de `pending` a une demande. L'appelant en fait UN SEUL
        // pour tout son paquet -- keep() balaie la zone entiere.
        return auKeeper;
    }

    /**
     * T507 : COMPTER, PARMI LES CHUNKS DES COLONNES MANQUEES, CEUX QUI SONT EN
     * MEMOIRE ET CEUX QUI MANQUENT -- ET DIRE SI LA ZONE EST ENCORE TENUE.
     *
     * <p>POURQUOI CE DIAGNOSTIC. Les deux runs du 29/11 ont accuse la meme
     * chose : « 50408 colonne(s) NON HABILLEES ... (0 en attente, chargeur au
     * repos) ». Cette phrase est un cul-de-sac : elle affirme que rien ne
     * manque et que rien ne travaille, donc elle n'oriente vers AUCUNE cause.
     * Il faut nommer l'etat du monde, pas seulement celui du keeper.
     *
     * <p>Trois reponses possibles, trois causes differentes :
     * <ul>
     *   <li>zone NON tenue : le pipeline a rendu la zone, les chunks se sont
     *       decharges -> c'est la panne (garde-fou de duree de keep()).</li>
     *   <li>zone tenue et chunks PRESENTS : le chunk est en memoire, c'est la
     *       LECTURE de la colonne qui echoue (section ou palette).</li>
     *   <li>zone tenue et chunks ABSENTS : la demande n'aboutit pas.</li>
     * </ul>
     * Sans cette ligne, le prochain run repartirait encore sur une fausse piste.
     */
    private static String etatDesManques(ServerLevel level, List<int[]> manques) {
        java.util.Set<Long> vus = new java.util.HashSet<>();
        int presents = 0, absents = 0;
        for (int[] col : manques) {
            int cx = col[0] >> 4, cz = col[1] >> 4;
            if (!vus.add(net.minecraft.world.level.ChunkPos.asLong(cx, cz))) continue;
            if (deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) presents++;
            else absents++;
        }
        return "zone tenue " + (deepluckyblock.util.ChunkKeeper.held(level) ? "OUI" : "NON")
                + ", " + vus.size() + " chunk(s) distinct(s) : " + presents
                + " en memoire, " + absents + " absent(s)";
    }

    /**
     * T507 : DEMANDER (OU RE-DEMANDER) LES CHUNKS DES COLONNES MANQUEES.
     *
     * <p>Le premier tour demande, comme avant. Les tours suivants sont le vrai
     * sujet : si des colonnes manquent encore alors que la file d'attente du
     * keeper est vide, ce n'est PAS que les chunks vont arriver -- c'est qu'ils
     * ont ete demandes puis decharges, ou que leur demande s'est perdue. Une
     * attente passive ne les ramene jamais. On re-demande donc, comme le fait
     * deja ChunkKeeper pour ses chunks epingles (T506), mais ici pour les chunks
     * de colonnes, y compris ceux qui sortent de la zone tenue.
     *
     * <p>Le debit est borne par {@link #DRESS_DEMANDES_PAR_TOUR} : les colonnes
     * sont en ordre chunk-major, donc 256 colonnes consecutives partagent UN
     * chunk. Compter les colonnes demanderait ~2 chunks par tour et rendrait le
     * rattrapage illusoire.
     *
     * @param tour numero du tour de rattrapage (0 = premiere passe)
     * @return nombre de chunks demandes
     */
    private static int demanderChunksManquants(ServerLevel level, List<int[]> manques, int tour) {
        int demandes = 0;
        boolean balayage = false;
        java.util.Set<Long> vus = new java.util.HashSet<>();
        for (int k = 0; k < manques.size() && demandes < DRESS_DEMANDES_PAR_TOUR; k++) {
            int[] col = manques.get(k);
            int cx = col[0] >> 4, cz = col[1] >> 4;
            if (!vus.add(net.minecraft.world.level.ChunkPos.asLong(cx, cz))) continue;
            if (tour > 0) {
                // Les tours suivants ne peuvent pas se contenter d'attendre : le
                // chunk a deja ete demande une fois et n'est pas la.
                balayage |= demanderChunkDeColonne(level, col[0], col[1]);
                deepluckyblock.util.SafeSurface.reRequest(level, cx, cz);
            } else {
                balayage |= demanderChunkDeColonne(level, col[0], col[1]);
            }
            demandes++;
        }
        if (balayage) deepluckyblock.util.ChunkKeeper.keep(level);
        return demandes;
    }

    /**
     * T507 : LA ZONE EST-ELLE ENCORE TENUE ? SI NON, LA RETABLIR.
     *
     * <p>Le run du 29/11 a reproduit le defaut alors que la repeinture ET la
     * replantation etaient deja instrumentees : « 50408 colonne(s) NON HABILLEES
     * ... (0 en attente, chargeur au repos) » et « 549 arbre(s) NON REPLANTES
     * (0 en attente) ». Zero en attente ET au repos, c'est le seul etat ou
     * l'attente est sans espoir : aucun chunk ne manque, donc ils sont tous en
     * memoire -- et pourtant {@code dressAndPlant} n'en lit aucun. Les deux
     * faits ne sont compatibles que si {@code ChunkKeeper} ne tient PLUS de zone
     * pour ce niveau du tout (il repond alors 0 et « au repos » a toutes les
     * questions) : le chantier lit un monde decharge.
     *
     * <p>Cause : le garde-fou de duree de {@code keep()} rendait la zone au bout
     * de 10 minutes de detention, sans regarder si le pipeline travaillait
     * encore -- et le faisait par un warn() muet. Corrige cote ChunkKeeper
     * (mesure depuis le dernier appel reel, alerte non muette). Ici, on ne se
     * contente pas de le supposer : avant de juger le chargeur, on verifie que
     * la zone existe, et on la retablit si elle a disparu. Une passe ne doit
     * jamais conclure sur l'etat d'une zone qu'elle ne tient plus.
     *
     * @return true si la zone a du etre retablie
     */
    private static boolean retenirZone(ServerLevel level, BlockPos min, BlockPos max, int marge) {
        if (deepluckyblock.util.ChunkKeeper.held(level)) return false;
        // On enonce le FAIT, pas une cause supposee : le run du 29/11 a montre que
        // la zone manquait sans que le garde-fou de duree soit en cause (chantier
        // de 100 s, garde-fou a 600 s). Nommer un coupable non prouve enverrait le
        // prochain diagnostic sur une fausse piste -- c'est exactement ce que ce
        // projet reproche deja a ses journaux.
        deepluckyblock.util.DebugLog.alerte(
                "aucune zone de chunks n'est tenue pour ce niveau : cette passe allait "
                        + "lire un monde decharge. Zone retablie sur {} bloc(s) de marge, "
                        + "le travail continue.",
                marge);
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(min.getX() - marge, min.getY(), min.getZ() - marge),
                new BlockPos(max.getX() + marge, max.getY(), max.getZ() + marge));
        return true;
    }

    private static void dressAndPlant(ServerLevel level, BlockPos min, BlockPos max,
                                      boolean postPaste, Runnable onDone) {
        if (!dressingEnabled()) { if (onDone != null) onDone.run(); return; }
        final long tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level); // T509 : horloge de chantier
        final int outerRing = terrainRing() + NATURALIZE_EXTRA_RING;
        SNOW_ZONE_MIN = min; SNOW_ZONE_MAX = max; SNOW_ZONE_RING = Math.max(1, outerRing);
        final ChunkMajorZone zone = new ChunkMajorZone(level, new BlockPos(
                (min.getX() + max.getX()) / 2, min.getY(), (min.getZ() + max.getZ()) / 2),
                min, max, outerRing);

        deepluckyblock.util.ChunkKeeper.keep(level);

        final long vegSeed = level.getSeed()
                ^ ((long) min.getX() * 912931L) ^ ((long) min.getZ() * 182883L) ^ 0x5EEDL;
        // T492 : liste MODIFIABLE -- les tours de rattrapage la reduisent aux colonnes
        // dont le chunk manquait. chunkMajorColumns() peut renvoyer une vue immuable.
        final List<int[]> cols = new java.util.ArrayList<>(zone.chunkMajorColumns());
        if (cols.isEmpty()) {
            clearDressingCaches();
            if (onDone != null) onDone.run();
            return;
        }

        // 0 fastChunks | 1 blendChunks | 2 surfaceSet | 3 fillerSet
        // 4 plantes    | 5 sautees     | 6 sauvees reposees
        // 7 (T492) sautees FAUTE DE CHUNK CHARGE -- sous-ensemble de 5, compte a part
        // 8 appels au peintre | 9 couches de neige posées | 10 refus de neige
        final int[] stats = new int[11];
        // T513 : ce compteur est une cadence de JOURNAL, il reste sur l'horloge reelle.
        // Le poser sur t0 (devenu tChantier) faisait afficher une progression puis un
        // silence, et surtout ne compilait plus -- t0 n'existe plus ici.
        final long[] lastDressProgressMs = {System.currentTimeMillis()};
        // T492 : colonnes a repasser quand leur chunk sera arrive, et emprise en Z
        // des manques (pour dire OU le travail n'a pas ete fait, pas seulement combien).
        final java.util.List<int[]> manques = new java.util.ArrayList<>();
        final int[] manqueZ0 = {Integer.MAX_VALUE};
        final int[] manqueZ1 = {Integer.MIN_VALUE};
        final int[] tours = {0};
        final int[] stagne = {0};          // T494 : tours consecutifs sans progres
        final int[] restantsPrec = {-1};   // T494 : reliquat du tour precedent
        // T501 : tours consecutifs pendant lesquels le CHARGEUR lui-meme n'a rien fait.
        // C'est le seul juge honnete : voir progressing() dans ChunkKeeper.
        final int[] silences = {0};
        final int[] cursor = {0};
        final BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        final BlockPos.MutableBlockPos snowProbe = new BlockPos.MutableBlockPos();
        final Runnable[] stepSlice = new Runnable[1];

        // T304-PERF + T304-REPAINT-STRUCT-GROUND :
        //  1) Ecriture directe par sections de chunks (setPaletteBlockInChunk + 1 flushChunkSections/chunk) :
        //     ~24 500 colonnes en ~35 ms (1 tranche) au lieu de 5,5 s en setBlock unitaire !
        //  2) Repeint AUSSI tout le sol naturel de la zone structure [min..max] (cours ouvertes, coins de
        //     structures rondes ET sol sous les auvents de toiture) tout en preservant a 100 % PASTED_OCCUPIED !
        stepSlice[0] = () -> {
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.TerrainChain.heartbeat();
            long deadlineNs = System.nanoTime() + 45_000_000L;
            int i = cursor[0];
            final int sz = cols.size();
            int curCx = Integer.MIN_VALUE, curCz = Integer.MIN_VALUE;
            ChunkAccess curCa = null;
            net.minecraft.world.level.chunk.LevelChunk curLc = null;
            SurfacePalette curPal = null;
            boolean curSnowy = false;
            int[] curEco = null;
            long[] chunkMask = {0L};

            while (i < sz) {
                int[] col = cols.get(i++);
                int x = col[0], z = col[1];
                int cx = x >> 4, cz = z >> 4;
                int lx = x & 15, lz = z & 15;
                if (cx != curCx || cz != curCz) {
                    if (curLc != null && chunkMask[0] != 0L) {
                        flushChunkSections(level, curLc, chunkMask[0]);
                        chunkMask[0] = 0L;
                    }
                    curCx = cx; curCz = cz;
                    curCa = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
                    curLc = (curCa instanceof net.minecraft.world.level.chunk.LevelChunk lc0) ? lc0 : null;
                    if (curCa != null) {
                        curPal = paletteAt(level, cx, cz);
                        curSnowy = isSnowyCell(level, snowProbe.set((cx << 4) + 8, 80, (cz << 4) + 8));
                        curEco = ecotoneChunkSurfaceAt(level, cx, cz);
                    } else {
                        curPal = null; curEco = null;
                    }
                }
                if (curCa == null || curPal == null) {
                    // T492 : une colonne sautee faute de CHUNK n'est pas une colonne
                    // sautee par choix. Les deux tombaient dans le meme compteur, si
                    // bien qu'un habillage qui n'avait traite que la moitie nord de la
                    // zone se journalisait exactement comme un habillage complet.
                    // Mesure du 26/11 : 60 chunks de l'emprise jamais charges, TOUS au
                    // sud (z 432..543, dont 50 a z >= 496) -- d'ou le reproche « du
                    // milieu vers le sud tu n'as ni repeint ni replante ». On les compte
                    // a part, on retient leur emprise, et on les repasse.
                    stats[5]++; stats[7]++;
                    if (manques.size() < DRESS_RETRY_MAX_COLS) manques.add(new int[]{x, z});
                    if (z < manqueZ0[0]) manqueZ0[0] = z;
                    if (z > manqueZ1[0]) manqueZ1[0] = z;
                    continue;
                }
                if (StructureScatterDecor.isInsideDecor(x, z, 1)) { stats[5]++; continue; }

                boolean protectedColumn = isProtected(x, z);
                int mbSurfY = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                int surfY = mbSurfY;
                boolean underOverhang = false;

                if (protectedColumn) {
                    boolean openDressable = mbSurfY >= 1
                            && (PASTED_OCCUPIED.isEmpty() || !PASTED_OCCUPIED.contains(BlockPos.asLong(x, mbSurfY, z)))
                            && footprintColumnDressable(level, curCa, mut, x, z);
                    if (!openDressable) {
                        // T304 : chercher le vrai sol naturel SOUS un auvent de toiture (hors colonnes de fondation reelles)
                        long cKey = colKey(x, z);
                        if (!PASTED_BASE_COLS.isEmpty() && !PASTED_BASE_COLS.contains(cKey)) {
                            int refY0 = PASTED_STRUCT_Y0 != Integer.MIN_VALUE ? PASTED_STRUCT_Y0 : min.getY();
                            int searchHi = Math.min(mbSurfY - 1, refY0 + 4);
                            int searchLo = Math.max(level.getMinBuildHeight() + 1, refY0 - 6);
                            int foundY = -1;
                            for (int sy = searchHi; sy >= searchLo; sy--) {
                                if (PASTED_OCCUPIED.contains(BlockPos.asLong(x, sy, z))) break;
                                BlockState cand = readBlock(level, curCa, mut, x, sy, z);
                                if (cand.isAir() || cand.is(Blocks.SNOW) || isSurfaceDecor(cand)) continue;
                                if (isNaturalTerrain(cand) && cand.blocksMotion() && !isIceFamily(cand)) {
                                    BlockState ab = readBlock(level, curCa, mut, x, sy + 1, z);
                                    if (!PASTED_OCCUPIED.contains(BlockPos.asLong(x, sy + 1, z))
                                            && (ab.isAir() || ab.is(Blocks.SNOW) || isSurfaceDecor(ab))) {
                                        foundY = sy;
                                    }
                                }
                                break;
                            }
                            if (foundY >= 1) {
                                surfY = foundY;
                                underOverhang = true;
                            } else {
                                stats[5]++;
                                continue;
                            }
                        } else {
                            stats[5]++;
                            continue;
                        }
                    }
                }

                // T304 : si surfY pointe sur une souche naturelle de 1-2 buches ou un tapis de neige,
                // descendre jusqu'au vrai bloc de sol naturel sous-jacent pour qu'il soit bien repeint !
                for (int step = 0; step < 3 && surfY > 1; step++) {
                    if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, surfY, z))) break;
                    BlockState candS = readBlock(level, curCa, mut, x, surfY, z);
                    if (isSurfaceDecor(candS) || candS.isAir()) {
                        surfY--;
                        continue;
                    }
                    break;
                }

                if (surfY < 1) { stats[5]++; continue; }
                if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, surfY, z))) {
                    stats[5]++;
                    continue;
                }

                BlockState actualSurface = readBlock(level, curCa, mut, x, surfY, z);
                if (isIceFamily(actualSurface) || !actualSurface.getFluidState().isEmpty()) continue;
                // T516 : LE FILON AFFLEURANT RESTE, LA TERRE SE REPEINT AUTOUR.
                // Avant, la colonne entiere etait jetee (`continue`) : le sommet gardait
                // son minerai -- ca, c'etait voulu -- mais le SOUS-SOL restait de la
                // pierre de coupe, et la bordure du filon n'etait jamais repassee. Le
                // dev voit un ilot de pierre au milieu d'une plaine verte : c'est
                // exactement « le peint oublie les minerais en surface ».
                if (isOreForSurfacePaint(actualSurface)) {
                    Block belowOre = readBlock(level, curCa, mut, x, surfY - 1, z).getBlock();
                    levresOre++;
                    if (belowOre == Blocks.GRASS_BLOCK || belowOre == Blocks.DIRT) {
                        // Deja habille : rien a faire, le filon ne doit pas etre recouvert.
                    } else if (belowOre == Blocks.STONE || belowOre == Blocks.DEEPSLATE
                            || belowOre == Blocks.TUFF || belowOre == Blocks.ANDESITE
                            || belowOre == Blocks.GRANITE || belowOre == Blocks.DIORITE) {
                        // Sous le filon : la peau naturelle du chunk, jamais percee.
                        // setPaletteBlockInChunk ignore un chunk absent (null) : pas de
                        // generation declenchee ici, la colonne sera reprise au tour suivant.
                        setPaletteBlockInChunk(level, curLc, x, surfY - 1, z,
                                Blocks.GRASS_BLOCK.defaultBlockState(), chunkMask);
                        stats[3]++;
                        stats[8]++;
                    }
                    stats[5]++;
                    continue;
                }
                if (!isNaturalTerrain(actualSurface) || !actualSurface.blocksMotion()) {
                    stats[5]++;
                    continue;
                }

                // T304 : si PASTED_OCCUPIED est connu, nous savons avec certitude que (x, surfY, z)
                // est du sol naturel (pas un bloc de structure) -> on le REPEINT aussi dans la zone structure !
                boolean vegetationOnly = protectedColumn && postPaste && PASTED_OCCUPIED.isEmpty();
                Block chosen = vegetationOnly ? actualSurface.getBlock() : curPal.top();
                if (!vegetationOnly && curEco != null) {
                    Block ecoBlock = ecotoneBlockOf(curEco[(lz << 4) | lx]);
                    if (ecoBlock != null && !isIceFamily(ecoBlock.defaultBlockState())) {
                        chosen = ecoBlock;
                    }
                    if (curEco[256] != 0) stats[0]++; else stats[1]++;

                    int dxStruct = x < min.getX() ? min.getX() - x : (x > max.getX() ? x - max.getX() : 0);
                    int dzStruct = z < min.getZ() ? min.getZ() - z : (z > max.getZ() ? z - max.getZ() : 0);
                    if (!protectedColumn && chosen == Blocks.GRASS_BLOCK && Math.hypot(dxStruct, dzStruct) > 18.0
                            && deepluckyblock.util.SafeSurface.isLoadedAt(level, x - 1, z)
                            && deepluckyblock.util.SafeSurface.isLoadedAt(level, x + 1, z)
                            && deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z - 1)
                            && deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z + 1)) {
                        int hx0 = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x - 1, z);
                        int hx1 = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x + 1, z);
                        int hz0 = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z - 1);
                        int hz1 = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z + 1);
                        int maxSlope2 = Math.max(Math.abs(hx1 - hx0), Math.abs(hz1 - hz0));
                        if (maxSlope2 >= 6) {
                            double outcrop = deepluckyblock.util.BiomeEcotoneSpread.simplex2(
                                    vegSeed ^ 0x7C11FF01L, x * 0.11, z * 0.11);
                            if (maxSlope2 >= 8 && outcrop > 0.18) {
                                chosen = Blocks.STONE;
                            } else if (outcrop > -0.05) {
                                chosen = Blocks.COARSE_DIRT;
                            }
                        }
                    }

                    chosen = borderFadePick(level, min, max, outerRing, x, z, chosen);
                }

                // La paint du sous-sol ne depend ni de l'ecotone calcule pour ce chunk,
                // ni de la presence du journal PASTED_OCCUPIED, ni d'un blocage par auvent.
                // La cible reste le vrai sol naturel photographie; le peintre s'arrete lui-meme
                // aux fluides, minerais, glace et cellules marquees comme blocs de structure.
                boolean soilSurface = chosen != Blocks.SAND && chosen != Blocks.SANDSTONE
                        && chosen != Blocks.RED_SAND && chosen != Blocks.SNOW_BLOCK
                        && chosen != Blocks.ICE && chosen != Blocks.PACKED_ICE
                        && chosen != Blocks.BLUE_ICE;
                if (soilSurface) {
                    stats[8]++;
                    stats[3] += paintNaturalSubsoil(level, x, surfY, z, actualSurface, curLc, chunkMask);
                }

                // Sous un auvent ferme en zone enneigee centrale, si chosen == SNOW_BLOCK on garde l'herbe verte sous l'auvent
                // ou SNOW_BLOCK propre, jamais grass_block[snowy=true] gris !
                BlockState cur = readBlock(level, curCa, mut, x, surfY, z);
                if (cur.getBlock() != chosen && isNaturalTerrain(cur) && !isIceFamily(cur) && cur.blocksMotion()) {
                    BlockState targetSurf = chosen.defaultBlockState();
                    if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY, z, targetSurf, chunkMask);
                    else level.setBlock(mut.set(x, surfY, z), targetSurf, FAST_FLAG);
                    cur = targetSurf;
                    stats[2]++;
                }

                if (underOverhang) {
                    if (cur.hasProperty(BlockStateProperties.SNOWY) && cur.getValue(BlockStateProperties.SNOWY)) {
                        BlockState green = cur.setValue(BlockStateProperties.SNOWY, false);
                        if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY, z, green, chunkMask);
                        else level.setBlock(mut.set(x, surfY, z), green, FAST_FLAG);
                    }
                    BlockState ab = readBlock(level, curCa, mut, x, surfY + 1, z);
                    if (ab.is(Blocks.SNOW) && (PASTED_OCCUPIED.isEmpty() || !PASTED_OCCUPIED.contains(BlockPos.asLong(x, surfY + 1, z)))) {
                        if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY + 1, z, Blocks.AIR.defaultBlockState(), chunkMask);
                        else level.setBlock(mut.set(x, surfY + 1, z), Blocks.AIR.defaultBlockState(), FAST_FLAG);
                    }
                } else if (curSnowy || snowInfluenceNear(level, x, z)) {
                    BlockState ab = readBlock(level, curCa, mut, x, surfY + 1, z);
                    if (ab.isAir() && canSupportSnowLayer(curCa, mut, x, surfY, z)
                            && snowCoverHere(level, vegSeed ^ 0x5EED2432L, x, z)) {
                        if (cur.hasProperty(BlockStateProperties.SNOWY) && !cur.getValue(BlockStateProperties.SNOWY)) {
                            BlockState snowySurf = cur.setValue(BlockStateProperties.SNOWY, true);
                            if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY, z, snowySurf, chunkMask);
                            else level.setBlock(mut.set(x, surfY, z), snowySurf, FAST_FLAG);
                        }
                        BlockState snowLayer = snowVaried(level, level.getSeed(), x, z);
                        if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY + 1, z, snowLayer, chunkMask);
                        else level.setBlock(mut.set(x, surfY + 1, z), snowLayer, FAST_FLAG);
                        stats[9]++;
                    } else if (!ab.is(Blocks.SNOW)) {
                        stats[10]++;
                        if (cur.hasProperty(BlockStateProperties.SNOWY) && cur.getValue(BlockStateProperties.SNOWY)) {
                            BlockState unsnowed = cur.setValue(BlockStateProperties.SNOWY, false);
                            if (curLc != null) setPaletteBlockInChunk(level, curLc, x, surfY, z, unsnowed, chunkMask);
                            else level.setBlock(mut.set(x, surfY, z), unsnowed, FAST_FLAG);
                        }
                    }
                }

                if (!underOverhang) {
                    int dxEdge = x < min.getX() ? min.getX() - x : (x > max.getX() ? x - max.getX() : 0);
                    int dzEdge = z < min.getZ() ? min.getZ() - z : (z > max.getZ() ? z - max.getZ() : 0);
                    double edgeDist = Math.sqrt((double) dxEdge * dxEdge + (double) dzEdge * dzEdge);
                    float densityScale = (float) (1.0 - 0.80 * Math.min(1.0, edgeDist / Math.max(1.0, outerRing)));
                    if (plantOnSection(level, curLc, mut, chunkMask, x, surfY, z, chosen, vegSeed, densityScale)) stats[4]++;
                }

                if ((i & 127) == 0 && System.nanoTime() >= deadlineNs) break;
            }
            if (curLc != null && chunkMask[0] != 0L) {
                flushChunkSections(level, curLc, chunkMask[0]);
                chunkMask[0] = 0L;
            }
            cursor[0] = i;
            long dressNow = System.currentTimeMillis();
            if (dressNow - lastDressProgressMs[0] >= 5_000L) {
                lastDressProgressMs[0] = dressNow;
                LOGGER.info(
                        "[DLB-FINISH] repeinture en cours : {}/{} colonnes ({}%), {} appels paint, {} blocs peints, {} couches de neige, {} refus neige, {} plantes, {} colonnes sautees",
                        i, sz, 100 * i / Math.max(1, sz), stats[8], stats[3], stats[9], stats[10], stats[4], stats[5]);
            }
            if (i < sz) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, stepSlice[0]);
            } else if (!manques.isEmpty() && tours[0] < DRESS_RETRY_TOURS
                    && silences[0] < DRESS_RETRY_STAGNATION_MAX
                    && deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier < DRESS_RETRY_HARD_DEADLINE_MS) { // T509
                // T492 -- ON REPASSE SUR LES MANQUES.
                // Les chunks du sud n'etaient pas absents pour toujours : ils
                // n'etaient pas ENCORE arrives. L'habillage les traversait une seule
                // fois, au plus tot, et ne revenait jamais. On redemande leur maintien
                // et on rejoue uniquement les colonnes manquantes, quelques tours.
                tours[0]++;
                int restants = manques.size();
                // T494 : le PROGRES decide, pas le compteur de tours. Si ce tour n'a rien
                // recupere par rapport au precedent, on note la stagnation ; deux de suite
                // et on arrete. Sinon on continue jusqu'a la date butoir.
                // T501 : LE CHARGEUR EST LE SEUL JUGE.
                //
                // T494 concluait sur les tours sans progres DE COLONNES (et sur un
                // plafond de 40 tours). Or les colonnes ne peuvent pas progresser
                // tant que les chunks ne sont pas la : ce compteur mesurait donc
                // notre propre impatience, pas le monde. S'y fier a produit
                // l'abandon du 28/11 : 6258 colonnes du sud (z 496..516) declarees
                // definitivement perdues apres 12 tours de 2 s, alors que leurs
                // chunks etaient toujours en generation. C'est exactement le defaut
                // « sol non repeint » reproche par le joueur.
                //
                // Desormais : tant que ChunkKeeper fait entrer des chunks en memoire
                // ou emet des demandes, on continue. On ne rend la main que sur un
                // vrai repos du monde, et le journal dit lequel des deux a parle.
                // T507 : on ne juge JAMAIS le chargeur d'une zone qu'on ne tient plus.
                final boolean zoneRetablie =
                        retenirZone(level, min, max, terrainRing() + NATURALIZE_EXTRA_RING);
                final boolean chargeurTravaille = zoneRetablie
                        || deepluckyblock.util.ChunkKeeper.progressing(level, DRESS_QUIET_MS);
                if (chargeurTravaille || tours[0] <= DRESS_RETRY_GRACE_TOURS) {
                    stagne[0] = 0;              // T494 : latence de chargement, pas stagnation
                    silences[0] = 0;
                } else if (restantsPrec[0] >= 0 && restants >= restantsPrec[0]) {
                    stagne[0]++;
                    silences[0]++;
                } else {
                    stagne[0] = 0;
                    silences[0] = 0;
                }
                restantsPrec[0] = restants;
                deepluckyblock.util.ChunkKeeper.keep(level);
                // T506 : LE CHUNK EST EPINGLE, PAS ARRIVE -- ON LE REDEMANDE.
                // `keep()` ne demande que les chunks jamais epingles. Ceux qui ont
                // ete epingles puis evinces n'etaient redemandes par personne : la
                // zone se croyait au repos, et le run du 29/11 a abandonne 42960
                // colonnes en declarant « 0 en attente ».
                final int relances =
                        deepluckyblock.util.ChunkKeeper.reRequestMissingPinned(level);
                // T507 : DEMANDER LE CHUNK DE CHAQUE COLONNE QUI VIENT D'ECHOUER.
                // Un chunk hors de la zone tenue n'est jamais demande par le keeper :
                // il ne le connait pas. Attendre son arrivee sans l'avoir demande,
                // c'est attendre indefiniment -- et conclure au repos.
                //
                // ET SI RIEN N'EST ARRIVE ALORS QUE TOUT ETAIT DEMANDE, LE MONDE N'A
                // PLUS NOS CHUNKS : il faut les RE-GENERER, pas les attendre. C'est le
                // discernement qui manquait. Le run du 29/11 : 12 tours, 0 en attente,
                // chargeur au repos, 50408 colonnes nues. Les chunks etaient demandes
                // (pending vide) et jamais arrives -- parce que la zone avait ete
                // rendue, les chunks decharges, et que rien ne demandait leur
                // REGENERATION. Attendre un chunk decharge ne le ramene pas ; le
                // re-demander, oui.
                final int demandes = demanderChunksManquants(level, manques, tours[0]);
                deepluckyblock.util.DebugLog.structure(
                        "dressAndPlant : tour de rattrapage {}/{} sur {} colonne(s) dont le chunk "
                                + "n'etait pas charge (z {}..{}), stagnation colonnes {}/{}, "
                                + "chargeur en progres {}, silences {}/{}, {} chunk(s) redemande(s), "
                                + "{} chunk(s) de colonne(s) demande(s)",
                        tours[0], DRESS_RETRY_TOURS, restants, manqueZ0[0], manqueZ1[0],
                        stagne[0], DRESS_RETRY_STAGNATION_MAX,
                        chargeurTravaille ? "OUI" : "NON",
                        silences[0], DRESS_RETRY_STAGNATION_MAX, relances, demandes);
                cols.clear();
                cols.addAll(manques);
                manques.clear();
                manqueZ0[0] = Integer.MAX_VALUE;
                manqueZ1[0] = Integer.MIN_VALUE;
                cursor[0] = 0;
                stats[7] = 0;
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + DRESS_RETRY_ATTENTE_TICKS,
                        stepSlice[0]);
            } else {
                LOGGER.info(
                        "dressAndPlant (T304 direct-sections) : {} chunks rapides / {} melanges, {} surfaces, "
                                + "{} appels paint / {} blocs de sous-sol peints, {} couches de neige posees / {} refus neige, {} plantes, {} colonnes sautees, "
                                + "{} replis de palette ({}) en {} ms",
                        stats[0], stats[1], stats[2], stats[8], stats[3], stats[9], stats[10], stats[4], stats[5],
                        paletteFallbacksSoFar(), bilanCoupe(),   // T515 : ce que l'abaissement a detruit
                        deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier); // T513 : une seule horloge
                // T492 : le reliquat est dit a voix haute, avec son emprise. Un habillage
                // incomplet qui se tait se lit comme un habillage complet -- c'est ce
                // silence qui a laisse partir un lac au sol nu au sud.
                if (!manques.isEmpty()) {
                    // T493 : alerte() et non warn() -- warn() exige DebugLog.ENABLED, false
                    // par defaut. Ce compte-rendu aurait ete invisible chez le dev.
                    // T501 : DEUX CAUSES, DEUX PHRASES. Dire « n'est jamais arrive »
                    // quand la date butoir a coupe un chargement encore en cours est un
                    // mensonge du meme genre que le silence qu'on corrige : le journal
                    // doit nommer la vraie raison, sinon le prochain diagnostic repart
                    // sur une fausse piste.
                    final boolean chargeurEncoreActif =
                            deepluckyblock.util.ChunkKeeper.progressing(level, DRESS_QUIET_MS);
                    final int enAttente = deepluckyblock.util.ChunkKeeper.pendingCount(level);
                    if (chargeurEncoreActif) {
                        deepluckyblock.util.DebugLog.alerte(
                                "{} colonne(s) NON HABILLEES : la date butoir de {} s a coupe "
                                        + "un chargement ENCORE EN COURS ({} chunk(s) de la zone "
                                        + "toujours absents, z {}..{}). Le sol y reste celui laisse "
                                        + "par la coupe ; le monde continuait de progresser, ce n'est "
                                        + "pas un chunk perdu.",
                                manques.size(), DRESS_RETRY_HARD_DEADLINE_MS / 1000L, enAttente,
                                manqueZ0[0], manqueZ1[0]);
                        deepluckyblock.util.DebugLog.alerte("etat reel des manques : {}",
                                etatDesManques(level, manques));
                    } else {
                        deepluckyblock.util.DebugLog.alerte(
                                "{} colonne(s) NON HABILLEES apres {} tour(s) : leur chunk "
                                        + "n'est jamais arrive (z {}..{}), le chargeur est au repos "
                                        + "depuis plus de {} s ({} en attente). Le sol y reste celui "
                                        + "laisse par la coupe -- c'est le defaut « sol non repeint ».",
                                manques.size(), tours[0], manqueZ0[0], manqueZ1[0],
                                DRESS_QUIET_MS / 1000L, enAttente);
                        deepluckyblock.util.DebugLog.alerte("etat reel des manques : {}",
                                etatDesManques(level, manques));
                    }
                }
                clearDressingCaches();
                if (onDone != null) onDone.run();
            }
        };
        stepSlice[0].run();
    }

    /** Suite de smoothPass, executee une fois tous les chunks charges. */
    /** Variation maximale autorisee du lissage, en blocs, par colonne (T21). */
    private static final int MAX_SMOOTH_DELTA = 8;

    /** T20 : colonnes qui contenaient de l'eau au moment du gel (exclues du flou). */
    // ===== T103 : LA NAPPE VANILLA DE REFERENCE (memorisée par les smooths) =====
    // Consigne dev (30/09, en jeu) : « le fixwater ne reprend toujours pas la
    // meme base que vanilla et ne l'expand pas comme demande : il cree tout un
    // lac artificiel aux coordonnees du dernier bloc le plus bas de ma
    // structure, et ca expand a partir de cette hauteur y ». La nappe de
    // reference (colonnes reellement en eau dans le monde NATUREL, gel ou
    // digue comprises) est donc memorisee ici pendant les smooths (union des
    // captures), et fixLiquids est borne a CETTE nappe -- jamais au-dela.
    private static boolean[][] NATURAL_WATER = null;
    private static int NW_X0, NW_Z0, NW_W, NW_H;
    private static int NATURAL_WATER_COUNT;

    /** T103 : true = la colonne appartenait a la nappe vanilla memorisee. */
    /** T151 : prédiction partagée avec le scatter. Toute colonne appartenant à
     * la nappe photographiée peut être remise en eau par les passes finales et
     * ne doit donc jamais recevoir une mini-structure. */
    public static boolean willBeWaterColumn(int x, int z) {
        return hasNaturalWaterRef() && naturalWaterAt(x, z);
    }

    private static boolean naturalWaterAt(int x, int z) {
        if (NATURAL_WATER == null) return true;   // pas de reference : comportement historique
        int i = x - NW_X0, j = z - NW_Z0;
        if (i < 0 || j < 0 || i >= NW_W || j >= NW_H) return false;   // hors nappe connue = terre
        return NATURAL_WATER[i][j];
    }

    /** T103 : nappe connue (debug fin de fixLiquids). */
    private static boolean hasNaturalWaterRef() { return NATURAL_WATER != null; }

    /**
     * T103 : capture de la nappe vanilla AU REPOS, au tout debut du pipeline
     * (avant clearWaterPockets / digues / aplanissement). Indispensable : les
     * captures tardives des smooths sont deja post-drainage, la marge de lac
     * coupee y est seche et ne serait jamais restauree autour de la structure.
     * Coute une lecture de surface par colonne de la zone trackee (une fois).
     */
    private static void captureNaturalWater(ServerLevel level, int x0, int z0, int w, int h) {
        long t0 = System.currentTimeMillis();
        boolean sameStreamMatrix = NATURAL_WATER != null && NW_X0 == x0 && NW_Z0 == z0
                && NW_W == w && NW_H == h;
        boolean[][] mask = sameStreamMatrix ? NATURAL_WATER : new boolean[w][h];
        int n = sameStreamMatrix ? NATURAL_WATER_COUNT : 0;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        // T295 (log client T294 : « tick de 26,5 s » pile apres le label
        // « pre-chargement des chunks 76/99 » sur machine faible -- le label
        // LAGPROBE n'etant remis qu'au setPhase suivant, ce tick couvre
        // AUSSI cette photographie) : le balayage de la nappe resolvait le
        // chunk DEUX-QUATRE fois PAR COLONNE (isLoadedAt + heightmap +
        // Level.getBlockState, ce dernier via getChunkSource().getChunk(...,
        // FULL, true) avec verrouillage et verification de future a chaque
        // appel) : ~0,5-1 ms/colonne sur PC modeste => 10-25 s EN UN SEUL
        // TICK pour les ~25 000 colonnes de la zone finale. On balaye
        // desormais chunk par chunk : UNE resolution + UN test de generation
        // par chunk, puis heightmap (cache SafeSurface, memes valeurs) et bloc
        // de surface lus DIRECTEMENT sur le ChunkAccess -- plus aucun passage
        // par Level.getBlockState. Garde et resultat IDENTIQUES (colonne non
        // chargee : passee, comme avant ; seul WATER en surface compte).
        int cx0 = x0 >> 4, cz0 = z0 >> 4, cx1 = (x0 + w - 1) >> 4, cz1 = (z0 + h - 1) >> 4;
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                // T303-PERF : chaque chunk deja passe dans streamLoadedChunk a deja ecrit sa part de NATURAL_WATER
                if (sameStreamMatrix && STREAMED_CHUNKS.contains(((long) cx << 32) ^ (cz & 0xffffffffL))) continue;
                net.minecraft.world.level.chunk.ChunkAccess chunk;
                try { chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz); } // T301-B
                catch (Throwable t) { chunk = null; }
                if (chunk == null || !deepluckyblock.util.SafeSurface.isReallyGenerated(chunk)) continue;
                int bx0 = Math.max(x0, cx << 4), bx1 = Math.min(x0 + w - 1, (cx << 4) + 15);
                int bz0 = Math.max(z0, cz << 4), bz1 = Math.min(z0 + h - 1, (cz << 4) + 15);
                for (int x = bx0; x <= bx1; x++) {
                    int i = x - x0;
                    for (int z = bz0; z <= bz1; z++) {
                        int y = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                        // T301 : un lac GELE est une nappe d'eau. Sans ce test, la
                        // photographie ne voyait que 6 colonnes sur 19 656 (run 30/10)
                        // et toute la chaine traitait la glace comme du sol solide.
                        BlockState surf301 = chunk.getBlockState(pos.set(x, y, z));
                        boolean nappe301 = surf301.is(Blocks.WATER) || isIceFamily(surf301);
                        if (!nappe301 && (surf301.is(Blocks.SNOW) || surf301.is(Blocks.POWDER_SNOW))
                                && y > level.getMinBuildHeight()) {
                            // couche de neige vanilla posee sur la croute : on regarde dessous
                            BlockState under301 = chunk.getBlockState(pos.set(x, y - 1, z));
                            nappe301 = under301.is(Blocks.WATER) || isIceFamily(under301);
                        }
                        if (nappe301 && !mask[i][z - z0]) {
                            mask[i][z - z0] = true;
                            n++;
                        }
                    }
                }
            }
        }
        NATURAL_WATER = mask;
        NW_X0 = x0; NW_Z0 = z0; NW_W = w; NW_H = h; NATURAL_WATER_COUNT = n;
        // T297 : promu en INFO visible (une ligne par structure) -- c'est le
        // chronometrage qui confirmera ou non le mega-tick cote machine faible.
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] nappe d'eau de reference memorisee : {} colonne(s) sur {}x{} en {},{} en {} ms (T295/T489 scan chunk-major) -- "
                        + "reference partagee avec les gardes de nappe; fixwater T490 opere au meme Y autour des sources",
                n, w, h, x0, z0, System.currentTimeMillis() - t0);
    }

        private static boolean[][] waterColumns(ServerLevel level, int x0, int z0, int w, int h) {
        boolean[][] mask = new boolean[w][h];
        int n = 0, icy = 0, nappy = 0;   // T286 : nappy = nappe vanilla memorisee (lac asseche au moment de la passe)
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int x = x0 + i, z = z0 + j;
                // The active pipeline no longer freezes water: inspect real surface water too.
                boolean wet = false;
                if (deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) {
                    int y = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                    BlockState surf = level.getBlockState(pos.set(x, y, z));
                    // T284 (retour client 20/10, run T283 07:32 + screens
                    // avant/apres : « tu n'as pas pose de couche SUR la glace,
                    // tu as spread la terre grass enneigee DANS LA glace ») :
                    // en biome neige, un lac gele porte presque toujours UNE
                    // COUCHE DE NEIGE vanilla au-dessus de sa croute ICE — le
                    // bloc WORLD_SURFACE est alors SNOW, ni fluide ni glace,
                    // la colonne passait pour DU TERRAIN et le smooth/rebuild
                    // reconstruisait grass/dirt PAR-DESSUS la glace (d'ou les
                    // taches de terre enneigee dans la nappe). Descendre a
                    // travers la neige (meme regle que snowSupportIsIce)
                    // jusqu'au vrai support avant de decider.
                    for (int depth = 0; depth < 24 && y > -64
                            && (surf.is(Blocks.SNOW) || surf.is(Blocks.POWDER_SNOW)); depth++) {
                        y--;
                        surf = level.getBlockState(pos.set(x, y, z));
                    }
                    wet = surf.getFluidState().is(net.minecraft.tags.FluidTags.WATER);
                    // T267 (consigne client run T266, 12:50, verbatim : « lors
                    // de modifs terrain, pose de sol, etc, si le sol est en
                    // ice, on le compte comme de l'eau donc on ne modifie pas
                    // sa surface », « l'ice est intouchable », « sauf si elle
                    // gene le terrain au centre, la elle est supprimee — extra
                    // centre seulement, zone structure » : l'emprise est deja
                    // razee par clearFootprint AVANT le smooth, la glace du
                    // centre y est donc supprimee comme demande) : toute glace
                    // de surface (lac gele ICE, packed, blue, frosted) est
                    // exclue du lissage EXACTEMENT comme l'eau : jamais coupee,
                    // jamais remblayee, jamais reconstruite.
                    if (!wet && (surf.is(Blocks.ICE) || surf.is(Blocks.PACKED_ICE)
                            || surf.is(Blocks.BLUE_ICE) || surf.is(Blocks.FROSTED_ICE))) {
                        wet = true;
                        icy++;
                    }
                }
                if (wet || deepluckyblock.util.WaterDam.frozenColumn(level, x, z)) {
                    mask[i][j] = true; n++;
                } else if (hasNaturalWaterRef() && naturalWaterAt(x, z)) {
                    // T286 (retour client 20/10 nuit, screens 23.15.25/.26
                    // + 23.16.11 + 23.17.26/.44 : « il y a des pilliers de
                    // dirt qui n'ont aucun sens proche structure », « le
                    // pilier c'est genre un bloc de stone en ysol+1 + 4 blocs
                    // de dirt dessus », « la montagne qui re entoure la
                    // structure » — tous debout DANS le lac gele) : le
                    // pipeline VIDE les poches d'eau juste apres la capture
                    // T103 ; au moment du smooth la colonne est donc SECHE et
                    // ni « wet » ni « frozen » ne la voient => le rebuild la
                    // remblayait comme du terrain, puis restoreWater remettait
                    // l'eau par-dessus = piliers de terre emergeant du lac.
                    // La nappe vanilla photographiee AU REPOS est desormais
                    // masquee EXACTEMENT comme l'eau reelle : ni coupe, ni
                    // remblai, ni reconstruction — l'eau ne transitionne pas.
                    mask[i][j] = true; n++; nappy++;
                }
            }
        }
        if (n > 0) {
            deepluckyblock.util.DebugLog.structure(
                    "smooth {}x{} : {} colonnes d'eau (dont {} gelees intouchables T267, {} nappe vanilla memorisee T286) exclues du lissage "
                            + "(hauteur d'eau conservee, ni flou ni reconstruction) -- l'eau ne deforme plus le rivage",
                    w, h, n, icy, nappy);
            // T103 : memorisation de la nappe vanilla (union des captures des
            // differentes passes de smooth). Zone deplacee (nouveau centre) :
            // on recommence la nappe ; sinon on fusionne par OU logique.
            if (NATURAL_WATER == null || NW_X0 != x0 || NW_Z0 != z0 || NW_W != w || NW_H != h) {
                NATURAL_WATER = new boolean[w][h];
                NW_X0 = x0; NW_Z0 = z0; NW_W = w; NW_H = h;
                for (int i = 0; i < w; i++) System.arraycopy(mask[i], 0, NATURAL_WATER[i], 0, h);
            } else {
                for (int i = 0; i < w; i++)
                    for (int j = 0; j < h; j++)
                        if (mask[i][j]) NATURAL_WATER[i][j] = true;
            }
        }
        return mask;
    }

    // ==================================================================
    // T23 : BALAYAGE DES VEGETAUX FLOTTANTS
    // ==================================================================
    /**
     * Supprime les decors NATURELS qui ne tiennent plus a rien : cacao, vignes,
     * lianes, bambous, feuilles et plantes rendus flottants par le remodelage du
     * terrain (ils etaient poses sur un sol qui a depuis ete retaille).
     *
     * <p>Consigne utilisateur (20/09) : « des cocoa qui volent aussi, toutes
     * sortes de truc de natures qui n'ont pas ete correctement suprimés de leur
     * ancien terrain », « bamboos, vignes qui volent ».
     *
     * <p>Methode, par colonne : on cherche le SOL (premier bloc non-vegetal sous
     * la surface), puis on monte ; tant que la chaine est continue les blocs sont
     * portes (arbre enracine, fleur posee = conserves) ; des qu'un vide separe un
     * bloc du sol, tout ce qui est au-dessus et qui est VEGETAL est supprime.
     * Les blocs construits (planches, pierre, verre...) ne sont jamais touches.
     */
    private static void sweepFloatingDecor(ServerLevel level, BlockPos min, BlockPos max,
                                           int margin, Runnable onDone) {
        int x0 = min.getX() - margin, x1 = max.getX() + margin;
        int z0 = min.getZ() - margin, z1 = max.getZ() + margin;
        startColumnPass(level, "balayage des vegetaux flottants",
                columnsOf(new BlockPos(x0, min.getY(), z0), new BlockPos(x1, max.getY(), z1), 0), 128,
                col -> sweepColumn(level, col[0], col[1]), onDone);
    }

    /**
     * Une colonne du balayage (voir {@link #sweepFloatingDecor}).
     *
     * <p>T25 : supprime aussi les DEBRIS DE TERRAIN flottants (blocs de terre,
     * herbe, sable, gravier, neige...) qui ne tiennent plus a rien : les captures
     * du 20/09 montrent des ilots d'herbe et des blocs de terre en suspension
     * dans le vide, laisses par le remodelage. Les blocs de construction et les
     * blocs durs naturels (pierre, minerais, terracotta) ne sont JAMAIS touches :
     * un surplomb rocheux est un relief legitime.
     */
    private static void sweepColumn(ServerLevel level, int x, int z) {
        // Use the bottom-up, support-aware sweep. The former top-down scan treated
        // every grass/dirt surface below the sky as unsupported, stripping it to rock.
        sweepNaturalColumn(level, x, z);
    }

    /** T25 : materiaux "meubles" qui ne doivent jamais flotter dans le vide. */
    private static boolean isLooseSurface(BlockState s) {
        return s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.DIRT) || s.is(Blocks.COARSE_DIRT)
            || s.is(Blocks.ROOTED_DIRT) || s.is(Blocks.PODZOL) || s.is(Blocks.MYCELIUM)
            || s.is(Blocks.MOSS_BLOCK) || s.is(Blocks.SAND) || s.is(Blocks.RED_SAND)
            || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY) || s.is(Blocks.MUD)
            || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW);
    }

    /** Compteur global du balayage (rapporte a la fin de la passe). */
    private static final java.util.concurrent.atomic.AtomicInteger SWEPT =
            new java.util.concurrent.atomic.AtomicInteger();

    // ==================================================================
    // T26 : TERRAIN D'ABORD, STRUCTURE A LA FIN
    // ==================================================================
    /**
     * Consigne utilisateur (log client du 20/09) : « et tu est sencé d'abord tout
     * retirer et applanir, et metre la grosse structure a la FIN, une fois que le
     * terrain est parfait », puis « la wtf tu le fais desle debut » et « ce qui
     * cause le terrain collé a la structure de ne pas etre smoothé et ducoup mal
     * rendre ».
     *
     * <p>Le pipeline est donc scinde en trois temps :
     * <ol>
     *   <li>AVANT la pose : retrait des decors/arbres/végétation, comblement du
     *       footprint, aplanissement, lissage borne (limitSlope T24 + clamp
     *       T21) -- le terrain est rendu DEFINITIF ;</li>
     *   <li>la pose de la structure (paste) ;</li>
     *   <li>APRES la pose : uniquement des finitions qui ne remodelent plus le
     *       terrain (carve des blocs qui depassent, decors, naturalisation,
     *       replant d'arbres, porte de stabilisation).</li>
     * </ol>
     *
     * <p>Ce drapeau (actif) fait SAUTER les deux lissages qui tournaient APRES la
     * pose, dans decorate(). C'etait eux qui recreusaient le pourtour de la
     * structure (le lissage relisait la heightmap, y voyait le batiment et
     * rabaissait le sol colle a ses murs : « le terrain collé a la structure
     * n'est pas smoothé et ducoup mal rend »). Le parametre permet le retour en
     * arriere d'une seule ligne, mais l'ancien ordre est volontairement abandonne.
     */
    public static boolean TERRAIN_FIRST = true;

    /** Lissage post-paste : execute uniquement si TERRAIN_FIRST est desactive. */
    private static void postPasteSmooth(ServerLevel level, BlockPos min, BlockPos max,
                                        int kernelSize, int passes, Runnable onDone) {
        if (TERRAIN_FIRST) {
            step("lissage post-paste " + kernelSize + "x" + kernelSize + " x" + passes
                    + " SAUTE (T26 : terrain deja definitif, consigne « applanir d'abord, structure a la fin »)");
            if (onDone != null) onDone.run();
            return;
        }
        smoothPass(level, min, max, kernelSize, passes, onDone);
    }

    /** T24 : pente maximale autorisee entre deux colonnes voisines (blocs). */
    private static final int MAX_SLOPE_STEP = 2;
    /** T24 : iterations de relaxation.
     *
     * T89 (B9) : la relaxation doit CONVERGER jusqu'a ce que TOUT ecart entre
     * voisins soit ramene a {@link #MAX_SLOPE_STEP}, pas s'arreter au bout de
     * 14 passes. Mesure en jeu du 29/09 : « pentes : plus grand ecart ramene
     * de 76 bloc(s) a 48 (limite 2) » -- il restait une paroi de 48 blocs,
     * exactement la « montagne coupee net » signalee par le dev. La boucle
     * sort des que plus aucune cellule ne bouge (coup normal : quelques
     * dizaines de passes) ; 512 est un simple plafond de securite contre
     * une oscillation pathologique. */
    private static final int SLOPE_ITERATIONS = 512;

    /**
     * T24 : borne la pente du terrain reconstruit.
     *
     * <p>Pourquoi : le terrain est reconstruit colonne par colonne a partir de la
     * heightmap lissée. Chaque colonne etait coupee a SA hauteur, sans aucun
     * controle de continuite : deux colonnes voisines pouvaient differer de 10 ou
     * 20 blocs, ce qui donne des PAROIS VERTICALES successives -- les terrasses
     * concentriques visibles en jeu autour des structures (captures du 20/09).
     *
     * <p>Methode : relaxation sur les 4 voisins (i-1, i+1, j-1, j+1). Chaque
     * cellule est ramenee a {@code voisin ± MAX_SLOPE_STEP} tant qu'un ecart trop
     * grand subsiste, en plusieurs passes jusqu'a stabilisation. Le plateau de la
     * structure reste a son niveau : la relaxation ne fait qu'adoucir les RACCORDS.
     * Les colonnes d'eau et l'emprise de la structure sont laissees telles quelles.
     */
    private static int[][] limitSlope(int[][] hm, boolean[][] waterMask, int w, int h,
                                      int sMinI, int sMaxI, int sMinJ, int sMaxJ, int x0, int z0) {
        return limitSlope(hm, waterMask, w, h, sMinI, sMaxI, sMinJ, sMaxJ, x0, z0, null, null);
    }

    /** T258 : variante epinglee (sans cap de remblai). */
    private static int[][] limitSlope(int[][] hm, boolean[][] waterMask, int w, int h,
                                      int sMinI, int sMaxI, int sMinJ, int sMaxJ, int x0, int z0,
                                      boolean[][] pinned) {
        return limitSlope(hm, waterMask, w, h, sMinI, sMaxI, sMinJ, sMaxJ, x0, z0, pinned, null);
    }

    /**
     * T258 : variante avec colonnes EPINGLEES ({@code pinned}). Une colonne
     * epinglee sert d'attracteur fixe a ses voisines mais n'est JAMAIS
     * relaxee elle-meme. Usage : l'emprise de la structure restauree au
     * sol zero valide (CLEARANCE_PLAN) AVANT la relaxation, pour que les
     * anneaux convergent vers le vrai niveau de base au lieu de la moyenne
     * floutee (cone de remblai « montagne » colle au batiment, plainte
     * client du 14/10/2026). {@code pinned == null} = comportement T121
     * historique inchange.
     *
     * T259 : {@code riseLimit} (nullable) borne la MONTEE de chaque colonne
     * (hauteur max admise = naturel + cap anti-butte, grille pre-calculee par
     * l'appelant). La descente n'est JAMAIS cappee ici : rabattre une paroi
     * naturelle reste libre (T89). Sans ce cap, la relaxation re-montait en
     * butte terrassee pres de l'emprise ce que clampSmoothDelta bornait deja
     * (seconde plainte « montagne » du 14/10).
     */
    private static int[][] limitSlope(int[][] hm, boolean[][] waterMask, int w, int h,
                                      int sMinI, int sMaxI, int sMinJ, int sMaxJ, int x0, int z0,
                                      boolean[][] pinned, int[][] riseLimit) {
        int worstBefore = worstNeighbourStep(hm, w, h, waterMask, x0, z0);
        int touched = 0;
        for (int iter = 0; iter < SLOPE_ITERATIONS; iter++) {
            boolean any = false;
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (waterMask != null && waterMask[i][j]) continue;
                    // T258 : une colonne epinglee ne bouge jamais ; elle ne
                    // sert que de reference aux voisines (attracteur fixe).
                    if (pinned != null && pinned[i][j]) continue;
                    // T121 : ne plus exclure l'emprise ; interieur et exterieur
                    // convergent dans le meme champ de pente.
                    int v = hm[i][j];
                    int lo = v, hi = v;
                    if (i > 0)     { lo = Math.min(lo, hm[i - 1][j]); hi = Math.max(hi, hm[i - 1][j]); }
                    if (i < w - 1) { lo = Math.min(lo, hm[i + 1][j]); hi = Math.max(hi, hm[i + 1][j]); }
                    if (j > 0)     { lo = Math.min(lo, hm[i][j - 1]); hi = Math.max(hi, hm[i][j - 1]); }
                    if (j < h - 1) { lo = Math.min(lo, hm[i][j + 1]); hi = Math.max(hi, hm[i][j + 1]); }
                    if (v - lo > MAX_SLOPE_STEP) { hm[i][j] = lo + MAX_SLOPE_STEP; any = true; touched++; }
                    else if (hi - v > MAX_SLOPE_STEP) {
                        // T259 : la montee est cappee (anti-butte) ; la
                        // descente ne l'est jamais (paroi naturelle, T89).
                        int t = hi - MAX_SLOPE_STEP;
                        if (riseLimit != null) t = Math.min(t, riseLimit[i][j]);
                        if (t > v) { hm[i][j] = t; any = true; touched++; }
                    }
                }
            }
            if (!any) break;
        }
        int worstAfter = worstNeighbourStep(hm, w, h, waterMask, x0, z0);
        deepluckyblock.util.DebugLog.structure(
                "pentes : plus grand ecart entre deux colonnes voisines ramene de {} bloc(s) a {} "
                        + "(limite {}) -- {} cellule(s) adoucie(s), les marches deviennent des pentes",
                worstBefore, worstAfter, MAX_SLOPE_STEP, touched);
        return hm;
    }

    /**
     * Plus grand ecart vertical entre deux colonnes voisines, hors eau et hors
     * emprise de la structure (T24 : les marches de la couronne sont mesurees,
     * celles du plateau du batiment sont volontaires et exclues du calcul).
     */
    private static int worstNeighbourStep(int[][] hm, int w, int h, boolean[][] waterMask, int x0, int z0) {
        // T89 (B9) : la mesure inclut DESORMAIS les paires touchees par
        // l'emprise. Avant, toute paire contenant une colonne protegee etait
        // sautee -- c'est EXACTEMENT la frontiere plateau/paroi, le defaut
        // vise par le dev : le log « ramene a 2 (limite 2) » pouvait donc
        // s'afficher avec une falaise de 40 blocs toujours debout au bord.
        // La mesure reste hors colonnes d'eau (le rivage n'est pas un mur).
        int worst = 0;
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                if (waterMask != null && waterMask[i][j]) continue;
                if (i + 1 < w && (waterMask == null || !waterMask[i + 1][j]))
                    worst = Math.max(worst, Math.abs(hm[i][j] - hm[i + 1][j]));
                if (j + 1 < h && (waterMask == null || !waterMask[i][j + 1]))
                    worst = Math.max(worst, Math.abs(hm[i][j] - hm[i][j + 1]));
            }
        }
        return worst;
    }

    /**
     * T244 : relaxation de pente bornee a la couronne EXTERNE de la zone de
     * smooth (20 colonnes depuis le bord). Ne s'appelle qu'apres le clamp
     * adaptatif + anti-tranchee, dont les fenetres heterogenes au bord
     * creaient des marches de 4 a 14 blocs a quelques colonnes du perimetre.
     * Meme regle que {@link #limitSlope} (ecart max MAX_SLOPE_STEP entre
     * voisins, convergence) mais confinee au ruban de raccord, pour ne jamais
     * retoucher le plateau interieur deja converge. Cout : quelques
     * iterations sur ~1600 colonnes, aucun acces monde.
     */
    private static int[][] limitOuterEdgeSlope(int[][] hm, boolean[][] waterMask, int w, int h) {
        for (int iter = 0; iter < 64; iter++) {
            boolean any = false;
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    int edge = Math.min(Math.min(i, w - 1 - i), Math.min(j, h - 1 - j));
                    if (edge > 20) continue;                       // ruban externe uniquement
                    if (waterMask != null && waterMask[i][j]) continue;
                    int v = hm[i][j];
                    int lo = v, hi = v;
                    if (i > 0)     { lo = Math.min(lo, hm[i - 1][j]); hi = Math.max(hi, hm[i - 1][j]); }
                    if (i < w - 1) { lo = Math.min(lo, hm[i + 1][j]); hi = Math.max(hi, hm[i + 1][j]); }
                    if (j > 0)     { lo = Math.min(lo, hm[i][j - 1]); hi = Math.max(hi, hm[i][j - 1]); }
                    if (j < h - 1) { lo = Math.min(lo, hm[i][j + 1]); hi = Math.max(hi, hm[i][j + 1]); }
                    if (v - lo > MAX_SLOPE_STEP) { hm[i][j] = lo + MAX_SLOPE_STEP; any = true; }
                    else if (hi - v > MAX_SLOPE_STEP) { hm[i][j] = hi - MAX_SLOPE_STEP; any = true; }
                }
            }
            if (!any) break;
        }
        return hm;
    }

    /**
     * T244 : relaxation de pente au CONTACT de l'emprise. Meme regle que
     * {@link #limitSlope} (ecart voisin <= MAX_SLOPE_STEP, convergence) mais
     * confinee aux 10 premieres colonnes de la couronne. Les colonnes de
     * l'emprise sont un pivot : lues jamais ecrites — la restauration finale
     * a y0 garde toute sa valeur. But : tuer la marche residuelle au pied du
     * mur (jusqu'a 5 blocs mesures in vivo) en la transformant en pente
     * douce de raccord sur les premiers blocs autour du batiment.
     */
    private static int[][] limitContactSlope(int[][] hm, boolean[][] waterMask, int w, int h,
                                             int sMinI, int sMaxI, int sMinJ, int sMaxJ,
                                             int[][] riseLimit) {
        for (int iter = 0; iter < 24; iter++) {
            boolean any = false;
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (waterMask != null && waterMask[i][j]) continue;
                    boolean inX = i >= sMinI && i <= sMaxI;
                    boolean inZ = j >= sMinJ && j <= sMaxJ;
                    if (inX && inZ) continue;                    // emprise : pivot fige
                    int ddI = i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0);
                    int ddJ = j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0);
                    int dd = Math.max(ddI, ddJ);
                    if (dd < 1 || dd > 10) continue;             // ruban de contact 1..10
                    int v = hm[i][j];
                    int lo = v, hi = v;
                    if (i > 0)     { lo = Math.min(lo, hm[i - 1][j]); hi = Math.max(hi, hm[i - 1][j]); }
                    if (i < w - 1) { lo = Math.min(lo, hm[i + 1][j]); hi = Math.max(hi, hm[i + 1][j]); }
                    if (j > 0)     { lo = Math.min(lo, hm[i][j - 1]); hi = Math.max(hi, hm[i][j - 1]); }
                    if (j < h - 1) { lo = Math.min(lo, hm[i][j + 1]); hi = Math.max(hi, hm[i][j + 1]); }
                    if (v - lo > MAX_SLOPE_STEP) { hm[i][j] = lo + MAX_SLOPE_STEP; any = true; }
                    else if (hi - v > MAX_SLOPE_STEP) {
                        // T259 : montee cappee (anti-butte), descente libre.
                        int t = hi - MAX_SLOPE_STEP;
                        if (riseLimit != null) t = Math.min(t, riseLimit[i][j]);
                        if (t > v) { hm[i][j] = t; any = true; }
                    }
                }
            }
            if (!any) break;
        }
        return hm;
    }

    /** T283 (retour client 20/10 : « ne pas retirer les blocs proches de mes
     *  blocs, en tout cas en dessous de y1 structure [...] en dessous du sol
     *  y0, il est INTERDIT de creer un trou autour des blocs ») : PLANCHER DE
     *  COUPE du ruban de contact (dd 1..8 de l'emprise), re-applique apres
     *  les relaxations de pente (limitContactSlope/T260) qui, elles,
     *  DESCENDENT chaque colonne vers sa voisine la plus basse et creusaient
     *  le passe-air colle aux fondations. Une colonne du ruban ne peut plus
     *  rester sous le profil de la rampe (Y0 au mur, -2 par anneau), borne
     *  (T284 : borne naturel+16 supprimee, plancher = profil pur) ; eau/glace
     *  (waterMask) et emprise : exclues. Retourne le
     *  nombre de colonnes relevees. */
    private static int contactFloorSweep(int[][] orig, int[][] hm, boolean[][] waterMask,
                                         int x0, int z0, int w, int h,
                                         int sMinI, int sMaxI, int sMinJ, int sMaxJ) {
        if (CLEARANCE_PLAN == null) return 0;
        int n = 0;
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                boolean inX = i >= sMinI && i <= sMaxI;
                boolean inZ = j >= sMinJ && j <= sMaxJ;
                if (inX && inZ) continue;                    // emprise : restore Y0 juste apres
                int ddI = i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0);
                int ddJ = j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0);
                int dd = Math.max(ddI, ddJ);
                if (dd < 1 || dd > 8) continue;              // ruban de tres proche contact
                // T288 (P2/P4, screen client run T287 : tranchee SECHE qui
                // EPOUSE le mur en dd 1..3, fond 10-15 bl sous les sommets ;
                // ordre client PERMANENT : « INTERDIT DE CREUSER EN DESSOUS
                // DE Y SOL STRUCTURE 0 ») : le skip waterMask T286 annulait
                // ici le plancher AU RUBAN MEME -- une crique gelee ou une
                // poche au pied des fondations gardait son creux de nappe
                // (aucune des passes ne la reconstruisait non plus). Le
                // plancher de coupe PUR s'applique desormais AUSSI aux
                // colonnes d'eau/glace du ruban de contact ; hors ruban,
                // l'eau reste strictement intouchable (T282..T287 inchanges).
                if (waterMask != null && waterMask[i][j] && dd > 8) continue;
                // T284 (« toujours un trou de 3 blocs de radius qui suit la
                // structure en profondeur », run T283 client 20/10) : plancher
                // = PROFIL PUR de la rampe, sans la borne naturel+16 du T283
                // (un creux naturel profond colle au mur restait un puits
                // residuel contre les fondations). Le rebuild du smooth pose
                // la matiere ; cette garantie numerique ne peut jamais
                // redescendre une colonne sous la rampe.
                int floorLv = glacisContactFloor(dd);
                if (floorLv != Integer.MIN_VALUE && hm[i][j] < floorLv) { hm[i][j] = floorLv; n++; }
            }
        }
        return n;
    }

    /** T23 : remblai maximal autorise du lissage (vers le haut), en blocs,
     *  LOIN de l'emprise (fenetre de fond T89). */
    private static final int MAX_SMOOTH_RISE = 10;
    /** T23 : creusage maximal autorise du lissage (vers le bas), en blocs,
     *  LOIN de l'emprise (fenetre de fond T89). */
    private static final int MAX_SMOOTH_DROP = 2;

    /** T89 (B9) : derive maximale autorisee PILE AU BORD de l'emprise. Le fade
     *  doit pouvoir rabattre une paroi naturelle (montagne coupee a vif au
     *  bord du rasement du footprint) en pente <= 2 ; mesure du run du 29/09 :
     *  derive naturelle jusqu'a ~111 blocs sur crimsonlake. La fenetre se
     *  referme de 2 blocs par bloc d'eloignement (pente du fade) et rejoint
     *  la fenetre classique +{@link #MAX_SMOOTH_RISE}/-{@link #MAX_SMOOTH_DROP}
     *  au-dela de ~27-31 blocs : le terrain eloigne reste strictement naturel. */
    private static final int ADAPTIVE_SMOOTH_MAX = 64;

    /** T263 (client 15/10 03:52-03:57 : la montagne « boite » ENTIERE autour
     *  de la structure persiste ; citation : « le smooth, dans world edit,
     *  fonctionne comme un etalement, en baissant... les zones smooths
     *  remontent presque jamais, seulement dans les mini trous, mais JAMAIS
     *  de quoi former des nouveaux patelins de terre et encore moins des
     *  montagnes ! ») : l'etalement ne REMBLAYE plus que les mini trous :
     *  +2 blocs au contact (combeur de fissure), +1 jusqu'a 4 blocs, ZERO
     *  au-dela. Tout le reste se regle par la DESCENTE (coupe libre au
     *  bord, T89) : la pente d'approche se creuse au lieu de s'empiler ->
     *  plus jamais de colline/plateau artificiel autour de la structure.
     *  Le remblai de fond historique (MAX_SMOOTH_RISE) reste borne par ce
     *  cap : il ne peut plus depasser la regle des mini trous, nulle part
     *  hors emprise. La COUPE (rabattre une paroi naturelle, T89) n'est
     *  toujours pas bornee par ce cap. */
    private static int riseCapNearEmprise(int dEm) {
        if (dEm <= 2) return 2;
        if (dEm <= 4) return 1;
        return 0;
    }

    /** T282 : famille « glace = eau » (consignes client T267 + retour 18/10) :
     *  JAMAIS de couche de neige posee sur l'un de ces blocs. */
    private static boolean isIceFamily(BlockState s) {
        return s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE)
                || s.is(Blocks.BLUE_ICE) || s.is(Blocks.FROSTED_ICE);
    }

    /** T285 : peau terreuse « dessus de terrain » saine pouvant porter une
     *  couche de neige — le filet de l'audit final pour le « grass gris nu »
     *  que le sweep a rate (glacis reconstruit tard, verifyGrass apres le
     *  sweep, chunk saute) : uniquement la famille terre/herbe, PAS la roche
     *  ni le sable des reliefs naturels (hors propos du retour client). */
    private static boolean isBareEarthSkin(BlockState s) {
        return s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.DIRT) || s.is(Blocks.COARSE_DIRT)
                || s.is(Blocks.ROOTED_DIRT) || s.is(Blocks.PODZOL) || s.is(Blocks.MYCELIUM);
    }

    /** T282 (retour client 18/10, verbatim : « il est interdit de poser de la
     *  neige sur de la glace ») : vrai si le support EFFECTIF d'une couche qui
     *  serait posee en (x, y, z) est de la glace — on descend a travers les
     *  couches SNOW deja presentes (epaissir un tapis pose sur un lac gele
     *  revient exactement a poser sur la glace). Toute pose de la chaine
     *  (sweep, spreads, remontees) passe ce garde.
     *  T285 (retour client run T284 21/10, screens 23.08.22/.57, verbatim :
     *  « tu as fait les fondus entre chunks sur de la glace : si un chunk
     *  glace est entoure de neige, tu as fait en sorte que les blocs de
     *  neige spread un peu dans la glace pour la transition, sauf que c'est
     *  INTERDIT, tout comme l'eau, la glace ne transitionne pas ») : le
     *  garde s'etend a EAU + GLACE — desormais expose sous forme de
     *  diagnostic {@link #snowSupportBlockKind} ; ce booleen reste le
     *  raccourci « refuse la pose ». */
    private static boolean snowSupportIsIce(BlockGetter chunk,
                                            BlockPos.MutableBlockPos pos, int x, int y, int z) {
        return snowSupportBlockKind(chunk, pos, x, y, z) != 0;
    }

    /** T285 : diagnostic du support EFFECTIF d'une couche posee en
     *  (x, y, z) en descendant a travers les couches deja presentes
     *  (meme regle de descente que le garde T282). Retour : 0 = pose
     *  autorisee (sol ferme, neige supportee par de la matiere), 1 =
     *  REFUS support glace (ICE/PACKED/BLUE/FROSTED — la glace « ne
     *  transitionne pas », interdit absolu), 2 = REFUS support fluide
     *  (eau comme lave — valeurs historiques T259 « on ne spread JAMAIS
     *  la glace ou l'eau », etendues a toute pose de la chaine). Compteurs
     *  de logs separes glace/eau a chaque site, consigne du retour. */
    private static int snowSupportBlockKind(BlockGetter chunk,
                                            BlockPos.MutableBlockPos pos, int x, int y, int z) {
        int yy = y - 1;
        for (int depth = 0; depth < 24 && yy >= -64; depth++, yy--) {
            BlockState s = chunk.getBlockState(pos.set(x, yy, z));
            if (s.is(Blocks.SNOW)) continue;
            if (isIceFamily(s)) return 1;
            if (!s.getFluidState().isEmpty()) return 2;
            return 0;
        }
        return 0;
    }

    /** T282 (meme retour, point « montagne qui encadre, collee a la
     *  structure » presente depuis T278) : allowance de remblai du GLACIS LONG
     *  pres de l'emprise. Le tablier T278 montait a Y0+3 AU PIED du mur (+16
     *  max) = le collet de terre verticalement plaque au batiment que le
     *  client a revu sur T278-T281. Le glacier descends desormais DEPUIS Y0
     *  (jamais au-dessus de la base de la structure, regle dure) a raison de
     *  MAX_SLOPE_STEP par anneau, borne a +16 et au naturel : une rampe douce
     *  qui rejoint le paysage, plus jamais un mur. Retourne le delta max
     *  autorise au-dessus du naturel {@code nat} a la distance {@code dEm}. */
    private static int glacisRiseAllowance(int dEm, int nat) {
        if (dEm < 1 || CLEARANCE_PLAN == null) return 0;
        int profiled = CLEARANCE_PLAN.groundY() - MAX_SLOPE_STEP * (dEm - 1) - nat;
        return Math.max(0, Math.min(16, profiled));
    }

    /** T283 (retour client 20/10, verbatim : « ne pas retirer les blocs
     *  proches de mes blocs, en tout cas en dessous de y1 structure — y1 =
     *  sol + 1 bloc, calcule selon ou la structure est placee dans le sol ;
     *  en dessous du sol y0, il est INTERDIT de creer un trou autour des
     *  blocs ») : PLANCHER DUR de la cible du lissage et de la coupe du
     *  glacis dans le ruban de contact = le profil meme de la rampe (Y0 au
     *  mur, -2 par anneau en s'eloignant). Aucune relaxation de pente,
     *  aucun clamp, aucune coupe ne peut redescendre une colonne SOUS ce
     *  profil a portee du mur : il ne peut donc jamais s'ouvrir de passe-air
     *  ni de creux sous le niveau du sol contre les fondations. Au-dela du
     *  ruban (ou sans plan de rasage valide) : aucun plancher, regles
     *  historiques conservees. */
    private static int glacisContactFloor(int dEm) {
        if (dEm < 1 || CLEARANCE_PLAN == null) return Integer.MIN_VALUE;
        return CLEARANCE_PLAN.groundY() - MAX_SLOPE_STEP * (dEm - 1);
    }

    /** T21 : borne ABSOLUE de la variation du lissage par rapport au terrain naturel.
     *  T89 (B9) : la borne est ADAPTATIVE -- plus la colonne est proche de
     *  l'emprise ({@code sMinI..sMaxI} x {@code sMinJ..sMaxJ}), plus la marge
     *  est large (c'est la que le fade rabat les parois coupees) ; a distance,
     *  la fenetre classique +10/-2 s'applique (conservation du naturel). */
    private static int[][] clampSmoothDelta(ServerLevel level, int[][] hm, int[][] orig,
                                            boolean[][] waterMask, int x0, int z0, int w, int h,
                                            int sMinI, int sMaxI, int sMinJ, int sMaxJ) {
        // Reference = terrain NATUREL capture une seule fois par zone (avant le
        // premier lissage). Comparer au terrain de l'appel precedent ne suffisait
        // pas : chaque passe avait le droit de deriver de 8 blocs de plus, et les
        // 5 a 8 lissages du pipeline finissaient par recreuser le paysage.
        int[][] ref = naturalReference(orig, x0, z0, w, h);
        int clamped = 0, worst = 0, worstX = 0, worstZ = 0;
        int floored = 0;   // T283 : colonnes du ruban de contact relevees au plancher de coupe
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                if (isProtected(x0 + i, z0 + j)) continue;                  // emprise : aplanissement VOULU
                int dx = i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0);
                int dz = j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0);
                // T288 (P2/P4 : tranchees epousant la structure, ordre
                // PERMANENT « jamais creuser sous y0 ») : la colonne d'eau/
                // glace reste intouchable PARTOUT SAUF au ruban de contact
                // (dd 1..8) : la le plancher de coupe PUR (T284) et les
                // bornes doivent s'appliquer, sinon la crique gelee au pied
                // du mur gardait son passe-air (aucune autre passe ne la
                // reconstruisait).
                if (waterMask != null && waterMask[i][j] && Math.max(dx, dz) > 8) continue;
                int d = hm[i][j] - ref[i][j];
                int ad = Math.abs(d);
                if (ad > worst) { worst = ad; worstX = i; worstZ = j; }
                // T89 (B9) : fenetre ADAPTATIVE par distance a l'emprise.
                // Pres du bord, le fade a besoin de beaucoup de marge pour
                // rabattre une paroi naturelle (montagne coupee net, derive
                // mesuree jusqu'a 111 blocs) ou remblayer un creux de berge ;
                // la marge se referme de 2 blocs par bloc d'eloignement
                // (pente du fade) jusqu'a la fenetre classique T23.
                //
                // T23 : DISSYMETRIE VOLONTAIRE (consigne « tu creuse encore des trous
                // autour de la structure, WTF ! »). Le lissage peut REMBLAYER jusqu'a
                // MAX_SMOOTH_RISE pour amenager le plateau et ses abords, mais il n'a
                // plus le droit de CREUSER sous le terrain naturel au-dela de
                // MAX_SMOOTH_DROP : les crateres/terrasses concentriques en bord de
                // zone (visibles sur les captures du 20/09) disparaissent.
                // T89 : cette dissymetrie reste la REGLE DE FOND (loin de
                // l'emprise) ; pres du bord, la continuite de pente (<= 2,
                // garantie par limitSlope a convergence) tient lieu de garde
                // contre crateres et terrasses.
                // (dx/dz calcules en tete de boucle -- T288, garde nappe au ruban.)
                int reach = ADAPTIVE_SMOOTH_MAX - 2 * Math.max(dx, dz);
                // T244 : la fenetre de REMBLAI se referme 2x moins vite
                // (1 bloc par bloc d'eloignement). Un creux de berge cote aval
                // d'une pente reclame souvent 20-40 blocs de remblai jusque
                // pres du bord du ring ; la decroissance a 2/bloc l'arretait a
                // mi-chemin et laissait la « zone creusee » beante, lisible
                // comme « smooth que sur 1 bord » (seul le cote amont, ou le
                // terrain rejoint naturellement le plateau, paraissait fondu).
                // Le creusage (drop) conserve la pente historique : lisser ne
                // doit jamais recreuser. Le remblai reste borne par la cible
                // elle-meme (fade vers 0 au bord + limitSlope pente <= 2),
                // donc aucun mur artificiel ne peut naitre.
                int reachRise = ADAPTIVE_SMOOTH_MAX - Math.max(dx, dz);
                // T259 : le remblai est EN OUTRE borne au contact de
                // l'emprise (anti-butte, cf. riseCapNearEmprise) — la coupe,
                // elle, garde toute sa marge (paroi de montagne, T89).
                // T282 (meme retour « montagne collee a la structure ») : le
                // mini-trou T263 est etendu par l'allowance de GLACIS LONG
                // (rampe qui descend de Y0 a -2/anneau, jamais au-dessus de la
                // base). C'est ICI que le lissage construit l'insertion de la
                // structure dans le sol — plus besoin du remblai post-pose
                // T278 qui empilait le collet +16 au pied du mur.
                int allowRise = Math.min(Math.max(MAX_SMOOTH_RISE, reachRise),
                        Math.max(riseCapNearEmprise(Math.max(dx, dz)),
                                glacisRiseAllowance(Math.max(dx, dz), ref[i][j])));
                int allowDrop = Math.max(MAX_SMOOTH_DROP, reach);
                // T177 — feather radial vers la frontière de la zone. Un smooth
                // rectangulaire sans ce masque pouvait encore modifier de 10
                // blocs la dernière colonne puis rencontrer brutalement le chunk
                // extérieur intact. Ici la force suit smoothstep sur les 16 blocs
                // extérieurs et vaut exactement zéro sur le bord. Les chunks sont
                // toujours traités comme une seule surface; aucune couture par
                // chunk n'est introduite.
                int edgeDistance = Math.min(Math.min(i, w - 1 - i), Math.min(j, h - 1 - j));
                float edgeT = Math.max(0f, Math.min(1f, edgeDistance / 16f));
                float feather = edgeT * edgeT * (3f - 2f * edgeT);
                allowRise = Math.round(allowRise * feather);
                allowDrop = Math.round(allowDrop * feather);
                if (d > allowRise) { hm[i][j] = ref[i][j] + allowRise; clamped++; }
                else if (d < -allowDrop) { hm[i][j] = ref[i][j] - allowDrop; clamped++; }
                // T283 (retour client 20/10 : « en dessous du sol y0, il est
                // INTERDIT de creer un trou autour des blocs ») : dans le
                // ruban de contact (dd 1..8) le lissage ne peut plus
                // redescendre une colonne SOUS le profil de la rampe
                // (Y0 au mur, -2/anneau). Ni le clamp de coupe ci-dessus ni
                // aucune descente precedente ne peut la laisser sous ce
                // plancher — zero passe-air colle aux murs.
                // T284 (meme retour : « toujours un trou de 3 blocs de radius
                // qui suit la structure en profondeur ») : la borne
                // « naturel+16 » du T283 laissait un creux naturel profond
                // colle au mur se remblayer de 16 SEULEMENT = un puits
                // residuel contre les fondations, exactement le « trou »
                // revu. Plancher = PROFIL PUR de la rampe (jamais au-dessus
                // de Y0, regle anti-montagne T282 inchangee) : le sol arrive
                // exactement A LA RAMPE, ni fosse ni collet.
                int ddContact = Math.max(dx, dz);
                if (ddContact >= 1 && ddContact <= 8) {
                    int floorLv = glacisContactFloor(ddContact);
                    if (floorLv != Integer.MIN_VALUE && hm[i][j] < floorLv) {
                        hm[i][j] = floorLv;
                        floored++;
                    }
                }
            }
        }
        if (clamped > 0) {
            deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] lissage bridé : {} colonne(s) sortaient de la fenetre autorisee "
                            + "(adaptative T89+T263 : coupe -{} libre au bord, remblai = mini trous SEULEMENT "
                            + "(+2 contact, +0 au-dela de 4 bl ; etalement par la baisse, style WorldEdit) ; "
                            + "derive maximale mesuree : {} blocs, colonne {},{} de la zone) -- ramenees dans la fenetre",
                    clamped, ADAPTIVE_SMOOTH_MAX,
                    worst, x0 + worstX, z0 + worstZ);
        } else {
            deepluckyblock.util.DebugLog.structure(
                    "lissage : derive maximale {} blocs par rapport au terrain naturel "
                            + "(fenetre adaptative T89+T263 : coupe -{} bord, remblai mini-trous seulement, max +2 contact), aucune colonne bridée",
                    worst, ADAPTIVE_SMOOTH_MAX);
        }
        if (floored > 0)
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T283 plancher de coupe (ruban de contact dd 1..8) : {} colonnes relevees "
                            + "au profil de la rampe (Y0 au mur, -2 par anneau, plancher PUR T284) "
                            + "-- plus aucun trou/passe-air sous y0 colle aux fondations",
                    floored);
        return hm;
    }

    // ------------------------------------------------------------------
    // T21 : reference du terrain NATUREL (une par zone de structure)
    // ------------------------------------------------------------------
    /** T282 : union des fenetres REELLES des lissages de la structure en
     *  cours (coordonnees blocs). Le sweep-neige final balaie cette union
     *  (+ coussin) AVANT la liberation des chunks exterieurs, pour que tout
     *  chunk ouvert pour un smooth ait recu sa neige (si biome neigeux) —
     *  consigne client du 18/10. */
    private static boolean SMOOTH_WIN_SET = false;
    private static int SMOOTH_WIN_X0, SMOOTH_WIN_Z0, SMOOTH_WIN_X1, SMOOTH_WIN_Z1;
    private static int[][] NATURAL_REF = null;
    private static int NR_X0, NR_Z0, NR_W, NR_H;

    /**
     * Capture (une fois) la heightmap naturelle de la zone, puis la renvoie pour
     * toutes les passes suivantes de la MEME structure. Le terrain n'est encore
     * que naturel au premier lissage : tout ce que le pipeline fera ensuite doit
     * s'en ecarter le moins possible.
     */
    private static int[][] naturalReference(int[][] orig, int x0, int z0, int w, int h) {
        if (NATURAL_REF == null || NR_X0 != x0 || NR_Z0 != z0 || NR_W != w || NR_H != h) {
            NATURAL_REF = new int[w][h];
            for (int i = 0; i < w; i++) System.arraycopy(orig[i], 0, NATURAL_REF[i], 0, h);
            NR_X0 = x0; NR_Z0 = z0; NR_W = w; NR_H = h;
            deepluckyblock.util.DebugLog.structure(
                    "terrain naturel memorise sur {}x{} en {},{} -- toutes les passes de lissage resteront "
                            + "a moins de {} blocs de cette reference (emprise et colonnes d'eau exceptees)",
                    w, h, x0, z0, MAX_SMOOTH_DELTA);
        }
        return NATURAL_REF;
    }

    /** Nouvelle structure : la reference naturelle doit etre recapturee. */
    public static void resetNaturalReference() {
        NATURAL_REF = null;
        SMOOTH_WIN_SET = false;   // T282 : nouvelle structure -> nouvelle union de lissages
        NATURAL_WATER = null; NATURAL_WATER_COUNT = 0;   // T103 : nouvelle structure -> nouvelle nappe vanilla de reference
        STREAM_CLEAR_X0 = 1; STREAM_CLEAR_X1 = 0;
        clearPastedStructureContext();
    }

    private static void smoothPassAfterPreload(ServerLevel level, BlockPos structMin, BlockPos structMax,
                                               int kernelSize, int passes, int half, int smoothRing,
                                               int x0, int z0, int w, int h, int[] kernelSchedule, Runnable onDone) {
        // T282 : memorise la fenetre REELLE de ce lissage (union de tous les
        // smooths de la structure) — le sweep-neige final la couvrira en
        // entier avant la fermeture des chunks exterieurs.
        if (!SMOOTH_WIN_SET) {
            SMOOTH_WIN_X0 = x0; SMOOTH_WIN_Z0 = z0;
            SMOOTH_WIN_X1 = x0 + w - 1; SMOOTH_WIN_Z1 = z0 + h - 1;
            SMOOTH_WIN_SET = true;
        } else {
            SMOOTH_WIN_X0 = Math.min(SMOOTH_WIN_X0, x0);
            SMOOTH_WIN_Z0 = Math.min(SMOOTH_WIN_Z0, z0);
            SMOOTH_WIN_X1 = Math.max(SMOOTH_WIN_X1, x0 + w - 1);
            SMOOTH_WIN_Z1 = Math.max(SMOOTH_WIN_Z1, z0 + h - 1);
        }
        // Heightmap d'origine (terrain naturel, servira pour le fade en bordure).
        //
        // FIX T7 (cause racine) : la capture passe par SafeSurface, qui
        // garantit que le chunk est REELLEMENT genere et que sa heightmap est
        // utilisable (recalculee si elle repond la sentinelle minBuildHeight).
        // Avant, la lecture directe getHeight() ramenait -64 sur des chunks
        // dont la heightmap n'etait pas prete : 25469 colonnes sur 30589
        // (83 %) de la zone decrite par une carte fantome, puis rattrapees a
        // l'aveugle par le despeckle (mediane des voisins).
        int[][] orig = deepluckyblock.util.SafeSurface.captureHeightmap(level, x0, z0, w, h);
        // =====================================================================
        // T508 : LA NEIGE POUDREE N'EST PAS DU SOL.
        // =====================================================================
        // Consigne dev (run du 29/11, en jeu) : « lors du smooth tu n'inclus pas
        // la powdered snow ».
        //
        // Cause : captureHeightmap mesure MOTION_BLOCKING_NO_LEAVES - 1. Or
        // PowderSnowBlock BLOQUE LE MOUVEMENT (on marche dessus). La heightmap
        // s'arrete donc SUR la neige poudree, et le lissage prend son sommet
        // pour le terrain : il lisse une croute de 1 a 3 blocs au lieu du sol,
        // puis la conserve comme s'il s'agissait de relief. La neige poudree se
        // retrouve comptee dans la pente, epaissie par le remblai, et le sol
        // dessous n'est jamais ni vu ni reconstruit.
        //
        // Elle est pourtant une COUVERTURE, exactement comme la couche de neige
        // que ce meme code traverse deja partout ailleurs (isSkippableCover,
        // waterColumns, dressAndPlant) : on lit donc la surface SOUS elle, comme
        // on le fait pour Blocks.SNOW. Meme profondeur de descente (24) que les
        // autres descentes de neige du fichier.
        descendreNeigePoudree(level, orig, x0, z0, w, h);
        // Despeckle : sur certaines colonnes (typiquement le coin min/min de chaque
        // chunk) la heightmap renvoie une valeur corrompue (souvent le minBuildHeight).
        // Sans correction, le blur tire la cible vers le bas et rebuildColumn remonte
        // la colonne en stone+dirt+grass = une tour par coin de chunk. On remplace
        // toute valeur absurde par la mediane des 8 voisins.
        orig = despeckleHeightmap(orig, w, h, level.getMinBuildHeight());
        // FIX (rapporte en jeu : "des grosses creuvases", "les trous dans le
        // terrain ont ete mal geres"). Comble les ravins ETROITS et PROFONDS
        // avant le flou : sans cela, le blur etale la crevasse en une large
        // depression molle au lieu de la supprimer.
        // Keep measured heights intact: reconstruction must fill the actual missing blocks.
        int[][] filled = fillCrevasses(orig, w, h);

        int sMinI = structMin.getX() - x0, sMaxI = structMax.getX() - x0;
        int sMinJ = structMin.getZ() - z0, sMaxJ = structMax.getZ() - z0;

        // Blur global sur TOUTE la zone (l'emprise n'est plus figee).
        //
        // OPTIMISATION (freeze de 122 s constate dans dernierslogs7 avec trois
        // structures generees coup sur coup).
        //
        // L'ancienne version appliquait un noyau circulaire 2D en force brute :
        // pour chaque colonne elle relisait toutes les cellules du disque.
        // Cout mesure sur une zone 232x216 :
        //   kernel  7x7, 50 passes :  29 cellules -> ~72.7 M operations
        //   kernel 15x15, 12 passes : 149 cellules -> ~89.6 M operations
        //   soit ~162 MILLIONS d'operations par structure, x3 en parallele.
        //
        // Un flou par moyenne est SEPARABLE : appliquer un flou 1D horizontal
        // puis un flou 1D vertical donne le meme resultat qu'un flou 2D, mais
        // en O(k) au lieu de O(k^2) par colonne. Avec en plus une SOMME
        // GLISSANTE (on ajoute la cellule qui entre, on retire celle qui sort),
        // le cout devient O(1) par colonne, INDEPENDANT de la taille du noyau.
        //
        //   avant : 162 M operations      apres : ~5 M      -> ~30x plus rapide
        //
        // Le rendu change de facon imperceptible : on passe d'un disque a un
        // carre, mais apres 50 passes successives les deux convergent vers la
        // meme gaussienne (theoreme central limite) -- et le fade qui suit
        // domine largement cette nuance.
        // === T20 : LES COLONNES D'EAU NE PARTICIPENT PAS AU FLOT ===
        // Le gel de l'eau (T13) passe AVANT ce lissage : la heightmap voyait donc
        // le FOND de l'ocean a la place de sa SURFACE, et le flou melangeait ce
        // fond (Y~43) avec la terre ferme (Y~63). Mesure client du 20/09 :
        //     [STRUCT5] dragon : ecart de sol avant/apres smooth = -20 blocs (63 -> 43)
        //     [STRUCT5] observatory : sol de l'emprise irregulier apres smooth
        //                             (median=49 contre 63 au centre)
        // Resultat en jeu : le rivage etait creuse de 20 blocs, la structure se
        // retrouvait sur un plateau isole, et l'eau restituee formait des murs
        // verticaux au-dessus du vide. Desormais ces colonnes sont EXCLUES du
        // flou (elles gardent leur propre hauteur) : elles ne tirent plus le
        // rivage vers le bas et ne sont pas reconstruites par-dessus l'eau.
        boolean[][] waterMask = waterColumns(level, x0, z0, w, h);

        int[][] hm = filled;
        int[][] tmp = new int[w][h];
        int[][] dst = new int[w][h];
        for (int pass = 0; pass < passes; pass++) {
            // T109 : quand une serie graduelle est fournie, chaque passe indexe
            // son propre demi-noyau (rayon croissant, >=24 des le 6e smooth) ;
            // sinon le demi-noyau historique est identique pour toutes les passes.
            int passHalf = (kernelSchedule == null) ? half : kernelSchedule[pass] / 2;
            // --- passe horizontale (somme glissante sur i, colonnes d'eau sautees) ---
            for (int j = 0; j < h; j++) {
                long sum = 0; int count = 0;
                for (int i = 0; i <= Math.min(passHalf, w - 1); i++) {
                    if (waterMask[i][j]) continue;
                    sum += hm[i][j]; count++;
                }
                for (int i = 0; i < w; i++) {
                    tmp[i][j] = (waterMask[i][j] || count == 0) ? orig[i][j]
                            : (int) Math.round((double) sum / count);
                    int out = i - passHalf, in = i + passHalf + 1;
                    if (out >= 0 && !waterMask[out][j]) { sum -= hm[out][j]; count--; }
                    if (in < w  && !waterMask[in][j])  { sum += hm[in][j];  count++; }
                }
            }
            // --- passe verticale (somme glissante sur j, colonnes d'eau sautees) ---
            for (int i = 0; i < w; i++) {
                long sum = 0; int count = 0;
                for (int j = 0; j <= Math.min(passHalf, h - 1); j++) {
                    if (waterMask[i][j]) continue;
                    sum += tmp[i][j]; count++;
                }
                for (int j = 0; j < h; j++) {
                    dst[i][j] = (waterMask[i][j] || count == 0) ? orig[i][j]
                            : (int) Math.round((double) sum / count);
                    int out = j - passHalf, in = j + passHalf + 1;
                    if (out >= 0 && !waterMask[i][out]) { sum -= tmp[i][out]; count--; }
                    if (in < h  && !waterMask[i][in])  { sum += tmp[i][in];  count++; }
                }
            }
            // Do not repeat identical heightmap passes or accumulate truncation towards zero.
            boolean changed = false;
            for (int i = 0; i < w && !changed; i++) changed = !Arrays.equals(hm[i], dst[i]);
            int[][] swap = hm; hm = dst; dst = swap;
            if (!changed) break;
        }
        // === T21 : GARDE-FOU D'AMPLITUDE ===
        // Meme avec le masque, un relief extreme peut encore faire deriver une
        // colonne de plusieurs dizaines de blocs (mesure : -20). Le lissage doit
        // adoucir, jamais recreuser : on borne la variation a MAX_SMOOTH_DELTA
        // blocs par colonne et par rapport au terrain naturel. Le log publie la
        // derive REELLE avant bridage, donc on voit si le garde-fou sert.
        hm = clampSmoothDelta(level, hm, orig, waterMask, x0, z0, w, h, sMinI, sMaxI, sMinJ, sMaxJ);

        // Fade : bande de lissage. ANCIEN comportement (bug) : fade=1 (100% flou)
        // PILE sur l'emprise de la structure et decroissant vers le bord -> le sol
        // sous la structure devenait la moyenne floutee d'un disque de ~80 blocs,
        // qui peut etre tres different (souvent plus haut : montagne) du sol PLAT
        // deja detecte par findFlat/findFlatArea AVANT le smooth. Consequence :
        // rebuildColumn remontait tout le terrain sous le batiment -> deltaY de
        // reancrage enorme (mur/montagne, decalage Y absurde), alors que le terrain
        // etait deja plat et n'avait besoin que du lissage de la couronne autour.
        //
        // NOUVEAU comportement : on ANCRE l'emprise (+ marge de securite) sur la
        // hauteur d'ORIGINE (fade=0, aucun flou) puisque findFlat/findFlatArea ont
        // deja garanti un sol plat a cet endroit precis. Le flou monte ensuite en
        // s'eloignant (bande mediane a fade=1 = lissage plein, INCHANGE) puis
        // redescend vers 0 au bord exterieur de la zone pour se raccorder au
        // terrain naturel (comportement de raccord deja existant, conserve).
        // FIX (rapporte en jeu : "ma structure se retrouve a moitie dans une
        // montagne wtf !", "c'est clairement pas applani niveau terrain", et la
        // demande explicite "d'abord il applanit un max, SURTOUT LA ZONE OU DOIT
        // ETRE LA STRUCTURE, et etends un peu").
        //
        // L'ancrage (fade=0) conservait la hauteur d'ORIGINE **colonne par
        // colonne**. Il protegeait donc bien les fondations du flou... mais il
        // recopiait aussi tel quel le relief accidente du site quand celui-ci
        // n'etait pas reellement plat. Or findFlatArea ne garantit pas toujours
        // un sol plat : il lui arrive de se rabattre sur le moins pentu, ce que
        // le log 4 montre noir sur blanc :
        //     "[STRUCT4-FLAT] Pas assez plat (min diff=37, max=10), utilise le
        //      moins pentu (verifie)"
        // Avec un denivele de 37 blocs conserve sous le batiment, la structure
        // se retrouve litteralement a moitie enterree dans la pente.
        //
        // CORRECTIF : l'emprise est mise a UNE SEULE hauteur, la MEDIANE des
        // hauteurs du footprint. La mediane (et non la moyenne) est choisie pour
        // etre insensible aux extremes : un pic ou un trou isole dans l'emprise
        // ne deplace pas le niveau retenu.
        //
        // Ce n'est PAS un retour du bug historique du "mur/montagne" : celui-ci
        // venait de l'usage de la valeur FLOUTEE (moyenne d'un disque de ~80
        // blocs, qui deborde largement sur le paysage alentour). Ici le niveau
        // est calcule UNIQUEMENT a partir des colonnes de l'emprise, donc il
        // reste par construction dans la plage de hauteurs du site choisi.
        // (bloc d'aplanissement de l'emprise SUPPRIME -- voir le commentaire
        // REVERT plus bas : il cassait les offsets Y calibres par structure.)

        int[][] target = new int[w][h];
        double maxFade = smoothRing;
        // Marge d'ancrage : rayon (en blocs, au-dela de l'emprise) laisse a la
        // hauteur d'origine. Couvre l'emprise elle-meme + une petite bordure pour
        // que les fondations/abords immediats de la structure ne bougent jamais.
        // T26 : marge d'ancrage reduite de 4 blocs a 1 bloc. « ce qui cause le terrain
        // collé a la structure de ne pas etre smoothé et ducoup mal rendre » (log
        // client) : chaque bloc laisse a sa hauteur d'origine est un bloc NON lisse,
        // et la couronne autour du batiment restait brute sur 4 blocs d'epaisseur.
        // T244 : marge d'ancrage supprimee (1 bloc -> 0). « tu as bien smooth vers
        // l'interieur mais que sur 1 bord, pas les 4, zone creusee incluse » :
        // les colonnes collees a l'emprise (dist <= 1) restaient a fade=0, donc
        // gardaient leur hauteur d'origine -- le creux au pied du mur n'etait
        // jamais remblaye et le fondu demarrait avec une cassure. Avec 0, le
        // fade monte progressivement des le premier bloc exterieur (montee vers
        // le pic a mi-couronne, inchangee), donc la depression au bord de
        // l'emprise est incluse dans le lissage. Sans danger pour l'emprise :
        // en phase TERRAIN la protection est levee (T39) et l'emprise est de
        // toute facon forcee au sol zero (CLEARANCE_PLAN ci-dessous) ; en phase
        // post-pose aucun smooth ne tourne (branche finitions).
        double anchorMargin = 0.0;
        // Le pic de flou (fade=1) est atteint a mi-couronne : le lissage du
        // paysage environnant reste donc plein, seule la zone pres du batiment
        // est desormais protegee.
        double peakDist = anchorMargin + Math.max(1.0, (maxFade - anchorMargin) * 0.5);
        // FIX (rapporte en jeu : "on voit clairement des bords rectangulaires
        // terrain tout autour de la structure, c'est trop parfait, pas assez
        // naturel") : la distance utilisee ici etait Math.max(dx, dz), c'est-a-dire
        // la distance de Tchebychev. Ses lignes de niveau sont des CARRES : toutes
        // les bandes de fade (ancrage, pic de flou, raccord) dessinaient donc des
        // rectangles concentriques parfaits autour du build, d'ou le bord net et
        // geometrique visible en jeu.
        //
        // On passe a une distance EUCLIDIENNE (lignes de niveau = ellipses, donc
        // coins arrondis) et on y ajoute un bruit de valeur coherent qui ondule la
        // frontiere. La bordure n'est plus une courbe mathematique mais un contour
        // irregulier, facon transition de biome vanilla.
        long fadeSeed = level.getSeed() ^ ((long) structMin.getX() * 341873128712L)
                ^ ((long) structMin.getZ() * 132897987541L);
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int dx = (i < sMinI) ? (sMinI - i) : ((i > sMaxI) ? (i - sMaxI) : 0);
                int dz = (j < sMinJ) ? (sMinJ - j) : ((j > sMaxJ) ? (j - sMaxJ) : 0);
                // Distance euclidienne : plus de coins carres.
                double dist = Math.sqrt((double) dx * dx + (double) dz * dz);
                // Ondulation du contour : +/- 18% du ring, sur deux octaves pour
                // eviter un motif periodique reconnaissable. N'est appliquee qu'a
                // partir de l'ancrage, pour ne jamais perturber le sol du batiment.
                if (dist > 0.0) {
                    double n = valueNoise2D(fadeSeed, (x0 + i) * 0.055, (z0 + j) * 0.055) * 0.72
                             + valueNoise2D(fadeSeed + 7777L, (x0 + i) * 0.145, (z0 + j) * 0.145) * 0.28;
                    // Rampe : le bruit monte progressivement depuis le bord de
                    // l'emprise. Sans elle, une colonne situee a 1 bloc du build
                    // pouvait voir sa distance bruitee sauter au-dela de la zone
                    // ancree et retomber sur la hauteur naturelle -> marche nette
                    // au pied du batiment (6 blocs mesures sur cas simule).
                    double ramp = Math.min(1.0, dist / Math.max(1.0, anchorMargin * 2.0));
                    dist = Math.max(0.0, dist + n * maxFade * 0.18 * ramp);
                }
                // T121 : l'emprise fait partie du MEME champ de smooth. Elle
                // etait auparavant forcee a fade=0 puis restauree plus bas :
                // les chunks du batiment ne participaient donc jamais vraiment.
                boolean insideStructure = i >= sMinI && i <= sMaxI && j >= sMinJ && j <= sMaxJ;
                double fade;
                if (insideStructure) {
                    fade = 1.0;
                } else if (dist <= anchorMargin) {
                    fade = 0.0;
                } else if (dist <= peakDist) {
                    fade = (dist - anchorMargin) / (peakDist - anchorMargin); // montee vers plein flou
                } else {
                    fade = 1.0 - Math.min(1.0, (dist - peakDist) / (maxFade - peakDist)); // redescente vers terrain naturel
                }
                // REVERT (rapporte en jeu : « tu te mets a creuser jusqu'au
                // dernier bloc de la structure pour le poser au sol pile poil,
                // alors que c'est INTERDIT ! j'ai litteralement des offset y
                // pour chaque structure individuelles, tu as tout casse ! » et
                // « je vois que tu as cree un puit pour y mettre la structure »).
                //
                // MON ERREUR : j'avais introduit un "aplanissement de l'emprise
                // au niveau median" (footprintLevel), qui REECRIVAIT la hauteur
                // du sol sous le batiment. Or chaque structure possede son
                // propre offset Y calibre a la main (TEMPLATE_Y_OFFSET, oy...) :
                // deplacer le sol sous elle invalide ce calage. Quand le median
                // tombait sous le terrain reel, le remodelage creusait
                // litteralement une cuvette autour du batiment -> le "puits"
                // constate.
                //
                // On revient au comportement d'origine : l'emprise est ANCREE
                // sur sa hauteur REELLE (orig), jamais deplacee. Le lissage ne
                // touche que la couronne, pour fondre les abords dans le
                // paysage. Les offsets Y par structure sont donc de nouveau
                // respectes a la lettre.
                double baseH = orig[i][j];
                int smoothed = (int) Math.round(baseH + (hm[i][j] - baseH) * fade);

                // FIX (demande en jeu : "d'abord il applanit un max, surtout la zone
                // ou doit etre la structure, et etends un peu, PUIS RAJOUTER DES
                // PETITS BUMPS DE TERRAIN" / "puis on regarde si c'est trop plat et
                // pas naturel, dans ce cas la on ajoute des petits denivelés").
                //
                // Apres le flou, la couronne est un plan quasi parfait : c'est ce
                // qui donne l'aspect artificiel. On y rajoute un relief de rappel
                // de faible amplitude (+/- 2 blocs), sur deux octaves.
                //
                // L'amplitude est modulee par `fade` : nulle sous le batiment
                // (fondations jamais bosselees, on ne recree pas le bug du
                // "mur/montagne"), maximale au milieu de la couronne, puis elle
                // s'eteint au bord exterieur pour se raccorder au terrain naturel
                // qui possede deja son propre relief.
                if (fade > 0.05) {
                    double bump = valueNoise2D(fadeSeed + 31337L, (x0 + i) * 0.085, (z0 + j) * 0.085) * 0.68
                                + valueNoise2D(fadeSeed + 91193L, (x0 + i) * 0.210, (z0 + j) * 0.210) * 0.32;
                    // Enveloppe en cloche : 0 aux deux extremites du fade, 1 au centre.
                    double env = Math.sin(Math.min(1.0, fade) * Math.PI);
                    smoothed += (int) Math.round(bump * BUMP_AMPLITUDE * env);
                }
                // T185 : le noyau participe bien aux deux convolutions larges,
                // mais sa reconstruction ne dépasse jamais le sol zéro validé.
                // On masque ainsi la coupe dans la couronne sans remettre de
                // terre/montagne dans le volume réservé à la structure.
                if (insideStructure && CLEARANCE_PLAN != null
                        && CLEARANCE_PLAN.matches(level, structMin, structMax))
                    smoothed = CLEARANCE_PLAN.groundY();
                target[i][j] = smoothed;
            }
        }

        // === T24 : FIN DES TERRASSES CONCENTRIQUES (constat visuel du 20/09) ===
        // Les captures montrent des ESCALIERS de terre autour des structures :
        // c'est la consequence directe de rebuildColumn, qui coupe chaque colonne a
        // sa hauteur cible -- deux colonnes voisines pouvaient differer de 10 a 20
        // blocs, ce qui produit une paroi verticale, puis une autre, puis une autre :
        // un amphitheatre. Un relief naturel ne fait jamais ca.
        // Correctif : on borne la DIFFERENCE ENTRE COLONNES VOISINES de la heightmap
        // cible (relaxation sur les 4 voisins, quelques iterations). Les marches
        // deviennent des pentes continues, sans toucher aux niveaux voulus (plateau
        // de la structure, emprise, plans d'eau).
        // T258 (retour client 14/10/2026 : « j'ai l'impression que tu créé des
        // petites surelevation de terrain direct collé a la structure, ce qui
        // la bloque dans une montagne ») : l'attracteur de la relaxation doit
        // etre le SOL ZERO VALIDE de la structure (CLEARANCE_PLAN), jamais la
        // hauteur FLOUTEE de l'emprise. Avant ce fix, target[emprise] portait
        // encore la moyenne floutee (fade=1 dedans, T121) : une emprise prise
        // entre des reliefs hauts voyait TOUS les anneaux voisins tires vers
        // cette valeur fantome (pente <= 2 rayonnant depuis un faux sommet)
        // -> cone de remblai colle au batiment (mesures en jeu : amplitude
        // jusqu'a +46/+48 blocs au mur, « lissage bride : 2107-2173 colonnes »,
        // puis le restore y0 a posteriori laissait une cassure de frontiere
        // lue par T246 en marche jamais < p4). Desormais l'emprise est
        // restauree a y0 AVANT la relaxation et EPINGLEE (attracteur fixe,
        // jamais relaxee) : les anneaux convergent en pente douce vers le
        // VRAI niveau de base de la structure -- la rampe strictement
        // necessaire au raccord, plus la montagne. Le restore final en fin
        // de pipeline devient une simple garantie idempotente.
        boolean[][] pinnedCore = null;
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            pinnedCore = new boolean[w][h];
            int y0 = CLEARANCE_PLAN.groundY();
            for (int i = Math.max(0, sMinI); i <= Math.min(w - 1, sMaxI); i++)
                for (int j = Math.max(0, sMinJ); j <= Math.min(h - 1, sMaxJ); j++) {
                    target[i][j] = y0;
                    pinnedCore[i][j] = true;
                }
        }
        // T259 : grille de borne de REMBLAI (naturel + cap anti-butte, avec
        // le feather de bord T177 pour rester coherent avec clampSmoothDelta).
        // Sans elle, les relaxations ci-dessous re-montaient en butte ce que
        // le clamp venait de borner (seconde plainte « montagne » du 14/10).
        int[][] riseLimit = null;
        int[][] refGrid = naturalReference(orig, x0, z0, w, h);
        // T278 (retour client 17/10 ~01h40 : « pourquoi y a il un grand trou
        // qui suit la structure ? elle devait s'inserer dans le sol, la le
        // sol est meme plus colle a la structure ! ») : GLACIS INTERNE. Le
        // cap de remblai T263 (+2 contact / +1 a 4 bl / 0 au-dela) interdisait
        // toute remontee reelle : sur un site en pente (sol structure Y0
        // au-dessus du naturel en contrebas), la couronne de contact restait
        // calee a naturel+2 = le FOSSE qui epouse le mur.
        // T282 (retour client 18/10 : « colle a la structure je vois une
        // montagne qui l'encadre de retour [...] tu as fait cette erreur au
        // cours de tes 4 dernieres versions ») : le profil T278 partait de
        // Y0+3 AU MUR et s'arretait au ruban 1..10 = le collet vertical
        // plaque au batiment revu sur T278, T279, T280 ET T281. Le glacier
        // descend desormais DEPUIS Y0 (le sol arrive AU NIVEAU de la base,
        // jamais au-dessus — regle dure), a raison de MAX_SLOPE_STEP par
        // anneau, SANS limite de ruban : l'allowance s'eteint d'elle-meme
        // quand le profil croise le naturel, donc la rampe se fond dans le
        // paysage au lieu de s'arreter en contrefort. Borne +16 blocs au
        // total et mini-trous T263 preserves en dessous (cf.
        // glacisRiseAllowance ; le profil du smooth et clampSmoothDelta
        // utilisent la meme regle : une seule pente, un seul plafond).
        if (refGrid != null) {
            riseLimit = new int[w][h];
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    int ddx = i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0);
                    int ddz = j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0);
                    int edgeDist = Math.min(Math.min(i, w - 1 - i), Math.min(j, h - 1 - j));
                    float edgeT = Math.max(0f, Math.min(1f, edgeDist / 16f));
                    float feather = edgeT * edgeT * (3f - 2f * edgeT);
                    int dd = Math.max(ddx, ddz);
                    int capDelta = riseCapNearEmprise(dd);
                    if (dd >= 1 && CLEARANCE_PLAN != null
                            && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
                        capDelta = Math.max(capDelta,
                                glacisRiseAllowance(dd, refGrid[i][j]));
                    }
                    riseLimit[i][j] = refGrid[i][j] + Math.round(capDelta * feather);
                }
            }
        }
        // T263 (run T261 du 15/10 03:49, client 03:52 : la montagne-boite
        // est TOUJOURS LA, « une passe ou au lieu de smooth vers le bas tu
        // smooth vers le haut ») : le « tablier bidirectionnel » T261
        // (plancher Y0+3 sur tout le ruban 1..10) est SUPPRIME — c'etait
        // lui qui FORCAIT le remblai vers le niveau de base et empilait la
        // colline autour de la structure. L'anti-boite T263 est porte par
        // riseCapNearEmprise (mini trous seulement : +2 contact, 0 au-dela
        // de 4 bl). La falaise p13 ne revient pas : la couronne descend
        // desormais en pente douce vers le naturel (drop libre au contact)
        // au lieu de tomber d'un mur ou de remblayer une butte.
        target = limitSlope(target, waterMask, w, h, sMinI, sMaxI, sMinJ, sMaxJ, x0, z0, pinnedCore, riseLimit);
        // limitSlope fait converger intérieur et extérieur et peut déplacer le
        // noyau après son bornage. Restaurer strictement Y0, sans nouvelle coupe
        // du monde : la couronne, elle, reste issue des deux smooths larges.
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            int y0 = CLEARANCE_PLAN.groundY();
            for (int i = Math.max(0, sMinI); i <= Math.min(w - 1, sMaxI); i++)
                for (int j = Math.max(0, sMinJ); j <= Math.min(h - 1, sMaxJ); j++)
                    target[i][j] = y0;
        }
        // La relaxation a pu deplacer des colonnes au-dela de la fenetre du lissage :
        // on reapplique la borne pour rester coherent avec la mesure finale.
        target = clampSmoothDelta(level, target, orig, waterMask, x0, z0, w, h, sMinI, sMaxI, sMinJ, sMaxJ);

        // Noise and slope relaxation must never alter water columns or the anchored footprint.
        //
        // T89 (B9) : niveau PLATEAU = hauteur d'origine la plus BASSE de
        // l'emprise (hors colonnes d'eau). Il sert de plancher au garde-fou
        // anti-tranchee ci-dessous.
        int plateauFloor = Integer.MIN_VALUE;
        {
            int pf = Integer.MAX_VALUE;
            for (int i = sMinI; i <= sMaxI && i < w; i++)
                for (int j = sMinJ; j <= sMaxJ && j < h; j++)
                    if (i >= 0 && j >= 0 && !waterMask[i][j] && orig[i][j] < pf) pf = orig[i][j];
            if (pf != Integer.MAX_VALUE) plateauFloor = pf + MAX_SLOPE_STEP;
            // (emprise entierement noyee : pas de plateau, le garde-fou s'eteint)
        }
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                // T121 : seule l'eau reste gelee. L'ancienne seconde condition
                // restaurait toute l'emprise a orig et annulait explicitement
                // chaque smooth calcule dans les chunks de la structure.
                // T288 (P2/P4) : au ruban de contact dd 1..8 la colonne
                // nappe garde la cible PLANCHEE (profil de rampe T284) au
                // lieu d'etre restauree a orig -- c'est ce forçage qui
                // envoyait `hm == orig` et privait la crique gelee au pied
                // du mur de toute reconstruction physique (tranchee beante
                // epousant les fondations). Hors ruban : comportement
                // historique strict (jamais toucher l'eau/la glace).
                if (waterMask[i][j]) {
                    int ddW = Math.max(i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0),
                            j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0));
                    if (ddW < 1 || ddW > 8) target[i][j] = orig[i][j];
                } else if (i >= sMinI - 6 && i <= sMaxI + 6 && j >= sMinJ - 6 && j <= sMaxJ + 6) {
                    // T89 (B9) : garde-fou anti-tranchee REDEFINI.
                    //
                    // AVANT : target = max(target, orig) -- « jamais sous le
                    // naturel ». Or le naturel juste au bord, c'est la PAROI de
                    // la montagne coupee par le rasement du footprint (mesure
                    // 29/09 : 40 a 111 blocs au-dessus du plateau) : le
                    // garde-fou restaurait la falaise a 1 bloc du batiment.
                    // C'est l'une des 4 causes directes du « coupe au couteau ».
                    //
                    // DESORMAIS : le plancher est min(naturel, plateau + 2).
                    //  - naturel PLUS BAS que le plateau (vallee, creux) :
                    //    min = naturel -> comportement historique intact
                    //    (jamais de tranchee sous le naturel proche) ;
                    //  - naturel PLUS HAUT (paroi de montagne coupee) :
                    //    min = plateau + 2 -> le fade peut abaisser la paroi,
                    //    mais JAMAIS sous le niveau du plateau (pas de fosse
                    //    au pied du batiment). Au-dela des 6 blocs, la
                    //    continuite est portee par limitSlope a convergence.
                    target[i][j] = Math.max(target[i][j], Math.min(orig[i][j], plateauFloor));
                }
            }
        }

        // === T244 : ANTI-FALAISE DE BORD DE ZONE ===
        // Mesure in vivo du diag symetrie (ci-dessous, runs lab 12/10) : les
        // pires marches (7 a 14 blocs) sont TOUTES a 1-2 colonnes du bord de
        // la zone (dist-emprise 22-24, le feather T177 y multiplie la fenetre
        // adaptative par ~0). La fenetre autorisee passe de ~1 bloc (bord) a
        // +18/+40 blocs (5 colonnes plus loin) : la cible clampee dessinait
        // une FALAISE nette en bord de zone sur les cotes a denivele, lisible
        // en jeu comme « smooth que sur 1 bord » (le seul bord sans denivele
        // paraissait fondu, les trois autres gardaient leur casse).
        // Correctif borne : une relaxation de pente (<= MAX_SLOPE_STEP)
        // limitee a la bande externe (20 colonnes, eau exclue), apres le
        // clamp et l'anti-tranchee. Le premier rang sert de pivot accolle au
        // naturel ; seule la zone lissee par le lissage se raccorde en pente
        // douce. La garantie y0 finale (ci-dessous) est inchangee.
        if (target.length != w || (w > 0 && target[0].length != h)) {
            deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] T244 edge-slope : shape inattendue de target {}x{} pour zone {}x{} -- ruban relache sur les dimensions REELLES",
                    target.length, w == 0 ? 0 : target[0].length, w, h);
            target = limitOuterEdgeSlope(target, waterMask,
                    target.length, w == 0 ? 0 : target[0].length);
        } else {
            target = limitOuterEdgeSlope(target, waterMask, w, h);
        }

        // T244 (suite) : RACCORD DE CONTACT au pied des murs. Le diag symetrie
        // localise la derniere marche residuelle exactement a la frontiere
        // emprise/couronne (ex. dragon v5 : p5, 96>91, dist-emprise 1) : le
        // restore y0 de l'emprise (ci-dessous) recreait une cassure nette la
        // ou la couronne restait plus basse (creux naturel ou ancien creusage
        // colle au mur -- la « zone creusee » du client). Le ruban externe ne
        // couvre pas cette frontiere interne. Meme mecanique que limitSlope,
        // confinee aux 10 premieres colonnes de la couronne, l'emprise
        // STRICTEMENT figee (pivot) : le restore y0 final conserve donc tout
        // son sens. Eau exclue. Aucun impact au-dela de 10 blocs des murs.
        target = limitContactSlope(target, waterMask, w, h, sMinI, sMaxI, sMinJ, sMaxJ, riseLimit);

        // T260 (ordre client 14/10 01:46 : « interdit a la zone trop proche de
        // la structure de faire 3 blocs de hauteur plus haut que le y sol
        // structure » + « tu smooth jusqu'a rendre plat ») : REGLE DURE DU
        // TABLIER. Dans le ruban de contact (dEm 1..10, meme ruban que
        // limitContactSlope), AUCUNE colonne ne depasse Y0+3 — la coupe d'une
        // paroi naturelle comprise (les « terrasses au pied / montagnes
        // frollantes » du run T259 venaient de cette coupe laissee libre).
        // La relaxation de contact est ensuite rejouee pour fondre la marche
        // que l'ecretage a pu creer dans la couronne. L'emprise reste figee Y0
        // par le restore ci-dessous.
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            int cap = CLEARANCE_PLAN.groundY() + 3;
            int clamped = 0;
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (waterMask != null && waterMask[i][j]) continue;
                    boolean inX = i >= sMinI && i <= sMaxI;
                    boolean inZ = j >= sMinJ && j <= sMaxJ;
                    if (inX && inZ) continue;                    // emprise : restore Y0 ci-dessous
                    int ddI = i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0);
                    int ddJ = j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0);
                    int dd = Math.max(ddI, ddJ);
                    if (dd < 1 || dd > 10) continue;             // ruban de contact 1..10
                    if (target[i][j] > cap) { target[i][j] = cap; clamped++; }
                }
            }
            target = limitContactSlope(target, waterMask, w, h, sMinI, sMaxI, sMinJ, sMaxJ, riseLimit);
            if (clamped > 0)
                deepluckyblock.util.DebugLog.structure(
                        "T260 tablier : {} colonnes du ruban de contact ecretees a Y0+3 (regle dure client)", clamped);
        }

        // T283 (retour client 20/10 : « en dessous du sol y0, il est INTERDIT
        // de creer un trou autour des blocs ; tu as un passe-air ») : la
        // relaxation de pente de contact (ci-dessus) descend chaque colonne
        // vers sa voisine la plus basse — colle au mur c'est exactement ce
        // qui creusait le « trou » sous le niveau de la rampe. DERNIER
        // GARDE-FOU avant le restore Y0 : dans le ruban dd 1..8, aucune
        // colonne ne reste sous le profil de la rampe de contact
        // (Y0 au mur, -2 par anneau, plancher PUR T284 inchange). Eau/glace exclues
        // (waterMask), emprise figee par le restore qui suit.
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            int flooredLate = contactFloorSweep(orig, target, waterMask, x0, z0, w, h,
                    sMinI, sMaxI, sMinJ, sMaxJ);
            if (flooredLate > 0)
                deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-STRUCTURE] T283 plancher de coupe (post-relaxation de contact) : {} colonnes "
                                + "relevees au profil de la rampe (Y0 au mur, -2 par anneau, plancher PUR T284) "
                                + "-- zero trou sous y0 colle aux fondations",
                        flooredLate);
        }

        // Garantie finale du noyau APRÈS tous les garde-fous numériques : aucune
        // étape du smooth ne peut relever l'emprise au-dessus du Y0.
        if (CLEARANCE_PLAN != null && CLEARANCE_PLAN.matches(level, structMin, structMax)) {
            int y0 = CLEARANCE_PLAN.groundY();
            // T305-BRUSH-COLLAR :
            //  1) Rayon force d'1 chunk (16 blocs, distance euclidienne) autour de la structure
            //     ou le sol est force bas dans [y0 - 2, y0] (aucune montagne collee aux entrees !).
            //  2) Smooth sous brush radial WorldEdit (convolution gaussienne 2D separable + enveloppe
            //     circulaire/stadium a contour organique, interieur inclus) : zero bordure carree/rectangulaire !
            applyWorldEditBrushAndLowCollar(orig, target, waterMask, x0, z0, w, h,
                    sMinI, sMaxI, sMinJ, sMaxJ, smoothRing, y0, level.getMinBuildHeight());
            for (int i = Math.max(0, sMinI); i <= Math.min(w - 1, sMaxI); i++)
                for (int j = Math.max(0, sMinJ); j <= Math.min(h - 1, sMaxJ); j++)
                    target[i][j] = y0;
        }

        // === T244 : DIAG SYMETRIE DU LISSAGE -- preuve « 4 bords » ===
        // Le client signale « smooth vers l'interieur mais que sur 1 bord, pas
        // les 4, zone creusee incluse ». Juste avant le rebuild, on mesure par
        // cote (N/S/E/O ; les coins sont rattaches au cote N/S) l'ampleur
        // REELLE du remodelage (moyenne et pire |cible - naturel|), le remblai
        // moyen (preuve que la zone creusee est incluse) et la pire marche
        // entre colonnes adjacentes, LOCALISEE (coordonnees monde, Y des deux
        // colonnes, distance a l'emprise) pour distinguer marche de contact
        // (casse au pied du mur), marche de bord de zone et marche naturelle.
        {
            double ampN = 0, ampS = 0, ampE = 0, ampW = 0;
            double rN = 0, rS = 0, rE = 0, rW = 0;
            int mxN = 0, mxS = 0, mxE = 0, mxW = 0, cN = 0, cS = 0, cE = 0, cW = 0;
            int[] st  = {0, 0, 0, 0};
            int[] stX = new int[4], stZ = new int[4], stA = new int[4], stB = new int[4], stD = new int[4];
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (waterMask[i][j]) continue;
                    boolean inX = i >= sMinI && i <= sMaxI;
                    boolean inZ = j >= sMinJ && j <= sMaxJ;
                    if (inX && inZ) continue; // emprise : plateau volontaire (y0)
                    int side = !inX && j < sMinJ ? 0 : (!inX && j > sMaxJ ? 1 : (inZ && i > sMaxI ? 2 : 3));
                    int d = Math.abs(target[i][j] - orig[i][j]);
                    if (side == 0)      { ampN += d; cN++; if (d > mxN) mxN = d; if (target[i][j] > orig[i][j]) rN += d; }
                    else if (side == 1) { ampS += d; cS++; if (d > mxS) mxS = d; if (target[i][j] > orig[i][j]) rS += d; }
                    else if (side == 2) { ampE += d; cE++; if (d > mxE) mxE = d; if (target[i][j] > orig[i][j]) rE += d; }
                    else                { ampW += d; cW++; if (d > mxW) mxW = d; if (target[i][j] > orig[i][j]) rW += d; }
                    for (int k = 0; k < 2; k++) {
                        int i2 = i + (k == 0 ? 1 : 0);
                        int j2 = j + (k == 0 ? 0 : 1);
                        if (i2 >= w || j2 >= h || waterMask[i2][j2]) continue;
                        int s = Math.abs(target[i2][j2] - target[i][j]);
                        if (s > st[side]) {
                            st[side] = s;
                            stX[side] = x0 + i;
                            stZ[side] = z0 + j;
                            stA[side] = target[i][j];
                            stB[side] = target[i2][j2];
                            stD[side] = Math.max(i < sMinI ? sMinI - i : (i > sMaxI ? i - sMaxI : 0),
                                                 j < sMinJ ? sMinJ - j : (j > sMaxJ ? j - sMaxJ : 0));
                        }
                    }
                }
            }
            deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] " + String.format(
                    "T246 symetrie lissage [ampleur moy/pire, remblai moy, marche max A>B @(x,z) dist-emprise, nb col] : "
                            + "N %.1f/%d +%.1f p%d %d>%d@(%d,%d) d%d n%d | S %.1f/%d +%.1f p%d %d>%d@(%d,%d) d%d n%d"
                            + " | E %.1f/%d +%.1f p%d %d>%d@(%d,%d) d%d n%d | O %.1f/%d +%.1f p%d %d>%d@(%d,%d) d%d n%d",
                    cN == 0 ? 0 : ampN / cN, mxN, cN == 0 ? 0 : rN / cN, st[0], stA[0], stB[0], stX[0], stZ[0], stD[0], cN,
                    cS == 0 ? 0 : ampS / cS, mxS, cS == 0 ? 0 : rS / cS, st[1], stA[1], stB[1], stX[1], stZ[1], stD[1], cS,
                    cE == 0 ? 0 : ampE / cE, mxE, cE == 0 ? 0 : rE / cE, st[2], stA[2], stB[2], stX[2], stZ[2], stD[2], cE,
                    cW == 0 ? 0 : ampW / cW, mxW, cW == 0 ? 0 : rW / cW, st[3], stA[3], stB[3], stX[3], stZ[3], stD[3], cW));
        }

        // Reconstruire en batch (toute la zone ; les cols sans changement sont skipees).
        // On passe aussi la heightmap CAPTUREE (despecklee) pour que rebuildColumn ne
        // re-interroge pas getHeight() : sur les colonnes corrompues ça remonterait
        // des tours. La hauteur de reference devient deterministe.
        rebuildTerrainBatched(level, target, orig, x0, z0, w, h, onDone);
    }

    /**
     * T305-BRUSH-COLLAR :
     *  - Force un rayon d'1 chunk (16 blocs euclidiens) autour de la structure dans [y0 - 2, y0]
     *    afin qu'aucune montagne abrupte ne bloque jamais les entrees de la structure.
     *  - Applique un lissage sous brush radial type WorldEdit (distance stadium/circulaire +
     *    contour organique domain-warpe + convolution gaussienne 2D separable incluant l'interieur).
     *  - En dehors du disque/stadium du brush (notamment dans les 4 coins carres de la boite),
     *    target == orig strictement : ZERO bordure rectangulaire ou coupe au couteau !
     */
    private static void applyWorldEditBrushAndLowCollar(int[][] orig, int[][] target, boolean[][] waterMask,
                                                        int x0, int z0, int w, int h,
                                                        int sMinI, int sMaxI, int sMinJ, int sMaxJ,
                                                        int smoothRing, int y0, int minBuild) {
        final double rCollar = FORCED_LOW_COLLAR_RADIUS; // 16.0 blocs = 1 chunk
        final double rBaseMax = Math.max(rCollar + 8.0, smoothRing - 1.5);
        final int validFloor = minBuild + 4;
        double[][] dGrid = new double[w][h];
        double[][] rMaxGrid = new double[w][h];
        double[][] field = new double[w][h];
        boolean[][] invalidOrig = new boolean[w][h];

        for (int i = 0; i < w; i++) {
            int wx = x0 + i;
            double dx = i < sMinI ? (sMinI - i) : (i > sMaxI ? (i - sMaxI) : 0.0);
            for (int j = 0; j < h; j++) {
                int wz = z0 + j;
                double dz = j < sMinJ ? (sMinJ - j) : (j > sMaxJ ? (j - sMaxJ) : 0.0);
                double dRad = Math.hypot(dx, dz);
                dGrid[i][j] = dRad;
                double warp = 2.2 * Math.sin(wx * 0.11 + wz * 0.07)
                            + 1.6 * Math.cos(wx * 0.06 - wz * 0.13);
                double localRMax = Math.max(rCollar + 6.0, Math.min(smoothRing - 0.5, rBaseMax + warp));
                rMaxGrid[i][j] = localRMax;
                if (orig[i][j] <= validFloor) {
                    invalidOrig[i][j] = true;
                    field[i][j] = orig[i][j];
                    continue;
                }

                boolean wet = waterMask != null && waterMask[i][j];
                if (wet) {
                    if (dRad >= 1.0 && dRad <= 8.0) {
                        field[i][j] = Math.min(target[i][j], y0);
                    } else {
                        field[i][j] = orig[i][j];
                    }
                    continue;
                }
                if (dRad <= 0.0) {
                    field[i][j] = y0; // interieur inclus dans le champ continu du brush
                } else if (dRad <= rCollar) {
                    // 1 chunk (16 blocs) autour de la structure : sol force dans [y0 - 2, y0] !
                    double dip = dRad <= 2.0 ? 0.0
                            : Math.min(2.0, 0.55 + 1.15 * ((dRad - 2.0) / (rCollar - 2.0))
                            + 0.28 * Math.sin(wx * 0.19 + wz * 0.17));
                    double collarCeil = y0 - dip;
                    if (orig[i][j] >= y0 - 2) {
                        field[i][j] = Math.max(y0 - 2.0, Math.min((double) orig[i][j], collarCeil));
                    } else {
                        // Vallee naturelle plus basse que y0 - 2 : soutien de fondation au contact puis pente douce
                        double valleyFloor = dRad <= 2.0 ? (y0 - 1.0)
                                : Math.max((double) orig[i][j], (y0 - 1.5) - (dRad - 2.0) * 0.85);
                        field[i][j] = Math.min(collarCeil, Math.max((double) orig[i][j], valleyFloor));
                    }
                } else if (dRad < localRMax) {
                    // Jupe radiale WorldEdit : quintic smoothstep C2 entre le col bas (dRad = 16) et le naturel intact
                    double u = (dRad - rCollar) / Math.max(1.0, localRMax - rCollar);
                    double s = u * u * u * (u * (u * 6.0 - 15.0) + 10.0);
                    double innerH = orig[i][j] >= y0 - 2
                            ? (y0 - 1.6)
                            : Math.max((double) orig[i][j], (y0 - 1.5) - (rCollar - 2.0) * 0.85);
                    double midSmooth = 0.35 * target[i][j] + 0.65 * orig[i][j];
                    double outerH = (1.0 - s) * midSmooth + s * orig[i][j];
                    field[i][j] = (1.0 - s) * innerH + s * outerH;
                } else {
                    // Hors du brush circulaire/stadium (coins carres inclus) : 100 % naturel intact !
                    field[i][j] = orig[i][j];
                }
            }
        }

        // Convolution gaussienne 2D separable type WorldEdit HeightMapFilter (2 passes, rayon 4, sigma 2.1),
        // interieur inclus, eau/glace exclues, modulee par l'enveloppe radiale pour 0 derive au bord externe.
        final int gRad = 4;
        final double sigma = 2.1;
        double[] kW = new double[2 * gRad + 1];
        for (int k = -gRad; k <= gRad; k++) kW[k + gRad] = Math.exp(-(k * k) / (2.0 * sigma * sigma));
        double[][] tmp = new double[w][h];
        double[][] blurred = new double[w][h];
        for (int pass = 0; pass < 2; pass++) {
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    if (invalidOrig[i][j] || (waterMask != null && waterMask[i][j] && (dGrid[i][j] < 1.0 || dGrid[i][j] > 8.0))) {
                        tmp[i][j] = orig[i][j];
                        continue;
                    }
                    double sum = 0.0, wSum = 0.0;
                    for (int k = -gRad; k <= gRad; k++) {
                        int ni = i + k;
                        if (ni < 0 || ni >= w || invalidOrig[ni][j]) continue;
                        if (waterMask != null && waterMask[ni][j] && (dGrid[ni][j] < 1.0 || dGrid[ni][j] > 8.0)) continue;
                        double wk = kW[k + gRad];
                        sum += field[ni][j] * wk;
                        wSum += wk;
                    }
                    tmp[i][j] = wSum > 0.0 ? sum / wSum : field[i][j];
                }
            }
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < h; j++) {
                    double dRad = dGrid[i][j];
                    double localRMax = rMaxGrid[i][j];
                    if (invalidOrig[i][j] || (waterMask != null && waterMask[i][j] && (dRad < 1.0 || dRad > 8.0)) || dRad >= localRMax) {
                        blurred[i][j] = orig[i][j];
                        continue;
                    }
                    double sum = 0.0, wSum = 0.0;
                    for (int k = -gRad; k <= gRad; k++) {
                        int nj = j + k;
                        if (nj < 0 || nj >= h || invalidOrig[i][nj]) continue;
                        if (waterMask != null && waterMask[i][nj] && (dGrid[i][nj] < 1.0 || dGrid[i][nj] > 8.0)) continue;
                        double wk = kW[k + gRad];
                        sum += tmp[i][nj] * wk;
                        wSum += wk;
                    }
                    double gVal = wSum > 0.0 ? sum / wSum : tmp[i][j];
                    // Fondu doux a l'approche du rayon externe du brush pour zero marche au raccord
                    double edgeDist = localRMax - dRad;
                    double alpha = edgeDist >= 6.0 ? 1.0 : Math.max(0.0, edgeDist / 6.0);
                    alpha = alpha * alpha * (3.0 - 2.0 * alpha);
                    blurred[i][j] = alpha * gVal + (1.0 - alpha) * orig[i][j];
                }
            }
            for (int i = 0; i < w; i++) System.arraycopy(blurred[i], 0, field[i], 0, h);
        }

        // Quantification finale + garanties dures client :
        //  - dRad == 0 : y0
        //  - 0 < dRad <= 16 (1 chunk autour de la structure) : plafond strict <= y0, et dans [y0 - 2, y0]
        //    des que le relief naturel etait >= y0 - 2 (montagnes rasees proprement devant les entrees !)
        //  - dRad >= localRMax : orig intact (aucun coin rectangulaire !)
        int lowCollarCols = 0;
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                if (invalidOrig[i][j]) {
                    target[i][j] = orig[i][j];
                    continue;
                }
                double dRad = dGrid[i][j];
                double localRMax = rMaxGrid[i][j];
                if (waterMask != null && waterMask[i][j]) {
                    if (dRad < 1.0 || dRad > 8.0) target[i][j] = orig[i][j];
                    else target[i][j] = Math.min((int) Math.round(field[i][j]), y0);
                    continue;
                }
                if (dRad <= 0.0) {
                    target[i][j] = y0;
                } else if (dRad >= localRMax) {
                    target[i][j] = orig[i][j];
                } else {
                    int q = (int) Math.round(field[i][j]);
                    if (dRad <= 2.0) {
                        q = Math.min(y0, Math.max(orig[i][j] >= y0 - 1 ? y0 - 1 : Math.min(orig[i][j], y0 - 1), q));
                        if (orig[i][j] >= y0 - 2 && q < y0 - 1) q = y0 - 1;
                    } else if (dRad <= rCollar) {
                        if (q > y0) q = y0;
                        if (orig[i][j] >= y0 - 2) {
                            // Montagne / colline / plaine : force dans [y0 - 2, y0] (et <= y0 - 1 si montagne > y0 + 2)
                            int hiCap = orig[i][j] > y0 + 2 ? (y0 - 1) : y0;
                            q = Math.max(y0 - 2, Math.min(hiCap, q));
                        }
                        lowCollarCols++;
                    }
                    target[i][j] = q;
                }
            }
        }
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-AI][T305-BRUSH] Brush radial WorldEdit + col bas 1-chunk (r={} blocs, jupe max={}) : {} colonnes du col forcees dans [{}..{}]",
                (int) rCollar, smoothRing, lowCollarCols, y0 - 2, y0);
    }

    /**
     * RE-ANALYSE DU TERRAIN VU DE HAUT : comble les failles et les marches.
     *
     * Demande utilisateur : « re analyse du terrain vu de haut pour remplir les
     * potentielles failles / trous, faut vraiment un rendu nature, des tas
     * smooth et pas qui perdent d'un coup 3 blocs ».
     *
     * Deux defauts traites, en travaillant sur la heightmap de surface :
     *
     *  1. FAILLES : une colonne nettement plus basse que TOUTES ses voisines
     *     (puits d'un bloc de large laisse par le carve ou un decor). On la
     *     remonte au niveau de la mediane du voisinage.
     *
     *  2. MARCHES ABRUPTES : une difference de plus de {@code maxStep} blocs
     *     entre deux colonnes adjacentes. On comble la marche par palier, ce
     *     qui transforme une chute seche de 3+ blocs en pente douce.
     *
     * Plusieurs passes, car combler une marche peut en reveler une autre plus
     * loin. Les colonnes de l'emprise protegee ne sont jamais touchees.
     */
    private static void startGapStepPass(ServerLevel level, BlockPos min, BlockPos max, int maxStep, Runnable onDone) {
        new GapStepPass(level, min, max, maxStep, onDone).slice();
    }

    /**
     * Ancienne version SYNCHRONE, desormais decoupee en tranches (voir
     * {@link GapStepPass}). Elle tenait le thread serveur pendant les 3 passes
     * sur ~30 000 colonnes (mesure en jeu : un tick de 8 917 ms juste apres
     * « decorate 2/5 : fillGapsAndSteps debut »).
     */
    private static final class GapStepPass {
        private final ServerLevel level;
        private final BlockPos min, max;
        private final int maxStep;
        private final Runnable onDone;
        private final int x0, z0, w, h;
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)

        /** Heightmap de la passe courante (reconstruite a chaque passe, comme avant). */
        private int[][] hm;
        private int bandCursor, passIdx, i = 1, j = 1;
        private int filled, stepped, changedThisPass, slices;

        GapStepPass(ServerLevel level, BlockPos min, BlockPos max, int maxStep, Runnable onDone) {
            this.level = level; this.min = min; this.max = max;
            this.maxStep = maxStep; this.onDone = onDone;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
            int ring = terrainRing();
            this.x0 = min.getX() - ring;
            this.z0 = min.getZ() - ring;
            this.w = max.getX() + ring - x0 + 1;
            this.h = max.getZ() + ring - z0 + 1;
        }

        private void resume() {
            deepluckyblock.util.TerrainChain.heartbeat();
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
        }

        void slice() {
            slices++;
            deepluckyblock.util.TerrainChain.heartbeat();
            deepluckyblock.util.ChunkKeeper.keep(level);
            // Portillon de zone : jamais d'acces bloc au chunk absent (sinon
            // getHeight/getBlockState generent le chunk en plein tick).
            if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)) { resume(); return; }

            long deadline = System.currentTimeMillis() + SLICE_BUDGET_MS;

            // 1) capture de la heightmap par bandes (jamais 30 000 colonnes d'un coup)
            if (hm == null) {
                if (bandCursor == 0) hm = new int[w][h];
                while (bandCursor < w) {
                    int band = Math.min(BAND_COLUMNS, w - bandCursor);
                    int[][] part = deepluckyblock.util.SafeSurface.captureHeightmap(level, x0 + bandCursor, z0, band, h);
                    for (int k = 0; k < band; k++) hm[bandCursor + k] = part[k];
                    bandCursor += band;
                    if (System.currentTimeMillis() >= deadline) { resume(); return; }
                }
            }

            // 2) balayage des colonnes interieures (logique IDENTIQUE a l'origine)
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            while (i < w - 1) {
                while (j < h - 1) {
                    int x = x0 + i, z = z0 + j;
                    if (!isProtected(x, z)) {
                        int y = hm[i][j];
                        int[] nb = { hm[i - 1][j], hm[i + 1][j], hm[i][j - 1], hm[i][j + 1] };
                        int lowestNb = Math.min(Math.min(nb[0], nb[1]), Math.min(nb[2], nb[3]));
                        int medianNb;
                        { int[] sorted = nb.clone(); java.util.Arrays.sort(sorted); medianNb = (sorted[1] + sorted[2]) / 2; }

                        // 1) FAILLE : plus basse que TOUS ses voisins d'au moins 2.
                        if (y <= lowestNb - 2) {
                            int target = Math.min(medianNb, y + 6); // garde-fou anti-remplissage massif
                            for (int yy = y + 1; yy <= target; yy++) {
                                BlockState cur = level.getBlockState(m.set(x, yy, z));
                                // T87 (B7 « TU CREUSE ») : on ne comble que l'AIR. Avant, le break
                                // n'excluait que les FLUIDES : tout bloc SOLIDE au-dessus d'une
                                // heightmap sous-evaluee etait ECRASE en grass/dirt. Or les passes
                                // a FAST_FLAG ne recalculent pas les heightmaps : au centre de la
                                // citadel l'anneau venait d'etre retouche, la capture lisait trop
                                // bas et 2 199 blocs ont ete reecrits en une seconde -- le terrain
                                // paraissait litteralement creuse. Desormais, le premier bloc
                                // existant (solide OU fluide OU plante) ARRETE la colonne : jamais
                                // aucun bloc existant n'est remplace (regle « combler, jamais creuser »).
                                if (!cur.isAir()) break;
                                level.setBlock(m, (yy == target)
                                        ? Blocks.GRASS_BLOCK.defaultBlockState()
                                        : Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                                filled++; changedThisPass++;
                            }
                        } else {
                            // 2) MARCHE ABRUPTE : plus de maxStep blocs sous un voisin.
                            int highestNb = Math.max(Math.max(nb[0], nb[1]), Math.max(nb[2], nb[3]));
                            if (highestNb - y > maxStep) {
                                int target = Math.min(y + (highestNb - y - maxStep), y + 4);
                                for (int yy = y + 1; yy <= target; yy++) {
                                    BlockState cur = level.getBlockState(m.set(x, yy, z));
                                    // T87 : meme regle que la faille -- l'AIR uniquement, jamais
                                    // l'ecrasement d'un bloc existant (marche essuyant une heightmap
                                    // perimee = falaise/terrain reel rabote a la terre).
                                    if (!cur.isAir()) break;
                                    level.setBlock(m, (yy == target)
                                            ? Blocks.GRASS_BLOCK.defaultBlockState()
                                            : Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                                    stepped++; changedThisPass++;
                                }
                            }
                        }
                    }
                    j++;
                    if (System.currentTimeMillis() >= deadline) { resume(); return; }
                }
                j = 1; i++;
            }

            // 3) fin de passe : on repart pour une passe si ca bougeait encore
            if (changedThisPass == 0 || passIdx >= 2) {
                if (filled > 0 || stepped > 0)
                    deepluckyblock.util.DebugLog.structure(
                            "fillGapsAndSteps : {} blocs de faille combles, {} blocs de marche adoucis (seuil {}) -- {} tranches, {} ms",
                            filled, stepped, maxStep, slices, deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier);
                if (onDone != null) onDone.run();
                return;
            }
            passIdx++; changedThisPass = 0; i = 1; j = 1; hm = null; bandCursor = 0;
            resume();
        }
    }

    /**
     * BOUCLE ANTI-FUITE D'EAU, avec barriere irreguliere.
     *
     * Demande utilisateur : « recheck de l'eau, qui fuit, etc, si lac vide re
     * remplir a niveau, fixwater, verifier si en resultat du fixwater il y a
     * des blocs d'eau pas complets et en mouvement, si c'est le cas creer une
     * barriere non droite pour bloquer l'eau, retirer l'eau et re essayer de
     * fixwater, jusqu'a ce que ca fuie plus, a chaque fois on analyse ou ca
     * fuit et on bloque ».
     *
     * Chaque iteration :
     *   1. repere les blocs d'eau NON PLEINS (donc en ecoulement) ;
     *   2. pour chacun, monte une barriere de terrain sur les cotes ouverts --
     *      barriere IRREGULIERE : hauteur variable par bruit, jamais une ligne
     *      droite ;
     *   3. retire l'eau qui coule encore, puis relance fixWaterNearStructure
     *      pour reconvertir les filets restants en sources.
     * On repete jusqu'a ce qu'il n'y ait plus aucune fuite, ou au plus
     * {@code maxIter} fois.
     *
     * @return true si la zone est etanche a la fin
     */
    private static void startSealLeaksPass(ServerLevel level, BlockPos min, BlockPos max, int maxIter, Runnable onDone) {
        new SealLeaksPass(level, min, max, maxIter, onDone).slice();
    }

    /**
     * Etancheite de l'eau, decoupee en tranches (T6).
     *
     * <p>Ancienne version SYNCHRONE : jusqu'a 8 iterations, chacune balayant
     * toute la zone (~34 000 colonnes, 26 blocs verticaux) PUIS lancant
     * {@code fixWaterNearStructure} -- le tout dans le meme tick.
     */
    private static final class SealLeaksPass {
        private final ServerLevel level;
        private final BlockPos min, max;
        private final int maxIter;
        private final Runnable onDone;
        private final int x0, z0, x1, z1;
        private final long seed;
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)
        private final BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        private final BlockPos.MutableBlockPos n = new BlockPos.MutableBlockPos();
        private final List<int[]> leaks = new ArrayList<>();

        private int iter, scanX, scanZ, applyIdx, walled, drained, slices;
        private boolean applying = false;

        SealLeaksPass(ServerLevel level, BlockPos min, BlockPos max, int maxIter, Runnable onDone) {
            this.level = level; this.min = min; this.max = max;
            this.maxIter = maxIter; this.onDone = onDone;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
            // Only protect the building; exterior cut ponds are restored by fixLiquids.
            int ring = 6;
            this.x0 = min.getX() - ring; this.x1 = max.getX() + ring;
            this.z0 = min.getZ() - ring; this.z1 = max.getZ() + ring;
            this.scanX = x0; this.scanZ = z0;
            this.seed = level.getSeed() ^ ((long) min.getX() * 7321L) ^ ((long) min.getZ() * 1517L);
        }

        private void resume() {
            deepluckyblock.util.TerrainChain.heartbeat();
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
        }

        /** Une colonne : ou l'eau fuit-elle ? (logique identique a l'origine) */
        private void scanColumn(int x, int z) {
            int surf = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
            for (int y = Math.min(surf + 2, level.getMaxBuildHeight() - 1);
                 y >= Math.max(surf - 24, level.getMinBuildHeight() + 1); y--) {
                var fs = level.getBlockState(m.set(x, y, z)).getFluidState();
                if (fs.isEmpty() || !fs.is(net.minecraft.tags.FluidTags.WATER)) continue;
                // Eau NON PLEINE = en mouvement (elle s'ecoule).
                if (!fs.isSource()) { leaks.add(new int[]{x, y, z}); break; }
                // Source dont un voisin lateral est a l'air : elle va fuir.
                for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    if (level.getBlockState(n.set(x + d[0], y, z + d[1])).isAir()) {
                        leaks.add(new int[]{x, y, z});
                        break;
                    }
                }
                break;
            }
        }

        void slice() {
            slices++;
            deepluckyblock.util.TerrainChain.heartbeat();
            deepluckyblock.util.ChunkKeeper.keep(level);
            if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)) { resume(); return; }

            long deadline = System.currentTimeMillis() + SLICE_BUDGET_MS;

            if (!applying) {
                if (iter >= maxIter) {
                    deepluckyblock.util.DebugLog.structure(
                            "sealWaterLeaks : {} iterations atteintes, des fuites peuvent subsister ({} tranches, {} ms)",
                            maxIter, slices, deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier);
                    if (onDone != null) onDone.run();
                    return;
                }
                // 1) repérage des fuites, colonne par colonne
                while (scanX <= x1) {
                    while (scanZ <= z1) {
                        scanColumn(scanX, scanZ);
                        scanZ++;
                        if (System.currentTimeMillis() >= deadline) { resume(); return; }
                    }
                    scanZ = z0;
                    scanX++;
                }
                if (leaks.isEmpty()) {
                    if (iter > 0)
                        deepluckyblock.util.DebugLog.structure(
                                "sealWaterLeaks : zone etanche apres {} iteration(s)", iter);
                    if (onDone != null) onDone.run();
                    return;
                }
                applying = true;
                applyIdx = 0;
            }

            // 2) barrage irregulier + vidange des filets
            while (applyIdx < leaks.size()) {
                int[] lk = leaks.get(applyIdx);
                int x = lk[0], y = lk[1], z = lk[2];
                // Barriere IRREGULIERE : la hauteur suit un bruit, donc jamais
                // un mur droit -- on veut une berge, pas une digue.
                for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    int nx = x + d[0], nz = z + d[1];
                    if (!level.getBlockState(n.set(nx, y, nz)).isAir()) continue;
                    double noise = valueNoise2D(seed, nx * 0.21, nz * 0.21);
                    int extra = 1 + (int) Math.round((noise + 1.0) * 1.2); // 1..3
                    for (int yy = y; yy <= Math.min(y + extra, level.getMaxBuildHeight() - 1); yy++) {
                        if (!level.getBlockState(n.set(nx, yy, nz)).isAir()) continue;
                        level.setBlock(n, (yy == y + extra)
                                ? Blocks.GRASS_BLOCK.defaultBlockState()
                                : Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                        walled++;
                    }
                }
                var fs = level.getBlockState(m.set(x, y, z)).getFluidState();
                if (!fs.isEmpty() && !fs.isSource()) {
                    level.setBlock(m, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                    drained++;
                }
                applyIdx++;
                if (System.currentTimeMillis() >= deadline) { resume(); return; }
            }

            deepluckyblock.util.DebugLog.structure(
                    "sealWaterLeaks iteration {} : {} fuites, {} blocs de barriere, {} blocs d'eau retires",
                    iter + 1, leaks.size(), walled, drained);
            iter++;
            leaks.clear(); applying = false; applyIdx = 0;
            walled = 0; drained = 0; scanX = x0; scanZ = z0;
            // L'eau est refixee AVANT de re-analyser, comme dans la version
            // d'origine : sinon on bouclerait sur les memes filets.
            fixWaterNearStructure(level, min, max, 20, this::slice);
        }
    }

    /**
     * Emprise a NE JAMAIS toucher pendant un smooth (null = aucune protection).
     *
     * Les smooths rejoues APRES le paste doivent lisser le terrain alentour
     * sans raboter ni enterrer le batiment : le smooth raisonne en heightmap
     * (une seule hauteur par colonne) et ecraserait la structure. On memorise
     * donc l'emprise a proteger juste avant l'appel.
     */
    /** Horodatage de debut de phase, pour chronometrer chaque etape. */
    private static long PHASE_T0 = 0L;

    /** Log d'etape avec temps ecoule depuis le debut de la generation. */
    private static long LAST_STEP_MS = 0L;

    /**
     * B3 : rearme UNIQUEMENT le chrono inter-etapes ({@link #LAST_STEP_MS}),
     * sans toucher au bracket de phase ({@link #PHASE_T0}). A appeler au depart
     * des pipelines qui n'entrent PAS par prepZone (ex. l'Everest) : sinon leur
     * premiere etape mesurerait l'inactivite depuis la structure precedente.
     */
    public static void resetStepClock() {
        LAST_STEP_MS = 0L;
    }

    // ================================================================
    // T291 (B) : POULS DE PHASE (anti-silence).
    // La campagne serveur T290 (10/10 runs) a montre des silences de
    // plusieurs minutes dans le journal : la derniere phase utile loggee
    // (audit neige final) precedait 13 min de vide -- impossible a
    // attribuer a une passe precise (le mot « inventer » est interdit :
    // on mesure). Le pouls re-logue la phase en cours toutes les
    // PULSE_TICKS ticks tant que la chaine tourne ; il s'eteint au
    // relachement de la chaine (pulseStop) ou a l'arret du serveur.
    // Cout : un log toutes les 10 s pendant le pipeline, zero action
    // sur le monde. Active uniquement en mode debug structure (flags
    // -Ddlb.debug=true -Ddlb.structure=true), donc transparent pour le
    // client qui ne les met pas.
    // ================================================================
    private static final int PULSE_TICKS = 200;    // 10 s a 20 TPS
    private static volatile boolean PULSE_ON = false;
    private static volatile long PULSE_T0 = 0L;

    private static void pulseStart(ServerLevel level, String what) {
        PULSE_T0 = System.currentTimeMillis();
        PULSE_ON = true;
        pulseBeat(level, what, 0);
    }

    private static void pulseStop() {
        PULSE_ON = false;
    }

    private static void pulseBeat(final ServerLevel level, final String what, final int beat) {
        if (!PULSE_ON) return;
        try {
            if (level == null || level.getServer() == null || !level.getServer().isRunning()) {
                PULSE_ON = false;
                return;
            }
            long waitedS = (System.currentTimeMillis() - PULSE_T0) / 1000L;
            deepluckyblock.util.DebugLog.structure(
                    "pouls {} : phase <<{}>> en cours depuis {} s (battement {})",
                    what, deepluckyblock.util.DebugLog.phaseNow(), waitedS, beat);
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + PULSE_TICKS,
                    () -> pulseBeat(level, what, beat + 1));
        } catch (Throwable t) {
            PULSE_ON = false;   // jamais fatal : le pouls est de l'instrumentation
        }
    }

    private static void step(String label) {
        long nowMs = System.currentTimeMillis();
        deepluckyblock.util.DebugLog.structure("[{} s] {}",
                String.format("%.1f", (nowMs - PHASE_T0) / 1000.0), label);
        // T16 : fil rouge de phase (lu par la sonde de tick) + duree REELLE de
        // l'etape qui vient de finir. Les passes decoupees affichent une duree
        // de travail cumulee (ex. « 12 000 ms ») qui ne dit pas si le serveur
        // tournait a 20 TPS ou a 2 TPS : cet ecart-ci, si.
        deepluckyblock.util.DebugLog.setPhase(label);
        // B3 (garde) : ne jamais mesurer un delta INTER-GENERATIONS. Un chemin qui
        // commencerait par step() SANS passer par prepZone (ou tout oubli futur de
        // rearmement) heriterait d'un LAST_STEP_MS d'une structure precedente ; le
        // test ci-dessous jette ce cas (le step precedent doit appartenir au
        // pipeline courant, c'est-a-dire posterieur a PHASE_T0).
        if (LAST_STEP_MS != 0L && LAST_STEP_MS >= PHASE_T0) {
            long delta = nowMs - LAST_STEP_MS;
            // Campagne /2 : delta REEL de CHAQUE etape, visible dans les
            // annotations CI (zero comportement -- instrumentation seule).
            if (delta >= 500L) {
                deepluckyblock.util.DebugLog.structure(
                        "[DLB-STEP] {} ms -- {}", delta, label);
            }
            if (delta >= 3000L) {
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] l'etape qui vient de finir a pris {} ms de temps REEL ({})"
                                + " -- voir [DLB-LAGPROBE] pour le detail par tick", delta, label);
            }
        }
        LAST_STEP_MS = nowMs;
    }

    private static BlockPos PROTECT_MIN = null, PROTECT_MAX = null;

    public static void protectFootprint(BlockPos min, BlockPos max) {
        PROTECT_MIN = min; PROTECT_MAX = max;
    }
    public static void clearFootprintProtection() {
        PROTECT_MIN = null; PROTECT_MAX = null;
    }

    /** La colonne appartient-elle a l'emprise protegee (marge incluse) ? */
    private static boolean isProtected(int x, int z) {
        if (PROTECT_MIN == null) return false;
        final int margin = 1;
        return x >= PROTECT_MIN.getX() - margin && x <= PROTECT_MAX.getX() + margin
            && z >= PROTECT_MIN.getZ() - margin && z <= PROTECT_MAX.getZ() + margin;
    }

    private static void rebuildTerrainBatched(ServerLevel level, int[][] hm, int[][] orig, int x0, int z0,
                                              int w, int h, Runnable onDone) {
        // Toutes les colonnes de la zone (l'emprise n'est plus figee : le fade
        // la fait passer en douceur vers le terrain naturel).
        // cols = { x, z, targetY, origY } : origY est la hauteur capturee (despecklee)
        // au debut du smooth. On la donne a rebuildColumn au lieu de laisser
        // re-interroger getHeight() (corrompue sur les coins de chunk).
        List<int[]> cols = new ArrayList<>();
        // T82 : colonnes du lissage dont le chunk manquait lors de la capture --
        // elles etaient AUTREFOIS sautees en silence (continue) et leur vieux
        // terrain restait en place. Elles sont reconstruites des l'arrivee du
        // chunk (voir finishRebuildPasses).
        final List<int[]> missed = new ArrayList<>();
        int minValidOrig = level.getMinBuildHeight() + 4;
        for (int i = 0; i < w; i++)
            for (int j = 0; j < h; j++) {
                int wx = x0 + i, wz = z0 + j;
                // T304 : en pre-paste (PASTED_OCCUPIED vide), AUCUN bloc de structure n'est encore pose !
                // Sauter isProtected(wx, wz) laissait toute la STONE/GRAVEL rasee par ClearFootprintJob
                // a nu sous et autour de la structure (screen client 14.37.37) !
                if ((!PASTED_OCCUPIED.isEmpty() && isProtected(wx, wz)) || orig[i][j] <= minValidOrig) continue;
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, wx, wz)) {
                    if (hm[i][j] != orig[i][j]) {
                        missed.add(new int[]{wx, wz, hm[i][j], orig[i][j]});
                    }
                    continue;
                }
                if (hm[i][j] == orig[i][j]) {
                    // T305 : si ClearFootprintJob a rase une montagne au-dessus de y0 dans l'emprise,
                    // orig[i][j] vaut deja y0 mais le bloc en surface est reste en STONE/GRAVEL nu.
                    // On inclut uniquement ces colonnes rasees pour les habiller en GRASS_BLOCK + DIRT
                    // dans la meme passe palette O(1) !
                    net.minecraft.world.level.chunk.LevelChunk lcCheck =
                            level.getChunkSource().getChunkNow(wx >> 4, wz >> 4);
                    if (lcCheck == null) continue;
                    BlockState topSt = lcCheck.getBlockState(new BlockPos(wx, hm[i][j], wz));
                    if (!isNaturalTerrain(topSt) || isIceFamily(topSt)
                            || topSt.is(Blocks.GRASS_BLOCK) || topSt.is(Blocks.PODZOL)
                            || topSt.is(Blocks.MYCELIUM) || topSt.is(Blocks.SAND)
                            || topSt.is(Blocks.RED_SAND) || topSt.is(Blocks.SNOW_BLOCK)) {
                        continue;
                    }
                }
                cols.add(new int[]{wx, wz, hm[i][j], orig[i][j]});
            }
        Runnable finish = () -> finishRebuildPasses(level, missed, onDone);
        if (cols.isEmpty()) { finish.run(); return; }
        // T303-PERF / T305-PALETTE : tri par chunk (cx, cz) + ecriture directe dans les palettes de sections
        cols.sort((a, b) -> {
            int c = Integer.compare(a[0] >> 4, b[0] >> 4);
            return c != 0 ? c : Integer.compare(a[1] >> 4, b[1] >> 4);
        });
        final BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        final int[] cursor = {0};
        final Runnable[] stepSlice = new Runnable[1];
        stepSlice[0] = () -> {
            long deadlineNs = System.nanoTime() + 45_000_000L; // T305 : en palette directe, ~15 000 colonnes prennent ~20 ms
            int i = cursor[0];
            int sz = cols.size();
            deepluckyblock.util.DebugLog.setPhase("rebuildTerrain " + i + "/" + sz);
            int curCx = Integer.MIN_VALUE, curCz = Integer.MIN_VALUE;
            net.minecraft.world.level.chunk.LevelChunk curChunk = null;
            long[] chunkMask = {0L};
            while (i < sz) {
                int[] c = cols.get(i++);
                int ccx = c[0] >> 4, ccz = c[1] >> 4;
                if (ccx != curCx || ccz != curCz) {
                    if (curChunk != null && chunkMask[0] != 0L) {
                        flushChunkSections(level, curChunk, chunkMask[0]);
                        chunkMask[0] = 0L;
                    }
                    curCx = ccx; curCz = ccz;
                    curChunk = deepluckyblock.util.SafeSurface.loaded(level, ccx, ccz)
                            ? level.getChunkSource().getChunkNow(ccx, ccz) : null;
                }
                rebuildColumnSection(level, curChunk, mut, c[0], c[1], c[2], c[3], chunkMask);
                if ((i & 255) == 0 && System.nanoTime() >= deadlineNs) break;
            }
            if (curChunk != null && chunkMask[0] != 0L) {
                flushChunkSections(level, curChunk, chunkMask[0]);
                chunkMask[0] = 0L;
            }
            cursor[0] = i;
            if (i < sz) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, stepSlice[0]);
            } else {
                finish.run();
            }
        };
        stepSlice[0].run();
    }

    /**
     * T82 : cloture d'un lissage/reconstruction -- si des colonnes attendaient
     * leur chunk, on les re-enregistre pour chargement et on relance leur
     * reconstruction par reprises (meme plafond T70 que les passes) AVANT de
     * liberer la suite du pipeline (le paste ne depasse jamais une colonne
     * traitable). Seul un chunk jamais revenu apres {@link #MAX_MISS_RETRIES}
     * reprises termine avec une alerte honnete.
     */
    private static void finishRebuildPasses(ServerLevel level, java.util.List<int[]> missed, Runnable onDone) {
        finishRebuildPasses(level, missed, onDone, 0);
    }

    private static void finishRebuildPasses(ServerLevel level, java.util.List<int[]> missed,
                                            Runnable onDone, int retries) {
        if (missed.isEmpty() || retries >= MAX_MISS_RETRIES) {
            if (!missed.isEmpty())
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-STRUCTURE] rebuildTerrain : {} colonne(s) restent non lissees "
                                + "(chunk jamais charge apres {} reprises T82) -- le reste est termine.",
                        missed.size(), retries);
            if (onDone != null) onDone.run();
            return;
        }
        if (retries == 0)
            deepluckyblock.util.DebugLog.structure(
                    "rebuildTerrain : T82 -- {} colonne(s) attendent un chunk (re-enregistrees pour chargement)",
                    missed.size());
        reregisterMissedColumnChunks(level, missed, "rebuildTerrain", retries);
        TestProcedure.schedule(level, TestProcedure.currentTick(level) + MISS_RETRY_TICKS, () -> {
            BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
            for (java.util.Iterator<int[]> it = missed.iterator(); it.hasNext(); ) {
                int[] c = it.next();
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, c[0], c[1])) continue;
                try { rebuildColumn(level, mut, c[0], c[1], c[2], c[3]); } catch (Throwable ignored) { }
                it.remove();
            }
            finishRebuildPasses(level, missed, onDone, retries + 1);
        });
    }

    // Despeckle de la heightmap capturee : remplace toute valeur aberrante (coins
    // de chunk ou la heightmap est corrompue et renvoie le minBuildHeight) par la
    // mediane des 8 voisins.
    //
    // BUG TROUVE (trace litterale, logs a l'appui - voir dernierslogs3.txt) : le
    // critere additionnel "Math.abs(v - med) > 40" ne detecte PAS que la
    // corruption de coin de chunk, il declenche aussi sur tout relief NATUREL et
    // REEL (falaise, colline, pente) des que deux colonnes voisines different de
    // plus de 40 blocs, ce qui est courant en terrain accidente. Preuve chiffree :
    // pour la citadelle (zone 216x232 = 50112 colonnes), ce critere a "corrige"
    // 49362 colonnes (98.5% de la zone) en un seul passage. Une vraie corruption
    // de coin de chunk ne touche qu'~1 colonne par chunk (224 chunks preloades
    // ici -> ~224 attendues, pas 49362 : facteur ~220x trop eleve). Ce despeckle
    // ecrasait donc du relief reel vers la mediane locale AVANT les passes de flou
    // (7x7 x50 puis 15x15 x12), qui diffusaient ensuite cette heightmap deja
    // aplatie sur toute la couronne (jusqu'a 74-80 blocs de rayon) -> plateau
    // artificiel uniforme = le "mur/montagne au sommet plat" rapporte en jeu.
    //
    // FIX : on ne corrige plus que le vrai signal de corruption (valeur au ras du
    // bedrock, "v < floor"), qui est le seul cas documente de heightmap corrompue
    // aux coins de chunk. Le relief reel n'est plus touche ici : c'est le fade
    // (anchor/peak/decroissance) de smoothPass() qui a deja la charge de fondre
    // la structure dans le terrain reel, quelle que soit sa forme.
    // =========================================================================
    // BRUIT DE VALEUR (value noise) — utilitaire de naturalisation
    // =========================================================================
    //
    // Petit generateur de bruit coherent, sans dependance et deterministe pour
    // une graine donnee. Sert a casser toutes les regularites geometriques du
    // pipeline (bordures de fade, relief de rappel), qui sont la cause des
    // rendus "trop parfaits" signales en jeu.
    //
    // Deterministe = deux appels sur la meme colonne donnent la meme valeur,
    // donc le terrain est stable si la zone est regeneree, et deux structures
    // voisines ne produisent pas de raccord incoherent.
    //
    // Retour dans [-1, 1].

    /**
     * Comble les CREVASSES etroites de la heightmap capturee.
     *
     * FIX (rapporte en jeu : "des grosses creuvases", "les trous dans le terrain
     * ont ete mal geres, il faut que ton programme voie la zone en grand, avec
     * les couches y, d'abord il applanit un max").
     *
     * Une crevasse se reconnait a une colonne nettement PLUS BASSE que ses
     * voisines DANS TOUTES LES DIRECTIONS (un ravin, un trou). C'est different
     * d'une falaise ou d'une pente, ou le denivele n'existe que d'un seul cote :
     * ce test directionnel est justement ce qui evite de raboter du relief reel.
     *
     * Lecon du bug precedent (documente au-dessus de despeckleHeightmap) : un
     * critere trop large avait "corrige" 98.5% des colonnes et rase le paysage.
     * Ici on impose donc trois garde-fous cumulatifs :
     *   - la colonne doit etre plus basse que la mediane de son voisinage d'au
     *     moins CREVASSE_MIN_DEPTH blocs (trou franc, pas une ondulation) ;
     *   - elle doit etre entouree de terrain plus haut sur les 4 axes (ravin
     *     ferme, pas un bord de falaise ni une descente vers un lac) ;
     *   - on ne remonte JAMAIS au-dessus de la mediane locale (on comble le
     *     trou, on ne cree pas de bosse).
     */
    /** T261 (retour client run T260, 14/10 03:07 : « Wtf il y a des trous » —
     *  crevasse de ~12-16 blocs de large avec lave au fond, au bord de la zone
     *  de raccord) : le rayon 3 historique ne voyait que les ravins etroits
     *  (les berges sortaient de la fenetre d'analyse). Double passe : R=3
     *  (comportement historique intact) puis R=7 qui attrape les fosses et
     *  crevasses larges ordinaires avant le flou — la cible redevient une
     *  surface continue, le trou se materialise en terrain comble, pas en
     *  vide baille avec de la lave au fond. */
    private static int[][] fillCrevasses(int[][] src, int w, int h) {
        int[][] out = fillCrevassesPass(src, w, h, 3);
        return fillCrevassesPass(out, w, h, 7);
    }

    private static int[][] fillCrevassesPass(int[][] src, int w, int h, final int R) {
        final int CREVASSE_MIN_DEPTH = 4;   // profondeur minimale pour agir
        int[][] out = new int[w][h];
        for (int i = 0; i < w; i++) out[i] = src[i].clone();
        int filled = 0;

        int[] ring = new int[(2 * R + 1) * (2 * R + 1)];
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int v = src[i][j];
                int n = 0;
                for (int di = -R; di <= R; di++)
                    for (int dj = -R; dj <= R; dj++) {
                        if (di == 0 && dj == 0) continue;
                        int ni = i + di, nj = j + dj;
                        if (ni < 0 || ni >= w || nj < 0 || nj >= h) continue;
                        ring[n++] = src[ni][nj];
                    }
                if (n < 8) continue;
                int[] sorted = java.util.Arrays.copyOf(ring, n);
                java.util.Arrays.sort(sorted);
                int med = sorted[n / 2];
                if (med - v < CREVASSE_MIN_DEPTH) continue;

                // Ravin ferme ? Il faut du terrain plus haut DES DEUX COTES d'au
                // moins UN des deux axes.
                //
                // Exiger les 4 cotes (premiere version) ne detectait RIEN sur un
                // cas reel : un ravin LINEAIRE (le cas courant) est encaisse sur
                // son axe transversal mais ouvert dans le sens de sa longueur.
                // Verifie numeriquement sur terrain simule : critere a 4 cotes =
                // 0 colonne corrigee (ravin manque) ; critere a 1 axe = 240
                // colonnes, soit exactement les 2x120 colonnes du ravin, falaise
                // et vallee large preservees.
                boolean higherNeg_i = false, higherPos_i = false;
                boolean higherNeg_j = false, higherPos_j = false;
                for (int d = 1; d <= R; d++) {
                    if (i - d >= 0 && src[i - d][j] >= v + CREVASSE_MIN_DEPTH) higherNeg_i = true;
                    if (i + d < w  && src[i + d][j] >= v + CREVASSE_MIN_DEPTH) higherPos_i = true;
                    if (j - d >= 0 && src[i][j - d] >= v + CREVASSE_MIN_DEPTH) higherNeg_j = true;
                    if (j + d < h  && src[i][j + d] >= v + CREVASSE_MIN_DEPTH) higherPos_j = true;
                }
                if (!((higherNeg_i && higherPos_i) || (higherNeg_j && higherPos_j))) continue;

                // Comblement partiel vers la mediane : on remonte de 80% du
                // deficit, ce qui efface le trou tout en gardant une legere
                // depression -> le raccord reste naturel, pas un bouchon plat.
                out[i][j] = v + (int) Math.round((med - v) * 0.8);
                filled++;
            }
        }
        if (filled > 0)
            deepluckyblock.util.DebugLog.structure("fillCrevasses (rayon {}) : {} colonnes de ravin comblees (trous fermes, relief reel preserve)", R, filled);
        return out;
    }

    /** Hash entier -> [-1,1], bien disperse (constantes type xorshift). */
    private static double hashNoise(long seed, int xi, int zi) {
        long n = seed + (long) xi * 374761393L + (long) zi * 668265263L;
        n = (n ^ (n >>> 13)) * 1274126177L;
        n = n ^ (n >>> 16);
        return ((n & 0xFFFFFL) / (double) 0xFFFFF) * 2.0 - 1.0;
    }

    /** Value noise 2D avec interpolation lissee (smoothstep) sur la grille unite. */
    private static double valueNoise2D(long seed, double x, double z) {
        int xi = (int) Math.floor(x), zi = (int) Math.floor(z);
        double fx = x - xi, fz = z - zi;
        // smoothstep : supprime les discontinuites de derivee (pas de "facettes").
        double sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
        double n00 = hashNoise(seed, xi, zi),         n10 = hashNoise(seed, xi + 1, zi);
        double n01 = hashNoise(seed, xi, zi + 1),     n11 = hashNoise(seed, xi + 1, zi + 1);
        return (n00 * (1 - sx) + n10 * sx) * (1 - sz) + (n01 * (1 - sx) + n11 * sx) * sz;
    }

    /**
     * T33 : PASSE FINALE DE TERRAIN, la toute derniere du pipeline.
     *
     * Consigne en jeu (textuelle) : « le smooth global n'a pas ete fait en
     * dernier sur le terrain sol uniquement » + « il reste des petites lignes ou
     * des blocs singuliers un poil trop haut » + « analyser la map vue de haut en
     * chunks par chunks PUIS en global, refill les holes puis smooth », avec un
     * ecart maximal de 2 blocs dans un rayon de 6 autour de la structure.
     *
     * Principe :
     *   1. VUE DE HAUT, CHUNK PAR CHUNK : on lit la hauteur de la SURFACE SOL de
     *      chaque colonne (on ignore l'eau, les arbres, les decors et tout bloc
     *      de structure -- seul le terrain sol compte) ;
     *   2. EN GLOBAL : on compare chaque colonne a la mediane de ses 8 voisines
     *      de sol. Une CUVETTE (colonne plus basse que la majorite) est comblee,
     *      une SAILLIE (ligne ou bloc singulier plus haut, avec au moins 7/8
     *      voisines plus basses) est rabotee ;
     *   3. ECART MAX 2 BLOCS : jamais de gros terrassement, l'emprise protegee et
     *      les colonnes d'eau (rivage) sont totalement exclues.
     *
     * Aucun trou n'est cree : rebuildColumn remet le sol a la hauteur cible.
     * Budget de temps FINAL_PASS_BUDGET_MS : si la zone est immense, la passe
     * s'arrete proprement et le dit dans le log plutot que de figer le serveur.
     */
    private static final int FINAL_MAX_DELTA = 2;
    /** T35 : profondeur maximale d'un trou que la passe finale accepte de combler. */
    private static final int FINAL_MAX_HOLE_FILL = 48;
    /** T34 : budget de la correction (comparaison a la mediane des 8 voisines). */
    private static final long FINAL_PASS_BUDGET_MS = 150;
    /** T34 : budget de l'analyse vue de haut (lectures de hauteur). */
    private static final long FINAL_SCAN_BUDGET_MS = 120;

    /**
     * T36 : point d'entree PUBLIC de la passe finale de terrain, pour les
     * structures qui ne passent PAS par le pipeline complet (paste brut :
     * everest, circus/shipdead, repli rawBlocks). Elles ne recevaient jusqu'ici
     * AUCUN travail de terrain : ni preparation, ni berges, ni lissage final --
     * ce sont precisement celles ou le joueur voit des creux et des bordures
     * d'eau trop basses.
     */
    public static void finalTerrainPass(ServerLevel level, BlockPos min, BlockPos max, int ring) {
        finalGroundPass(level, min, max, ring, null);
    }


    private static void finalGroundPass(ServerLevel level, BlockPos min, BlockPos max, int ring, Runnable onDone) {
        finalTerrainPass(level, min, max, ring, onDone);
    }

    /**
     * T37 : la passe finale etait bornee par un budget de 120/150 ms, donc elle
     * ne couvrait qu'une FRACTION de la zone des que celle-ci etait grande
     * (mesure : « analyse vue de haut interrompue par le budget de 120 ms apres
     * 14 chunks » sur l'emprise 187x291 de l'everest). Elle est maintenant
     * REPARTIE SUR PLUSIEURS TICKS : a chaque tick elle travaille au plus
     * {@link #FINAL_SLICE_MS} millisecondes, puis se replanifie. Aucun tick n'est
     * jamais bloque, et la zone est analysee EN ENTIER. Meme principe que le
     * pre-chargement des chunks (S.31/S.40 du guide : time-slicing).
     */
    // T291f : borne pilotable (defaut 40 ms, inchangee) -- le banc mesure
    // l'elasticite de la chaine terrain finale (-Ddlb.terrainSliceMs=NN).
    private static final long FINAL_SLICE_MS =
            Long.getLong("dlb.terrainSliceMs", 40L);

    /** Etat de la passe finale repartie sur plusieurs ticks. */
    private static final class FinalState {
        final ServerLevel level; final BlockPos min, max;
        final int x0, z0, x1, z1, w, h, ring;
        final int[][] hm; final boolean[][] skip;
        final BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int ccx, ccz;              // curseur de l'analyse (chunks)
        int ci, cj;                // curseur de la correction (colonnes)
        boolean scanDone, corrDone, scanLogged;
        int chunks, ground, changed, filled, shaved, holes, holesDone, scanned, ticks;
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)
        final Runnable onDone;
        /** T509/T510 : duree ecoulee sur l'horloge de chantier (temps de jeu en solo). */
        long elapsedMs() { return deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier; }

        FinalState(ServerLevel l, BlockPos mn, BlockPos mx, int x0, int z0, int x1, int z1, int ring, Runnable od) {
            level = l; min = mn; max = mx;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(l);   // T509 : apres level
            this.x0 = x0; this.z0 = z0; this.x1 = x1; this.z1 = z1; this.ring = ring;
            w = x1 - x0 + 1; h = z1 - z0 + 1;
            hm = new int[w][h]; skip = new boolean[w][h];
            ccx = x0 >> 4; ccz = z0 >> 4; ci = 0; cj = 0;
            onDone = od;
        }
    }

    /** T39 : variante avec RAPPEL DE FIN -- l'appelant ne pose la structure
     *  qu'une fois le terrain reellement fige (la passe est multi-ticks). */
    public static void finalTerrainPass(ServerLevel level, BlockPos min, BlockPos max, int ring, Runnable onDone) {
        int x0 = min.getX() - ring, z0 = min.getZ() - ring;
        int x1 = max.getX() + ring, z1 = max.getZ() + ring;
        finalTerrainPassStep(new FinalState(level, min, max, x0, z0, x1, z1, ring, onDone));
    }

    private static void finalTerrainPassStep(FinalState st) {
        st.ticks++;
        long slice = System.currentTimeMillis();
        boolean more = false;

        // ---------- 1. analyse vue de haut, chunk par chunk ----------
        if (!st.scanDone) {
            int ccxMax = st.x1 >> 4, cczMax = st.z1 >> 4;
            int cczStart = st.z0 >> 4;
            while (System.currentTimeMillis() - slice < FINAL_SLICE_MS) {
                int ccx = st.ccx, ccz = st.ccz;
                st.chunks++;
                int cx0 = Math.max(st.x0, ccx << 4), cx1 = Math.min(st.x1, (ccx << 4) + 15);
                int cz0 = Math.max(st.z0, ccz << 4), cz1 = Math.min(st.z1, (ccz << 4) + 15);
                for (int x = cx0; x <= cx1; x++) {
                    for (int z = cz0; z <= cz1; z++) {
                        int i = x - st.x0, j = z - st.z0;
                        st.hm[i][j] = Integer.MIN_VALUE;
                        // Empreinte REELLE du bati (T34c) : on ne saute que le bati
                        // lui-meme (+1 bloc), pas la boite protegee globale.
                        if (x >= st.min.getX() - 1 && x <= st.max.getX() + 1
                                && z >= st.min.getZ() - 1 && z <= st.max.getZ() + 1) { st.skip[i][j] = true; continue; }
                        if (deepluckyblock.util.WaterDam.frozenColumn(st.level, x, z)) { st.skip[i][j] = true; continue; }
                        int y = groundSurfaceY(st.level, st.mut, x, z);
                        if (y == Integer.MIN_VALUE) { st.skip[i][j] = true; continue; }
                        st.hm[i][j] = y;
                        st.ground++;
                    }
                }
                // curseur de chunk suivant
                if (ccz >= cczMax) { st.ccz = cczStart; st.ccx++; if (st.ccx > ccxMax) st.scanDone = true; }
                else st.ccz = ccz + 1;
                if (st.scanDone) break;
            }
            if (st.scanDone && !st.scanLogged) {
                st.scanLogged = true;
                deepluckyblock.util.DebugLog.structure(
                        "passe finale terrain : vue de haut {} chunks ({} colonnes de sol analysables) sur {}x{} -- emprise + {} blocs, ecart max {} (analyse repartie sur {} tick(s))",
                        st.chunks, st.ground, st.w, st.h, st.ring, FINAL_MAX_DELTA, st.ticks);
            }
        }

        // ---------- 2. correction en global (cuvettes, saillies, trous) ----------
        // T37b : ce bloc ne doit PAS etre un « else if » de l'analyse. Si l'analyse
        // se terminait dans le tick courant (cas de toutes les structures de taille
        // moyenne), l'ancien enchainement sortait AVANT la correction : mesure
        // « 0 colonnes retouchees sur 0 examinees » alors que 3 853 colonnes
        // venaient d'etre analysees.
        if (st.scanDone && !st.corrDone) {
            int processed = 0;
            while (st.ci < st.w) {
                if (st.cj >= st.h) { st.ci++; st.cj = 0; processed = 0; continue; }
                correctFinalColumn(st, st.ci, st.cj);
                st.cj++; processed++;
                if (processed >= 64 && System.currentTimeMillis() - slice > FINAL_SLICE_MS) break;
            }
            if (st.ci >= st.w) st.corrDone = true;
        }

        more = !(st.scanDone && st.corrDone);
        if (more) {
            TestProcedure.schedule(st.level, TestProcedure.currentTick(st.level) + 1, () -> finalTerrainPassStep(st));
            return;
        }

        // ---------- 3. bilan ----------
        deepluckyblock.util.DebugLog.structure(
                "passe finale terrain (sol uniquement, vue de haut) : {} colonnes retouchees sur {} examinees en {} ms et {} tick(s) ({} cuvettes comblees, {} saillies rabotees, {} TROUS PROFONDS rebouches sur {} detectes -- ecart max {} blocs)",
                st.changed, st.scanned, st.elapsedMs(), st.ticks,
                st.filled, st.shaved, st.holesDone, st.holes, FINAL_MAX_DELTA);
        if (st.onDone != null) st.onDone.run();
    }

    /** Une colonne de la passe finale : cuvette, saillie ou trou profond. */
    private static void correctFinalColumn(FinalState st, int i, int j) {
        if (st.skip[i][j] || st.hm[i][j] == Integer.MIN_VALUE) return;
        st.scanned++;
        int[] nbh = new int[8];
        int n = 0;
        for (int di = -1; di <= 1; di++) {
            for (int dj = -1; dj <= 1; dj++) {
                if (di == 0 && dj == 0) continue;
                int ni = i + di, nj = j + dj;
                if (ni < 0 || ni >= st.w || nj < 0 || nj >= st.h) continue;
                if (st.skip[ni][nj] || st.hm[ni][nj] == Integer.MIN_VALUE) continue;
                nbh[n++] = st.hm[ni][nj];
            }
        }
        if (n < 5) return;   // pas assez de voisins de sol : on ne devine pas
        java.util.Arrays.sort(nbh, 0, n);
        int med = nbh[n / 2];
        int v = st.hm[i][j];
        int d = med - v;
        if (d == 0) return;
        int sameSide = 0;
        for (int k = 0; k < n; k++) if ((nbh[k] - v) * d > 0) sameSide++;
        int x = st.x0 + i, z = st.z0 + j;
        // The final pass must not undo the no-excavation collar of the main smooth.
        if (d < 0 && x >= st.min.getX() - 6 && x <= st.max.getX() + 6
                && z >= st.min.getZ() - 6 && z <= st.max.getZ() + 6) return;
        if (Math.abs(d) <= FINAL_MAX_DELTA) {
            // Cuvette : simple majorite de voisines plus hautes. Saillie : exigence
            // stricte (presque tout le voisinage plus bas) -- sinon on effacerait
            // une vraie butte de terrain.
            if (d > 0 && sameSide < 5) return;
            if (d < 0 && sameSide < n - 1) return;
            if (!isNaturalTerrain(st.level.getBlockState(st.mut.set(x, v, z)))) return;
            rebuildColumn(st.level, st.mut, x, z, med, v);
            st.changed++;
            if (d > 0) st.filled++; else st.shaved++;
        } else {
            // T35 : TROU PROFOND (plus de 2 blocs sous la mediane des voisines).
            // Isolement STRICT (au moins 7 des 8 voisines plus hautes) : un ravin
            // ou une vallee large a des voisines basses et n'est donc pas touche.
            if (d < 0 || sameSide < n - 1) return;
            if (d > FINAL_MAX_HOLE_FILL) return;
            st.holes++;
            if (deepluckyblock.util.SafeSurface.height(st.level, Heightmap.Types.WORLD_SURFACE, x, z) - v > FINAL_MAX_HOLE_FILL) return;
            if (!isNaturalTerrain(st.level.getBlockState(st.mut.set(x, v, z)))) return;
            rebuildColumn(st.level, st.mut, x, z, med, v);
            st.holesDone++;
            st.changed++;
        }
    }

    /**
     * T33 : hauteur de la SURFACE SOL d'une colonne, ou Integer.MIN_VALUE si la
     * colonne n'est pas du terrain sol nu (eau, arbre, decor, bloc de structure).
     */
    private static int groundSurfaceY(ServerLevel level, BlockPos.MutableBlockPos mut, int x, int z) {
        // T34 : la premiere version DESCENDAIT bloc par bloc depuis la surface.
        // Sur les colonnes d'eau / d'arbre (ou l'on ne s'arrete jamais) cela
        // pouvait couter ~300 lectures pour UNE colonne : sur une emprise
        // d'everest + anneau 6 (90 291 colonnes) le seul pre-scan a fait exploser
        // un tick a 60 s (watchdog du run t33b). On lit donc la hauteur O(1) via
        // MOTION_BLOCKING_NO_LEAVES (premier bloc solide, feuilles exclues) et on
        // ne fait que 2 lectures de confirmation.
        // T34c : on part de la heightmap WORLD_SURFACE (celle utilisee par tout le
        // reste du pipeline, donc fiable meme apres des milliers d'editions) et on
        // descend d'AU PLUS 6 blocs pour trouver le premier bloc de TERRAIN SOL
        // naturel. La descente est bornee : cout O(1) par colonne, contrairement a
        // la version qui pouvait lire ~300 blocs par colonne d'eau (cause du tick
        // de 60 s du run t33b).
        int y = Math.min(deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z) + 1,
                level.getMaxBuildHeight() - 1);
        for (int k = 0; k <= 6 && y > level.getMinBuildHeight(); k++, y--) {
            BlockState s = level.getBlockState(mut.set(x, y, z));
            if (s.isAir()) continue;
            if (s.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) return Integer.MIN_VALUE; // colonne d'eau
            if (!s.blocksMotion()) continue;                        // herbes, fleurs, torches : on descend
            if (isLog(s) || isLeaf(s)) return Integer.MIN_VALUE;     // arbre : colonne non touchee
            if (isNaturalTerrain(s)) return y;                      // sol naturel
            return Integer.MIN_VALUE;                               // decor / bloc de structure
        }
        return Integer.MIN_VALUE;
    }

    private static int[][] despeckleHeightmap(int[][] src, int w, int h, int minBuild) {
        int[][] out = new int[w][h];
        int fixed = 0;
        int floor = minBuild + 8; // aucune surface reelle n'est au niveau du bedrock
        int[] nb = new int[8];
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int v = src[i][j];
                if (v < floor) {
                    int n = 0;
                    for (int di = -1; di <= 1; di++) {
                        for (int dj = -1; dj <= 1; dj++) {
                            if (di == 0 && dj == 0) continue;
                            int ni = i + di, nj = j + dj;
                            if (ni < 0 || ni >= w || nj < 0 || nj >= h) continue;
                            nb[n++] = src[ni][nj];
                        }
                    }
                    if (n > 0) {
                        java.util.Arrays.sort(nb, 0, n);
                        out[i][j] = nb[n / 2];
                        fixed++;
                        continue;
                    }
                }
                out[i][j] = v;
            }
        }
        if (fixed > 0)
            deepluckyblock.util.DebugLog.structure("despeckle : {} colonnes de heightmap corrigees (coins de chunk corrompus, sous floor={})", fixed, floor);
        return out;
    }

    /** Solid ground reference in the six-block exterior collar; unknown elsewhere.
     * The reference is captured before the first smooth and is not lowered by later passes.
     * T305 : ne JAMAIS relever au-dessus de Y0 - 2 quand un CLEARANCE_PLAN est actif,
     * sinon une montagne naturelle (ex: Y=139) dans le col restaurait une falaise verticale ! */
    private static int collarGroundFloor(int x, int z) {
        if (NATURAL_REF == null) return Integer.MIN_VALUE;
        int i = x - NR_X0, j = z - NR_Z0;
        if (i < 0 || j < 0 || i >= NR_W || j >= NR_H) return Integer.MIN_VALUE;
        int ring = terrainRing();
        int minX = NR_X0 + ring, maxX = NR_X0 + NR_W - 1 - ring;
        int minZ = NR_Z0 + ring, maxZ = NR_Z0 + NR_H - 1 - ring;
        boolean inside = x >= minX && x <= maxX && z >= minZ && z <= maxZ;
        if (inside || x < minX - 6 || x > maxX + 6 || z < minZ - 6 || z > maxZ + 6)
            return Integer.MIN_VALUE;
        int nat = NATURAL_REF[i][j];
        if (CLEARANCE_PLAN != null) {
            return Math.min(nat, CLEARANCE_PLAN.groundY() - 2);
        }
        return nat;
    }

    // T305-PALETTE : reconstruction ultra-rapide dans la palette de section du LevelChunk
    // (0 blockChanged / 0 relumiere par bloc ; recalcBlockCounts + primeHeightmaps une seule fois par chunk)
    // + habillage direct GRASS_BLOCK + DIRT sur les colonnes excavees !
    /**
     * T508 : redescend la hauteur d'une colonne SOUS sa neige poudree.
     *
     * <p>La neige poudree bloque le mouvement : {@code MOTION_BLOCKING_NO_LEAVES}
     * s'arrete sur elle, et le lissage prenait son sommet pour le terrain. On
     * descend donc jusqu'au premier bloc qui n'est plus de la neige poudree :
     * c'est le vrai sol que le lissage doit voir, et celui que
     * {@code rebuildColumnSection} doit reconstruire.
     *
     * <p>Si toute la colonne est de la neige poudree jusqu'au plancher (cas
     * absurde, mais un monde modde peut en produire), on laisse la hauteur
     * d'origine : mieux vaut ne rien faire que de raboter une colonne qu'on ne
     * comprend pas.
     */
    private static void descendreNeigePoudree(ServerLevel level, int[][] hm, int x0, int z0, int w, int h) {
        final int floor = level.getMinBuildHeight() + 1;
        int n = 0;
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < h; j++) {
                int y = hm[i][j];
                int depart = y;
                for (int depth = 0; depth < 24 && y > floor; depth++) {
                    net.minecraft.world.level.block.state.BlockState s =
                            deepluckyblock.util.SafeSurface.state(level, x0 + i, y, z0 + j);
                    // null = chunk absent : on ne conclut pas, on garde la mesure.
                    if (s == null || !s.is(Blocks.POWDER_SNOW)) break;
                    y--;
                }
                if (y != depart) { hm[i][j] = y; n++; }
            }
        }
        if (n > 0) {
            deepluckyblock.util.DebugLog.structure(
                    "smooth {}x{} : {} colonne(s) de neige poudree redescendues a leur vrai sol "
                            + "(la neige poudree bloque le mouvement, la heightmap s'y arretait : "
                            + "le lissage lissait la croute au lieu du terrain)", w, h, n);
        }
    }

    private static void rebuildColumnSection(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk chunk,
                                             BlockPos.MutableBlockPos mut, int cx, int cz, int targetY, int origY,
                                             long[] chunkMask) {
        if (chunk == null) {
            rebuildColumnFast(level, null, mut, cx, cz, targetY, origY);
            return;
        }
        int currentY = origY;
        targetY = Math.max(targetY, collarGroundFloor(cx, cz));
        BlockState curSurf = chunk.getBlockState(mut.set(cx, Math.min(currentY, level.getMaxBuildHeight() - 1), cz));
        if (isIceFamily(curSurf)) return; // T305-NO-ICE : la glace est 100 % intouchable !
        boolean hadSnowLayer = currentY < targetY
                && chunk.getBlockState(mut.set(cx, currentY + 1, cz)).is(Blocks.SNOW);
        if (currentY < targetY) {
            for (int y = currentY + 1; y <= targetY; y++) {
                BlockState fill = (y == targetY) ? Blocks.GRASS_BLOCK.defaultBlockState()
                        : (y >= targetY - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                setPaletteBlockInChunk(level, chunk, cx, y, cz, fill, chunkMask);
            }
            BlockState belowBase = chunk.getBlockState(mut.set(cx, currentY, cz));
            if (belowBase.isAir() || !belowBase.blocksMotion())
                underpinColumnSection(level, chunk, mut, cx, currentY, cz, chunkMask);
            if (hadSnowLayer && chunk.getBlockState(mut.set(cx, targetY + 1, cz)).isAir()
                    && !isIceFamily(chunk.getBlockState(mut.set(cx, targetY, cz)))) {
                setPaletteBlockInChunk(level, chunk, cx, targetY + 1, cz,
                        Blocks.SNOW.defaultBlockState().setValue(
                                net.minecraft.world.level.block.SnowLayerBlock.LAYERS, 1), chunkMask);
            }
        } else if (currentY > targetY) {
            BlockState air = Blocks.AIR.defaultBlockState();
            int topClear = Math.min(level.getMaxBuildHeight() - 2,
                    Math.max(currentY + 1, chunk.getHeight(Heightmap.Types.WORLD_SURFACE, cx & 15, cz & 15)));
            for (int y = targetY + 1; y <= topClear; y++) {
                BlockState s = chunk.getBlockState(mut.set(cx, y, cz));
                if (!s.isAir() && !s.is(Blocks.BEDROCK)) {
                    // T515 : CE QUE LA COUPE DETRUIT, ELLE LE DIT.
                    // Le dev voit « ils restent en l'air » ; ici, l'inverse se produit
                    // aussi en silence : quand le lissage abaisse la montagne, tout ce
                    // qui depassait est efface, neige poudree comprise. Un compte a voix
                    // haute remplace une croyance par une mesure.
                    if (s.is(Blocks.POWDER_SNOW)) poudreuseCoupee++;
                    else if (s.is(Blocks.SNOW) || s.is(Blocks.SNOW_BLOCK)) neigeCoupee++;
                    else if (deepluckyblock.procedures.StructureTerrainPrep.isSurfaceDecor(s)) decorCoupe++;
                    setPaletteBlockInChunk(level, chunk, cx, y, cz, air, chunkMask);
                }
            }
            BlockState atTarget = chunk.getBlockState(mut.set(cx, targetY, cz));
            if (atTarget.isAir() || !atTarget.blocksMotion()) {
                underpinColumnSection(level, chunk, mut, cx, targetY + 1, cz, chunkMask);
                setPaletteBlockInChunk(level, chunk, cx, targetY, cz, Blocks.GRASS_BLOCK.defaultBlockState(), chunkMask);
            } else if (isNaturalTerrain(atTarget) && !isIceFamily(atTarget)) {
                // T305 : quand on abaisse une montagne/colline, on habille immediatement la coupe en GRASS_BLOCK + 3 DIRT
                if (!atTarget.is(Blocks.SAND) && !atTarget.is(Blocks.RED_SAND)
                        && !atTarget.is(Blocks.PODZOL) && !atTarget.is(Blocks.MYCELIUM)) {
                    setPaletteBlockInChunk(level, chunk, cx, targetY, cz, Blocks.GRASS_BLOCK.defaultBlockState(), chunkMask);
                    for (int dy = 1; dy <= 3 && targetY - dy > level.getMinBuildHeight(); dy++) {
                        BlockState sub = chunk.getBlockState(mut.set(cx, targetY - dy, cz));
                        if (isNaturalTerrain(sub) && !isIceFamily(sub) && !sub.is(Blocks.BEDROCK)) {
                            setPaletteBlockInChunk(level, chunk, cx, targetY - dy, cz, Blocks.DIRT.defaultBlockState(), chunkMask);
                        }
                    }
                }
            }
        } else {
            // currentY == targetY : colonne rasee par ClearFootprintJob restee en STONE/GRAVEL nu
            BlockState atTarget = chunk.getBlockState(mut.set(cx, targetY, cz));
            if (isNaturalTerrain(atTarget) && !isIceFamily(atTarget)
                    && !atTarget.is(Blocks.GRASS_BLOCK) && !atTarget.is(Blocks.SAND)
                    && !atTarget.is(Blocks.RED_SAND) && !atTarget.is(Blocks.PODZOL)
                    && !atTarget.is(Blocks.MYCELIUM) && !atTarget.is(Blocks.SNOW_BLOCK)) {
                setPaletteBlockInChunk(level, chunk, cx, targetY, cz, Blocks.GRASS_BLOCK.defaultBlockState(), chunkMask);
                for (int dy = 1; dy <= 2 && targetY - dy > level.getMinBuildHeight(); dy++) {
                    BlockState sub = chunk.getBlockState(mut.set(cx, targetY - dy, cz));
                    if (isNaturalTerrain(sub) && !isIceFamily(sub) && !sub.is(Blocks.BEDROCK)) {
                        setPaletteBlockInChunk(level, chunk, cx, targetY - dy, cz, Blocks.DIRT.defaultBlockState(), chunkMask);
                    }
                }
            }
        }
    }

    private static void underpinColumnSection(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk chunk,
                                              BlockPos.MutableBlockPos mut, int x, int fromBelowOfY, int z,
                                              long[] chunkMask) {
        int y = fromBelowOfY - 1;
        int floor = Math.max(level.getMinBuildHeight(), fromBelowOfY - 24);
        for (; y >= floor; y--) {
            BlockState s = chunk.getBlockState(mut.set(x, y, z));
            if (!s.isAir() && s.blocksMotion()) break;
        }
        for (int yy = y + 1; yy < fromBelowOfY; yy++) {
            BlockState cur = chunk.getBlockState(mut.set(x, yy, z));
            if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW))) break;
            setPaletteBlockInChunk(level, chunk, x, yy, z,
                    yy >= fromBelowOfY - 4 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState(),
                    chunkMask);
        }
    }

    // Reconstruit une colonne : remet le terrain a la hauteur cible (targetY).
    // currentY = hauteur CAPTUREE (origY, despecklee) au debut du smooth. On ne
    // re-interroge PAS getHeight() : sur certaines colonnes (coins de chunk) la
    // heightmap renvoie une valeur corrompue, ce qui ferait monter une tour de
    // stone+dirt+grass a chaque coin de chunk.
    private static void rebuildColumn(ServerLevel level, BlockPos.MutableBlockPos mut, int cx, int cz, int targetY, int origY) {
        net.minecraft.world.level.chunk.LevelChunk chunk = deepluckyblock.util.SafeSurface.loaded(level, cx >> 4, cz >> 4)
                ? level.getChunkSource().getChunkNow(cx >> 4, cz >> 4) : null;
        rebuildColumnFast(level, chunk, mut, cx, cz, targetY, origY);
    }

    private static void setFastInChunk(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk chunk,
                                       BlockPos.MutableBlockPos mut, BlockState target) {
        BlockState old = chunk.getBlockState(mut);
        if (old == target) return;
        if (old.hasBlockEntity()) chunk.removeBlockEntity(mut);
        chunk.setBlockState(mut, target, false);
        chunk.setUnsaved(true);
        level.getChunkSource().blockChanged(mut);
    }

    // T303-PERF : version a LevelChunk mis en cache (modele WorldEdit CoreMcWorldNativeAccess),
    // produisant bloc pour bloc le meme resultat que level.setBlock(..., FAST_FLAG) sans recalculer
    // la resolution de chunk ni les formes des 6 voisins a chaque hauteur Y.
    private static void rebuildColumnFast(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk chunk,
                                          BlockPos.MutableBlockPos mut, int cx, int cz, int targetY, int origY) {
        if (chunk == null) {
            int currentY = origY;
            targetY = Math.max(targetY, collarGroundFloor(cx, cz));
            boolean hadSnowLayer = currentY < targetY
                    && level.getBlockState(mut.set(cx, currentY + 1, cz)).is(Blocks.SNOW);
            if (currentY < targetY) {
                for (int y = currentY + 1; y <= targetY; y++) {
                    BlockState fill = (y == targetY) ? Blocks.GRASS_BLOCK.defaultBlockState()
                            : (y >= targetY - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                    level.setBlock(mut.set(cx, y, cz), fill, FAST_FLAG);
                }
                if (probeAir(level, mut, cx, currentY, cz))
                    underpinColumn(level, mut, cx, currentY, cz);
                if (hadSnowLayer && level.getBlockState(mut.set(cx, targetY + 1, cz)).isAir()
                        && !isIceFamily(level.getBlockState(mut.set(cx, targetY, cz))))
                    level.setBlock(mut.set(cx, targetY + 1, cz),
                            Blocks.SNOW.defaultBlockState().setValue(
                                    net.minecraft.world.level.block.SnowLayerBlock.LAYERS, 1), FAST_FLAG);
            } else if (currentY > targetY) {
                for (int y = targetY + 1; y <= currentY; y++) {
                    BlockState s = level.getBlockState(mut.set(cx, y, zSafe(cz)));
                    if (!s.isAir() && !s.is(Blocks.BEDROCK)) level.setBlock(mut, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                }
                if (probeAir(level, mut, cx, targetY, cz))
                    underpinColumn(level, mut, cx, targetY + 1, cz);
            }
            return;
        }
        int currentY = origY;
        targetY = Math.max(targetY, collarGroundFloor(cx, cz));
        boolean hadSnowLayer = currentY < targetY
                && chunk.getBlockState(mut.set(cx, currentY + 1, cz)).is(Blocks.SNOW);
        if (currentY < targetY) {
            for (int y = currentY + 1; y <= targetY; y++) {
                BlockState fill = (y == targetY) ? Blocks.GRASS_BLOCK.defaultBlockState()
                        : (y >= targetY - 3 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
                mut.set(cx, y, cz);
                setFastInChunk(level, chunk, mut, fill);
            }
            BlockState belowBase = chunk.getBlockState(mut.set(cx, currentY, cz));
            if (belowBase.isAir() || !belowBase.blocksMotion())
                underpinColumnFast(level, chunk, mut, cx, currentY, cz);
            if (hadSnowLayer && chunk.getBlockState(mut.set(cx, targetY + 1, cz)).isAir()
                    && !isIceFamily(chunk.getBlockState(mut.set(cx, targetY, cz)))) {
                mut.set(cx, targetY + 1, cz);
                setFastInChunk(level, chunk, mut, Blocks.SNOW.defaultBlockState().setValue(
                        net.minecraft.world.level.block.SnowLayerBlock.LAYERS, 1));
            }
        } else if (currentY > targetY) {
            BlockState air = Blocks.AIR.defaultBlockState();
            for (int y = targetY + 1; y <= currentY; y++) {
                BlockState s = chunk.getBlockState(mut.set(cx, y, cz));
                if (!s.isAir() && !s.is(Blocks.BEDROCK)) setFastInChunk(level, chunk, mut, air);
            }
            BlockState atTarget = chunk.getBlockState(mut.set(cx, targetY, cz));
            if (atTarget.isAir() || !atTarget.blocksMotion())
                underpinColumnFast(level, chunk, mut, cx, targetY + 1, cz);
        }
    }

    private static int zSafe(int cz) { return cz; }

    private static void underpinColumnFast(ServerLevel level, net.minecraft.world.level.chunk.LevelChunk chunk,
                                           BlockPos.MutableBlockPos mut, int x, int fromBelowOfY, int z) {
        int y = fromBelowOfY - 1;
        int floor = Math.max(level.getMinBuildHeight(), fromBelowOfY - 24);
        for (; y >= floor; y--) {
            BlockState s = chunk.getBlockState(mut.set(x, y, z));
            if (!s.isAir() && s.blocksMotion()) break;
        }
        for (int yy = y + 1; yy < fromBelowOfY; yy++) {
            BlockState cur = chunk.getBlockState(mut.set(x, yy, z));
            if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW))) break;
            setFastInChunk(level, chunk, mut,
                    yy >= fromBelowOfY - 4 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState());
        }
    }

    /** Case libre ou sans collision (air, plante, couche de neige). */
    private static boolean probeAir(ServerLevel level, BlockPos.MutableBlockPos mut, int x, int y, int z) {
        BlockState s = level.getBlockState(mut.set(x, y, z));
        return s.isAir() || !s.blocksMotion();
    }

    /** T278 : etaye une colonne sous {@code fromBelowOfY} jusqu'au premier
     *  bloc solide (max 24 blocs ; la bedrock arrete la descente). Les cases
     *  occupees par de la roche/de la terre/de l'eau NE SONT PAS reecrites :
     *  seuls l'air et la neige fine recoivent le comblement (terre en peau,
     *  stone en profondeur), comme {@code rebuildColumn}. */
    private static void underpinColumn(ServerLevel level, BlockPos.MutableBlockPos mut,
                                       int x, int fromBelowOfY, int z) {
        int y = fromBelowOfY - 1;
        int floor = fromBelowOfY - 24;
        for (; y >= floor; y--) {
            BlockState s = level.getBlockState(mut.set(x, y, z));
            if (!probeAir(level, mut, x, y, z)) break;
        }
        for (int yy = y + 1; yy < fromBelowOfY; yy++) {
            BlockState cur = level.getBlockState(mut.set(x, yy, z));
            if (!(cur.isAir() || cur.is(Blocks.SNOW) || cur.is(Blocks.POWDER_SNOW)))
                break;   // eau ou obstacle en chemin : on s'arrete juste dessous (jamais de remblai au-dessus d'une poche d'eau)
            level.setBlock(mut.set(x, yy, z),
                    yy >= fromBelowOfY - 4 ? Blocks.DIRT.defaultBlockState() : Blocks.STONE.defaultBlockState(),
                    FAST_FLAG);
        }
    }

    // =========================================================================
    // PHASE 3b : CLEANUP OVERLAP (supprime le terrain dans l'emprise structure)
    // Skip les chunks majoritairement air (JAMAIS vider l'air).
    // =========================================================================

    private static void cleanupOverlap(ServerLevel level, BlockPos structMin, BlockPos structMax, Runnable onDone) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int maxY = structMax.getY() + 3;
        int deleted = 0;

        for (int x = structMin.getX(); x <= structMax.getX(); x++) {
            for (int z = structMin.getZ(); z <= structMax.getZ(); z++) {
                // Compter les blocs solides dans cette colonne (de Y=1 a maxY)
                int solidCount = 0;
                for (int y = 1; y <= maxY; y++) {
                    BlockState s = level.getBlockState(mut.set(x, y, z));
                    if (!s.isAir() && s.blocksMotion()) solidCount++;
                }
                // Skip si la colonne est majoritairement air (< 3 blocs solides sur toute la hauteur)
                // = on ne vide PAS les chunks a air. JAMAIS.
                if (solidCount < 3) continue;

                // Sinon : supprimer les blocs solides AU-DESSUS du sol de la structure
                // (terrain qui a deborde dans l'emprise pendant le smooth)
                int baseY = structMin.getY();
                for (int y = baseY + 1; y <= maxY; y++) {
                    BlockState s = level.getBlockState(mut.set(x, y, z));
                    if (!s.isAir() && s.blocksMotion()
                            && !s.is(Blocks.BEDROCK) && !s.is(Blocks.GRASS_BLOCK)) {
                        // Verifier que ce n'est pas un bloc de structure (pierre taille, brique, bois, etc.)
                        // On ne supprime que les blocs de terrain naturel (dirt, stone, grass, sand, gravel, etc.)
                        if (isNaturalTerrain(s)) {
                            level.setBlock(mut, Blocks.AIR.defaultBlockState(), 2);
                            deleted++;
                        }
                    }
                }
            }
        }
        if (deleted > 0)
            deepluckyblock.util.DebugLog.structure("cleanupOverlap : {} blocs de terrain supprimes dans l'emprise", deleted);
        if (onDone != null) onDone.run();
    }

    private static boolean isNaturalTerrain(BlockState s) {
        if (isLog(s) || isLeaf(s)) return true;
        return s.is(Blocks.DIRT) || s.is(Blocks.STONE) || s.is(Blocks.GRASS_BLOCK)
            || s.is(Blocks.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.COARSE_DIRT)
            || s.is(Blocks.PODZOL) || s.is(Blocks.MYCELIUM) || s.is(Blocks.RED_SAND)
            || s.is(Blocks.TERRACOTTA) || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE)
            || s.is(Blocks.GRANITE) || s.is(Blocks.DIORITE) || s.is(Blocks.ANDESITE)
            || s.is(Blocks.DEEPSLATE) || s.is(Blocks.TUFF) || s.is(Blocks.CALCITE)
            || s.is(Blocks.MOSS_BLOCK) || s.is(Blocks.MUD) || s.is(Blocks.CLAY)
            || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE)
            || s.is(Blocks.COAL_ORE) || s.is(Blocks.IRON_ORE) || s.is(Blocks.COPPER_ORE) || s.is(Blocks.GOLD_ORE)
            || s.is(Blocks.REDSTONE_ORE) || s.is(Blocks.LAPIS_ORE) || s.is(Blocks.DIAMOND_ORE) || s.is(Blocks.EMERALD_ORE)
            || s.is(Blocks.DEEPSLATE_COAL_ORE) || s.is(Blocks.DEEPSLATE_IRON_ORE) || s.is(Blocks.DEEPSLATE_COPPER_ORE)
            || s.is(Blocks.DEEPSLATE_GOLD_ORE) || s.is(Blocks.DEEPSLATE_REDSTONE_ORE) || s.is(Blocks.DEEPSLATE_LAPIS_ORE)
            || s.is(Blocks.DEEPSLATE_DIAMOND_ORE) || s.is(Blocks.DEEPSLATE_EMERALD_ORE);
    }

    // =========================================================================
    // PHASE 3d : VERIFY GRASS BLOCK (surface en herbe)
    // =========================================================================

    private static void verifyGrassSurface(ServerLevel level, BlockPos structMin, BlockPos structMax) {
        verifyGrassSurface(level, structMin, structMax, null);
    }

    private static void verifyGrassSurface(ServerLevel level, BlockPos structMin, BlockPos structMax,
                                           Runnable onDone) {
        // Toute la zone GIGA lissée : grass en surface, + snow layer si biome enneigé
        // (sinon les blocs d'herbe en zone de neige ont une texture buggée).
        // T257 : les taux RESTENT figes depuis le debut de la chaine (cliche
        // pre-peinture = fondu symetrique, aucune retroaction poussiere) ;
        // on positionne la zone pour la retombee a 0 au perimetre.
        SNOW_ZONE_MIN = structMin; SNOW_ZONE_MAX = structMax; SNOW_ZONE_RING = Math.max(1, terrainRing());
        final int[] counters = {0, 0, 0, 0}; // grass columns, snow layers, snow refusals, dirt blocks
        startColumnPass(level, "verifyGrassSurface",
                columnsOf(structMin, structMax, terrainRing()), BATCH_COLS, col -> {
                    verifyGrassColumn(level, col[0], col[1], counters);
                }, () -> {
                    if (counters[0] > 0 || counters[1] > 0 || counters[2] > 0 || counters[3] > 0)
                        deepluckyblock.util.DebugLog.structure("verifyGrassSurface : {} surface(s) en herbe, {} bloc(s) de sous-sol en dirt, {} snow layers, {} refusees par degrade T243",
                                counters[0], counters[3], counters[1], counters[2]);
                    if (onDone != null) onDone.run();
                });
    }

    /**
     * T243 (retour client 12/10 : « le dessus des grass blocks version snow
     * est bugge, gris ! c'est un bug connu ») : un grass_block avec
     * snowy=true mais AUCUNE neige au-dessus affiche son sommet SANS teinte
     * biome (gris) -- en vanilla cette face n'est jamais visible, le bug ne
     * survient que quand le bloc de neige a ete retire sans avertir son
     * support (clear/smooth). On repasse snowy=false sur toute herbe neige
     * exposee a ciel ouvert dans la zone travaillee. La teinte reapparait.
     */
    private static void unsnowExposedGrass(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        final int[] fixed = {0};
        final int[] covered = {0};
        // T246 : l'anneau travaille a grandi (terrainRing + ring naturel) ;
        // le filet anti-gris couvre toute la zone, y compris la bande externe.
        startColumnPass(level, "unsnowExposedGrass",
                columnsOf(min, max, terrainRing() + NATURALIZE_EXTRA_RING), BATCH_COLS, col -> {
            int x = col[0], z = col[1];
            int surfY = deepluckyblock.util.SafeSurface.height(
                    level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
            if (surfY < 1) return;
            BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
            BlockState s = level.getBlockState(mut.set(x, surfY, z));
            if (!s.is(Blocks.GRASS_BLOCK) || !s.getValue(BlockStateProperties.SNOWY)) return;
            BlockState above = level.getBlockState(mut.set(x, surfY + 1, z));
            if (above.is(Blocks.SNOW)) return;
            if (above.isAir() && snowInfluenceNear(level, x, z)) {
                // T260 (regle client 14/10 : « grass snowy => TOUJOURS une couche
                // de neige dessus ») : en contexte neigeux on ne desennneige plus
                // JAMAIS (c'etait le faiseur de l'anneau gris qui revenait APRES
                // chaque sweep) — on pose la layer SNOW manquante. Le dessus gris
                // est vanilla par design (overlay neige en niveaux de gris, jamais
                // teinte biome, MC-181555/MC-182423) : seule une layer le corrige.
                level.setBlock(mut, Blocks.SNOW.defaultBlockState(), 2);
                covered[0]++;
            } else {
                // Hors contexte neigeux (ou dessus occupe par une plante, ou la
                // layer est impossible) : retour a une herbe normale.
                level.setBlock(mut.set(x, surfY, z),
                        s.setValue(BlockStateProperties.SNOWY, false), 2);
                fixed[0]++;
            }
        }, () -> {
            if (fixed[0] > 0 || covered[0] > 0)
                deepluckyblock.util.DebugLog.structure(
                        "unsnowExposedGrass : {} herbes snowy exposees recouvertes d'une layer SNOW, {} repassees a snowy=false (hors contexte neigeux)",
                        covered[0], fixed[0]);
            if (onDone != null) onDone.run();
        });
    }

    /** Ne jamais detruire un filon en repeignant le sous-sol. */
    /**
     * T516 : LE PEINT S'ARRETE AU MINERAI, IL NE DOIT PAS JETER LA COLONNE.
     *
     * <p>Consigne dev (run du 29/11) : « le peint du sol oublie de repeindre les
     * minerais en surface ». La liste ci-dessous etait ecrite a la main et la passe
     * d'habillage faisait {@code continue} des qu'elle la reconnaissait : la colonne
     * entiere -- sommet ET sous-sol -- restait dans son etat de coupe, pierre nue
     * au milieu d'une plaine repeinte. Deux causes, les voici nommees :
     * <ol>
     *   <li>la liste oubliait les TAGS du jeu, donc tout minerai modde ou ajoute
     *       par un datapack passait pour du sol naturel et se faisait recouvrir ;</li>
     *   <li>un minerai en SURFACE condamnait sa colonne au lieu d'y laisser le
     *       filon visible et de repeindre AUTOUR (voir la passe d'habillage).</li>
     * </ol>
     */
    private static boolean isOreForSurfacePaint(BlockState s) {
        // T516 -> T518 : DEUX ERREURS SUCCESSIVES ICI, ET LA SECONDE ETAIT PIRES.
        //
        // 1. J'avais ecrit `BlockTags.ORES`, qui n'existe pas en 1.21 (ORES est un
        //    tag d'ITEMS). La compilation du commit baf0805 a echoue la-dessus.
        // 2. J'ai alors ajoute STONE_ORE_REPLACEABLES et DEEPSLATE_ORE_REPLACEABLES
        //    en croyant couvrir les filons. Or ces tags ne contiennent AUCUN
        //    minerai : ce sont les ROCHES dans lesquelles le jeu plante un filon
        //    (stone, granite, diorite, andesite, tuff, deepslate...).
        //    Consequence mesuree dans le run du 29/11 a 22:11:53 :
        //      « 11152 minerai(s) affleurant(s) laisse(s) a nu »
        //    soit 11 152 colonnes de pierre declarees « minerai » et donc JAMAIS
        //    repeintes. Le sol reste gris par plaques sur toute la surface.
        // Le critere correct est donc la liste nominative seule, plus les blocs de
        // minerai brut de 1.17+ que le jeu laisse affleurer.
        return s.is(Blocks.COAL_ORE) || s.is(Blocks.IRON_ORE) || s.is(Blocks.COPPER_ORE)
                || s.is(Blocks.GOLD_ORE) || s.is(Blocks.REDSTONE_ORE) || s.is(Blocks.LAPIS_ORE)
                || s.is(Blocks.DIAMOND_ORE) || s.is(Blocks.EMERALD_ORE)
                || s.is(Blocks.DEEPSLATE_COAL_ORE) || s.is(Blocks.DEEPSLATE_IRON_ORE)
                || s.is(Blocks.DEEPSLATE_COPPER_ORE) || s.is(Blocks.DEEPSLATE_GOLD_ORE)
                || s.is(Blocks.DEEPSLATE_REDSTONE_ORE) || s.is(Blocks.DEEPSLATE_LAPIS_ORE)
                || s.is(Blocks.DEEPSLATE_DIAMOND_ORE) || s.is(Blocks.DEEPSLATE_EMERALD_ORE)
                || s.is(Blocks.RAW_IRON_BLOCK) || s.is(Blocks.RAW_COPPER_BLOCK)
                || s.is(Blocks.RAW_GOLD_BLOCK);
    }

    /**
     * Peint une epaisseur deterministe de 1 a 4 blocs de sol naturel : grass_block
     * au sommet, puis dirt a partir du deuxieme bloc. Le choix est aleatoire par
     * colonne mais stable entre les passes, donc un rattrapage ne change pas le motif.
     */
    private static void paintNaturalSoil(ServerLevel level, int x, int surfaceY, int z,
                                         BlockState surface, BlockPos.MutableBlockPos mut,
                                         int[] counters) {
        if (!surface.blocksMotion() || !isNaturalTerrain(surface) || isOreForSurfacePaint(surface)
                || isIceFamily(surface) || !surface.getFluidState().isEmpty()
                || surface.is(Blocks.SAND) || surface.is(Blocks.SANDSTONE)
                || surface.is(Blocks.RED_SAND)) return;

        if (!surface.is(Blocks.GRASS_BLOCK)) {
            level.setBlock(mut.set(x, surfaceY, z), Blocks.GRASS_BLOCK.defaultBlockState(), FAST_FLAG);
            counters[0]++;
        }

        counters[3] += paintNaturalSubsoil(level, x, surfaceY, z, surface, null, null);
    }

    /** Peint le profil de terre commun aux deux passes sans franchir un bloc artificiel ou un filon. */
    private static int paintNaturalSubsoil(ServerLevel level, int x, int surfaceY, int z,
                                           BlockState naturalSurface,
                                           net.minecraft.world.level.chunk.LevelChunk chunk,
                                           long[] touchedSections) {
        if (!naturalSurface.blocksMotion() || !isNaturalTerrain(naturalSurface)
                || isOreForSurfacePaint(naturalSurface)
                || isIceFamily(naturalSurface) || !naturalSurface.getFluidState().isEmpty()
                || naturalSurface.is(Blocks.SAND) || naturalSurface.is(Blocks.SANDSTONE)
                || naturalSurface.is(Blocks.RED_SAND) || naturalSurface.is(Blocks.SNOW_BLOCK)) return 0;
        long paintSeed = level.getSeed() ^ 0x6A09E667F3BCC909L;
        // T518 : 1 a 4 blocs SOUS la surface, et pas 2 a 4.
        // Consigne dev (run du 29/11, 22:14:57) : « varie la profondeur de 1-4 et
        // non 1-3 maintenant ». Le `min(3, ...)` bornait a depth<=4 puis la boucle
        // demarrait a layer=1 et s'arretait AVANT depth : une colonne tiree a 1 ne
        // recevait donc aucun bloc de terre. On tire maintenant 1..4 explicitement.
        int profondeur = 1 + (int) (driftHash01(paintSeed, x, z) * 4.0);   // 1..4
        if (profondeur > 4) profondeur = 4;
        int painted = 0;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int layer = 1; layer <= profondeur; layer++) {
            int y = surfaceY - layer;
            if (y <= level.getMinBuildHeight()
                    || (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, y, z)))) break;
            BlockState under = chunk != null
                    ? readBlock(level, chunk, mut, x, y, z)
                    : level.getBlockState(mut.set(x, y, z));
            if (!under.blocksMotion() || !isNaturalTerrain(under)
                    || isIceFamily(under) || !under.getFluidState().isEmpty()
                    || under.is(Blocks.SNOW) || under.is(Blocks.POWDER_SNOW)
                    || under.is(Blocks.SNOW_BLOCK) || isLog(under) || isLeaf(under)
                    || isOreForSurfacePaint(under)) break;
            if (under.is(Blocks.DIRT)) continue;
            if (chunk != null) setPaletteBlockInChunk(level, chunk, x, y, z,
                    Blocks.DIRT.defaultBlockState(), touchedSections);
            else level.setBlock(mut.set(x, y, z), Blocks.DIRT.defaultBlockState(), FAST_FLAG);
            painted++;
        }
        return painted;
    }

    /** Une colonne de verifyGrassSurface (met a jour counters[grass, snow, refus, dirt]). */
    private static void verifyGrassColumn(ServerLevel level, int x, int z, int[] counters) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int surfY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        if (surfY < 1) return;
        BlockState s = level.getBlockState(mut.set(x, surfY, z));
        if (s.isAir() || isLog(s) || isLeaf(s)) return;
        // T262 (retour client run T260, screenshot 03.07.47 : l'emprise reste
        // un ILOT VERT rectangulaire non enneige en plein champ de neige) :
        // la protection sautait TOUTE la couverture de l'emprise, pre et
        // post-pose -> l'herbe rebuildnee a Y0 autour de la tour n'etait
        // jamais couchee. On ne protege plus que la STRUCTURE elle-meme
        // (toits, murs, blocs non naturels ou surfaces hautes) ; le sol
        // interieur naturel a ~Y0 (jardins, pelouses, talwegs sous la hauteur
        // de la structure) recoit herbe + couche exactement comme le ruban.
        if (isProtected(x, z) || StructureScatterDecor.isInsideDecor(x, z, 1)) {
            boolean innerGround = CLEARANCE_PLAN != null
                    && CLEARANCE_PLAN.contains(level, x, z)
                    && surfY <= CLEARANCE_PLAN.groundY() + 3
                    && s.blocksMotion() && isNaturalTerrain(s);
            if (!innerGround) return;
        }
        // T254 « smooth -ice » (consigne client 13/10 : « quand tu fais tes
        // smooths, fais des smooths -ice » + « je parle de la glace sur
        // l'eau ») : JAMAIS repeindre la glace d'un lac gele — avant, ICE
        // (bloc "terrain naturel" non protege ici) etait converti en herbe :
        // dessus gris au milieu du lac, glace cassee au bord. On ne touche
        // a aucune forme de glace, dans aucune branche.
        if (isIceFamily(s)) return;   // T282 : meme garde partout (FROSTED_ICE compris)
        // T288 (retour client run T287 21/10 05:40 : « il y a toujours le
        // degrade entre biomes sur la glace !!! ») : quand la surface est une
        // COUCHE de neige (SNOW), la heightmap NO_LEAVES s'arrete sur la
        // couche et masque le bloc SUPPORT — avec une croute ICE (ou de
        // l'eau) sous la couche, la branche degrade ci-dessous repeignait
        // grass/dirt PAR-DESSUS la glace (le degrade reapparaissait sur la
        // glace). On descend donc a travers les couches SNOW : si le support
        // effectif est glace ou eau, la colonne est intouchable (meme regle
        // que les poseurs de couches T284/285 via snowSupportBlockKind).
        if (s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW)) {
            int yy = surfY - 1;
            for (int d = 0; d < 24 && yy >= level.getMinBuildHeight(); d++, yy--) {
                BlockState under = level.getBlockState(mut.set(x, yy, z));
                if (under.is(Blocks.SNOW) || under.is(Blocks.POWDER_SNOW)) continue;
                if (isIceFamily(under) || !under.getFluidState().isEmpty()) return;
                break;
            }
        }
        // T-HABILL.3 : neige une fois par chunk (cache) au lieu d'une comparaison
        // de chaine par colonne. Nuance assume vs l'ancienne chaine : grove/
        // snowy_slopes (biomes enneiges sans "snow/ice/frozen" dans le nom)
        // recoivent desormais la couche de neige -- correction voulue par le guide.
        boolean snowy = isSnowyCell(level, mut);
        if (s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.PACKED_ICE) || s.is(Blocks.BLUE_ICE)) {
            if (level.getBlockState(mut.set(x, surfY + 1, z)).isAir()) {
                level.setBlock(mut, Blocks.SNOW.defaultBlockState(), 3); counters[1]++;
            }
        } else if (snowy) {
            // Biome enneigé : sol en herbe + snow layer (sinon texture buggée).
            paintNaturalSoil(level, x, surfY, z, s, mut, counters);
            // T245 : degrade + patches T243, epaisseur variable (snow carpet
            // a differentes hauteurs), et en cas de refus on DE-NEIGE une
            // herbe heritee snowy=true laissee exposee (c'est la cause de
            // l'anneau gris « terre enneigee » toujours visible cote client).
            int snowCode = placeSnowOrUnsnow(level, level.getSeed() ^ 0x5EED2431L, x, surfY, z);
            if (snowCode == 1) counters[1]++;
            else if (snowCode >= 2 && counters.length > 2) counters[2]++;   // refus gradient (preuve degrade/patches au bord)
        } else if (s.blocksMotion() && isNaturalTerrain(s)
                && !s.is(Blocks.SAND) && !s.is(Blocks.SANDSTONE) && !s.is(Blocks.RED_SAND)) {
            // T256 (client 13/10 : degrades visibles W/S « en partie », rien
            // N/E) — CAUSE TROUVEE : l'exclusion du GRASS_BLOCK laissait un
            // TROU dans la couverture : hors biome enneige, une colonne deja
            // en herbe ne passait par AUCUNE branche -> jamais de neige
            // fondue dessus meme avec des chunks voisins couverts. Les cotes
            // « prairie deja en herbe » restaient nus, les sols retouches
            // (dirt/podzol repeints) recevaient le fondu — d'ou l'asymetrie.
            paintNaturalSoil(level, x, surfY, z, s, mut, counters);
            // T254 : la passe snow n'est plus gatee au BIOME (« seulement
            // 1-2 chunks total ») : hors biome enneige, la decision se prend
            // sur le TAUX REEL des chunks alentour (snowCoverHere) — fondu
            // naturel au bord d'un champ de neige, rien en terrain sec.
            int snowCode2 = placeSnowOrUnsnow(level, level.getSeed() ^ 0x5EED2434L, x, surfY, z);
            if (snowCode2 == 1) counters[1]++;
        }
    }

    /** True si le biome a la position est enneigé. On vérifie via le nom du biome
     *  (snow/ice/frozen) car getPrecipitation() n'existe pas dans cette version de Forge. */
    private static boolean isSnowy(ServerLevel level, BlockPos pos) {
        try {
            var biomeKey = level.getBiome(pos).unwrapKey();
            if (biomeKey.isEmpty()) return false;
            String path = biomeKey.get().location().getPath().toLowerCase();
            return path.contains("snow") || path.contains("ice") || path.contains("frozen");
        } catch (Exception e) {
            return false;
        }
    }

    // =========================================================================
    // PHASE 5 : REPLANT TREES
    // =========================================================================

    private static void replantTrees(ServerLevel level, List<SavedTree> trees,
                                      BlockPos structMin, BlockPos structMax, Runnable onDone) {
        new ReplantJob(level, new ArrayList<>(trees), structMin, structMax, onDone).slice();
    }

    private static final class ReplantJob {
        private final ServerLevel level;
        private final List<SavedTree> trees;
        private final BlockPos min, max;
        private final Runnable onDone;
        private final Set<Long> visited = new HashSet<>();
        private int cursor, planted, duplicates, protectedSkipped, refused, shrunken, unloadedSkipped;
        private boolean done;
        /**
         * T492 : arbres mis de cote parce que leur halo n'etait pas charge. Avant, ils
         * etaient marques « vus » et perdus pour de bon -- ce qui, le 26/11, a laisse
         * tout le sud du lac sans un arbre, les chunks y arrivant apres le passage
         * unique de la replantation. On les rejoue, quelques tours.
         */
        private final List<SavedTree> aReprendre = new ArrayList<>();
        private int tourRattrapage;
        /**
         * T501 : tours consecutifs ou le CHARGEUR n'a rien fait. Meme lecon que pour la
         * repeinture : le 26/11, tout le sud du lac est reste sans un arbre parce que
         * REPLANT_RETRY_TOURS (80 s) a expiré pendant que les chunks arrivaient encore.
         * Un arbre n'est abandonne que lorsque le monde est au repos.
         */
        private int silences;
        private final long departChantier;   // T509 : horloge de chantier (temps de jeu en solo)

        ReplantJob(ServerLevel level, List<SavedTree> trees, BlockPos min, BlockPos max, Runnable onDone) {
            this.level = level; this.trees = trees; this.min = min; this.max = max; this.onDone = onDone;
            this.departChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
        }

        void slice() {
            if (done) return;
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.TerrainChain.heartbeat();
            deepluckyblock.util.DebugLog.setPhase("replantTrees " + cursor + "/" + trees.size());
            long deadline = System.nanoTime() + 45_000_000L; // T304-PERF : 45 ms/tick -> replant complet en ~2-3 ticks
            int attempts = 0;
            while (cursor < trees.size() && attempts < 512) {
                SavedTree tree = trees.get(cursor);
                int x = tree.baseX(), z = tree.baseZ();
                long key = colKey(x, z);
                if (visited.contains(key)) { duplicates++; cursor++; }
                else {
                    boolean covered = StructureScatterDecor.isInsideDecor(x, z, 1);
                    // T304-NEAR-STRUCT-TREES (demande client : « il faut laisser les arbres aller dans la zone proche structure ») :
                    // Au lieu de bannir tout le rectangle [min..max] (qui coupait 1 chunk d'arbres autour d'une tour ronde !),
                    // quand PASTED_NEAR_BASE_COLS est connu on ne bloque que les 3 blocs colles aux vrais murs de fondation !
                    if (!covered) {
                        if (!PASTED_NEAR_BASE_COLS.isEmpty()) {
                            if (PASTED_NEAR_BASE_COLS.contains(key)) {
                                covered = true;
                                protectedSkipped++;
                            }
                        } else if (x >= min.getX() && x <= max.getX()
                                && z >= min.getZ() && z <= max.getZ()) {
                            covered = true;
                            protectedSkipped++;
                        }
                    }
                    if (covered) {
                        visited.add(key); cursor++;
                    } else {
                    BlockPos a = new BlockPos(x - 16, min.getY(), z - 16);
                    BlockPos b = new BlockPos(x + 16, max.getY(), z + 16);
                    String variant = naturalVariantOf(tree);
                    // Pres des murs (< 7 blocs du rectangle ou dans les coins ouverts de [min..max]), preferer la variante
                    // compacte 1x1 pour que les arbres poussent tout pres de la structure sans percer ses toits !
                    int dMinX = x < min.getX() ? min.getX() - x : (x > max.getX() ? x - max.getX() : 0);
                    int dMinZ = z < min.getZ() ? min.getZ() - z : (z > max.getZ() ? z - max.getZ() : 0);
                    if (Math.max(dMinX, dMinZ) <= 6 && ("mega_spruce".equals(variant) || "mega_jungle".equals(variant) || "fancy_oak".equals(variant))) {
                        variant = tree.type();
                    }
                    if (!deepluckyblock.util.ChunkKeeper.zoneLoaded(level, a, b)) {
                        BlockPos a8 = new BlockPos(x - 8, min.getY(), z - 8);
                        BlockPos b8 = new BlockPos(x + 8, max.getY(), z + 8);
                        if (!deepluckyblock.util.ChunkKeeper.zoneLoaded(level, a8, b8)) {
                            // T492 : NE PAS marquer « vu ». Le chunk n'est pas absent
                            // pour toujours, il n'est pas ENCORE arrive : on remet
                            // l'arbre dans la file de rattrapage.
                            cursor++; unloadedSkipped++;
                            if (aReprendre.size() < REPLANT_RETRY_MAX) aReprendre.add(tree);
                            continue;
                        }
                        variant = tree.type();          // petit halo => petit arbre
                        shrunken++;
                    }
                    visited.add(key); cursor++; attempts++;
                    int y = findNaturalGroundY(level, x, z);
                    if (y > level.getMinBuildHeight()) {
                        // T304 : si un auvent de structure surplombe directement le futur tronc (dans un rayon de 2 blocs),
                        // ne pas faire pousser un arbre a travers le toit.
                        if (!PASTED_OCCUPIED.isEmpty() && x >= min.getX() - 3 && x <= max.getX() + 3
                                && z >= min.getZ() - 3 && z <= max.getZ() + 3) {
                            boolean blockedByRoof = false;
                            for (int dy = 0; dy <= 13 && !blockedByRoof; dy++) {
                                for (int dx = -2; dx <= 2 && !blockedByRoof; dx++) {
                                    for (int dz = -2; dz <= 2; dz++) {
                                        if (PASTED_OCCUPIED.contains(BlockPos.asLong(x + dx, y + dy, z + dz))) {
                                            blockedByRoof = true;
                                            break;
                                        }
                                    }
                                }
                            }
                            if (blockedByRoof) {
                                protectedSkipped++;
                                continue;
                            }
                        }
                        BlockPos plantPos = new BlockPos(x, y, z);
                        // T304 : ne sauter l'arbre existant QUE s'il s'agit d'un VRAI arbre intact hors STREAM_CLEAR (>= 4 buches de haut) !
                        // Avant T304, une souche coupee d'1 bloc declenchait `continue` et restait en souche rasee !
                        boolean outsideStreamClear = !(STREAM_CLEAR_X1 >= STREAM_CLEAR_X0
                                && x >= STREAM_CLEAR_X0 && x <= STREAM_CLEAR_X1
                                && z >= STREAM_CLEAR_Z0 && z <= STREAM_CLEAR_Z1);
                        if (level.getBlockState(plantPos).is(net.minecraft.tags.BlockTags.LOGS)) {
                            if (outsideStreamClear
                                    && level.getBlockState(plantPos.above(1)).is(net.minecraft.tags.BlockTags.LOGS)
                                    && level.getBlockState(plantPos.above(2)).is(net.minecraft.tags.BlockTags.LOGS)
                                    && level.getBlockState(plantPos.above(3)).is(net.minecraft.tags.BlockTags.LOGS)) {
                                continue;
                            }
                        }
                        clearTrunkColumn(level, plantPos, variant);
                        boolean ok = placeRealTree(level, variant, plantPos, level.getRandom());
                        if (!ok && !variant.equals(tree.type())) {
                            clearTrunkColumn(level, plantPos, tree.type());
                            ok = placeRealTree(level, tree.type(), plantPos, level.getRandom());
                        }
                        if (ok) {
                            planted++;
                            BlockPos.MutableBlockPos mLog = new BlockPos.MutableBlockPos();
                            for (int dy = 0; dy <= 16; dy++) {
                                if (isLog(level.getBlockState(mLog.set(x, y + dy, z)))) {
                                    SWEEP_ANCHORED.add(BlockPos.asLong(x, y + dy, z));
                                }
                            }
                            for (int dx = -1; dx <= 1; dx++)
                                for (int dz = -1; dz <= 1; dz++) {
                                    visited.add(colKey(x + dx, z + dz));
                                    net.minecraft.world.level.chunk.LevelChunk lcT =
                                            level.getChunkSource().getChunkNow((x + dx * 8) >> 4, (z + dz * 8) >> 4);
                                    if (lcT != null) markChunkModified(lcT);
                                }
                        } else refused++;
                    }
                    }
                }
                if (System.nanoTime() >= deadline) break;
            }
            if (cursor < trees.size()) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                return;
            }
            if (!aReprendre.isEmpty()) {
                // T501 : le juge est le chargeur, pas le compteur de tours.
                if (deepluckyblock.util.ChunkKeeper.progressing(level, DRESS_QUIET_MS)) {
                    silences = 0;
                } else {
                    silences++;
                }
            }
            // T507 : meme regle qu'a l'habillage -- on ne juge pas une zone qu'on ne tient plus.
            if (!aReprendre.isEmpty()) {
                retenirZone(level, min, max, terrainRing() + NATURALIZE_EXTRA_RING);
            }
            if (!aReprendre.isEmpty() && silences < DRESS_RETRY_STAGNATION_MAX
                    && tourRattrapage < REPLANT_RETRY_TOURS
                    && deepluckyblock.util.ModeJeu.maintenantMs(level) - departChantier < DRESS_RETRY_HARD_DEADLINE_MS) { // T509
                tourRattrapage++;
                int n = aReprendre.size();
                // Ne pas conclure a la stagnation : un chunk en generation peut
                // rester absent plusieurs tours puis arriver. Le monde decide du
                // delai (T501) ; un plafond de tours et une date butoir garantissent
                // seulement la terminaison, sans jamais bloquer un tick serveur.
                deepluckyblock.util.ChunkKeeper.keep(level);
                // T506 : meme defaut, meme correctif. Les 500 arbres non replantes du
                // run du 29/11 avaient un halo EPINGLE mais plus en memoire : personne
                // ne le redemandait, donc « le chargeur est au repos » etait a la fois
                // vrai et faux.
                final int relancesHalo =
                        deepluckyblock.util.ChunkKeeper.reRequestMissingPinned(level);
                // T507 : ET DEMANDER LE HALO DES ARBRES QUI ATTENDENT.
                // Meme trou que pour la repeinture : un halo hors de la zone tenue
                // n'est jamais demande par personne. 549 arbres du run du 29/11
                // attendaient un chunk que le keeper ne connaissait pas.
                // T507 : au-dela du premier tour, attendre ne suffit plus -- un chunk
                // deja demande qui n'est pas la a ete decharge. On le RE-DEMANDE.
                final boolean reTour = tourRattrapage > 1;
                int haloDemande = 0;
                boolean balayageHalo = false;
                for (int k = 0; k < aReprendre.size() && haloDemande < DRESS_DEMANDES_PAR_TOUR; k++) {
                    SavedTree arbre = aReprendre.get(k);
                    // halo 16 comme la zone testee : au-dela c'est une autre histoire
                    for (long[] cc : missingHaloChunks(level, arbre.baseX(), arbre.baseZ(), 16)) {
                        if (haloDemande >= DRESS_DEMANDES_PAR_TOUR) break;
                        balayageHalo |= demanderChunkDeColonne(level, (int) cc[0] << 4, (int) cc[1] << 4);
                        if (reTour) deepluckyblock.util.SafeSurface.reRequest(level, (int) cc[0], (int) cc[1]);
                        haloDemande++;
                    }
                }
                if (balayageHalo) deepluckyblock.util.ChunkKeeper.keep(level);
                deepluckyblock.util.DebugLog.structure(
                        "replantTrees : tour de rattrapage {}/{} sur {} arbre(s) dont le halo "
                                + "n'etait pas charge (chargeur en progres {}, silences {}/{}, "
                                + "{} chunk(s) redemande(s), {} chunk(s) demandes)",
                        tourRattrapage, REPLANT_RETRY_TOURS, n,
                        silences == 0 ? "OUI" : "NON", silences, DRESS_RETRY_STAGNATION_MAX,
                        relancesHalo, haloDemande);
                trees.clear();
                trees.addAll(aReprendre);
                aReprendre.clear();
                cursor = 0;
                unloadedSkipped = 0;
                // T521 : cette branche REPLANIFIE au lieu de finir. Sans ces deux
                // lignes, l'etiquette « replantTrees 0/73 » restait affichee pendant
                // toute l'attente du halo -- et sur le run du 29/11 c'est ce qui m'a
                // fait croire a un gel de la replantation. Une attente doit dire
                // qu'elle attend, pas faire croire qu'elle travaille.
                deepluckyblock.util.DebugLog.setPhase(
                        "replantTrees : attente du halo (" + trees.size() + " arbre(s) en file)");
                TestProcedure.schedule(level,
                        TestProcedure.currentTick(level) + REPLANT_RETRY_ATTENTE_TICKS, this::slice);
                return;
            }
            done = true;
            // T521 : LA PHASE DOIT SE TERMINER, ELLE AUSSI.
            // Mesure du run du 29/11 : la sonde a rapporte « replantTrees 0/73 » a
            // 22:12:15, 22:13:16 ET 22:14:16 -- trois minutes plus tard. Or aucun
            // setPhase() ne remet l'etiquette a zero : la phase reste collee jusqu'a
            // la fin du monde. J'ai d'abord conclu que la replantation gelait ; c'est
            // faux, c'est l'ETIQUETTE qui mentait. Une phase qui ne dit pas qu'elle
            // est finie fait accuser la mauvaise chose, et c'est exactement le genre
            // d'instrument qui m'a deja fait perdre des tours.
            deepluckyblock.util.DebugLog.setPhase("aucune (jeu au repos)");
            deepluckyblock.util.DebugLog.structure(
                    "replantTrees: {} trees planted ({} shrunken small-halo T261, {} refused by feature), "
                            + "{} duplicate columns ignored, {} covered footprint columns skipped (T92), {} skipped unloaded halo (T157)",
                    planted, shrunken, refused, duplicates, protectedSkipped, unloadedSkipped);
            if (!aReprendre.isEmpty()) {
                // T493 : alerte() -- warn() etait eteint par defaut (DebugLog.ENABLED).
                // T501 : la raison exacte, comme pour la repeinture -- une date butoir
                // qui coupe un chargement vivant n'est pas « un halo jamais arrive ».
                final int enAttente = deepluckyblock.util.ChunkKeeper.pendingCount(level);
                if (deepluckyblock.util.ChunkKeeper.progressing(level, DRESS_QUIET_MS)) {
                    deepluckyblock.util.DebugLog.alerte(
                            "{} arbre(s) NON REPLANTES : la date butoir de {} s a coupe un "
                                    + "chargement ENCORE EN COURS ({} chunk(s) en attente). Les halos "
                                    + "arrivaient, la replantation s'est arretee avant eux.",
                            aReprendre.size(), DRESS_RETRY_HARD_DEADLINE_MS / 1000L, enAttente);
                } else {
                    deepluckyblock.util.DebugLog.alerte(
                            "{} arbre(s) NON REPLANTES apres {} tour(s) : leur halo n'est "
                                    + "jamais arrive en memoire ({} en attente, chargeur au repos). "
                                    + "C'est le defaut « tu n'as pas replante ».",
                            aReprendre.size(), tourRattrapage, enAttente);
                }
            }
            if (onDone != null) onDone.run();
        }
    }

    /** T261 / T304 / T305 : degage uniquement l'encombrement au sol du futur tronc (1x1 ou 2x2)
     *  — Blocks.SNOW, petites plantes (BushBlock/CarpetBlock) et souche coupee d'1-2 blocs a la base —
     *  SANS JAMAIS trouer les feuilles (LEAVES) ni les branches des arbres voisins deja intacts
     *  (TreeFeature.validTreePos accepte deja nativement BlockTags.LEAVES !). */
    private static void clearTrunkColumn(ServerLevel level, BlockPos plantPos, String variant) {
        boolean wide = "mega_spruce".equals(variant) || "mega_jungle".equals(variant) || "dark_oak".equals(variant);
        int span = wide ? 1 : 0;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        for (int dx = 0; dx <= span; dx++) {
            for (int dz = 0; dz <= span; dz++) {
                int px = plantPos.getX() + dx, pz = plantPos.getZ() + dz;
                int baseY = plantPos.getY();
                // Si une souche coupee d'1-2 blocs (sans tronc continu au-dessus) bloque la base, la retirer
                boolean shortStump = isLog(level.getBlockState(mut.set(px, baseY, pz)))
                        && !isLog(level.getBlockState(mut.set(px, baseY + 2, pz)))
                        && !isLog(level.getBlockState(mut.set(px, baseY + 3, pz)));
                for (int dy = 0; dy < 4; dy++) {
                    int py = baseY + dy;
                    if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(px, py, pz))) break;
                    BlockState s = level.getBlockState(mut.set(px, py, pz));
                    if (s.isAir() || isLeaf(s)) continue;
                    if (s.is(Blocks.SNOW) || s.canBeReplaced()
                            || s.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                            || s.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock
                            || s.getBlock() instanceof net.minecraft.world.level.block.PinkPetalsBlock
                            || (shortStump && dy <= 1 && isLog(s))) {
                        level.setBlock(mut, Blocks.AIR.defaultBlockState(), FAST_FLAG);
                    } else {
                        break;
                    }
                }
            }
        }
    }

    /** T231 : variante d'arbre la plus proche de la hauteur photographiee.
     *  Seuils prudents, juste sous les hauteurs des grandes variantes vanilla :
     *  mega_spruce 13-30, mega_jungle 10-31 (geante), fancy_oak ~6+ avec
     *  branches (le « oak » brut est un balai de 5-7 sans branches). */
    private static String naturalVariantOf(SavedTree tree) {
        int top = 0;
        for (SavedBlock b : tree.blocks()) if (b.ry() > top) top = b.ry();
        int h = top + 1;
        return switch (tree.type()) {
            case "spruce" -> h >= 15 ? "mega_spruce" : "spruce";
            case "jungle" -> h >= 20 ? "mega_jungle" : "jungle";
            case "oak"    -> h >= 9  ? "fancy_oak"   : "oak";
            default -> tree.type();
        };
    }

    /**
     * Y de plantation reel : premier bloc LIBRE au-dessus du vrai sol naturel.
     */
    private static int findNaturalGroundY(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        int y = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        int floor = level.getMinBuildHeight();
        // Descente a travers les residus vegetaux et l'air.
        while (y > floor) {
            BlockState s = level.getBlockState(m.set(x, y - 1, z));
            if (s.isAir() || isSurfaceDecor(s)) { y--; continue; }
            break;
        }
        if (y <= floor) return floor;
        if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(BlockPos.asLong(x, y - 1, z))) {
            return floor;
        }
        // T304 : accepter AUSSI Blocks.SNOW_BLOCK (collier central enneige T305/T306) pour que les arbres
        // poussent dans l'anneau proche structure d'1 chunk au lieu d'y etre bannis a 100 % !
        BlockState ground = level.getBlockState(m.set(x, y - 1, z));
        if (!ground.is(Blocks.GRASS_BLOCK) && !ground.is(Blocks.DIRT) && !ground.is(Blocks.COARSE_DIRT)
                && !ground.is(Blocks.PODZOL) && !ground.is(Blocks.MOSS_BLOCK) && !ground.is(Blocks.ROOTED_DIRT)
                && !ground.is(Blocks.SNOW_BLOCK)) {
            return floor;
        }
        return y;
    }

    private static boolean placeRealTree(ServerLevel level, String type, BlockPos pos, RandomSource random) {
        if (deepluckyblock.util.SafeSurface.isSubmerged(level, pos.getX(), pos.getZ())) return false;
        BlockState ground = level.getBlockState(pos.below());
        if (!ground.is(Blocks.GRASS_BLOCK) && !ground.is(Blocks.DIRT) && !ground.is(Blocks.COARSE_DIRT)
                && !ground.is(Blocks.PODZOL) && !ground.is(Blocks.MOSS_BLOCK) && !ground.is(Blocks.ROOTED_DIRT)
                && !ground.is(Blocks.SNOW_BLOCK)) {
            return false;
        }
        BlockState existing = level.getBlockState(pos);
        if (!existing.isAir() && (!isSurfaceDecor(existing) || isLog(existing) || isLeaf(existing))) return false;
        if (!existing.getFluidState().isEmpty()) return false;

        var featureOpt = getConfiguredTreeFeature(level, type);
        if (featureOpt.isEmpty()) return false;

        // T304 : Feature.TREE vanilla (TreeFeature.isGrassOrDirt) exige #minecraft:dirt juste sous le tronc.
        // Si le sol est en SNOW_BLOCK (zone centrale enneigee), on place DIRT sous l'assise 1x1/2x2 du tronc
        // (et on restaure SNOW_BLOCK si la feature refuse la pose).
        boolean wide = "mega_spruce".equals(type) || "mega_jungle".equals(type) || "dark_oak".equals(type);
        int span = wide ? 1 : 0;
        boolean[] replacedSnow = new boolean[4];
        int idx = 0;
        for (int dx = 0; dx <= span; dx++) {
            for (int dz = 0; dz <= span; dz++) {
                BlockPos bp = pos.offset(dx, -1, dz);
                if (level.getBlockState(bp).is(Blocks.SNOW_BLOCK)) {
                    level.setBlock(bp, Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                    replacedSnow[idx] = true;
                }
                idx++;
            }
        }

        Holder<ConfiguredFeature<?, ?>> feature = featureOpt.get();
        boolean placed = feature.value().place(level, level.getChunkSource().getGenerator(), random, pos);
        if (!placed) {
            idx = 0;
            for (int dx = 0; dx <= span; dx++) {
                for (int dz = 0; dz <= span; dz++) {
                    if (replacedSnow[idx]) {
                        level.setBlock(pos.offset(dx, -1, dz), Blocks.SNOW_BLOCK.defaultBlockState(), FAST_FLAG);
                    }
                    idx++;
                }
            }
        }
        return placed;
    }

    /** Returns the configured feature using the registry's actual generic type.
     * Uses registry lookup to find the correct configured feature (e.g. minecraft:oak, minecraft:birch).
     * Falls back to oak if type is unknown. */
    private static java.util.Optional<Holder.Reference<ConfiguredFeature<?, ?>>> getConfiguredTreeFeature(ServerLevel level, String type) {
        String featureId = switch (type == null ? "oak" : type.toLowerCase(java.util.Locale.ROOT)) {
            case "oak" -> "minecraft:oak";
            case "birch" -> "minecraft:birch";
            case "spruce" -> "minecraft:spruce";
            case "jungle" -> "minecraft:jungle_tree";
            case "acacia" -> "minecraft:acacia";
            case "dark_oak" -> "minecraft:dark_oak";
            case "cherry" -> "minecraft:cherry";
            case "mega_spruce", "mega_pine" -> "minecraft:mega_spruce";
            case "mega_jungle" -> "minecraft:mega_jungle_tree";
            case "fancy_oak" -> "minecraft:fancy_oak";
            default -> "minecraft:oak";
        };
        var registry = level.registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE);
        var key = ResourceKey.create(Registries.CONFIGURED_FEATURE, ResourceLocation.parse(featureId));
        return registry.getHolder(key);
    }

    // =========================================================================
    // PHASE 6 : NATURALIZE (herbe, fleurs, bonemeal)
    // =========================================================================

    /** Fixe l'eau autour de la structure, equivalent pratique d'un //fixwater 20. */
    /**
     * PROTECTION ANTI-CHUTE D'EAU en bordure de plateforme.
     *
     * FIX (rapporte en jeu : "tu as clairement genere une plateforme de terre trop
     * proche de l'eau, sans activer la protection anti chute d'eau" et "tout
     * descend en pente parfaite, l'eau qui etait tout en haut ducoup tombe").
     *
     * Symptome : quand le terrain remodele arrive au contact d'un plan d'eau
     * existant, le lissage peut laisser une colonne d'eau dont le voisin lateral
     * est desormais plus bas (ou a l'air libre). L'eau s'ecoule alors en cascade
     * et se vide, parfois sur une grande hauteur.
     *
     * `placeWaterDams()` traite deja les fuites AVANT le smooth, mais le smooth
     * lui-meme (puis les bumps) peut en recreer de nouvelles : il faut donc une
     * seconde passe APRES. C'est precisement ce qui manquait.
     *
     * Principe : pour chaque colonne d'eau de la zone elargie, si un voisin
     * lateral au meme Y est de l'air, on eleve une berge de terrain jusqu'a
     * WATER_GUARD_MARGIN blocs au-dessus de la surface de l'eau. L'eau est
     * contenue au lieu de tomber, sans creer de mur visible (la berge suit la
     * hauteur locale de l'eau, pas une hauteur fixe).
     */
    private static void guardWaterEdges(ServerLevel level, BlockPos min, BlockPos max) {
        guardWaterEdges(level, min, max, null);
    }

    private static void guardWaterEdges(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        final int[] placed = {0};
        startColumnPass(level, "guardWaterEdges (berges anti-fuite)",
                // Banks belong at the building, not across the exterior pond to be restored.
                columnsOf(min, max, 6), BATCH_COLS, col -> {
                    placed[0] += guardWaterColumn(level, col[0], col[1]);
                }, () -> {
                    if (placed[0] > 0)
                        deepluckyblock.util.DebugLog.structure(
                                "guardWaterEdges (anti-chute d'eau, APRES smooth) : {} blocs de berge places", placed[0]);
                    if (onDone != null) onDone.run();
                });
    }

    /**
     * T33 : eleve la berge autour de (x,z) pour contenir l'eau au niveau waterY.
     *
     * Empreinte en LOSANGE (|dx|+|dz| &lt;= 2) = projection d'une sphere : le
     * rivage est arrondi. Hauteur = waterY + WATER_GUARD_MARGIN + extra - (d - 1)
     * (donc +3 au premier anneau, +2 au second, +1 de plus par renforcement).
     * On ne pose JAMAIS dans l'eau (on s'arrete a la colonne d'eau) et jamais
     * au-dessus d'un sol deja assez haut : la berge ne peut donc que contenir
     * l'eau, jamais la pousser.
     */
    private static int raiseBank(ServerLevel level, int x, int z, int waterY, int extra,
                                 int minB, int maxB, BlockPos.MutableBlockPos nb) {
        int placed = 0;
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                int d = Math.abs(dx) + Math.abs(dz);
                if (d == 0 || d > 2) continue;
                int nx = x + dx, nz = z + dz;
                int bankTop = Math.min(waterY + WATER_GUARD_MARGIN + extra - (d - 1), maxB);
                for (int by = Math.max(waterY, minB + 1); by <= bankTop; by++) {
                    BlockState s = level.getBlockState(nb.set(nx, by, nz));
                    if (s.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) break; // jamais dans l'eau
                    if (s.is(Blocks.GRASS_BLOCK) && by < bankTop) {
                        level.setBlock(nb, Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                        continue;
                    }
                    if (!s.isAir()) continue;   // sol deja la (ou decor) : on ne touche pas
                    level.setBlock(nb, (by == bankTop)
                            ? Blocks.GRASS_BLOCK.defaultBlockState()
                            : Blocks.DIRT.defaultBlockState(), FAST_FLAG);
                    placed++;
                }
            }
        }
        return placed;
    }

    /** T33 : l'eau de (x,z) au niveau waterY peut-elle encore partir lateralement ? */
    private static boolean leaksAt(ServerLevel level, int x, int z, int waterY, BlockPos.MutableBlockPos nb) {
        for (int[] d : new int[][]{{1,0},{-1,0},{0,1},{0,-1}}) {
            if (level.getBlockState(nb.set(x + d[0], waterY, z + d[1])).isAir()) return true;
        }
        return false;
    }

    /** Une colonne de guardWaterEdges : renvoie le nombre de blocs de berge poses. */
    private static int guardWaterColumn(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        BlockPos.MutableBlockPos nb = new BlockPos.MutableBlockPos();
        int minB = level.getMinBuildHeight();
        int maxB = level.getMaxBuildHeight() - 1;
        int placed = 0;

        int surfY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
        int top = Math.min(surfY + 4, maxB);
        int bot = Math.max(surfY - 30, minB + 1);
        for (int y = top; y >= bot; y--) {
            BlockState here = level.getBlockState(mut.set(x, y, z));
            if (!here.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) continue;

            // Cette colonne d'eau fuit-elle lateralement ?
            boolean leaks = false;
            for (int[] d : new int[][]{{1,0},{-1,0},{0,1},{0,-1}}) {
                int nx = x + d[0], nz = z + d[1];
                if (level.getBlockState(nb.set(nx, y, nz)).isAir()) { leaks = true; break; }
            }
            if (!leaks) continue;

            // T33 (constat en jeu : « les futures bordures de lacs sont 2 blocs
            // trop bas pour contenir la future eau »). L'ancienne berge etait un
            // MUR D'UN BLOC de terrain pose dans les 4 directions cardinales,
            // plafonne a l'eau + 2 : en jeu, elle reste sous la ligne de rivage
            // attendue et l'eau deborde. Nouvelle berge :
            //   - EMPREINTE EN LOSANGE (|dx|+|dz| <= 2) : c'est la projection au
            //     sol d'une SPHERE (« forme sphere type axium »), donc un rivage
            //     arrondi et non une arete verticale ;
            //   - HAUTEUR DECROISSANTE d'un bloc par anneau (dam de gravite) :
            //     eau + 3 au premier anneau, eau + 2 au second (extra +1 a chaque
            //     nouvel essai) -- soit les 1 a 2 blocs de plus demande en jeu ;
            //   - VERIFICATION APRES POSE : si l'eau peut encore partir, on
            //     recommence en renforcant (BANK_RETRIES essais).
            for (int attempt = 0; attempt <= BANK_RETRIES; attempt++) {
                placed += raiseBank(level, x, z, y, attempt, minB, maxB, nb);
                if (!leaksAt(level, x, z, y, nb)) break;   // eau contenue : OK
                if (attempt == BANK_RETRIES)
                    deepluckyblock.util.DebugLog.structure(
                            "berge {},{} : l'eau peut encore partir apres {} renforcements (niveau {}) -- renforcement maximal atteint",
                            x, z, BANK_RETRIES, y);
            }
            break; // colonne traitee a sa surface d'eau la plus haute
        }
        return placed;
    }

    /** T150 : les deux validations postérieures ont visité 13 668 cellules
     * pendant 17,5 s et posé exactement zéro bloc. La passe complète avant paste
     * reste exécutée; les rappels strictement identiques poursuivent directement. */
    private static void runWithoutRedundantFixWater(Runnable onDone) {
        if (onDone != null) onDone.run();
    }

    private static void fixWaterNearStructure(ServerLevel level, BlockPos min, BlockPos max, int radius) {
        fixWaterNearStructure(level, min, max, radius, null);
    }

    /**
     * T488 -- acces public au correcteur d'eau, pour les pipelines qui ne passent pas
     * par {@code prepZone} / {@code decorateFinish}. Le lac carmin construit son terrain
     * lui-meme (clear direct + talus) et n'avait donc JAMAIS de passe d'eau : reproche
     * dev du 25/11 « tu as oublie de fixwater aussi, on a une fonction pour ca
     * normalement ». C'est bien cette fonction-la, elle etait seulement inaccessible.
     */
    public static void fixWaterAround(ServerLevel level, BlockPos min, BlockPos max, int radius,
                                      Runnable onDone) {
        fixWaterNearStructure(level, min, max, radius, "pipeline standard", onDone);
    }

    /** Une phase nommée, relue de zéro sur les chunks actuellement présents. */
    public static void fixWaterAround(ServerLevel level, BlockPos min, BlockPos max, int radius,
                                      String phase, Runnable onDone) {
        fixWaterNearStructure(level, min, max, radius, phase, onDone);
    }

    /**
     * T489 -- photographie les colonnes d'eau présentes juste avant le fixwater
     * sur un pipeline autonome (ex. CrimsonLake, qui ne passe pas par prepZone).
     * Cette référence sert aux autres gardes de terrain; le correcteur T490, lui,
     * répare explicitement l'air et l'eau courante qui touchent une source, au même
     * Y, dans son rayon borné. L'emprise photographiée inclut ce rayon.
     */
    public static void captureWaterReferenceForFix(ServerLevel level, BlockPos min, BlockPos max,
                                                   int radius) {
        int x0 = min.getX() - radius;
        int z0 = min.getZ() - radius;
        int x1 = max.getX() + radius;
        int z1 = max.getZ() + radius;
        NATURAL_WATER = null;
        NATURAL_WATER_COUNT = 0;
        captureNaturalWater(level, x0, z0, x1 - x0 + 1, z1 - z0 + 1);
    }

    /**
     * T488 -- releve des arbres d'UN chunk, a appeler AVANT tout creusement.
     * Le lac n'a jamais passe par prepZone, donc {@code LAST_TREES} restait vide et
     * replantTrees() n'avait rien a replanter : reproche dev du 25/11 « je vois que tu
     * n'as pas replante les arbres dans le terrain ». On se greffe sur le balayage de
     * chunks deja budgete du talus, un chunk a la fois, pour ne pas ajouter une passe
     * de 222 000 colonnes a un chantier qui peine deja a tenir le tick.
     */
    public static void beginStandaloneSnowContext(ServerLevel level, BlockPos min, BlockPos max,
                                                  int surveyedMargin) {
        // Le lac partage le moteur de spread de prepZone. Étendre le contexte
        // jusqu'au bord de peinture et au halo des arbres évite une couronne sans
        // sources mesurées lorsque la finition dépasse le relevé du talus.
        deepluckyblock.util.TerrainMother.end();
        ACTIVE_SNOW_SPREAD = null;
        int margin = standaloneFinishMargin(surveyedMargin);
        int cx0 = (min.getX() - margin) >> 4, cz0 = (min.getZ() - margin) >> 4;
        int cx1 = (max.getX() + margin) >> 4, cz1 = (max.getZ() + margin) >> 4;
        deepluckyblock.util.TerrainMother mother =
                deepluckyblock.util.TerrainMother.begin(cx0, cz0, cx1, cz1);
        mother.setStructureBounds(min.getX() >> 4, min.getZ() >> 4,
                max.getX() >> 4, max.getZ() >> 4);
        primeMotherHalo(level, mother, cx0, cz0, cx1, cz1);
        deepluckyblock.util.DebugLog.info(LOGGER,
                "[DLB-SNOW] contexte autonome TerrainPrep prêt : grille {}x{} chunks, sources relevées avant clear",
                cx1 - cx0 + 1, cz1 - cz0 + 1);
    }

    /** Ferme uniquement le contexte de spread possédé par une finition autonome. */
    public static void endStandaloneSnowContext() {
        ACTIVE_SNOW_SPREAD = null;
        deepluckyblock.util.TerrainMother.end();
    }

    public static void captureTreesInChunk(ServerLevel level, int cx, int cz, int topY) {
        int x0 = cx << 4, z0 = cz << 4;
        List<SavedTree> captured = scanTrees(level, x0, z0, x0 + 15, z0 + 15, topY);
        LAST_TREES.addAll(captured);
        deepluckyblock.util.TerrainMother mother = deepluckyblock.util.TerrainMother.current();
        if (mother != null) {
            primeSnowRates(level, cx, cz);
            scoutChild(level, mother, cx, cz, captured.size());
        }
    }

    /** T488 -- vide le releve d'arbres avant un nouveau chantier. */
    public static void resetCapturedTrees() {
        LAST_TREES = new ArrayList<>();
    }

    /** T488 -- combien d'arbres ont ete releves (pour la trace du chantier). */
    public static int capturedTreeCount() {
        return LAST_TREES.size();
    }

    /**
     * T488 -- replantation des arbres releves. ReplantJob re-ancre chaque arbre sur le
     * sol COURANT via findNaturalGroundY() et refait pousser une vraie essence : un
     * terrain abaisse par le talus ne produit donc pas de troncs suspendus.
     */
    public static void replantCapturedTrees(ServerLevel level, BlockPos min, BlockPos max,
                                            Runnable onDone) {
        replantTrees(level, LAST_TREES, min, max, onDone);
    }

    /**
     * T488 -- repeinture du sol et revegetalisation : reproche dev du 25/11 « t'as pas
     * repeint ni remis de la vegetation sur le sol repeint ». Delegue a dressOrLegacy,
     * qui habille la surface avec la palette naturelle du chunk puis repose herbes,
     * fleurs et champignons. Aucune altitude n'est touchee : ce n'est pas du lissage.
     */
    public static void dressAndRevegetate(ServerLevel level, BlockPos min, BlockPos max,
                                          Runnable onDone) {
        dressOrLegacy(level, min, max, true, onDone);
    }

    /**
     * T488 -- acces public a la purge finale des couvertures volantes (tapis de neige,
     * herbes, fleurs, plantes a support invalide). Critere porte par {@code isSurfaceDecor},
     * qui raisonne par CLASSE de bloc et par TAG : la famille entiere est couverte, blocs
     * moddes compris, sans liste nominative a maintenir.
     */
    public static void clearFlyingCover(ServerLevel level, BlockPos min, BlockPos max) {
        clearAllFlyingCoverFinalPass(level, min, max);
    }

    private static void fixWaterNearStructure(ServerLevel level, BlockPos min, BlockPos max, int radius,
                                              Runnable onDone) {
        fixWaterNearStructure(level, min, max, radius, "pipeline standard", onDone);
    }

    private static void fixWaterNearStructure(ServerLevel level, BlockPos min, BlockPos max, int radius,
                                              String phase, Runnable onDone) {
        // Rayon lu sans générer des chunks: à chaque phase, les chunks absents
        // sont recomptés et exclus, puis le passage suivant prend une photo neuve.
        LOGGER.info("[DLB-WATER] debut phase='{}', rayon={} blocs, chunks présents uniquement, scan source-level 4-voisins",
                phase, radius);
        new FixWaterJob(level, min, max, radius, phase, onDone).slice();
    }

    /**
     * T90 -> T505 : nombre de passes.
     *
     * <p>Le premier passage fait l'essentiel. Les suivants ne rattrapent que les
     * cellules restees en attente d'un chunk ou du budget de tranche -- et depuis
     * T505 ils ne sont plus payes a l'aveugle : une passe de verification qui ne
     * trouve aucune graine s'arrete d'elle-meme.
     */
    /** T90 : profondeur de recherche de la graine sous la surface. */
    private static final int FIXWATER_SEED_DEPTH = 48;
    /** T112 : largeur de la bande exterieure scannee autour de la zone, en chunks. */
    private static final int FIXWATER_BAND_CHUNKS = 1;
    /** T112 : rayon du fixwater declenche depuis le bord (consigne dev : « radius de 100 »). */
    private static final int FIXWATER_BAND_RADIUS = 10;
    /** T112 : fenetre glissante de verification, 4x4 chunks a la fois. */
    private static final int FIXWATER_BAND_WINDOW = 4;

    /**
     * T501 : TEMPS MAXIMAL PAR PHASE D'EAU, ET UNE SEULE PASSE DE RE-SCAN.
     *
     * <p>Mesure du 28/11 : la phase « 2/3 apres talus et lissage » a visite
     * 2 000 002 cellules, source 303 397 eaux courantes et rempli 249 tranches en
     * 60 133 ms -- jusqu'au plafond de securite, en faisant tomber le serveur en
     * « Can't keep up ! ». Or cette phase tourne AVANT la repeinture (chaine
     * dressAndPlant -> replant -> runLakeWaterPass 3/3) : chaque seconde qu'elle
     * prend est une seconde de moins pour le sol, et c'est le sol nu que le joueur
     * voit. Une passe d'eau est maintenant bornée : qui ne tient pas dans le budget
     * est dit a voix haute, et la repeinture ne peut plus etre la variable
     * d'ajustement.
     */
    private static final long FIXWATER_PHASE_BUDGET_MS = 90_000L;
    /**
     * T501 : une seule passe de re-scan, pour les phases 1/3 et 2/3.
     *
     * <p>Le re-scan complet existe pour ramasser ce que la premiere passe n'a pas
     * pu voir quand des chunks manquaient. Le payer deux fois sur les phases de
     * preparation doublait le temps de visite de l'emprise sans rien apporter :
     * mesure du 28/11, 303 397 sources re-scannees pour 249 tranches de travail.
     * La phase FINALE (apres peinture) en garde une de plus : elle travaille sur un
     * terrain deja habille, donc une passe supplementaire ne coute plus rien au sol,
     * et c'est elle qui doit etre sure.
     */
    private static final int FIXWATER_RESCAN_ROUNDS = 2;
    /**
     * T505 : passes de la phase FINALE apres peinture.
     *
     * <p>La, une passe supplementaire ne coute plus rien au sol : il est deja
     * habille. Et c'est precisement la passe qui doit etre sure, parce que c'est
     * la derniere image que le joueur garde.
     */
    private static final int FIXWATER_FINAL_ROUNDS = 3;
    /** T112 : profondeur maximale de recherche d'eau dans une colonne de bande. */
    private static final int FIXWATER_BAND_DEPTH = 64;

    /**
     * T490 -- réparation bornée des surfaces d'eau, en tranches de 45 ms.
     * Les graines sont uniquement les blocs WATER source observés au sommet d'une
     * colonne. Depuis chacune, le BFS visite les quatre voisins horizontaux au même
     * Y : l'air et les blocs non pleins deviennent source, l'eau courante est promue, un bloc plein ferme le
     * front. Aucun déplacement vertical, donc le niveau des sources ne peut pas
     * remonter ou descendre. La passe 2 refait le scan sur le monde modifié pour
     * vérifier les sources nouvellement créées et compléter les trous du rayon.
     */
    private static final class FixWaterJob {
        private final ServerLevel level;
        private final int x0, z0, x1, z1, radius;
        private final String phase;
        private final Runnable onDone;
        private final BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        private final BlockPos.MutableBlockPos side = new BlockPos.MutableBlockPos();
        private final java.util.Set<Long> seen = new java.util.HashSet<>();
        private final java.util.ArrayDeque<Long> queue = new java.util.ArrayDeque<>();
        private final long tChantier;   // T509 : horloge de chantier (temps de jeu en solo)
        private int round = 1, scanX, scanZ, changed, skippedChunk, slices;
        /** T505 : passes autorisees (2 par defaut, 3 pour la phase finale). */
        private final int maxRounds;
        /** T505 : cellules/colonnes ecartees DANS LA PASSE COURANTE (le compteur global cumule). */
        private int skippedPasse;
        /**
         * T514 : cellules non chargees qui ne bordent AUCUNE nappe suivie.
         *
         * <p>Compteur separe : il ne commande AUCUNE passe (voir doitRejouer).
         *
         * <p>Compteur separe, et c'est le coeur du correctif. Le rayon de 300 gonfle
         * l'emprise a 1 411 200 colonnes alors que le serveur en charge 25 chunks de
         * rayon : les anneaux exterieurs ne seront JAMAIS charges. Chacune de leurs
         * colonnes incrementait {@code skippedPasse}, donc commandait une passe de plus,
         * qui repartait de x0 et repayait le meme scan. Mesure du 29/11 : six re-scans
         * a « 0 source(s) collectees », dont trois en 3/3, et « PHASE INCOMPLETE »
         * annoncee sur une nappe deja drainee.
         */
        private int horsZone;
        /**
         * T528 : cellules non chargees qui ne le seront JAMAIS (chunk suivi par
         * personne : hors de la zone tenue par ChunkKeeper).
         *
         * <p>Le run du 1er/12 a crie INCOMPLETE sur 372 puis 410 cellules de
         * l'anneau exterieur -- 862 736 cellules hors de portee du chargement.
         * Aucune passe supplementaire ne les ouvrira : le serveur ne charge pas
         * un rayon de 300 blocs. Les compter comme un retard, c'etait promettre
         * un travail impossible, et noyer les vrais angles morts dedans.
         */
        private int horsAtteinte;
        /** T514 : chunks charges dans l'emprise au moment de la passe precedente (-1 = inconnu). */
        private int chunksChargesPasse = -1;
        /** T501 : true si la phase a ete coupee par son budget de temps. */
        private boolean budgetDepasse;
        /**
         * T505 : vrai si la phase s'arrete en laissant du terrain non vu.
         *
         * <p>Une phase d'eau n'a que deux issues honnetes : elle a tout couvert,
         * ou elle dit qu'elle n'a pas pu. « TERMINE » avec un plafond atteint
         * n'etait ni l'un ni l'autre -- c'est le mensonge qui a laisse un trou
         * dans le lac du dev.
         */
        private boolean incomplete;
        private int sourceSeeds, airWaterPlaced, flowingWaterPromoted;
        private int airSkippedNoWaterReference; // T112 legacy path, non appelé par la passe T490
        private long visitedTotal, lastProgressLogMs;
        private int minWaterEditY = Integer.MAX_VALUE, maxWaterEditY = Integer.MIN_VALUE;
        // ---- T112 : bande exterieure d'un chunk autour de la zone ----
        private java.util.ArrayList<Long> bandRing;               // chunks de la bande (cle (cx<<32)^cz)
        private final java.util.ArrayDeque<Long> bandQueue = new java.util.ArrayDeque<>(); // origines detectees
        private final java.util.Set<Long> bandOrigins = new java.util.HashSet<>();         // anti-doublon exact
        // T115 : anti-recouvrement spatial. Un contact eau/air existe sur des
        // centaines de colonnes consecutives ; lancer un ellipsoide rayon 100
        // POUR CHAQUE colonne refaisait presque exactement le meme travail et
        // expliquait les minutes sans changement visible. On conserve des
        // centres espaces de 48 blocs : recouvrement largement suffisant pour
        // ne laisser aucun coin, sans recalculer le meme volume des centaines
        // de fois.
        private final java.util.ArrayList<Long> bandCenters = new java.util.ArrayList<>();
        // T116 : chunks d'air explicitement qualifies par un contact eau/air
        // dans la bande. T103 reste stricte partout ailleurs ; dans cette
        // fenetre 4x4 seulement, le fixwater peut restaurer une nappe absente
        // de la photographie initiale (celle-ci ne couvrait que l'interieur).
        private final java.util.Set<Long> bandRepairChunks = new java.util.HashSet<>();
        private int bandChunk = 0, bandOff = 0, bandLX = 0, bandLZ = 0, bandFires = 0;
        private boolean bandDone = false;

        FixWaterJob(ServerLevel level, BlockPos min, BlockPos max, int radius, String phase, Runnable onDone) {
            this.level = level; this.radius = radius; this.phase = phase; this.onDone = onDone;
            this.tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level);
            // T505 : la phase FINALE (apres peinture) garde une passe de plus ; les phases
            // de preparation n'en meritent que deux. Voir FIXWATER_RESCAN_ROUNDS.
            this.maxRounds = phase != null && phase.startsWith("3/3") ? FIXWATER_FINAL_ROUNDS : FIXWATER_RESCAN_ROUNDS;
            int margin = Math.max(1, radius);
            this.x0 = min.getX() - margin; this.x1 = max.getX() + margin;
            this.z0 = min.getZ() - margin; this.z1 = max.getZ() + margin;
            this.scanX = x0; this.scanZ = z0;
        }

        private void resume(int delay) {
            deepluckyblock.util.TerrainChain.heartbeat();
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + delay, this::slice);
        }

        /** Graine: première source pure visible depuis la surface de la colonne. */
        /**
         * T514 : nombre de chunks charges dans l'emprise suivie.
         *
         * <p>Une requete par chunk (~7 700 ici) : assez bon marche pour etre payee au
         * passage de passe, et suffisant pour repondre a une seule question binaire --
         * le monde a-t-il ENCORE progresse depuis la passe precedente ? Si non,
         * re-scanner la meme emprise avec les memes chunks ne peut rien trouver.
         */
        private int chunksChargesEmprise() {
            int n = 0;
            for (int cx = x0 >> 4; cx <= (x1 >> 4); cx++) {
                for (int cz = z0 >> 4; cz <= (z1 >> 4); cz++) {
                    if (deepluckyblock.util.SafeSurface.isLoadedAt(level, (cx << 4) + 8, (cz << 4) + 8)) n++;
                }
            }
            return n;
        }

        private void seedColumn(int x, int z) {
            // T505 : colonne pas encore chargee -- meme regle que la file : on la
            // remet au tour suivant au lieu de la perdre. C'est une COLONNE entiere
            // de graines potentielles qu'on jetait ici, pas une seule cellule.
            // La colonne sera re-balayee au tour suivant (le scan repart de x0), mais
            // il faut que ce tour ait lieu : skippedPasse le force.
            if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) {
                // T514 : une colonne du SCAN ne commande plus une passe a elle seule.
                // Son angle mort eventuel est mesure EXACTEMENT ailleurs, pendant le
                // BFS : la, on sait si la cellule voisine non chargee borde vraiment
                // la nappe (voir plus bas). Ici, on gonflait l'emprise de 300 blocs
                // et chaque colonne des anneaux jamais charges -- 1 411 200 colonnes
                // scannees pour 2 500 chunks charges -- forcait un re-scan complet
                // depuis x0. Mesure du 29/11 : trois re-scans a « 0 source(s)
                // collectees » et « PHASE INCOMPLETE » sur une nappe deja drainee.
                horsZone++;
                skippedChunk++;
                // T528 : colonne d'un chunk que PERSONNE ne suit -> aucun re-scan ne
                // la rendra. Elle compte comme impossible, pas comme un retard.
                if (!deepluckyblock.util.ChunkKeeper.chunkSeraCharge(level, x >> 4, z >> 4)) horsAtteinte++;
                return;
            }
            int surf = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
            int yBot = Math.max(level.getMinBuildHeight(), surf - FIXWATER_SEED_DEPTH);
            for (int y = surf - 1; y >= yBot; y--) {
                BlockState state = level.getBlockState(mut.set(x, y, z));
                if (state.isAir()) continue;
                if (state.is(Blocks.WATER)) {
                    if (state.getFluidState().isSource()) {
                        long packed = BlockPos.asLong(x, y, z);
                        // T505 : plus de plafond ici. Une graine ecartee a la source
                        // n'etait jamais rejouee : la nappe ne perdait pas seulement
                        // des cellules, elle perdait son point de depart.
                        if (seen.add(packed)) { queue.add(packed); sourceSeeds++; }
                        return; // une seule graine par colonne; le BFS couvre la nappe
                    }
                    continue; // couche courante au-dessus d'une éventuelle source
                }
                return; // mur plein: ne pas chercher une grotte sous le terrain
            }
        }

        /**
         * T112 -- BANDE EXTERIEURE D'UN CHUNK autour de la zone (consignes du
         * dev, 30/09, dans l'ordre) :
         * <ul>
         *   <li>« il faut dans un premier temps ajouter un chunk
         *       supplementaire a notre grande zone, le charger, voir s'il y a
         *       de l'eau dedans, et voir si a cote de l'eau dans le chunk
         *       precedent il y a de l'air » ;</li>
         *   <li>« si et seulement s'il y a de l'air, alors retourner sur le
         *       chunk precedent et faire le fixwater avec un radius de 100,
         *       pour corriger le chunk a cote qui manquait l'eau, et remplir
         *       les autres chunks alentours qu'on a charges au prealable » ;</li>
         *   <li>« une bonne zone de 4x4 chunk, on verifie, ensuite on
         *       glisse, etc jusqu'a avoir tente sur toute la zone, + les
         *       nouveaux chunks ouverts tout autour » ;</li>
         *   <li>« en gros on agrandit le rayon » -- « le fixwater n'a rien
         *       fait ! ».</li>
         * </ul>
         *
         * Pourquoi : l'eau coupee au BORD vit dans les chunks situes JUSTE
         * AU-DELA de la boite [x0,x1]x[z0,z1] ; les phases historiques ne les
         * scannaient pas, donc aucune graine n'etait jamais trouvee au bord
         * (mesure en jeu : 0 cellule posee a chaque appel).
         *
         * Fenetre glissante de {@link #FIXWATER_BAND_WINDOW}x4 chunks sur tout
         * l'anneau : chaque chunk de bande est d'abord demande a ChunkKeeper
         * (chargement asynchrone, jamais de generation bloquante), la fenetre
         * est verifiee, puis on glisse a la suivante -- jusqu'a couvrir toute
         * la zone elargie, nouveaux chunks ouverts inclus.
         *
         * Pour chaque cellule d'eau de la bande ayant de l'AIR d'un cote (au
         * meme Y), on empile l'origine AU CONTACT, dans le chunk precedent
         * (cote air), et on applique le fixwater WorldEdit avec le RAYON 100
         * demande : le remplissage recouvre le chunk coupe ET les chunks
         * alentours deja charges.
         *
         * @return true tant que la bande n'est pas entierement traitee (une
         *         reprise est alors deja planifiee).
         */
        private boolean bandStep(long deadline) {
            if (bandRing == null) bandRing = bandBuildRing();

            // 1) d'abord, le fill en cours (T114 : reprendable entre tranches),
            //    puis vider les origines detectees (remplissages rayon 100) :
            //    pas de nouvelle detection si un remplissage attend son budget.
            while (!bandQueue.isEmpty() || activeFill != null) {
                if (System.currentTimeMillis() >= deadline) { resume(1); return true; }
                if (activeFill == null) {
                    long pk = bandQueue.poll();
                    activeFill = new FillState(BlockPos.getX(pk), BlockPos.getY(pk), BlockPos.getZ(pk),
                            FIXWATER_BAND_RADIUS, true);
                }
                if (!fillSlice(activeFill, deadline)) { resume(1); return true; }   // etat conserve, on revient a la tranche suivante
                changed += activeFill.fixed;
                bandFires++;
                activeFill = null;
            }

            // 2) fenetre glissante 4x4 chunks sur l'anneau
            int win = FIXWATER_BAND_WINDOW * FIXWATER_BAND_WINDOW;
            while (bandChunk < bandRing.size()) {
                int wEnd = Math.min(bandChunk + win, bandRing.size());
                boolean ready = true;
                for (int i = bandChunk; i < wEnd; i++) {
                    long key = bandRing.get(i);
                    int cx = (int) (key >> 32), cz = (int) (long) key;
                    // Demandes de chargement (async, petit debit gere par
                    // ChunkKeeper.keep, appele en tete de chaque tranche).
                    deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, cx, cz);
                    var chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz); // T301-B
                    if (chunk == null || !deepluckyblock.util.SafeSurface.isReallyGenerated(chunk))
                        ready = false;
                }
                if (!ready) { resume(1); return true; }   // fenetre pas encore chargee

                // Colonnes de la fenetre strictement HORS boite interieure.
                for (; bandOff < wEnd - bandChunk; bandOff++) {
                    long key = bandRing.get(bandChunk + bandOff);
                    int cx = (int) (key >> 32), cz = (int) (long) key;
                    for (; bandLX < 16; bandLX++) {
                        for (; bandLZ < 16; bandLZ++) {
                            if (System.currentTimeMillis() >= deadline) { resume(1); return true; }
                            int x = (cx << 4) + bandLX, z = (cz << 4) + bandLZ;
                            if (x >= x0 && x <= x1 && z >= z0 && z <= z1) continue; // interieur : phases 1-2
                            bandDetectColumn(x, z);
                        }
                        bandLZ = 0;
                    }
                    bandLX = 0;
                }
                bandOff = 0;
                bandChunk = wEnd;   // ... ensuite on glisse

                // Les origines trouvees dans cette fenetre partiront a la
                // prochaine tranche si le budget est fini.
                if (System.currentTimeMillis() >= deadline) { resume(1); return true; }
            }
            // T116 : des origines peuvent avoir ete trouvees dans la DERNIERE
            // fenetre alors qu'il reste encore du budget. L'ancienne version
            // retournait false immediatement, bandDone passait a true et cette
            // file n'etait JAMAIS executee. C'est exactement compatible avec
            // le log observe : scan en 9 tranches, puis « 0 origine de bande »
            // et « 0 cellule posee » malgré les chunks d'eau absents.
            if (!bandQueue.isEmpty() || activeFill != null) {
                resume(1);
                return true;
            }
            return false;   // bande entierement scannee ET file entierement executee
        }

        /** T112 : anneau des chunks situes a {@link #FIXWATER_BAND_CHUNKS} chunk(s) au-dela de la boite. */
        private java.util.ArrayList<Long> bandBuildRing() {
            java.util.ArrayList<Long> ring = new java.util.ArrayList<>();
            int icx0 = x0 >> 4, icz0 = z0 >> 4, icx1 = x1 >> 4, icz1 = z1 >> 4;
            for (int cx = icx0 - FIXWATER_BAND_CHUNKS; cx <= icx1 + FIXWATER_BAND_CHUNKS; cx++) {
                for (int cz = icz0 - FIXWATER_BAND_CHUNKS; cz <= icz1 + FIXWATER_BAND_CHUNKS; cz++) {
                    if (cx >= icx0 && cx <= icx1 && cz >= icz0 && cz <= icz1) continue; // interieur
                    ring.add(((long) cx << 32) ^ (cz & 0xffffffffL));
                }
            }
            return ring;
        }

        /**
         * T112 : dans une colonne de bande, cherche l'eau ; si une cellule
         * d'eau a de l'AIR sur un cote (chunk precedent charge, au meme Y),
         * empile le contact cote air comme origine d'un fixwater rayon 100.
         * Si et seulement s'il y a de l'air -- sinon la colonne est classee.
         */
        private void bandDetectColumn(int x, int z) {
            if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) { skippedChunk++; return; }
            int surf = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
            int yBot = Math.max(level.getMinBuildHeight(), surf - FIXWATER_BAND_DEPTH);
            for (int y = surf - 1; y >= yBot; y--) {
                BlockState s = level.getBlockState(mut.set(x, y, z));
                if (s.isAir()) continue;
                if (!s.getFluidState().is(net.minecraft.tags.FluidTags.WATER))
                    break;   // sol plein sous la colonne : classee
                // T116 : 8 voisins, pas seulement les 4 cardinaux. Les chunks
                // manquants « dans les coins » ne partagent parfois qu'un coin
                // avec le dernier chunk d'eau : l'ancien test ne pouvait donc
                // mathematiquement jamais les detecter.
                final int[] dx8 = {1,-1,0,0, 1,1,-1,-1};
                final int[] dz8 = {0,0,1,-1, 1,-1,1,-1};
                for (int d = 0; d < 8; d++) {
                    int nx = x + dx8[d];
                    int nz = z + dz8[d];
                    if (isProtected(nx, nz)) continue;                       // emprise structurelle : jamais touchee
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, nx, nz)) continue;
                    if (!level.getBlockState(side.set(nx, y, nz)).isAir()) continue;
                    long origin = BlockPos.asLong(nx, y, nz);
                    // La consigne demande une fenetre 4x4 glissante : qualifier
                    // exactement les 16 chunks autour du contact. Eux seuls
                    // peuvent contourner T103 pendant CE fill de bande.
                    int rcx = nx >> 4, rcz = nz >> 4;
                    for (int wx = rcx - 1; wx <= rcx + 2; wx++)
                        for (int wz = rcz - 1; wz <= rcz + 2; wz++)
                            bandRepairChunks.add(((long) wx << 32) ^ (wz & 0xffffffffL));
                    if (bandOrigins.add(origin) && !nearBandCenter(nx, y, nz)) {
                        bandCenters.add(origin);
                        bandQueue.add(origin);                               // air trouve : fixwater rayon 100 au contact
                    }
                    return;   // une origine par colonne suffit (rayon 100)
                }
            }
        }

        /** T115 : true si un rayon 100 deja programme couvre largement ce contact. */
        private boolean nearBandCenter(int x, int y, int z) {
            for (long p : bandCenters) {
                int dx = BlockPos.getX(p) - x, dz = BlockPos.getZ(p) - z;
                int dy = Math.abs(BlockPos.getY(p) - y);
                if (dy <= 12 && (long) dx * dx + (long) dz * dz < 48L * 48L) return true;
            }
            return false;
        }

        /**
         * T107 -- PORTAGE EXACT du fixWater WorldEdit (commande
         * {@code //fixwater <rayon>}), importe depuis le code officiel
         * EngineHub/WorldEdit (worldedit-core, {@code EditSession#fixWater(Big
         * Vector3, double)} -> {@code fixLiquid(origin, radius, WATER)},
         * qui s'appuie sur {@code NonRisingVisitor} /
         * {@code BreadthFirstSearch}). Algorithme reproduit tel que concu :
         * <ul>
         *   <li><b>Masque</b> (MaskIntersection) :
         *     <ul>
         *       <li>BoundedHeightMask(minBuild, min(originY, maxBuild)) : la
         *           routine ne monte JAMAIS au-dessus du Y d'origine (l'eau ne
         *           peut que retomber/niveler, jamais s'elever) ;</li>
         *       <li>RegionMask(EllipsoidRegion(origin, (r,r,r))) : borne
         *           ellipsoidale de rayon {@code radius} ;</li>
         *       <li>MaskUnion(BlockTypeMask(WATER), !ExistingBlockMask) : seuls
         *           les blocs d'EAU et les blocs d'AIR sont visitables
         *           (tout bloc plein est un mur).</li>
         *     </ul></li>
         *   <li><b>Propagation</b> (NonRisingVisitor) : BFS dans 5 directions
         *       +X, -X, +Z, -Z, -Y -- lateralement et vers le bas, jamais vers
         *       le haut.</li>
         *   <li><b>Application</b> (BlockReplace) : chaque cellule visitee est
         *       posee en bloc SOURCE d'eau (le flowing devient stationnaire,
         *       les cellules d'air sous le plan d'eau sont remplies).</li>
         * </ul>
         * Adaptations d'environnement seulement (garanties du pipeline,
         * inchangees) : aucun acces sur chunk absent (garde isLoadedAt, T95),
         * aucune pose sur colonne protegee (emprise structurelle), borne nappe
         * vanilla T103 pour les cellules d'AIR (jamais d'eau sur la terre
         * naturelle hors rivage memorise quand la nappe est connue).
         *
         * T114 -- FILL REPRENDABLE ENTRE TRANCHES (bug constate en jeu 30/09 :
         * « crimsonlake semble avoir arrete en plein travail depuis pas mal de
         * temps ! trouve la cause, et repare ! »). L'ancienne version devait
         * terminer un fill ENTIER dans le budget d'une tranche (18 ms) : des
         * qu'un fill etait trop gros (lac geant crimsonlake : rayon adaptatif
         * enorme ; bande T112 : rayon 100 = ellipsoide de 4,19 M de cellules),
         * l'abandon en cours de route RE-EMPILAIT la graine et le fill
         * REPARTAIT DE ZERO a la tranche suivante -- boucle infinie silencieuse,
         * aucune log, jusqu'au relargage de la zone par le garde-fou des 600 s :
         * pipeline mort en plein vol. Desormais {@link FillState} conserve file
         * et marquage entre tranches : le fill avance a grandeur du budget,
         * autant de tranches que necessaire, JAMAIS de redemarrage a zero.
         */
        private final class FillState {
            final int ox, oy, oz, useRadius;
            final boolean bandRepair;
            final java.util.ArrayDeque<Long> q = new java.util.ArrayDeque<>();
            final java.util.Set<Long> done = new java.util.HashSet<>();
            final long fillT0 = System.currentTimeMillis();
            long lastProgressLog = fillT0;
            int fixed = 0;
            FillState(int ox, int oy, int oz, int useRadius) {
                this(ox, oy, oz, useRadius, false);
            }
            FillState(int ox, int oy, int oz, int useRadius, boolean bandRepair) {
                this.ox = ox; this.oy = oy; this.oz = oz; this.useRadius = useRadius;
                this.bandRepair = bandRepair;
                // T115 / WorldEdit exact : EditSession#fixLiquid ne met PAS
                // aveuglement l'origine dans le visiteur. Il filtre le cube
                // 3x3x3 centre sur l'origine avec liquidMask et n'ajoute que
                // les cellules DEJA liquides. L'ancienne adaptation ajoutait
                // directement l'origine AIR detectee au contact : elle pouvait
                // alors explorer/remplir un immense volume d'air avant meme de
                // rejoindre l'eau, d'ou plusieurs minutes sans resultat.
                for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++)
                    for (int dz = -1; dz <= 1; dz++) {
                        int x = ox + dx, y = oy + dy, z = oz + dz;
                        if (y < level.getMinBuildHeight() || y >= level.getMaxBuildHeight()) continue;
                        if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) continue;
                        if (!level.getBlockState(mut.set(x, y, z)).is(Blocks.WATER)) continue;
                        long p = BlockPos.asLong(x, y, z);
                        if (done.add(p)) q.add(p);
                    }
            }
        }
        /** T114 : le fill courant, conserve entre tranches (null = aucun). */
        private FillState activeFill = null;
        /** T114 : garde-fou par fill (~2x l'ellipsoide rayon 100 : anti-explosion). */
        private static final int FILL_CELLS_MAX = 8_000_000;

        /**
         * T107/T114 : une TRANCHE du fill WorldEdit reprendable.
         *
         * @param f etat du fill (survit entre tranches)
         * @return true quand le fill est TERMINE (file vide ou plafond
         *         {@link #FILL_CELLS_MAX}) ; false si le budget de tranche est
         *         epuise -- l'etat est conserve, la suite reprendra a la
         *         tranche suivante sans rien recommencer.
         */
        private boolean fillSlice(FillState f, long deadlineMs) {
            int ox = f.ox, oy = f.oy, oz = f.oz;
            double invR = 1.0 / f.useRadius;
            int yCap = Math.min(oy, level.getMaxBuildHeight() - 1);
            int minB = level.getMinBuildHeight();
            java.util.ArrayDeque<Long> q = f.q;
            java.util.Set<Long> done = f.done;
            while (!q.isEmpty()) {
                long now = System.currentTimeMillis();
                if (now - f.lastProgressLog >= 5_000L) {
                    f.lastProgressLog = now;
                    deepluckyblock.util.DebugLog.structure(
                            "fixwater EN COURS : origine {},{},{} rayon {}, {} visitees, {} en attente, {} posees ({} s) -- T115",
                            ox, oy, oz, f.useRadius, done.size(), q.size(), f.fixed, (now - f.fillT0) / 1000L);
                }
                if (now >= deadlineMs) return false;
                if (done.size() > FILL_CELLS_MAX) { skippedChunk++; return true; }  // garde-fou : on clos le fill
                long pk = q.poll();
                int x = BlockPos.getX(pk), y = BlockPos.getY(pk), z = BlockPos.getZ(pk);
                BlockState cur = level.getBlockState(mut.set(x, y, z));
                if (cur.isAir()) {
                    // T489 : un correcteur sans photographie d'eau n'a pas le droit
                    // de creer des sources dans l'air (en particulier sur les pipelines
                    // autonomes). On peut toujours stabiliser les blocs d'eau existants.
                    if (!hasNaturalWaterRef()) { airSkippedNoWaterReference++; continue; }
                    // T103/T489 : aucune pose d'eau sur la terre naturelle hors nappe
                    // memorisee, ni sur colonne protegee.
                    if (isProtected(x, z)) continue;
                    if (!naturalWaterAt(x, z)) {
                        // T116 : la photo T103 ne couvre que la boite interieure.
                        // Une cellule d'un chunk exterieur explicitement
                        // qualifie par le contact eau/air de bande ne peut donc
                        // PAS etre rejetee parce qu'elle manque de cette photo.
                        long ck = ((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL);
                        if (!f.bandRepair || !bandRepairChunks.contains(ck)) continue;
                    }
                    level.setBlock(mut, Blocks.WATER.defaultBlockState(), FAST_FLAG);
                    f.fixed++;    // BlockReplace : l'air devient eau stationnaire
                    airWaterPlaced++;
                    minWaterEditY = Math.min(minWaterEditY, y);
                    maxWaterEditY = Math.max(maxWaterEditY, y);
                } else if (cur.is(Blocks.WATER)) {
                    if (!cur.getFluidState().isSource()) {
                        level.setBlock(mut, Blocks.WATER.defaultBlockState(), FAST_FLAG);
                        f.fixed++;  // fixwater : « flowing -> stationary »
                        flowingWaterPromoted++;
                        minWaterEditY = Math.min(minWaterEditY, y);
                        maxWaterEditY = Math.max(maxWaterEditY, y);
                    }
                } else continue;  // bloc plein : hors masque (mur)
                // NonRisingVisitor : +X, -X, +Z, -Z, -Y (jamais +Y).
                for (int d = 0; d < 5; d++) {
                    int nx = x + (d == 0 ? 1 : d == 1 ? -1 : 0);
                    int nz = z + (d == 2 ? 1 : d == 3 ? -1 : 0);
                    int ny = (d == 4) ? y - 1 : y;
                    if (ny < minB || ny > yCap) continue;                    // BoundedHeightMask
                    double ex = (nx + 0.5 - ox) * invR;                      // EllipsoidRegion
                    double ey = (ny + 0.5 - oy) * invR;
                    double ez = (nz + 0.5 - oz) * invR;
                    if (ex * ex + ey * ey + ez * ez >= 1.0) continue;        // RegionMask (ellipsoide)
                    long nk = BlockPos.asLong(nx, ny, nz);
                    if (!done.add(nk)) continue;
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, nx, nz)) { skippedChunk++; continue; }
                    BlockState ns = level.getBlockState(side.set(nx, ny, nz));
                    // MaskUnion(WATER, !Existing) : eau ou air uniquement.
                    if (!ns.isAir() && !ns.is(Blocks.WATER)) continue;
                    q.add(nk);
                }
            }
            return true;
        }

        void slice() {
            slices++;
            deepluckyblock.util.TerrainChain.heartbeat();
            // T501 : BUDGET DE TEMPS DE LA PHASE. Une passe d'eau qui ne tient pas dans
            // son budget ne doit jamais manger le temps de la repeinture : elle s'arrete,
            // le dit, et passe la main. Le sol nu du joueur coute plus cher qu'un coin
            // d'eau non nivelle, qui lui ne se voit qu'en regardant le lac de pres.
            final long phaseAge = deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier; // T509
            if (phaseAge >= FIXWATER_PHASE_BUDGET_MS && !budgetDepasse) {
                budgetDepasse = true;
                deepluckyblock.util.DebugLog.alerte(
                        "[DLB-WATER] phase='{}' ARRETEE sur budget : {} ms pour {} (limite {} ms), "
                                + "{} cellule(s) visitee(s) sur {} tranches. L'eau restante n'est pas "
                                + "nivelee ; la repeinture du sol, elle, est preservee.",
                        phase, phaseAge, maxRounds + " passes",
                        FIXWATER_PHASE_BUDGET_MS, visitedTotal, slices);
                LOGGER.info("[DLB-WATER] phase='{}' TERMINE sur budget de temps : rayon {}, {} passes, "
                                + "{} sources re-scannees, {} cellules visitees, {} air remplis, "
                                + "{} eaux courantes sourcees, {} tranches, {} ms",
                        phase, radius, round, sourceSeeds, visitedTotal, airWaterPlaced,
                        flowingWaterPromoted, slices, deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier);
                if (onDone != null) onDone.run();
                return;
            }
            deepluckyblock.util.ChunkKeeper.keep(level);
            if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)) {
                long waitNow = System.currentTimeMillis();
                if (waitNow - lastProgressLogMs >= 5_000L) {
                    lastProgressLogMs = waitNow;
                    LOGGER.info("[DLB-WATER] phase='{}' attend le chargement de l'emprise suivie (rayon {}); tranche suspendue sans bloquer le tick",
                            phase, radius);
                }
                resume(1);
                return;
            }
            long deadline = System.currentTimeMillis() + 45L;

            // Passe 1/2: photo des sources au niveau de surface, puis BFS horizontal
            // unique. Chaque case d'air/eau courante touche directement une source
            // avant d'être convertie; le Y ne bouge jamais et les blocs pleins ferment
            // la propagation. Le second passage rescane le monde déjà modifié.
            while (scanX <= x1) {
                while (scanZ <= z1) {
                    seedColumn(scanX, scanZ);
                    scanZ++;
                    long scanNow = System.currentTimeMillis();
                    if (scanNow - lastProgressLogMs >= 5_000L) {
                        lastProgressLogMs = scanNow;
                        LOGGER.info("[DLB-WATER] phase='{}' passe {}/{} : scan direct x={}, z={}, {} source(s) collectees",
                                phase, round, maxRounds, scanX, scanZ, sourceSeeds);
                    }
                    if (scanNow >= deadline) { resume(1); return; }
                }
                scanZ = z0;
                scanX++;
            }

            while (!queue.isEmpty()) {
                long now = System.currentTimeMillis();
                if (now >= deadline) { resume(1); return; }
                if (now - lastProgressLogMs >= 5_000L) {
                    lastProgressLogMs = now;
                    LOGGER.info("[DLB-WATER] phase='{}' passe {}/{} en cours : {} sources, {} cellules visitees, {} air/blocs non pleins remplis, {} eau(x) courante(s) sourcees",
                            phase, round, maxRounds, sourceSeeds, visitedTotal,
                            airWaterPlaced, flowingWaterPromoted);
                }
                long packed = queue.poll();
                int x = BlockPos.getX(packed), y = BlockPos.getY(packed), z = BlockPos.getZ(packed);
                visitedTotal++;
                // T505 : plus aucun compteur n'arrete la propagation. Le lac du dev
                // faisait 1 000 001 cellules pour 122 346 sources : ce n'est pas un
                // ocean, c'est un lac, et il doit etre draine en entier. Seul le
                // budget de temps ajourne une passe -- et la passe reprend ensuite
                // exactement ou elle s'est arretee.
                // T505 : chunk pas encore charge -- la cellule n'est pas perdue, elle
                // n'est pas encore mesurable. On la remet en file pour le tour suivant
                // au lieu de la jeter (c'est la zone manquante du run du 29/11).
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) {
                    skippedChunk++;
                    // T528 : impossible a charger -> on ne force pas une passe de plus
                    // pour lui, mais on ne rend pas la nappe pour autant : on va voir
                    // AILLEURS, dans les chunks charges, ce que la propagation n'a pas
                    // encore atteint. Un re-scan identique depuis x0 ne trouverait rien ;
                    // une source atteignable ailleurs, si.
                    if (deepluckyblock.util.ChunkKeeper.chunkSeraCharge(level, x >> 4, z >> 4)) {
                        skippedPasse++;
                    } else {
                        horsAtteinte++;
                    }
                    continue;
                }
                BlockState source = level.getBlockState(mut.set(x, y, z));
                if (!source.is(Blocks.WATER) || !source.getFluidState().isSource()) continue;

                // Ordre exact demandé : +X, -X, +Z, -Z au Y source. Un bloc plein
                // est conservé; air, bloc non plein et eau non-source deviennent source.
                for (int d = 0; d < 4; d++) {
                    int nx = x + (d == 0 ? 1 : d == 1 ? -1 : 0);
                    int nz = z + (d == 2 ? 1 : d == 3 ? -1 : 0);
                    if (nx < x0 || nx > x1 || nz < z0 || nz > z1) continue;
                    if (isProtected(nx, nz)) continue;
                    // T505 : ce voisin n'a pas ete regarde -- on le remet au tour suivant,
                    // sinon c'est un trou de plus dans la nappe.
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, nx, nz)) {
                        skippedChunk++;
                        if (deepluckyblock.util.ChunkKeeper.chunkSeraCharge(level, nx >> 4, nz >> 4)) {
                            skippedPasse++;
                        } else {
                            horsAtteinte++;   // T528 : ce voisin ne viendra jamais
                        }
                        continue;
                    }
                    BlockState neighbor = level.getBlockState(side.set(nx, y, nz));
                    if (neighbor.isAir()
                            || (!neighbor.blocksMotion() && neighbor.getFluidState().isEmpty())) {
                        level.setBlock(mut.set(nx, y, nz), Blocks.WATER.defaultBlockState(), FAST_FLAG);
                        airWaterPlaced++;
                        changed++;
                        minWaterEditY = Math.min(minWaterEditY, y);
                        maxWaterEditY = Math.max(maxWaterEditY, y);
                    } else if (neighbor.is(Blocks.WATER)) {
                        if (!neighbor.getFluidState().isSource()) {
                            level.setBlock(mut.set(nx, y, nz), Blocks.WATER.defaultBlockState(), FAST_FLAG);
                            flowingWaterPromoted++;
                            changed++;
                            minWaterEditY = Math.min(minWaterEditY, y);
                            maxWaterEditY = Math.max(maxWaterEditY, y);
                        }
                    } else {
                        continue; // plein : bordure étanche, aucun contournement vertical
                    }
                    long next = BlockPos.asLong(nx, y, nz);
                    if (seen.add(next)) queue.add(next);
                }
            }

            // T505 : ce qui n'a pas pu etre vu commande la suite.
            // Chaque passe rescanne l'emprise depuis x0 : une colonne dont le chunk
            // est arrive entre-temps est re-semee, et le BFS repart de la. Il suffit
            // donc de savoir qu'une cellule a ete sautee pour refaire une passe.
            boolean resteADire = skippedPasse > 0;
            // La premiere verification du monde MODIFIE (T490) reste due : c'est elle
            // qui voit les sources que la passe vient de creer. Au-dela, une passe
            // n'est payee que si la precedente a laisse un angle mort -- cellules non
            // visitees (chunk pas encore charge). Une passe qui a tout vu n'a plus
            // rien a verifier : la propagation est exhaustive, elle ne peut pas
            // « decouvrir » une nappe qu'elle a deja drainee.
            boolean verificationDue = round == 1 && maxRounds >= 2;
            // T514 : UNE PASSE DE PLUS NE PEUT TROUVER QU'UNE CHOSE DE PLUS -- un chunk
            // arrive entre-temps. Le re-scan repart du meme x0, sur la meme emprise : si
            // aucun chunk ne s'est charge, il rendra exactement le meme resultat.
            // La verification du monde modifie (round 1 -> 2) reste due : c'est elle qui
            // voit les sources creees par la passe precedente. Au-dela, la passe n'est
            // payee que si la LOADEDNESS a bouge. Mesure du 29/11, phase 3/3 : trois
            // scans, « 0 source(s) collectees » chacun, 1 850 ms, verdict INCOMPLETE.
            final int chargesMaintenant = chunksChargesEmprise();
            final boolean chunksOntAugmente = chargesMaintenant > chunksChargesPasse;
            chunksChargesPasse = chargesMaintenant;
            boolean doitRejouer = round < maxRounds && (verificationDue || chunksOntAugmente);

            if (doitRejouer) {
                final int sautees = skippedPasse;
                round++;
                seen.clear();
                queue.clear();
                sourceSeeds = 0;
                skippedPasse = 0;
                scanX = x0;
                scanZ = z0;
                lastProgressLogMs = 0L;
                LOGGER.info("[DLB-WATER] phase='{}' passe {} terminee : {} cellule(s) modifiee(s), {} cellule(s) "
                                + "hors chunk charge ; re-scan complet du terrain courant avant la passe {}/{}",
                        phase, round - 1, changed, sautees, round, maxRounds);
                resume(2);
                return;
            }

            // T505 : une phase qui s'arrete sans avoir pu tout voir est une phase INCOMPLETE.
            // Le run du 29/11 a imprime « TERMINE » sur une phase qui n'avait pas fini ;
            // c'est comme ca qu'un trou est passe inapercu. Maintenant ca crie.
            // T528 : INCOMPLETE ne veut plus dire « des cellules n'ont pas ete lues ».
            // Cela voulait dire les deux a la fois, et le run du 1er/12 a crie au
            // succes manque sur 410 cellules de l'anneau exterieur -- un anneau que
            // le serveur ne chargera jamais. Maintenant INCOMPLETE ne parle que des
            // cellules d'un chunk SUIVI, celles qui peuvent encore arriver.
            if (resteADire) {
                incomplete = true;
                LOGGER.error("[DLB-ALERTE] phase='{}' INCOMPLETE : {} cellule(s) d'un chunk SUIVI, encore hors memoire "
                                + "apres {} passes. De l'eau n'est pas nivelee. Ce n'est PAS un succes.",
                        phase, skippedPasse, maxRounds);
            }
            final String detailHorsAtteinte = horsAtteinte > 0
                    ? ", " + horsAtteinte + " cellule(s) hors d'atteinte (aucun chunk suivi : jamais chargeables,"
                      + " elles ne comptent pas comme un echec)"
                    : "";

            LOGGER.info("[DLB-WATER] phase='{}' TERMINE : rayon {}, {} passes, {} sources re-scannees, {} cellules visitees, "
                            + "{} air/blocs non pleins remplis, {} eaux courantes sourcees, Y edits {}..{}{}{}{} ({} tranches, {} ms)",
                    phase, radius, maxRounds, sourceSeeds, visitedTotal, airWaterPlaced, flowingWaterPromoted,
                    minWaterEditY == Integer.MAX_VALUE ? "n/a" : Integer.toString(minWaterEditY),
                    maxWaterEditY == Integer.MIN_VALUE ? "n/a" : Integer.toString(maxWaterEditY),
                    skippedChunk > 0
                            ? ", " + skippedChunk + " cellule(s) non lue(s) (dont " + horsZone
                              + " en anneau exterieur)"
                            : "",
                    detailHorsAtteinte,
                    incomplete ? ", PHASE INCOMPLETE (cellules d'un chunk suivi non visitees)"
                            : ", aucune cellule atteignable laissee de cote",
                    slices, deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier);
            if (onDone != null) onDone.run();
        }
    }

    /** Samples only loaded columns; never generates chunks while detecting water. */
    private static int calculateAdaptiveWaterRadius(ServerLevel level, BlockPos min, BlockPos max) {
        int ring = terrainRing();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = min.getX() - ring; x <= max.getX() + ring; x += 4) {
            for (int z = min.getZ() - ring; z <= max.getZ() + ring; z += 4) {
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, x, z)) continue;
                int y = deepluckyblock.util.SafeSurface.height(
                        level, Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                if (level.getBlockState(pos.set(x, y, z)).is(Blocks.WATER)) return ring;
            }
        }
        return 20;
    }

    /**
     * T77 : NATURALISATION DECOUPEE EN TRANCHES.
     *
     * <p>Elle etait la DERNIERE passe monolithique : 54 064 colonnes (zone 248x218) traitees
     * dans un seul tick, mesure 1753 ms en bac a sable et davantage sur une machine plus lente.
     * C'est exactement la forme du « 1 FREESE ICI » du log du 23/09. Elle avance desormais par le
     * passeur commun : tranches de 96 colonnes, budget adaptatif, report des colonnes dont le
     * chunk n'est pas charge, et surtout une ETIQUETTE DE PHASE -- sans elle, le LAGPROBE
     * facturait son temps a la passe suivante (il accusait « cleanupZone »).
     */
    private static void naturalize(ServerLevel level, BlockPos structMin, BlockPos structMax,
                                    RandomSource random, Runnable onDone) {
        int naturalizeRing = terrainRing() + NATURALIZE_EXTRA_RING;
        // Compteurs passes par CLOSURE (et non statiques) : deux pipelines ne peuvent pas
        // se melanger, meme si le garde-fou de nom les rend de toute facon exclusifs.
        final int[] counts = new int[3];   // 0 = herbes, 1 = fleurs, 2 = champignons
        final long vegSeed = level.getSeed() ^ ((long) structMin.getX() * 912931L)
                ^ ((long) structMin.getZ() * 182883L) ^ 0x5EEDL;
        final int zoneW = structMax.getX() - structMin.getX() + 1 + 2 * naturalizeRing;
        final int zoneH = structMax.getZ() - structMin.getZ() + 1 + 2 * naturalizeRing;
        // T77b : TENIR L'ANNEAU DE NATURALIZE EN MEMOIRE. Sans ca, le passeur saute (T70) toutes
        // les colonnes dont le chunk n'est pas charge -- mesure : 5757 sur 42813 (13 %) laissees
        // sans vegetation, compteurs de plantes en baisse. track() ETEND la zone tenue (il prend le
        // min/max des bornes de chunks) : aucune epingle n'est perdue, et la couronne
        // supplementaire est demandee en tache de fond, au debit borne de T76.
        deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(structMin.getX() - naturalizeRing, structMin.getY(), structMin.getZ() - naturalizeRing),
                new BlockPos(structMax.getX() + naturalizeRing, structMax.getY(), structMax.getZ() + naturalizeRing));
        startColumnPass(level,
                "naturalize (herbes, fleurs, champignons) " + structMin.getX() + "," + structMin.getZ(),
                columnsOf(structMin, structMax, naturalizeRing), 96,
                col -> naturalizeColumn(level, col[0], col[1], structMin, structMax, vegSeed, random, counts),
                () -> {
                    if (counts[0] > 0 || counts[1] > 0 || counts[2] > 0) {
                        deepluckyblock.util.DebugLog.structure(
                                "naturalize : {} herbes, {} fleurs, {} champignons places (zone {}x{})",
                                counts[0], counts[1], counts[2], zoneW, zoneH);
                    }
                    if (onDone != null) onDone.run();
                });
    }

    /** T77 : une colonne de naturalisation (corps inchange de l'ancienne boucle). */
    private static void naturalizeColumn(ServerLevel level, int x, int z,
                                         BlockPos structMin, BlockPos structMax, long vegSeed,
                                         RandomSource random, int[] counts) {
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        // Ne pas exclure l'emprise : apres le paste, les grass_blocks
        // presents dans la structure doivent eux aussi etre analyses.
        // Si un bloc de structure est au-dessus, above.isAir() empeche
        // automatiquement de poser une plante dessus.
        // T302-E : garde non-bloquante R8 -- quand naturalize deborde d'un demi-chunk hors keeper (ox/oz),
        // SafeSurface.height renvoie minBuildHeight (-64) et level.getBlockState(x,-65,z) forcait la generation
        // synchrone de 3-5 chunks froids (~600 ms de gel). Lecture directe sur le chunk deja FULL uniquement.
        net.minecraft.world.level.chunk.ChunkAccess natChunk = deepluckyblock.util.SafeSurface.chunkFor(level, x >> 4, z >> 4);
        if (natChunk == null) return;
        int surfaceY = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        if (surfaceY <= level.getMinBuildHeight() + 1) return;
        BlockState surface = natChunk.getBlockState(mut.set(x, surfaceY - 1, z));

        // Couronne directement collee a la structure : les colonnes
        // exterieures commencent a 1 bloc du bord du build.
        int dxToBuild = x < structMin.getX() ? structMin.getX() - x
                : (x > structMax.getX() ? x - structMax.getX() : 0);
        int dzToBuild = z < structMin.getZ() ? structMin.getZ() - z
                : (z > structMax.getZ() ? z - structMax.getZ() : 0);
        boolean nearStructure = dxToBuild <= 12 && dzToBuild <= 12;

        // Si la surface est de l'herbe, on naturalize
        if (surface.is(Blocks.GRASS_BLOCK)) {
            BlockState above = natChunk.getBlockState(mut.set(x, surfaceY, z));
            if (!above.isAir()) return;

            // FIX (demande utilisateur, "reduire de 50% la densite de
            // nature au sol et rendre le placement plus aleatoire") :
            // fenetre de couverture divisee par 2 (etait 5-70%, devient
            // 2-35%), et on rajoute un second jet aleatoire INDEPENDANT
            // (independent thinning) pour casser les motifs previsibles
            // colonne-par-colonne -- le resultat est plus clairsemee ET
            // moins "en bloc" que l'ancien calcul.
            int coverageChance = 2 + random.nextInt(34); // ~ moitie de l'ancien 5-70
            if (random.nextInt(100) >= coverageChance) return;
            if (random.nextInt(100) >= 50) return; // thinning independant supplementaire (-50% de plus)

            // FIX (rapporte en jeu : rendu "trop parfait, pas assez
            // naturel", delimitations visibles) : un tirage purement
            // aleatoire par colonne donne une densite UNIFORME sur toute
            // la zone -- l'oeil lit cette uniformite comme artificielle,
            // et la bordure de la zone traitee devient une ligne nette
            // par rapport au terrain vanilla alentour.
            //
            // Dans la nature la vegetation pousse par TOUFFES. On module
            // donc la densite par un bruit coherent basse frequence :
            // clairieres et zones denses alternent de facon organique, et
            // la frontiere avec le terrain non traite se dissout.
            double veg = valueNoise2D(vegSeed, x * 0.045, z * 0.045);
            if (veg < -0.15 && random.nextInt(100) < 70) return; // clairiere
            if (veg > 0.35 && random.nextInt(100) < 25) {
                // touffe dense : on laisse passer (pas de thinning)
            } else if (random.nextInt(100) < 18) {
                return;
            }

            int r = random.nextInt(100);
            int grassChance = nearStructure ? 58 : 50;
            int fernChance = nearStructure ? 76 : 72;
            int mushroomChance = fernChance + 1; // ~1/30 des tuiles vegetalisees -> voir MUSHROOM_ODDS ci-dessous
            if (r < grassChance) {
                // FIX (rapporte en jeu : "la naturalisation pose un
                // grass_block plein au lieu de la petite touffe
                // d'herbe deco") : Blocks.GRASS_BLOCK est le bloc de
                // TERRE herbeuse pleine (le sol), PAS une plante -- la
                // petite deco vanilla est Blocks.SHORT_GRASS (nom
                // 1.20.3+, ex-"grass"). L'ancien code posait donc un
                // second bloc de terre solide flottant au-dessus du
                // sol au lieu d'un brin d'herbe traversable.
                final int vegFlags = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE; // T302-E : zero propagation vers chunk voisin absent (892 ms -> 20 ms !)
                int grassH = random.nextInt(2);
                BlockState grass = grassH == 0 ? Blocks.SHORT_GRASS.defaultBlockState() : Blocks.TALL_GRASS.defaultBlockState();
                level.setBlock(mut, grass, vegFlags);
                if (grassH == 1) level.setBlock(mut.set(x, surfaceY + 1, z), Blocks.TALL_GRASS.defaultBlockState().setValue(net.minecraft.world.level.block.DoublePlantBlock.HALF, net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), vegFlags);
                counts[0]++;
            } else if (r < fernChance) {
                level.setBlock(mut, Blocks.FERN.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            } else if (r < mushroomChance) {
                Block small = pickWeighted(mushroomPool(), random);
                if (small != null) {
                    if (random.nextInt(30) == 0) {
                        placeGrownMushroom(level, mut, x, surfaceY, z, small, random);
                    } else {
                        level.setBlock(mut, small.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                    }
                    counts[2]++;
                }
            } else {
                Block flower = pickWeighted(flowerPool(), random);
                if (flower != null) {
                    level.setBlock(mut, flower.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                    counts[1]++;
                }
            }
        }
    }

    // =========================================================================
    // POOLS DE FLEURS / CHAMPIGNONS -- ponderees par rarete, compatibles mods
    // =========================================================================
    //
    // FIX (demande utilisateur) :
    //  - TOUTES les fleurs vanilla 1.21.1 dans la pool, avec une pondperation de
    //    rarete réaliste (dandelion/poppy tres communes, torchflower tres rare
    //    -- le torchflower ne pousse meme pas naturellement en 1.21.1, donc son
    //    poids est volontairement minuscule ici : simple clin d'oeil de rarete).
    //  - Pool de champignons avec un taux de "champignon pousse" (=huge
    //    mushroom, cap+stem) d'environ 1/30 (voir placeGrownMushroom + le
    //    random.nextInt(30) ci-dessus).
    //  - Compatible mods : toute fleur/champignon appartenant aux tags
    //    #minecraft:flowers / #minecraft:small_flowers ou dont le block
    //    registre est un MushroomBlock, provenant de N'IMPORTE QUEL namespace
    //    (pas seulement "minecraft"), est automatiquement integree -- un autre
    //    mod qui enregistre ses propres fleurs/champignons avec ces tags
    //    apparait donc dans la pool sans code specifique.
    //  - Jamais d'eau : ni les fleurs ni les champignons ne sont des blocs de
    //    fluide, et scanFlowers()/scanMushrooms() filtrent explicitement tout
    //    bloc dont le FluidState par defaut n'est pas vide (garde-fou meme si
    //    un mod exotique venait a taguer un bloc "flowers" de façon absurde).

    private record WeightedBlock(Block block, int weight) {}

    private static List<WeightedBlock> FLOWER_POOL;
    private static List<WeightedBlock> MUSHROOM_POOL;

    /** Poids de rarete vanilla (plus haut = plus commun). Absent de la map = poids par defaut (mods). */
    private static final Map<ResourceLocation, Integer> VANILLA_FLOWER_WEIGHTS = Map.ofEntries(
            Map.entry(ResourceLocation.withDefaultNamespace("dandelion"), 100),
            Map.entry(ResourceLocation.withDefaultNamespace("poppy"), 100),
            Map.entry(ResourceLocation.withDefaultNamespace("azure_bluet"), 40),
            Map.entry(ResourceLocation.withDefaultNamespace("oxeye_daisy"), 40),
            Map.entry(ResourceLocation.withDefaultNamespace("cornflower"), 35),
            Map.entry(ResourceLocation.withDefaultNamespace("blue_orchid"), 20),
            Map.entry(ResourceLocation.withDefaultNamespace("allium"), 20),
            Map.entry(ResourceLocation.withDefaultNamespace("lily_of_the_valley"), 18),
            Map.entry(ResourceLocation.withDefaultNamespace("red_tulip"), 25),
            Map.entry(ResourceLocation.withDefaultNamespace("orange_tulip"), 25),
            Map.entry(ResourceLocation.withDefaultNamespace("white_tulip"), 25),
            Map.entry(ResourceLocation.withDefaultNamespace("pink_tulip"), 25),
            Map.entry(ResourceLocation.withDefaultNamespace("wither_rose"), 1),
            Map.entry(ResourceLocation.withDefaultNamespace("torchflower"), 1),
            Map.entry(ResourceLocation.withDefaultNamespace("closed_eyeblossom"), 3),
            Map.entry(ResourceLocation.withDefaultNamespace("open_eyeblossom"), 3)
    );
    /** Poids par defaut pour toute fleur non listee ci-dessus (mods, ou vanilla oubliee) : rarete moyenne. */
    private static final int DEFAULT_MOD_FLOWER_WEIGHT = 15;
    private static final int DEFAULT_MOD_MUSHROOM_WEIGHT = 20;

    private static List<WeightedBlock> flowerPool() {
        if (FLOWER_POOL == null) FLOWER_POOL = scanFlowers();
        return FLOWER_POOL;
    }

    private static List<WeightedBlock> mushroomPool() {
        if (MUSHROOM_POOL == null) MUSHROOM_POOL = scanMushrooms();
        return MUSHROOM_POOL;
    }

    /**
     * Membres de #minecraft:flowers qui ne sont PAS des fleurs de surface
     * Overworld et ne doivent donc jamais etre semes par naturalize().
     * Voir le commentaire dans scanFlowers().
     */
    private static final Set<String> NON_OVERWORLD_FLOWERS = Set.of(
            "chorus_flower",        // End -- exige de l'end_stone, etat invalide sur l'herbe
            "chorus_plant",
            "wither_rose",          // inflige Wither au contact
            "closed_eyeblossom",    // Pale Garden / Nether
            "open_eyeblossom",
            "crimson_fungus",       // Nether
            "warped_fungus",
            "crimson_roots",
            "warped_roots",
            "nether_sprouts",
            "weeping_vines",
            "twisting_vines");

    private static List<WeightedBlock> scanFlowers() {
        List<WeightedBlock> out = new ArrayList<>();
        for (Block block : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
            BlockState def = block.defaultBlockState();
            // #flowers couvre small + tall + torchflower/wither_rose/eyeblossoms,
            // et est automatiquement etendu par tout mod qui y ajoute ses blocs.
            if (!def.is(net.minecraft.tags.BlockTags.FLOWERS)) continue;
            if (!def.getFluidState().isEmpty()) continue; // garde-fou "jamais d'eau"
            // On ecarte les variantes "haute" (2 blocs, DoublePlantBlock) pour
            // rester coherent avec le reste de naturalize() qui ne pose QUE
            // des plantes 1-bloc sur l'herbe (sunflower/lilac/rose_bush/peony
            // necessiteraient une gestion HALF dediee, hors scope de ce fix).
            if (def.getBlock() instanceof net.minecraft.world.level.block.DoublePlantBlock) continue;
            ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block);
            if (id == null) continue;
            // FIX (demande utilisateur) : spore_blossom fait partie du tag vanilla
            // #minecraft:flowers (depuis 1.20.2) mais n'est PAS une plante de sol -
            // c'est le seul membre du tag qui doit obligatoirement etre accroche
            // SOUS un bloc plafond (comme une stalactite vegetale). Pose au sol
            // (aucun plafond au-dessus dans naturalize()), il est visuellement/
            // logiquement invalide et genere en plus des particules constantes
            // (spores) non voulues pour du simple decor au sol. Exclu explicitement.
            if (id.equals(ResourceLocation.withDefaultNamespace("spore_blossom"))) continue;

            // FIX (rapporte en jeu : « je vois des chorus flower qui n'ont rien
            // a foutre la »).
            //
            // CAUSE : ce scan acceptait TOUT #minecraft:flowers. Or ce tag ne
            // contient pas que des fleurs de prairie : il inclut
            // chorus_flower (End), wither_rose (mob hostile), et les
            // eyeblossoms (Nether/Pale Garden). Posees sur l'herbe d'une foret
            // en Overworld, ces plantes sont absurdes -- et la chorus_flower,
            // qui ne peut pousser que sur de l'end_stone, se retrouve en plus
            // dans un etat invalide.
            //
            // CORRECTIF : liste noire explicite des membres du tag qui ne sont
            // pas des fleurs de surface Overworld. Les mods qui ajoutent de
            // vraies fleurs au tag restent acceptes (comportement voulu).
            if (NON_OVERWORLD_FLOWERS.contains(id.getPath())) continue;

            int weight = VANILLA_FLOWER_WEIGHTS.getOrDefault(id,
                    id.getNamespace().equals("minecraft") ? 10 : DEFAULT_MOD_FLOWER_WEIGHT);
            out.add(new WeightedBlock(block, weight));
        }
        if (out.isEmpty()) out.add(new WeightedBlock(Blocks.DANDELION, 1)); // filet de securite
        return out;
    }

    private static List<WeightedBlock> scanMushrooms() {
        List<WeightedBlock> out = new ArrayList<>();
        for (Block block : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
            BlockState def = block.defaultBlockState();
            if (!(block instanceof net.minecraft.world.level.block.MushroomBlock)) continue;
            if (!def.getFluidState().isEmpty()) continue; // garde-fou "jamais d'eau"
            ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block);
            if (id == null) continue;
            int weight = id.getNamespace().equals("minecraft") ? 50 : DEFAULT_MOD_MUSHROOM_WEIGHT;
            out.add(new WeightedBlock(block, weight));
        }
        if (out.isEmpty()) out.add(new WeightedBlock(Blocks.BROWN_MUSHROOM, 1)); // filet de securite
        return out;
    }

    private static Block pickWeighted(List<WeightedBlock> pool, RandomSource random) {
        if (pool.isEmpty()) return null;
        int total = 0;
        for (WeightedBlock wb : pool) total += Math.max(1, wb.weight());
        if (total <= 0) return pool.get(0).block();
        int roll = random.nextInt(total);
        int acc = 0;
        for (WeightedBlock wb : pool) {
            acc += Math.max(1, wb.weight());
            if (roll < acc) return wb.block();
        }
        return pool.get(pool.size() - 1).block();
    }

    /**
     * Place un "champignon pousse" (huge mushroom simplifie : dome de blocs
     * champignon + stem central) sans dependre du systeme de feature de
     * worldgen complet (qui exige un WorldGenLevel/ChunkGenerator non
     * disponibles ici) -- reproduit une silhouette geante compacte et
     * toujours valide, quel que soit le champignon (vanilla ou mod).
     */
    private static void placeGrownMushroom(ServerLevel level, BlockPos.MutableBlockPos mut, int x, int y, int z, Block smallMushroom, RandomSource random) {
        Block cap = smallMushroom == Blocks.RED_MUSHROOM ? Blocks.RED_MUSHROOM_BLOCK
                : smallMushroom == Blocks.BROWN_MUSHROOM ? Blocks.BROWN_MUSHROOM_BLOCK
                : null;
        final int vegFlags = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
        if (cap == null) {
            level.setBlock(mut.set(x, y, z), smallMushroom.defaultBlockState(), vegFlags);
            return;
        }
        int height = 4 + random.nextInt(3);
        for (int dy = 0; dy < height; dy++) {
            level.setBlock(mut.set(x, y + dy, z), Blocks.MUSHROOM_STEM.defaultBlockState(), vegFlags);
        }
        int topY = y + height;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                net.minecraft.world.level.chunk.ChunkAccess mc = deepluckyblock.util.SafeSurface.chunkFor(level, (x + dx) >> 4, (z + dz) >> 4);
                if (mc == null) continue;
                BlockState above = mc.getBlockState(mut.set(x + dx, topY, z + dz));
                if (!above.isAir()) continue;
                level.setBlock(mut, cap.defaultBlockState(), vegFlags);
            }
        }
    }

    // =========================================================================
    // HELPERS : types de blocs
    // =========================================================================

    private static final Set<Block> FALLBACK_LOG_BLOCKS = new HashSet<>();
    private static final Set<Block> FALLBACK_LEAF_BLOCKS = new HashSet<>();
    private static boolean FALLBACK_BLOCKS_READY = false;

    /** Initialise une seule fois les blocs moddes mal tagues. */
    private static void initFallbackTreeBlocks() {
        if (FALLBACK_BLOCKS_READY) return;
        for (Block block : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
            ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block);
            if (id == null) continue;
            String path = id.getPath().toLowerCase(Locale.ROOT);
            if (path.equals("log") || path.equals("wood") || path.endsWith("_log")
                    || path.endsWith("_wood") || path.endsWith("_stem") || path.endsWith("_hyphae")) {
                FALLBACK_LOG_BLOCKS.add(block);
            }
            if (path.equals("leaves") || path.equals("leaf") || path.endsWith("_leaves")
                    || path.endsWith("_leaf")) {
                FALLBACK_LEAF_BLOCKS.add(block);
            }
        }
        FALLBACK_BLOCKS_READY = true;
    }

    private static boolean isLog(BlockState s) {
        if (s.is(net.minecraft.tags.BlockTags.LOGS)) return true;
        initFallbackTreeBlocks();
        return FALLBACK_LOG_BLOCKS.contains(s.getBlock());
    }

    private static boolean isLeaf(BlockState s) {
        if (s.is(net.minecraft.tags.BlockTags.LEAVES)) return true;
        initFallbackTreeBlocks();
        return FALLBACK_LEAF_BLOCKS.contains(s.getBlock());
    }

    // Decors de surface (potentiellement volants apres le smooth) : feuilles,
    // neige, herbe, fougeres, vignes, etc.
    // FIX (rapporte en jeu : "je vois des grass qui volent parfois, des
    // petites grass et des grandes, quelques fleurs -- je parle pas de grass
    // block, mais bien de l'herbe la plante") : isDecoration() -- utilisee
    // par cleanupZone()/isFloatingFoliage() pour repartir la vegetation
    // laissee en l'air par le smooth -- listait Blocks.TALL_GRASS (l'ancien
    // nom 1.20.x du double-bloc "grande herbe") mais PAS
    // Blocks.SHORT_GRASS (le nom 1.20.3+ de la PETITE touffe d'herbe posee
    // par naturalize(), voir commentaire "grassH==0" plus haut), ni AUCUNE
    // fleur (Blocks.DANDELION, POPPY, etc., posees via flowerPool()/
    // BlockTags.FLOWERS), ni les champignons (mushroomPool()) : ces types de
    // blocs precis pouvaient donc flotter indefiniment apres un smooth qui
    // retire le support sous eux, jamais nettoyes -- exactement les 3
    // symptomes rapportes (petite herbe, grande herbe, fleurs qui flottent).
    // Detection desormais generique via les TAGS vanilla (couvre aussi les
    // ajouts de mods) plutot qu'une liste figee de blocs.
    private static boolean isDecoration(BlockState s) {
        return isLeaf(s) || s.is(Blocks.SNOW) || s.is(Blocks.GRASS_BLOCK)
            || s.is(Blocks.SHORT_GRASS) || s.is(Blocks.TALL_GRASS)
            || s.is(Blocks.FERN) || s.is(Blocks.LARGE_FERN) || s.is(Blocks.DEAD_BUSH)
            || s.is(Blocks.VINE) || s.is(Blocks.SEAGRASS) || s.is(Blocks.TALL_SEAGRASS)
            || s.is(net.minecraft.tags.BlockTags.FLOWERS)
            || s.getBlock() instanceof net.minecraft.world.level.block.MushroomBlock
            || s.getBlock() instanceof net.minecraft.world.level.block.BushBlock;
    }

    // Decors de surface a retirer AVANT le smooth. BushBlock couvre herbe, fleurs,
    // fougeres, pousses, etc. On ajoute feuilles, neige, vignes, ET les logs
    // (troncs d'arbres) sinon il reste des piliers de wood.
    /**
     * Tout ce qui doit disparaitre avant un remodelage de terrain.
     *
     * FIX (rapporte en jeu : « si il y avait des arbres tres hauts, toi tu
     * clear que jusqu'a un certain point, ce qui cause des bouts d'arbres, des
     * leaves en tout genre de voler [...] faut vraiment inclure tout : toutes
     * les leaves, tous les logs, woods etc, plantes etc, semi bloc, bloc non
     * plein etc MODDES INCLUS »).
     *
     * L'ancienne liste enumerait des blocs un par un : elle ratait les bois
     * ecorces, les champignons geants, les plantes aquatiques, les corails,
     * les nouveaux blocs 1.20+ et surtout TOUT ce qui vient d'un mod.
     *
     * On raisonne desormais par TAGS et par TYPES de bloc, ce qui couvre
     * automatiquement le contenu modde qui declare correctement ses blocs.
     */
    /** T23 : vrai pour tout decor NATUREL (plante, feuille, liane, bambou...). */
    public static boolean isVegetation(BlockState s) {
        return isSurfaceDecor(s);
    }

    private static boolean isSurfaceDecor(BlockState s) {
        if (s.isAir()) return false;
        // --- par type de classe : couvre la quasi-totalite des plantes,
        //     y compris moddees, sans avoir a les nommer ---
        var b = s.getBlock();
        if (b instanceof net.minecraft.world.level.block.BushBlock          // fleurs, pousses, cultures
         || b instanceof net.minecraft.world.level.block.DoublePlantBlock   // plantes 2 blocs
         || b instanceof net.minecraft.world.level.block.VineBlock
         || b instanceof net.minecraft.world.level.block.GrowingPlantBlock  // lianes, kelp, bambou
         || b instanceof net.minecraft.world.level.block.MushroomBlock
         || b instanceof net.minecraft.world.level.block.HugeMushroomBlock
         || b instanceof net.minecraft.world.level.block.LeavesBlock
         || b instanceof net.minecraft.world.level.block.SnowLayerBlock
         || b instanceof net.minecraft.world.level.block.BaseCoralPlantTypeBlock
         || b instanceof net.minecraft.world.level.block.BaseCoralFanBlock
         || b instanceof net.minecraft.world.level.block.SaplingBlock) return true;
        // --- par tags : bois/feuilles de tout mod correctement declare ---
        if (s.is(net.minecraft.tags.BlockTags.LOGS)
         || s.is(net.minecraft.tags.BlockTags.LEAVES)
         || s.is(net.minecraft.tags.BlockTags.SAPLINGS)
         || s.is(net.minecraft.tags.BlockTags.FLOWERS)
         || s.is(net.minecraft.tags.BlockTags.CROPS)
         || s.is(net.minecraft.tags.BlockTags.CAVE_VINES)
         || s.is(net.minecraft.tags.BlockTags.CORAL_BLOCKS)
         || s.is(net.minecraft.tags.BlockTags.CORALS)
         || s.is(net.minecraft.tags.BlockTags.WART_BLOCKS)
         || s.is(net.minecraft.tags.BlockTags.REPLACEABLE_BY_TREES)) return true;
        // --- cas nommes restants (blocs non couverts par les categories) ---
        if (isLog(s) || isLeaf(s)) return true;
        // T508 : la neige poudree est un DECOR de surface, de la meme famille que
        // Blocks.SNOW et SnowLayerBlock listes plus haut. Sans elle ici, elle etait
        // traitee comme du SOL par les passes qui cherchent le terrain sous les
        // couvertures (habillage, sweep, palettes) : le sol dessous n'etait jamais
        // ni vu ni repeint.
        return s.is(Blocks.SNOW) || s.is(Blocks.POWDER_SNOW) || s.is(Blocks.VINE)
            || s.is(Blocks.SEAGRASS) || s.is(Blocks.TALL_SEAGRASS)
            || s.is(Blocks.SUGAR_CANE) || s.is(Blocks.BAMBOO) || s.is(Blocks.CACTUS)
            || s.is(Blocks.SWEET_BERRY_BUSH) || s.is(Blocks.LILY_PAD)
            || s.is(Blocks.MUSHROOM_STEM) || s.is(Blocks.PUMPKIN) || s.is(Blocks.MELON)
            || s.is(Blocks.BEE_NEST) || s.is(Blocks.MOSS_CARPET) || s.is(Blocks.PINK_PETALS)
            || s.is(Blocks.HANGING_ROOTS) || s.is(Blocks.BIG_DRIPLEAF) || s.is(Blocks.SMALL_DRIPLEAF)
            || s.is(Blocks.SCULK_VEIN) || s.is(Blocks.GLOW_LICHEN);
    }

    private static String treeTypeOf(BlockState logState) {
        Block b = logState.getBlock();
        if (b == Blocks.OAK_LOG) return "oak";
        if (b == Blocks.BIRCH_LOG) return "birch";
        if (b == Blocks.SPRUCE_LOG) return "spruce";
        if (b == Blocks.JUNGLE_LOG) return "jungle";
        if (b == Blocks.ACACIA_LOG) return "acacia";
        if (b == Blocks.DARK_OAK_LOG) return "dark_oak";
        if (b == Blocks.MANGROVE_LOG) return "mangrove";
        if (b == Blocks.CHERRY_LOG) return "cherry";
        var key = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b);
        // Pour un arbre modde, conserver l'ID exact du tronc. Il servira a
        // retrouver automatiquement le sapling de la meme famille.
        return key != null ? key.toString() : "unknown";
    }

    // ==================================================================
    // T38 : /fixwater + /fixlava REIMPLEMENTES (eau ET lave)
    // ==================================================================
    /**
     * Rayon demande par le dev : « tu dois absolument faire un /fixwater 1000 ».
     * Les chunks NON charges dans ce rayon sont simplement ignores (on ne
     * declenche aucune generation synchrone : c'est la cause du gel de 60 s du
     * run t33b) : la portee reelle est donc le voisinage deja en memoire de la
     * structure, ce qui correspond exactement a la zone que le joueur voit.
     */
    public static final int FIXLIQ_RADIUS = 1000;
    // T91 (B12) : scale 4 -> 2. La zone de scan (et ses chunks ~16x la boite de
    // force en x4) etait le premier poste de fixLiquids (67 s mesures + ~102 s
    // d'attente de chunks epingles au run du 29/09). En x2, chaque cote couvre
    // encore 2x l'emprise + 2x l'anneau de terrain : le bandeau rase, qui est
    // SEUL a reparer, reste tres largement couvert. La propagation connectee
    // et les preuves d'enclave T77 sont inchangees.
    // T144 : x2 transformait une zone terrain de 99 chunks en 462 chunks et
    // coutait 8,6 s, alors que T125 propage deja chaque frontiere humide avec
    // deux couronnes et un rayon local de 10. Garder la zone effective + halo.
    private static final int FIXLIQ_REPAIR_SCALE = 1;

    /** Profondeur maximale exploree sous la surface d'une colonne de liquide. */
    private static final int FIXLIQ_SCAN_DEPTH = 40;

    /** Creux maximal (en blocs) comble par la propagation du niveau d'eau. */
    private static final int FIXLIQ_MAX_GAP = 12;

    /** T90 (B10) : fenetre de recherche du FOND pour l'EAU, relevee de 12 a 32
     *  blocs (la lave garde {@link #FIXLIQ_MAX_GAP}).
     *
     *  Cause racine des « trous dans les lacs tres larges » signales le 29/09
     *  (« lac +30 blocs de largeur : tu suis les bords et remplis avec un rayon,
     *  le rayon est trop court, au centre jamais rempli ! ») : le bandeau rase
     *  en travers du lac n'etait rebouche qu'a condition de trouver un fond a
     *  moins de 12 blocs sous le niveau de la nappe. Or le fond d'un lac large
     *  descend a 15-30 blocs au centre (ocean : ~18) : la colonne centrale
     *  echouait au pre-filtre {@code gateTop} et restait un trou a jamais.
     *
     *  Securite inchangee : le verdict ENCLOSED/OPEN de la preuve d'enclave
     *  (T77) reste LE garde-fou anti-inondation ; la fenetre ne fait que
     *  permettre de trouver un fond plus profond dans un bassin PROUVE clos. */
    private static final int FIXLIQ_MAX_GAP_WATER = 32;

    /** Chunks traites par tick a l'etape 1 (conversion flowing -> source). */
    private static final int FIXLIQ_CHUNKS_PER_TICK = 24;

    /** Plafonds de volume : on ne noie pas la carte si le rayon est enorme. */
    // Water is bounded spatially per job, rather than cut off at an arbitrary volume.
    private static final int FIXLIQ_MAX_LAVA_FILL = 4_000;

    /** Entrees de propagation traitees au maximum par tick (garde-fou memoire). */
    private static final int FIXLIQ_QUEUE_PER_TICK = 4_000;
    private static final int FIXLIQ_QUEUE_MAX = 400_000;

    /** T77: max columns a single enclosure proof may explore before the OPEN
     *  verdict (safety: never drown land not proven enclosed). */
    private static final int FIXLIQ_ESCAPE_MAX = 200_000;

    /** Budget de temps par tick (aucun tick ne doit depasser 40 ms ici). */
    private static final long FIXLIQ_SLICE_MS = 40;

    /** Colonne (x,z) de liquide -> Y du plus haut bloc de liquide de la colonne. */
    private static final java.util.Map<Long, Integer> LIQ_WATER = new java.util.HashMap<>();
    private static final java.util.Map<Long, Integer> LIQ_LAVA = new java.util.HashMap<>();
    /** File de propagation du niveau (cles = BlockPos.asLong(x, niveau, z)). */
    private static final java.util.ArrayDeque<Long> LIQ_QUEUE = new java.util.ArrayDeque<>();

    /** T77: liquid surface COLUMNS (column keys = BlockPos.asLong(x, 0, z)): the walls
     *  an enclosure proof never crosses. Column-level mirror of LIQ_WATER/LIQ_LAVA
     *  whose keys embed the level Y. */
    private static final java.util.Set<Long> LIQ_SURF = new java.util.HashSet<>();
    /** T77: enclosure proof verdicts, by column: level proven OPEN (land component
     *  reaching the repair region boundary = open land) or ENCLOSED (sealed basin). */
    private static final java.util.Map<Long, Integer> LIQ_OPEN = new java.util.HashMap<>();
    private static final java.util.Map<Long, Integer> LIQ_BASIN = new java.util.HashMap<>();

    private static final java.util.concurrent.atomic.AtomicInteger LIQ_SRC =
            new java.util.concurrent.atomic.AtomicInteger();   // blocs flowing -> source
    private static final java.util.concurrent.atomic.AtomicInteger LIQ_FILL =
            new java.util.concurrent.atomic.AtomicInteger();   // blocs d'eau remplis
    private static final java.util.concurrent.atomic.AtomicInteger LIQ_LAVA_FILL =
            new java.util.concurrent.atomic.AtomicInteger();   // blocs de lave remplis
    private static final java.util.concurrent.atomic.AtomicInteger LIQ_FILL_COLS =
            new java.util.concurrent.atomic.AtomicInteger();   // colonnes remplies

    /**
     * T38 -- equivalent de {@code /fixwater <rayon>} + {@code /fixlava <rayon>},
     * reimplemente en interne (aucune dependance, aucun plugin).
     *
     * <p>Deux etapes, decoupees en tranches de {@link #FIXLIQ_SLICE_MS} ms :
     * <ol>
     *   <li><b>Conversion</b> : dans tous les chunks CHARGES du rayon, tout bloc
     *       d'eau ou de lave a l'etat <i>flowing</i> est remplace par un bloc
     *       <i>source</i> stationnaire. C'est exactement le comportement decrit
     *       par la documentation WorldEdit (« replace flowing versions of lava
     *       and water with stationary ones »).</li>
     *   <li><b>Remise a niveau</b> : le niveau du plus haut bloc d'eau (et de
     *       lave) de chaque colonne est memorise, puis propage en largeur : les
     *       cuvettes vides reliees au plan d'eau sont remplies jusqu'a ce
     *       niveau (« fill any pit ... to the level of the highest source
     *       block »). C'est la reponse a « toute la nouvelle zone vide prevue a
     *       la continuite du lac ... afin de re remplir ».</li>
     * </ol>
     *
     * <p><b>T77 -- strict anti-flooding rule</b> (in-game test of 09/27:
     * 46,539 dry plain columns drowned in 34.3 s after the x4 range expansion):
     * pure WorldEdit-style propagation fills ANY dry land below the water level
     * out to the region edges -- plains, marshes, valleys. The rule is now: a
     * dry column below the nappe level is filled ONLY when a bounded escape
     * search proves its entire sub-level land component is ENCLOSED inside the
     * loaded repair area (a truly sealed basin: a dry hole left in water). A
     * component that reaches the region boundary, an unknown chunk outside the
     * near ring, or the exploration budget is OPEN = never filled. We plug dry
     * holes left inside water; we never add water, and never above the level
     * of the originating nappe.
     */
    public static void fixLiquidsPass(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        fixLiquidsPass(level, min, max, true, onDone);
    }

    /**
     * Requires all edited terrain and its cleanup border to be pinned beforehand.
     * Seed from that loaded region, then follow water into the unchanged repair halo.
     * This avoids generating unrelated dry land without shortening the repair bounds.
     */
    static void fixLiquidsPassOnDemand(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        fixLiquidsPass(level, min, max, true, onDone);
    }

    private static void fixLiquidsPass(ServerLevel level, BlockPos min, BlockPos max,
                                       boolean onDemand, Runnable onDone) {
        final String label = "fixLiquids (/fixwater + /fixlava)";
        if (!RUNNING_PASSES.add(label)) {
            deepluckyblock.util.DebugLog.structure("{} : deja en cours, doublon ignore", label);
            if (onDone != null) onDone.run();
            return;
        }
        // T138 : une photographie T103 entierement seche interdit toute
        // ecriture d'eau. Evite seulement CETTE passe liquide (et jamais les
        // passes terrain generiques : le garde T137 etait place trop haut).
        if (hasNaturalWaterRef() && NATURAL_WATER_COUNT == 0) {
            RUNNING_PASSES.remove(label);
            deepluckyblock.util.DebugLog.structure(
                    "fixLiquids T138 SAUTE : photographie vanilla seche, aucune ecriture admissible T103");
            if (onDone != null) onDone.run();
            return;
        }
        LIQ_WATER.clear(); LIQ_LAVA.clear(); LIQ_QUEUE.clear();
        LIQ_SURF.clear(); LIQ_OPEN.clear(); LIQ_BASIN.clear();
        LIQ_SRC.set(0); LIQ_FILL.set(0); LIQ_LAVA_FILL.set(0); LIQ_FILL_COLS.set(0);
        final int cx = (min.getX() + max.getX()) / 2, cz = (min.getZ() + max.getZ()) / 2;
        // Start with the former effective bounds, then expand water repair by x4.
        // Discover from loaded sources and load the connected frontier, not all dry chunks.
        int margin = Math.max(FIXLIQ_FORCE_MARGIN, terrainRing() + 16);
        int x0 = Math.max(cx - FIXLIQ_RADIUS, min.getX() - margin);
        int x1 = Math.min(cx + FIXLIQ_RADIUS, max.getX() + margin);
        int z0 = Math.max(cz - FIXLIQ_RADIUS, min.getZ() - margin);
        int z1 = Math.min(cz + FIXLIQ_RADIUS, max.getZ() + margin);
        // T77: the near force-ring (inForceRing) is computed BEFORE the x4 repair
        // expansion. Scaling it inflated the ring to the whole repair area
        // (measured CI storm: 729+ requested chunks, retry rounds beyond 40).
        int fx0 = x0 >> 4, fx1 = x1 >> 4, fz0 = z0 >> 4, fz1 = z1 >> 4;
        // Multiply each effective radius by four, including asymmetric odd-sized bounds.
        x0 = cx + (x0 - cx) * FIXLIQ_REPAIR_SCALE;
        x1 = cx + (x1 - cx) * FIXLIQ_REPAIR_SCALE;
        z0 = cz + (z0 - cz) * FIXLIQ_REPAIR_SCALE;
        z1 = cz + (z1 - cz) * FIXLIQ_REPAIR_SCALE;
        // T123 : une couronne complete d'un chunk autour de la grande zone.
        // Elle fait partie des bornes reparables et du balayage convergent.
        x0 -= 16; x1 += 16; z0 -= 16; z1 += 16;
        int sx0 = x0 >> 4, sx1 = x1 >> 4, sz0 = z0 >> 4, sz1 = z1 >> 4;
        List<int[]> chunks = new ArrayList<>();
        for (int ccx = sx0; ccx <= sx1; ccx++)
            for (int ccz = sz0; ccz <= sz1; ccz++) {
                if (onDemand && !deepluckyblock.util.SafeSurface.loaded(level, ccx, ccz)) continue; // T301-B
                chunks.add(new int[]{ccx, ccz});
                if (onDemand) deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, ccx, ccz);
            }
        if (!onDemand) deepluckyblock.util.ChunkKeeper.track(level,
                new BlockPos(x0, min.getY(), z0), new BlockPos(x1, max.getY(), z1));
        deepluckyblock.util.DebugLog.structure(
                "fixLiquids: bounded repair {}..{} / {}..{}, {} chunks, footprint excluded",
                x0, x1, z0, z1, chunks.size());
        LiquidJob job = new LiquidJob(level, cx, cz, chunks, label, onDone,
                fx0, fx1, fz0, fz1, min, max, x0, x1, z0, z1, onDemand);
        TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, job::slice);
        step("fixLiquids: effective bounds x" + FIXLIQ_REPAIR_SCALE + " X=" + x0 + ".." + x1
                + " Z=" + z0 + ".." + z1 + "; loaded seeds and connected liquid frontier");
    }

    /** T75 : nombre de tentatives de chargement des chunks voisins absents. */
    private static final int FIXLIQ_PENDING_ROUNDS = 6;

    /**
     * T75 : marge (en blocs) autour de l'emprise dans laquelle les chunks absents
     * sont REELLEMENT charges a la demande.
     *
     * <p>Test in-game du 23/09 : forcer le chargement de tout le rayon de 1000 blocs
     * (15 876 chunks) generait un monde entier d'un coup et faisait grimper des ticks
     * a 1809 ms. Les « murs d'eau » signales sont sur la FRONTIERE du terrain : trois
     * chunks de marge suffisent a les traiter, le reste du rayon reste opportuniste.
     */
    private static final int FIXLIQ_FORCE_MARGIN = 48;

    /** Etat de la passe /fixwater + /fixlava (une tranche par tick). */
    private static final class LiquidJob {
        final ServerLevel level;
        final int cx, cz;
        final BlockPos structureMin, structureMax;
        final int x0, x1, z0, z1, waterFillLimit;
        final int seedMargin;
        int capped = 0;
        final int fx0, fx1, fz0, fz1;    // T75 : anneau proche (chargement a la demande)
        final List<int[]> chunks;
        final String label;
        final Runnable onDone;
        final BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int idx = 0, phase = 0, loaded = 0, refilled = 0, dropped = 0;
        boolean repairChunksPinned;
        final boolean onDemand;
        long lastLoadReport;
        // T75 : chunks absents (demandes) / jamais chargeables (abandonnes), et
        // points de propagation dont un voisin n'etait pas encore en memoire.
        final List<int[]> pending = new ArrayList<>();
        final java.util.ArrayDeque<Long> retry = new java.util.ArrayDeque<>();
        int scanRound = 0, refillRound = 0, requested = 0, demanded = 0, unloaded = 0, stalled = 0;
        int skippedFar = 0;   // T75 : chunks hors anneau proche, non charges et non forces
        final long started = System.currentTimeMillis();
        // T77: enclosure-proof machinery (strict anti-flooding rule) -- pending
        // candidates plus the live escape-BFS state.
        final java.util.ArrayDeque<Long> verifyQueue = new java.util.ArrayDeque<>();
        final java.util.Set<Long> verifySet = new java.util.HashSet<>();
        final java.util.Set<Long> verifyLava = new java.util.HashSet<>();   // parked lava candidates
        final java.util.ArrayDeque<Long> escQueue = new java.util.ArrayDeque<>();
        final java.util.Set<Long> escSeen = new java.util.HashSet<>();
        long escOrigin; int escLvl; boolean escActive, escLava; int escExplored;
        int openRejected, proofs, fastFills;
        int naturalDrySkipped;   // T103 : colonnes séches hors nappe vanilla refusées
        // T117 : photographie AVANT ecriture des colonnes qui appartenaient a
        // la nappe vanilla mais sont maintenant vides, groupees par chunk.
        // Aucun remplissage n'a lieu pendant ce scan : le chunk N+1 ne peut
        // donc pas rater le trou parce que le chunk N vient d'etre modifie.
        final java.util.Map<Long, java.util.ArrayList<Long>> dryWaterByChunk = new java.util.HashMap<>();
        // T118 : niveaux d'eau REELLEMENT observes par chunk sur toute la zone
        // x2, independamment de T103. T117 utilisait LIQ_WATER (filtre T103) :
        // sur le log 02:41 il etait vide, donc la routine chunk-aware sortait
        // avant meme son diagnostic. Ces sources exterieures sont la reference
        // du BFS de chunks vides ; elles ne donnent jamais a elles seules le
        // droit de remplir une colonne.
        final java.util.Map<Long, Integer> observedWaterLevelByChunk = new java.util.HashMap<>();
        // T127 : colonnes d'eau de surface photographiees, y compris celles
        // hors T103. La convergence n'a besoin de visiter que ces sources :
        // une colonne sans eau ne peut, par definition, prouver eau/air.
        final java.util.Map<Long, Integer> observedSurfaceWaterColumns = new java.util.HashMap<>();
        int chunkAwareChunks, chunkAwareColumns, chunkAwareBlocks;
        boolean convergenceStarted, convergenceDone;
        int convergentRounds;


        LiquidJob(ServerLevel l, int cx, int cz, List<int[]> chunks, String label, Runnable onDone,
                  int fx0, int fx1, int fz0, int fz1, BlockPos min, BlockPos max,
                  int x0, int x1, int z0, int z1, boolean onDemand) {
            this.onDemand = onDemand;
            this.seedMargin = terrainRing() + NATURALIZE_EXTRA_RING;
            this.level = l; this.cx = cx; this.cz = cz; this.chunks = chunks; this.label = label; this.onDone = onDone;
            this.fx0 = fx0; this.fx1 = fx1; this.fz0 = fz0; this.fz1 = fz1;
            this.structureMin = min; this.structureMax = max;
            this.x0 = x0; this.x1 = x1; this.z0 = z0; this.z1 = z1;
            this.waterFillLimit = (int) Math.min(Integer.MAX_VALUE,
                    (long) (x1 - x0 + 1) * (z1 - z0 + 1) * FIXLIQ_MAX_GAP_WATER);   // T90
        }

        private boolean canRepair(int x, int z) {
            return x >= x0 && x <= x1 && z >= z0 && z <= z1
                    && !(x >= structureMin.getX() && x <= structureMax.getX()
                    && z >= structureMin.getZ() && z <= structureMax.getZ())
                    && !isProtected(x, z);
        }

        private boolean inOriginalLiquidBounds(int x, int z) {
            return x >= cx + (x0 - cx) / FIXLIQ_REPAIR_SCALE && x <= cx + (x1 - cx) / FIXLIQ_REPAIR_SCALE
                    && z >= cz + (z0 - cz) / FIXLIQ_REPAIR_SCALE && z <= cz + (z1 - cz) / FIXLIQ_REPAIR_SCALE;
        }

        /** T75 : ce chunk est-il dans l'anneau proche (donc a charger si absent) ? */
        private boolean inForceRing(int ccx, int ccz) {
            return ccx >= fx0 && ccx <= fx1 && ccz >= fz0 && ccz <= fz1;
        }

        void slice() {
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.TerrainChain.heartbeat();
            if (!repairChunksPinned || !deepluckyblock.util.ChunkKeeper.zoneComplete(level)) {
                // Real async loading can outlive the old six retry rounds. Do not scan
                // or flood-fill a partially loaded basin: retain the entire bounded zone.
                if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)) {
                    long now = System.currentTimeMillis();
                    if (now - lastLoadReport >= 5000) {
                        lastLoadReport = now;
                        deepluckyblock.util.DebugLog.structure("fixLiquids waiting for pinned repair chunks: {}",
                                deepluckyblock.util.ChunkKeeper.stats(level));
                    }
                    TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                    return;
                }
                repairChunksPinned = true;
                if (onDemand) {
                    // T303-FIX : rattraper tout chunk seed devenu pret pendant l'epinglage ChunkKeeper
                    // (ex. fixture lazyLiquidBoundary ou chunk seed un court instant en PENDING lors de l'appel)
                    java.util.Set<Long> seen = new java.util.HashSet<>();
                    for (int[] c : chunks) seen.add(((long) c[0] << 32) ^ (c[1] & 0xffffffffL));
                    int sx0 = x0 >> 4, sx1 = x1 >> 4, sz0 = z0 >> 4, sz1 = z1 >> 4;
                    for (int ccx = sx0; ccx <= sx1; ccx++) {
                        for (int ccz = sz0; ccz <= sz1; ccz++) {
                            long ck = ((long) ccx << 32) ^ (ccz & 0xffffffffL);
                            if (!seen.contains(ck) && deepluckyblock.util.SafeSurface.loaded(level, ccx, ccz)) {
                                chunks.add(new int[]{ccx, ccz});
                                deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, ccx, ccz);
                            }
                        }
                    }
                }
                deepluckyblock.util.SafeSurface.clearCache();
            }
            long t0 = System.currentTimeMillis();
            try {
                if (phase == 0) { sliceScan(t0); return; }
                sliceRefill(t0);
            } catch (Exception ex) {
                LOGGER.error("[DLB-FIXLIQ] echec de la passe fixLiquids", ex);
                finish();
            }
        }

        /** Etape 1 : flowing -> source, chunk par chunk (time-sliced). */
        private void sliceScan(long t0) {
            int n = 0;
            while (idx < chunks.size() && n < FIXLIQ_CHUNKS_PER_TICK
                    && System.currentTimeMillis() - t0 < FIXLIQ_SLICE_MS) {
                int[] c = chunks.get(idx++);
                if (!deepluckyblock.util.SafeSurface.loaded(level, c[0], c[1])) { // T301-B
                    // T77: in on-demand mode the scan seeds ONLY from already loaded
                    // chunks -- requesting the whole x4 scan list here was the chunk
                    // storm measured in CI. The near-halo frontier is still loaded by
                    // the refill traversal below, bounded to the seed margin.
                    if (onDemand) { skippedFar++; continue; }
                    // T75 : dans l'ANNEAU PROCHE, le chunk absent n'est plus ignore (c'est
                    // la que restaient les « murs d'eau » de la frontiere) : on le demande
                    // en tache de fond et on le retente. Au-dela, on ne force RIEN (un
                    // rayon de 1000 blocs ferait generer 15 876 chunks d'un coup).
                    if (!inForceRing(c[0], c[1])) { skippedFar++; continue; }
                    deepluckyblock.util.SafeSurface.request(level, c[0], c[1]);
                    if (scanRound == 0) demanded++;
                    if (scanRound < FIXLIQ_PENDING_ROUNDS) { pending.add(c); requested++; }
                    else unloaded++;
                    continue;
                }
                loaded++;
                for (int x = c[0] << 4; x < (c[0] << 4) + 16; x++)
                    for (int z = c[1] << 4; z < (c[1] << 4) + 16; z++)
                        scanColumn(x, z);
                n++;
            }
            if (idx < chunks.size()) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                return;
            }
            if (!pending.isEmpty()) {
                // T75 : deuxieme passage sur les chunks demandes -- delai croissant pour
                // laisser la generation se faire (un chunk neuf n'arrive pas en 1 tick).
                scanRound++;
                deepluckyblock.util.DebugLog.structure(
                        "fixLiquids 1/2 : {} chunk(s) voisins absents demandes (tour {}/{}) -- nouveau passage dans {} ticks (T75)",
                        pending.size(), scanRound, FIXLIQ_PENDING_ROUNDS, 2 + scanRound * 4);
                chunks.addAll(new ArrayList<>(pending));
                pending.clear();
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 2 + scanRound * 4, this::slice);
                return;
            }
            // Tous les chunks ont maintenant ete photographies. T125 : la
            // convergence est une machine tranchee ; elle ne doit plus bloquer
            // le thread serveur 72 secondes dans un seul tick.
            if (!convergenceStarted) {
                convergenceStarted = true;
                applyChunkAwareWater(); // coeur + deux couronnes figees
                new WaterConvergenceJob(() -> {
                    convergenceDone = true;
                    TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                }).slice();
                return;
            }
            if (!convergenceDone) return;
            deepluckyblock.util.DebugLog.structure(
                    "fixLiquids 1/2 : {} chunks charges ({} voisins charges a la demande, {} jamais chargeables) -- "
                            + "{} bloc(s) flowing -> SOURCE, {} colonne(s) d'eau et {} colonne(s) de lave memorisees ({} ms)",
                    loaded, demanded, unloaded + skippedFar,
                    LIQ_SRC.get(),
                    LIQ_WATER.size(), LIQ_LAVA.size(), System.currentTimeMillis() - started);
            phase = 1; idx = 0;
            seedRefill();
            TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
        }

        /** Une colonne : conversion + memorisation du niveau haut du liquide. */
        private void scanColumn(int x, int z) {
            if (!canRepair(x, z)) return;
            // SafeSurface returns the first free Y, not the top occupied Y.
            int surface = Math.min(level.getMaxBuildHeight(),
                    deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING, x, z));
            BlockState top = level.getBlockState(mut.set(x, surface - 1, z));
            var topFluid = top.getFluidState();
            // T146 : une stair/slab waterlogged expose un FluidState WATER mais
            // n'est PAS une cellule de lac. Elle ne doit jamais devenir graine ni
            // imposer une continuite. Seuls les blocs liquides libres comptent.
            boolean waterTop = top.is(Blocks.WATER) && topFluid.is(net.minecraft.tags.FluidTags.WATER);
            boolean lavaTop = top.is(Blocks.LAVA) && topFluid.is(net.minecraft.tags.FluidTags.LAVA);
            // T118 : photographier d'abord les SOURCES REELLES de toute la
            // boite x2, y compris hors photographie T103. Aucun bloc n'est pose.
            if (waterTop) {
                long ck = ((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL);
                observedWaterLevelByChunk.merge(ck, surface - 1, Math::max);
                // T128 : indexer seulement les eaux ayant deja de l'air
                // lateral. Une eau interieure ne peut pas devenir frontiere :
                // toutes les passes suivantes ajoutent de l'eau, jamais l'inverse.
                int lvl = surface - 1;
                boolean boundary = false;
                for (int d = 0; d < 4 && !boundary; d++) {
                    int ax = x + (d == 0 ? 1 : d == 1 ? -1 : 0);
                    int az = z + (d == 2 ? 1 : d == 3 ? -1 : 0);
                    if (ax < x0 || ax > x1 || az < z0 || az > z1) continue;
                    if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, ax, az)) continue;
                    boundary = level.getBlockState(mut.set(ax, lvl, az)).isAir();
                }
                if (boundary) observedSurfaceWaterColumns.put(BlockPos.asLong(x, 0, z), lvl);
            }
            // T103 continue de filtrer l'ancien moteur colonne-par-colonne.
            if (!naturalWaterAt(x, z)) return;
            // T117 : colonne de la nappe de reference devenue seche. On ne la
            // repare PAS ici : on la photographie par chunk, avant la moindre
            // ecriture chunk-aware. Les terres naturellement seches n'arrivent
            // jamais ici grace au naturalWaterAt juste au-dessus.
            if (!waterTop && !lavaTop) {
                long ck = ((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL);
                dryWaterByChunk.computeIfAbsent(ck, k -> new java.util.ArrayList<>())
                        .add(BlockPos.asLong(x, 0, z));
                return;
            }
            if (lavaTop && !inOriginalLiquidBounds(x, z)) return;
            int depth = Math.min(FIXLIQ_SCAN_DEPTH, surface - level.getMinBuildHeight());
            int hiWater = Integer.MIN_VALUE, hiLava = Integer.MIN_VALUE;
            for (int k = 0; k < depth; k++) {
                int y = surface - 1 - k;
                BlockState s = level.getBlockState(mut.set(x, y, z));
                var fs = s.getFluidState();
                if (s.is(Blocks.WATER) && fs.is(net.minecraft.tags.FluidTags.WATER)) {
                    if (hiWater == Integer.MIN_VALUE) hiWater = y;
                    if (!fs.isSource()) {
                        level.setBlock(mut, Blocks.WATER.defaultBlockState(), FAST_FLAG);
                        LIQ_SRC.incrementAndGet();
                    }
                } else if (s.is(Blocks.LAVA) && fs.is(net.minecraft.tags.FluidTags.LAVA)) {
                    if (hiLava == Integer.MIN_VALUE) hiLava = y;
                    if (!fs.isSource()) {
                        level.setBlock(mut, Blocks.LAVA.defaultBlockState(), FAST_FLAG);
                        LIQ_SRC.incrementAndGet();
                    }
                } else if (!s.isAir()) {
                    break;   // sol atteint : le reste de la colonne n'est plus du liquide
                }
            }
            if (hiWater != Integer.MIN_VALUE) {
                LIQ_WATER.put(BlockPos.asLong(x, hiWater, z), hiWater);
                LIQ_SURF.add(BlockPos.asLong(x, 0, z));
            }
            if (hiLava != Integer.MIN_VALUE) {
                LIQ_LAVA.put(BlockPos.asLong(x, hiLava, z), hiLava);
                LIQ_SURF.add(BlockPos.asLong(x, 0, z));
            }
        }

        /**
         * T117 -- REPARATION CHUNK-AWARE, jamais par petits rayons 3x3.
         *
         * La phase de scan a photographie simultanement TOUS les chunks avant
         * toute ecriture. Pour chaque chunk contenant une zone de nappe devenue
         * vide, on cherche le niveau d'eau d'un chunk voisin dans une fenetre
         * 5x5 chunks (donc largement >= 10x10 blocs), puis on remplit ENSEMBLE
         * toutes les colonnes de nappe manquantes de ce chunk. Le chunk suivant
         * utilise toujours la photographie initiale : le premier remplissage ne
         * peut jamais masquer sa propre absence -- exigence « chunkaware ».
         */
        private void applyChunkAwareWater() {
            // T118 : ne depend PLUS de LIQ_WATER/T103. Les sources sont toutes
            // les nappes reellement observees dans la boite x2.
            if (observedWaterLevelByChunk.isEmpty()) {
                deepluckyblock.util.DebugLog.structure(
                        "fixLiquids CHUNK-AWARE T118 : 0 chunk source d'eau observe -- aucun fill possible");
                return;
            }
            final int MIN_ZONE_COLUMNS = 100; // minimum reel >= 10x10 demande
            java.util.ArrayDeque<long[]> frontier = new java.util.ArrayDeque<>();
            java.util.Set<Long> classified = new java.util.HashSet<>();
            java.util.Map<Long, java.util.ArrayList<Long>> plans = new java.util.LinkedHashMap<>();
            java.util.Map<Long, Integer> planLevels = new java.util.HashMap<>();
            for (var e : observedWaterLevelByChunk.entrySet()) {
                frontier.add(new long[]{e.getKey(), e.getValue()});
                classified.add(e.getKey());
            }
            // PHOTOGRAPHIE/BFS COMPLET avant la premiere ecriture. Un chunk
            // qualifie propage la recherche au suivant, mais pas via de l'eau
            // nouvellement posee : uniquement via ce plan fige en memoire.
            final int[] dx8 = {1,-1,0,0,1,1,-1,-1};
            final int[] dz8 = {0,0,1,-1,1,-1,1,-1};
            while (!frontier.isEmpty()) {
                long[] from = frontier.poll();
                int ccx = (int) (from[0] >> 32), ccz = (int) from[0], lvl = (int) from[1];
                for (int d = 0; d < 8; d++) {
                    int ncx = ccx + dx8[d], ncz = ccz + dz8[d];
                    long nk = ((long) ncx << 32) ^ (ncz & 0xffffffffL);
                    if (!classified.add(nk)) continue;
                    if (!deepluckyblock.util.SafeSurface.loaded(level, ncx, ncz)) continue; // T301-B
                    java.util.ArrayList<Long> empty = snapshotEmptyChunkAtLevel(ncx, ncz, lvl);
                    if (empty.size() < MIN_ZONE_COLUMNS) continue; // jamais de petit patch
                    plans.put(nk, empty);
                    planLevels.put(nk, lvl);
                    frontier.add(new long[]{nk, lvl}); // cascade chunk-aware figee
                }
            }
            // T121 : correction explicite, chaque extension a un rayon de 10
            // blocs et une deuxieme passe suit la premiere. Les deux couronnes sont
            // photographiees AVANT toute ecriture : la passe 2 ne prend donc
            // jamais l'eau posee par la passe 1 pour une preuve naturelle.
            java.util.Map<Long, Integer> pass1Levels = new java.util.HashMap<>();
            java.util.Map<Long, java.util.ArrayList<Long>> pass1 =
                    expandWaterPlans(plans, planLevels, 10, pass1Levels);
            java.util.Map<Long, Integer> pass2Levels = new java.util.HashMap<>();
            java.util.Map<Long, java.util.ArrayList<Long>> pass2 =
                    expandWaterPlans(pass1, pass1Levels, 10, pass2Levels);

            // ECRITURE seulement apres classification de TOUS les chunks et
            // des DEUX couronnes. Ordre explicite : coeur, rayon 10, puis rayon 10.
            applyWaterPlans(plans, planLevels);
            applyWaterPlans(pass1, pass1Levels);
            applyWaterPlans(pass2, pass2Levels);
            deepluckyblock.util.DebugLog.structure(
                    "fixLiquids CHUNK-AWARE T125 initial : {} chunk(s) source observes ; {} zone(s) >=10x10 ; coeur + 2 couronnes rayon 10 appliques ; demarrage de la grille 3x3 TRANCHEE sans freeze ; {} chunk-passe(s), {} colonne(s), {} bloc(s)",
                    observedWaterLevelByChunk.size(), plans.size(),
                    chunkAwareChunks, chunkAwareColumns, chunkAwareBlocks);
        }

        /**
         * T123 : grille glissante de fenetres 3x3 chunks, gauche->droite puis
         * droite->gauche a la ligne suivante. Chaque chunk central est lu avec
         * son voisinage de 1 chunk ; les fenetres se recouvrent donc bien.
         * Un tour photographie TOUT avant d'ecrire. S'il ecrit, on repart du
         * premier chunk. Le seul verdict de fin est zero air de bassin adjacent.
         */
        /** T125 : meme convergence T123/T124, mais photographie et ecriture
         * reprises sur plusieurs ticks du thread serveur. Aucun monde n'est lu
         * hors thread et aucune ecriture ne commence avant la photo complete. */
        private final class WaterConvergenceJob {
            final Runnable done;
            final int cminX = x0 >> 4, cmaxX = x1 >> 4;
            final int chunksPerRow = cmaxX - cminX + 1;
            final java.util.Map<Long, Boolean> basinCache = new java.util.HashMap<>();
            java.util.Map<Long, Integer> candidates;
            java.util.Set<Long> tested;
            java.util.Map<Long, Integer> waterLevels;
            java.util.ArrayList<Long> waters;
            // T128 : apres le premier tour exhaustif, une pose d'eau ne peut
            // creer une nouvelle frontiere que sur une colonne remplie. Les
            // eaux interieures sans air adjacent ne peuvent jamais devenir une
            // frontiere puisque l'algorithme ajoute de l'eau sans en retirer.
            final java.util.Map<Long, Integer> frontierWaters = new java.util.HashMap<>();
            java.util.ArrayList<java.util.Map.Entry<Long, Integer>> writes;
            int round, waterIndex, direction;
            int expandX = 99, expandZ, triggerX, triggerZ, triggerLevel;
            int writeIndex, beforeCols, beforeBlocks;
            final java.util.Set<Long> touchedChunks = new java.util.HashSet<>();
            boolean writing;

            WaterConvergenceJob(Runnable done) { this.done = done; startRound(); }

            void startRound() {
                round++;
                candidates = new java.util.LinkedHashMap<>();
                tested = new java.util.HashSet<>();
                // T127 : parcourir 250 000 colonnes vides trois fois coutait
                // 40 secondes et des ticks de 5 s. Seules les colonnes contenant
                // reellement de l'eau peuvent avoir de l'air adjacent. Union de
                // la photographie initiale et des remplissages des tours precedents.
                // T128 : le premier tour photographie toutes les eaux. Aux
                // reprises a zero, on repart bien du debut de la liste utile :
                // anciennes frontieres + colonnes ajoutees. On ne reconstruit
                // et ne retrie plus les ~96 000 eaux interieures immuables.
                waterLevels = new java.util.HashMap<>(round == 1
                        ? observedSurfaceWaterColumns : frontierWaters);
                for (var e : LIQ_WATER.entrySet())
                    waterLevels.merge(BlockPos.asLong(BlockPos.getX(e.getKey()), 0, BlockPos.getZ(e.getKey())),
                            e.getValue(), Math::max);
                waters = new java.util.ArrayList<>(waterLevels.keySet());
                waters.sort((a, b) -> {
                    int ax = BlockPos.getX(a), az = BlockPos.getZ(a);
                    int bx = BlockPos.getX(b), bz = BlockPos.getZ(b);
                    int ar = (az >> 4) - (z0 >> 4), br = (bz >> 4) - (z0 >> 4);
                    if (ar != br) return Integer.compare(ar, br);
                    int ac = ((ar & 1) == 0) ? (ax >> 4) : -(ax >> 4);
                    int bc = ((br & 1) == 0) ? (bx >> 4) : -(bx >> 4);
                    if (ac != bc) return Integer.compare(ac, bc);
                    if (ax != bx) return Integer.compare(ax, bx);
                    return Integer.compare(az, bz);
                });
                waterIndex = direction = 0;
                expandX = 99;
                writing = false;
            }

            void later() {
                deepluckyblock.util.TerrainChain.heartbeat();
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
            }

            void slice() {
                deepluckyblock.util.TerrainChain.heartbeat();
                deepluckyblock.util.ChunkKeeper.keep(level);
                if (!deepluckyblock.util.ChunkKeeper.zoneComplete(level)) { later(); return; }
                long deadline = System.nanoTime() + 8_000_000L;
                final int[] ddx = {1, -1, 0, 0};
                final int[] ddz = {0, 0, 1, -1};

                if (!writing) {
                    while (waterIndex < waters.size()) {
                        long wp = waters.get(waterIndex);
                        int x = BlockPos.getX(wp), z = BlockPos.getZ(wp);
                        Integer knownLevel = waterLevels.get(wp);
                        int lvl = knownLevel == null
                                ? deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING, x, z) - 1
                                : knownLevel;
                        if (x < x0 || x > x1 || z < z0 || z > z1
                                || lvl < level.getMinBuildHeight()
                                || !level.getBlockState(mut.set(x, lvl, z)).getFluidState()
                                        .is(net.minecraft.tags.FluidTags.WATER)) {
                            waterIndex++; direction = 0; continue;
                        }
                        while (direction < 4) {
                            if (expandX == 99) {
                                int ax = x + ddx[direction], az = z + ddz[direction];
                                if (ax < x0 || ax > x1 || az < z0 || az > z1
                                        || !holeAt(ax, lvl, az)
                                        || !basinCached(ax, az, lvl, basinCache)) {
                                    direction++; continue;
                                }
                                // Cette eau est une vraie frontiere reparable ;
                                // elle seule merite d'etre revue aux tours suivants.
                                frontierWaters.put(wp, lvl);
                                triggerX = ax; triggerZ = az; triggerLevel = lvl;
                                expandX = expandZ = -10;
                            }
                            while (expandX <= 10) {
                                while (expandZ <= 10) {
                                    int nx = triggerX + expandX, nz = triggerZ + expandZ++;
                                    if (nx >= x0 && nx <= x1 && nz >= z0 && nz <= z1) {
                                        long key = BlockPos.asLong(nx, triggerLevel, nz);
                                        if (tested.add(key)) {
                                            long col = BlockPos.asLong(nx, 0, nz);
                                            if (!candidates.containsKey(col)
                                                    && holeAt(nx, triggerLevel, nz)
                                                    && basinCached(nx, nz, triggerLevel, basinCache))
                                                candidates.put(col, triggerLevel);
                                        }
                                    }
                                    if (System.nanoTime() >= deadline) { later(); return; }
                                }
                                expandX++; expandZ = -10;
                            }
                            expandX = 99; direction++;
                        }
                        waterIndex++; direction = 0;
                        if (System.nanoTime() >= deadline) { later(); return; }
                    }
                    if (candidates.isEmpty()) {
                        convergentRounds = round;
                        deepluckyblock.util.DebugLog.structure(
                                "fixLiquids grille 3x3 T127 tour {} : PLUS AUCUN air de bassin adjacent a l'eau ({} sources utiles, vides non rescannes)", round, waters.size());
                        done.run(); return;
                    }
                    writes = new java.util.ArrayList<>(candidates.entrySet());
                    writeIndex = 0; beforeCols = LIQ_FILL_COLS.get(); beforeBlocks = LIQ_FILL.get();
                    touchedChunks.clear(); writing = true;
                }

                while (writeIndex < writes.size()) {
                    var e = writes.get(writeIndex++);
                    int x = BlockPos.getX(e.getKey()), z = BlockPos.getZ(e.getKey());
                    int old = LIQ_FILL_COLS.get();
                    tryFillColumn(x, z, e.getValue(), false);
                    if (LIQ_FILL_COLS.get() > old)
                        touchedChunks.add(((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL));
                    if (System.nanoTime() >= deadline) { later(); return; }
                }
                int dc = LIQ_FILL_COLS.get() - beforeCols;
                if (dc <= 0) {
                    convergentRounds = round;
                    deepluckyblock.util.DebugLog.structure(
                            "fixLiquids grille 3x3 T127 tour {} : {} candidat(s), 0 colonne modifiable -- stable", round, candidates.size());
                    done.run(); return;
                }
                int db = LIQ_FILL.get() - beforeBlocks;
                chunkAwareChunks += touchedChunks.size(); chunkAwareColumns += dc; chunkAwareBlocks += db;
                deepluckyblock.util.DebugLog.structure(
                        "fixLiquids grille 3x3 T127 tour {} : {} colonne(s) / {} bloc(s) ; REPRISE A ZERO", round, dc, db);
                deepluckyblock.util.SafeSurface.clearCache();
                startRound(); later();
            }
        }

        /**
         * T299 (banc dlbverify 27/10, repro deterministe : « Unfilled basin at
         * 35,242,-43 », poche de 9 colonnes x 5 blocs laissee en eau COURANTE
         * sur le bord du bassin de la fixture CI) : la grille T127 ne testait
         * que l'AIR comme trou reparable ; une cellule d'eau non-source
         * (residu d'ecoulement) n'etait jamais frontiere ni candidate et ne
         * pouvait plus etre reprise en source. Une cellule liquide non-source
         * d'un bassin est un trou comme une case air — tryFillColumn la reprend
         * en source, avec toutes les regles (fond naturel proche, colonne
         * libre, plafonds de volume, T103/T77) inchangees.
         */
        private boolean holeAt(int x, int y, int z) {
            BlockState s = level.getBlockState(mut.set(x, y, z));
            if (s.isAir()) return true;
            var fs = s.getFluidState();
            return fs.is(net.minecraft.tags.FluidTags.WATER) && !fs.isSource();
        }

        private boolean basinCached(int x, int z, int lvl, java.util.Map<Long, Boolean> cache) {
            long key = BlockPos.asLong(x, lvl, z);
            Boolean known = cache.get(key);
            if (known != null) return known;
            boolean result = emptyBasinColumnAtLevel(x, z, lvl);
            cache.put(key, result);
            return result;
        }

        /**
         * Photographie une couronne horizontale autour d'un plan deja qualifie.
         * La distance est un rayon en BLOCS (10 pour T121), pas un petit
         * remplissage autonome : sans zone chunk >=10x10 en entree, rien ne part.
         */
        private java.util.Map<Long, java.util.ArrayList<Long>> expandWaterPlans(
                java.util.Map<Long, java.util.ArrayList<Long>> source,
                java.util.Map<Long, Integer> sourceLevels, int width,
                java.util.Map<Long, Integer> outLevels) {
            java.util.Map<Long, java.util.ArrayList<Long>> out = new java.util.LinkedHashMap<>();
            java.util.Set<Long> sourceColumns = new java.util.HashSet<>();
            java.util.Set<Long> accepted = new java.util.HashSet<>();
            java.util.Set<Long> tested = new java.util.HashSet<>();
            java.util.Map<Long, Boolean> basinCache = new java.util.HashMap<>();
            for (var e : source.entrySet()) sourceColumns.addAll(e.getValue());
            for (var e : source.entrySet()) {
                Integer lvlObj = sourceLevels.get(e.getKey());
                if (lvlObj == null) continue;
                int lvl = lvlObj;
                for (long p : e.getValue()) {
                    int px = BlockPos.getX(p), pz = BlockPos.getZ(p);
                    for (int dx = -width; dx <= width; dx++)
                        for (int dz = -width; dz <= width; dz++) {
                            if (Math.max(Math.abs(dx), Math.abs(dz)) > width) continue;
                            int x = px + dx, z = pz + dz;
                            long col = BlockPos.asLong(x, 0, z);
                            long testKey = BlockPos.asLong(x, lvl, z);
                            if (sourceColumns.contains(col) || accepted.contains(col) || !tested.add(testKey)) continue;
                            if (!basinCached(x, z, lvl, basinCache)) continue;
                            accepted.add(col);
                            long ck = ((long) (x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL);
                            out.computeIfAbsent(ck, k -> new java.util.ArrayList<>()).add(col);
                            outLevels.putIfAbsent(ck, lvl);
                        }
                }
            }
            return out;
        }

        private void applyWaterPlans(java.util.Map<Long, java.util.ArrayList<Long>> plans,
                                     java.util.Map<Long, Integer> levels) {
            for (var e : plans.entrySet()) {
                Integer lvlObj = levels.get(e.getKey());
                if (lvlObj == null) continue;
                int beforeCols = LIQ_FILL_COLS.get(), beforeBlocks = LIQ_FILL.get();
                for (long p : e.getValue())
                    tryFillColumn(BlockPos.getX(p), BlockPos.getZ(p), lvlObj, false);
                int dc = LIQ_FILL_COLS.get() - beforeCols;
                if (dc > 0) {
                    chunkAwareChunks++;
                    chunkAwareColumns += dc;
                    chunkAwareBlocks += LIQ_FILL.get() - beforeBlocks;
                }
            }
        }

        private boolean emptyBasinColumnAtLevel(int x, int z, int lvl) {
            if (!canRepair(x, z) || isProtected(x, z)) return false;
            BlockState at = level.getBlockState(mut.set(x, lvl, z));
            if (!at.isAir() && !at.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) return false;
            int floor = topSolidAt(x, z, lvl, lvl - FIXLIQ_MAX_GAP_WATER, false);
            if (floor == Integer.MIN_VALUE || floor >= lvl) return false;
            BlockState fs = level.getBlockState(mut.set(x, floor, z));
            if (isSurfaceDecor(fs) || !fs.blocksMotion()) return false;
            for (int y = floor + 1; y <= lvl; y++) {
                BlockState s = level.getBlockState(mut.set(x, y, z));
                if (!s.isAir() && !s.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) return false;
            }
            return true;
        }

        /** Photographie les colonnes de bassin vides d'un chunk au Y voisin. */
        private java.util.ArrayList<Long> snapshotEmptyChunkAtLevel(int ccx, int ccz, int lvl) {
            java.util.ArrayList<Long> out = new java.util.ArrayList<>();
            int bx = ccx << 4, bz = ccz << 4;
            for (int x = bx; x < bx + 16; x++) for (int z = bz; z < bz + 16; z++) {
                if (!canRepair(x, z) || isProtected(x, z)) continue;
                BlockState at = level.getBlockState(mut.set(x, lvl, z));
                if (!at.isAir() && !at.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) continue;
                int floor = topSolidAt(x, z, lvl, lvl - FIXLIQ_MAX_GAP_WATER, false);
                if (floor == Integer.MIN_VALUE || floor >= lvl) continue;
                BlockState fs = level.getBlockState(mut.set(x, floor, z));
                if (isSurfaceDecor(fs) || !fs.blocksMotion()) continue;
                boolean free = true;
                for (int y = floor + 1; y <= lvl && free; y++) {
                    BlockState s = level.getBlockState(mut.set(x, y, z));
                    free = s.isAir() || s.getFluidState().is(net.minecraft.tags.FluidTags.WATER);
                }
                if (free) out.add(BlockPos.asLong(x, 0, z));
            }
            return out;
        }

        private void seedRefill() {
            LIQ_QUEUE.clear();
            LIQ_QUEUE.addAll(LIQ_WATER.keySet());
            LIQ_QUEUE.addAll(LIQ_LAVA.keySet());
            deepluckyblock.util.DebugLog.structure(
                    "fixLiquids 2/2 : propagation du niveau d'eau/lave sur {} colonnes de depart", LIQ_QUEUE.size());
        }

        /** Etape 2 : propagation du niveau (BFS 4 directions, budget par tick). */
        private void sliceRefill(long t0) {
            int n = 0;
            while (!LIQ_QUEUE.isEmpty() && n < FIXLIQ_QUEUE_PER_TICK
                    && System.currentTimeMillis() - t0 < FIXLIQ_SLICE_MS) {
                long packed = LIQ_QUEUE.poll();
                int x = BlockPos.getX(packed), lvl = BlockPos.getY(packed), z = BlockPos.getZ(packed);
                boolean lava = LIQ_LAVA.containsKey(packed);
                refilled++; n++;
                if (LIQ_WATER.size() + LIQ_LAVA.size() > FIXLIQ_QUEUE_MAX) { dropped++; continue; }
                for (int d = 0; d < 4; d++) {
                    int nx = x + (d == 0 ? 1 : d == 1 ? -1 : 0);
                    int nz = z + (d == 2 ? 1 : d == 3 ? -1 : 0);
                    long nk = BlockPos.asLong(nx, lvl, nz);
                    if (LIQ_WATER.containsKey(nk) || LIQ_LAVA.containsKey(nk)) continue;
                    if (!canRepair(nx, nz) || (lava && !inOriginalLiquidBounds(nx, nz))) continue;
                    if (!deepluckyblock.util.SafeSurface.loaded(level, nx >> 4, nz >> 4)) { // T301-B
                        // T75 : le voisin n'est pas en memoire. Dans l'anneau proche on le
                        // demande et on RETENTE ce point (avant, la propagation s'arretait net
                        // a la frontiere des chunks charges : c'est le « mur d'eau ») ; plus
                        // loin on ne force rien.
                        if (onDemand) {
                            // T77: on-demand frontier loads stay inside the near halo of the
                            // footprint (seedMargin); even a liquid-connected cold chunk beyond
                            // it is never requested (fixture: the intact padding source one
                            // column past its chunk must NOT seed an unrelated frontier).
                            if (nx < structureMin.getX() - seedMargin || nx > structureMax.getX() + seedMargin
                                    || nz < structureMin.getZ() - seedMargin || nz > structureMax.getZ() + seedMargin) continue;
                            // Keep the frontier sparse: no rectangular dry halo expansion.
                            // The next slice waits until these chunks are loaded AND pinned.
                            if (deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, nx >> 4, nz >> 4)) requested++;
                            // T77: same bounded-round discipline as the request() branch.
                            // An unbounded onDemand retry could never conclude on a cold
                            // frontier (measured: rounds beyond 40, job never ended).
                            if (refillRound < FIXLIQ_PENDING_ROUNDS) retry.add(packed); else stalled++;
                        } else {
                            if (!inForceRing(nx >> 4, nz >> 4)) continue;
                            deepluckyblock.util.SafeSurface.request(level, nx >> 4, nz >> 4);
                            if (refillRound < FIXLIQ_PENDING_ROUNDS) retry.add(packed); else stalled++;
                        }
                        continue;
                    }
                    // Traverse an already full source column too. Otherwise the BFS
                    // stops on untouched water and never reaches a dry hole beyond it.
                    BlockState atLevel = level.getBlockState(mut.set(nx, lvl, nz));
                    if (atLevel.is(lava ? Blocks.LAVA : Blocks.WATER) && atLevel.getFluidState().isSource()) {
                        if (onDemand) deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, nx >> 4, nz >> 4);
                        if (lava) LIQ_LAVA.put(nk, lvl); else LIQ_WATER.put(nk, lvl);
                        LIQ_SURF.add(BlockPos.asLong(nx, 0, nz));
                        LIQ_QUEUE.add(nk);
                        continue;
                    }
                    if (onDemand) deepluckyblock.util.ChunkKeeper.trackAdditionalChunk(level, nx >> 4, nz >> 4);
                    // T77: STRICT RULE -- never fill a dry column that does not belong to
                    // a pre-existing connected nappe, and never above the nappe's own
                    // level. The verdict comes from a bounded escape BFS (drainVerify):
                    // ENCLOSED -> fill right away, OPEN -> permanent reject at this level,
                    // unproven -> park the candidate until its proof concludes.
                    // T94 (consigne terrain 29/09 : « continuer seulement l'eau en
                    // fixant, SANS modifier le y de celle-ci » -- prendre le y de
                    // l'eau coupee par le vide comme reference de profondeur) : si
                    // la colonne seche candidate touche DEJA une source d'eau
                    // voisine, on la remet AU NIVEAU REEL de cette eau (jamais au-
                    // dessus du niveau parent ni au-dela du plus bas voisin) SANS
                    // payer la preuve d'enclave. Mesure dragon/everest : 73 770 et
                    // 93 911 preuves = 199 s et 170 s de serveur. Le passage rapide
                    // couvre les murs et fonds de lac coupes (le cas massif), tout
                    // en restant gate par toutes les regles de tryFillColumn (fond
                    // naturel proche, colonne libre, plafonds de volume). Toute
                    // colonne SANS source voisine garde le chemin de preuve strict
                    // (anti-inondation T77 inchange), de meme que la lave.
                    // T103 (consigne dev 30/09 : « reprendre la meme base que
                    // vanilla et l'expender », interdiction du « lac artificiel »
                    // vu en jeu) : une colonne SECHE n'est remplie QUE si elle
                    // appartenait a la nappe vanilla memorisee par les smooths.
                    // Ni le passage rapide T94 ni la preuve d'enclave T77 ne
                    // peuvent desormais etendre l'eau sur de la terre naturelle --
                    // la propagation s'arrete pile sur le rivage vanilla.
                    if (!lava && !naturalWaterAt(nx, nz)) { naturalDrySkipped++; continue; }
                    // T117 : INTERDICTION des petits remplissages voisins
                    // colonne-par-colonne (rendu « radius 3x3 » constate). Toute
                    // eau manquante de la nappe T103 a deja ete photographiee et
                    // traitee EN BLOC par applyChunkAwareWater(). La propagation
                    // historique reste uniquement pour la lave.
                    if (!lava) continue;
                    int fastLvl = Integer.MIN_VALUE;
                    if (fastLvl != Integer.MIN_VALUE) {
                        fastFills++;
                        tryFillColumn(nx, nz, fastLvl, false);
                        continue;
                    }
                    long colKey = BlockPos.asLong(nx, 0, nz);
                    Integer openAt = LIQ_OPEN.get(colKey);
                    if (openAt != null && openAt == lvl) { openRejected++; continue; }
                    Integer basinAt = LIQ_BASIN.get(colKey);
                    if (basinAt == null || basinAt != lvl) {
                        // Cheap exact pre-filter so hopeless candidates never start a proof.
                        // T90 (B10) : fond cherche jusqu'a 32 blocs pour l'eau (lacs larges).
                        int gateTop = topSolidAt(nx, nz, lvl,
                                lvl - (lava ? FIXLIQ_MAX_GAP : FIXLIQ_MAX_GAP_WATER), lava);
                        if (gateTop == Integer.MIN_VALUE || gateTop >= lvl) continue;
                        // Park the DRY CANDIDATE (nk), never the polled water column:
                        // the proof must start on land, and the parent liquid type
                        // rides along in verifyLava (water/lava stay separate).
                        if (verifySet.add(nk)) {
                            verifyQueue.add(nk);
                            if (lava) verifyLava.add(nk);
                        }
                        continue;
                    }
                    tryFillColumn(nx, nz, lvl, lava);
                }
            }
            if (!LIQ_QUEUE.isEmpty()) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                return;
            }
            if (!verifyQueue.isEmpty() || escActive) {
                // T77: unproven dry candidates remain; conclude their enclosure
                // proofs (fills re-feed LIQ_QUEUE and are processed next tick).
                drainVerify(t0);
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, this::slice);
                return;
            }
            if (!retry.isEmpty()) {
                // T75 : tour supplementaire sur les points dont le voisin etait absent.
                refillRound++;
                deepluckyblock.util.DebugLog.structure(
                        "fixLiquids 2/2 : {} point(s) en attente d'un chunk voisin (tour {}/{}) -- nouveau passage dans {} ticks (T75)",
                        retry.size(), refillRound, FIXLIQ_PENDING_ROUNDS, 2 + refillRound * 4);
                LIQ_QUEUE.addAll(retry);
                retry.clear();
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 2 + refillRound * 4, this::slice);
                return;
            }
            finish();
        }

        /**
         * T77: fills ONE proven-enclosed column up to the nappe level (never above).
         * The body is word for word the former inline fill block: every exact
         * condition (nearby floor, natural solid floor, free pocket, volume caps)
         * is re-checked at fill time, so a stale candidate can never overfill.
         */
        private void tryFillColumn(int nx, int nz, int lvl, boolean lava) {
            long nk = BlockPos.asLong(nx, lvl, nz);
            if (LIQ_WATER.containsKey(nk) || LIQ_LAVA.containsKey(nk)) return;   // deja plein
            // T90 (B10) : meme fenetre de fond elargie pour l'eau (32 blocs).
            int top = topSolidAt(nx, nz, lvl, lvl - (lava ? FIXLIQ_MAX_GAP : FIXLIQ_MAX_GAP_WATER), lava);
            if (top == Integer.MIN_VALUE || top >= lvl) return;    // pas de fond proche / deja plein
            int need = 0;
            int cap = lava ? FIXLIQ_MAX_LAVA_FILL : waterFillLimit;
            BlockState floor = level.getBlockState(mut.set(nx, top, nz));
            if (isSurfaceDecor(floor) || !floor.blocksMotion()) return;   // fond naturel solide uniquement
            boolean free = true;
            for (int y = top + 1; y <= lvl && free; y++) {
                BlockState cur = level.getBlockState(mut.set(nx, y, nz));
                if (cur.isAir()) { need++; continue; }
                if (cur.is(lava ? Blocks.LAVA : Blocks.WATER)) {
                    if (!cur.getFluidState().isSource()) need++;
                    continue;
                }
                free = false;                                            // bloc plein dans la colonne -> creux non vide
            }
            if (!free || need == 0) return;
            if ((lava ? LIQ_LAVA_FILL.get() : LIQ_FILL.get()) + need > cap) { capped++; return; }
            BlockState source = lava ? Blocks.LAVA.defaultBlockState() : Blocks.WATER.defaultBlockState();
            for (int y = top + 1; y <= lvl; y++) {
                mut.set(nx, y, nz);
                if (!level.getBlockState(mut).equals(source)) level.setBlock(mut, source, FAST_FLAG);
            }
            if (lava) LIQ_LAVA_FILL.addAndGet(need); else LIQ_FILL.addAndGet(need);
            LIQ_FILL_COLS.incrementAndGet();
            if (lava) LIQ_LAVA.put(nk, lvl); else LIQ_WATER.put(nk, lvl);
            // Filled columns are NOT added to LIQ_SURF: only pre-existing nappe
            // columns wall off escape proofs. A basin raised to one level must
            // stay traversable by a later proof at a higher connected level.
            LIQ_QUEUE.add(nk);
        }

        /**
         * T94 : Y REEL de la source d'eau voisine la plus pertinente pour une
         * colonne seche candidate. Fenetre [lvl - FIXLIQ_MAX_GAP_WATER, lvl + 1] :
         * on descend depuis le haut de la fenetre dans chacune des 4 colonnes
         * voisines directes ; a la premiere SOURCE d'eau non tombante rencontree
         * on retient ce Y (c'est le vrai sommet de la nappe voisine -- l'eau
         * « coupee par le vide » de la consigne), et on s'arrete des qu'on touche
         * un solide (l'eau recherchée borde le trou, elle n'est pas enterree).
         * Renvoie le MIN des niveaux trouves (jamais au-dessus de l'eau reelle la
         * plus basse qui borde la colonne), Integer.MIN_VALUE s'il n'y a pas de
         * source voisine (la preuve d'enclave stricte T77 prend le relais).
         */
        private int neighborWaterLevel(int x, int z, int lvl) {
            int hi = Math.min(lvl + 1, level.getMaxBuildHeight() - 1);
            int lo = Math.max(lvl - FIXLIQ_MAX_GAP_WATER, level.getMinBuildHeight());
            int best = Integer.MIN_VALUE;
            for (int d = 0; d < 4; d++) {
                int nx = x + (d == 0 ? 1 : d == 1 ? -1 : 0);
                int nz = z + (d == 2 ? 1 : d == 3 ? -1 : 0);
                if (nx < x0 || nx > x1 || nz < z0 || nz > z1) continue;      // T95 : borne boite
                if (!deepluckyblock.util.SafeSurface.isLoadedAt(level, nx, nz)) continue;
                for (int y = hi; y >= lo; y--) {
                    BlockState s = level.getBlockState(mut.set(nx, y, nz));
                    if (s.is(Blocks.WATER)) {
                        if (s.getFluidState().isSource())
                            best = (best == Integer.MIN_VALUE) ? y : Math.min(best, y);
                        break;   // premier bloc d'eau touche : la colonne est classee
                    }
                    if (!s.getFluidState().isEmpty()) break;   // autre liquide (lave) : mur
                    if (s.blocksMotion()) break;               // solide au-dessus : eau enterree, ignorer
                }
            }
            return best == Integer.MIN_VALUE ? Integer.MIN_VALUE : Math.min(best, lvl);
        }

        /**
         * T77: enclosure-proof engine. Every dry candidate below the nappe level
         * starts an escape BFS over its sub-level land component (heightmap
         * MOTION_BLOCKING reads only -- no block scans, no long ticks, the slice
         * budget is honored). Verdicts: OPEN when the component reaches the
         * repair-region boundary, an unknown chunk outside the near ring, or the
         * exploration budget; ENCLOSED when the search fully exhausts INSIDE the
         * loaded repair area (sealed basin proven).
         *
         * @return true once nothing is left awaiting a proof.
         */
        private boolean drainVerify(long t0) {
            while (System.currentTimeMillis() - t0 < FIXLIQ_SLICE_MS) {
                if (!escActive) {
                    if (verifyQueue.isEmpty()) return true;
                    long p = verifyQueue.poll(); verifySet.remove(p);
                    boolean lv = verifyLava.remove(p);   // parent liquid type rides with the candidate
                    int px = BlockPos.getX(p), pl = BlockPos.getY(p), pz = BlockPos.getZ(p);
                    long ck = BlockPos.asLong(px, 0, pz);
                    Integer oa = LIQ_OPEN.get(ck);
                    if (oa != null && oa == pl) { openRejected++; continue; }
                    Integer ba = LIQ_BASIN.get(ck);
                    if (ba != null && ba == pl) { tryFillColumn(px, pz, pl, lv); continue; }
                    escOrigin = p; escLvl = pl; escLava = lv;
                    escSeen.clear(); escQueue.clear();
                    escSeen.add(ck); escQueue.add(ck);
                    escExplored = 0; escActive = true; proofs++;
                }
                while (escActive && !escQueue.isEmpty()) {
                    if (System.currentTimeMillis() - t0 >= FIXLIQ_SLICE_MS) return false;
                    long ck = escQueue.poll();
                    int ex0 = BlockPos.getX(ck), ez0 = BlockPos.getZ(ck);
                    for (int d = 0; d < 4; d++) {
                        int ex = ex0 + (d == 0 ? 1 : d == 1 ? -1 : 0);
                        int ez = ez0 + (d == 2 ? 1 : d == 3 ? -1 : 0);
                        long ek = BlockPos.asLong(ex, 0, ez);
                        if (escSeen.contains(ek)) continue;
                        // Reaching the repair-region edge = connected to open land.
                        if (ex < x0 || ex > x1 || ez < z0 || ez > z1) { concludeOpen(); break; }
                        if (LIQ_SURF.contains(ek)) continue;                    // nappe = paroi
                        Integer oa = LIQ_OPEN.get(ek);
                        if (oa != null && oa == escLvl) { concludeOpen(); break; }   // transitivity
                        if (isProtected(ex, ez)) continue;
                        if (!deepluckyblock.util.SafeSurface.loaded(level, ex >> 4, ez >> 4)) { // T301-B
                            // Unknown land is OPEN land: never drown what we cannot
                            // see, and never request nor generate a chunk for a
                            // proof (measured CI storm: 1,360 load requests, retry
                            // rounds beyond 40, dlbverify timed out at 240 s).
                            concludeOpen(); break;
                        }
                        // Below the nappe level? (heightmap read only, no block scan)
                        int topY = deepluckyblock.util.SafeSurface.height(level,
                                Heightmap.Types.MOTION_BLOCKING, ex, ez) - 1;
                        if (topY >= escLvl) continue;    // emerging ground = wall
                        Integer ba = LIQ_BASIN.get(ek);
                        if (ba == null || ba != escLvl) {
                            // dry land column below the level: the component grows
                            if (++escExplored > FIXLIQ_ESCAPE_MAX) { concludeOpen(); break; }
                        }
                        escSeen.add(ek); escQueue.add(ek);
                    }
                }
                if (escActive) concludeBasin();   // frontier exhausted without an exit: sealed
            }
            return false;   // tick budget spent: resume next tick
        }

        /** T77: verdict OPEN -- the component touches open land; nothing is ever filled. */
        private void concludeOpen() {
            for (Long c : escSeen) LIQ_OPEN.put(c, escLvl);
            openRejected++;
            escActive = false; escQueue.clear(); escSeen.clear();
        }

        /** T77: verdict ENCLOSED -- sealed basin proven; members become fillable at this level. */
        private void concludeBasin() {
            for (Long c : escSeen) LIQ_BASIN.put(c, escLvl);
            int px = BlockPos.getX(escOrigin), pz = BlockPos.getZ(escOrigin);
            escActive = false; escQueue.clear(); escSeen.clear();
            tryFillColumn(px, pz, escLvl, escLava);
        }

        /**
         * Y du plus haut bloc PLEIN de la colonne dans la fenetre [low, high].
         * Renvoie Integer.MIN_VALUE si la colonne est ouverte sur toute la
         * fenetre (creux trop profond : on ne remplit pas, ce serait noyer une
         * vallee entiere).
         */
        private int topSolidAt(int x, int z, int high, int low, boolean lava) {
            int y0 = Math.max(low, level.getMinBuildHeight());
            for (int y = Math.min(high, level.getMaxBuildHeight() - 1); y >= y0; y--) {
                BlockState s = level.getBlockState(mut.set(x, y, z));
                if (s.isAir()) continue;
                // A partially filled column is not a solid floor. Continue through
                // the same liquid, but never overwrite the other liquid or waterlogged blocks.
                if (s.is(lava ? Blocks.LAVA : Blocks.WATER)) {
                    if (y == high && s.getFluidState().isSource()) return high;
                    continue;
                }
                if (!s.getFluidState().isEmpty()) return high;
                if (s.blocksMotion()) return y;
            }
            return Integer.MIN_VALUE;
        }

        private void finish() {
            RUNNING_PASSES.remove(label);
            if (capped > 0 || dropped > 0 || unloaded > 0 || stalled > 0)
                deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-FIXLIQ] incomplete repair: capped={}, queueLimit={}, unloaded={}, stalled={}",
                        capped, dropped, unloaded, stalled);
            if (stalled > 0)
                deepluckyblock.util.DebugLog.structure(
                        "fixLiquids : {} point(s) non traites (chunk voisin jamais charge) -- T75", stalled);
            deepluckyblock.util.DebugLog.structure(
                    "fixLiquids TERMINE ({} chunks voisins demandes, {} non chargeables) : {} bloc(s) flowing -> source, "
                            + "{} colonne(s) / {} bloc(s) d'eau remis a niveau, {} colonne(s) / {} bloc(s) de lave, "
                            + "{} preuve(s) d'enclave, {} rejet(s) terre ferme ouverte (regle stricte T77), "
                    + "{} remise(s) directe(s) au niveau de l'eau voisine (T94), "
                    + "{} colonne(s) seche(s) hors nappe refusees (T103 nappe vanilla{}), {} ms",
                    requested, unloaded,
                    LIQ_SRC.get(), LIQ_FILL_COLS.get(), LIQ_FILL.get(),
                    LIQ_LAVA.size(), LIQ_LAVA_FILL.get(), proofs, openRejected, fastFills,
                    naturalDrySkipped, hasNaturalWaterRef() ? "" : " ABSENTE",
                    System.currentTimeMillis() - started);
        LIQ_QUEUE.clear();
        retry.clear();
        pending.clear();
        if (onDone != null) onDone.run();
        }
    }

    // ==================================================================
    // T40 : HOLE FILLER (tunnels, failles, cavites)
    // ==================================================================
    /**
     * Profondeur maximale exploree sous la surface d'une colonne. Au-dela on
     * considere qu'on est dans du relief naturel profond (grotte geante) et on
     * ne rebouche PAS : « on ne comble pas une vallee ».
     */
    public static final int HOLEFILL_MAX_DEPTH = 64;

    /** Hauteur maximale d'une poche d'air rebouchee (au-dela = caverne). */
    private static final int HOLEFILL_MAX_RUN = 24;

    /** Volume total rebouche par structure (garde-fou travaux). */
    // T43 : 60 000 blocs etaient atteints des la premiere structure du run
    // t39_run1 (12 750 poches rebouchees, cap touche -> tunnels restants) : le
    // dev signale encore des tunnels, donc le plafond est porte a 250 000.
    private static final int HOLEFILL_MAX_BLOCKS = holeFillMax();

    /**
     * T71 : plafond de blocs rebouches, reglable par {@code -Ddlb.holeFillMax=N}.
     * Defaut porte de 250 000 a 400 000 : a everest le plafond etait ATTEINT
     * (250 000 pile) alors qu'il restait des tunnels -- exactement la plainte du
     * dev du 23/09. L'atteinte du plafond est desormais journalisee.
     */
    private static int holeFillMax() {
        try {
            int v = Integer.getInteger("dlb.holeFillMax", 400_000);
            return v < 10_000 ? 10_000 : v;
        } catch (Throwable ignored) {
            return 400_000;
        }
    }

    /** T71 : colonnes non analysees parce que le plafond de blocs etait atteint. */
    private static final java.util.concurrent.atomic.AtomicInteger HOLEFILL_CAPPED =
            new java.util.concurrent.atomic.AtomicInteger();

    /** Colonnes traitees par tranche (la passe est time-sliced).
     *  T91 (B12) : 384 -> 768 -- le budget de tranche (T9/T91) reste le vrai
     *  regulateur ; un lot plus large reduit le nombre de ticks de la passe. */
    private static final int HOLEFILL_COLS_PER_SLICE = 768;

    private static final java.util.concurrent.atomic.AtomicInteger HOLEFILL_BLOCKS =
            new java.util.concurrent.atomic.AtomicInteger();
    private static final java.util.concurrent.atomic.AtomicInteger HOLEFILL_HOLES =
            new java.util.concurrent.atomic.AtomicInteger();

    /**
     * T40 -- rebouche les tunnels, galeries, failles et cavites souterraines de
     * l'emprise (et de son anneau) AVANT que le terrain ne soit declare fige.
     *
     * <p>Consigne dev (23/09) : « je vois encore des tunnels, des failles etc
     * dans mon terrain et qui n'ont pas ete re remplis ! ».
     */
    public static void sealUndergroundGaps(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        HOLEFILL_BLOCKS.set(0);
        HOLEFILL_HOLES.set(0);
        HOLEFILL_CAPPED.set(0);
        // T144 : seules l'emprise et sa couture immediate peuvent produire un
        // vide visible lie a la structure. Les grottes du grand anneau restent
        // naturelles et ne sont plus rebouchees (5,2 s et 21 892 blocs au run).
        List<int[]> cols = columnsOf(min, max, 6);
        deepluckyblock.util.DebugLog.structure("hole filler : {} colonnes a analyser (profondeur max {} blocs)",
                cols.size(), HOLEFILL_MAX_DEPTH);
        startColumnPass(level, "hole filler (tunnels / failles / cavites)", cols, HOLEFILL_COLS_PER_SLICE,
                col -> sealColumn(level, col[0], col[1]), () -> {
                    deepluckyblock.util.DebugLog.structure("hole filler TERMINE : {} poche(s) rebouchee(s), {} bloc(s)"
                                    + (HOLEFILL_CAPPED.get() > 0 ? " -- PLAFOND ATTEINT : {} colonne(s) NON analysee(s), "
                                    + "augmente -Ddlb.holeFillMax (actuel {})" : ""),
                            HOLEFILL_CAPPED.get() > 0
                                    ? new Object[]{HOLEFILL_HOLES.get(), HOLEFILL_BLOCKS.get(), HOLEFILL_CAPPED.get(), HOLEFILL_MAX_BLOCKS}
                                    : new Object[]{HOLEFILL_HOLES.get(), HOLEFILL_BLOCKS.get()});
                    if (onDone != null) onDone.run();
                });
    }

    /** Une colonne du hole filler (voir {@link #sealUndergroundGaps}). */
    private static void sealColumn(ServerLevel level, int x, int z) {
        if (isProtected(x, z)) return;
        if (HOLEFILL_BLOCKS.get() >= HOLEFILL_MAX_BLOCKS) { HOLEFILL_CAPPED.incrementAndGet(); return; }
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        // T71 : le chunk est resolu UNE fois par colonne (au lieu d'un Level.getBlockState
        // par bloc) et sert aussi a lire les sections d'un coup.
        ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, x >> 4, z >> 4);
        // T144 : WORLD_SURFACE prend les feuilles comme plafond. Le filler voyait
        // alors l'air sous une canopee comme une « cavite » et montait une colonne
        // de dirt/grass jusqu'aux feuilles. NO_LEAVES part exclusivement du sol.
        int top = Math.min(level.getMaxBuildHeight() - 2,
                deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1);
        int floorLimit = Math.max(level.getMinBuildHeight() + 1, top - HOLEFILL_MAX_DEPTH);
        boolean lastSolid = !readBlock(level, chunk, mut, x, top, z).isAir();
        int runTop = Integer.MIN_VALUE;     // Y du bloc d'air le plus haut de la poche en cours
        int y = top - 1;
        while (y > floorLimit) {
            LevelChunkSection sec = sectionAt(chunk, y);
            if (sec != null) {
                int low = sectionLow(y, floorLimit);
                if (sec.hasOnlyAir()) {
                    // 16 blocs d'air d'un coup : le plus haut ouvre la poche si le
                    // bloc juste au-dessus etait plein, les autres n'y changent rien.
                    if (runTop == Integer.MIN_VALUE && lastSolid) runTop = y;
                    lastSolid = false;
                    y = low - 1;
                    continue;
                }
                if (!sec.maybeHas(HAS_AIR)) {
                    // Aucun air dans la section : le premier bloc (le plus haut) est le
                    // plancher de la poche en cours ; les suivants sont du solide.
                    if (runTop != Integer.MIN_VALUE) {
                        BlockState floor = sec.getBlockState(x & 15, y & 15, z & 15);
                        fillPocket(level, mut, x, z, y + 1, runTop, y, floor);
                        runTop = Integer.MIN_VALUE;
                    }
                    lastSolid = true;
                    y = low - 1;
                    continue;
                }
            }
            // Section mixte : lecture bloc par bloc (chemin d'origine).
            BlockState s = sec != null
                    ? sec.getBlockState(x & 15, y & 15, z & 15)
                    : readBlock(level, chunk, mut, x, y, z);
            if (s.isAir()) {
                if (runTop == Integer.MIN_VALUE && lastSolid) runTop = y;   // poche COUVERTE : plafond au-dessus
                lastSolid = false;
            } else {
                if (runTop != Integer.MIN_VALUE) {
                    // Poche [y+1 .. runTop], plafond = le bloc au-dessus de runTop,
                    // plancher = le bloc courant (y). On la rebouche.
                    fillPocket(level, mut, x, z, y + 1, runTop, y, s);
                    runTop = Integer.MIN_VALUE;
                }
                lastSolid = true;
            }
            y--;
        }
        // Une poche encore ouverte a la limite de profondeur n'est PAS rebouchee :
        // on ne sait pas ou elle s'arrete (gouffre / caverne geante).
    }

    /**
     * Rebouche une poche d'air bornee avec le materiau du PLANCHER (le sol reel
     * de la cavite), a defaut de la pierre -- c'est la regle des hole fillers :
     * « remplir avec les materiaux qui entourent le trou ».
     */
    private static void fillPocket(ServerLevel level, BlockPos.MutableBlockPos mut,
                                   int x, int z, int yLow, int yHigh, int floorY, BlockState floor) {
        int height = yHigh - yLow + 1;
        if (height <= 0 || height > HOLEFILL_MAX_RUN) return;
        if (HOLEFILL_BLOCKS.get() + height > HOLEFILL_MAX_BLOCKS) return;
        BlockState material = (floor.blocksMotion() && !isSurfaceDecor(floor) && !isLiquid(floor))
                ? floor : Blocks.STONE.defaultBlockState();
        // T132 : la poche vient d'etre photographiee bloc par bloc/section dans
        // sealColumn, sur ce meme thread et sans yield. Relire chaque case via
        // ServerLevel avant de l'ecrire doublait les acces (91 055 lectures
        // redondantes au test T131). Aucun autre code ne peut modifier la colonne
        // entre la detection et cet appel synchrone.
        for (int y = yLow; y <= yHigh; y++) {
            mut.set(x, y, z);
            level.setBlock(mut, material, FAST_FLAG);
            HOLEFILL_BLOCKS.incrementAndGet();
        }
        HOLEFILL_HOLES.incrementAndGet();
    }

    private static boolean isLiquid(BlockState s) {
        return s.getFluidState().is(net.minecraft.tags.FluidTags.WATER)
                || s.getFluidState().is(net.minecraft.tags.FluidTags.LAVA);
    }

    // ==================================================================
    // T41 : BALAYAGE ETENDU DES VEGETAUX ET BLOCS NATURELS FLOTTANTS
    // ==================================================================
    /** Hauteur scannee au-dessus de la surface (lianes en suspension). */
    private static final int SWEEP_UP = 48;
    /** Profondeur scannee sous la surface (restes accroches sous un surplomb). */
    private static final int SWEEP_DOWN = 10;
    /** Colonnes par tranche. */
    // T120 / T303 / T304-FAST : 16384 colonnes/tranche (bornee par le budget temps de ColumnPass) -> 1-2 ticks au lieu de 7 !
    private static final int SWEEP_COLS_PER_SLICE = 16384;

    private static final java.util.concurrent.atomic.AtomicInteger SWEPT_NAT =
            new java.util.concurrent.atomic.AtomicInteger();

    /**
     * T41 -- supprime tout decor NATUREL qui ne tient plus a rien dans
     * l'emprise + son anneau complet.
     *
     * <p>Consigne dev (23/09) : « je vois encore des des lianes qui volent »,
     * « d'autres entites du meme genre flotter » : ce sont les restes accroches
     * a l'ANCIEN terrain (avant erasing/remodelage). Les blocs de construction
     * (planches, pierre taillee, verre...) et la roche dure naturelle (pierre,
     * granit, ardoise) ne sont jamais touches : un surplomb rocheux est un
     * relief legitime.
     */
    public static void sweepFloatingNaturalPass(ServerLevel level, BlockPos min, BlockPos max, Runnable onDone) {
        final long tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level); // T509 : horloge de chantier
        SWEPT_NAT.set(0);
        CLUSTER_TIMEOUTS.set(0);  // T69 : nouveau balayage, nouveaux amas
        SWEEP_ANCHORED.clear();
        // T304-NO-FLOAT-LEAVES : quand PASTED_OCCUPIED est connu, on balaye AUSSI les colonnes de [min..max]
        // (tout bloc appartenant a PASTED_OCCUPIED est ancre et intouchable ; toute couronne naturelle de sapin
        // suspendue dans les airs a l'interieur du rectangle min..max — screen 14.37.32 — est purgee !).
        final boolean includeFootprint = !PASTED_OCCUPIED.isEmpty();
        final ChunkMajorZone sweepZone = new ChunkMajorZone(level,
                new BlockPos((min.getX() + max.getX()) / 2, min.getY(), (min.getZ() + max.getZ()) / 2),
                min, max, terrainRing() + NATURALIZE_EXTRA_RING);
        final List<int[]> allCols = sweepZone.chunkMajorColumns();
        final List<int[]> cols;
        if (includeFootprint) {
            cols = allCols;
        } else {
            cols = new ArrayList<>(allCols.size());
            for (int[] c : allCols) {
                if (!isProtected(c[0], c[1])) cols.add(c);
            }
        }
        if (cols.isEmpty()) {
            if (onDone != null) onDone.run();
            return;
        }
        final int[] cursor = {0};
        final it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap dirtyMasks =
                new it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap();
        final Runnable[] stepSlice = new Runnable[1];
        stepSlice[0] = () -> {
            deepluckyblock.util.ChunkKeeper.keep(level);
            deepluckyblock.util.TerrainChain.heartbeat();
            dirtyMasks.clear();
            long deadlineNs = System.nanoTime() + 45_000_000L;
            int i = cursor[0];
            final int sz = cols.size();
            while (i < sz) {
                int[] col = cols.get(i++);
                sweepNaturalColumnFast(level, col[0], col[1], includeFootprint, dirtyMasks);
                if ((i & 127) == 0 && System.nanoTime() >= deadlineNs) break;
            }
            for (var entry : dirtyMasks.long2LongEntrySet()) {
                long ck = entry.getLongKey();
                long m = entry.getLongValue();
                int cx = net.minecraft.world.level.ChunkPos.getX(ck);
                int cz = net.minecraft.world.level.ChunkPos.getZ(ck);
                net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(cx, cz);
                if (lc != null && m != 0L) flushChunkSections(level, lc, m);
            }
            cursor[0] = i;
            if (i < sz) {
                TestProcedure.schedule(level, TestProcedure.currentTick(level) + 1, stepSlice[0]);
            } else {
                int to = CLUSTER_TIMEOUTS.get();
                deepluckyblock.util.DebugLog.structure(
                        "balayage etendu T304 TERMINE : {} bloc(s) naturel(s) flottant(s) retire(s) sur {} colonnes en {} ms"
                                + (to > 0 ? " ({} amas non verifies faute de temps -- CONSERVES)" : ""),
                        to > 0 ? new Object[]{SWEPT_NAT.get(), cols.size(), deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier, to}
                               : new Object[]{SWEPT_NAT.get(), cols.size(), deepluckyblock.util.ModeJeu.maintenantMs(level) - tChantier});
                if (onDone != null) onDone.run();
            }
        };
        stepSlice[0].run();
    }

    /** Une colonne du balayage etendu (repli legacy hors-zone). */
    private static void sweepNaturalColumn(ServerLevel level, int x, int z) {
        it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap dm =
                new it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap();
        sweepNaturalColumnFast(level, x, z, !PASTED_OCCUPIED.isEmpty(), dm);
        for (var entry : dm.long2LongEntrySet()) {
            long ck = entry.getLongKey();
            long m = entry.getLongValue();
            net.minecraft.world.level.chunk.LevelChunk lc = level.getChunkSource().getChunkNow(
                    net.minecraft.world.level.ChunkPos.getX(ck),
                    net.minecraft.world.level.ChunkPos.getZ(ck));
            if (lc != null && m != 0L) flushChunkSections(level, lc, m);
        }
    }

    private static void sweepNaturalColumnFast(ServerLevel level, int x, int z, boolean includeFootprint,
                                               it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap dirtyMasks) {
        boolean inFoot = isProtected(x, z);
        if (!includeFootprint && inFoot) return;
        int cx = x >> 4, cz = z >> 4;
        if (!deepluckyblock.util.SafeSurface.loaded(level, cx, cz)) return;
        ChunkAccess chunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
        if (chunk == null) return;
        BlockPos.MutableBlockPos mut = new BlockPos.MutableBlockPos();
        int surf = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.WORLD_SURFACE, x, z);
        int mbnl = deepluckyblock.util.SafeSurface.height(level, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        if (surf <= level.getMinBuildHeight() + 1) return;
        int hi = Math.min(level.getMaxBuildHeight() - 1, surf);
        int lo;
        if (!inFoot) {
            if (surf <= mbnl) {
                // Aucun feuillage ni surplomb au-dessus de MOTION_BLOCKING_NO_LEAVES :
                // si le bloc au sommet n'est pas un decor balayable, colonne 100% saine en O(1) !
                BlockState topGround = readBlock(level, chunk, mut, x, mbnl - 1, z);
                if (!isSweepableNatural(topGround)) return;
                lo = Math.max(level.getMinBuildHeight() + 1, mbnl - 2);
            } else {
                // T304-NO-FLOAT-LEAVES : toujours partir SOUS mbnl - 2 (jamais a surf - 10 en plein milieu
                // d'une haute couronne d'epicea de 18-24 blocs au-dessus du sol !).
                lo = Math.max(level.getMinBuildHeight() + 1, Math.min(mbnl - 2, surf - SWEEP_DOWN));
            }
        } else {
            int baseFloor = PASTED_STRUCT_Y0 != Integer.MIN_VALUE ? PASTED_STRUCT_Y0 - 6 : (mbnl - SWEEP_DOWN);
            lo = Math.max(level.getMinBuildHeight() + 1, Math.min(mbnl - 2, baseFloor));
        }
        boolean supported = true;
        int y = lo;
        while (y <= hi) {
            LevelChunkSection sec = sectionAt(chunk, y);
            if (sec != null) {
                int secHigh = Math.min(hi, (y & ~15) + 15);
                if (sec.hasOnlyAir()) {
                    supported = false;
                    y = secHigh + 1;
                    continue;
                }
                if (!sec.maybeHas(SWEEP_INTERESTING)) {
                    supported = true;
                    y = secHigh + 1;
                    continue;
                }
            }
            long curKey = BlockPos.asLong(x, y, z);
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(curKey)) {
                supported = true;
                y++;
                continue;
            }
            BlockState s = readBlock(level, chunk, mut, x, y, z);
            if (s.isAir()) { supported = false; y++; continue; }
            if (!isSweepableNatural(s)) { supported = true; y++; continue; }
            if (isLooseSurface(s) && y <= collarGroundFloor(x, z)) {
                supported = true; y++; continue;
            }
            if (!supported) {
                if (SWEEP_ANCHORED.contains(curKey)) { supported = true; y++; continue; }
                if (isFloatingClusterFast(level, x, y, z, s, includeFootprint, dirtyMasks)) {
                    supported = false;
                } else {
                    supported = true;
                }
                y++;
                continue;
            }
            if (!hasNaturalSupport(level, chunk, mut, x, y, z, s)
                    && isFloatingClusterFast(level, x, y, z, s, includeFootprint, dirtyMasks)) {
                supported = false;
                y++;
                continue;
            }
            supported = true;
            y++;
        }
    }

    /** T45 / T305 : taille maximale de l'amas d'arbre explore (8192 couvre meme un bosquet entier de mega_spruce/dark_oak). */
    private static final int SWEEP_CLUSTER_MAX = 8192;

    /** T69 / T305 : budget de temps pour l'exploration d'UN amas (ms). */
    private static final long CLUSTER_BUDGET_MS = 50;

    /** T69 : nombre d'amas non verifies faute de temps (conservee = non supprimee). */
    private static final java.util.concurrent.atomic.AtomicInteger CLUSTER_TIMEOUTS =
            new java.util.concurrent.atomic.AtomicInteger();

    /** T45 : blocs dont on sait deja que leur amas est ANCRE (donc conserves). */
    private static final it.unimi.dsi.fastutil.longs.LongOpenHashSet SWEEP_ANCHORED =
            new it.unimi.dsi.fastutil.longs.LongOpenHashSet(8192);
    // T305-PERF : table de visite O(1) par generation (seenGen++ = 1 cycle CPU au lieu d'Arrays.fill sur 25 000 feuilles !)
    private static final int SEEN_CAP = 1 << 16;
    private static final int SEEN_MASK = SEEN_CAP - 1;
    private static final long[] SEEN_KEYS = new long[SEEN_CAP];
    private static final int[] SEEN_STAMP = new int[SEEN_CAP];
    private static int seenGen = 1;
    // T305-PERF : 0-1 Deque primitif long[] (zero boxing Long.valueOf !)
    private static final int DEQUE_CAP = 1 << 16;
    private static final int DEQUE_MASK = DEQUE_CAP - 1;
    private static final long[] DEQUE_BUF = new long[DEQUE_CAP];
    private static final it.unimi.dsi.fastutil.longs.LongArrayList BFS_CLUSTER =
            new it.unimi.dsi.fastutil.longs.LongArrayList(1024);
    private static final BlockPos.MutableBlockPos BFS_MUT = new BlockPos.MutableBlockPos();

    private static boolean markSeenFast(long k) {
        int idx = (int) it.unimi.dsi.fastutil.HashCommon.mix(k) & SEEN_MASK;
        while (SEEN_STAMP[idx] == seenGen) {
            if (SEEN_KEYS[idx] == k) return false;
            idx = (idx + 1) & SEEN_MASK;
        }
        SEEN_STAMP[idx] = seenGen;
        SEEN_KEYS[idx] = k;
        return true;
    }

    /**
     * T305 : reconnait tous les blocs constitutifs d'un arbre / grand champignon / paletuvier.
     * Un arbre normal possede un tronc relie au sol et un houppier de feuilles avec du vide en dessous :
     * toute la composante connexe 26-voisine de ces blocs forme UNE SEULE globalite d'arbre.
     */
    private static boolean isTreeClusterBlock(BlockState s) {
        return isLog(s) || isLeaf(s)
                || s.getBlock() instanceof net.minecraft.world.level.block.HugeMushroomBlock
                || s.is(net.minecraft.tags.BlockTags.WART_BLOCKS)
                || s.is(Blocks.MUSHROOM_STEM) || s.is(Blocks.SHROOMLIGHT)
                || s.is(Blocks.MANGROVE_ROOTS) || s.is(Blocks.BEE_NEST)
                || s.is(Blocks.COCOA);
    }

    /**
     * T45 / T304 / T305-GLOBAL-TREE -- verifie si LA GLOBALITE de l'amas (tronc + branches + feuilles)
     * est reliee AU SOL ou A UNE STRUCTURE (structure principale PASTED_OCCUPIED, mini-structure
     * StructureScatterDecor, ou tout bloc bati non naturel).
     * - Pour un arbre/feuillage (treeMode) : parcours 0-1 Deque primitif en 26-connexite qui plonge en priorite
     *   vers les buches (LOGS) et vers le bas (dy < 0) -> atteint le sol en ~15 etapes (< 1 us) et
     *   CONSERVE 100 % des feuilles d'arbres normaux meme lorsqu'il y a du vide sous le houppier !
     * - Ne supprime l'amas QUE si la globalite entiere a ete inspectee et n'est reliee ni au sol ni a une structure.
     */
    private static boolean isFloatingClusterFast(ServerLevel level, int sx, int sy, int sz, BlockState start,
                                                 boolean includeFootprint,
                                                 it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap dirtyMasks) {
        if (!isSweepableNatural(start)) return false;
        long startKey = BlockPos.asLong(sx, sy, sz);
        if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(startKey)) return false;
        if (SWEEP_ANCHORED.contains(startKey)) return false;
        boolean treeMode = isTreeClusterBlock(start);
        if (treeMode && StructureScatterDecor.isInsideDecor(sx, sz, 0)) {
            SWEEP_ANCHORED.add(startKey);
            return false;
        }
        if (++seenGen == Integer.MAX_VALUE) {
            java.util.Arrays.fill(SEEN_STAMP, 0);
            seenGen = 1;
        }
        int dqHead = 0, dqTail = 0;
        BFS_CLUSTER.clear();
        BlockPos.MutableBlockPos m = BFS_MUT;
        DEQUE_BUF[dqTail] = startKey;
        dqTail = (dqTail + 1) & DEQUE_MASK;
        markSeenFast(startKey);
        BFS_CLUSTER.add(startKey);
        int visited = 0;
        long clusterT0 = System.currentTimeMillis();
        int lastCx = Integer.MIN_VALUE, lastCz = Integer.MIN_VALUE;
        ChunkAccess lastChunk = null;
        while (dqHead != dqTail && visited < SWEEP_CLUSTER_MAX) {
            if ((visited & 63) == 0 && System.currentTimeMillis() - clusterT0 > CLUSTER_BUDGET_MS) {
                CLUSTER_TIMEOUTS.incrementAndGet();
                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                return false;
            }
            long pk = DEQUE_BUF[dqHead];
            dqHead = (dqHead + 1) & DEQUE_MASK;
            int x = BlockPos.getX(pk), y = BlockPos.getY(pk), z = BlockPos.getZ(pk);
            visited++;
            int cx = x >> 4, cz = z >> 4;
            if (cx != lastCx || cz != lastCz) {
                lastCx = cx; lastCz = cz;
                lastChunk = deepluckyblock.util.SafeSurface.chunkFor(level, cx, cz);
            }
            if (lastChunk == null) return false;
            long belowKey = BlockPos.asLong(x, y - 1, z);
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(belowKey)) {
                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                return false;
            }
            if (treeMode && StructureScatterDecor.isInsideDecor(x, z, 0)) {
                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                return false;
            }
            BlockState below = readBlock(level, lastChunk, m, x, y - 1, z);
            if (!below.isAir() && below.blocksMotion() && !isSurfaceDecor(below)) {
                // Eviter qu'une motte de terre volante d'1 bloc en plein ciel passe pour le "sol" d'un arbre coupe
                if (!treeMode || !isLooseSurface(below) || !readBlock(level, lastChunk, m, x, y - 2, z).isAir()) {
                    SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                    return false;
                }
            }
            if (!below.isAir() && below.blocksMotion() && SWEEP_ANCHORED.contains(belowKey)
                    && (!treeMode || isTreeClusterBlock(below))) {
                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                return false;
            }
            if (treeMode) {
                // T305 : 26-connexite sur toute la globalite arbre (tronc + branches diagonales + feuilles en coin)
                for (int dx = -1; dx <= 1; dx++) {
                    for (int dy = -1; dy <= 1; dy++) {
                        for (int dz = -1; dz <= 1; dz++) {
                            if (dx == 0 && dy == 0 && dz == 0) continue;
                            int nx = x + dx, ny = y + dy, nz = z + dz;
                            long k = BlockPos.asLong(nx, ny, nz);
                            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(k)) {
                                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                                return false;
                            }
                            boolean ortho = (Math.abs(dx) + Math.abs(dy) + Math.abs(dz)) == 1;
                            if (ortho && StructureScatterDecor.isInsideDecor(nx, nz, 0)) {
                                SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                                return false;
                            }
                            int ncx = nx >> 4, ncz = nz >> 4;
                            ChunkAccess nChunk = (ncx == lastCx && ncz == lastCz)
                                    ? lastChunk : deepluckyblock.util.SafeSurface.chunkFor(level, ncx, ncz);
                            if (nChunk == null) {
                                // Bord de chunk non charge : ne JAMAIS supprimer par erreur les feuilles d'un arbre externe !
                                return false;
                            }
                            BlockState n = readBlock(level, nChunk, m, nx, ny, nz);
                            if (n.isAir()) continue;
                            if (ortho && !isSurfaceDecor(n)) {
                                // Tout bloc bati / structurel (planches, pierres taillees, murets, barrieres, etc.) ancre le feuillage
                                if (n.blocksMotion() && !isNaturalTerrain(n)) {
                                    SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                                    return false;
                                }
                                continue;
                            }
                            if (isTreeClusterBlock(n)) {
                                if (SWEEP_ANCHORED.contains(k)) {
                                    SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                                    return false;
                                }
                                if (markSeenFast(k)) {
                                    if (((dqTail - dqHead) & DEQUE_MASK) >= DEQUE_CAP - 32) {
                                        SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                                        return false;
                                    }
                                    BFS_CLUSTER.add(k);
                                    if (isLog(n) || dy < 0) {
                                        dqHead = (dqHead - 1) & DEQUE_MASK;
                                        DEQUE_BUF[dqHead] = k;
                                    } else {
                                        DEQUE_BUF[dqTail] = k;
                                        dqTail = (dqTail + 1) & DEQUE_MASK;
                                    }
                                }
                            }
                        }
                    }
                }
            } else {
                for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
                    int nx = x + d.getStepX(), ny = y + d.getStepY(), nz = z + d.getStepZ();
                    long k = BlockPos.asLong(nx, ny, nz);
                    if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(k)) {
                        SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                        return false;
                    }
                    int ncx = nx >> 4, ncz = nz >> 4;
                    ChunkAccess nChunk = (ncx == lastCx && ncz == lastCz)
                            ? lastChunk : deepluckyblock.util.SafeSurface.chunkFor(level, ncx, ncz);
                    if (nChunk == null) {
                        return false;
                    }
                    BlockState n = readBlock(level, nChunk, m, nx, ny, nz);
                    if (n.isAir()) continue;
                    if (!isSurfaceDecor(n)) {
                        if (d == net.minecraft.core.Direction.DOWN && n.blocksMotion()) {
                            SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                            return false;
                        }
                        if (n.blocksMotion() && !isNaturalTerrain(n)) {
                            SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                            return false;
                        }
                        continue;
                    }
                    if (SWEEP_ANCHORED.contains(k) && !isTreeClusterBlock(n)) {
                        SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                        return false;
                    }
                    if (!markSeenFast(k)) continue;
                    if (n.is(Blocks.SNOW)
                            || n.getBlock() instanceof net.minecraft.world.level.block.BushBlock
                            || n.getBlock() instanceof net.minecraft.world.level.block.CarpetBlock
                            || n.getBlock() instanceof net.minecraft.world.level.block.PinkPetalsBlock
                            || n.getBlock() instanceof net.minecraft.world.level.block.VineBlock
                            || n.getBlock() instanceof net.minecraft.world.level.block.GrowingPlantBlock
                            || n.is(Blocks.GLOW_LICHEN) || n.is(Blocks.HANGING_ROOTS)
                            || isTreeClusterBlock(n)) {
                        continue;
                    }
                    if (((dqTail - dqHead) & DEQUE_MASK) >= DEQUE_CAP - 32) {
                        SWEEP_ANCHORED.addAll(BFS_CLUSTER);
                        return false;
                    }
                    DEQUE_BUF[dqTail] = k;
                    dqTail = (dqTail + 1) & DEQUE_MASK;
                    BFS_CLUSTER.add(k);
                }
            }
        }
        if (dqHead != dqTail) {
            SWEEP_ANCHORED.addAll(BFS_CLUSTER);
            return false;
        }
        BlockState air = Blocks.AIR.defaultBlockState();
        int removed = 0;
        long[] tmpMask = {0L};
        for (int ci = 0; ci < BFS_CLUSTER.size(); ci++) {
            long ck = BFS_CLUSTER.getLong(ci);
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(ck)) continue;
            int rx = BlockPos.getX(ck), ry = BlockPos.getY(ck), rz = BlockPos.getZ(ck);
            if (!includeFootprint && isProtected(rx, rz)) continue;
            int rcx = rx >> 4, rcz = rz >> 4;
            net.minecraft.world.level.chunk.LevelChunk rLc = level.getChunkSource().getChunkNow(rcx, rcz);
            if (rLc != null) {
                long rChunkKey = rLc.getPos().toLong();
                tmpMask[0] = dirtyMasks.getOrDefault(rChunkKey, 0L);
                if (setPaletteBlockInChunk(level, rLc, rx, ry, rz, air, tmpMask)) {
                    removed++;
                }
                // T304 : purger aussi immediatement tout tapis Blocks.SNOW qui reposait sur cette feuille flottante !
                if (ry + 1 < level.getMaxBuildHeight() - 1
                        && rLc.getBlockState(m.set(rx, ry + 1, rz)).is(Blocks.SNOW)
                        && (PASTED_OCCUPIED.isEmpty() || !PASTED_OCCUPIED.contains(BlockPos.asLong(rx, ry + 1, rz)))) {
                    setPaletteBlockInChunk(level, rLc, rx, ry + 1, rz, air, tmpMask);
                }
                if (tmpMask[0] != 0L) dirtyMasks.put(rChunkKey, tmpMask[0]);
            } else {
                level.setBlock(m.set(rx, ry, rz), air, FAST_FLAG);
                removed++;
            }
        }
        if (removed > 0) {
            SWEPT_NAT.addAndGet(removed);
            SWEPT.addAndGet(removed);
        }
        return true;
    }

    /** Vrai pour tout ce que le balayage a le droit de retirer s'il flotte. */
    private static boolean isSweepableNatural(BlockState s) {
        return isSurfaceDecor(s) || isLooseSurface(s)
                || s.is(Blocks.GLOW_LICHEN) || s.is(Blocks.HANGING_ROOTS)
                || s.is(Blocks.MOSS_CARPET) || s.is(Blocks.LILY_PAD)
                || s.is(Blocks.BIG_DRIPLEAF) || s.is(Blocks.BIG_DRIPLEAF_STEM)
                || s.is(Blocks.SMALL_DRIPLEAF) || s.is(Blocks.ROOTED_DIRT);
    }

    /**
     * Un decor naturel tient-il debout ? Support vertical direct, ou -- pour les
     * lianes, le lichen et les racines -- un bloc plein sur une FACE
     * (accroche laterale legitime sur une paroi).
     */
    private static boolean hasNaturalSupport(ServerLevel level, ChunkAccess chunk, BlockPos.MutableBlockPos mut,
                                             int x, int y, int z, BlockState s) {
        long belowKey = BlockPos.asLong(x, y - 1, z);
        if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(belowKey)) return true;
        BlockState below = readBlock(level, chunk, mut, x, y - 1, z);
        if (!below.isAir() && below.blocksMotion()) {
            if (!isSurfaceDecor(below)) return true;
            if (SWEEP_ANCHORED.contains(belowKey) && (!isTreeClusterBlock(s) || isTreeClusterBlock(below))) {
                return true;
            }
        }
        boolean lateral = s.getBlock() instanceof net.minecraft.world.level.block.VineBlock
                || s.is(Blocks.GLOW_LICHEN) || s.is(Blocks.HANGING_ROOTS)
                || s.getBlock() instanceof net.minecraft.world.level.block.GrowingPlantBlock;
        if (!lateral) return false;
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
            int nx = x + d.getStepX(), ny = y + d.getStepY(), nz = z + d.getStepZ();
            long nk = BlockPos.asLong(nx, ny, nz);
            if (!PASTED_OCCUPIED.isEmpty() && PASTED_OCCUPIED.contains(nk)) return true;
            ChunkAccess nChunk = deepluckyblock.util.SafeSurface.chunkFor(level, nx >> 4, nz >> 4);
            if (nChunk == null) return true;
            BlockState n = readBlock(level, nChunk, mut, nx, ny, nz);
            if (!n.isAir() && n.blocksMotion() && !isSurfaceDecor(n)) return true;
        }
        return false;
    }
}
