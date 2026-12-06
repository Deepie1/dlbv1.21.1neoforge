package deepluckyblock.enchantments;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/**
 * T556-LATERAL-TRUTH : une seule definition de << deplacement lateral >>.
 *
 * Avant cette classe, trois tests differents decidaient si un joueur se
 * deplacait lateralement, et deux d'entre eux etaient faux :
 *
 *   - le serveur (Esquive Laterale, Jeu de Jambes Evasif) comparait le vecteur
 *     de DEPLACEMENT au regard : Math.abs(dot) < 0.72. Or marcher en arriere
 *     donne exactement le meme resultat qu'un pas de cote (dot = -1), donc le
 *     bonus se declenchait aussi en reculant, alors que la description promet
 *     du lateral ;
 *   - le client (lueur d'armure) testait Math.abs(player.xxa) > 0.35 : un
 *     simple appui lateral, meme en glissant contre un mur, allumait la piece
 *     sans qu'un deplacement reel ait lieu. C'est la lueur sans effet constatee
 *     en jeu : le client s'allumait, le serveur n'appliquait rien.
 *
 * La regle ci-dessous ne lit QUE des grandeurs presentes des deux cotes :
 * la vitesse reelle et l'orientation du regard. Pas de touche clavier, donc
 * aucun risque de valoir zero sur un serveur dedie.
 *
 * On decompose la vitesse horizontale selon le regard :
 *
 *   avant  = projection sur la direction du regard ;
 *   lateral = projection perpendiculaire.
 *
 * Trois conditions, et elles suffisent :
 *
 *   1. une vitesse horizontale reelle ;
 *   2. pas de recul : un avant nettement negatif est une marche arriere, quel
 *      que soit le lateral -- c'est exactement ce que l'ancien test laissait
 *      passer ;
 *   3. le lateral domine l'avant : une diagonale avant-gauche reste de
 *      l'avance, seul un deplacement franchement de cote compte.
 *
 * Client et serveur calculent la meme chose sur les memes donnees, donc la
 * lueur ne peut plus briller pendant que le bonus vaut zero.
 */
public final class LateralMotion {

    /** Vitesse horizontale minimale pour parler de deplacement (blocs/tick). */
    private static final double MIN_HORIZONTAL_SPEED = 0.02;
    /** En dessous, la composante avant est consideree comme un recul franc. */
    private static final double MAX_BACKWARD_COMPONENT = -0.01;
    /** Sous cette longueur, le regard horizontal n'est pas exploitable. */
    private static final double MIN_LOOK_LENGTH = 1.0E-4;

    private LateralMotion() {
    }

    /**
     * Vrai si le joueur se deplace lateralement par rapport a son regard :
     * pas de cote franc, pas de diagonale dominee par l'avant, jamais en
     * marche arriere.
     */
    public static boolean isStrafing(Player player) {
        if (player == null) return false;

        Vec3 movement = player.getDeltaMovement();
        double speed = Math.sqrt(movement.x * movement.x + movement.z * movement.z);
        if (speed <= MIN_HORIZONTAL_SPEED) return false;

        Vec3 look = player.getLookAngle();
        double lookLength = Math.sqrt(look.x * look.x + look.z * look.z);
        if (lookLength < MIN_LOOK_LENGTH) return false;
        double axisX = look.x / lookLength;
        double axisZ = look.z / lookLength;

        // Composante le long du regard (positive = avance, negative = recul).
        double forward = movement.x * axisX + movement.z * axisZ;
        // Composante perpendiculaire, en valeur absolue (le cote n'importe pas).
        double lateral = Math.abs(-movement.x * axisZ + movement.z * axisX);

        if (forward < MAX_BACKWARD_COMPONENT) return false;
        return lateral > Math.abs(forward);
    }
}
