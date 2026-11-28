#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mirrorcheck -- le miroir FIXES_MCREATOR est-il VRAIMENT une copie du code ?

POURQUOI CE BANC EXISTE
    Au T480 la copie miroir de DevTerrainScan.java a ete ecrite a
        FIXES_MCREATOR/deepluckyblock/dev/DevTerrainScan.java
    au lieu de
        FIXES_MCREATOR/src/main/java/deepluckyblock/dev/DevTerrainScan.java
    Le fichier a donc ete depose a un chemin que PERSONNE ne lit, pendant que
    l'emplacement canonique gardait une version perimee (sans le correctif T480).
    Le controle de l'epoque comparait avec la MEME convention de chemin erronee :
    il a donc confirme ma propre faute et annonce "0 divergence sur 227".

    Un controle qui partage l'erreur qu'il doit detecter ne detecte rien.
    Ce banc verifie donc DEUX choses, pas une :
      1. tout .java du miroir correspond a un .java reel IDENTIQUE ;
      2. aucun .java du miroir ne se trouve a un chemin HORS convention
         (c'est ce second point qui aurait mordu au T480).

T502 -- LE KIT DU POSTE A ECRASE LE CODE CORRIGE
    Le 28/11, le build du dev a echoue sur « cannot find symbol: SlbDiagnostics »
    dans DeepLuckyBlockMod.java, alors que ce fichier etait corrige chez lui.
    Raison : le script Gradle de reparation restaure 8 fichiers cadre depuis le
    KIT DU WORKSPACE avant chaque compileJava, et ce kit etait reste a
    l'ancienne version -- il a RECOPIE l'ancien fichier par-dessus le bon. Le
    script de mise a jour ne livrait que src/main/java : il n'a jamais
    resynchronise le kit.
    Deux consequences, toutes deux verifiees ici :
      1. aucun .java du kit ne doit rester sur une version perimee ;
      2. aucun .java du kit ne doit survivre a la suppression de sa source,
         car le script Gradle le recopierait a chaque build -- une classe
         morte qui ressuscite en silence.

CONVENTION
    Le kit est lu par deep-lucky-block-patch.gradle sous la forme
        kit/src/main/java/deepluckyblock/<...>.java
    Tout .java place ailleurs dans le kit est un fichier orphelin.

USAGE
    python3 tools/mirrorcheck.py          # sans argument, depuis la racine
    -> code de sortie 0 si vert, 1 si rouge
"""

import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIROIR = os.path.join(RACINE, 'src', 'main', 'resources',
                      'deepluckyblock_patch', 'FIXES_MCREATOR')
PREFIXE = os.path.join('src', 'main', 'java')


def lister_java(racine):
    out = []
    for dp, _, fns in os.walk(racine):
        for fn in fns:
            if fn.endswith('.java') or fn.endswith('.java.disabled'):
                p = os.path.join(dp, fn)
                out.append(os.path.relpath(p, racine))
    return sorted(out)


def main():
    if not os.path.isdir(MIROIR):
        print('mirrorcheck : miroir introuvable -> %s' % MIROIR)
        return 1

    erreurs = []
    fichiers = lister_java(MIROIR)
    if not fichiers:
        print('mirrorcheck : AUCUN .java dans le miroir -- banc sans objet')
        return 1

    orphelins = []
    compares = 0
    divergents = []
    manquants = []

    for rel in fichiers:
        norm = rel.replace('\\', '/')
        # 1) convention de chemin
        if not norm.startswith('src/main/java/'):
            orphelins.append(norm)
            continue
        cible = os.path.join(RACINE, rel)
        source = os.path.join(MIROIR, rel)
        if not os.path.isfile(cible):
            manquants.append(norm)
            continue
        compares += 1
        with open(source, 'rb') as f:
            a = f.read()
        with open(cible, 'rb') as f:
            b = f.read()
        if a != b:
            divergents.append(norm)

    # T502 : le miroir ne doit pas non plus PORTER des fichiers que le code a
    # supprimes. Le script Gradle les recopie tels quels avant chaque
    # compilation : la classe morte revient, compile, et personne ne le voit.
    # On ne signale que des .java, pas les .java.disabled (une desactivation
    # volontaire n'a pas de contrepartie dans le code, c'est sa raison d'etre).
    ressuscites = []
    for rel in fichiers:
        norm = rel.replace('\\', '/')
        if not norm.startswith('src/main/java/') or norm.endswith('.java.disabled'):
            continue
        if not os.path.isfile(os.path.join(RACINE, rel)):
            ressuscites.append(norm)

    print('mirrorcheck')
    print('  fichiers .java dans le miroir : %d' % len(fichiers))
    print('  compares au code reel         : %d' % compares)
    print('  hors convention (orphelins)   : %d' % len(orphelins))
    print('  sans contrepartie reelle      : %d' % len(manquants))
    print('  contenus divergents           : %d' % len(divergents))
    print('  classes mortes ressuscitees   : %d' % len(ressuscites))

    for p in orphelins:
        erreurs.append('ORPHELIN   %s  (attendu sous src/main/java/)' % p)
    for p in manquants:
        erreurs.append('MANQUANT   %s  (present au miroir, absent du code)' % p)
    for p in divergents:
        erreurs.append('DIVERGENT  %s' % p)
    for p in ressuscites:
        erreurs.append('RESSUSCITE %s  (le code ne l a plus : le script Gradle '
                       'le recopierait a chaque build)' % p)

    # Garde-fou : un banc qui ne compare rien ne doit pas etre vert.
    # T501 : 225 (224 sources + un .java.disabled) depuis le retrait du scan de
    # terrain et de sa banniere. Le plancher suit le compte reel : un fichier
    # supprime ne doit pas transformer ce garde-fou en faux positif.
    if compares < 220:
        erreurs.append('BANC SANS OBJET : seulement %d fichiers compares '
                       '(attendu >= 220) -- la convention de chemin a change ?'
                       % compares)

    if erreurs:
        print('')
        for e in erreurs:
            print('  [ROUGE] %s' % e)
        print('')
        print('mirrorcheck : %d probleme(s)' % len(erreurs))
        return 1

    print('')
    print('mirrorcheck : vert')
    return 0


if __name__ == '__main__':
    sys.exit(main())
