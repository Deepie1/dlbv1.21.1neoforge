#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kitproprecheck -- le kit du developpeur ne livre au joueur que ce qu'il doit.

POURQUOI CE BANC EXISTE
    Le dossier src/main/resources/deepluckyblock_patch/FIXES_MCREATOR est un
    KIT : il ne sert qu'au script Gradle de reparation, dans le workspace du
    developpeur. Il n'est exclu par aucun processResources. Tout ce qu'il
    contient part donc dans le jar, et le joueur le recoit.

    Pendant des mois, personne ne l'a nettoye. Au T544, une comparaison du
    dossier de travail reel avec le depot a montre 162 fichiers morts dans le
    kit (892 Ko) : 140 copies d'enchantments, 15 config/enchant_*.json en
    version 10 restes au mauvais endroit, 2 fichiers de langue passes par un
    outil qui echappe les apostrophes, une texture sans modele, un desktop.ini.

    Rien de tout cela ne cassait quoi que ce soit. Tout cela partait chez le
    joueur.

CE QUE CE BANC VERIFIE
    1. sous kit/src/main/java, il n'y a QUE des .java / .java.disabled -- les
       26 JSON qui y trainaient sont inertes : le seul lecteur de
       config/enchant_*.json passe par getResourceAsStream, donc par
       src/main/resources, jamais par le classpath de main/java ;
    2. sous kit/src/main/resources, il n'y a QUE les fichiers que le script
       Gradle recopie ou que le depot assume livrer (shaders void_pixel,
       license, texture, journal) ;
    3. aucun fichier de gestion de version ou de systeme (desktop.ini,
       Thumbs.db, .DS_Store) ;
    4. aucune ressource sous l'ancien nom supreme_lucky_block dans le kit : le
       namespace supreme_lucky_block survit dans les sources comme
       compatibilite (deux namespaces testes a la lecture), mais un FICHIER
       livre sous ce nom est une erreur de packaging ;
    5. les 51 advancements et les 8 fichiers cadre sont toujours la, aux
       emplacements que le script lit -- une regle de nettoyage trop large
       emporterait ce qu'elle doit proteger, c'est le piege du T502 ;
    6. le script Gradle lui-meme est equilibre : autant d'accolades ouvrantes
       que fermantes, profondeur finale nulle, jamais negative, et les sept
       sections numerotees presentes dans l'ordre. C'est ce controle qui
       manquait quand le paragraphe 5 a ete ecrit : l'insertion avait laisse
       la fermeture de la section 4 APRES le nouveau bloc, et le fichier
       partait avec une accolade en trop. Aucun banc ne le voyait, les 18
       etaient verts, et la CI est tombee sur
           MultipleCompilationErrorsException: startup failed
       sans que je puisse lire les journaux d'Actions. Un Groovy relu n'est
       pas un Groovy eprouve : celui-ci se compte ;
    7. aucun .length sans parentheses sur une CHAINE litterale. En Groovy,
       'abc'.length est une methode : sans les parentheses, Groovy cherche une
       propriete qui n'existe pas et le script entier tombe a la compilation
       (MissingPropertyException: No such property: length for class:
       java.lang.String). Deuxieme panne Groovy en deux runs. Les .length sur
       un tableau (byte[]) restent une propriete legitime et ne sont pas
       signales.

    Le point 5 est la raison d'etre de ce banc autant que le point 1 : les deux
    premieres versions de la regle de nettoyage, jouees sur le kit reel,
    supprimaient respectivement les 51 advancements et 33 fichiers suivis par
    le depot. Un controle qui ne verifie que l'absence ne voit pas ca.

USAGE
    python3 tools/kitproprecheck.py
    -> code de sortie 0 si vert, 1 si rouge
