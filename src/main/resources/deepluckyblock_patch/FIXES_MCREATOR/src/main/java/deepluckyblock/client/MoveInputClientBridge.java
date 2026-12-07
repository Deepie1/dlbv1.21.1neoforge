package deepluckyblock.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * T556-MOVEMENT-INPUT : annonce au serveur les touches de deplacement du joueur.
 *
 * POURQUOI CE FICHIER EXISTE
 *
 * Le serveur ne connait pas xxa/zza : seules la position et la rotation lui
 * arrivent, par paquets. Il ne peut donc pas deduire si le joueur avance ou se
 * deplace de cote. Tant que la vitesse laterale etait calculee sur le serveur a
 * partir de getDeltaMovement(), elle valait toujours faux -- et l'enchantement
 * Esquive Laterale ne changeait rien, quel que soit son niveau, y compris 200.
 * Verifie en jeu.
 *
 * Ce fichier envoie les touches brutes (xxa lateral, zza avant/arriere) au
 * serveur, qui applique alors la meme regle que le client :
 *
 *   - lateral seul              -> bonus entier ;
 *   - lateral + avant/arriere   -> moitie du bonus ;
 *   - avant ou arriere seuls    -> aucun bonus.
 *
 * Envoi volontairement pauvre : toutes les 2 ticks, et seulement si une valeur
 * a change (ou si le silence dure 20 ticks, pour couvrir une perte de paquet).
 * Aucun enchantement n'est teste ici : un client qui ne connait pas l'objet
 * porte par le joueur doit quand meme annoncer ses touches, sinon le serveur
 * resterait muet devant un joueur pourtant bien equipe.
 */
@EventBusSubscriber(modid = "deep_lucky_block", value = Dist.CLIENT)
public final class MoveInputClientBridge {

    private static float lastXxa = Float.NaN;
    private static float lastZza = Float.NaN;
    private static long lastSentTick = Long.MIN_VALUE;

    private MoveInputClientBridge() {
    }

    @SubscribeEvent
    public static void onClientTickPre(ClientTickEvent.Pre event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || minecraft.level == null) {
            // Hors du monde : on oublie tout, sinon la premiere comparaison apres
            // reconnexion se ferait contre les valeurs d'une session morte.
            lastXxa = Float.NaN;
            lastZza = Float.NaN;
            lastSentTick = Long.MIN_VALUE;
            return;
        }

        long tick = player.tickCount;
        // Une trame sur deux : les touches ne changent pas plus vite, et le
        // serveur n'a pas besoin d'une precision a la trame.
        if (lastSentTick != Long.MIN_VALUE && tick - lastSentTick < 2L) return;

        float xxa = player.xxa;
        float zza = player.zza;
        boolean changed = Float.compare(xxa, lastXxa) != 0 || Float.compare(zza, lastZza) != 0;
        boolean silence = lastSentTick == Long.MIN_VALUE || tick - lastSentTick >= 20L;
        if (!changed && !silence) return;

        lastXxa = xxa;
        lastZza = zza;
        lastSentTick = tick;
        PacketDistributor.sendToServer(new deepluckyblock.network.DeepPayloads.MoveInputMessage(xxa, zza));
    }
}
