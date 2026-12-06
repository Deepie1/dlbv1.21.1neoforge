#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ps1execcheck -- LE SCRIPT DE MISE A JOUR DOIT ETRE EPROUVE, PAS SEULEMENT LU.

T503. Le 28/11, METTRE-A-JOUR.ps1 s'est arrete au milieu chez le dev, sur :

    Remove-Item : Impossible de trouver le chemin d'acces
    «C:\\Users\\Nazario Delucci\\SlbDiagnostics.java»
    Au caractere Ligne:334 : 13

Une instruction d'ENTRETIEN (le nettoyage du kit a l'etape 4b) a recu un chemin
non qualifie. Comme le script tourne en $ErrorActionPreference = "Stop", tout
s'est arrete la : les sources etaient installees, mais le script de reparation
Gradle ne l'etait pas, les .class n'etaient pas invalides, et la preuve
d'empreinte n'a jamais ete affichee. Le dev croyait la mise a jour terminee.

Le banc ps1asciicheck ne pouvait pas le voir : il VERIFIE le texte, il ne
l'EXECUTE pas. Un script peut etre parfaitement ASCII, equilibre, dote de toutes
ses etapes, et echouer a la 334e ligne.

Ce banc execute donc le script pour de vrai, contre un FAUX workspace construit
ici (sources + kit perime + .class + pieges), et exige neuf choses :

  E1 -- les 224 sources sont installees et l'empreinte affichee correspond ;
  E2 -- le fichier retire (SlbDiagnostics.java) a bien disparu des sources ;
  E3 -- le kit a ete resynchronise : plus aucun fichier perime, et le fichier
        temoin (la classe morte laissee dans le kit) a ete retire du kit ;
  E4 -- le script de reparation Gradle a ete installe dans init.d ;
  E5 -- la verification finale est allee jusqu'au bout (code de sortie 0) ;
  E6 -- AUCUN "Impossible de trouver" / "PathNotFound" / "ItemNotFoundException"
        dans la sortie : c'est la signature exacte du defaut T503 ;
  E7 -- aucune ligne de la sortie ne contient un chemin qui melange les deux
        formes Windows d'un meme dossier (nom court 8.3 et nom long). C'est ce
        que ce banc a revele : sous %TEMP%, le chemin long et le chemin court
        ne se correspondent plus, et tous les chemins derives deviennent faux.
  E8 -- chaque parasite declare par A_SUPPRIMER.txt a REELLEMENT disparu du
        workspace. Le colis fait foi : la liste est lue dedans, pas recopiee
        ici. Un banc qui verifie une copie de la verite ne verifie rien.
  E9 -- chaque correction de ressources livree par le colis a ete posee, a
        l'octet pres. Le faux workspace les porte PERIMEES au depart : si elles
        le sont encore a l'arrivee, la reparation n'a pas eu lieu.

Si PowerShell n'est pas disponible sur la machine, le banc le DIT et sort en
code 0 (banc sans objet) -- il ne fait jamais semblant d'avoir verifie.

