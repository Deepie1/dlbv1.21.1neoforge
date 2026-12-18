#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONSTRUCTEUR DE deliverables/DLB_sync.zip — le colis de SYNCHRONISATION.

POURQUOI UN DEUXIEME ZIP
    deliverables/DLB_src.zip est un colis INCREMENTAL : il ne contient que ce
    qui a change depuis une base de reference. C'est le bon outil quand le
    workspace du developpeur est a jour.
    Il ne l'est pas. Quatre crashs de suite l'ont montre, et on ne sait plus
    dire de quel etat il part. Dans ce cas un colis incremental ne repare
    rien : il faut poser l'INTEGRALITE des sources Java.

    L'archive complete du depot existe (codeload) mais pese 59 Mo, dont 38 Mo
    de ressources, de rapports de scan et d'anciens colis — inutiles pour
    reparer une compilation. Ce colis-ci pese environ 2 Mo.

CONTENU — strictement ce qu'il faut pour que le mod compile et se charge :
    - src/main/java/**  (les 224 .java, en entier)
    - le script de reparation Gradle, qui doit AUSSI etre reinstalle dans
      %USERPROFILE%\\.mcreator\\gradle\\init.d\\ : le log du 26/11 a montre que
      celui du developpeur etait perime lui aussi (il n'imprimait pas
      l'empreinte), donc ni la garde ni l'empreinte ne pouvaient l'alerter.
    - EMPREINTE.txt : l'empreinte attendue, pour que la verification ne
      dependent pas d'une valeur recopiee a la main dans un message.

Les ressources ne sont volontairement PAS incluses : elles ne causent pas de
crash de chargement, elles pesent 38 Mo, et DLB_src.zip les couvre deja.

    python3 tools/build_sync_zip.py
"""

import os
import sys
import zipfile

RAC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAC, "tools"))

from empreinte_sources import empreinte  # noqa: E402

CIBLE = os.path.join(RAC, "deliverables", "DLB_sync.zip")
INIT = "src/main/resources/deepluckyblock_patch/tools/deep-lucky-block-patch.gradle"

# T553 : LE COLIS TRANSPORTAIT src/main/java ET RIEN D'AUTRE.
#
# Consequence : pack.mcmeta pouvait rester faux chez le dev pendant des mois
# sans que rien ne le corrige -- le script affirmait avoir « mis a jour » alors
# qu'il ne touchait ni les ressources, ni les fichiers perimes. Un outil de mise
# a jour qui ne peut pas reparer ce qu'il constate n'est pas un outil de mise a
# jour, c'est un copieur.
#
# On ajoute donc deux choses :
#   CORRECTIONS : les fichiers de src/main/resources qui portent un correctif et
#                 que le script doit REPOSER. Volontairement peu nombreux : ce
#                 sont ceux dont une derive est invisible ou fatale.
#   A_SUPPRIMER : ce qui ne doit pas rester dans le workspace. Le script les
#                 efface pour de vrai, au lieu de les nommer dans un LISEZ-MOI.
CORRECTIONS = [
    "src/main/resources/pack.mcmeta",
    "src/main/resources/META-INF/neoforge.mods.toml",
    "src/main/resources/deepluckyblock.mixins.json",
    "src/main/resources/deep_lucky_block.mixins.json",
    # Both copies: the MCreator patch restores the kit over live advancements.
    "src/main/resources/data/deep_lucky_block/advancement/first_ultimate.json",
    "src/main/resources/data/deep_lucky_block/advancement/grade_eternal.json",
    "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/data/deep_lucky_block/advancement/first_ultimate.json",
    "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/data/deep_lucky_block/advancement/grade_eternal.json",
    # Les traductions sont LUES A L'EXECUTION par trois classes du mod
    # (ClientTranslationInjector, EnchantmentTooltipFixProcedure,
    # TranslationFallback) ; elles ne sont pas de la decoration. Une version
    # perimee ne fait aucune erreur : elle affiche des noms bruts a la place des
    # textes, et personne ne relie ca au colis. 2673 cles par langue, un fichier
    # de 300 Ko : c'est le plus gros des correctifs et le moins cher a poser.
    "src/main/resources/deepluckyblock_patch/lang/en_us.json",
    "src/main/resources/deepluckyblock_patch/lang/fr_fr.json",
    "src/main/resources/assets/deep_lucky_block/lang/en_us.json",
    "src/main/resources/assets/deep_lucky_block/lang/fr_fr.json",
    # T555 : LES SHADERS. ModShaders les charge au demarrage via
    # RegisterShadersEvent, et une exception la fait echouer -- ce n'est pas de
    # la decoration de client, c'est le chemin de chargement du mod. Trois
    # fichiers de 4 Ko : le rapport benefice/risque le plus favorable du colis.
    "src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.fsh",
    "src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.vsh",
    "src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.json",
    # T555 : l'outil de diagnostic du poste. Il ne repare rien, il DIT.
    # C'est lui qui repond a « est-ce que les signatures d'eau sont la ? »
    # sans deduire quoi que ce soit d'un diff.
    "src/main/resources/deepluckyblock_patch/tools/verifier.py",
]

# Fichiers qui n'ont plus aucune raison d'etre dans un workspace MCreator.
# Un colis ajoute et ecrase ; il n'efface jamais. Ces chemins-la doivent
# disparaitre, et seul le script peut le faire.
A_SUPPRIMER = [
    # T501 : l'outil de scan de terrain et sa banniere de diagnostic.
    "src/main/java/deepluckyblock/dev/DevTerrainScan.java",
    "src/main/java/deepluckyblock/SlbDiagnostics.java",
    # T462 : une licence .txt dans un dossier d'assets fait imprimer
    # « Invalid path in pack ... ignoring » a chaque lancement.
    "src/main/resources/assets/deep_lucky_block/font/PIXEL_MUSKETEER_LICENSE.txt",
    # T555 -- LE VRAI CHEMIN. La version precedente visait
    # deepluckyblock_patch/desktop.ini, qui n'existe nulle part. Le fichier est
    # dans le KIT, a cote des classes : Windows le recree des qu'on ouvre le
    # dossier dans l'explorateur. Les deux chemins sont listes : celui du kit
    # (le vrai) et l'ancien, au cas ou un workspace en porterait une copie.
    "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/src/main/java/deepluckyblock/block/desktop.ini",
    "src/main/resources/deepluckyblock_patch/desktop.ini",
    # Et le meme parasite, recherche partout : le script sait traiter un chemin
    # exact, mais un desktop.ini peut apparaitre dans n'importe quel dossier
    # qu'on ouvre. La ligne ci-dessous est un MOTIF, reconnu par le script.
    "**/desktop.ini",
]

