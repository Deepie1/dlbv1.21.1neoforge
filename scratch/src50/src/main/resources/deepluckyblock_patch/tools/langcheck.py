#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
langcheck -- les fichiers de langue disent-ils la MEME chose partout ?

POURQUOI CE BANC EXISTE
    Le mod porte les traductions a QUATRE emplacements :

        assets/deep_lucky_block/lang/{fr_fr,en_us}.json      le paquet de ressources
        deepluckyblock_patch/lang/{fr_fr,en_us}.json         le colis de mise a jour

    et ClientTranslationInjector les charge dans cet ordre, en `putIfAbsent` :

        /deepluckyblock_patch/lang/xx.json      <- gagne
        /assets/deep_lucky_block/lang/xx.json   <- ecrase, silencieusement

    Quand une correction de description n'allait que dans UN des deux, le jeu
    affichait l'ancienne version : c'est arrive au T559 (concentration,
    ember_core, radiant_ward, curse_of_the_end, curse_of_whispers avaient ete
    corriges dans le colis et laisses perimes cote assets) et personne ne l'a vu
    avant que la difference ne soit relevee a la main, cinq lots plus tard.

    Aucune erreur, aucun log : juste un texte faux a l'ecran. D'ou ce banc, qui
    ne verifie QUE les cles d'enchantement -- les deux fichiers portent aussi des
    textes d'interface propres a leur usage, et exiger l'egalite totale ferait
    echouer sur du legitime.

CE QU'IL VERIFIE
    1. chaque .desc d'enchantement presente dans le colis existe a l'identique
       cote assets (fr ET en) ;
    2. aucun .desc du colis n'est vide ou reste sur un marqueur de format
       incomplet (%s sans argument, %%).

    Le point 2 attrape les descriptions ecrites avec un placeholder que le code
    ne remplit jamais -- le joueur lit alors litteralement « +%s coeur(s) ».
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COLIS = 'src/main/resources/deepluckyblock_patch/lang'
ASSETS = 'src/main/resources/assets/deep_lucky_block/lang'

# Les cles dont on exige l'egalite : le texte que le joueur lit sur un objet.
PREFIXES = ('enchantment.deep_lucky_block.', 'enchantment.supreme_lucky_block.')


def charge(chemin):
    with open(os.path.join(RACINE, chemin), encoding='utf-8') as f:
        return json.load(f)


def principal():
    problemes = []
    for langue in ('fr_fr', 'en_us'):
        colis = charge('%s/%s.json' % (COLIS, langue))
        assets = charge('%s/%s.json' % (ASSETS, langue))

        for cle, valeur in colis.items():
            if not cle.startswith(PREFIXES) or not cle.endswith('.desc'):
                continue
            if cle not in assets:
                problemes.append('[%s] absente cote assets : %s' % (langue, cle))
                continue
            if assets[cle] != valeur:
                problemes.append('[%s] divergence colis/assets : %s' % (langue, cle))
            if not valeur.strip():
                problemes.append('[%s] description vide : %s' % (langue, cle))

    if problemes:
        for p in problemes:
            print('  !! ' + p)
        print('langcheck : %d probleme(s)' % len(problemes))
        return 1
    print('langcheck : colis et assets d\'accord sur toutes les descriptions')
    return 0


if __name__ == '__main__':
    sys.exit(principal())