Usage :  python3 tools/ps1execcheck.py [racine]
Sortie :  code 0 si le script s'execute et tient ses six engagements, 1 sinon.
"""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCRIPT = 'deliverables/METTRE-A-JOUR.ps1'
COLIS = 'deliverables/DLB_sync.zip'
INIT = 'src/main/resources/deepluckyblock_patch/tools/deep-lucky-block-patch.gradle'

# Fichiers que le script doit retirer du workspace.
#
# T553 : cette liste etait ecrite ici aussi, en dur, alors que le script la
# recoit du colis. Un banc qui verifie une COPIE de la verite ne verifie rien :
# le colis pouvait changer, le script suivre, et le banc continuer de valider
# l'ancienne liste. On lit donc A_SUPPRIMER.txt DANS LE COLIS, exactement comme
# le script. Si le colis n'en a pas, le banc le dit et echoue.
RETIRES_DEFAUT = ['src/main/java/deepluckyblock/SlbDiagnostics.java',
                  'src/main/java/deepluckyblock/dev/DevTerrainScan.java']

# Corrections que le script doit reposer : elles viennent aussi du colis.
CORRECTIONS_DEFAUT = ['src/main/resources/pack.mcmeta']

# Remplies depuis le colis au moment du controle.
RETIRES = list(RETIRES_DEFAUT)
PARASITES = []
CORRECTIONS = list(CORRECTIONS_DEFAUT)


def lire_liste_colis(colis_extrait, nom):
    """Lit une liste livree dans le colis, une entree par ligne."""
    chemin = os.path.join(colis_extrait, nom)
    if not os.path.isfile(chemin):
        return None
    entrees = []
    with io.open(chemin, encoding='utf-8') as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne or ligne.startswith('#'):
                continue
            entrees.append(ligne)
    return entrees

# Signatures d'echec PowerShell : chemins introuvables, items absents.
SIGNATURES_ECHEC = ('ItemNotFoundException', 'PathNotFound',
                    'Impossible de trouver', 'Cannot find path')


def powershell():
    """
    Retourne la commande PowerShell disponible, ou None.

    T503 : on prefere powershell.exe (Windows PowerShell 5.1) a pwsh quand les
    deux existent. C'est 5.1 qui tourne chez le dev -- celui qui lit un .ps1
    sans BOM en cp1252 et qui a casse le 26/11. Eprouver le script sous une
    autre version serait eprouver un autre script.
    """
    for exe in ('powershell.exe', 'powershell', 'pwsh'):
        chemin = shutil.which(exe)
        if chemin:
            return chemin
    return None


def extraire_colis(racine, destination):
    """Extrait le colis : c'est ce que le script telechargerait."""
    import zipfile
    colis = os.path.join(racine, COLIS)
    if not os.path.isfile(colis):
        raise SystemExit('ps1execcheck : colis absent (%s)' % COLIS)
    with zipfile.ZipFile(colis) as z:
        z.extractall(destination)
    return destination