# T555 : LES BANCS OUBLIES.
#
# build_src_zip.py ne livre que les fichiers qui DIFFERENT de BASELINE.txt. Or
# quatre bancs ont ete crees dans le commit b19996c et JAMAIS modifies depuis :
# ils ne differaient donc de rien, et ne partaient dans aucun colis. Le poste du
# developpeur en etait prive depuis leur ecriture, sans que rien ne le signale.
#
# On les declare ici pour qu'ils partent TOUJOURS, quel que soit l'historique git.
# Ce sont des outils de diagnostic : ils ne changent rien au mod compile, mais
# sans eux un banc en echec reste invisible.
TOOLS_MOD = "src/main/resources/deepluckyblock_patch/tools/"
MANQUANTS = [
    TOOLS_MOD + "importcheck.py",
    TOOLS_MOD + "rangedcheck.py",
    TOOLS_MOD + "vfxbuffercheck.py",
    TOOLS_MOD + "cosmeticslotcheck.py",
    # T555 : devscancheck.py et laketaluscheck.py ont ete CORRIGES dans le depot
    # (T501 : l'un cherchait DevTerrainScan qu'on venait de supprimer, l'autre
    # exigeait un litteral la ou le code calcule une marge). Le zip du dev les
    # portait dans leur version d'avant : ils criaient donc au loup sur du code
    # sain. Ils partent ici, sinon le poste garde les vieux.
    TOOLS_MOD + "devscancheck.py",
    TOOLS_MOD + "laketaluscheck.py",
    # T560 : mcreatorlang.py garde l'ALIGNEMENT DES LANGUES, dans le bon sens.
    # Le joueur a tranche : le fichier de reference est
    # deep_lucky_block-neoforge-1.21.1.mcreator, parce que MCreator ECRASE les
    # .json a chaque export. Ce banc verifie que les quatre .json livres sont
    # exactement le reflet du .mcreator -- s'ils divergent, le jeu affiche un
    # texte que MCreator ne connait pas, et le prochain export l'efface.
    TOOLS_MOD + "mcreatorlang.py",
]

