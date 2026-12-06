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
 * La regle ci-dessous utilise les ENTREES du joueur (xxa : droites/gauches,
 * zza : avant/arriere, disponibles des deux cotes), exige un deplacement
 * effectif, et refuse la marche arriere :
 *
 *   - |entree laterale| strictement superieure a |entree avant/arriere| ;
 *   - deploiement horizontal reel de la vitesse ;
 *   - pas de recul pur (zza < 0 et xxa quasi nulle).
 *
 * Une seule source de verite, donc la lueur et l'effet ne peuvent plus se
 * contredire.
 */
public final class LateralMotion {

    /** En dessous, on considere qu'aucune touche de direction n'est tenue. */
    private static final float INPUT_DEADZONE = 0.30f;
    /** Vitesse horizontale minimale pour parler de deplacement (blocs/tick). */
    private static final double MIN_HORIZONTAL_SPEED = 0.02;

    private LateralMotion() {
    }

    /**
     * Vrai si le joueur se deplace lateralement par rapport a son regard :
     * pas de cote franc, pas de diagonale dominee par l'avant, jamais en
     * marche arriere.
     */
    public static boolean isStrafing(Player player) {
        if (player == null) return false;
        float strafe = Math.abs(player.xxa);
        float forward = Math.abs(player.zza);
        if (strafe <= INPUT_DEADZONE) return false;
        // Le lateral doit dominer : une diagonale avant-gauche reste de
        // l'avance, seule une diagonale tiree vers le cote compte.
        if (strafe <= forward) return false;
        // Recul pur : zza negatif et pas d'entree laterale notable.
        if (player.zza < 0f && strafe <= forward) return false;
        Vec3 mv = player.getDeltaMovement();
        double horizontal = Math.sqrt(mv.x * mv.x + mv.z * mv.z);
        return horizontal > MIN_HORIZONTAL_SPEED;
    }
}