def construire_faux_workspace(racine, colis_extrait):
    """
    Un workspace tel que le dev peut l'avoir : des sources PERIMEES, un kit
    encore plus perime, et toutes les saletes qu'un workspace accumule.

    Les sources installees ne partent pas d'une copie du depot : elles viennent
    du colis, c'est-a-dire exactement de ce que le script telecharge.
    """
    ws = tempfile.mkdtemp(prefix='dlb-ws-')
    dst = os.path.join(ws, 'src', 'main', 'java')
    os.makedirs(os.path.join(dst, 'deepluckyblock', 'dev'), exist_ok=True)

    # Sources perimees : le fichier qui appelait la classe morte, et la classe
    # morte elle-meme. C'est l'etat du poste avant correction.
    with io.open(os.path.join(dst, 'deepluckyblock', 'DeepLuckyBlockMod.java'), 'w',
                 encoding='utf-8', newline='') as f:
        f.write('package deepluckyblock;\n'
                'public class DeepLuckyBlockMod {\n'
                '    void init() { SlbDiagnostics.banner(); }\n'
                '}\n')
    for rel in RETIRES:
        with io.open(os.path.join(ws, rel), 'w', encoding='utf-8', newline='') as f:
            f.write('package deepluckyblock;\n'
                    'public final class %s {}\n'
                    % os.path.basename(rel).replace('.java', ''))

    # Kit perime : il contient encore la classe morte, comme chez le dev.
    kit = os.path.join(ws, 'src', 'main', 'resources', 'deepluckyblock_patch',
                       'FIXES_MCREATOR', 'src', 'main', 'java')
    os.makedirs(os.path.join(kit, 'deepluckyblock'), exist_ok=True)
    with io.open(os.path.join(kit, 'deepluckyblock', 'SlbDiagnostics.java'), 'w',
                 encoding='utf-8', newline='') as f:
        f.write('package deepluckyblock;\npublic final class SlbDiagnostics {}\n')
    with io.open(os.path.join(kit, 'deepluckyblock', 'DeepLuckyBlockMod.java'), 'w',
                 encoding='utf-8', newline='') as f:
        f.write('// ancienne version du kit : appellerait SlbDiagnostics\n')

    # Classes compilees : le script doit les invalider.
    classes = os.path.join(ws, 'build', 'classes', 'java', 'main', 'deepluckyblock')
    os.makedirs(classes, exist_ok=True)
    with io.open(os.path.join(classes, 'SlbDiagnostics.class'), 'wb') as f:
        f.write(b'\xca\xfe\xba\xbe')

    # Dossier dev/ vide : cas reel, Windows ne deplie pas les dossiers vides.
    os.makedirs(os.path.join(dst, 'deepluckyblock', 'truc_vide'), exist_ok=True)

    # T553 : les corrections du colis doivent arriver PERIMEES, sinon l'etape
    # 4b n'a rien a reparer et le banc ne prouverait pas qu'elle repare. On les
    # pose donc avec un contenu faux et reconnaissable.
    for rel in CORRECTIONS:
        chemin = os.path.join(ws, rel)
        parent = os.path.dirname(chemin)
        if not os.path.isdir(parent):
            os.makedirs(parent)
        with io.open(chemin, 'w', encoding='utf-8', newline='') as f:
            f.write('PERIME : ce contenu ne doit pas survivre a la mise a jour\n')

    # Et les parasites declares : presents au depart, a supprimer par le script.
    #
    # T555 -- UN MOTIF N'EST PAS UN CHEMIN, ET WINDOWS A RAISON DE LE DIRE.
    #
    # A_SUPPRIMER.txt contient maintenant des MOTIFS ("**/desktop.ini"), parce
    # qu'un desktop.ini apparait dans n'importe quel dossier ouvert dans
    # l'explorateur. Ce banc prenait chaque entree pour un chemin et faisait
    # os.makedirs(<ws>/**) : Linux cree un dossier nomme "**" sans broncher,
    # Windows refuse tout nom contenant une etoile. Le banc est donc tombe en
    # CI sur un depot vert, en accusant le script d'un defaut qui n'existait
    # que dans sa propre mise en scene.
    #
    # Un motif se materialise a un endroit PLAUSIBLE, pas a un chemin litteral.
    for rel in PARASITES:
        if rel.startswith('**/'):
            nom = rel[3:]
            parent = os.path.join(ws, 'src', 'main', 'resources',
                                  'deepluckyblock_patch', 'FIXES_MCREATOR',
                                  'src', 'main', 'java', 'deepluckyblock', 'block')
        else:
            nom = None
            chemin = os.path.join(ws, rel)
            parent = os.path.dirname(chemin)
        if not os.path.isdir(parent):
            os.makedirs(parent)
        if nom is not None:
            chemin = os.path.join(parent, nom)
        with io.open(chemin, 'w', encoding='utf-8', newline='') as f:
            f.write('parasite\n')

    return ws, kit


