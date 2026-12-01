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

    # 5) La fenetre vanilla doit etre bornee : entre l'arret demande et l'arret
    # effectif, il n'y a que l'ecriture des chunks. Sans ce chiffre on ne peut pas
    # distinguer « le mod retient » de « il y a trop de chunks a ecrire ».
    # Le depart doit etre POSE dans la sonde, pas seulement declare.
    if not re.search(r"arretDebutNs\s*=\s*t0", mod):
        echecs.append("le debut de la fermeture n'est pas enregistre : la duree vanilla"
                      " ne peut pas etre calculee")
    # Et la fin doit etre calculee a partir de ce depart, pas d'une valeur en l'air.
    if not re.search(r"System\.nanoTime\(\)\s*-\s*arretDebutNs", mod):
        echecs.append("la duree de la sauvegarde vanilla n'est pas calculee depuis le depart")
    if "sauvegarde vanilla terminee" not in mod:
        echecs.append("la duree de la sauvegarde vanilla n'est pas publiee")

    # 6) T524 : une pause ne doit JAMAIS entrer dans le pire tick.
    # Mesure du 1er/12 : « pire tick execute 370879 ms » a 05:05:48 alors que le jeu
    # etait en pause depuis 04:59:37 et que vanilla n'avait rien signale.
    # La barriere doit etre POSEE dans la branche de pause, pas seulement declaree.
    if not re.search(r"tickApresPause\s*=\s*true", mod):
        echecs.append(
            "aucune barriere de pause posee : la duree du menu ouvert atterrit dans "
            "« pire tick » (370879 ms mesures le 1er/12)")
    # ... et consommee par le chronometre, sinon elle ne sert a rien.
    if not re.search(r"tickApresPause\)\s*\{", mod):
        echecs.append(
            "le chronometre de tick n'utilise pas la barriere de pause : le premier "
            "tick apres le menu compterait toute la duree du menu")

    # T525 : le parallelisme elargi doit etre audite a l'arret.
    # Le mod elargit Util.backgroundExecutor a CPUS pendant un chantier. S'il ne le
    # rend pas, la sauvegarde de fin tourne sur un executeur encore elargi, et c'est
    # un candidat serieux pour un blocage de fermeture qui dure des minutes.
    # ATTENTION : la chaine « parallelisme du chargeur » apparait deux fois depuis
    # T526 (sonde d'arret ET audit de sortie). Une regle sur le seul libelle ne
    # prouvait donc plus rien -- constate par mutation (M10 passait). On exige la
    # forme exacte du rapport d'arret.
    if not re.search(r'append\(", parallelisme du chargeur "\)', mod):
        echecs.append(
            "l'arret n'audite pas le parallelisme du chargeur : impossible de savoir "
            "si la sauvegarde de fin tourne sur un executeur elargi par le mod")
    for nom in ("parallelismeActuel", "parallelismeRendu"):
        if not re.search(rf"public static \w+ {nom}\(", keeper):
            echecs.append(f"ChunkKeeper n'expose pas {nom}()")

    # T526 : une JVM ne sort pas tant qu'un fil NON-daemon vit. L'audit de sortie
    # doit exister, ne retenir personne lui-meme, et etre lance APRES l'arret du
    # serveur -- pas avant, sinon il photographie un etat qui n'est pas le bon.
    if "auditerSortieProcessus" not in mod:
        echecs.append(
            "aucun audit de sortie : on ne sait pas si un fil non-daemon retient la JVM "
            "apres « All dimensions are saved »")
    m2 = re.search(r"private static void auditerSortieProcessus\(\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m2:
        echecs.append("corps de auditerSortieProcessus introuvable")
    else:
        corps = m2.group(1)
        if "isDaemon()" not in corps:
            echecs.append("l'audit de sortie ne distingue pas les fils daemon des non-daemon")
        if "catch (Throwable" not in corps:
            echecs.append("l'audit de sortie peut lever : il doit etre inoffensif")
        # T527 : NOMMER TOUS LES VIVANTS NE PROUVE RIEN. Un jeu qui demarre
        # normalement a deja un « Render thread » non-daemon et des IO-Worker.
        # L'audit doit separer ceux qui sont EN ATTENTE (etat de blocage, avec
        # leur pile) de ceux qui travaillent.
        if "Thread.State.WAITING" not in corps:
            echecs.append(
                "l'audit de sortie ne lit pas l'etat des fils : une liste de vivants "
                "ne dit pas lequel retient la sortie")
        if "TIMED_WAITING" not in corps or "BLOCKED" not in corps:
            echecs.append(
                "l'audit de sortie ne couvre pas WAITING/TIMED_WAITING/BLOCKED : "
                "un fil epingle en attente passerait pour un fil au travail")
        if ".getState()" not in corps:
            echecs.append("l'audit de sortie ne lit jamais getState()")
        if "getAllStackTraces" not in corps:
            echecs.append("l'audit de sortie n'a aucune pile : il nomme sans preuve")
        if "bloques" not in corps:
            echecs.append("l'audit de sortie ne separe pas les fils bloques des fils vivants")
    # Il doit etre DECLENCHE dans onServerStopped (apres l'arret), pas ailleurs.
    m3 = re.search(r"onServerStopped\s*\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m3 or "auditerSortieProcessus()" not in m3.group(1):
        echecs.append(
            "l'audit de sortie n'est pas lance depuis onServerStopped : il doit "
            "photographier l'etat APRES l'arret, pas avant")

    # 7) Pas d'API inventee : les accesseurs existent dans ChunkKeeper.
    for nom in ("pinnedCount", "inFlightCount", "heldAny"):
        if not re.search(rf"public static \w+ {nom}\(", keeper):
            echecs.append(f"ChunkKeeper n'expose pas {nom}() : la sonde appelle du vide")

    if echecs:
        for e in echecs:
            print("!! " + e)
        print(f"!! arretcheck : {len(echecs)} probleme(s)")
        return 1
    print("arretcheck : OK (sonde de fermeture branchee, inoffensive, chronometree, "
          "fenetre vanilla bornee, pause hors chronometre)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
