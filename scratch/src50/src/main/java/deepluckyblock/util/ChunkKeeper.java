package deepluckyblock.util;

import com.mojang.logging.LogUtils;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * MAINTIENT LES CHUNKS D'UNE ZONE EN MEMOIRE PENDANT TOUT LE PIPELINE.
 *
 * <p>POURQUOI (constate en test dedie, 19-20/09) : les passes de terrain
 * (prepZone, carve, decorate, smooth, eau, decors) lisent et ecrivent des blocs
 * avec {@code level.getBlockState()/setBlock()}. Or, en 1.21.1, ces appels
 * <b>chargent et generent le chunk si besoin, de facon synchrone, sur le thread
 * serveur</b> (voir {@code Level.getChunk(x, z)} qui appelle
 * {@code getChunk(x, z, ChunkStatus.FULL, true)}). Consequence mesuree : quand la
 * zone d'une structure n'est plus en memoire -- ce qui arrive des que la
 * structure est loin du joueur, ou simplement quelques dizaines de secondes
 * apres un pre-chargement, les tickets temporaires du chunk system ayant
 * expire --, la premiere colonne touchee relance une generation complete.
 * Un seul tick a alors pris 60,05 s (watchdog : "A single server tick took
 * 60.05 seconds"), puis les passes rampaient (cleanupZone : 30 589 colonnes en
 * 171 000 ms).
 *
 * <p>CORRECTIF EN DEUX PARTIES :
 * <ol>
 *   <li>le pre-chargement de la zone (deja etale) est <b>epingle</b> : des que
 *       des chunks sont en memoire, un ticket est pose dessus pour qu'ils ne
 *       soient plus decharges tant que le pipeline travaille ;</li>
 *   <li>les tickets sont poses <b>progressivement</b> (quelques chunks par
 *       tick, uniquement ceux deja charges), jamais en une salve : une salve de
 *       tickets PORTAL demandant d'un coup 21x21 chunks a provoque exactement le
 *       meme gel de 60 s (verifie en test).</li>
 * </ol>
 *
 * <p>Le type de ticket utilise est {@code TicketType.PORTAL} : c'est un ticket
 * VANILLA, d'une duree de 300 ticks (15 s) qui se libere tout seul. Aucun etat
 * persistant n'est ecrit dans le monde (contrairement a {@code setChunkForced}
 * qui enregistre les chunks forces dans level.dat) : si le serveur s'arrete
 * brutalement, les chunks se dechargent normalement, sans rien laisser derriere.
 * Le maintien est rafraichi toutes les 5 s par {@link #keep(ServerLevel)} tant
 * que la zone est active, et la zone est relachee apres 10 s sans appel.
 */
public final class ChunkKeeper {

    private static final Logger LOGGER = LogUtils.getLogger();

    /**
     * DEBIT DU PRE-CHARGEMENT, adapte au nombre de coeurs disponibles.
     *
     * <p>Mesure du 20/09 (everest sur zone jamais generee, bac a sable 2 vCPU) :
     * 169 chunks en 22 s avec 4 demandes/tick et 4 en vol. Ce debit est
     * volontairement PRUDENT depuis l'origine (une salve de tickets avait gele
     * le serveur), mais il plafonne le pre-chargement : sur une machine a 8-16
     * coeurs, les generations peuvent tourner beaucoup plus en parallele sans
     * bloquer le thread serveur, puisque les demandes passent par
     * {@code getChunkFuture} (NON bloquant). On suit donc le nombre de coeurs,
     * en gardant les memes bornes basses qu'avant sur une petite machine.
     *
     * <p>Les TICKETS (PIN_PER_TICK) restent volontairement bas : c'est leur pose
     * en salve qui avait provoque un gel, pas les demandes asynchrones.
     */
    private static final int CPUS = Math.max(2, Runtime.getRuntime().availableProcessors());
    /**
     * T46 : DEMANDES DE CHARGEMENT PAR TICK.
     *
     * <p>Mesure en jeu du 23/09 (Crimson Lake, 783 chunks a generer) : avec
     * 4-16 demandes/tick et surtout une demande limitee a la TETE de la liste,
     * le moteur ne livrait qu'1 a 2 chunks par 30 s (24 minutes sans finir).
     * Les demandes passent par {@code getChunkFuture} (NON bloquant) : c'est la
     * generation elle-meme qui est parallele, ici on ne fait que la declencher.
     * On dimensionne donc le debit sur les coeurs, avec des bornes hautes mais
     * saines (le gel historique venait des generations SYNCHRONES, pas de ca).
     */
    // T76 : ANTI-GEL. 24 demandes/tick et 48 chunks en vol laissaient le
    // generateur distancer le thread principal : les chunks s'empilaient en
    // attente d'application (statut FULL, main thread) et le tick suivant payait
    // tout le retard d'un coup. Mesure : 12 979 ms de gel in-game, 3439 ms et
    // 2675 ms en bac a sable avec 6/tick. On borne donc ce qui est EN VOL, pas
    // ce qui est genere. Reglable par -Ddlb.requestPerTick=N.
    // T76b : 1 demande/tick et 2 chunks en vol. Mesure du palier intermediaire
    // (2/tick, 2 en vol) : pire tick de pre-chargement 3439 ms -> 1602 ms et
    // pre-chargement 7,5 s -> 6,5 s, donc mieux sur les DEUX tableaux. Or le
    // cout par chunk applique reste de l'ordre de plusieurs centaines de ms :
    // c'est le nombre de chunks APPLIQUES dans un tick qu'il faut ramener a 1
    // pour ne plus jamais depasser la seconde. Le debit n'en souffre pas : la
    // generation est parallele, on ne fait que lisser la LIVRAISON.
    // T169 : le commentaire T76b disait bien « 1 demande/tick », mais le défaut
    // était resté accidentellement à 8. Le log réel confirme la conséquence :
    // 8 livraisons ont produit un tick de 7821 ms lors de la première structure.
    // T176 : les chunks déjà FULL ne doivent pas attendre 8 à 14 ticks juste
    // pour recevoir leur ticket. Cette latence artificielle dominait les runs
    // (99 chunks annoncés prêts, puis 24/48/72/96). La génération reste limitée
    // séparément; seuls les tickets bon marché sont posés en une vague.
    // T302-B : soumission non bloquante (getChunkFuture) relevée à 24/tick (plafond 32)
    // pour alimenter les workers sans attendre 9 ticks de soumission à vide sur 99 chunks.
    // T302-B/J : 8 demandes/tick et 20 en vol avec BACKGROUND_EXECUTOR elargi a CPUS (2 workers sur 2 vCPU
    // au lieu d'1 seul dans Util.makeExecutor = availableProcessors()-1) : double le debit worldgen tout en
    // etalant les promotions ChunkStatus.FULL sur plusieurs ticks (< 600 ms/tick, regle R8).
    // T304-PERF : soumission concentrique cadencee (safetyRadius -> x0,6 -> emprise -> prepZone)
    // sans inonder l'anneau externe avant les 16 chunks centraux, avec pool background >= 4 threads.
    private static final int REQUEST_PER_TICK = Math.max(12, Math.min(24, Integer.getInteger("dlb.requestPerTick", CPUS * 6)));
    /**
     * T506 : relances maximales d'un chunk EPINGLE qui n'est plus en memoire.
     *
     * <p>20 relances, une par tour de rattrapage (2 s), soit ~40 s d'efforts avant
     * de declarer le chunk perdu. En dessous, on abandonnerait une generation
     * lente (mesure : plusieurs secondes par chunk sur le lac du dev) ; au-dela,
     * on masquerait une vraie perte derriere une attente sans fin.
     */
    private static final int MAX_RELANCE_PAR_CHUNK = 20;
    private static int savedBgParallelism = -1;
    private static final int PIN_PER_TICK = 256;
    /**
     * Demandes de chargement asynchrones EN VOL, tout au plus.
     *
     * <p>T50 : plafond resserre (48 au lieu de 192). Mesure en bac a sable : un
     * pre-chauffage qui lache 750 demandes d'un coup fait gonfler la memoire du
     * serveur jusqu'a l'OOM avant la fin du pipeline. Les 48 premiers chunks
     * suffisent a sature les coeurs (chacun dure quelques dizaines de ms) : le
     * debit reste de plusieurs centaines de chunks par minute, sans risque.
     */
    // T304-PERF : 24-36 en vol respecte l'ordre concentrique Chebyshev sans affamer l'emprise centrale.
    private static final int MAX_IN_FLIGHT = Math.max(20, Math.min(36, Integer.getInteger("dlb.maxInFlight", CPUS * 10)));
    /** Le maintien est rafraichi tous les 5 s (le ticket PORTAL dure 15 s). */
    private static final int REFRESH_TICKS = 100;
    /** T66 : intervalle des re-demandes forcees pour les chunks toujours absents (5 s). */
    private static final int RETRY_TICKS = 100;
    /** Zone relachee apres 10 s sans nouvel appel a keep(). */
    private static final int GRACE_TICKS = 200;
    /**
     * Duree MAXIMALE pendant laquelle une zone reste epinglee, meme sans
     * nouvel appel (garde-fou : pipeline casse en cours de route).
     *
     * C'est ce delai qui remplace l'ancienne "grace de 10 s" : entre la fin du
     * pre-chargement et le paste, puis entre le paste et le decorate, il peut
     * s'ecouler MINUTES sans qu'aucune passe n'appelle keep(). Avec l'ancienne
     * grace, la zone etait relachee au milieu du pipeline, les chunks se
     * dechargeaient, et les passes suivantes sautaient leurs colonnes (mesure
     * en jeu : « fixWaterNearStructure : 13708 colonnes sautees (chunk absent) »
     * sur 34452, soit 40 % de la zone non traitee).
     */
    private static final long HOLD_TIMEOUT_MS = 600_000L;
    /** T53 : nombre de tickets rendus au chunk system par tick lors d'une liberation. */
    private static final int TICKET_DRAIN_PER_TICK = 96;
    /** Niveaux dont la zone est rafraichie automatiquement (une tache par niveau). */
    private static final java.util.Set<ServerLevel> TICKING =
            java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());
    /** Garde-fou : on n'epingle jamais plus de chunks que ca par zone. */
    private static final int MAX_PINNED = 4096;

    private static final class Zone {
        final ServerLevel level;
        int cx0, cz0, cx1, cz1;
        long lastRefresh, activeUntil, holdStartMs;
        /** T507 : date du dernier appel a keep(), toutes passes confondues. */
        long lastKeepCallMs;
        int requested;
        long lastWorkTick = Long.MIN_VALUE;
        /**
         * T53 : demandes EN VOL. Compteur ATOMIQUE : il etait incremente sur le thread serveur
         * et decremente par le callback du chunk system (autre thread). Sur un int nu, des
         * decrements pouvaient se perdre : le compteur restait haut, le budget tombait a 0 et le
         * pre-chargement S'ARRETAIT (bug silencieux : plus aucune demande, sans erreur).
         */
        final java.util.concurrent.atomic.AtomicInteger inFlight = new java.util.concurrent.atomic.AtomicInteger();
        final java.util.Set<ChunkPos> activeRequests = new java.util.HashSet<>();
        int refreshCursor;   // T53 : position du rafraichissement de tickets (round-robin)
        int retryCursor;     // T66 : position de la re-demande des chunks absents (round-robin)
        long lastRetry;      // T66 : derniere salve de re-demandes
        /**
         * T501 : TEMOIN DE PROGRES DU CHARGEMENT.
         *
         * <p>Le run du 28/11 a montre la finition declarant « 6258 colonnes NON
         * HABILLEES » en une douzaine de tours de 2 s, alors que ces chunks
         * etaient toujours en generation : le rattrapage comptait ses TOURS, pas
         * le travail du chargeur. Un pipeline ne doit plus jamais conclure « rien
         * n'arrivera » pendant que le keeper progresse encore : il lit ces deux
         * compteurs, et n'abandonne que lorsque le monde est reellement au repos.
         */
        long lastProgressMs;     // T501 : date du dernier chunk epingle ou demande
        long progressSerial;     // T501 : nombre de chunks entres en memoire (monotone)
        /** T46 : false pendant un PRE-CHAUFFAGE -- on demande la generation sans
         *  epingler (sinon 750 chunks seraient gardes en RAM avant meme que le
         *  pipeline ne commence). Les chunks restent alors dans `pending`
         *  jusqu'a ce qu'un pipeline normal les epingle. */
        boolean pinEnabled = true;
        final List<ChunkPos> pending = new ArrayList<>();
        final List<ChunkPos> pinned = new ArrayList<>();
        /**
         * T506 : relances deja emises par chunk epingle absent.
         *
         * <p>Redemander sans compter, c'est remplacer un abandon premature par une
         * attente sans fin : le rattrapage ne conclurait plus jamais. Un chunk a
         * donc un budget de relances ; epuise, il est declare perdu et le journal
         * le dit. « Ca arrive encore » et « c'est perdu » restent deux choses
         * distinctes.
         */
        final java.util.Map<ChunkPos, Integer> relances = new java.util.HashMap<>();

        Zone(ServerLevel level) { this.level = level; }
    }

    /** Une zone par niveau (toutes les structures passent par le thread serveur). */
    private static final Map<ServerLevel, Zone> ZONES = new IdentityHashMap<>();

    private ChunkKeeper() {}

    /**
     * Installe (une seule fois par niveau) une tache recurrente qui rafraichit
     * les tickets et poursuit l'epinglage, meme quand aucune passe de terrain
     * n'appelle {@link #keep(ServerLevel)} (typiquement pendant le paste).
     */
    private static void ensureTicker(ServerLevel level) {
        if (!TICKING.add(level)) return;
        Zone z0 = ZONES.get(level);
        int delay = (z0 != null && !z0.pending.isEmpty()) ? 1 : REFRESH_TICKS; // T302-B : pompe chaque tick tant que pending != vide
        deepluckyblock.procedures.TestProcedure.schedule(level,
                deepluckyblock.procedures.TestProcedure.currentTick(level) + delay, () -> {
                    TICKING.remove(level);
                    if (!ZONES.containsKey(level)) return;
                    keep(level, false);   // T507 : la pompe ne s'auto-rearme pas le garde-fou
                    if (ZONES.containsKey(level)) ensureTicker(level);
                });
    }

    /**
     * Declare (ou etend) la zone a maintenir en memoire pour le niveau donne.
     * A appeler des le debut du pipeline et a chaque tranche de travail.
     */
    public static void track(ServerLevel level, BlockPos min, BlockPos max) {
        track(level, min, max, true);
    }

    /**
     * T235 : REMPlace la zone tenue au lieu de l'etendre. track() ETENDAIT a chaque
     * candidat retenu par la recherche (union de tous les candidats d'une meme
     * generation) : mesure en jeu (log du 11/10, dragon, monde neuf) : les echecs
     * successifs de verification (zones aquatiques / fantomes) laissaient leurs
     * chunks epingles et leurs demandes de generation -- 383 puis 818 chunks
     * epingles, 1842 puis 2510 demandes en file, et le dernier candidat valide
     * attendait mines dans la tempete de generation d'elles-memes (prepZone =
     * 147 s, paste affame = 156 s, total commande -> fin = 216 s au lieu de
     * < 60 s). Desormais chaque NOUVEAU candidat remplace le precedent : seule
     * l'emprise utile reste tenue, et le monde genere 20 chunks par candidat au
     * lieu de l'union de tous les candidats jamais essaies. Voir aussi :
     * notifyGenerationAborted qui relache TOUJOURS la zone et le plan de zone
     * SafeSurface, quel que soit le point de sortie du pipeline.
     */
    public static void trackReplacing(ServerLevel level, BlockPos min, BlockPos max) {
        Zone z = ZONES.get(level);
        if (z != null) release(level);
        track(level, min, max);
    }

    /**
     * T46 : PRE-CHAUFFAGE -- demande la generation d'une zone SANS la garder en
     * memoire. Utilise pendant les 60 s d'annonce de l'evenement : la generation
     * (le vrai cout) se fait pendant que le joueur attend, mais on n'epingle pas
     * 700+ chunks d'avance ; le pipeline les rechargera (depuis le disque, tres
     * rapide) quand il commencera.
     */
    public static void warmOnly(ServerLevel level, BlockPos min, BlockPos max) {
        track(level, min, max, false);
    }

    private static void boostBgParallelism() {
        try {
            if (net.minecraft.Util.backgroundExecutor() instanceof java.util.concurrent.ForkJoinPool fjp) {
                int target = Math.max(4, CPUS);
                int cur = fjp.getParallelism();
                if (cur < target) {
                    if (savedBgParallelism < 0) savedBgParallelism = cur;
                    fjp.setParallelism(target);
                }
            }
        } catch (Throwable ignored) { }
    }

    private static void restoreBgParallelism() {
        try {
            if (savedBgParallelism > 0 && ZONES.isEmpty()
                    && net.minecraft.Util.backgroundExecutor() instanceof java.util.concurrent.ForkJoinPool fjp) {
                fjp.setParallelism(savedBgParallelism);
                savedBgParallelism = -1;
            }
        } catch (Throwable ignored) { }
    }

    public static void track(ServerLevel level, BlockPos min, BlockPos max, boolean pin) {
        if (level == null || min == null || max == null) return;
        boostBgParallelism(); // T302-J : utilise les 2 vCPU pendant le chargement asynchrone de la zone
        Zone z = ZONES.get(level);
        if (z == null) {
            z = new Zone(level);
            z.pinEnabled = pin;          // T46
            ZONES.put(level, z);
            z.cx0 = min.getX() >> 4; z.cx1 = max.getX() >> 4;
            z.cz0 = min.getZ() >> 4; z.cz1 = max.getZ() >> 4;
            fillPending(z);
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-CHUNKS] zone {} -> {} tenue en memoire pendant le pipeline ({} chunks)",
                    min.toShortString(), max.toShortString(), z.pending.size());
            // T10 : ouvre la fenetre d'edition (chute de blocs + fluides
            // neutralises dans la zone) en meme temps que le maintien memoire.
            deepluckyblock.util.TerrainEditClamp.start(level,
                    min.getX(), Math.max(min.getY() - 64, level.getMinBuildHeight()), min.getZ(),
                    max.getX(), Math.min(max.getY() + 64, level.getMaxBuildHeight() - 1), max.getZ());
        } else {
            z.pinEnabled = pin;          // T46 : un pipeline normal reactive le maintien
            int cx0 = min.getX() >> 4, cx1 = max.getX() >> 4;
            int cz0 = min.getZ() >> 4, cz1 = max.getZ() >> 4;
            if (cx0 < z.cx0 || cz0 < z.cz0 || cx1 > z.cx1 || cz1 > z.cz1) {
                z.cx0 = Math.min(z.cx0, cx0); z.cx1 = Math.max(z.cx1, cx1);
                z.cz0 = Math.min(z.cz0, cz0); z.cz1 = Math.max(z.cz1, cz1);
                fillPending(z);
                deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-CHUNKS] zone etendue : {} chunks a maintenir", z.pending.size());
            }
        }
        // Avancement du depot : un rapport de temps en temps seulement.
        z.activeUntil = level.getGameTime() + GRACE_TICKS;
        z.holdStartMs = z.holdStartMs == 0L ? deepluckyblock.util.ModeJeu.maintenantMs(level) : z.holdStartMs;
        z.lastKeepCallMs = deepluckyblock.util.ModeJeu.maintenantMs(level);   // T507 : track() est un appel vivant
        // Rafraichissement AUTONOME : la zone est maintenue pendant TOUT le
        // pipeline (prepZone -> paste -> decorate), meme quand aucune passe ne
        // tourne. Sans ca, les tickets PORTAL (15 s) expiraient pendant un paste
        // de 30 s et les chunks se dechargeaient sous les passes suivantes.
        if (level.getServer() != null && level.getServer().isSameThread()) {
            keep(level); // T302-B : soumet la 1re salve des le tick 0 sans attendre la reprise a +4 ticks
        }
        ensureTicker(level);
    }

    /**
     * A appeler a chaque tranche de travail (tick) : demande le chargement de
     * quelques chunks pas encore en memoire, epingle ceux qui le sont, et
     * rafraichit les tickets toutes les 5 s.
     */
    /**
     * T232 : true si le chunk appartient au rectangle de la zone epinglee du
     * niveau. Cheville de l'accord sanitaire avec SafeSurface : quand la zone
     * est epinglee ici, SafeSurface ne retire plus son ticket async sur ces
     * chunks (fin de la roue de hamster "charge -> decharge -> regenere"
     * mesuree en lab devant l'emprise finale, cause du « rien ne spawn »).
     */
    public static boolean coversChunk(ServerLevel level, int cx, int cz) {
        Zone z = ZONES.get(level);
        return z != null && cx >= z.cx0 && cx <= z.cx1 && cz >= z.cz0 && cz <= z.cz1;
    }

    /**
     * T282 (consigne client 18/10 : « direct apres les smooths proceder a la
     * neige avant de refermer les chunks exterieurs ») : bornes BLOCS du
     * rectangle effectivement tenu ({x0, z0, x1, z1}, ou {@code null} si rien
     * n'est epingle). Le sweep-neige final balaie AU MINIMUM ce rectangle —
     * c'est la fenetre que les smooths ont ouverte — avant la liberation.
     */
    public static int[] zoneBlockBounds(ServerLevel level) {
        Zone z = ZONES.get(level);
        if (z == null) return null;
        return new int[]{ z.cx0 << 4, z.cz0 << 4, (z.cx1 << 4) + 15, (z.cz1 << 4) + 15 };
    }

    public static void keep(ServerLevel level) {
        keep(level, true);
    }

    /**
     * T507 : {@code preuveDeVie == false} pour la pompe autonome (ensureTicker).
     *
     * <p>Le garde-fou de duree doit distinguer « le pipeline travaille encore »
     * de « la pompe se parle a elle-meme ». Si le ticker rearmait le compte, le
     * garde-fou ne pourrait plus jamais se declencher et une zone orphelinee
     * resterait epinglee pour toujours ; s'il ne le rearmer pas, il retrouve son
     * sens premier (pipeline casse -> on rend les chunks) sans jamais couper un
     * chantier vivant, qui rappelle keep() a chaque tranche.
     */
    private static void keep(ServerLevel level, boolean preuveDeVie) {
        Zone z = ZONES.get(level);
        if (z == null) return;
        long now = level.getGameTime();
        // T507 : un appel de keep() est une PREUVE DE VIE, meme s'il tombe dans un
        // tick deja travaille par une autre passe. Sans cette ligne AVANT le garde
        // ci-dessous, une passe qui appelle keep() toutes les tranches pouvait
        // voir tous ses appels refuses (deja fait dans ce tick) et ne jamais
        // rearmer le garde-fou de duree.
        if (preuveDeVie) z.lastKeepCallMs = deepluckyblock.util.ModeJeu.maintenantMs(level);
        // Multiple terrain passes and the autonomous ticker share one per-tick budget.
        if (z.lastWorkTick == now) return;
        z.lastWorkTick = now;
        // =====================================================================
        // T507 : UNE ZONE TENUE N'EST PAS UNE ZONE ABANDONNEE.
        // =====================================================================
        // Ce garde-fou relachait la zone au bout de 10 minutes de detention
        // TOTALE, sans regarder si le pipeline travaillait encore. Or le
        // pipeline du lac dure bien plus que ca : a 600 s, la zone etait rendue
        // au chunk system au MILIEU du chantier, le ticker autonome s'arretait
        // avec elle (ensureTicker rend la main quand ZONES ne contient plus le
        // niveau), et TOUTES les passes suivantes -- eau, habillage, arbres --
        // demandaient a un keeper vide. Resultat exact du run du 29/11 :
        // « 50408 colonne(s) NON HABILLEES ... (0 en attente, chargeur au
        // repos) », « 549 arbre(s) NON REPLANTES (0 en attente) » et trois
        // phases d'eau a ~0 cellule modifiee pour ~430000 hors chunk. Le
        // journal ne pouvait rien dire : la liberation passait par warn(), qui
        // est muet tant que DebugLog.ENABLED est faux.
        //
        // CE QUI EXPLIQUE AUSSI « SURTOUT AU SUD ». Le joueur etait au nord de
        // l'emprise (z=39, soit le chunk 2) avec une vue de 26 chunks ; le bord
        // sud de la zone tombe vers le chunk 32 -- HORS de portee de ses
        // tickets. La ou ses propres chunks restaient charges, l'habillage
        // trouvait de quoi travailler ; au sud, seul ChunkKeeper tenait les
        // chunks, et c'est la seule partie qui s'est retrouvee nue. Une zone
        // rendue ne fait pas un degat uniforme : elle fait un degat invisible
        // pres du joueur et total au loin -- exactement le symptome rapporte.
        //
        // Le garde-fou garde son sens -- une zone que PLUS PERSONNE n'appelle ne
        // doit pas rester epinglee eternellement -- mais il se mesure desormais
        // depuis le dernier appel REEL a keep(). Un pipeline vivant rappelle
        // keep() a chaque tranche : il rearme le compte sans rien changer, et
        // il ne peut plus voir sa zone disparaitre sous ses pieds.
        // T509 : horloge du chantier (temps de jeu en solo, temps reel sur
        // serveur dedie). Une pause du solo ne fait plus expirer la zone.
        long sinceCall = deepluckyblock.util.ModeJeu.maintenantMs(level) - z.lastKeepCallMs;
        long heldMs = deepluckyblock.util.ModeJeu.maintenantMs(level) - z.holdStartMs;
        if (sinceCall > HOLD_TIMEOUT_MS) {
            deepluckyblock.util.DebugLog.alerte(
                    "[DLB-CHUNKS] zone tenue en memoire depuis {} s sans le moindre appel a keep() "
                            + "-- personne ne la demande plus, relachee par garde-fou ({} chunks). "
                            + "Si le chantier etait encore en cours, c'est que la passe s'est arretee.",
                    heldMs / 1000, z.pinned.size());
            release(level);
            return;
        }

        // 1) demandes de chargement asynchrones (jamais bloquant), petit debit.
        // On ne demande QUE le nombre de chunks autorise par le debit choisi :
        // getChunkFuture est idempotent (un chunk deja demande rend le meme
        // future), donc les tetes de liste non encore chargees sont simplement
        // redemandees au tick suivant -- aucun travail de generation en double.
        // T46 : DEMANDE REPARTIE SUR TOUTE LA ZONE (round-robin).
        // Avant, on ne demandait que la TETE de la liste : un chunk de tete qui
        // traine bloquait TOUTES les autres demandes, donc la generation restait
        // serie (mesure : 2 chunks / 30 s sur 783 a generer). En balayant la
        // liste entiere, le moteur recoit des dizaines de generations en
        // parallele -- exactement ce qu'il sait faire.
        // T65 : garde-fou anti-fuite du compteur d'appels en vol (un compteur fausse a la hausse
        // arrete TOUTES les demandes : plus aucun chunk ne se charge et le pipeline attend sa
        // zone indefiniment).
        if (z.inFlight.get() > MAX_IN_FLIGHT * 2) {
            deepluckyblock.util.DebugLog.warn(LOGGER, "[DLB-CHUNKS] compteur d'appels en vol incoherent ({}) -- remis a zero (garde-fou T65)",
                    z.inFlight.get());
            z.inFlight.set(0);
        }
        int budget = Math.min(REQUEST_PER_TICK, MAX_IN_FLIGHT - z.inFlight.get());
        if (budget > 0 && !z.pending.isEmpty()) {
            int n = z.pending.size();
            // Removal from pending used to shift the round-robin cursor past chunks
            // that had never been requested. Scan the compact spatial queue instead;
            // loaded or in-flight entries must not consume a submission slot.
            int submitted = 0;
            for (int i = 0; i < n && submitted < budget; i++) {
                ChunkPos cp = z.pending.get(i);
                // T301-B (extension ChunkKeeper) : passer par SafeSurface.loaded() et
                // JAMAIS par getChunkSource().getChunkNow() brut sur un chunk PENDING,
                // sinon ServerChunkCache.getChunkNow bloque dans managedBlock(future::isDone)
                // (tick de 8,8 s a 20,8 s mesure dans « pre-chargement des chunks »).
                if (z.activeRequests.contains(cp)
                        || SafeSurface.loaded(level, cp.x, cp.z)) continue;
                z.activeRequests.add(cp);
                submitted++;
                z.requested++;
                z.lastProgressMs = deepluckyblock.util.ModeJeu.maintenantMs(level);   // T501 : une demande est un progres
                // T60 : la demande passe par SafeSurface, qui tient le registre PENDING/READY.
                // Sans ca, les chunks demandes ici etaient "en vol" du point de vue du registre :
                // une lecture de terrain croyait le chunk jamais demande et interrogeait la
                // source, qui ATTENDAIT la fin de la generation (7,7 ms par lecture mesurees,
                // 17 s pour une grille de 2 209 cellules).
                z.inFlight.incrementAndGet();
                deepluckyblock.util.SafeSurface.requestThen(level, cp.x, cp.z, () -> {
                    z.activeRequests.remove(cp);
                    z.inFlight.decrementAndGet();
                });
            }
        }

        // 1bis) T66 : RETENTE periodiquement les chunks toujours absents (toutes les 5 s). Une
        // demande peut se perdre (future termine sans le chunk, chunk decharge juste apres sa
        // generation) : sans nouvelle tentative, ces chunks ne reviennent JAMAIS et la zone ne
        // se complete jamais. Mesure : 48 chunks sur 144 restaient absents indefiniment.
        if (now - z.lastRetry >= RETRY_TICKS && !z.pending.isEmpty()) {
            z.lastRetry = now;
            int n = z.pending.size();
            if (z.retryCursor >= n) z.retryCursor = 0;
            int tries = Math.min(REQUEST_PER_TICK, n);
            for (int i = 0; i < tries; i++) {
                ChunkPos cp = z.pending.get(z.retryCursor);
                z.retryCursor = (z.retryCursor + 1) % n;
                if (SafeSurface.loaded(level, cp.x, cp.z)) continue; // T301-B
                deepluckyblock.util.SafeSurface.reRequest(level, cp.x, cp.z);
            }
        }

        // 2) on epingle (ticket PORTAL) les chunks deja charges qui ne le sont pas encore.
        int pinnedNow = 0;
        if (!z.pinEnabled) return;   // T46 : pre-chauffage -> generation seule
        Iterator<ChunkPos> it = z.pending.iterator();
        while (it.hasNext() && pinnedNow < PIN_PER_TICK && z.pinned.size() < MAX_PINNED) {
            ChunkPos cp = it.next();
            ChunkAccess chunk = SafeSurface.chunkFor(level, cp.x, cp.z); // T301-B : jamais de managedBlock sur PENDING
            if (chunk == null || !SafeSurface.isReallyGenerated(chunk)) continue;
            it.remove();
            z.pinned.add(cp);
            z.progressSerial++;                              // T501 : un chunk de plus en memoire
            z.lastProgressMs = deepluckyblock.util.ModeJeu.maintenantMs(level);    // T501
            try {
                level.getChunkSource().addRegionTicket(TicketType.PORTAL, cp, 0, cp.getWorldPosition());
                pinnedNow++;
            } catch (Throwable t) {
                z.pinned.remove(cp);
            }
        }
        if (pinnedNow > 0 && (z.pending.isEmpty() || z.pinned.size() % 24 == 0)) {
            deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-CHUNKS] {}/{} chunks epingles (maintien en memoire){}",
                    z.pinned.size(), z.pinned.size() + z.pending.size(),
                    z.pending.isEmpty() ? " -- zone complete" : "");
        }

        // 3) rafraichissement des tickets (le ticket PORTAL vit 300 ticks / 15 s).
        // T53 : PAR TRANCHES, dimensionnees sur le temps ecoule, de sorte qu'un tour complet
        // dure ~150 ticks (7,5 s) quel que soit le rythme des appels. AVANT : les 616 tickets
        // etaient retires et reposes d'un coup toutes les 5 s -- 1232 operations de scheduling
        // du chunk system dans un seul tick, a l'origine de micro-freezes reguliers.
        if (!z.pinned.isEmpty()) {
            int n = z.pinned.size();
            long dt = Math.max(1L, now - z.lastRefresh);
            int need = (int) Math.min(Math.ceil(n * (dt / 150.0)) + 1L, Math.max(1, n / 8));
            for (int k = 0; k < need; k++) {
                if (z.refreshCursor >= n) z.refreshCursor = 0;
                ChunkPos cp = z.pinned.get(z.refreshCursor++);
                try {
                    // Re-adding the same ticket refreshes its creation tick in place.
                    // Removing it first needlessly invalidates both distance trackers.
                    level.getChunkSource().addRegionTicket(TicketType.PORTAL, cp, 0, cp.getWorldPosition());
                } catch (Throwable ignored) { }
            }
            z.lastRefresh = now;
        }
    }

    /**
     * T506 : REDEMANDER NOS CHUNKS EPINGLES QUI SONT SORTIS DE MEMOIRE.
     *
     * <p>LE DEFAUT, mesure sur le run du 29/11 : la repeinture a rendu la main en
     * annoncant « 42960 colonne(s) NON HABILLEES ... z 384..527, le chargeur est
     * au repos depuis plus de 20 s (0 en attente) ». « 0 en attente » etait vrai
     * et c'etait le probleme : dans {@link #keep}, les demandes ne partent que
     * pour les chunks encore dans {@code pending}, c'est-a-dire pour ceux qui
     * n'ont JAMAIS ete epingles. Un chunk epingle puis evince de la memoire --
     * j'ai vu le fragment z 384..527 (4 chunks sur 12) puis z 391..527 (2 sur 7)
     * ; une region de 4 chunks d'un coup, ce qui ressemble au lot de pipeline
     * vanilla -- n'etait plus jamais redemande par personne. Il restait dans
     * {@code pinned}, son ticket etait re-arme toutes les 5 s, mais le ticket
     * seul ne RE-GENERE pas un chunk absent : il le maintient une fois revenu.
     * La zone se declarait donc « au repos » alors qu'il lui manquait des chunks,
     * et le rattrapage -- qui a raison de croire le keeper -- concluait.
     *
     * <p>CORRECTIF : un chunk epingle absent de la memoire est redemande. On
     * utilise {@link SafeSurface#requestThen} (et non {@code reRequest}) pour
     * que le compteur d'appels en vol soit rendu a la fin, comme pour toutes les
     * autres demandes de cette classe.
     *
     * @return nombre de chunks redemandes
     */
    public static int reRequestMissingPinned(ServerLevel level) {
        Zone z = ZONES.get(level);
        if (z == null || z.pinned.isEmpty()) return 0;
        int n = z.pinned.size();
        int budget = Math.min(REQUEST_PER_TICK, Math.max(0, MAX_IN_FLIGHT - z.inFlight.get()));
        if (budget <= 0) return 0;
        int relances = 0;
        for (int i = 0; i < n && relances < budget; i++) {
            if (z.refreshCursor >= n) z.refreshCursor = 0;
            ChunkPos cp = z.pinned.get(z.refreshCursor);
            if (z.activeRequests.contains(cp) || SafeSurface.loaded(level, cp.x, cp.z)) {
                z.relances.remove(cp);        // T506 : revenu, le compteur repart a zero
                z.refreshCursor = (z.refreshCursor + 1) % n;
                continue;
            }
            int deja = z.relances.getOrDefault(cp, 0);
            if (deja >= MAX_RELANCE_PAR_CHUNK) {
                z.refreshCursor = (z.refreshCursor + 1) % n;
                continue;                     // T506 : budget epuise, on ne s'acharne plus
            }
            z.relances.put(cp, deja + 1);
            z.activeRequests.add(cp);
            z.inFlight.incrementAndGet();
            z.lastProgressMs = deepluckyblock.util.ModeJeu.maintenantMs(level);   // T501 : une relance est un progres
            SafeSurface.requestThen(level, cp.x, cp.z, () -> {
                z.activeRequests.remove(cp);
                z.inFlight.decrementAndGet();
            });
            relances++;
            z.refreshCursor = (z.refreshCursor + 1) % n;
        }
        return relances;
    }

    /**
     * Retain a liquid frontier chunk without generating the rectangular area between
     * unrelated frontier points. Base bounds remain unchanged: a later track() can
     * still expand the full rectangular terrain zone normally. Server thread only.
     */
    public static boolean trackAdditionalChunk(ServerLevel level, int cx, int cz) {
        Zone z = ZONES.get(level);
        ChunkPos cp = new ChunkPos(cx, cz);
        if (z == null) {
            track(level, cp.getWorldPosition(), cp.getWorldPosition());
            return true;
        }
        if (z.pinned.contains(cp) || z.pending.contains(cp)) return false;
        z.pending.add(cp);
        return true;
    }

    /**
     * T501 : LE CHARGEUR PROGRESSE-T-IL ENCORE ?
     *
     * <p>Repond a la seule question qui compte pour un rattrapage : « est-ce que
     * quelque chose arrive encore, ou le monde est-il au repos ? ». Mesure du run
     * du 28/11 : la repeinture a abandonne 6258 colonnes du sud en 12 tours de 2 s
     * pendant que ChunkKeeper pompait encore ces chunks. Un compteur de TOURS ne
     * peut pas voir ca ; une date de dernier progres, si.
     *
     * <p>Definition du progres, volontairement large : un chunk de la zone est
     * entre en memoire (compteur monotone), OU une demande a ete emise depuis
     * moins de {@code quietMs} millisecondes. Le second terme compte parce que la
     * generation d'un chunk de lac prend plusieurs secondes : entre deux arrivees,
     * le compteur ne bouge pas alors que le travail est en cours.
     *
     * @param quietMs duree de silence acceptee avant de conclure au repos
     * @return true tant que le chargeur travaille encore
     */
    public static boolean progressing(ServerLevel level, long quietMs) {
        Zone z = ZONES.get(level);
        if (z == null) return false;
        if (!z.pending.isEmpty()) return true;                    // des chunks manquent encore
        // T506 : un chunk EPINGLE sorti de memoire est un manque que `pending` ne
        // voit pas (il n'y est plus depuis l'epinglage). Sans cette ligne, la zone
        // se declarait « au repos » avec des chunks absents -- voir
        // reRequestMissingPinned. On exclut ceux dont le budget de relance est
        // epuise : eux ne viendront plus, l'attente doit cesser.
        if (missingPinnedCount(level) > lostPinnedCount(level)) return true;
        long silence = deepluckyblock.util.ModeJeu.maintenantMs(level) - z.lastProgressMs;
        return z.progressSerial > 0L && silence < Math.max(1L, quietMs);
    }

    /**
     * T506 : y a-t-il des chunks EPINGLES qui ne sont plus en memoire ?
     *
     * <p>Sans cette question, « le chargeur est au repos » et « des chunks de la
     * zone manquent » pouvaient etre vrais EN MEME TEMPS -- c'est exactement ce
     * que le run du 29/11 a imprime (« 0 en attente, chargeur au repos » sous
     * 42960 colonnes non habillees). Un rattrapage ne doit jamais conclure sur
     * un faux repos : il lit cette methode avec {@link #progressing}.
     */
    public static int missingPinnedCount(ServerLevel level) {
        Zone z = ZONES.get(level);
        if (z == null || z.pinned.isEmpty()) return 0;
        int n = z.pinned.size();
        int manquants = 0;
        for (int i = 0; i < n; i++) {
            ChunkPos cp = z.pinned.get(i);
            if (!SafeSurface.loaded(level, cp.x, cp.z)) manquants++;
        }
        return manquants;
    }

    /**
     * T506 : chunks epingles absents DONT LE BUDGET DE RELANCE EST EPUISE.
     *
     * <p>C'est la seule reponse honnete a « est-ce que ca arrive encore ? ». Tant
     * que ce compte est nul, la zone n'est pas au repos : elle attend des chunks
     * qu'on redemande. Des qu'il est non nul, ces chunks ne viendront pas, et le
     * pipeline doit le dire au lieu d'attendre un progres qui n'aura pas lieu.
     */
    public static int lostPinnedCount(ServerLevel level) {
        Zone z = ZONES.get(level);
        if (z == null || z.pinned.isEmpty()) return 0;
        int perdus = 0;
        for (int i = 0; i < z.pinned.size(); i++) {
            ChunkPos cp = z.pinned.get(i);
            if (!SafeSurface.loaded(level, cp.x, cp.z)
                    && z.relances.getOrDefault(cp, 0) >= MAX_RELANCE_PAR_CHUNK) perdus++;
        }
        return perdus;
    }

    /** T501 : chunks de la zone encore absents (0 si aucune zone tenue). */
    public static int pendingCount(ServerLevel level) {
        Zone z = ZONES.get(level);
        return z == null ? 0 : z.pending.size();
    }

    /** Vrai si une zone est actuellement tenue pour ce niveau. */
    public static boolean held(ServerLevel level) {
        return level != null && ZONES.containsKey(level);
    }

    // ---- T523 : de quoi mesurer ce que la fermeture doit attendre ----

    /**
     * T532 : LE MOD DOIT RENDRE SES CHUNKS AVANT QUE LA SAUVEGARDE COMMENCE.
     *
     * <p>Le 1er/12, a la croix : « chunks epingles 604 sur 3 dimension(s), zone
     * tenue OUI », puis un silencieux de 17 s avant la premiere ligne de
     * sauvegarde et 29 216 ms en tout. Le mod retenait donc activement 604
     * chunks que le jeu devait ecrire un par un.
     *
     * <p>Ce n'est pas une fuite : c'est une zone vivante interrompue par la
     * fermeture. Mais a l'arret, personne ne viendra la finir. La rendre
     * franchement est la seule reponse honnete, et c'est exactement ce que le
     * garde-fou de duree fait deja au bout de dix minutes -- on applique la meme
     * decision, tout de suite, au bon moment.
     *
     * @return le nombre de chunks rendus au chunk system
     */
    public static int rendreTout(String pourquoi) {
        int total = 0;
        for (java.util.Map.Entry<ServerLevel, Zone> e : new java.util.ArrayList<>(ZONES.entrySet())) {
            total += Math.max(0, e.getValue().pinned.size());
            release(e.getKey());
        }
        if (total > 0) {
            LOGGER.info("[DLB-CHUNKS] {} chunk(s) rendus au chunk system avant l'arret ({})",
                    total, pourquoi);
        }
        return total;
    }

    /**
     * Nombre de chunks que le mod maintient en memoire par un ticket pour ce
     * niveau. C'est le travail que la sauvegarde de fin doit attendre.
     */
    public static int pinnedCount(ServerLevel level) {
        Zone z = ZONES.get(level);
        return z == null ? 0 : z.pinned.size();
    }

    /**
     * T528 : CE CHUNK REVIENDRA-T-IL UN JOUR ?
     *
     * <p>Une passe qui n'a pas pu lire une cellule doit savoir si c'est un retard
     * ou une impossibilite. Jusqu'ici elle ne pouvait pas : elle traitait tout
     * angle mort comme un retard et se declarait INCOMPLETE -- y compris sur
     * l'anneau exterieur d'un rayon de 300, que le serveur ne chargera jamais.
     *
     * <p>Vrai si le chunk est dans la zone tenue (il est demande ou le sera),
     * donc si l'angle mort peut se refermer. Faux s'il n'est suivi par personne :
     * attendre ne changera rien, il faut aller voir AILLEURS -- dans les chunks
     * charges -- et ne plus rien promettre sur celui-la.
     */
    public static boolean chunkSeraCharge(ServerLevel level, int cx, int cz) {
        Zone z = ZONES.get(level);
        if (z == null) return false;
        return cx >= z.cx0 && cx <= z.cx1 && cz >= z.cz0 && cz <= z.cz1;
    }

    /** Vrai si au moins une zone est tenue, toutes dimensions confondues. */
    public static boolean heldAny() {
        return !ZONES.isEmpty();
    }

    // ---- T525 : le parallelisme elargi a-t-il ete rendu ? ----

    /** Taille actuelle du pool de fond du jeu, -1 si inconnue. */
    public static int parallelismeActuel() {
        try {
            if (net.minecraft.Util.backgroundExecutor() instanceof java.util.concurrent.ForkJoinPool fjp) {
                return fjp.getParallelism();
            }
        } catch (Throwable ignored) { }
        return -1;
    }

    /**
     * Vrai si le mod n'a plus aucune raison de garder le pool elargi, c'est-a-dire
     * si aucune zone n'est tenue et qu'aucune valeur n'est encore retenue.
     */
    public static boolean parallelismeRendu() {
        return ZONES.isEmpty() && savedBgParallelism < 0;
    }

    /** Chargements de chunks encore en vol, toutes dimensions confondues. */
    public static int inFlightCount() {
        int n = 0;
        for (Zone z : ZONES.values()) n += Math.max(0, z.inFlight.get());
        return n;
    }

    /** Libere les tickets de la zone du niveau (fin de pipeline). */
    public static void release(ServerLevel level) {
        Zone z = ZONES.remove(level);
        restoreBgParallelism();
        deepluckyblock.util.TerrainEditClamp.stop(level, "fin de pipeline");
        if (z == null) return;
        int total = z.pinned.size();
        // T53 : retrait PAR TRANCHES (un retrait de 616 tickets dans un meme tick fait
        // recalculer tout le scheduling du chunk system d'un coup). Les tickets restants
        // expirent de toute facon seuls au bout de 15 s.
        drainTickets(level, z.pinned);
        deepluckyblock.util.DebugLog.info(LOGGER, "[DLB-CHUNKS] zone relachee ({} chunks rendus au chunk system, en tranches)", total);
    }

    /**
     * Vrai si TOUS les chunks de la zone sont deja en memoire et generes.
     * C'est le "portillon" utilise avant les phases lourdes : une phase ne
     * demarre que quand sa zone est prete, ce qui garantit qu'aucun
     * {@code getBlockState()} de la phase ne declenchera de generation.
     */
    public static boolean zoneLoaded(ServerLevel level, BlockPos min, BlockPos max) {
        if (level == null || min == null || max == null) return true;
        for (int cx = min.getX() >> 4; cx <= max.getX() >> 4; cx++) {
            for (int cz = min.getZ() >> 4; cz <= max.getZ() >> 4; cz++) {
                ChunkAccess chunk = SafeSurface.chunkFor(level, cx, cz); // T301-B
                if (chunk == null || !SafeSurface.isReallyGenerated(chunk)) return false;
            }
        }
        return true;
    }

    /**
     * Vrai si la zone suivie pour ce niveau est entierement en memoire (tous les
     * chunks demandes ont ete epingles), ou s'il n'y a aucune zone suivie.
     * C'est le portillon generique : tant qu'il est faux, les passes de terrain
     * peuvent se reporter -- plutot que de toucher un chunk absent et de
     * declencher une generation bloquante.
     */
    public static boolean zoneComplete(ServerLevel level) {
        Zone z = ZONES.get(level);
        return z == null || z.pending.isEmpty();
    }

    /** Diagnostic lisible dans les logs. */
    public static String stats(ServerLevel level) {
        Zone z = ZONES.get(level);
        if (z == null) return "aucune zone suivie";
        return "zone " + z.cx0 + "," + z.cz0 + " -> " + z.cx1 + "," + z.cz1
                + " : " + z.pinned.size() + " chunks epingles, " + z.pending.size()
                + " en attente, " + z.requested + " demandes de chargement";
    }

    /**
     * T53 : rend les tickets d'une liste au chunk system, par tranches de
     * {@link #TICKET_DRAIN_PER_TICK} tickets par tick (jamais une salve).
     */
    private static void drainTickets(ServerLevel level, List<ChunkPos> list) {
        int n = 0;
        Iterator<ChunkPos> it = list.iterator();
        while (it.hasNext() && n < TICKET_DRAIN_PER_TICK) {
            ChunkPos cp = it.next();
            it.remove();
            n++;
            try {
                level.getChunkSource().removeRegionTicket(TicketType.PORTAL, cp, 0, cp.getWorldPosition());
            } catch (Throwable ignored) { }
        }
        if (!list.isEmpty()) {
            deepluckyblock.procedures.TestProcedure.schedule(level,
                    deepluckyblock.procedures.TestProcedure.currentTick(level) + 1,
                    () -> drainTickets(level, list));
        }
    }

    private static void fillPending(Zone z) {
        // T53 : appartenance en HashSet (l'ancien `contains` sur les deux listes etait en
        // O(n) par chunk, soit ~380 000 comparaisons pour la zone du lac, et 16 millions
        // si la zone atteignait le plafond de 4096 chunks).
        java.util.Set<ChunkPos> known = new java.util.HashSet<>(z.pinned);
        known.addAll(z.pending);
        // Grow a compact region from the center. Long strips make each wave
        // expose a large new world-generation dependency border. Tile sorting
        // changes only order: coverage, request limits and pinning stay identical.
        // T302-B : ordre concentrique exact par anneaux de Chebyshev depuis le centre :
        // débloque dans l'ordre exact safetyRadius -> x0,6 -> emprise -> couronne prepZone
        // sans qu'aucun chunk de bord retarde l'emprise centrale.
        final int midX2 = z.cx0 + z.cx1;
        final int midZ2 = z.cz0 + z.cz1;
        List<ChunkPos> added = new ArrayList<>();
        for (int cx = z.cx0; cx <= z.cx1; cx++) {
            for (int cz = z.cz0; cz <= z.cz1; cz++) {
                ChunkPos cp = new ChunkPos(cx, cz);
                if (known.add(cp)) added.add(cp);
            }
        }
        added.sort(java.util.Comparator.<ChunkPos>comparingInt(cp ->
                Math.max(Math.abs(cp.x * 2 - midX2), Math.abs(cp.z * 2 - midZ2)))
                .thenComparingInt(cp -> Math.abs(cp.x * 2 - midX2) + Math.abs(cp.z * 2 - midZ2)));
        z.pending.addAll(added);
    }
}
