#!/usr/bin/env python3
"""Extrait, pour chaque enchantement, sa description et le code qui le traite.

Outil d'audit (T559). Il ne corrige rien : il met cote a cote ce que le
joueur lit dans MCreator et ce que le code fait, pour que la comparaison
soit possible une par une.
"""
import glob
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = os.path.join(RACINE, 'src/main/resources/deepluckyblock_patch/lang/fr_fr.json')


def enchantements_actifs():
    """Nom -> (slot, max_level). Ecarte les fichiers desactives (neoforge:false)."""
    actifs = {}
    for f in glob.glob(os.path.join(RACINE, 'src/main/resources/data/*/enchantment/*.json')):
        texte = open(f, encoding='utf-8').read()
        if 'neoforge:false' in texte:
            continue
        j = json.loads(texte)
        nom = os.path.basename(f)[:-5]
        sup = json.dumps(j.get('supported_items', ''))
        if 'head_armor' in sup:
            slot = 'CASQUE'
        elif 'chest_armor' in sup:
            slot = 'PLASTRON'
        elif 'leg_armor' in sup:
            slot = 'JAMBIERES'
        elif 'foot_armor' in sup:
            slot = 'BOTTES'
        elif 'shield' in sup:
            slot = 'BOUCLIER'
        else:
            slot = 'DIVERS'
        actifs[nom] = (slot, j.get('max_level', 0))
    return actifs


def descriptions():
    j = json.load(open(LANG, encoding='utf-8'))
    d = {}
    for k, v in j.items():
        m = re.fullmatch(r'enchantment\.(deep_lucky_block|supreme_lucky_block)\.(.+)\.desc', k)
        if m:
            d.setdefault(m.group(2), re.sub(r'§.', '', v))
    return d


def blocs_code(nom):
    """Lignes des sources qui citent cet enchantement, avec leur methode hote."""
    trouves = []
    for f in sorted(glob.glob(os.path.join(RACINE, 'src/main/java/**/*.java'), recursive=True)):
        lignes = open(f, encoding='utf-8', errors='replace').read().split('\n')
        for i, l in enumerate(lignes):
            if nom not in l:
                continue
            if l.strip().startswith('*') or l.strip().startswith('//'):
                continue
            # remonter a la signature de methode
            methode = '?'
            for k in range(i, max(0, i - 120), -1):
                if re.match(r'\s{0,8}(public|private|protected|static).*\(', lignes[k]):
                    methode = lignes[k].strip()[:110]
                    break
            trouves.append((os.path.relpath(f, RACINE), i + 1, methode, l.strip()[:150]))
    return trouves


def main():
    debut = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    fin = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    ordre = {'CASQUE': 0, 'PLASTRON': 1, 'JAMBIERES': 2, 'BOTTES': 3, 'BOUCLIER': 4, 'DIVERS': 5}
    actifs = enchantements_actifs()
    desc = descriptions()
    liste = sorted(actifs.items(), key=lambda kv: (ordre[kv[1][0]], kv[0]))

    for n, (nom, (slot, lvl)) in enumerate(liste, 1):
        if n < debut or n > fin:
            continue
        print('=' * 78)
        print(f'{n}. [{slot}] {nom}  (max {lvl})')
        print(f'   DESC : {desc.get(nom, "(aucune)")}')
        for fichier, ligne, methode, code in blocs_code(nom):
            print(f'   CODE : {fichier}:{ligne}')
            print(f'          dans {methode}')
            print(f'          {code}')


if __name__ == '__main__':
    main()
