#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Banc « menage » : le script de mise a jour supprime-t-il SANS RISQUE ?

Contexte (T553). Jusqu'ici METTRE-A-JOUR.ps1 copiait src/main/java et
s'arretait la. Il ne pouvait donc pas reparer les ressources (pack.mcmeta,
mixins) et surtout il n'effacait rien : un fichier retire du depot survivait
sur le poste et continuait d'etre compile.

Le script sait maintenant deux choses de plus, et ce banc verifie la seule qui
peut faire tres mal : LA SUPPRESSION.

Ce qu'on controle, dans l'ordre du danger :

  A. Aucun chemin de la liste de menage n'existe encore dans le depot.
     Si un chemin vivant y figurait, le script effacerait du code bon chez le
     developpeur. C'est le scenario catastrophe : perte de travail, sans
     sauvegarde intelligente. A doit passer AVANT tout le reste.

  B. La liste vient bien du colis et non du script. Une liste codee en dur
     derive des le lendemain et oblige a relivrer le script pour chaque
     fichier retire -- exactement ce qui a produit le bug d'origine.

  C. Le bloc code-en-dur qui doublonnait la liste a disparu du script
     ($retires = @( ... )). Deux sources de verite pour une suppression,
     c'est une source de trop.

  D. Les chemins de la liste sont relatifs au workspace, sans chemin absolu,
     sans remontee de dossier (..), sans lettre de lecteur : le script les
     joint a $Workspace, un chemin absolu dans la liste ferait Remove-Item
     ailleurs que dans le workspace.

  E. Chaque fichier de correction annonce dans le colis y est reellement,
     et existe aussi dans le depot (sinon on livrerait une correction fantome).

  F. Le script emploie Remove-Item sur la liste et non un simple message.

Sortie : une ligne par controle, code retour 0 si tout passe.

Usage :
    python3 tools/menagecheck.py
