package deepluckyblock.client;

/**
 * T557 : une seule question, posee depuis le code serveur sans le nommer.
 *
 * <p>La sonde de tick vit dans {@code DeepLuckyBlockMod}, chargee sur un serveur
 * dedie ou la classe {@code net.minecraft.client.Minecraft} n'existe pas. La
 * referencer directement la-bas, meme derriere un test de distribution, expose
 * la classe a une verification de lien.
 *
 * <p>Mesure du run du 7/12 : la sonde annoncait « pire intervalle 44 313 ms »
 * pour un jeu simplement laisse le menu ouvert, alors que vanilla ne comptait
 * que 3 ralentissements reels de plus d'une seconde. La garde corrige la mesure ;
 * cette classe lui donne le moyen de la poser sans dependre du client.
 */
public final class LagProbeClientState {

    private LagProbeClientState() {
    }

    /** Vrai si un ecran est ouvert : menu, inventaire, ecran de mort, pause. */
    public static boolean screenOpen() {
        try {
            net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
            return mc != null && mc.screen != null;
        } catch (Throwable ignored) {
            return false;
        }
    }
}