LISEZMOI = """COLIS DE SYNCHRONISATION - Deep Lucky Block
===========================================

Ce colis contient l'INTEGRALITE des sources Java du mod, plus le script de
reparation Gradle. Il sert a remettre d'aplomb un workspace MCreator dont on
ne sait plus de quelle version il part.

INSTALLATION AUTOMATIQUE (recommande)
    deliverables/METTRE-A-JOUR.ps1 telecharge et installe ce colis tout seul,
    puis affiche l'empreinte avant / apres pour prouver que la copie a eu lieu.

INSTALLATION A LA MAIN
    0. Copier TOUT le contenu de ce colis a la racine du workspace MCreator,
       pas seulement src\\main\\java : le colis porte aussi
         src\\main\\resources\\pack.mcmeta
         src\\main\\resources\\META-INF\\neoforge.mods.toml
         src\\main\\resources\\deepluckyblock.mixins.json
         src\\main\\resources\\deep_lucky_block.mixins.json
         src\\main\\resources\\deepluckyblock_patch\\lang\\
       qui sont lus au demarrage du jeu. Les ignorer, c'est garder une version
       perimee des textes et du manifeste sans qu'aucune erreur n'apparaisse.
    1. Copier src\\main\\java\\  par-dessus celui du workspace MCreator,
       en ecrasant.
    2. Copier
         src\\main\\resources\\deepluckyblock_patch\\tools\\deep-lucky-block-patch.gradle
       vers
         %%USERPROFILE%%\\.mcreator\\gradle\\init.d\\deep-lucky-block-patch.gradle
       (CETTE ETAPE EST SOUVENT OUBLIEE : c'est ce fichier qui imprime
        l'empreinte et qui arrete le build avant un crash.)
    3. Supprimer les fichiers listes dans A_SUPPRIMER.txt (un chemin par
       ligne, relatif au workspace). Ce sont des fichiers retires du depot qui
       survivraient sinon et continueraient d'etre compiles. Le script les
       efface tout seul ; a la main, c'est a vous.
    4. Supprimer
         <workspace>\\build\\classes\\java\\main\\deepluckyblock\\
       sans quoi Gradle affichera « compileJava UP-TO-DATE » et relancera
       l'ancien binaire. C'est exactement ce qui s'est produit les 25 et 26
       novembre : quatre crashs identiques sur un code deja corrige.

VERIFICATION
    Au lancement suivant, la console MCreator doit afficher :
        [DLB-PATCH] empreinte des sources Java : %(emp)s (%(nb)d fichiers)
    Si l'empreinte differe, Gradle ne lit pas le dossier que vous avez mis a
    jour. Si la ligne est absente, c'est l'etape 2 qui n'a pas ete faite.

empreinte attendue : %(emp)s
fichiers Java      : %(nb)d
"""


# T556-COLIS-REPRODUCTIBLE : le colis doit etre OCTET POUR OCTET reproductible.
# Un zip stocke l'heure de chaque entree. Les .java venaient du disque (heure de
# la derniere modification) tandis que EMPREINTE.txt et LISEZ-MOI.txt
# portaient l'heure de fabrication : deux constructions du MEME arbre donnaient
# donc deux fichiers differents. Consequence constatee en CI : le banc de
# revision comparait le colis epingle a celui de l'arbre, les jugeait differents,
# et exigeait une reprise -- le seul conseil qu'il puisse donner, alors qu'il n'y
# avait rien a reprendre. Horodatage fixe (1980-01-01, le minimum du format zip,
# donc identique quel que soit le fuseau) : meme arbre, meme colis, meme
# empreinte.
HORODATAGE_FIXE = (1980, 1, 1, 0, 0, 0)


def ajouter(z, source, arcname):
    """Ecrit une entree a horodatage fixe, depuis un fichier ou depuis des octets."""
    info = zipfile.ZipInfo(arcname, date_time=HORODATAGE_FIXE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    if isinstance(source, bytes):
        z.writestr(info, source)
    else:
        with open(source, "rb") as f:
            z.writestr(info, f.read())


def construire():
    emp, nb = empreinte(RAC)
    if emp is None:
        print("src/main/java introuvable", file=sys.stderr)
        return 2

    base = os.path.join(RAC, "src", "main", "java")
    fichiers = []
    for dossier, _, noms in os.walk(base):
        for n in noms:
            if n.endswith(".java"):
                absolu = os.path.join(dossier, n)
                rel = os.path.relpath(absolu, RAC).replace(os.sep, "/")
                fichiers.append((rel, absolu))
    fichiers.sort()

    init_abs = os.path.join(RAC, INIT)
    if not os.path.isfile(init_abs):
        print("script de reparation introuvable : %s" % INIT, file=sys.stderr)
        return 2

    os.makedirs(os.path.dirname(CIBLE), exist_ok=True)
    with zipfile.ZipFile(CIBLE, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, absolu in fichiers:
            ajouter(z, absolu, rel)
        for rel in CORRECTIONS:
            absolu = os.path.join(RAC, rel.replace('/', os.sep))
            if os.path.isfile(absolu):
                ajouter(z, absolu, rel)
            else:
                print("  ! correction introuvable, NON livree : %s" % rel)
        # T555 : les bancs oublies. Meme discipline : si l'un manque, on le dit,
        # on ne le saute pas en silence -- c'est ce silence qui les avait perdus.
        for rel in MANQUANTS:
            absolu = os.path.join(RAC, rel.replace('/', os.sep))
            if os.path.isfile(absolu):
                ajouter(z, absolu, rel)
            else:
                print("  ! banc introuvable, NON livre : %s" % rel)
        ajouter(z, ("\n".join(A_SUPPRIMER) + "\n").encode("utf-8"), "A_SUPPRIMER.txt")
        ajouter(z, init_abs, INIT)
        ajouter(z, ("%s %d\n" % (emp, nb)).encode("utf-8"), "EMPREINTE.txt")
        ajouter(z, (LISEZMOI % {"emp": emp, "nb": nb}).replace("\n", "\r\n").encode("utf-8"),
                "LISEZ-MOI.txt")

    taille = os.path.getsize(CIBLE)
    print("DLB_sync.zip : %d .java + %d correction(s) + %d banc(s) + %d a supprimer, "
          "empreinte %s, %.1f Mo"
          % (len(fichiers), len(CORRECTIONS), len(MANQUANTS), len(A_SUPPRIMER),
             emp, taille / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(construire())
