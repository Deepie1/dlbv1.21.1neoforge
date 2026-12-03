package deepluckyblock;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import net.minecraft.server.TickTask;

import java.util.function.Supplier;
import java.util.function.Function;
import java.util.function.BiConsumer;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.Queue;
import java.util.PriorityQueue;
import java.util.Comparator;

import it.unimi.dsi.fastutil.ints.IntObjectPair;
import it.unimi.dsi.fastutil.ints.IntObjectImmutablePair;

import deepluckyblock.init.DeepLuckyBlockModTabs;
import deepluckyblock.init.DeepLuckyBlockModItems;
import deepluckyblock.init.DeepLuckyBlockModEntities;
import deepluckyblock.init.DeepLuckyBlockModBlocks;
import deepluckyblock.network.DeepPayloads;

/*
 * PORT 1.20.1 (Forge) -> 1.21.1 (NeoForge).
 *
 *  Changements majeurs :
 *   - @Mod constructor : (FMLJavaModLoadingContext) -> (IEventBus modBus, ModContainer)
 *   - net.minecraftforge.* -> net.neoforged.* (imports)
 *   - MinecraftForge.EVENT_BUS -> NeoForge.EVENT_BUS
 *   - context.registerConfig(...) -> modContainer.registerConfig(...)
 *   - ServerTickEvent.Post (phase END) -> ServerTickEvent.Post
 *   - SidedThreadGroups (supprimé dans NeoForge) -> Thread.isMainThread()
 *   - SimpleChannel/NetworkRegistry -> DeepPayloads (PayloadRegistrar)
 */
@Mod("deep_lucky_block")
public class DeepLuckyBlockMod {
	public static final Logger LOGGER = LogManager.getLogger(DeepLuckyBlockMod.class);
	public static final String MODID = "deep_lucky_block";

