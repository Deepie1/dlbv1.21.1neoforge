package deepluckyblock.enchantments;

/**
 * T556-MOVEMENT-INPUT : la regle de deplacement lateral, exprimee en TOUCHES.
 *
 * Historique de trois echecs successifs, tous dus a la meme faute : deviner le
 * geste du joueur au lieu de lire son entree.
 *
 *   1er test (serveur) : comparer le vecteur de deplacement au regard. Marcher
 *      en arriere donne le meme resultat qu'un pas de cote, donc le bonus se
 *      declenchait en reculant.
 *   2e test (client) : Math.abs(player.xxa) > 0.35. Correct en apparence, mais
 *      le serveur, lui, ne recevait pas xxa : le bonus qu'il accordait ne
 *      pouvait pas tenir compte de la touche.
 *   3e test (serveur) : la cinematique, getDeltaMovement(). Cote serveur, ce
 *      vecteur n'est PAS le deplacement du joueur : seule sa position arrive,
 *      par paquets. Le test valait donc toujours faux, et la vitesse laterale
 *      ne variait jamais -- constate en jeu jusqu'au niveau 200.
 *
 * Regle retenue, dictee par le comportement attendu de l'enchantement :
 *
 *   - touche laterale seule (ou avec l'avant, meme appui)   -> lateral franc ;
 *   - touche laterale accompagnee d'une touche avant/arriere -> demi-bonus ;
 *   - aucune touche laterale (avant, arriere, immobile)      -> aucun bonus.
 *
 * xxa et zza sont les entrees brutes du joueur : droites/gauches et
 * avant/arriere. Elles valent exactement la meme chose des deux cotes quand on
 * les lit sur le corps concerne (joueuse locale cote client, joueur du serveur
 * renseigne par ses paquets cote serveur).
 */
public final class LateralMotion {

    /** En dessous, la touche n'est pas consideree comme tenue. */
    private static final float PRESSED = 0.30f;

    /** Force du bonus lateral : franc, diminue de moitie, ou nul. */
    public enum Intent {
        NONE(0.0),
        /** Lateral + avant, ou lateral + arriere : la moitie du bonus. */
        HALF(0.5),
        /** Lateral seul, ou lateral dominant : le bonus entier. */
        FULL(1.0);

        private final double factor;

        Intent(double factor) {
            this.factor = factor;
        }

        /** Multiplicateur a appliquer au bonus nominal de l'enchantement. */
        public double factor() {
            return factor;
        }
    }

    private LateralMotion() {
    }

    /**
     * Intentions de deplacement deduites des seules touches du joueur.
     *
     * @param xxa entree laterale (droites/gauches), signee
     * @param zza entree avant/arriere, signee
     */
    public static Intent intent(float xxa, float zza) {
        float lateral = Math.abs(xxa);
        float forward = Math.abs(zza);
        // Aucune touche laterale : avancer, reculer ou rester immobile ne doit
        // rien declencher. C'est la demande explicite de l'enchantement.
        if (lateral < PRESSED) return Intent.NONE;
        // Lateral accompagne d'un avant ou d'un arriere : demi-bonus.
        if (forward >= PRESSED) return Intent.HALF;
        return Intent.FULL;
    }

    /** Raccourci : vrai des qu'une touche laterale est tenue avec un bonus > 0. */
    public static boolean isLateral(Intent intent) {
        return intent != Intent.NONE;
    }
}