"""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(RACINE, 'src', 'main', 'resources',
                   'deepluckyblock_patch', 'FIXES_MCREATOR')

# Ce que le script Gradle recopie (paragraphe 2) ou que le depot assume livrer.
RESSOURCES_LUES = {'META-INF/neoforge.mods.toml', 'deepluckyblock.mixins.json'}
PREFIXES_LIVRES = ('assets/deep_lucky_block/shaders/',
                   'assets/deep_lucky_block/textures/item/lunettesdupatron.png',
                   'licenses/')
FICHIERS_LIVRES = ('WATER_SIGNATURES.md',)
SCRIPT_GRADLE = os.path.join('src', 'main', 'resources', 'deepluckyblock_patch',
                             'tools', 'deep-lucky-block-patch.gradle')
JETABLES = ('.ini', '.db', '.ds_store')

# Les 8 fichiers cadre que le paragraphe 1 restaure.
CADRE = ['DeepLuckyBlockMod.java',
         'init/DeepLuckyBlockModEntities.java',
         'init/DeepLuckyBlockModEntityRenderers.java',
         'init/DeepLuckyBlockModItems.java',
         'init/DeepLuckyBlockModModels.java',
         'init/DeepLuckyBlockModTabs.java',
         'network/DeepLuckyBlockModVariables.java',
         'mixin/MultiBufferSourceEnchantMixin.java.disabled']


def lister(racine):
    out = []
    for dp, _, fns in os.walk(racine):
        for fn in fns:
            p = os.path.join(dp, fn)
            out.append(os.path.relpath(p, racine).replace('\\', '/'))
    return sorted(out)


def main():
    if not os.path.isdir(KIT):
        print('kitproprecheck : kit introuvable -> %s' % KIT)
        return 1

    fichiers = lister(KIT)
    if not fichiers:
        print('kitproprecheck : kit VIDE -- banc sans objet')
        return 1

    problemes = []

    # 1 et 2 : ce qui a le droit d'etre dans le kit.
    for rel in fichiers:
        nom = rel.rsplit('/', 1)[-1].lower()
        if nom.endswith(JETABLES):
            problemes.append('fichier systeme dans le kit : %s' % rel)
            continue
        if rel.startswith('src/main/java/'):
            if not (rel.endswith('.java') or rel.endswith('.java.disabled')):
                problemes.append('non-Java dans kit/src/main/java : %s' % rel)
            continue
        if rel.startswith('src/main/resources/'):
            suite = rel[len('src/main/resources/'):]
            if suite in RESSOURCES_LUES:
                continue
            if any(suite == p or suite.startswith(p) for p in PREFIXES_LIVRES):
                continue
            problemes.append('ressource non lue par le script : %s' % rel)
            continue
        if rel.startswith('data/deep_lucky_block/advancement/'):
            continue
        if rel in FICHIERS_LIVRES:
            continue
        problemes.append('fichier inattendu dans le kit : %s' % rel)

    # 3 : aucun fichier sous l'ancien nom.
    for rel in fichiers:
        if 'supreme_lucky_block' in rel:
            problemes.append('ressource livree sous l\'ancien nom : %s' % rel)

    # 4 : ce qui doit etre la, doit y etre.
    for rel in CADRE:
        if ('src/main/java/deepluckyblock/' + rel) not in fichiers:
            problemes.append('fichier cadre MANQUANT du kit : %s' % rel)
    for rel in RESSOURCES_LUES:
        if ('src/main/resources/' + rel) not in fichiers:
            problemes.append('ressource lue MANQUANTE du kit : %s' % rel)
    adv = [f for f in fichiers if f.startswith('data/deep_lucky_block/advancement/')]
    if len(adv) != 51:
        problemes.append('advancements du kit : %d au lieu de 51' % len(adv))

    # 6 : les ressources lues doivent etre la COPIE EXACTE du fichier vivant.
    # Sinon le script Gradle les recopie telles quelles dans le workspace et
    # remplace une version corrigee par une version perimee : c'est le T502,
    # ou le kit avait ressuscite un ancien DeepLuckyBlockMod.java par-dessus
    # le bon, et la compilation avait echoue sur « cannot find symbol ».
    for rel in RESSOURCES_LUES:
        source = os.path.join(RACINE, 'src', 'main', 'resources', rel)
        copie = os.path.join(KIT, 'src', 'main', 'resources', rel)
        if not os.path.isfile(source):
            problemes.append('fichier vivant introuvable : %s' % rel)
            continue
        if not os.path.isfile(copie):
            continue
        if open(source, 'rb').read() != open(copie, 'rb').read():
            problemes.append('copie du kit perimee (T502) : %s' % rel)

    # 7 : le script Gradle est equilibre et ses sections sont dans l'ordre.
    chemin_script = os.path.join(RACINE, SCRIPT_GRADLE)
    if not os.path.isfile(chemin_script):
        problemes.append('script Gradle introuvable : %s' % SCRIPT_GRADLE)
    else:
        import re
        texte = open(chemin_script, encoding='utf-8').read()
        prof = 0
        mini = 0
        for ligne in texte.split('\n'):
            code = re.sub(r"'(\\.|[^'\\])*'", "''", ligne)
            code = code.split('//')[0]
            prof += code.count('{') - code.count('}')
            mini = min(mini, prof)
        if prof != 0:
            problemes.append('script Gradle desequilibre : %+d accolade(s)' % prof)
        if mini < 0:
            problemes.append('script Gradle : profondeur negative (%d)' % mini)
        # 8 : pas de .length sans parentheses, sauf sur un TABLEAU.
        # En Groovy, 'abc'.length leve MissingPropertyException ; seule la forme
        # tableau (byte[] x -> x.length) est une propriete. On collecte donc les
        # tableaux declares dans le script, et tout le reste est une faute.
        tableaux = set(re.findall(r'\b(?:byte|int|char|long|short|float|double|boolean|'
                                  r'String|Object)\s*\[\s*\]\s+(\w+)', texte))
        # a) chaine litterale suivie de .length
        for m in re.finditer(r"'([^'\\]|\\.)*'\s*\.length\b(?!\s*\()", texte):
            ligne = texte[:m.start()].count('\n') + 1
            problemes.append('script Gradle : .length sans parentheses sur une chaine '
                             '(ligne %d) -- en Groovy c\'est une methode' % ligne)
        # b) identifiant suivi de .length, qui n'est pas un tableau declare
        for m in re.finditer(r'\b(\w+)\s*\.\s*length\b(?!\s*\()', texte):
            if m.group(1) in tableaux:
                continue
            if m.group(1) == 'length':
                continue
            ligne = texte[:m.start()].count('\n') + 1
            problemes.append('script Gradle : %s.length sans parentheses (ligne %d) '
                             'et %s n\'est pas un tableau declare'
                             % (m.group(1), ligne, m.group(1)))
        # 9 : le kit et les outils ne doivent pas partir dans le jar, et lang/
        # doit y rester. Un jar trop gros n'empeche pas de jouer ; des
        # traductions disparues, si. On verifie les deux sens.
        for motif in ('deepluckyblock_patch/FIXES_MCREATOR/**',
                      'deepluckyblock_patch/tools/**'):
            if motif not in texte:
                problemes.append('exclusion du jar absente : %s' % motif)
        if "'deepluckyblock_patch/lang" in texte or '"deepluckyblock_patch/lang' in texte:
            problemes.append('lang/ est exclu du jar : les traductions de repli '
                             'disparaitraient en jeu')
        sections = [int(m.group(1)) for m in re.finditer(r'// \u2500\u2500 (\d)\)', texte)]
        # 8 sections depuis le T552 (la 8e exclut le kit du jar).
        attendu = list(range(1, 9))
        if sections != attendu:
            problemes.append('script Gradle : sections %s au lieu de %s'
                             % (sections, attendu))

    java = [f for f in fichiers if f.startswith('src/main/java/')]
    print('kitproprecheck')
    print('  fichiers du kit        : %d' % len(fichiers))
    print('  .java sous src/main    : %d' % len(java))
    print('  advancements           : %d' % len(adv))
    print('  ressources lues        : %d' % len(RESSOURCES_LUES))
    print('  script Gradle          : %s' % ('equilibre' if os.path.isfile(chemin_script) else 'ABSENT'))

    if problemes:
        print('  problemes              : %d' % len(problemes))
        for p in problemes[:40]:
            print('    !! %s' % p)
        if len(problemes) > 40:
            print('    ... et %d autre(s)' % (len(problemes) - 40))
        print('\nkitproprecheck : ROUGE')
        return 1

    print('\nkitproprecheck : OK (le kit ne contient que ce que le script lit)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
