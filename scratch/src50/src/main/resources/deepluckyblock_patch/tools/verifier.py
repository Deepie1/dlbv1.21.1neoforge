#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verifier.py -- CE QUE LE WORKSPACE CONTIENT, DIT SANS SE TROMPER.

T555. Le 6/12, on a annonce au developpeur que « WATER_SIGNATURES.md ne
fonctionne pas ». C'etait faux, et la phrase etait meme absurde : ce fichier
est une NOTE, aucun code ne le lit. Ce qui existait bien en jeu, c'est le
moteur des signatures d'eau -- WaterSignatureVfx.java, 64 Ko, present.

La lecon n'est pas « mieux lire le fichier ». C'est qu'une affirmation sur ce
que contient un workspace doit se PROUVER, et pas se deduire d'un diff. Un
diff entre deux dossiers dit quels octets different ; il ne dit pas ce qui
manque au mod pour tourner. Ce sont deux questions differentes, et les
confondre fait exactement le genre d'annonce qu'on vient de se faire reprocher.

Ce script repond donc a la seule question qui compte, en quatre familles :

  A. LE MOD PEUT-IL SE CHARGER ? -- les fichiers sans lesquels le jeu plante
     ou se tait : pack.mcmeta, le descripteur NeoForge, les deux mixins, le
     shader void_pixel (charge au demarrage par ModShaders), les deux
     traductions lues a l'execution, et les fichiers cadre du kit que le
     script Gradle RESTAURE a chaque build.

  B. LE CODE EST-IL COHERENT ? -- toute classe importee du mod existe-t-elle
     reellement sur le disque ? Une classe nommee et absente, c'est le
     « cannot find symbol » qui a coute quatre builds.

  C. LE KIT EST-IL UN MIROIR ? -- chaque .java du kit est-il identique a son
     homologue vivant ? Un kit en avance ou en retard recopie du code mort
     par-dessus du code bon, a chaque build, en silence.

  D. LES OUTILS DE DIAGNOSTIC SONT-ILS LA ? -- les bancs qui n'ont jamais ete
     livres (creation dans b19996c, jamais modifies) manquaient au poste.

Sortie : une ligne par constat, un code retour non nul si un point de la
famille A casse. Les familles B, C et D avertissent sans bloquer : elles
servent a comprendre, pas a interdire.

    python3 verifier.py                  (depuis la racine du workspace)
    python3 verifier.py D:\\chemin\\du\\workspace
