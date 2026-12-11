#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synchronise les traductions depuis LE fichier MCreator.

POURQUOI CE SENS, ET PAS L'AUTRE
    Le joueur a tranche (T560) : le fichier de reference est
        deep_lucky_block-neoforge-1.21.1.mcreator
    parce que c'est MCreator qui ECRASE les autres a chaque ouverture/export du
    workspace. Ecrire dans les .json d'abord, c'est du travail perdu : le
    prochain export MCreator remet l'ancien texte, et rien ne le signale.

    Donc la seule source de verite est la cle 'language_map' du .mcreator. Ce
    script la lit et REGENERE les deux .json livres par le colis, dans les deux
    langues. Aucun texte n'est invente : il recopie ce que le .mcreator dit.

UTILISATION
    python3 tools/mcreatorlang.py              # verifie seulement (code 1 si derive)
    python3 tools/mcreatorlang.py --ecrire     # regenere les .json depuis le .mcreator
    python3 tools/mcreatorlang.py --cle <cle> --valeur <texte> --ecrire
                          # ecrit UNE traduction dans le .mcreator puis propage
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCREATOR = os.path.join(RACINE, 'deep_lucky_block-neoforge-1.21.1.mcreator')

# Les .json ne servent qu'a l'execution : ClientTranslationInjector,
# EnchantmentTooltipFixProcedure et TranslationFallback les lisent dans cet ordre.
CIBLES = [
    'src/main/resources/deepluckyblock_patch/lang/fr_fr.json',
    'src/main/resources/deepluckyblock_patch/lang/en_us.json',
    'src/main/resources/assets/deep_lucky_block/lang/fr_fr.json',
    'src/main/resources/assets/deep_lucky_block/lang/en_us.json',
]


def charge_mcreator():
    with open(MCREATOR, encoding='utf-8') as f:
        return json.load(f)


def ecrit_mcreator(doc):
    # separators compacts + ensure_ascii=False : on ne veut pas gonfler le fichier
    # ni transformer les accents en \u00e9, que MCreator relirait mal.
    with open(MCREATOR, 'w', encoding='utf-8', newline='') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'), indent=2)


def propage(doc):
    ecrits = []
    for rel in CIBLES:
        langue = 'en_us' if 'en_us' in rel else 'fr_fr'
        carte = doc['language_map'][langue]
        chemin = os.path.join(RACINE, rel)
        with open(chemin, 'w', encoding='utf-8', newline='') as f:
            json.dump(carte, f, ensure_ascii=True, indent=2, sort_keys=True)
            f.write('\n')
        ecrits.append(rel)
    return ecrits


def principale(argv):
    doc = charge_mcreator()

    if '--cle' in argv:
        cle = argv[argv.index('--cle') + 1]
        # Chaque langue a SON texte : sans --valeur-en, on n'ecrit QUE le
        # francais. (Premiere version fautive : elle recopiait le francais en
        # anglais, ce qui aurait mis du francais sur un client anglophone.)
        textes = {'fr_fr': argv[argv.index('--valeur') + 1]}
        if '--valeur-en' in argv:
            textes['en_us'] = argv[argv.index('--valeur-en') + 1]
        touche = 0
        for langue, valeur in textes.items():
            if cle in doc['language_map'].get(langue, {}):
                doc['language_map'][langue][cle] = valeur
                touche += 1
        if not touche:
            print('cle inconnue dans le .mcreator : ' + cle)
            return 1
        ecrit_mcreator(doc)
        print('ecrit dans le .mcreator (%d langue(s)) : %s' % (touche, cle))

    if '--ecrire' in argv:
        for rel in propage(doc):
            print('regenere : ' + rel)
        return 0

    # mode verification : les .json sont-ils exactement ce que le .mcreator dit ?
    problemes = 0
    for rel in CIBLES:
        langue = 'en_us' if 'en_us' in rel else 'fr_fr'
        attendu = doc['language_map'][langue]
        with open(os.path.join(RACINE, rel), encoding='utf-8') as f:
            actuel = json.load(f)
        if actuel != attendu:
            ecart = [k for k in attendu if actuel.get(k) != attendu[k]]
            problemes += 1
            print('  !! %s diverge de MCreator (%d cle(s))' % (rel, len(ecart)))
            for k in ecart[:5]:
                print('       %s' % k)
    if problemes:
        print('mcreatorlang : %d fichier(s) a regenerer '
              '(python3 tools/mcreatorlang.py --ecrire)' % problemes)
        return 1
    print('mcreatorlang : les 4 .json sont le reflet exact du fichier MCreator')
    return 0


if __name__ == '__main__':
    sys.exit(principale(sys.argv[1:]))
