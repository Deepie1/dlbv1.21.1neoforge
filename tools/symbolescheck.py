#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
symbolescheck -- ce que la compilation aurait dit, dit avant la CI.

POURQUOI CE BANC EXISTE
    T505, run CI 46204686409 : la compilation a echoue sur neuf
    « cannot find symbol » dans StructureTerrainPrep.java. Cause reelle : une
    resolution de conflit git trop large a ramene un bloc de DECLARATIONS dans
    sa version d'origine, alors que le corps des methodes, lui, etait bien en
    version corrigee. Le fichier restait syntaxiquement equilibre, tous les bancs
    Python etaient verts -- aucun ne compile -- et seule la CI a vu la faute :
    un cycle complet perdu pour une declaration manquante.

    Le piege est propre au rebasage : un conflit ne se juge pas hunk par hunk,
    il se juge sur l'ENSEMBLE des noms que le fichier emploie. C'est la seule
    chose que ce banc ajoute aux autres, et la seule qu'il verifie.

CE QU'IL VERIFIE (tout est exact, aucune heuristique molle)
    1. aucun marqueur de conflit git ne subsiste ;
    2. accolades et parentheses equilibrees, hors chaines et commentaires ;
    3. chaque constante DLB (FIXWATER_, DRESS_, REPLANT_, HOLEFILL_, FILL_,
       SNOW_, CLEAR_, PURGE_) employee est declaree DANS le fichier -- ces
       prefixes n'existent nulle part ailleurs, donc l'egalite est certaine ;
    4. le miroir FIXES_MCREATOR est identique a la source (sinon le kit du dev
       restaurerait autre chose que ce qu'on vient de compiler).

CE QU'IL NE VERIFIE PAS, ET POURQUOI
    Les champs et les locaux. Une premiere version tentait de les reconnaitre
    par expression reguliere : elle signalait vingt faux positifs sur du code
    sain, parce qu'une declaration Java peut etre une liste (« int a, b, c », un
    parametre, un motif de switch...). Un garde qui crie au loup finit
    desactive, et un garde desactive ne protege rien. Les champs restent donc
    du ressort du compilateur -- mais desormais la CI les voit au premier
    passage, pas apres un rebasage.

USAGE
    python3 tools/symbolescheck.py [racine]
    -> code de sortie 0 si vert, 1 si rouge
