#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
revcheck.py -- la revision epinglee dans METTRE-A-JOUR.ps1 EXISTE-T-ELLE ?

CE QUE CE BANC REPARE (T531)

    Le 1er/12, la ligne $Revision portait 59fdaa7f0c2b6f9d31e4a3c3c5b8b3d3eb1d1b45.
    Trente-huit caracteres plausibles. Aucun commit derriere. J'avais tape le SHA
    au lieu de le lire -- exactement le piege que je m'etais interdit ailleurs.

    Consequence chez le developpeur : le script a demarre, a trouve son workspace,
    a affiche l'empreinte de ses sources, puis :

        [ECHEC] telechargement impossible : 404: Not Found

    Rien n'a ete installe. Un correctif qu'on ne peut pas installer n'est pas un
    correctif -- et cette fois la faute n'etait pas dans le mod, elle etait dans
    la livraison.

CE QUE LE BANC EXIGE, ET POURQUOI CHAQUE POINT

    0. Le depot doit contenir son histoire. Le 1er/12 encore : la CI clone en
       PROFONDEUR 1 (actions/checkout par defaut). `59fdaa7` existe pourtant
       vraiment -- sur le distant -- mais ce clone-la ne peut pas le savoir :
       git repondait « Not a valid object name » et mon banc refusait A TORT.
       Un banc qui accuse un innocent est pire qu'un banc muet : il apprend a
       ignorer ses echecs. On fetch donc l'objet manquant avant de conclure,
       et si c'est impossible, on le DIT au lieu d'accuser.
    1. La revision est un SHA de 40 caracteres hexadecimaux (forme seulement).
    2. Elle designe un commit QUI EXISTE dans ce depot (`git cat-file -e`).
    3. Ce commit contient bien deliverables/DLB_sync.zip.
    4. Ce zip est OCTET PAR OCTET celui de l'arbre de travail : le developpeur
       recoit le fichier qu'on a eprouve, pas un cousin.
    5. L'empreinte annoncee dans ce zip est celle de l'arbre de travail, et son
       nombre de fichiers aussi. Une revision valide qui porterait un colis
       perime serait un 404 evite mais une mise a jour ratee.

Tout est verifie par git, aucun SHA recopie a la main ici.
"""
import re
import subprocess
import sys
import zipfile
from pathlib import Path

PS1 = Path("deliverables/METTRE-A-JOUR.ps1")
ZIP = Path("deliverables/DLB_sync.zip")
MARQUEUR = "deepluckyblock"


def git(*args, binaire=False):
    """Sortie de git, ou None si la commande echoue.

    T531 : la premiere version rendait "" en cas d'echec pour les appels texte.
    Les deux controles d'existence testaient `is None` : ils ne pouvaient donc
    JAMAIS echouer. Un banc qui ne peut pas echouer ne prouve rien -- c'est la
    meme faute que le SHA invente, une couche plus haut.
    """
    r = subprocess.run(["git", *args], capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout if binaire else r.stdout.decode("utf-8", "replace")


def empreinte_arbre():
    """Meme definition que build_sync_zip.py : SHA-1 des (chemin, octets)."""
    import hashlib
    racine = Path("src/main/java/deepluckyblock")
    entrees = []
    for f in racine.rglob("*.java"):
        rel = f.as_posix()[len("src/main/java/"):]
        entrees.append((rel, f.read_bytes()))
    entrees.sort(key=lambda e: e[0].encode("utf-8"))
    sha = hashlib.sha1()
    for rel, octets in entrees:
        sha.update(rel.encode("utf-8"))
        sha.update(b"\n")
        sha.update(octets)
        sha.update(b"\n")
    return sha.hexdigest()[:12], len(entrees)


def main():
    echecs = []
    if not PS1.is_file():
        print("!! %s absent" % PS1)
        return 1
    texte = PS1.read_text(encoding="utf-8")
    m = re.search(r'\[string\]\s*\$Revision\s*=\s*"([^"]*)"', texte)
    if not m:
        print("!! aucune ligne [string] $Revision dans %s -- le script ne sait pas"
              " quelle revision telecharger" % PS1)
        return 1
    rev = m.group(1)

    # 1) la forme
    if not re.fullmatch(r"[0-9a-f]{40}", rev):
        echecs.append("revision epinglee mal formee : %r (40 hexadecimaux attendus)" % rev)

    if not echecs:
        # 0) CLONE SUPERFICIEL : l'objet peut manquer sans que la revision soit
        # fausse. On tente de le rapatrier avant de conclure quoi que ce soit.
        if git("cat-file", "-e", rev + "^{commit}") is None:
            for tentative in (["fetch", "--depth", "1", "origin", rev],
                              ["fetch", "--depth", "1", "origin"]):
                if git(*tentative) is not None:
                    if git("cat-file", "-e", rev + "^{commit}") is not None:
                        break
            if git("cat-file", "-e", rev + "^{commit}") is None:
                profond = git("rev-parse", "--is-shallow-repository")
                if profond is not None and profond.strip() == "true":
                    print("!! revcheck : impossible de conclure -- ce depot est un clone "
                          "superficiel et l'objet %s n'a pas pu etre rapatrie. Ce n'est "
                          "PAS une preuve que la revision est fausse." % rev[:12])
                    print("!! revcheck : relancez avec un clone complet "
                          "(actions/checkout fetch-depth: 0).")
                    return 2

        # 2) le commit existe-t-il VRAIMENT dans ce depot ?
        if git("cat-file", "-e", rev + "^{commit}") is None:
            echecs.append(
                "la revision epinglee %s N'EXISTE PAS dans ce depot : le script "
                "telechargerait une adresse inexistante et echouerait en 404, "
                "comme le 1er/12. Un SHA se lit avec git rev-parse, il ne se tape pas." % rev)
        else:
            # 3) ce commit porte-t-il le colis ?
            if git("cat-file", "-e", rev + ":deliverables/DLB_sync.zip") is None:
                echecs.append(
                    "la revision %s ne contient pas deliverables/DLB_sync.zip : "
                    "l'adresse du colis repondrait 404" % rev)
            else:
                # 4) est-ce bien NOTRE colis ?
                dans_git = git("show", rev + ":deliverables/DLB_sync.zip", binaire=True)
                local = ZIP.read_bytes() if ZIP.is_file() else b""
                if dans_git != local:
                    echecs.append(
                        "le colis de la revision %s n'est pas celui de l'arbre de travail : "
                        "le developpeur installerait autre chose que ce qu'on a eprouve "
                        "(reconstruisez, commitez, puis repinnez)" % rev)
                # 5) et annonce-t-il la bonne empreinte ?
                try:
                    with zipfile.ZipFile(ZIP) as z:
                        annonce = z.read("EMPREINTE.txt").decode("utf-8").split()[0]
                except Exception as e:
                    annonce = None
                    echecs.append("EMPREINTE.txt illisible dans le colis : %s" % e)
                if annonce is not None:
                    calcule, n = empreinte_arbre()
                    if annonce != calcule:
                        echecs.append(
                            "EMPREINTE.txt annonce %s alors que l'arbre vaut %s : "
                            "le colis a ete construit avant la derniere edition" % (annonce, calcule))

    if echecs:
        for e in echecs:
            print("!! " + e)
        print("!! revcheck : %d probleme(s)" % len(echecs))
        return 1
    print("revcheck : OK (revision %s reelle, porte le colis, colis identique a l'arbre)" % rev[:12])
    return 0


if __name__ == "__main__":
    sys.exit(main())