"""

import os
import re
import sys
import zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = ["deliverables/METTRE-A-JOUR.ps1"]
COLIS = os.path.join(RACINE, "deliverables", "DLB_sync.zip")
BUILD = "tools/build_sync_zip.py"


def lire(rel):
    with open(os.path.join(RACINE, rel), "rb") as f:
        return f.read().decode("utf-8", "replace")


def main():
    echecs = []
    lignes = []

    def ok(nom, detail=""):
        lignes.append(("ok", nom, detail))

    def ko(nom, detail):
        lignes.append(("ECHEC", nom, detail))
        echecs.append(nom)

    # ---- chargement ---------------------------------------------------
    if not os.path.isfile(COLIS):
        print("ECHEC 0 : colis introuvable : %s" % COLIS)
        print("           lancez d'abord python3 tools/build_sync_zip.py")
        return 1
    try:
        with zipfile.ZipFile(COLIS) as z:
            noms = z.namelist()
            if "A_SUPPRIMER.txt" not in noms:
                # Une liste vide est legitime (plus rien a retirer). Une liste
                # ABSENTE est un defaut d'empaquetage : le script croirait
                # n'avoir rien a faire, et personne ne le verrait.
                ko("0 liste presente dans le colis",
                   "A_SUPPRIMER.txt manque : le menage deviendrait silencieux")
                brut = ""
            else:
                brut = z.read("A_SUPPRIMER.txt").decode("utf-8", "replace")
    except zipfile.BadZipFile:
        print("ECHEC 0 : colis illisible (zip corrompu)")
        return 1

    entrees = []
    for l in brut.splitlines():
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        entrees.append(l)

    ok("0 liste lue", "%d chemin(s) declare(s) perimes" % len(entrees))

    # ---- A. aucun chemin vivant -------------------------------------
    vivants = []
    for e in entrees:
        # Un MOTIF "**/x" n'est pas un chemin : il ne peut pas "exister encore".
        # On verifie a la place qu'aucun fichier du depot n'y repond, sinon le
        # script effacerait du code vivant.
        if e.startswith("**/"):
            nom = e[3:]
            trouves = []
            for d, _, fs in os.walk(os.path.join(RACINE, "src")):
                if nom in fs:
                    trouves.append(os.path.join(d, nom))
            if trouves:
                vivants.append(e + " -> " + trouves[0])
            continue
        p = os.path.join(RACINE, e.replace("/", os.sep))
        if os.path.exists(p):
            vivants.append(e)
    if vivants:
        ko("A liste sans chemin vivant",
           "%d chemin(s) existent ENCORE dans le depot : %s"
           % (len(vivants), ", ".join(vivants[:3])))
    else:
        ok("A liste sans chemin vivant",
           "aucun des %d chemins n'existe dans le depot" % len(entrees))

    # ---- B/F. la liste vient du colis, et elle est VRAIMENT utilisee ---
    #
    # Piege rencontre en ecrivant ce banc : chercher "A_SUPPRIMER.txt" dans le
    # texte entier du script ne prouve rien. Un simple COMMENTAIRE qui nomme le
    # fichier suffisait a faire passer le controle alors que le script pouvait
    # ne plus jamais l'ouvrir. On ne cherche donc que dans le CODE : les lignes
    # de commentaire sont retirees avant l'examen.
    for rel in SCRIPTS:
        txt = lire(rel)
        code = "\n".join(l for l in txt.splitlines()
                          if not l.lstrip().startswith("#"))
        base = os.path.basename(rel)
        if "A_SUPPRIMER.txt" in code:
            ok("B %s lit la liste du colis" % base)
        else:
            ko("B %s lit la liste du colis" % base,
               "A_SUPPRIMER.txt absent du CODE (un commentaire ne suffit pas)")
        if "Remove-Item" in code and "A_SUPPRIMER" in code:
            ok("F %s supprime avec Remove-Item" % base)
        else:
            ko("F %s supprime avec Remove-Item" % base,
               "aucune suppression reelle branchee sur la liste")

    # ---- C. plus de liste codee en dur ------------------------------
    txt = lire(SCRIPTS[0])
    if re.search(r"\$retires\s*=\s*@\(", txt):
        ko("C plus de liste en dur", "$retires = @( ... ) toujours present")
    else:
        ok("C plus de liste en dur", "le tableau $retires a disparu")

    # ---- D. chemins relatifs et surs -------------------------------
    mauvais = []
    for e in entrees:
        # Un motif "**/nom" est accepte : il est relatif, sans remontee, et le
        # script le developpe sous $Workspace. Il ne peut donc pas sortir du
        # workspace -- ce que ce controle protege.
        if e.startswith("**/") and "/" not in e[3:] and e[3:] != "":
            if ".." in e[3:]:
                mauvais.append(e)
            continue
        if e.startswith("/") or e.startswith("\\") or ".." in e.split("/") \
                or re.match(r"^[A-Za-z]:", e):
            mauvais.append(e)
    if mauvais:
        ko("D chemins relatifs au workspace",
           "chemin(s) absolu(s) ou remontants : %s" % ", ".join(mauvais[:3]))
    else:
        ok("D chemins relatifs au workspace",
           "%d chemin(s) tous relatifs" % len(entrees))

    # ---- E. corrections reelles ------------------------------------
    b = lire(BUILD)
    m = re.search(r"CORRECTIONS\s*=\s*\[(.*?)\]", b, re.S)
    if not m:
        ko("E corrections declarees", "bloc CORRECTIONS introuvable dans %s" % BUILD)
        corrections = []
    else:
        corrections = re.findall(r'"([^"]+)"', m.group(1))
    absents_repo = [c for c in corrections
                    if not os.path.isfile(os.path.join(RACINE, c.replace("/", os.sep)))]
    absents_zip = [c for c in corrections if c not in noms]
    if absents_repo:
        ko("E corrections existent dans le depot",
           "%s" % ", ".join(absents_repo[:3]))
    elif absents_zip:
        ko("E corrections presentes dans le colis",
           "%s" % ", ".join(absents_zip[:3]))
    else:
        ok("E corrections reelles",
           "%d correction(s) presentes au depot ET dans le colis" % len(corrections))

    # ---- rendu ------------------------------------------------------
    for etat, nom, detail in lignes:
        print("  %-5s %-42s %s" % (etat, nom, detail))
    print()
    if echecs:
        print("menagecheck : %d ECHEC(S) : %s" % (len(echecs), ", ".join(echecs)))
        return 1
    print("menagecheck : %d/%d verrous OK" % (len(lignes), len(lignes)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
