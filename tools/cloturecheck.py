#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cloturecheck -- le jeu ne doit RIEN laisser sur le disque apres une fermeture normale.

POURQUOI CE BANC EXISTE
    Le developpeur l'a signale, et il avait raison : depuis T535 le jeu ecrivait
    dlb_arret.txt a CHAQUE fermeture, y compris quand tout se passait bien. Un
    joueur qui quitte simplement le jeu se retrouvait avec un fichier de
    diagnostic dans son dossier. Ce n'est pas publiable.

    Le fichier doit devenir un DOSSIER DE DIAGNOSTIC : absent quand tout va
    bien, present quand la fermeture est anormale -- et dans ce cas seulement.

CE QUE CE BANC VERIFIE
    1. la regle, simulee hors du jeu, sur cinq fermetures reelles ou typiques :
       aucune pour 5 s et 8,5 s (mesures normales), une pour 40 s (run 13),
       une pour un blocage a 3 s (run 10) et un a 15 s ;
    2. le code : le drapeau n'est pas leve au demarrage, l'echeance du cas fige
       existe, et les seuils du code sont ceux que la simulation emploie.

    Pourquoi 10 s et pas moins : les fermetures normales mesurees vont jusqu'a
    8,5 s. Un seuil plus bas ecrirait un fichier chez des joueurs sains.
    Pourquoi 30 s pour le cas fige : dans ce cas la le jeu ne se ferme jamais,
    donc le fichier n'est pas un dechet -- c'est le seul temoin qui reste.

USAGE
    python3 tools/cloturecheck.py
    -> code de sortie 0 si vert, 1 si rouge
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MOD = RACINE / "src/main/java/deepluckyblock/DeepLuckyBlockMod.java"
DEBUGLOG = RACINE / "src/main/java/deepluckyblock/util/DebugLog.java"

SEUIL = 10_000
ECHEANCE = 30_000


class FauxDebugLog:
    def __init__(self):
        self.autorise = False
        self.disque = []

    def autoriserFichier(self):
        self.autorise = True

    def fichierAutorise(self):
        return self.autorise

    def traceFichier(self, msg):
        if self.autorise:
            self.disque.append(msg)


class Sonde:
    """Reproduction fidele de memoireSonde / ecrireMemoireSonde / veille."""

    def __init__(self, dl):
        self.dl = dl
        self.memoire = []
        self.debut = None
        self.echeance = None

    def demarrer(self, t0):
        self.debut = t0
        self.echeance = t0 + ECHEANCE

    def ligne(self, msg, t):
        self.memoire.append(msg)
        self.verifier(t)

    def verifier(self, t):
        if self.dl.fichierAutorise():
            return
        if self.debut is not None and (t - self.debut) > SEUIL:
            self.ecrire()
        elif self.echeance is not None and t > self.echeance:
            self.ecrire()

    def ecrire(self):
        self.dl.autoriserFichier()
        self.dl.traceFichier("=== fermeture anormalement longue : diagnostic conserve ===")
        for l in self.memoire:
            self.dl.traceFichier(l)


def simule(tic_ms, bloque_a_ms=None, limite=90_000):
    """tic_ms : duree d'une fermeture qui se termine.
       bloque_a_ms : instant du blocage definitif (plus aucune ligne du jeu)."""
    dl = FauxDebugLog()
    s = Sonde(dl)
    s.demarrer(0)
    t = 0
    while t < limite:
        t += 1_000
        if bloque_a_ms is not None and t > bloque_a_ms:
            # La veille de sauvegarde bat toujours : c'est elle qui tranche.
            s.verifier(t)
            continue
        if bloque_a_ms is None and t >= tic_ms:
            s.verifier(t)
            break
        s.ligne("t+%d s" % (t // 1_000), t)
    return len(dl.disque) > 0


CAS = [
    ("fermeture normale 5 s", 5_000, None, False),
    ("fermeture normale 8,5 s (run 11)", 8_500, None, False),
    ("fermeture lente 40 s (run 13)", 40_000, None, True),
    ("blocage net a 3 s (run 10)", 0, 3_000, True),
    ("blocage net a 15 s", 0, 15_000, True),
]


def main() -> int:
    echecs = []
    print("Regle : aucun fichier si la fermeture est normale, sinon un diagnostic.")
    for nom, d, b, attendu in CAS:
        ecrit = simule(d, b)
        marque = "OK" if ecrit == attendu else "FAUX"
        if ecrit != attendu:
            echecs.append(
                "%s : attendu %s, obtenu %s"
                % (nom, "ECRIT" if attendu else "AUCUN", "ECRIT" if ecrit else "AUCUN"))
        print("  %-34s fichier %-5s  %s" % (nom, "ECRIT" if ecrit else "AUCUN", marque))

    mod = MOD.read_text(encoding="utf-8")
    debuglog = DEBUGLOG.read_text(encoding="utf-8")
    sans_com = re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", debuglog, flags=re.S))
    if not re.search(r"boolean ARROSAGE_AUTORISE\s*;", sans_com):
        if re.search(r"boolean ARROSAGE_AUTORISE\s*=\s*true", debuglog):
            echecs.append(
                "le drapeau est leve au demarrage : le fichier s'ecrirait des la "
                "premiere fermeture")
        else:
            echecs.append("le drapeau ARROSAGE_AUTORISE a disparu de DebugLog")
    if not re.search(r"ECHEANCE_BLOCAGE_MS = 30_000L", mod):
        echecs.append(
            "l'echeance du cas fige n'est pas de 30 s : une fermeture silencieuse ne "
            "produirait aucun fichier, et le run 10 resterait sans temoin")
    if not re.search(r"SEUIL_ECRITURE_MS = 10_000L", mod):
        echecs.append(
            "le seuil d'ecriture n'est pas de 10 s : sous cette valeur, les fermetures "
            "normales mesurees (jusqu'a 8,5 s) laisseraient un fichier")
    for seuil_simule, nom in ((SEUIL, "SEUIL_ECRITURE_MS"), (ECHEANCE, "ECHEANCE_BLOCAGE_MS")):
        m = re.search(nom + r" = ([\d_]+)L", mod)
        if m and int(m.group(1).replace("_", "")) != seuil_simule:
            echecs.append(
                "%s vaut %s dans le code mais %d dans cette simulation : la regle "
                "verifiee n'est plus celle qui est livree"
                % (nom, m.group(1), seuil_simule))

    if echecs:
        for e in echecs:
            print("!! " + e)
        print("!! cloturecheck : %d probleme(s)" % len(echecs))
        return 1
    print("cloturecheck : OK (aucun fichier sur fermeture normale, diagnostic sur "
          "fermeture anormale, seuils identiques au code)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
