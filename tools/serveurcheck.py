#!/usr/bin/env python3
"""T520 -- le journal du mod ne doit pas faire croire au dev qu'il joue en serveur.

Contexte : run du 29/11 a 22:15, le dev ecrit en jeu « TOUJOURS SERVEUR WTF ! ».
Les 10 lignes de son journal qui contiennent le mot « serveur » sont TOUTES de
notre code, sauf une qui est en francais et volontaire :

  - [Server thread]  : ecrit par VANILLA. C'est le nom du thread du serveur
                       integre, celui qui execute le jeu en solo. On n'y touche
                       pas, on ne peut pas, et ce n'est pas un symptome.
  - mode SOLO (serveur integre) : notre alerte de demarrage, demandee par le dev
                       pour trancher le mode. On la garde.
  - phase « aucune (serveur au repos) » : NOTRE libelle, repete a chaque rapport
                       de lag. C'est celui qui trompait : le dev lit « serveur »
                       a repetition et en conclut que le jeu se croit en serveur.

Ce que ce banc NE fait PAS : bannir le mot partout. Quatorze messages techniques
disent « le serveur n'est PAS bloque », « tick serveur non bloque », « tranche
reportee (serveur lent) ». Ce sont des diagnostics utiles et exacts : le thread
qui execute le jeu s'appelle bien le serveur integre. Les effacer appauvrirait
le journal sans rien corriger.

Ce qu'il verifie, en revanche, c'est le libelle REVENANT et ALARMANT, et la
sonde qui criait pour trois fois rien.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

RACINE = Path("src/main/java/deepluckyblock")


def sans_commentaires(src: str) -> str:
    """Retire commentaires et chaines en PRESERVANT le nombre de lignes."""
    out, i, n = [], 0, len(src)
    etat = None
    while i < n:
        c = src[i]
        if etat == "//":
            if c == "\n":
                etat = None
                out.append(c)
            else:
                out.append(" ")
        elif etat == "/*":
            if c == "*" and i + 1 < n and src[i + 1] == "/":
                etat = None
                out.append("  ")
                i += 2
                continue
            out.append("\n" if c == "\n" else " ")
        elif etat == '"':
            if c == "\\":
                out.append("  ")
                i += 2
                continue
            if c == '"':
                etat = None
            out.append(" ")
        else:
            if c == "/" and i + 1 < n and src[i + 1] == "/":
                etat = "//"
                out.append("  ")
                i += 2
                continue
            if c == "/" and i + 1 < n and src[i + 1] == "*":
                etat = "/*"
                out.append("  ")
                i += 2
                continue
            if c == '"':
                etat = '"'
                out.append(" ")
            else:
                out.append(c)
        i += 1
    return "".join(out)


def sans_commentaires_gardes_chaines(src: str) -> str:
    """Retire les COMMENTAIRES, garde les chaines : on veut lire un libelle."""
    out, i, n = [], 0, len(src)
    etat = None
    while i < n:
        c = src[i]
        if etat == "//":
            if c == "\n":
                etat = None
                out.append(c)
            else:
                out.append(" ")
        elif etat == "/*":
            if c == "*" and i + 1 < n and src[i + 1] == "/":
                etat = None
                out.append("  ")
                i += 2
                continue
            out.append("\n" if c == "\n" else " ")
        elif etat == '"':
            if c == "\\":
                out.append(src[i:i + 2])
                i += 2
                continue
            if c == '"':
                etat = None
            out.append(c)
        else:
            if c == "/" and i + 1 < n and src[i + 1] == "/":
                etat = "//"
                out.append("  ")
                i += 2
                continue
            if c == "/" and i + 1 < n and src[i + 1] == "*":
                etat = "/*"
                out.append("  ")
                i += 2
                continue
            if c == '"':
                etat = '"'
            out.append(c)
        i += 1
    return "".join(out)


def main() -> int:
    echecs: list[str] = []

    # 1) Le libelle de phase par defaut : c'est lui qui s'affichait en boucle.
    # ATTENTION : il faut garder les CHAINES. `sans_commentaires` les blanchit, et
    # un premier jet cherchait donc `PHASE = "..."` dans du texte ou toutes les
    # chaines avaient disparu -- le banc s'est accuse lui-meme (« introuvable »).
    dbg = sans_commentaires_gardes_chaines((RACINE / "util/DebugLog.java").read_text(encoding="utf-8"))
    m = re.search(r'PHASE\s*=\s*"([^"]*)"', dbg)
    if m and "serveur" in m.group(1).lower():
        echecs.append(
            f"le libelle de phase par defaut contient « serveur » : {m.group(1)!r} -- "
            f"il s'affiche a chaque rapport de lag et fait croire au dev que le jeu "
            f"se croit en serveur")
    if not m:
        echecs.append("libelle de phase par defaut introuvable : le banc ne peut rien prouver")

    # 2) La sonde ne doit crier que pour une vraie gene.
    mod = sans_commentaires((RACINE / "DeepLuckyBlockMod.java").read_text(encoding="utf-8"))
    if "sondePireMs >= 2000L" not in mod:
        echecs.append(
            "la sonde de lag doit crier au-dela de 1 a 2 s, pas au-dela de 100 ms "
            "(sinon chaque rapport est un WARN et noie le journal : 9 WARN en 2 min "
            "le 29/11, dont « 6 ticks > 100 ms » sur 3 500)")
    if "isPaused()" not in mod:
        echecs.append(
            "la sonde doit ignorer les fenetres de pause : un menu ouvert n'est pas un "
            "ralentissement (183749 ms mesures en pause le 29/11 a 22:08:15)")
    if "LOGGER_SONDE.warn" in mod and "sondePireMs >= 2000L" not in mod:
        echecs.append("la sonde ecrit en WARN sans seuil de gene reelle")

    # 3) La sonde ne doit pas etre nommee comme un service serveur.
    if 'getLogger("deepluckyblock/ticks")' in mod:
        echecs.append("le logger de la sonde garde l'ancien nom « ticks » sans rapport")

    # 4) TOUTE PHASE DOIT SAVOIR SE TERMINER (T521).
    # Le run du 29/11 a rapporte « replantTrees 0/73 » a 22:12:15, 22:13:16 ET
    # 22:14:16 -- trois minutes d'affilee. Rien ne gelait : aucun setPhase() ne
    # remettait l'etiquette a zero, elle restait collee sur la derniere chose
    # faite. Un instrument qui ne dit jamais « c'est fini » fait accuser la
    # mauvaise chose, et c'est exactement ce qui s'est produit.
    prep = (RACINE / "procedures/StructureTerrainPrep.java").read_text(encoding="utf-8")
    attendu = [
        ("replantTrees se termine",
         r'done = true;\s*(?://[^\n]*\n\s*)*deepluckyblock\.util\.DebugLog\.setPhase\('),
        ("replantTrees en attente de halo le dit",
         r'setPhase\(\s*\n?\s*"replantTrees : attente du halo'),
    ]
    for nom, motif in attendu:
        if not re.search(motif, prep):
            echecs.append(
                f"{nom} : la phase reste collee apres la fin du travail, donc la sonde "
                f"attribue a la replantation des minutes ou elle ne fait rien")

    # 5) Le chronometre de tick doit exister et etre branche, pas seulement declare.
    if "chronometrerTick(server);" not in mod:
        echecs.append(
            "le chronometre de tick n'est pas appele dans la sonde : on mesurerait "
            "l'ecart entre deux rapports sans jamais dire ou passe le temps")
    if "tickPireNs" not in mod:
        echecs.append("le chronometre de tick n'est pas implemente")
    # Mesurer sans publier ne sert a rien : la valeur doit sortir dans le rapport.
    if not re.search(r'tickPireNs\s*/\s*1_000_000L', mod):
        echecs.append(
            "le pire tick execute n'est pas publie dans le rapport : on chronometre "
            "dans le vide, et le dev n'a toujours aucun chiffre a me montrer")

    if echecs:
        for e in echecs:
            print("!! " + e)
        print(f"!! serveurcheck : {len(echecs)} probleme(s)")
        return 1
    print("serveurcheck : OK (libelle neutre, sonde muette au repos, pause hors mesure, "
          "phases qui se terminent, tick chronometre)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