"""

import io
import os
import re
import sys

CIBLES = [
    os.path.join('src', 'main', 'java', 'deepluckyblock', 'procedures',
                 'StructureTerrainPrep.java'),
]
MIROIR = os.path.join('src', 'main', 'resources', 'deepluckyblock_patch',
                      'FIXES_MCREATOR')
SOURCE = os.path.join('src', 'main', 'java')

PREFIXES = ('FIXWATER_', 'DRESS_', 'REPLANT_', 'HOLEFILL_', 'FILL_',
            'SNOW_', 'CLEAR_', 'PURGE_')
MOTIF_CONSTANTE = re.compile(r'^(?:' + '|'.join(PREFIXES) + r')[A-Z0-9_]+$')


def epurer(src):
    """Retire chaines et commentaires, en gardant la structure du code."""
    out = []
    i, n, etat = 0, len(src), None
    while i < n:
        c = src[i]
        if etat is None:
            if src.startswith('//', i):
                etat, i = '//', i + 2
                continue
            if src.startswith('/*', i):
                etat, i = '/*', i + 2
                continue
            if c == '"':
                etat, i = '"', i + 1
                continue
            if c == "'":
                etat, i = "'", i + 1
                continue
            out.append(c)
        elif etat == '//':
            if c == '\n':
                etat = None
                out.append(c)
        elif etat == '/*':
            if src.startswith('*/', i):
                etat, i = None, i + 2
                continue
        elif etat == '"':
            if c == '\\':
                i += 2
                continue
            if c == '"':
                etat = None
        elif etat == "'":
            if c == '\\':
                i += 2
                continue
            if c == "'":
                etat = None
        i += 1
    return ''.join(out)


def equilibre(code):
    paires = {'}': '{', ')': '('}
    pile = []
    for k, c in enumerate(code):
        if c in '{(':
            pile.append((c, k))
        elif c in '})':
            if not pile or pile[-1][0] != paires[c]:
                return 'fermeture %r sans ouverture, offset %d' % (c, k)
            pile.pop()
    if pile:
        c, k = pile[-1]
        return 'ouverture %r jamais fermee, offset %d' % (c, k)
    return None


def controler(racine):
    echecs = []

    for rel in CIBLES:
        p = os.path.join(racine, rel)
        if not os.path.isfile(p):
            echecs.append('fichier absent : %s' % rel)
            continue
        brut = io.open(p, encoding='utf-8').read()

        # 1) marqueurs de conflit
        for m in re.finditer(r'(?m)^(<<<<<<<|=======|>>>>>>>)( .*)?$', brut):
            echecs.append('%s ligne %d : marqueur de conflit git non resolu : %r'
                          % (rel, brut[:m.start()].count('\n') + 1,
                             m.group(0)[:60]))

        code = epurer(brut)

        # 2) equilibrage
        pb = equilibre(code)
        if pb:
            echecs.append('%s : %s' % (rel, pb))

        # 3) constantes DLB employees mais non declarees.
        #    Le lookbehind exclut les constantes qualifiees (Blocks.SNOW_BLOCK,
        #    Items.FILL_*, ...) : celles-la ne nous appartiennent pas.
        #    Une constante maison est DECLAREE quand le mot qui la precede est un
        #    type. C'est le seul critere qui distingue
        #        private static final Map<Long, Float> SNOW_RATE_CACHE = ...
        #    de
        #        SNOW_ZONE_MIN = min;          (affectation, pas declaration)
        #    Regarder toute la ligne ne marche pas : « private final ServerLevel
        #    level; private final int x0 » met deux declarations sur une meme
        #    ligne, et la seconde serait ignoree. On regarde donc le mot d avant.
        TYPES = {'final', 'static', 'int', 'long', 'double', 'float', 'boolean',
                 'byte', 'short', 'char', 'String', 'BlockPos', 'Map', 'Set',
                 'List', 'Deque', 'Object'}
        declarees = set()
        for m in re.finditer(r'(?<![\w.])([A-Z][A-Z0-9_]{3,})\s*(?=[=;])', code):
            avant = code[max(0, m.start() - 200):m.start()]
            mots = re.findall(r'[A-Za-z_][A-Za-z0-9_]*', avant)
            if not mots:
                continue
            dernier = mots[-1]
            if dernier in TYPES or (dernier[:1].isupper() and '=' not in avant.split(';')[-1]):
                declarees.add(m.group(1))

        employees = set()
        for m in re.finditer(r'(?<![\w.])([A-Z][A-Z0-9_]{3,})\s*(?![\w])', code):
            if MOTIF_CONSTANTE.match(m.group(1)):
                employees.add(m.group(1))
        for nom in sorted(employees - declarees):
            echecs.append('%s : la constante %s est employee mais n est declaree '
                          'nulle part dans le fichier (resolution de conflit trop '
                          'large ?)' % (rel, nom))

        # 4) le miroir doit etre la copie exacte de la source
        relatif = os.path.relpath(rel, SOURCE)
        pm = os.path.join(racine, MIROIR, SOURCE, relatif)
        if not os.path.isfile(pm):
            echecs.append('miroir absent : %s' % os.path.join(MIROIR, SOURCE, relatif))
        elif io.open(pm, encoding='utf-8').read() != brut:
            echecs.append('le miroir FIXES_MCREATOR de %s differe de la source : '
                          'le kit du dev restaurerait autre chose que ce qui est '
                          'compile.' % os.path.basename(rel))

    if echecs:
        vus = set()
        for e in echecs:
            if e in vus:
                continue
            vus.add(e)
            print('!! ' + e)
        print('!! symbolescheck : %d probleme(s)' % len(vus))
        return 1
    print('symbolescheck : OK (conflits, equilibrage, constantes declarees, miroir)')
    return 0


if __name__ == '__main__':
    sys.exit(controler(sys.argv[1] if len(sys.argv) > 1 else '.'))