	public DeepLuckyBlockMod(IEventBus modBus, ModContainer modContainer) {
		// Start of user code block mod constructor
		// End of user code block mod constructor
		// FIX CRITIQUE (rapporté en jeu, captures d'écran "When on Legs"/
		// "When on Body" -- "+7 Armor" PUIS "+6 Armor" affichés l'un sous
		// l'autre au lieu d'une seule ligne "+13 Armor" : "je vois encore
		// des doublons de lignes, notamment sur les +x armor", "il y a
		// l'ancienne ligne, + notre nouvelle") : CAUSE RACINE confirmée --
		// une pièce d'armure porte PLUSIEURS AttributeModifier DISTINCTS sur
		// le MÊME attribut ARMOR (le bonus vanilla de base du matériau ET,
		// pour chaque enchantement du mod fixe/inconditionnel converti par
		// RealAttributeModifierHandler -- Protection, Divine Protection,
		// Stomach Pouch, Wound Crack... -- un modificateur supplémentaire
		// avec son propre ResourceLocation d'id). Le rendu natif vanilla du
		// tooltip (ItemStack#addAttributeTooltips) affiche PAR DÉFAUT une
		// ligne SÉPARÉE par modificateur trouvé pour un même attribut,
		// jamais un total fusionné -- exactement le "+7/+6 Armor" rapporté
		// (le même bug déjà corrigé pour Attack Damage/Attack Speed dans
		// EnchantmentTooltipFixProcedure#overrideNativeAttackStats, mais qui
		// ne couvre QUE "When in Main Hand", jamais Armor/Armor Toughness/
		// Knockback Resistance de "When on Legs"/"When on Body"). NeoForge
		// fournit un opt-in officiel pour EXACTEMENT ce cas ("Instead of
		// showing '+1 Armor' three times, the tooltip shows '+3 Armor'
		// once") : NeoForgeMod.enableMergedAttributeTooltips(), à appeler
		// une seule fois au constructeur du mod -- fusionne côté rendu
		// TOUTES les lignes de modificateurs identiques par nom/opération
		// pour un même attribut (Armor, Armor Toughness, Knockback
		// Resistance, etc.) en une seule ligne totalisée, sur TOUTES les
		// pièces d'équipement du jeu (vanilla et modées), sans toucher aux
		// vrais AttributeModifier ni à leur valeur réelle en combat.
		net.neoforged.neoforge.common.NeoForgeMod.enableMergedAttributeTooltips();
		NeoForge.EVENT_BUS.register(this);
		// IEventBus bus = context.getModEventBus();  ->  modBus (parametre)
		DeepLuckyBlockModBlocks.REGISTRY.register(modBus);
		DeepLuckyBlockModItems.REGISTRY.register(modBus);
		// FIX v5 : les ArmorMaterial du mod (samouss, lunettes_du_patron) vivent dans un
		// registre SEPARATE (BuiltInRegistries.ARMOR_MATERIAL). Sans ce register(),
		// leurs DeferredHolder restent "unbound" -> crash NPE
		// "Trying to access unbound value: ResourceKey[minecraft:armor_material /
		//  deep_lucky_block:samouss]" des que un item les lit (tooltip inventaire creative).
		DeepLuckyBlockModItems.ARMOR_MATERIALS.register(modBus);
		DeepLuckyBlockModEntities.REGISTRY.register(modBus);
		DeepLuckyBlockModTabs.REGISTRY.register(modBus);

		// Start of user code block mod init
		// Filet de securite : charge les mixins de compatibilite meme si le
		// reconditionnement MCreator perd l'attribut MixinConfigs du manifeste.
		deepluckyblock.compat.DeepMixinBootstrap.ensureConfigured();
		// Enregistre le BlockEntityType du Deep Lucky Block (canonique, unique).
		deepluckyblock.init.DeepLuckyBlockModBlockEntities.REGISTRY.register(modBus);
		// Enregistre le registre de nos enchantements autonomes Supreme Lucky Block
		deepluckyblock.enchantments.ModEnchantments.register(modBus);
		// Enregistre le sérialiseur de la recette d'infusion de chance du Deep's Lucky Block
		// (PORT 1.21.1 : Registries.RECIPE_SERIALIZER, plus ForgeRegistries)
		deepluckyblock.recipe.DeepLuckyBlockCraftingRecipe.RECIPE_SERIALIZERS.register(modBus);
		// Enregistre les triggers custom d'advancements (PORT 1.21.1 :
		// Registries.TRIGGER_TYPE, plus CriteriaTriggers.register)
		deepluckyblock.advancements.DeepLuckyBlockAdvancementTrigger.TRIGGER_TYPES.register(modBus);
		// FIX v6 : force le chargement ET l'initialisation de la classe
		// DeepLuckyBlockBrokenTrigger — son <clinit> enregistre le trigger
		// "negative_streak" dans TRIGGER_TYPES. Sans ce touch, la classe
		// n'etait chargee qu'a la 1ere mauvaise serie (runtime) : au parse des
		// advancements, "deep_lucky_block:negative_streak" etait "Unknown
		// registry key ... trigger_type" -> l'advancement etait supprime
		// ("Ignored advancement ... it doesn't exist anymore?").
		try {
			Class.forName(deepluckyblock.advancements.DeepLuckyBlockBrokenTrigger.class.getName());
		} catch (ClassNotFoundException ignored) {
			// Impossible : la classe est dans le meme jar.
		}
		// FIX v7 : force le chargement de la procedure d'autofill des coffres
		// (son @EventBusSubscriber enregistre le handler RightClickBlock qui
		// remplit les Lucky Chests ; on ne depend pas du scan d'annotations).
		try {
			Class.forName(deepluckyblock.procedures.LuckyChestAutofillProcedure.class.getName());
		} catch (ClassNotFoundException ignored) {
			// Impossible : la classe est dans le meme jar.
		}
		// Onglet creatif personnalise (survit aux regenerations MCreator - classe non generee)
		deepluckyblock.CustomCreativeTabs.REGISTRY.register(modBus);
		// Items custom (oeuf de Bob) - non regeneres par MCreator
		deepluckyblock.CustomCreativeTabs.ITEMS.register(modBus);

		// CONFIGS : context.registerConfig -> modContainer.registerConfig
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.TillageBootConfig.SPEC, "deep_lucky_block-tillage_boot.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.CoreCollectionConfig.SPEC, "deep_lucky_block-core_collection.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.CropHarvestConfig.Common.SPEC, "deep_lucky_block-crop_harvest.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.OreDetectorConfig.SPEC, "deep_lucky_block-ore_detector.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.RangeFootBlockConfig.SPEC, "deep_lucky_block-range_foot_block.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.TransferConfig.SPEC, "deep_lucky_block-transfer.toml");
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.WeedRemovalConfig.SPEC, "deep_lucky_block-weed_removal.toml");
		// FIX (demande en jeu : prix/gains d'infusion de chance configurables)
		// -- LuckInfusionConfig.SPEC existait deja mais n'etait jamais
		// enregistre aupres du ModContainer, donc le fichier
		// deep_lucky_block-luck_infusion.toml n'etait jamais genere/lu et le
		// multiplicateur global + les overrides par item restaient inactifs.
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.config.LuckInfusionConfig.SPEC, "deep_lucky_block-luck_infusion.toml");
		// Config du drop de Deep Lucky Block (defaut TRUE, desactivable par le modpack LWI Reloaded)
		modContainer.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, deepluckyblock.procedures.SupremeLuckyBlockDropProcedure.DROP_SPEC, "deep_lucky_block-lucky_drop.toml");

		// RESEAU : SimpleChannel -> payloads NeoForge
		// PORT 1.21.1 : payloads enregistrés via RegisterPayloadHandlersEvent (voir DeepPayloads).
		// End of user code block mod init
	}

	// Start of user code block mod methods
	// End of user code block mod methods

	private static final Queue<IntObjectPair<Runnable>> workToBeScheduled = new ConcurrentLinkedQueue<>();
	private static final PriorityQueue<TickTask> workQueue = new PriorityQueue<>(Comparator.comparingInt(TickTask::getTick));

	// SidedThreadGroups.SERVER (Forge) est SUPPRIME dans NeoForge.
	// On ne queue le travail que si on est sur le thread principal (server thread).
	// [1.21.1] Thread.isMainThread() (patch NeoForge) evite : on capture le thread
	// serveur sur le premier tick (plus fiable, aucune dependance au patch).
	private static volatile Thread serverThread;

	public static boolean isServerThread() {
		Thread st = serverThread;
		return st != null && Thread.currentThread() == st;
	}

	public static void queueServerWork(int delay, Runnable action) {
		if (Thread.currentThread() == serverThread)
			workToBeScheduled.add(new IntObjectImmutablePair<>(delay, action));
	}

	@SubscribeEvent
	public void onServerAboutToStart(net.neoforged.neoforge.event.server.ServerAboutToStartEvent event) {
		serverThread = Thread.currentThread();
		deepluckyblock.util.DeepEnchant.rememberServerAccess(event.getServer().registryAccess());
	}

	// ---------------------------------------------------------------------
	// T523 : POURQUOI LA FERMETURE PREND UN TEMPS FOU.
	//
	// Mesure du run du 1er/12 : le dernier rapport de la sonde avant la croix
	// (04:38:18) annoncait encore « replantTrees 662/914 », puis a 04:38:28 la
	// fermeture commence et le journal s'arrete sur « Saving worlds » -- jamais
	// de « All chunks are saved ». Quelque chose empeche la sauvegarde de finir.
	//
	// Je ne veux pas deviner : a la fermeture je publie les deux suspects
	// mesurables, les chunks que le mod epingle et les taches de chargement
	// encore en vol. Si les deux sont a zero au moment de la croix, la cause est
	// ailleurs et je le dirai au lieu d'inventer un correctif.
	// ---------------------------------------------------------------------
	/**
	 * T526 : LAISSER LA JVM SORTIR.
	 *
	 * <p>MESURE DU RUN DU 1er/12 (la plus nette depuis le debut) : le serveur
	 * s'arrete, la sauvegarde se termine (« All dimensions are saved »), puis
	 * plus rien -- ni « ServerStoppedEvent », ni sortie du processus. Le dev a
	 * devant lui un ecran noir qui ne finit pas.
	 *
	 * <p>Un processus Java ne sort pas tant qu'un fil NON-daemon est vivant, et
	 * une tache en file dans un pool peut le retenir. Les pools du mod sont tous
	 * en daemon (verifie), mais Minecraft cree son executeur de sauvegarde en
	 * NORM_PRIORITY via Util.makeExecutor -- et mon ChunkKeeper elargit
	 * Util.backgroundExecutor() pendant les chantiers. Un pool elargi qui garde
	 * des taches en file apres la sauvegarde retient la sortie.
	 *
	 * <p>Cette tache se lance apres l'arret du serveur : elle chronometre, elle
	 * publie, et si des fils non-daemon vivent encore, elle les nomme. C'est la
	 * seule facon de ne plus deviner.
	 */
	/**
	 * T530 : DEUX PHOTOS, PARCE QU'UNE NE TRANCHE PAS.
	 *
	 * <p>Le run du 1er/12 (13:33:25) a montre cinq IO-Worker en TIMED_WAITING sur
	 * {@code Unsafe.park} -- un pool qui attend des taches, donc innocent -- et un
	 * {@code Render thread} ABSENT de la liste des attentes, donc en train de
	 * tourner 13 s apres « Stopping! ». Deux lectures possibles, incompatibles :
	 * il travaille encore, ou il tourne a vide dans une boucle.
	 *
	 * <p>Une photo unique ne peut pas les distinguer. Deux photos a 20 s d'ecart,
	 * si : si le sommet de pile est le meme et que l'etat n'a pas bouge, le fil
	 * est FIGE la. On publie donc les deux, et on compare les sommets.
	 */
	// ---------------------------------------------------------------------
	// T541 : MESURER SANS RIEN ECRIRE, PUIS DECIDER.
	// ---------------------------------------------------------------------
	/**
	 * T541 : TOUT CE QUE LA SONDE APPREND RESTE EN MEMOIRE.
	 *
	 * <p>Le developpeur a signale la faute : depuis T535 le jeu ecrivait un
	 * fichier a CHAQUE fermeture, y compris normale. Un joueur se retrouvait
	 * avec dlb_arret.txt dans son dossier apres avoir simplement quitte le jeu.
	 * C'est inacceptable pour une publication.
	 *
	 * <p>Donc : les lignes s'accumulent ici, en memoire, et le disque n'est
	 * touche QUE si la fermeture depasse SEUIL_ECRITURE_MS. Une fermeture
	 * normale ne laisse rien ; une fermeture anormale laisse exactement le
	 * dossier qui permet de la diagnostiquer.
	 */
	private static final java.util.List<String> MEMOIRE_SONDE =
			java.util.Collections.synchronizedList(new java.util.ArrayList<>());

	/** Au-dela, la fermeture n'est plus normale : le diagnostic s'ecrit. */
	private static final long SEUIL_ECRITURE_MS = 10_000L;

	/**
	 * T541 : DELAI APRES LEQUEL UNE FERMETURE SILENCIEUSE EST TENUE POUR FIGEE.
	 *
	 * <p>Un blocage ne produit plus aucune ligne : le seuil ci-dessus, qui ne
	 * s'evalue qu'a l'arrivee d'une ligne, ne serait donc jamais franchi et le
	 * pire cas -- celui du run 10 -- resterait sans temoin. La veille de
	 * sauvegarde, elle, continue de battre : c'est elle qui tranche au bout de
	 * 30 s. Dans ce cas la le jeu ne se ferme pas, donc le fichier n'est pas un
	 * dechet laisse chez le joueur : c'est le seul temoin qui reste.
	 */
	private static final long ECHEANCE_BLOCAGE_MS = 30_000L;

	/** T541 : instant ou la fermeture sera tenue pour figee (nanoTime). */
	private static volatile long echeanceBlocageNs;

	/** T541 : instant de la derniere ligne produite par la sonde (nanoTime). */
	private static volatile long sondeDerniereLigneNs;

	/** Memoire remplie en permanence ; ecrite seulement si necessaire. */
	private static void memoireSonde(Object msg) {
		try {
			MEMOIRE_SONDE.add(String.valueOf(msg));
		} catch (Throwable ignored) { }
		try {
			// Le seuil est evalue a chaque ligne : des qu'il est franchi, on
			// vide la memoire (donc on ecrit TOUT depuis le debut, pas seulement
			// la fin) et le drapeau reste leve pour la suite.
			if (!deepluckyblock.util.DebugLog.fichierAutorise()
					&& arretDebutNs != 0L
					&& (System.nanoTime() - arretDebutNs) / 1_000_000L > SEUIL_ECRITURE_MS) {
				ecrireMemoireSonde();
			}
		} catch (Throwable ignored) { }
	}

	/**
	 * T541 : vider la memoire dans le fichier, une seule fois, dans l'ordre.
	 * Le drapeau est leve AVANT la premiere ecriture : une mesure qui commence
	 * a s'ecrire ne doit pas s'interrompre au milieu.
	 */
	private static void ecrireMemoireSonde() {
		try {
			deepluckyblock.util.DebugLog.autoriserFichier();
			deepluckyblock.util.DebugLog.traceFichier(
					"=== fermeture anormalement longue : diagnostic conserve ===");
			synchronized (MEMOIRE_SONDE) {
				for (String ligne : MEMOIRE_SONDE) {
					deepluckyblock.util.DebugLog.traceFichier(ligne);
				}
			}
		} catch (Throwable ignored) { }
	}

	private static void auditerSortieProcessus() {
		// T539 : POURQUOI UN FIL NOMME, ET PAS UN POOL NI UN TICK.
		//
		// Historique des mesures, chacune refutee par la suivante :
		//   - T535/T537 : l'audit tournait dans CompletableFuture (pool commun).
		//     Ses releases de 15 s n'ont JAMAIS eu lieu : le pool meurt avec le
		//     jeu. Les photos ne mesuraient donc pas la fermeture.
		//   - T538 : les photos sont passees dans un tick client. Le log du run
		//     12 prouve que la classe EST chargee et abonnee en jeu
		//     (« Subscribing @EventBusSubscriber class ...PhotoDeSortieClient »),
		//     mais aucun tick ClientTickEvent n'est emis pendant Minecraft.stop :
		//     la boucle de fermeture appelle runTick directement. Le tick ne
		//     pouvait donc rien publier, par construction.
		//
		// Ce qui reste vrai, mesure sur les runs 9 et 11 : le pool commun a
		// encore publie a +5 s apres la croix (« a 5 s apres l'arret : 6 fil(s)
		// non-daemon »), et plus rien ensuite. Un fil ordinaire, NON-DAEMON, a
		// donc cinq secondes de vie garanties dans cet etat, et il est le seul
		// moyen de publier a 3 s puis a 20 s.
		//
		// Objection honnete : un fil non-daemon retient la JVM. C'est pourquoi
		// il est BORNE (20 s) et se termine toujours de lui-meme. Il ne peut pas
		// etre la cause d'une fermeture infinie.
		auditesRestants = 2;
		prochainePhoto = 1;
		// T541 : l'echeance du cas fige court des l'ouverture de la fermeture.
		// Si dans 30 s la sauvegarde n'a pas dit qu'elle etait finie, la
		// fermeture est arretee, pas seulement lente -- et on ecrit.
		echeanceBlocageNs = System.nanoTime() + ECHEANCE_BLOCAGE_MS * 1_000_000L;
		sondeDerniereLigneNs = System.nanoTime();
		try {
			Thread t = new Thread(() -> {
				long debut = System.nanoTime();
				memoireSonde("=== audit de sortie : debut"
						+ " (photos a 3 s et 20 s, depuis un fil nomme borne a 20 s) ===");
				// T542 : 25 s, et pas 60. Le fil est daemon : il n'entrave plus la
				// sortie, mais rien ne justifie de le faire durer. Il doit couvrir
				// la photo de 20 s, c'est tout.
				for (int s = 1; s <= 25; s++) {
					try {
						Thread.sleep(1_000L);
					} catch (InterruptedException ie) {
						Thread.currentThread().interrupt();
						memoireSonde(
								"veille : interrompue a " + s + " s");
						return;
					}
					try {
						if ((s == 3 || s == 20) && auditesRestants > 0) {
							photoDeSortieDue();
						}
					} catch (Throwable ignored) { }
					// T541 : LE SEUIL EST AUSSI VERIFIE PAR LE FIL LUI-MEME.
					// memoireSonde() ne peut franchir le seuil que si une ligne est
					// produite apres 10 s. Or le pire cas -- jeu bloque des le debut --
					// n'en produit aucune : rien ne serait ecrit, et le diagnostic
					// manquerait precisement quand il est le plus necessaire.
					// Ce fil tourne, donc il peut trancher sans rien attendre d'autre.
					try {
						if (s >= 4 && !deepluckyblock.util.DebugLog.fichierAutorise()
								&& arretDebutNs != 0L
								&& (System.nanoTime() - arretDebutNs) / 1_000_000L
										> SEUIL_ECRITURE_MS) {
							ecrireMemoireSonde();
						}
					} catch (Throwable ignored) { }
				}
				memoireSonde("veille : fin de sa fenetre de "
						+ ((System.nanoTime() - debut) / 1_000_000L) + " ms");
			}, "DLB-PHOTO-SORTIE");
			// T542 : DAEMON, ET C'EST UNE CORRECTION, PAS UN DETAIL.
			//
			// Le fil etait non-daemon pour avoir cinq secondes de vie garanties.
			// Mesure du run 14 : la photo de 20 s a capturee un « Server thread
			// [WAITING] » -- or il n'est pas bloque : il ATTEND l'ecriture des
			// chunks (CompletableFuture.waitingGet). Une JVM dont un fil non-daemon
			// attend 20 s puis continue de vivre retarde la sortie. Seize secondes
			// de plus par mon propre fil, c'est exactement le defaut que je traque.
			//
			// Daemon, il ne peut plus retenir la JVM. Le prix : il peut etre coupe
			// avec les autres. Ce prix est acceptable, et il est mesure : a 5 s les
			// photos arrivent (runs 13 et 14), et en cas de fermeture normale il
			// n'y a de toute facon rien a diagnostiquer.
			t.setDaemon(true);
			t.start();
		} catch (Throwable e) {
			memoireSonde(
					"audit de sortie : fil impossible a demarrer -- " + e);
		}
	}

	/**
	 * T539 : prendre UNE photo, si son echeance est arrivee.
	 *
	 * <p>Appelee depuis le fil nomme DLB-PHOTO-SORTIE a 3 s puis a 20 s. Chaque
	 * echec est ecrit : une photo qui echoue ne doit pas se confondre avec une
	 * photo qui n'a pas eu lieu.
	 */
	public static void photoDeSortieDue() {
		try {
			java.util.Map<String, String> photo = photographierFils(prochainePhoto - 1);
			String etiquette = prochainePhoto == 1 ? "3 s" : "20 s";
			memoireSonde("photo " + etiquette
					+ " prise : " + photo.size() + " fil(s) non-daemon, etats : " + photo.values());
			if (prochainePhoto == 1) {
				premierePhoto = photo;
			} else if (premierePhoto != null) {
				try {
					String comparaison = comparerFils(premierePhoto, photo);
					memoireSonde(
							"comparaison depuis 3 s : " + comparaison);
				} catch (Throwable t) {
					memoireSonde("comparaison impossible : " + t);
				}
			}
			// T542 : LES DEUX PHOTOS SE COMPARENT. C'est la comparaison qui designe
			// le coupable, pas une photo isolee : au run 14, le Server thread etait
			// innocente a 5 s (« aucun fil BLOQUE ») et RETENANT a 20 s. Sans la
			// comparaison, on ne saurait pas qu'il a change d'etat.
			if (prochainePhoto == 2 && premierePhoto != null) {
				try {
					memoireSonde("comparaison 5 s -> 20 s : "
							+ comparerFils(premierePhoto, photo));
				} catch (Throwable t) {
					memoireSonde("comparaison impossible : " + t);
				}
			}
			auditesRestants--;
			if (auditesRestants <= 0) {
				memoireSonde("audit termine");
			} else {
				prochainePhoto++;
			}
		} catch (Throwable t) {
			memoireSonde("photo de sortie impossible : " + t);
		}
	}

	/**
	 * T540 : TOUTE la photo part dans le fichier, pas seulement son en-tete.
	 *
	 * <p>Run 13 : les sept lignes de la photo n'ont ete ecrites que par le
	 * LOGGER du jeu. Or c'est exactement le logger dont on soupconne qu'il ne
	 * repond plus quand le jeu ne se ferme pas -- et dlb_arret.txt, lui, n'a
	 * jamais recu que l'en-tete. Autrement dit, dans le seul cas qui nous
	 * interesse, les trois lignes qui nomment les fils figes auraient ete
	 * perdues. Une mesure qui ne survit pas au scenario qu'elle mesure ne vaut
	 * rien : c'est le defaut corrige ici, pour la troisieme fois.
	 *
	 * <p>Les placeholders {} sont ceux de SLF4J : on les remplit ici nous-memes
	 * pour que la MEME chaine aille aux deux destinations.
	 */
	private static void signalSortie(String modele, Object... args) {
		String texte = modele;
		try {
			if (args != null) {
				for (Object a : args) {
					int i = texte.indexOf("{}");
					if (i < 0) {
						break;
					}
					texte = texte.substring(0, i) + String.valueOf(a) + texte.substring(i + 2);
				}
			}
		} catch (Throwable ignored) { }
		try {
			LOGGER_SONDE.info(texte);
		} catch (Throwable ignored) { }
		memoireSonde(texte);
	}

	/**
	 * Une photo des fils non-daemon vivants : etat, tri par ce qui peut retenir la
	 * sortie, et pour ceux qui tournent, le sommet de leur pile.
	 *
	 * @return nom du fil -> "etat|sommet de pile", pour la comparaison suivante
	 */
	private static java.util.Map<String, String> photographierFils(int tour) {
		java.util.Set<String> vivants = new java.util.TreeSet<>();
		java.util.Set<String> bloques = new java.util.TreeSet<>();
		java.util.Set<String> actifs = new java.util.TreeSet<>();
		java.util.Set<String> auRepos = new java.util.TreeSet<>();
		java.util.Map<String, String> photo = new java.util.TreeMap<>();
		for (java.util.Map.Entry<Thread, StackTraceElement[]> e
				: Thread.getAllStackTraces().entrySet()) {
			Thread t = e.getKey();
			if (!t.isAlive() || t.isDaemon()
					|| t == Thread.currentThread()
					|| "DestroyJavaVM".equals(t.getName())) {
				continue;
			}
			Thread.State st = t.getState();
			StackTraceElement[] pile = e.getValue();
			String sommet = sommetPile(pile);
			photo.put(t.getName(), st + "|" + sommet);
			vivants.add(t.getName());
			// T529 : TRI PAR CE QUI RETIENT VRAIMENT, pas par « ca attend ».
			//   BLOCKED   : il veut un verrou que quelqu'un tient -- coupable.
			//   WAITING   : attente SANS limite (join, take, park indefini) -- coupable.
			//   NEW       : jamais demarre -- coupable.
			//   RUNNABLE  : il travaille -- a surveiller, on garde sa pile.
			//   TIMED_WAITING : attente BORNEE (pool au repos, sleep) -- innocent.
			if (st == Thread.State.BLOCKED || st == Thread.State.WAITING
					|| st == Thread.State.NEW) {
				bloques.add(t.getName() + " [" + st + "] " + sommet);
			} else if (st == Thread.State.RUNNABLE) {
				actifs.add(t.getName() + " -> " + sommet);
			} else {
				auRepos.add(t.getName());
			}
		}
		String ou = tour == 0 ? "5 s" : "20 s";
		if (vivants.isEmpty()) {
			signalSortie("[DLB-SORTIE] a {} apres l'arret : aucun fil non-daemon vivant",
					ou);
		} else {
			signalSortie("[DLB-SORTIE] a {} apres l'arret : {} fil(s) non-daemon vivant(s) : {}",
					ou, vivants.size(), vivants);
		}
		if (bloques.isEmpty()) {
			signalSortie("[DLB-SORTIE]   aucun fil BLOQUE ni en attente NON BORNEE :"
					+ " rien ne retient la sortie du cote des fils");
		} else {
			signalSortie("[DLB-SORTIE]   RETIENNENT LA SORTIE (verrou tenu, attente sans"
					+ " limite, ou fil jamais demarre) : {}", bloques);
		}
		if (!actifs.isEmpty()) {
			signalSortie("[DLB-SORTIE]   AU TRAVAIL, six frames de leur pile : {}", actifs);
		}
		if (!auRepos.isEmpty()) {
			signalSortie("[DLB-SORTIE]   {} au repos (attente bornee, innocents) : {}",
					auRepos.size(), auRepos);
		}
		signalSortie("[DLB-SORTIE]   parallelisme du chargeur : {}",
				deepluckyblock.util.ChunkKeeper.parallelismeActuel());
		return photo;
	}

	/** Nombre de frames publiees par fil : assez pour nommer un point de blocage. */
	private static final int FRAMES_PUBLIEES = 6;

	/** Les {@value #FRAMES_PUBLIEES} premieres frames d'une pile, sur une ligne. */
	private static String sommetPile(StackTraceElement[] pile) {
		if (pile == null || pile.length == 0) return "pile vide";
		java.lang.StringBuilder sb = new java.lang.StringBuilder();
		int n = Math.min(FRAMES_PUBLIEES, pile.length);
		for (int i = 0; i < n; i++) {
			if (i > 0) sb.append(" < ");
			sb.append(pile[i]);
		}
		if (pile.length > n) sb.append(" < ...");
		return sb.toString();
	}

	/**
	 * Compare deux photos et NOMME les fils dont le sommet de pile n'a pas bouge :
	 * ceux-la ne travaillent pas, ils tournent en rond ou attendent.
	 */
	private static String comparerFils(java.util.Map<String, String> avant,
			java.util.Map<String, String> apres) {
		java.util.Set<String> figes = new java.util.TreeSet<>();
		java.util.Set<String> bouges = new java.util.TreeSet<>();
		for (java.util.Map.Entry<String, String> e : apres.entrySet()) {
			String a = avant.get(e.getKey());
			if (a == null) {
				bouges.add(e.getKey() + " (apparu apres la premiere photo)");
			} else if (a.equals(e.getValue())) {
				figes.add(e.getKey());
			} else {
				bouges.add(e.getKey());
			}
		}
		return (figes.isEmpty() ? "aucun fil fige" : "FIGES sur le meme point : " + figes)
				+ (bouges.isEmpty() ? " ; aucun fil n'a bouge" : " ; ont bouge : " + bouges);
	}

	@SubscribeEvent
	public void onServerStopping(net.neoforged.neoforge.event.server.ServerStoppingEvent event) {
		long t0 = System.nanoTime();
		arretDebutNs = t0;
		// T532 : RENDRE LES CHUNKS AVANT LA SAUVEGARDE, PAS PENDANT.
		// Mesure du 1er/12 : 604 chunks epingles et une zone encore tenue au
		// moment de la croix, puis 17 s de silence avant la premiere ligne de
		// sauvegarde et 29 216 ms en tout. Aucun pipeline ne viendra finir cette
		// zone : on la rend tout de suite, comme le ferait le garde-fou de duree.
		int rendus = 0;
		try {
			rendus = deepluckyblock.util.ChunkKeeper.rendreTout("fermeture demandee");
		} catch (Throwable t) {
			LOGGER_SONDE.warn("[DLB-ARRET] impossible de rendre les chunks : {}", t.toString());
		}
		try {
			java.lang.StringBuilder sb = new java.lang.StringBuilder();
			int epingles = 0;
			int dimensions = 0;
			for (net.minecraft.server.level.ServerLevel lvl : event.getServer().getAllLevels()) {
				dimensions++;
				epingles += deepluckyblock.util.ChunkKeeper.pinnedCount(lvl);
			}
			// T532 : LA SONDE MESURAIT AVANT D'AGIR.
			// Le 1er/12 elle a publie « chunks epingles 604 ... zone tenue OUI »,
			// c'est-a-dire l'etat d'AVANT sa propre liberation -- puis un second
			// enregistrement de zone a eu lieu pendant la sauvegarde, ce qui
			// prouvait que le mod reprenait des chunks APRES l'avoir dit. Un
			// releve publie doit decrire le monde APRES l'action, jamais avant.
			for (net.minecraft.server.level.ServerLevel lvl : event.getServer().getAllLevels()) {
				epingles += deepluckyblock.util.ChunkKeeper.pinnedCount(lvl);
			}
			// T533 : meme defaut, meme correction -- la ligne doit exister dans latest.log.
		LOGGER_SONDE.info("[DLB-ARRET] chunks rendus avant sauvegarde : {}", rendus);
			sb.append("chunks epingles restants ").append(epingles)
					.append(" sur ").append(dimensions).append(" dimension(s)");
			sb.append(", chargements en vol ").append(deepluckyblock.util.ChunkKeeper.inFlightCount());
			sb.append(", zone tenue ").append(
					deepluckyblock.util.ChunkKeeper.heldAny() ? "OUI" : "non");
			// T525 : LE PARALLELISME DU CHARGEUR A-T-IL ETE RENDU ?
			// Le mod elargit Util.backgroundExecutor a CPUS pendant un chantier et doit
			// le rendre a la fin. S'il ne l'a pas rendu, la sauvegarde de fin tourne sur
			// un executeur encore elargi -- suspect numero un du blocage de fermeture.
			sb.append(", parallelisme du chargeur ").append(
					deepluckyblock.util.ChunkKeeper.parallelismeActuel())
			  .append(deepluckyblock.util.ChunkKeeper.parallelismeRendu() ? " (rendu)" : " (NON RENDU)");
			LOGGER_SONDE.info("[DLB-ARRET] fermeture demandee : {}", sb);
			if (epingles > 0 || deepluckyblock.util.ChunkKeeper.inFlightCount() > 0) {
				LOGGER_SONDE.warn("[DLB-ARRET] du travail du mod est encore en cours au moment de la croix :"
						+ " c'est ce que la sauvegarde de fin va devoir attendre");
			}
		} catch (Throwable t) {
			LOGGER_SONDE.warn("[DLB-ARRET] la sonde de fermeture a echoue : {}", t.toString());
		}
		long ms = (System.nanoTime() - t0) / 1_000_000L;
		LOGGER_SONDE.info("[DLB-ARRET] sonde terminee en {} ms", ms);
		// T540 : ARMER L'AUDIT ICI, AU PREMIER EVENEMENT DE LA FERMETURE.
		// Le run 13 a montre le prix de l'armement tardif : la premiere photo est
		// tombee 31 s apres la croix au lieu de 3 s, et les 28,4 s de sauvegarde
		// sont restees non mesurees -- precisement la fenetre ou le run 10 ne
		// s'est jamais reveille.
		auditerSortieProcessus();
		// T536 : LA SONDE S'ARRETAIT JUSTE AVANT LE SEUL MOMENT INTERESSANT.
		// Run du 2/12 15:36 : derniere ligne du journal « Saving worlds », puis
		// plus rien, ecran noir infini. Or vanilla n'imprime STRICTEMENT RIEN
		// entre « Saving worlds » et « All dimensions are saved » -- verifie sur
		// les runs 1 a 9, ou les deux lignes sont separees par 17 a 35 s de
		// silence. Mon audit, lui, ne demarrait qu'a ServerStoppedEvent,
		// c'est-a-dire APRES cette fenetre : il ne pouvait donc rien en dire.
		// On ouvre donc une veille qui ecrit dans dlb_arret.txt pendant la
		// sauvegarde, et qui nomme le sommet de pile du fil serveur si elle dure.
		demarrerVeilleSauvegarde();
	}

	// ---------------------------------------------------------------------
	// T536 : MESURER LA SEULE FENETRE QUI N'ETAIT PAS MESUREE.
	// ---------------------------------------------------------------------
	/** Passe a vrai des que ServerStoppedEvent arrive, c'est-a-dire sauvegarde faite. */
	private static volatile boolean sauvegardeFinie;

	/**
	 * T536 : VEILLE DE SAUVEGARDE.
	 *
	 * <p>Ce qu'elle repond, et que rien d'autre ne peut repondre : la sauvegarde
	 * de fin avance-t-elle encore, ou est-elle arretee net ? Si le fichier
	 * s'arrete sur « 10 s », la sauvegarde depassait 10 s ; sur « 60 s », elle
	 * depassait une minute ; s'il ne contient aucune ligne de veille, c'est que
	 * la veille elle-meme n'a pas pu demarrer -- trois situations distinctes,
	 * trois causes distinctes.
	 *
	 * <p>Elle publie aussi le SOMMET DE PILE du fil serveur : c'est le seul
	 * endroit ou la cause apparait en clair. Si la sauvegarde bloque, ce sommet
	 * nomme la methode qui bloque (ecriture de region, gestionnaire de POI,
	 * entite, ou une file du mod).
	 *
	 * <p>Elle est en daemon : elle ne peut pas, a elle seule, retenir la JVM.
	 * Un fil non-daemon ajoute « pour mesurer » serait exactement le genre de
	 * garde-fou invente qui a deja rallonge la fermeture.
	 */
	private static void demarrerVeilleSauvegarde() {
		sauvegardeFinie = false;
		try {
			Thread t = new Thread(() -> {
				long debut = System.nanoTime();
				journaliserVeille("veille sauvegarde : demarree");
				// T537 : UNE PHOTO PAR SECONDE, PAS UNE SEULE ALERTE.
				//
				// Mesure sur les runs 7, 8 et 9 -- les trois qui sont alles au
				// bout : entre « Saving worlds » et la premiere ecriture
				// « Saving chunks for level », il s'ecoule 27 s, 21,6 s et 31 s.
				// Cette attente est donc NORMALE, et une alerte unique a 10 s
				// n'aurait rien appris. Au run 10 elle n'a jamais redemarre.
				//
				// Une photo par seconde, avec le sommet de pile, donne la courbe
				// exacte : on voit la progression quand ca avance, et on voit la
				// seconde precise ou ca s'immobilise quand ca bloque.
				//
				// Cout : Thread.getAllStackTraces() est cher. Une fois par
				// seconde pendant une sauvegarde de fermeture, c'est acceptable ;
				// c'est le seul moment du jeu ou on le paie, et une mesure fausse
				// coute bien plus cher que 20 ms par seconde.
				for (int s = 1; s <= 600; s++) {
					try {
						Thread.sleep(1_000L);
					} catch (InterruptedException ie) {
						Thread.currentThread().interrupt();
						journaliserVeille("veille sauvegarde : interrompue a " + s + " s");
						return;
					}
					// T541 : LE CAS FIGE. Si la fermeture est censee etre en cours et
					// que son echeance est passee, elle est arretee : on ecrit.
					// 30 s sans fin de sauvegarde n'est pas une fermeture lente, c'est
					// un blocage -- dans ce cas le jeu ne se fermera pas, donc le
					// fichier n'est pas un dechet : c'est le seul temoin qui reste.
					try {
						if (!deepluckyblock.util.DebugLog.fichierAutorise()
								&& !sauvegardeFinie
								&& echeanceBlocageNs != 0L
								&& System.nanoTime() > echeanceBlocageNs) {
							ecrireMemoireSonde();
						}
					} catch (Throwable ignored) { }
					if (sauvegardeFinie) {
						journaliserVeille("veille sauvegarde : sauvegarde terminee apres "
								+ ((System.nanoTime() - debut) / 1_000_000L) + " ms");
						return;
					}
					// Les 30 premieres secondes sont la fenetre normale mesuree
					// ci-dessus : on les ecrit toutes. Au-dela, une ligne toutes
					// les 5 s suffit et garde le fichier lisible.
					if (s <= 30 || s % 5 == 0) {
						journaliserVeille("t+" + s + " s : " + etatFilServeur());
					}
				}
				journaliserVeille("veille sauvegarde : abandonnee apres 600 s"
						+ " sans fin de sauvegarde");
			}, "DLB-VEILLE-SAUVERGARDE");
			t.setDaemon(true);
			t.start();
		} catch (Throwable e) {
			journaliserVeille("veille sauvegarde : impossible de demarrer -- " + e);
		}
	}

	/**
	 * T537 : ecrire une ligne de veille ne doit JAMAIS pouvoir tuer la veille.
	 *
	 * <p>Le premier jet entourait chaque ecriture de son propre try/catch :
	 * correct mais illisible. Surtout, si l'ecriture echouait, la veille
	 * continuait a tourner en silence -- exactement le defaut qu'on corrige
	 * depuis le debut. Ici, l'echec d'ecriture est dit... une fois, en memoire,
	 * et n'arrete pas la mesure.
	 */
	private static void journaliserVeille(String msg) {
		try {
			memoireSonde(msg);
		} catch (Throwable ignored) { }
	}

	/**
	 * T537 : une ligne par seconde, et c'est la COMPARAISON entre lignes qui
	 * tranche. Aucune API publique ne dit « la sauvegarde en est a la dimension
	 * N » : je n'invente donc pas ce chiffre. Ce que la ligne contient est
	 * verifiable : l'etat du fil serveur et les cinq premieres frames de sa
	 * pile. Deux secondes de suite au meme sommet signifient « bloque ici » ;
	 * deux sommets differents signifient « il travaille ». C'est la seule
	 * lecture honnete de ce releve.
	 */
	private static String etatFilServeur() {
		return sommetFilServeur();
	}

	/**
	 * T536 : ou en est le fil serveur, en une ligne. Le nom du fil est celui que
	 * Minecraft donne ; s'il est absent, c'est en soi un fait (fil deja termine).
	 * Les cinq premieres frames suffisent : au-dela, on lit la pile d'appel
	 * generique de Minecraft et plus la methode qui bloque.
	 */
	private static String sommetFilServeur() {
		try {
			for (java.util.Map.Entry<Thread, StackTraceElement[]> e
					: Thread.getAllStackTraces().entrySet()) {
				Thread th = e.getKey();
				if (th == null || !"Server thread".equals(th.getName())) {
					continue;
				}
				StackTraceElement[] pile = e.getValue();
				if (pile == null || pile.length == 0) {
					return "fil serveur " + th.getState() + ", pile vide";
				}
				java.lang.StringBuilder sb = new java.lang.StringBuilder();
				sb.append(th.getState()).append(" -> ");
				int n = Math.min(5, pile.length);
				for (int i = 0; i < n; i++) {
					if (i > 0) {
						sb.append(" <- ");
					}
					sb.append(pile[i].getClassName()).append('.')
					  .append(pile[i].getMethodName()).append(':')
					  .append(pile[i].getLineNumber());
				}
				return sb.toString();
			}
			return "aucun fil nomme « Server thread »";
		} catch (Throwable t) {
			return "sommet illisible : " + t;
		}
	}

	@SubscribeEvent
	public void onServerStopped(net.neoforged.neoforge.event.server.ServerStoppedEvent event) {
		// T524 : BORNER LA SAUVEGARDE VANILLA.
		// La sonde de fermeture a etabli que le mod ne tenait plus rien au moment
		// de la croix (0 chunk epingle, 0 chargement en vol). Reste a mesurer ce
		// qui se passe ENTRE ces deux evenements : c'est exactement la fenetre ou
		// vanilla ecrit ses chunks. Si ce nombre est enorme, la cause est la
		// quantite de chunks charges, pas le mod -- et c'est enfin chiffre.
		// T536 : la veille de sauvegarde s'arrete ICI -- cet evenement ne se
		// produit qu'une fois l'ecriture des chunks achevee. Elle publie alors
		// sa duree totale, ce qui borne enfin la fenetre qui etait muette.
		sauvegardeFinie = true;
		try {
			if (arretDebutNs != 0L) {
				long ms = (System.nanoTime() - arretDebutNs) / 1_000_000L;
				LOGGER_SONDE.info("[DLB-ARRET] sauvegarde vanilla terminee : {} ms entre"
						+ " l'arret demande et l'arret effectif (ecriture des chunks et des joueurs)",
						ms);
			}
		} catch (Throwable ignored) { }
		// T540 : l'audit est deja arme a ServerStoppingEvent (le premier evenement
		// de la fermeture). Le rappeler ici creerait un second fil et un second
		// jeu de photos, dont la premiere tomberait apres la sauvegarde.

		deepluckyblock.util.DeepEnchant.clearServerAccess();
		serverThread = null;
	}

	// FIX v6 : le cache de RegistryAccess etait pose trop tard (ServerTickEvent.Post
	// = fin de tick). Au PREMIER tick, le chargement des entites (equipment des
	// mobs, spawners) appelait DeepEnchant.reg(access()) AVANT tout Post :
	// access() retournait RegistryAccess.EMPTY (sans registre datapack
	// minecraft:enchantment) -> "Missing registry: minecraft:enchantment" ->
	// tout le drop d'items plantait (enchantements, glow, infusions de luck,
	// coffres vides, mobs sans armure). ServerStartedEvent fire apres le
	// chargement du monde, AVANT le premier tick : le cache est pret a temps.
	@SubscribeEvent
	public void onServerStarted(net.neoforged.neoforge.event.server.ServerStartedEvent event) {
		serverThread = Thread.currentThread();
		// T509 : DANS QUEL MODE TOURNE-T-ON ? Dit UNE fois, au demarrage.
		// En solo, le jeu se met en pause (menu, alt-tab) : les budgets du
		// chantier se mesurent alors en temps de JEU, pas en temps reel, sinon
		// ils brulent pendant que rien ne tourne. Sur serveur dedie, la pause
		// n'existe pas et l'horloge reste le temps reel. Cette ligne permet au
		// prochain journal de trancher sans supposition.
		if (event.getServer().isDedicatedServer()) {
			deepluckyblock.util.DebugLog.alerte(
					"mode SERVEUR DEDIE : horloges du chantier en temps reel (pas de pause possible).");
		} else {
			deepluckyblock.util.DebugLog.alerte(
					"mode SOLO (serveur integre) : horloges du chantier en temps de JEU -- "
							+ "une pause du jeu (menu, alt-tab) ne consomme plus les budgets "
							+ "du chantier. Rien n'est traite comme sur un serveur dedie.");
		}
		deepluckyblock.util.DeepEnchant.rememberServerAccess(event.getServer().registryAccess());
		net.minecraft.server.level.ServerLevel overworld = event.getServer().overworld();
		if (overworld != null) {
			deepluckyblock.util.DeepEnchant.rememberServerAccess(overworld.registryAccess());
			// FIX (freeze serveur ~78s au premier spawn de shipdead, log :
			// "Can't keep up! ... Running 78183ms or 1563 ticks behind") :
			// on précharge ici, AVANT toute connexion de joueur, toutes les
			// structures NBT du mod (StructureTemplateCache) pour que leur
			// désérialisation synchrone (jusqu'à ~5 Mo / ~1.7M blocs pour
			// shipdead et citadel) soit payée une seule fois au démarrage du
			// serveur plutôt que de figer le serveur en pleine partie la
			// première fois qu'un joueur ouvre un lucky block qui en a besoin.
			deepluckyblock.util.StructureTemplateCache.preloadAll(overworld);
		}
	}

	// ServerTickEvent.Post (Forge) -> ServerTickEvent.Post (NeoForge).
	// L'ancien code verifiait phase == END ; .Post fait exactement ca.
	// ==================================================================
	// T517 : SONDE DE TICK PERMANENTE (hors chantier)
	// ==================================================================
	private static long sondeDernierMs;
	private static long sondePireMs;
	private static int sondeTicksLents;
	private static int sondeTicksArretes;
	private static int sondeTicks;
	private static int sondeEntitesMax;
	private static String sondePhasePire = "-";
	private static long sondeProchainRapportMs;
	// T520 : logger nomme "lag" et non "ticks", et surtout AUCUN libelle de la sonde
	// ne contient le mot « serveur » : le dev lit ce journal pour savoir si le jeu se
	// croit en serveur, et c'est nous qui lui en donnions l'impression.
	private static final Logger LOGGER_SONDE = LogManager.getLogger("deepluckyblock/lag");

	// ---- T522 : chronometre du tick ----
	private static long tickPireNs;
	private static long tickDerniereFinNs;
	/** Pose a chaque tour de sonde en pause : le tick suivant repart de zero. */
	private static boolean tickApresPause;
	/** T524 : debut de la fermeture, pour borner la sauvegarde vanilla. */
	private static long arretDebutNs;

	// ---- T538 : photos de sortie prises DANS UN TICK du fil client ----
	/** Photos encore a prendre. A zero, l'audit ne fait plus rien. */
	private static volatile int auditesRestants;
	/** Instant (nanoTime) de la prochaine photo. */
	private static volatile long prochainePhotoNs;
	/** Numero de la prochaine photo : 1 = 3 s, 2 = 30 s, 3 = 90 s. */
	private static volatile int prochainePhoto;
	/** Photo de 3 s, reference de la comparaison suivante. */
	private static java.util.Map<String, String> premierePhoto;


	/**
	 * Chronometre la fin d'un tick et retient le pire de la fenetre.
	 *
	 * <p>Ce que ca mesure : l'ecart entre deux fins de tick, c'est-a-dire le travail
	 * du tick PLUS le temps ou le thread serveur a ete retenu par autre chose. Ce que
	 * ca ne mesure pas separement : le detail interne d'un tick. C'est neanmoins la
	 * seule mesure qui, dans ce jeu, additionne tout ce qui pese sur le fil du monde
	 * -- et c'est exactement ce que `Can't keep up` reproche.
	 */
	private static void chronometrerTick(net.minecraft.server.MinecraftServer server) {
		long fin = System.nanoTime();
		// T524 : UNE PAUSE N'EST PAS UN TICK.
		// Mesure du run du 1er/12 : la sonde a annonce « pire tick execute 370879 ms »
		// a 05:05:48. Or le jeu etait en pause depuis 04:59:37 (Saving and pausing
		// game...), et vanilla n'a signale AUCUN « Can't keep up » pendant ce temps :
		// il n'y avait rien a rattraper. Les 370 s sont le temps passe menu ouvert,
		// que mon propre chronometre a additionne faute d'avoir ete remis a zero.
		// On l'oublie : le premier tick qui suit une pause ne compte pas.
		if (tickDerniereFinNs == 0L || tickApresPause) {
			tickDerniereFinNs = fin;
			tickApresPause = false;
			return;
		}
		long duree = fin - tickDerniereFinNs;
		if (duree > tickPireNs) tickPireNs = duree;
		tickDerniereFinNs = fin;
	}

	private static void surveillerTick(net.minecraft.server.MinecraftServer server) {
		long maintenant = System.currentTimeMillis();
		if (sondeDernierMs == 0L) {
			sondeDernierMs = maintenant;
			return;
		}
		// T520 : LE JEU EN PAUSE N'EST PAS UN LAG.
		// Mesure du run du 29/11 : la sonde a annonce « pire 183749 ms » en pleine
		// fenetre de pause (22:05:11 -> 22:08:15, menu ouvert). C'est une duree ou le
		// jeu ne tournait pas, pas un ralentissement. On la jette et on repart : la
		// sonde ne doit jamais accuser le mod d'un temps mort qui n'existe pas.
		// T522 : PRENDRE LE POULS DU TICK LUI-MEME, ET LE DIRE.
		// Le dev ne demande plus « est-ce un serveur » -- il a raison, le solo EST un
		// serveur -- mais ce que ca lui coute. `Can't keep up` de vanilla ne dit qu'un
		// total ; il ne dit jamais OU. Ici on chronometre chaque tick de l'interieur
		// (fin a fin) et on retient le pire de la fenetre.
		chronometrerTick(server);
		boolean enPause = false;
		try { enPause = server.getPlayerList().getPlayerCount() > 0 && server.isPaused(); }
		catch (Throwable ignored) { }
		if (enPause) {
			// T524 : en pause il n'y a pas de tick a chronometrer. On oublie la
			// mesure en cours, sinon la duree du menu atterrit dans « pire tick ».
			tickApresPause = true;
			tickDerniereFinNs = 0L;
			sondeDernierMs = maintenant;
			sondeTicks = 0; sondeTicksLents = 0; sondeTicksArretes = 0; sondePireMs = 0L;
			tickPireNs = 0L;
			sondePhasePire = "-";
			sondeProchainRapportMs = maintenant;
			return;
		}
		long periode = maintenant - sondeDernierMs;
		sondeDernierMs = maintenant;
		sondeTicks++;
		if (periode >= 100L) {
			sondeTicksLents++;
			if (periode > sondePireMs) {
				sondePireMs = periode;
				// Qui etait en tete au moment du pic : nombre d'entites et de chunks
				// charges. Ce sont les deux seules grandeurs que le mod peut lire sans
				// deviner ; si le pic n'est pas la, la sonde le dira aussi.
				net.minecraft.server.level.ServerLevel ow = server.overworld();
				if (ow != null) {
					// T517 : `ow.getEntityCount()` n'existe pas en 1.21 -- la compilation
					// du run baf0805 a echoue sur "cannot find symbol". On compte avec
					// l'API reellement utilisee ailleurs dans le mod : getEntities(...)
					// sur une boite. Seuls les mobs et les objets comptent ici : les
					// joueurs ne sont pas la cause des ralentissements d'un monde vide.
					var tout = new net.minecraft.world.phys.AABB(
							-3.0E7, ow.getMinBuildHeight(), -3.0E7, 3.0E7, ow.getMaxBuildHeight(), 3.0E7);
					sondeEntitesMax = ow.getEntities((net.minecraft.world.entity.Entity) null, tout,
							e -> !(e instanceof net.minecraft.world.entity.player.Player)).size();
					// T517 : pas de compteur de chunks ici. Aucun accesseur fiable de
					// ServerChunkCache n'est verifiable dans ce depot, et je ne veux pas
					// ecrire une ligne qui ne compile pas pour la troisieme fois. Le
					// nombre de chunks de la zone tenue est deja dit par [DLB-CHUNKS].
				}
				sondePhasePire = deepluckyblock.util.DebugLog.phaseNow();
			}
		}
		if (periode >= 1000L) sondeTicksArretes++;
		String phase = deepluckyblock.util.DebugLog.phaseNow();
		boolean chantier = phase != null && !phase.startsWith("aucune");
		int intervalle = chantier ? 60_000 : 15_000;
		if (maintenant - sondeProchainRapportMs >= intervalle) {
			sondeProchainRapportMs = maintenant;
			// T520 : le SEUIL du WARN, c'est la vraie gene (tick > 1 s), pas 100 ms.
			// « 6 > 100 ms » sur 3 500 ticks n'est pas un probleme : c'est un monde
			// qui travaille. Ecrire ca en WARN toutes les 15 s noyait le journal du
			// dev et lui faisait croire a une panne permanente.
			boolean pb = sondeTicksArretes > 0 || sondePireMs >= 2000L;
			if (pb) {
				// T517 : ecriture DIRECTE sur le logger, pas via DebugLog : celui-ci
				// est muet tant que DebugLog.ENABLED est faux, et c'est exactement
				// comme ca qu'une alerte a deja ete invisible dans un log de run.
				LOGGER_SONDE.warn(
						"[DLB-TICKS] {} tick(s) mesure(s) : {} > 100 ms, {} > 1 s, pire intervalle {} ms, "
								+ "pire tick execute {} ms (entites {}, phase \u00ab {} \u00bb) -- fenetre de {} s",
						sondeTicks, sondeTicksLents, sondeTicksArretes, sondePireMs,
						tickPireNs / 1_000_000L, sondeEntitesMax, sondePhasePire, intervalle / 1000);
			} else if (sondeTicksLents > 0) {
				LOGGER_SONDE.info(
						"[DLB-TICKS] {} tick(s) mesure(s) : {} un peu lent(s) (>100 ms), "
								+ "aucun au-dela de 1 s, pire {} ms -- fenetre de {} s",
						sondeTicks, sondeTicksLents, sondePireMs, intervalle / 1000);
			} else {
				// Silence total au repos : un journal qui parle pour ne rien dire est
				// un journal que le dev cesse de lire.
				if (sondeTicks > 0 && deepluckyblock.util.DebugLog.ENABLED) {
					LOGGER_SONDE.info("[DLB-TICKS] {} tick(s) mesure(s), tous sous 100 ms", sondeTicks);
				}
			}
			sondeTicks = 0; sondeTicksLents = 0; sondeTicksArretes = 0; sondePireMs = 0L;
			tickPireNs = 0L;
			sondePhasePire = "-";
		}
	}

	@SubscribeEvent
	public void tick(ServerTickEvent.Post event) {
		serverThread = Thread.currentThread();
		deepluckyblock.util.DeepEnchant.rememberServerAccess(event.getServer().overworld().registryAccess());
		int currentTick = event.getServer().getTickCount();
		// T517 : MESURER LE TICK EN PERMANENCE, PAS SEULEMENT PENDANT LE CHANTIER.
		// Le run du 29/11 montre 7 « Can't keep up ! » entre 21:31:19 et 21:35:23,
		// tous APRES la fin du pipeline -- et pas une seule ligne du mod pour les
		// expliquer. Ce n'est donc ni le chantier ni l'eau qui ralentissent ici :
		// c'est autre chose, et personne ne le mesurait. Rapport borne : 1 ligne
		// toutes les 15 s au pire, 1 toutes les 60 s au mieux, et rien au repos.
		surveillerTick(event.getServer());
		IntObjectPair<Runnable> work;
		while ((work = workToBeScheduled.poll()) != null) {
			workQueue.add(new TickTask(currentTick + work.leftInt(), work.right()));
		}
		while (!workQueue.isEmpty() && currentTick >= workQueue.peek().getTick()) {
			workQueue.poll().run();
		}
		// Rechauffage progressif du cache de structures : une grosse structure
		// toutes les 30 s, au lieu de toutes les charger a la creation de la
		// map. Voir StructureTemplateCache#tickWarmup.
		try {
			deepluckyblock.util.StructureTemplateCache.tickWarmup(event.getServer().overworld());
		} catch (Throwable ignored) { }
	}
}
