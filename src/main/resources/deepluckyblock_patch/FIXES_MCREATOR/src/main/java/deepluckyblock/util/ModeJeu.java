package deepluckyblock.util;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;

/**
 * T509 : SOLO OU SERVEUR ? LA QUESTION QUE LE MOD NE POSAIT JAMAIS.
 *
 * <p>Consigne dev (29/11, en jeu, verbatim) : « c'est etrange : notre jeu reagis
 * comme si on etait sur un serveur, alors que la on est en solo, pourquoi ?? »
 * puis « faudrait mettre une guard qui verrifie si on se connecte sur un serveur,
 * et la se mettre en mode serveur, et si on est en solo laisser en solo ».
 *
 * <p>IL AVAIT RAISON, ET LE MOD N'AVAIT AUCUNE GARDE : {@code isDedicatedServer}
 * n'apparaissait NULLE PART dans les 224 sources. Toute la chaine etait ecrite
 * pour un serveur dedie -- budgets en temps REEL, mainmise permanente sur les
 * chunks, relances de chargement -- et tournait telle quelle en solo, ou l'un
 * des invariants du serveur est faux :
 *
 * <p><b>En solo, le jeu se MET EN PAUSE.</b> Menu, alt-tab, inventaire ouvert
 * en solo : les ticks s'arretent. Le temps reel, lui, continue. Or tous les
 * budgets de la chaine ({@code FIXWATER_PHASE_BUDGET_MS},
 * {@code DRESS_RETRY_HARD_DEADLINE_MS}, {@code HOLD_TIMEOUT_MS}) se mesurent
 * avec {@code System.currentTimeMillis()} : pendant une pause, ils brulent sans
 * qu'une seule colonne soit traitee. Un chantier de deux minutes peut donc
 * depasser son budget « de lui-meme » et s'arreter sur une emprise a moitie
 * faite -- ce que le joueur voit comme « le sud n'est pas fini ».
 *
 * <p>SUR UN SERVEUR DEDIE, la pause n'existe pas : le monde tourne en
 * permanence. Le temps de jeu y est donc rigoureusement equivalent au temps
 * reel, et rien ne change pour lui.
 *
 * <p>D'OU LA REGLE : en solo on mesure en TEMPS DE JEU (les ticks), sur serveur
 * dedie en temps reel. Une seule formule, honnete dans les deux cas : le temps
 * de jeu ne compte que le temps ou le monde a REELLEMENT tourne.
 */
public final class ModeJeu {

    private ModeJeu() {}

    /** Vrai en solo (serveur integre), faux sur un serveur dedie. */
    public static boolean estSolo(ServerLevel level) {
        MinecraftServer srv = level == null ? null : level.getServer();
        return srv != null && !srv.isDedicatedServer();
    }

    /** Vrai sur un serveur dedie (ou si l'information manque : on ne devine pas). */
    public static boolean estServeurDedie(ServerLevel level) {
        MinecraftServer srv = level == null ? null : level.getServer();
        return srv != null && srv.isDedicatedServer();
    }

    /**
     * Horloge du chantier, en millisecondes, qui ne compte QUE le temps ou le
     * monde a tourne.
     *
     * <p>En solo on lit le temps de jeu : il s'arrete quand le jeu se met en
     * pause, donc le budget aussi. Sur serveur dedie on lit le temps reel (le
     * temps de jeu y est identique, mais la lecture directe evite toute
     * surprise si un administrateur gele le monde).
     *
     * <p>Les deux valeurs de retour sont comparables entre elles : ce sont des
     * millisecondes depuis un point de depart, pas des instants absolus.
     */
    public static long maintenantMs(ServerLevel level) {
        if (estSolo(level)) return level.getGameTime() * 50L;   // 20 ticks/s
        return System.currentTimeMillis();
    }
}