def controler(racine='.'):
    exe = powershell()
    if exe is None:
        print('ps1execcheck : aucun PowerShell sur cette machine -- banc sans objet.')
        print('               (le script est verifie statiquement par ps1asciicheck)')
        return 0

    racine = os.path.abspath(racine)
    script = os.path.join(racine, SCRIPT)
    if not os.path.isfile(script):
        print('ECHEC  E0 : %s absent' % SCRIPT)
        return 1

    travail = tempfile.mkdtemp(prefix='dlb-ps1-')
    # HOME bidon : le script doit y installer init.d, pas chez l'utilisateur.
    foyer = os.path.join(travail, 'home')
    os.makedirs(os.path.join(foyer, '.mcreator', 'gradle'), exist_ok=True)
    colis_extrait = extraire_colis(racine, os.path.join(travail, 'colis'))

    # T553 : la verite vient du colis, pas de ce fichier. Une liste recopiee ici
    # validerait une copie au lieu du contrat reellement livre.
    liste = lire_liste_colis(colis_extrait, 'A_SUPPRIMER.txt')
    if liste is None:
        print('ECHEC  E8 : le colis ne contient pas A_SUPPRIMER.txt')
        print('               le menage du poste ne serait pilote par rien')
        return 1
    global RETIRES, PARASITES, CORRECTIONS
    PARASITES = [r.replace(os.sep, '/') for r in liste]
    # Les fichiers retires du depot restent eprouves, mais on ne les prend plus
    # dans une constante : ils doivent figurer dans la liste livree.
    RETIRES = ['src/main/java/deepluckyblock/SlbDiagnostics.java',
               'src/main/java/deepluckyblock/dev/DevTerrainScan.java']
    absents = [r for r in RETIRES if r not in PARASITES]
    if absents:
        print('ECHEC  E8 : %d fichier(s) retire(s) du depot manquent dans la liste '
              'du colis : %s' % (len(absents), ', '.join(absents[:3])))
        return 1

    # Corrections : celles que le colis livre sous src/main/resources.
    CORRECTIONS = []
    racine_res = os.path.join(colis_extrait, 'src', 'main', 'resources')
    for d, _, fs in os.walk(racine_res):
        for f in fs:
            plein = os.path.join(d, f)
            rel = os.path.relpath(plein, colis_extrait).replace(os.sep, '/')
            CORRECTIONS.append(rel)
    if not CORRECTIONS:
        print('ECHEC  E9 : le colis ne livre aucune correction de ressources')
        return 1

    ws, kit = construire_faux_workspace(racine, colis_extrait)
    attendu = io.open(os.path.join(colis_extrait, 'EMPREINTE.txt'),
                      encoding='utf-8').read().strip().split(' ')[0]

    env = dict(os.environ)
    env['USERPROFILE'] = foyer
    env['HOME'] = foyer

    cmd = [exe, '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass',
           '-File', script, '-Workspace', ws, '-SansPause',
           '-Colis', os.path.join(racine, COLIS)]
    proc = subprocess.run(cmd, cwd=ws, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=1800)
    sortie = proc.stdout or ''
    echecs = []

    # E5 avant tout le reste : un code non nul dit deja que le script est mort
    # en route, et les autres verifications n'auraient plus de sens.
    if proc.returncode != 0:
        echecs.append('E5 : code de sortie %d -- le script s\'est arrete en route'
                      % proc.returncode)

    # E6 : la signature exacte du defaut T503.
    for marque in SIGNATURES_ECHEC:
        if marque in sortie:
            ligne = next((l.strip() for l in sortie.split('\n') if marque in l), '')
            echecs.append('E6 : %s dans la sortie -- %s' % (marque, ligne[:100]))
            break

    # E1 : sources installees et empreinte prouvee.
    dst = os.path.join(ws, 'src', 'main', 'java')
    installees = sum(1 for d, _, fs in os.walk(dst) for f in fs if f.endswith('.java'))
    colis_n = sum(1 for d, _, fs in os.walk(os.path.join(colis_extrait, 'src', 'main', 'java'))
                  for f in fs if f.endswith('.java'))
    if installees != colis_n:
        echecs.append('E1 : %d fichiers installees sur %d attendus par le colis'
                      % (installees, colis_n))
    if attendu not in sortie:
        echecs.append('E1 : l\'empreinte %s n\'est pas affichee -- la preuve manque'
                      % attendu)
    if 'ne correspondent PAS' in sortie:
        echecs.append('E1 : le script signale une empreinte differente de celle du colis')

    # E2 : les fichiers retires du depot ont disparu du workspace.
    for rel in RETIRES:
        if os.path.exists(os.path.join(ws, rel)):
            echecs.append('E2 : %s est encore la (un colis n\'efface jamais tout seul)'
                          % rel)

    # E8 (T553) : tout ce que le colis declare perime a REELLEMENT disparu.
    # C'est le controle qui manquait : le script nommait les fichiers dans un
    # LISEZ-MOI au lieu de les supprimer, et aucun banc ne s'en apercevait.
    restants = []
    for r in PARASITES:
        if r.startswith('**/'):
            nom = r[3:]
            for d, _, fs in os.walk(ws):
                if nom in fs:
                    restants.append(r)
                    break
        elif os.path.exists(os.path.join(ws, r)):
            restants.append(r)
    if restants:
        echecs.append('E8 : %d parasite(s) declare(s) par le colis survivent : %s'
                      % (len(restants), ', '.join(restants[:3])))

    # E9 (T553) : chaque correction du colis a ete posee, a l'octet pres.
    # Le faux workspace les portait perimees : si elles sont encore perimees,
    # l'etape de reparation n'a rien fait.
    # T555 : seules les RESSOURCES sont reposees par le script. Le colis livre
    # aussi des bancs (tools/*.py) : un fichier de diagnostic n'a pas a etre
    # identique a l'octet dans le workspace, il n'est pas installe la-bas. On
    # restreint donc E9 aux ressources, sinon le banc reclamerait du script
    # quelque chose qu'il ne doit pas faire.
    corrections_ressources = [r for r in CORRECTIONS
                              if r.startswith('src/main/resources/')
                              and not r.startswith('src/main/resources/deepluckyblock_patch/tools/')]
    for rel in corrections_ressources:
        src = os.path.join(colis_extrait, rel)
        dstf = os.path.join(ws, rel)
        if not os.path.isfile(dstf):
            echecs.append('E9 : correction absente apres mise a jour : %s' % rel)
            continue
        with io.open(src, 'rb') as f:
            a = f.read()
        with io.open(dstf, 'rb') as f:
            b = f.read()
        if a != b:
            echecs.append('E9 : correction NON appliquee (contenu different) : %s'
                          % rel)

    # E3 : le kit a ete resynchronise, et la classe morte en a ete retiree.
    temoin = os.path.join(kit, 'deepluckyblock', 'SlbDiagnostics.java')
    if os.path.exists(temoin):
        echecs.append('E3 : le kit contient encore SlbDiagnostics.java -- le script '
                      'Gradle le recopierait et le build casserait')
    mod_kit = os.path.join(kit, 'deepluckyblock', 'DeepLuckyBlockMod.java')
    if not os.path.isfile(mod_kit):
        echecs.append('E3 : DeepLuckyBlockMod.java absent du kit apres resynchronisation')
    else:
        texte = io.open(mod_kit, encoding='utf-8', errors='replace').read()
        if 'SlbDiagnostics' in texte or 'ancienne version du kit' in texte:
            echecs.append('E3 : le kit n\'a PAS ete resynchronise -- il porte encore '
                          'l\'ancienne version, qui ecraserait le code corrige')

    # E7 : les deux formes du meme chemin ne doivent pas se melanger.
    # Sous Windows, %TEMP% a un nom court du type RUNNER~1. Si le script
    # travaille un coup avec la forme courte, un coup avec la longue, les
    # prefixes ne se correspondent plus et tous les chemins derives sont faux
    # (le banc l'a montre : E1, E3 et E6 tombes d'un coup).
    import ntpath
    formes = set()
    for l in sortie.split('\n'):
        for m in re.finditer(r'([A-Za-z]:\\[^\s\"\']*)', l):
            formes.add(ntpath.normcase(m.group(1)))
    courts = [f for f in formes if '~' in f]
    if courts:
        prefixes = {f.split('\\')[2] for f in formes if f.split('\\')[0:1]}
        if any(p in c for c in courts for p in prefixes if p and '~' not in p):
            echecs.append('E7 : la sortie melange les formes courte et longue du '
                          'meme chemin (exemple : %s)' % courts[0][:80])

    # E4 : le script de reparation Gradle est installe la ou Gradle le lit.
    init_dst = os.path.join(foyer, '.mcreator', 'gradle', 'init.d',
                            'deep-lucky-block-patch.gradle')
    if not os.path.isfile(init_dst):
        echecs.append('E4 : script de reparation non installe dans init.d')
    else:
        a = io.open(init_dst, 'rb').read()
        b = io.open(os.path.join(racine, INIT), 'rb').read()
        if a != b:
            # T546 : dire POURQUOI, pas seulement QUE. Le 3/12 la CI a rendu
            # « le script installe differe » alors que le colis etait bon ; sans
            # les octets, ce message ne permettait pas de distinguer une copie
            # ratee d'une copie d'un instant different. On rend les deux
            # empreintes, les deux tailles, et la premiere ligne qui differe.
            # T547 : COMPARER LE CONTENU, PAS LES OCTETS.
            #
            # Le 3/12, ce controle a rendu un faux positif parfaitement
            # trompeur : « installe 21054 o sha 6b39 / attendu 21390 o sha ea6d »,
            # alors que le colis etait bon et que synczipcheck le verrouille
            # octet pour octet. La difference de taille, 336 octets, est
            # exactement le nombre de lignes du fichier : c'est une conversion
            # de fin de ligne (LF -> CRLF) faite en passant la frontiere
            # Linux/Windows. Le contenu, lui, est identique.
            #
            # Deux lecons, toutes deux deja connues ailleurs dans ce depot :
            #   - l'egalite d'OCTETS est le bon contrat DANS un systeme, pas
            #     ENTRE deux systemes (c'est la meme lecon que ps1asciicheck et
            #     les 336 lignes de ce fichier) ;
            #   - un controle qui crie au loup sur une difference de forme
            #     accoutume a le voir rouge. Ici il compare donc le TEXTE,
            #     fins de ligne neutralisees, et ne signale que ce qui change
            #     vraiment : une instruction, une valeur, une ligne.
            import hashlib
            ha = hashlib.sha256(a).hexdigest()[:16]
            hb = hashlib.sha256(b).hexdigest()[:16]
            ta = a.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
            tb = b.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
            if ta == tb:
                print('E4 : fins de ligne differentes (%d o contre %d o), contenu '
                      'identique -- accepte' % (len(a), len(b)))
            else:
                detail = ''
                la, lb = ta.split(b'\n'), tb.split(b'\n')
                for i in range(min(len(la), len(lb))):
                    if la[i] != lb[i]:
                        detail = ' -- 1re ligne differente : %d' % (i + 1)
                        break
                else:
                    if len(la) != len(lb):
                        detail = ' -- %d lignes installees, %d attendues' % (
                            len(la), len(lb))
                echecs.append('E4 : le script installe differe de celui du depot '
                              '(installe %d o sha %s / attendu %d o sha %s)%s'
                              % (len(a), ha, len(b), hb, detail))
                echecs.append('E4 : installe  = %s' % init_dst)
                echecs.append('E4 : attendu   = %s'
                              % os.path.join(racine, INIT))
        if b'226' in a and '224' not in sortie:
            echecs.append('E4 : le script installe parle encore de 226 sources')

    if echecs:
        # T548 : LA FIN D'ABORD, ET COURTE.
        #
        # GitHub ne conserve que DIX annotations par job, et ce sont les
        # PREMIERES qui passent. Le 3/12, le trap du script -- la seule ligne
        # qui dit ou il est mort -- tombait a la 11e et n'arrivait jamais. On
        # n'emet donc que huit lignes de queue, AVANT tout le reste : le trap
        # est la derniere de ces huit, il passe.
        if proc.returncode != 0:
            queue = [l for l in sortie.split('\n') if l.strip()][-8:]
            print('--- FIN de la sortie du script (code %d) ---' % proc.returncode)
            for l in queue:
                print('  > %s' % l.strip())
            print('--- debut du diagnostic ---')
        for e in echecs:
            print('ECHEC  %s' % e)
        print()
        # T504 : TOUTE la sortie. Les journaux d'Actions sont inatteignables
        # depuis le poste de l'agent ; seules les annotations se lisent, et une
        # sortie tronquee oblige a un aller-retour de plus par defaut trouve.
        # On reemet donc tout, prefixes par leur numero de ligne.
        lignes = sortie.split('\n')
        print('--- sortie COMPLETE du script (%d lignes) ---' % len(lignes))
        for i, l in enumerate(lignes, 1):
            if l.strip():
                print('%03d| %s' % (i, l))
        print('ps1execcheck : %d engagement(s) rompu(s)' % len(echecs))
        return 1

    print('ps1execcheck : 9 engagements tenus -- le script a ete EXECUTE contre un '
          'faux workspace (sources et kit perimes, .class, dossier vide)')
    print('               %d fichiers installes, empreinte %s prouvee, fichiers '
          'retires absents,' % (installees, attendu))
    print('               kit resynchronise, script Gradle installe, aucune erreur de chemin,')
    print('               %d parasite(s) du colis efface(s), %d correction(s) reposee(s) '
          'a l octet pres' % (len(PARASITES), len(CORRECTIONS)))
    return 0


if __name__ == '__main__':
    sys.exit(controler(sys.argv[1] if len(sys.argv) > 1 else '.'))
