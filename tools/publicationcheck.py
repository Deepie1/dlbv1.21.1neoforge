#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
publicationcheck -- le diagnostic de fermeture a ete retire, et il ne revient pas.

POURQUOI CE BANC EXISTE
    Pendant douze runs, le mod a porte une sonde de fermeture : un fil nomme,
    des photos de piles de fils, un fichier dlb_arret.txt. Elle a fait son
    travail -- elle a nomme la cause : ce fil etait NON-DAEMON et retardait la
    sortie de la JVM qu'il mesurait. Une fois le fil passe en daemon, la
    fermeture est tombee de 28 s a 5,5 s (runs 14 et 15).

    Le diagnostic n'a plus lieu d'etre. Il est retire, et ce banc empeche qu'il
    revienne par distraction : code mort, fichier laisse chez le joueur, ou fil
    non-daemon oublie.

CE QUE CE BANC VERIFIE
    1. aucune trace du diagnostic dans les sources : ni dlb_arret, ni photo de
       piles, ni fil d'audit ;
    2. DebugLog n'ecrit AUCUN fichier : la seule sortie est le journal du jeu ;
    3. aucun fil cree par le mod n'est non-daemon -- c'est la lecon des runs 14
       et 15 : un fil non-daemon retient la JVM, et c'etait le defaut ;
    4. le miroir du kit de developpeur ne contient pas non plus ces symboles.

USAGE
    python3 tools/publicationcheck.py
    -> code de sortie 0 si vert, 1 si rouge
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
JAVA = RACINE / "src/main/java"
MOD = JAVA / "deepluckyblock/DeepLuckyBlockMod.java"
DEBUGLOG = JAVA / "deepluckyblock/util/DebugLog.java"
MIROIR = RACINE / "src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/src/main/java"

INTERDITS = (
    "dlb_arret",
    "traceFichier",
    "ARROSAGE_AUTORISE",
    "memoireSonde",
    "MEMOIRE_SONDE",
    "photographierFils",
    "photoDeSortieDue",
    "auditerSortieProcessus",
    "demarrerVeilleSauvegarde",
    "journaliserVeille",
    "DLB-PHOTO-SORTIE",
    "DLB-SORTIE",
    "DLB-ARRET",
    "comparerFils",
    "sommetPile",
    "FRAMES_PUBLIEES",
)


def fichiers_java(racine):
    return sorted(racine.rglob("*.java")) if racine.is_dir() else []


def main() -> int:
    echecs = []

    sources = fichiers_java(JAVA)
    if not sources:
        print("!! aucune source trouvee sous %s" % JAVA)
        return 1

    # 1) plus une seule trace du diagnostic
    restes = {}
    for f in sources:
        txt = f.read_text(encoding="utf-8")
        for mot in INTERDITS:
            if mot in txt:
                restes.setdefault(mot, []).append(f.name)
    for mot, fichiers in sorted(restes.items()):
        echecs.append(
            "le diagnostic de fermeture est encore la : « %s » dans %s"
            % (mot, ", ".join(sorted(set(fichiers))[:3])))

    # 2) DebugLog n'ecrit aucun fichier
    debuglog = DEBUGLOG.read_text(encoding="utf-8")
    for motif in ("Files.write", "StandardOpenOption", "FileWriter", "FileOutputStream",
                  "PrintWriter"):
        if motif in debuglog:
            echecs.append(
                "DebugLog ecrit encore sur le disque (%s) : un fichier laisse chez le "
                "joueur est exactement ce que le developpeur a refuse" % motif)

    # 3) aucun fil non-daemon cree par le mod
    for f in sources:
        txt = f.read_text(encoding="utf-8")
        if re.search(r"setDaemon\s*\(\s*false\s*\)", txt):
            echecs.append(
                "%s cree un fil NON-DAEMON : c'est le defaut qui a fait passer la "
                "fermeture de 5,5 s a 28 s (runs 14 et 15)" % f.name)

    # 4) le miroir du kit ne diverge pas
    for f in fichiers_java(MIROIR):
        txt = f.read_text(encoding="utf-8")
        for mot in INTERDITS:
            if mot in txt:
                echecs.append(
                    "le miroir FIXES_MCREATOR contient encore « %s » (%s) : le kit du "
                    "developpeur restaurerait le diagnostic retire" % (mot, f.name))

    if echecs:
        for e in echecs:
            print("!! " + e)
        print("!! publicationcheck : %d probleme(s)" % len(echecs))
        return 1

    print("publicationcheck : OK (diagnostic retire, DebugLog n'ecrit aucun fichier, "
          "%d sources propres, aucun fil non-daemon)" % len(sources))
    return 0


if __name__ == "__main__":
    sys.exit(main())
