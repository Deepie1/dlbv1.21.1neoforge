#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
devscancheck -- L'OUTIL DE SCAN DE TERRAIN A DISPARU, ET IL DOIT LE RESTER.

DevTerrainScan.java (2 964 lignes, commande /dlbscan, ~40 Mo de fichiers ecrits
dans <monde>/dlb_scan/) etait un outil de diagnostic. Le dev a pose la condition
des le premier jour : « cette fonction ne devait servir qu'a toi ». Autrement dit
le mod doit fonctionner SANS elle, et rien dans le jeu ne doit en dependre.

Ce banc a change de camp. Il verifiait autrefois que l'outil restait jetable ;
il verifie maintenant qu'il est PARTI, et qu'il ne peut pas revenir par la
petite porte :

  VERROU 1 -- le fichier n'existe plus, ni dans les sources ni dans le miroir
              FIXES_MCREATOR que le script de reparation Gradle recopie ;
  VERROU 2 -- aucune source du mod ne nomme la classe : une seule reference et
              la compilation casse chez le dev, avec un message qui ne dit pas
              pourquoi (le fichier, lui, ne serait plus la) ;
  VERROU 3 -- le script de reparation Gradle SUPPRIME le fichier du workspace.
              C'est le point qu'on oublie : un colis de sources ajoute et ecrase,
              il ne supprime jamais. Sans cette entree, la copie du poste de
              travail survivrait indefiniment a la suppression dans le depot et
              continuerait de compiler, donc de tourner, sans que rien ne le dise ;
  VERROU 4 -- la commande /dlbscan n'est plus enregistree nulle part, et plus
              aucune source n'ecrit dans un dossier dlb_scan ;
  VERROU 5 -- la banniere de diagnostic SlbDiagnostics a suivi le meme chemin :
              fichier absent, appel retire de init, suppression listee dans le
              script Gradle. Elle n'etait plus appelee que par cette banniere.

Usage :  python3 src/main/resources/deepluckyblock_patch/tools/devscancheck.py [racine]
Sortie :  code 0 si les cinq verrous tiennent, 1 sinon.
"""

import io
import os
import re
import sys

OUTIL = 'src/main/java/deepluckyblock/dev/DevTerrainScan.java'
MIROIR = ('src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/'
          'src/main/java/deepluckyblock/dev/DevTerrainScan.java')
DIAG = 'src/main/java/deepluckyblock/SlbDiagnostics.java'
GRADLE = 'src/main/resources/deepluckyblock_patch/tools/deep-lucky-block-patch.gradle'
JAVA = 'src/main/java/deepluckyblock'


def lire(racine, rel):
    chemin = os.path.join(racine, rel)
    if not os.path.exists(chemin):
        return None
    with io.open(chemin, encoding='utf-8') as f:
        return f.read()


def sans_commentaires(src):
    """Retire blocs et lignes de commentaire : une regle ne mord jamais sur la prose."""
    src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
    src = re.sub(r'(?m)//.*$', '', src)
    return src


def sources(racine):
    """Tous les .java du mod, en chemin relatif a la racine."""
    base = os.path.join(racine, JAVA)
    for dossier, _, fichiers in os.walk(base):
        for f in fichiers:
            if f.endswith('.java'):
                yield os.path.relpath(os.path.join(dossier, f), racine).replace(os.sep, '/')


def code_de(racine):
    """Concatene le CODE (hors commentaires) de toutes les sources, avec son origine."""
    morceaux = []
    for rel in sorted(sources(racine)):
        texte = lire(racine, rel)
        if texte is None:
            continue
        morceaux.append((rel, sans_commentaires(texte)))
    return morceaux


def controler(racine='.'):
    echecs = []

    # ------------------------------------------------------------------ VERROU 1
    # Le fichier est parti, des deux cotes. Le miroir compte autant que les
    # sources : c'est lui que le script de reparation recopie dans le workspace,
    # donc un miroir oublie ressusciterait l'outil au prochain build -- et le
    # VERROU 2 dirait alors « nomme nulle part », ce qui serait vrai et trompeur.
    for rel, role in ((OUTIL, 'sources'), (MIROIR, 'miroir')):
        if os.path.exists(os.path.join(racine, rel)):
            echecs.append('VERROU 1 : %s encore present dans les %s -- l\'outil de scan '
                          'a ete retire du depot, sa copie aussi' % (rel, role))

    # ------------------------------------------------------------------ VERROU 2
    # Aucune source ne nomme la classe morte.
    for rel, code in code_de(racine):
        if 'DevTerrainScan' in code:
            echecs.append('VERROU 2 : %s nomme encore DevTerrainScan dans son CODE -- la '
                          'compilation casserait chez le dev sans que le fichier soit la' % rel)

    # ------------------------------------------------------------------ VERROU 3
    # Le script de reparation supprime les copies deja installees.
    gradle = lire(racine, GRADLE)
    if gradle is None:
        echecs.append('VERROU 3 : %s introuvable' % GRADLE)
    else:
        # On lit le CODE du script, pas ses commentaires : il explique en prose
        # quel outil a ete retire, et une regle qui mord sur une phrase est un
        # faux positif (lecon du VERROU 7 de la version precedente).
        corps = sans_commentaires(gradle)
        for nom in ('src/main/java/deepluckyblock/dev/DevTerrainScan.java',
                    'src/main/java/deepluckyblock/SlbDiagnostics.java'):
            if nom not in corps:
                echecs.append('VERROU 3 : %s n\'est pas dans la liste de suppression du '
                              'script Gradle -- la copie du workspace survivrait et '
                              'continuerait de compiler' % nom)

    # ------------------------------------------------------------------ VERROU 4
    # La commande n'est plus enregistree, et plus rien n'ecrit de dossier dlb_scan.
    for rel, code in code_de(racine):
        if re.search(r'"dlbscan"|literal\(\s*"dlbscan"', code):
            echecs.append('VERROU 4 : %s enregistre encore la commande /dlbscan' % rel)
        if 'dlb_scan' in code:
            echecs.append('VERROU 4 : %s ecrit encore dans un dossier dlb_scan -- plus '
                          'aucune trace de diagnostic ne doit sortir du jeu' % rel)

    # ------------------------------------------------------------------ VERROU 5
    # La banniere de diagnostic est partie avec lui, et sans appel orphelin.
    if os.path.exists(os.path.join(racine, DIAG)):
        echecs.append('VERROU 5 : %s encore present -- il n\'etait plus appele que par la '
                      'banniere retiree de DeepLuckyBlockMod.init' % DIAG)
    for rel, code in code_de(racine):
        if 'SlbDiagnostics' in code:
            echecs.append('VERROU 5 : %s appelle encore SlbDiagnostics -- la compilation '
                          'casserait' % rel)

    if echecs:
        for e in echecs:
            print('ECHEC  %s' % e)
        print('devscancheck : %d verrou(x) rompu(s)' % len(echecs))
        return 1

    print('devscancheck : 5 verrous tiennent -- scan de terrain absent des sources et du '
          'miroir, nomme par aucune classe, supprime des workspaces par le script Gradle, '
          'commande /dlbscan desenregistree, aucune ecriture dlb_scan, '
          'banniere de diagnostic retiree sans appel orphelin')
    return 0


if __name__ == '__main__':
    sys.exit(controler(sys.argv[1] if len(sys.argv) > 1 else '.'))
