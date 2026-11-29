#!/usr/bin/env python3
"""T509 -- BANC DE LA GARDE SOLO / SERVEUR.

Consigne dev (verbatim) : « faudrait mettre une guard qui verrifie si on se
connecte sur un serveur, et la se mettre en mode serveur, et si on est en solo
laisser en solo ».

Ce banc ne lit pas des intentions, il verifie des FAITS dans les sources :

  1. `ModeJeu` existe et lit bien `isDedicatedServer()` (la garde elle-meme).
  2. Aucune horloge de chantier ne reste en temps REEL sans passer par la garde :
     les budgets qui traversent des ticks (eau, habillage, replantation, talus,
     pose, file de generation, maintien de zone) doivent tous lire
     `ModeJeu.maintenantMs(...)`.
  3. Les budgets PAR TRANCHE (mesures dans un seul appel synchrone: `slice`,
     `maxStep`, `FINAL_SLICE_MS`, `PASTE_TICK_BUDGET_MS`, `TALUS` par tranche)
     ont le DROIT de rester en `nanoTime`/`currentTimeMillis` : une pause du
     solo ne peut pas s'y glisser, il n'y a pas de tick entre le debut et la fin.

Puis 3 MUTANTS doivent chacun etre detectes -- un banc qui ne casse jamais ne
prouve rien :

  M1 : retirer la branche solo de `ModeJeu.maintenantMs` (tout en temps reel).
  M2 : remettre `FIXWATER_PHASE_BUDGET_MS` sur l'horloge brute.
  M3 : remettre le garde-fou de `ChunkKeeper` sur l'horloge brute.

Sortie : 0 si tout est vert, 1 sinon.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "main" / "java"
MIRROR = ROOT / "src" / "main" / "resources" / "deepluckyblock_patch" / "FIXES_MCREATOR" / "src" / "main" / "java"

FICHIERS_GARDES = [
    "deepluckyblock/util/ModeJeu.java",
    "deepluckyblock/util/ChunkKeeper.java",
    "deepluckyblock/procedures/StructureTerrainPrep.java",
    "deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
    "deepluckyblock/procedures/Structures5Procedure.java",
    "deepluckyblock/DeepLuckyBlockMod.java",
]

# (fichier, extrait attendu, description)
ATTENDUS = [
    ("deepluckyblock/util/ModeJeu.java",
     "srv.isDedicatedServer()",
     "la garde interroge le serveur (dedie ou non)"),
    ("deepluckyblock/util/ModeJeu.java",
     "return level.getGameTime() * 50L;",
     "en solo l'horloge est le temps de JEU, pas le temps reel"),
    ("deepluckyblock/DeepLuckyBlockMod.java",
     "mode SOLO (serveur integre)",
     "le mode est annonce une fois au demarrage"),
    ("deepluckyblock/util/ChunkKeeper.java",
     "ModeJeu.maintenantMs(level) - z.lastKeepCallMs",
     "le garde-fou de zone ne compte plus les pauses du solo"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java",
     "ModeJeu.maintenantMs(level) - tChantier",
     "le budget des phases d'eau est sur l'horloge de chantier"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java",
     "ModeJeu.maintenantMs(level) - tChantier < DRESS_RETRY_HARD_DEADLINE_MS",
     "la deadline de l'habillage est sur l'horloge de chantier"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java",
     "ModeJeu.maintenantMs(level) - departChantier < DRESS_RETRY_HARD_DEADLINE_MS",
     "la deadline de la replantation est sur l'horloge de chantier"),
    ("deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
     "ModeJeu.maintenantMs(level) - t0 > TALUS_DEADLINE_MS",
     "la deadline du talus est sur l'horloge de chantier"),
    ("deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
     "ModeJeu.maintenantMs(j.level) - lakeBuildT0Ms > LAKE_TOTAL_DEADLINE_MS",
     "la deadline globale du lac est sur l'horloge de chantier"),
    ("deepluckyblock/procedures/Structures5Procedure.java",
     "ModeJeu.maintenantMs(level) - GENERATION_START_MS > GENERATION_TIMEOUT_MS",
     "le deblocage de la file de generation est sur l'horloge de chantier"),
]

# Horloges de chantier qui NE DOIVENT PLUS etre en temps reel nu.
INTERDITS = [
    ("deepluckyblock/util/ChunkKeeper.java", "System.currentTimeMillis() - z.lastKeepCallMs"),
    ("deepluckyblock/util/ChunkKeeper.java", "System.currentTimeMillis() - z.holdStartMs"),
    ("deepluckyblock/util/ChunkKeeper.java", "System.currentTimeMillis() - z.lastProgressMs"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java", "System.currentTimeMillis() - depart < DRESS_RETRY"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java", "System.currentTimeMillis() - t0 < DRESS_RETRY_HARD_DEADLINE_MS"),
    ("deepluckyblock/procedures/StructureTerrainPrep.java", "final long t0 = System.currentTimeMillis();"),
    ("deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java", "System.currentTimeMillis() - t0 > TALUS_DEADLINE_MS"),
    ("deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java", "System.currentTimeMillis() - t0 < TALUS_PRECHARGE_MS"),
    ("deepluckyblock/procedures/Structures5Procedure.java", "GENERATION_START_MS = System.currentTimeMillis();"),
]


def lire(rel: str) -> str:
    p = SRC / rel
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")


def verifier(verbose: bool = True) -> list[str]:
    """Retourne la liste des echecs (vide = vert)."""
    echecs: list[str] = []

    for rel, extrait, quoi in ATTENDUS:
        txt = lire(rel)
        if not txt:
            echecs.append(f"fichier absent : {rel}")
        elif extrait not in txt:
            echecs.append(f"{rel} : {quoi} -- extrait introuvable : {extrait!r}")

    for rel, extrait in INTERDITS:
        txt = lire(rel)
        if extrait in txt:
            echecs.append(f"{rel} : horloge restee en temps reel nu -> {extrait!r}")

    # T510 : UNE DUREE NE MELANGE PAS DEUX HORLOGES.
    #
    # Faute commise en T509 : un champ passe a l'horloge de chantier (temps de
    # jeu en solo) etait encore compare a System.currentTimeMillis(). Dans le log
    # du dev, la phase d'eau annoncait « 34 tranches, 1795979627570 ms » : une
    # DATE, pas une duree. Pire, ligne 812 du lac, une deadline comparait cette
    # date a un budget -- elle se croyait depassee des l'ouverture.
    #
    # La regle est simple et verifiable : tout champ d'horloge de chantier porte
    # un nom qui le dit (tChantier, departChantier, holdStartMs...). Tout ce qui
    # s'appelle `t0` reste en temps reel local, donc comparable a
    # System.currentTimeMillis(). Le controle refuse la rencontre des deux.
    CHANTIER = ("tChantier", "departChantier", "lakeBuildT0Ms", "GENERATION_START_MS",
                "holdStartMs", "lastKeepCallMs", "lastProgressMs", "deferSinceMs")
    for rel in ("deepluckyblock/procedures/StructureTerrainPrep.java",
                "deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
                "deepluckyblock/procedures/Structures5Procedure.java",
                "deepluckyblock/util/ChunkKeeper.java"):
        txt = lire(rel)
        if not txt:
            continue
        for nom in CHANTIER:
            for m in re.finditer(r"System\.currentTimeMillis\(\)\s*-\s*(?:[a-zA-Z_][a-zA-Z0-9_]*\.)?"
                                 + nom + r"\b", txt):
                ligne = txt.count("\n", 0, m.start()) + 1
                echecs.append(
                    f"{rel}:{ligne} : duree melangeant deux horloges -- "
                    f"System.currentTimeMillis() - {nom} alors que {nom} est "
                    f"pose a l'horloge de chantier. La valeur affichee serait "
                    f"une date (log du dev : 1795979627570 ms pour 34 tranches).")

    # T510 : un champ d'annonce/throttle reste en temps REEL. Il est compare a
    # System.currentTimeMillis() par construction ; lui donner une valeur de
    # chantier bloquait toutes les annonces du lac (minute de silence du 29/11).
    for rel in ("deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
                "deepluckyblock/procedures/Structures5Procedure.java",
                "deepluckyblock/procedures/StructureTerrainPrep.java"):
        txt = lire(rel)
        if not txt:
            continue
        for m in re.finditer(r"([a-zA-Z]+(?:LastAnnounce|AnnounceMs|LastLog|denierLog)[A-Za-z]*)\s*=\s*[^;]*ModeJeu\.maintenantMs", txt):
            ligne = txt.count("\n", 0, m.start()) + 1
            echecs.append(
                f"{rel}:{ligne} : le champ d'annonce {m.group(1)} recoit une valeur "
                f"d'horloge de chantier alors qu'il se compare au temps reel -- "
                f"les annonces seraient bloquees.")

    # T513 : le nom doit dire l'horloge, y compris pour une LOCALE.
    # Huitieme occurrence du meme defaut : `final long t0 = ModeJeu.maintenantMs(...)`
    # dans dressAndPlant, puis une duree affichee en System.currentTimeMillis().
    # La valeur imprimee etait une date (1795984077790 ms). Le controle porte
    # desormais sur toute DECLARATION, champ ou variable locale.
    for rel in ("deepluckyblock/procedures/StructureTerrainPrep.java",
                "deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java",
                "deepluckyblock/procedures/Structures5Procedure.java"):
        txt = lire(rel)
        if not txt:
            continue
        for m in re.finditer(r"long\s+(t0|depart)\s*=\s*(?:deepluckyblock\.util\.)?ModeJeu\.maintenantMs", txt):
            ligne = txt.count("\n", 0, m.start()) + 1
            echecs.append(
                f"{rel}:{ligne} : une variable d'horloge de chantier s'appelle "
                f"encore {m.group(1)}. Le nom doit dire l'horloge (tChantier), "
                f"sinon la prochaine relecture la compare au temps reel et "
                f"affiche une date.")

    # Le nom doit dire l'horloge : plus aucun champ de chantier ne s'appelle t0.
    for rel in ("deepluckyblock/procedures/StructureTerrainPrep.java",
                "deepluckyblock/procedures/Structures5Procedure.java"):
        txt = lire(rel)
        if re.search(r"final long t0;\s*//\s*T509 heur|final long t0;\s*//\s*horloge", txt):
            echecs.append(f"{rel} : un champ d'horloge de chantier s'appelle encore "
                          f"t0 -- le nom doit dire l'horloge.")

    # Le miroir doit etre identique a la source : le dev installe le miroir.
    for rel in FICHIERS_GARDES:
        a = SRC / rel
        b = MIRROR / rel
        if not b.exists():
            echecs.append(f"miroir absent : {rel}")
        elif a.exists() and a.read_bytes() != b.read_bytes():
            echecs.append(f"miroir desynchronise : {rel}")

    if verbose:
        if echecs:
            for e in echecs:
                print(f"  ECHEC  {e}")
        else:
            print(f"  OK  {len(ATTENDUS)} attendus, {len(INTERDITS)} interdits, "
                  f"{len(FICHIERS_GARDES)} miroirs")
    return echecs


def mutants() -> list[tuple[str, dict[str, tuple[str, str]], str]]:
    """(nom, {fichier: (avant, apres)}, extrait temoin qui doit disparaitre)."""
    return [
        ("M1 mode solo neutralise",
         {"deepluckyblock/util/ModeJeu.java":
          ("if (estSolo(level)) return level.getGameTime() * 50L;   // 20 ticks/s",
           "// mutant : plus de temps de jeu, tout en temps reel")},
         "temps de JEU, pas le temps reel"),
        ("M2 budget eau en temps reel",
         {"deepluckyblock/procedures/StructureTerrainPrep.java":
          ("ModeJeu.maintenantMs(level) - tChantier",
           "System.currentTimeMillis() - tChantier")},
         "duree melangeant deux horloges"),
        ("M4 horloge de chantier renommee t0",
         {"deepluckyblock/procedures/StructureTerrainPrep.java":
          ("final long tChantier = deepluckyblock.util.ModeJeu.maintenantMs(level); // T509 : horloge de chantier\n        final int outerRing",
           "final long t0 = deepluckyblock.util.ModeJeu.maintenantMs(level); // T509 : horloge de chantier\n        final int outerRing")},
         "une variable d'horloge de chantier s'appelle"),
        ("M3 garde-fou de zone en temps reel",
         {"deepluckyblock/util/ChunkKeeper.java":
          ("ModeJeu.maintenantMs(level) - z.lastKeepCallMs",
           "System.currentTimeMillis() - z.lastKeepCallMs")},
         "garde-fou de zone"),
    ]


def main() -> int:
    print("T509 -- garde solo / serveur")
    echecs = verifier()
    if echecs:
        print(f"BANC ROUGE : {len(echecs)} probleme(s)")
        return 1

    sauvegardes: dict[Path, bytes] = {}
    try:
        for nom, edits, temoin in mutants():
            for rel, (avant, apres) in edits.items():
                p = SRC / rel
                if p not in sauvegardes:
                    sauvegardes[p] = p.read_bytes()
                txt = p.read_text(encoding="utf-8")
                if avant not in txt:
                    print(f"  ECHEC  mutant {nom} : motif absent dans {rel}")
                    return 1
                p.write_text(txt.replace(avant, apres), encoding="utf-8")
            erreurs = verifier(verbose=False)
            detecte = any(temoin in e for e in erreurs)
            print(f"  {'OK' if detecte else 'ECHEC'}  mutant {nom} : "
                  f"{'detecte' if detecte else 'PAS DETECTE'}")
            if not detecte:
                print(f"        erreurs vues : {erreurs}")
                return 1
            for p, data in sauvegardes.items():
                p.write_bytes(data)
            sauvegardes.clear()
    finally:
        for p, data in sauvegardes.items():
            p.write_bytes(data)

    total = len(mutants())
    print(f"T509 VERT : la garde est en place, {total} mutants sur {total} detectes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
