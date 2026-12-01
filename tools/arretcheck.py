#!/usr/bin/env python3
"""arretcheck -- la fermeture du monde doit etre mesurable, pas devinee.

Le 1er/12, la croix de fermeture a pris un temps fou. Le journal s'arrete sur
« Saving worlds » sans jamais dire « All chunks are saved » : la sauvegarde de
fin n'a pas termine. Impossible de savoir si c'est le mod sans publier, AU
MOMENT DE LA CROIX, ce que le mod tient encore.

Ce banc verrouille la sonde de fermeture (T523) :
  - elle ecoute ServerStoppingEvent (avant la sauvegarde, pas apres) ;
  - elle publie les chunks epingles et les chargements en vol ;
  - elle chronometre sa propre duree (une sonde lente serait le probleme) ;
  - elle ne peut pas lever d'exception (une sonde ne casse pas une fermeture) ;
  - les accesseurs existent vraiment dans ChunkKeeper (pas d'API inventee).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RACINE = Path("src/main/java/deepluckyblock")
MOD = RACINE / "DeepLuckyBlockMod.java"
KEEPER = RACINE / "util/ChunkKeeper.java"


def sans_commentaires(src: str) -> str:
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    return src


def main() -> int:
    echecs: list[str] = []
    mod = sans_commentaires(MOD.read_text(encoding="utf-8"))
    keeper = sans_commentaires(KEEPER.read_text(encoding="utf-8"))

    # 1) La sonde ecoute le bon moment : ServerStoppingEvent, avant la sauvegarde.
    if "ServerStoppingEvent" not in mod:
        echecs.append(
            "aucune sonde sur ServerStoppingEvent : on ne mesure pas l'etat du mod "
            "au moment ou la sauvegarde de fin commence")
    if "onServerStopping" not in mod:
        echecs.append("le gestionnaire onServerStopping est absent")

    # 2) Elle doit publier les deux suspects mesures.
    for motif, quoi in [
        (r"pinnedCount\(", "les chunks epingles par le mod"),
        (r"inFlightCount\(", "les chargements de chunks encore en vol"),
    ]:
        if not re.search(motif, mod):
            echecs.append(f"la sonde de fermeture ne publie pas {quoi}")

    # 3) Elle chronometre sa propre duree : une sonde lente serait le probleme.
    if "sonde terminee en" not in mod:
        echecs.append("la sonde de fermeture ne chronometre pas sa propre duree")

    # 4) Une sonde ne casse pas une fermeture.
    m = re.search(r"onServerStopping\s*\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m:
        echecs.append("corps de onServerStopping introuvable : le banc ne peut rien prouver")
    elif "catch (Throwable" not in m.group(1):
        echecs.append("onServerStopping peut lever : une sonde doit etre inoffensive")

    # 5) Pas d'API inventee : les accesseurs existent dans ChunkKeeper.
    for nom in ("pinnedCount", "inFlightCount", "heldAny"):
        if not re.search(rf"public static \w+ {nom}\(", keeper):
            echecs.append(f"ChunkKeeper n'expose pas {nom}() : la sonde appelle du vide")

    if echecs:
        for e in echecs:
            print("!! " + e)
        print(f"!! arretcheck : {len(echecs)} probleme(s)")
        return 1
    print("arretcheck : OK (sonde de fermeture branchee, inoffensive, chronometree)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