"""

import io
import json
import os
import re
import sys

# --------------------------------------------------------------------------
#  A. CE SANS QUOI LE MOD NE SE CHARGE PAS
#
#  Chaque entree est commentee par ce qui arrive si elle manque. Ce n'est pas
#  une liste de souhaits : c'est la liste des pannes qu'on a deja vecues.
# --------------------------------------------------------------------------
CRITIQUES = [
    ("src/main/resources/pack.mcmeta",
     "sans lui, Minecraft refuse le pack de ressources du mod"),
    ("src/main/resources/META-INF/neoforge.mods.toml",
     "sans lui, NeoForge ne voit pas le mod du tout"),
    ("src/main/resources/deepluckyblock.mixins.json",
     "sans lui, les mixins ne s'appliquent pas : pas de glint, pas de xray"),
    ("src/main/resources/deep_lucky_block.mixins.json",
     "sans lui, les transformations du mod sont muettes"),
    ("src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.fsh",
     "ModShaders le charge au demarrage : son absence fait echouer "
     "RegisterShadersEvent"),
    ("src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.vsh",
     "meme raison que le .fsh : le programme de sommets fait partie du shader"),
    ("src/main/resources/assets/deep_lucky_block/shaders/core/void_pixel.json",
     "meme raison : c'est le manifeste du shader"),
    ("src/main/resources/deepluckyblock_patch/lang/en_us.json",
     "lu a l'execution par ClientTranslationInjector : sans lui, noms bruts"),
    ("src/main/resources/deepluckyblock_patch/lang/fr_fr.json",
     "lu a l'execution : sans lui, la version francaise perd ses textes"),
]

# Les fichiers du kit que le script Gradle RESTAURE a chaque build. S'ils sont
# perimes, ils ecrasent la version vivante avant chaque compilation.
KIT_RESTAURE = [
    "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/src/main/resources/META-INF/neoforge.mods.toml",
    "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/src/main/resources/deepluckyblock.mixins.json",
]

# Les bancs qui doivent exister cote poste, parce qu'ils n'ont jamais ete
# livres par l'ancien colis.
BANCS = [
    "importcheck.py", "rangedcheck.py", "vfxbuffercheck.py", "cosmeticslotcheck.py",
    "semcheck.py", "typecheck.py", "devscancheck.py", "laketaluscheck.py",
]


def lire_json(chemin):
    try:
        with io.open(chemin, "rb") as f:
            return json.loads(f.read().decode("utf-8"))
    except Exception:
        return None


def main(racine):
    racine = os.path.abspath(racine if len(sys.argv) > 1 else ".")
    print("workspace examine : %s" % racine)
    print()

    bloquants = []
    avertissements = []

    # ---------------- A. chargement ----------------
    print("A. LE MOD PEUT-IL SE CHARGER ?")
    for rel, pourquoi in CRITIQUES:
        p = os.path.join(racine, rel.replace("/", os.sep))
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            print("   ok      %s" % os.path.basename(rel))
        else:
            print("   MANQUE  %s  -- %s" % (rel, pourquoi))
            bloquants.append(rel)

    # Un JSON critique illisible est pire qu'un JSON absent : il est la, donc
    # il rassure, et il casse au chargement.
    for rel in ("src/main/resources/pack.mcmeta",
                "src/main/resources/deepluckyblock.mixins.json",
                "src/main/resources/deep_lucky_block.mixins.json",
                "src/main/resources/deepluckyblock_patch/lang/en_us.json",
                "src/main/resources/deepluckyblock_patch/lang/fr_fr.json"):
        p = os.path.join(racine, rel.replace("/", os.sep))
        if os.path.isfile(p) and lire_json(p) is None:
            print("   CASSE   %s : JSON illisible" % rel)
            bloquants.append(rel + " (illisible)")

    # pack.mcmeta : la description doit etre en ASCII, sinon Windows
    # PowerShell et certains outils la relisent de travers.
    p = os.path.join(racine, "src", "main", "resources", "pack.mcmeta")
    if os.path.isfile(p):
        with io.open(p, "rb") as f:
            octets = f.read()
        if any(c > 127 for c in octets):
            print("   NOTE    pack.mcmeta contient des caracteres non-ASCII "
                  "(tiret cadratin ?) -- le script de mise a jour les remplace")
            avertissements.append("pack.mcmeta non-ASCII")

    print()

    # ---------------- B. coherence du code ----------------
    # Une classe importee et absente = « cannot find symbol ». On ne verifie
    # que le paquet du mod : les classes Minecraft viennent du jeu.
    print("B. LE CODE EST-IL COHERENT ?")
    java_racine = os.path.join(racine, "src", "main", "java")
    vivantes = set()
    for d, _, fs in os.walk(java_racine):
        for f in fs:
            if f.endswith(".java"):
                rel = os.path.relpath(os.path.join(d, f), java_racine)
                vivantes.add(rel.replace(os.sep, ".")[:-5])

    manquantes = []
    for d, _, fs in os.walk(java_racine):
        for f in fs:
            if not f.endswith(".java"):
                continue
            p = os.path.join(d, f)
            try:
                with io.open(p, encoding="utf-8", errors="replace") as h:
                    src = h.read()
            except Exception:
                continue
            for m in re.finditer(r"^\s*import\s+(deepluckyblock[\w.]*)\s*;", src, re.M):
                cible = m.group(1)
                if cible.endswith(".*"):
                    continue
                # T555 : UNE CLASSE IMBRIQUEE EST UNE VRAIE CLASSE.
                #
                # Le premier jet comparait l'import a la liste des fichiers .java
                # et criait donc au loup sur EnchantmentComboRegistry.ComboMask :
                # le fichier existe, la classe imbriquee aussi, aucun fichier ne
                # porte son nom. Un diagnostic qui se trompe coute plus cher
                # qu'aucun diagnostic -- c'est la lecon du 6/12. On remonte donc
                # de point en point jusqu'a trouver un fichier reel.
                if cible in vivantes:
                    continue
                morceaux = cible.split(".")
                trouve = False
                for coupe in range(len(morceaux) - 1, 0, -1):
                    if ".".join(morceaux[:coupe]) in vivantes:
                        trouve = True
                        break
                if not trouve:
                    manquantes.append((os.path.basename(p), cible))

    if manquantes:
        for fichier, cible in manquantes[:15]:
            print("   MANQUE  %s importe %s -- cette classe n'existe pas"
                  % (fichier, cible))
        avertissements.append("%d import(s) de classe absente" % len(manquantes))
    else:
        print("   ok      tous les imports deepluckyblock.* pointent sur une "
              "classe existante")
    print()

    # ---------------- C. le kit est-il un miroir ? ----------------
    print("C. LE KIT EST-IL UN MIROIR DU CODE ?")
    kit = os.path.join(racine, "src", "main", "resources", "deepluckyblock_patch",
                       "FIXES_MCREATOR", "src", "main", "java")
    if not os.path.isdir(kit):
        print("   ABSENT  le kit FIXES_MCREATOR n'est pas la -- le script Gradle "
              "n'aura rien a restaurer")
        avertissements.append("kit absent")
    else:
        import hashlib

        def sha(p):
            with io.open(p, "rb") as f:
                return hashlib.sha1(f.read()).hexdigest()

        identiques = differents = 0
        ecarts = []
        for d, _, fs in os.walk(kit):
            for f in fs:
                if not f.endswith(".java"):
                    continue
                p = os.path.join(d, f)
                rel = os.path.relpath(p, kit)
                q = os.path.join(java_racine, rel)
                if not os.path.isfile(q):
                    ecarts.append("dans le kit, absent du code : " + rel)
                    differents += 1
                elif sha(p) == sha(q):
                    identiques += 1
                else:
                    ecarts.append("contenu different : " + rel)
                    differents += 1
        print("   ok      %d fichier(s) du kit identiques au code vivant"
              % identiques)
        if differents:
            for e in ecarts[:10]:
                print("   ECART   %s" % e)
            avertissements.append("%d fichier(s) du kit divergent" % differents)
        for rel in KIT_RESTAURE:
            p = os.path.join(racine, rel.replace("/", os.sep))
            vivant = os.path.join(racine, "src", "main", "resources",
                                  rel.split("FIXES_MCREATOR/src/main/resources/")[1])
            if os.path.isfile(p) and os.path.isfile(vivant):
                if sha(p) != sha(vivant):
                    print("   ECART   le kit restaurerait une version perimee de "
                          "%s" % os.path.basename(rel))
                    avertissements.append("kit perime : " + os.path.basename(rel))
    print()

    # ---------------- D. les outils de diagnostic ----------------
    print("D. LES OUTILS DE DIAGNOSTIC SONT-ILS LA ?")
    outils = os.path.join(racine, "src", "main", "resources",
                          "deepluckyblock_patch", "tools")
    absents = [b for b in BANCS if not os.path.isfile(os.path.join(outils, b))]
    if absents:
        print("   MANQUE  %d banc(s) : %s" % (len(absents), ", ".join(absents)))
        avertissements.append("%d banc(s) absent(s)" % len(absents))
    else:
        print("   ok      les %d bancs attendus sont presents" % len(BANCS))
    print()

    # ---------------- verdict ----------------
    print("=" * 72)
    if bloquants:
        print("VERDICT : %d fichier(s) indispensable(s) manque(nt) ou casse(nt)."
              % len(bloquants))
        print("          Lancez le script de mise a jour : il les repose.")
        return 1
    if avertissements:
        print("VERDICT : le mod peut se charger. %d remarque(s) :"
              % len(avertissements))
        for a in avertissements:
            print("          - %s" % a)
        return 0
    print("VERDICT : rien a signaler. Le mod a tout ce qu'il lui faut pour")
    print("          se charger, le kit est un miroir exact du code.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
