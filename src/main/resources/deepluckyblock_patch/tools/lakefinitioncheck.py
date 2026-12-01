#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lakefinitioncheck.py -- verrous de la finition du lac carmin (T488).

REGLE DU DEV (run du 25/11/2026, monde TEST2 (2), centre [130,44,342]) :

  1. « je vois dans les airs des fragments d'anciens terrains [...] tout ce qui est
     entite qui est reste dans les aires (blocs non solides genre snow carpet, herbes,
     fleurs etc [...] des blocs de neige [...] des blocs de powdered snow) qui n'ont pas
     leur place dans le ciel [...] trouve la cause, et regle en preventif aussi pour les
     autres blocs du meme genre qui pourraient bugger de la meme facon, moddes inclus »
  2. « tu n'as pas replante les arbres dans le terrain, et t'as pas repeint ni remis de
     la vegetation sur le sol repeint -- regle ca ! »
  4. « tu as oublie de fixwater aussi, on a une fonction pour ca normalement »
  5. « il reste quelques chunks dans la structure, appartenant a l'ancien terrain »
  6. « si je vais pour casser a la main ce fameux chunk qui n'a pas sa place ici, il se
     remet instantanement comme du rollback »

LES DEUX DEFAUTS TROUVES :

  A. appliquerChunk() bornait son rabotage a sommetVeg[], releve avec la heightmap
     MOTION_BLOCKING. Cette heightmap ignore PAR DEFINITION tout bloc sans collision :
     couche de neige, tapis, herbes, fleurs, neige poudreuse. Le sommet tombait donc
     SOUS eux et le rabotage les laissait flotter -- exactement la liste du reproche 1.
     Correction : WORLD_SURFACE (premier bloc NON AIR), qui englobe la famille entiere,
     blocs moddes compris, sans liste nominative.

  B. clearChunkDirect() et appliquerChunk() ecrivent directement dans les palettes de
     section. Aucun client n'en est informe : le joueur continue d'afficher l'ancien
     terrain la ou le serveur a deja pose de l'air (reproche 5), et quand il casse un de
     ces blocs fantomes, le serveur acquitte sa prediction sans envoyer de changement --
     le client revient alors a l'etat perime qu'il a en cache, ce qui se voit comme un
     rollback instantane (reproche 6). Correction : markChunkModified() a chaque chunk
     ecrit, puis broadcastModifiedChunks() en fin de chantier.

  Et la finition absente : le lac ne passait par aucune des passes de decorateFinish
  (reproches 2 et 4). On rebranche les passes COSMETIQUES seulement -- fixwater, purge
  des couvertures volantes, balayage des flottants -- sans fuseGroundToStructure ni
  enforceGlacisGradient, qui sont la chaine de lissage debranchee en T469.

CE QUE VERIFIENT LES VERROUS :
  V1  le releve du sommet n'utilise plus MOTION_BLOCKING mais WORLD_SURFACE
  V2  les DEUX ecritures directes de palette marquent leur chunk comme modifie
  V3  la diffusion aux clients existe et vient APRES les passes de finition
  V4  fixwater est appele par le lac, via l'acces public ajoute
  V5  la purge des couvertures volantes est appelee sur l'anneau, pas sur la seule emprise
  V6  la finition ne rappelle PAS la chaine de lissage debranchee en T469
  V7  les chunks restent tenus jusqu'a la fin de la finition (release dans le callback)
  V8  le critere de purge reste generique (classes + tags), jamais une liste de blocs
  V9  les arbres sont releves AVANT le creusement, et le releve est vide a chaque chantier
  V10 les arbres sont replantes, et la replantation se re-ancre sur le sol COURANT
  V11 le sol est repeint et revegetalise apres la pose
  V12 l'emprise est protegee pendant l'habillage, puis la protection est levee
  V13 le lac diffuse SA PROPRE liste de chunks, pas seulement le registre global que
      prepZoneInternal() remet a zero ; liste alimentee par les deux chemins
      d'ecriture et videe au demarrage de chaque chantier
  V14 la diffusion est POMPEE par tranches bornees a chaque tick, et la pompe tourne
      avant toute sortie anticipee du tick (sinon le reliquat ne part jamais)

USAGE : python3 lakefinitioncheck.py [racine]
"""
import os
import re
import sys

LAC = 'src/main/java/deepluckyblock/procedures/CrimsonLakeStructureSpawnProcedure.java'
PREP = 'src/main/java/deepluckyblock/procedures/StructureTerrainPrep.java'


def sans_commentaires(src):
    """Retire commentaires et chaines en PRESERVANT le nombre de lignes."""
    out = []
    i, n, etat = 0, len(src), None
    while i < n:
        c = src[i]
        if etat == '//':
            if c == '\n':
                etat = None
                out.append(c)
            else:
                out.append(' ')
        elif etat == '/*':
            if c == '*' and i + 1 < n and src[i + 1] == '/':
                etat = None
                out.append('  ')
                i += 2
                continue
            out.append('\n' if c == '\n' else ' ')
        elif etat == '"':
            if c == '\\':
                out.append('  ')
                i += 2
                continue
            if c == '"':
                etat = None
            out.append(' ')
        else:
            if c == '/' and i + 1 < n and src[i + 1] == '/':
                etat = '//'
                out.append('  ')
                i += 2
                continue
            if c == '/' and i + 1 < n and src[i + 1] == '*':
                etat = '/*'
                out.append('  ')
                i += 2
                continue
            if c == '"':
                etat = '"'
                out.append(' ')
            else:
                out.append(c)
        i += 1
    return ''.join(out)


def corps(code, entete):
    """Extrait le corps d'une methode par equilibrage d'accolades."""
    i = code.find(entete)
    if i < 0:
        return None
    j = code.find('{', i)
    if j < 0:
        return None
    prof, k = 0, j
    while k < len(code):
        if code[k] == '{':
            prof += 1
        elif code[k] == '}':
            prof -= 1
            if prof == 0:
                return code[j:k + 1]
        k += 1
    return None


def controler(racine):
    echecs = []
    plac = os.path.join(racine, LAC)
    pprep = os.path.join(racine, PREP)
    for p in (plac, pprep):
        if not os.path.isfile(p):
            print('!! fichier absent : %s' % p)
            return 1
    lac = sans_commentaires(open(plac, encoding='utf-8').read())
    prep = sans_commentaires(open(pprep, encoding='utf-8').read())

    # ---- V1 : le releve du sommet voit les blocs sans collision ----
    # Cherche par ROLE dans tout le fichier : talusMesurer() n'est qu'un passe-plat
    # vers la classe interne, son corps ne contient pas le releve.
    aff = re.search(r'sommetVeg\s*\[\s*i\s*\]\s*=(.{0,220})', lac, re.S)
    if not aff:
        echecs.append('V1 : aucune affectation de sommetVeg[i] trouvee -- le releve du '
                      'sommet de colonne a disparu ; le rabotage ne peut plus se borner.')
    else:
        expr = aff.group(1)
        if 'MOTION_BLOCKING' in expr:
            echecs.append('V1 : sommetVeg[i] est encore releve avec MOTION_BLOCKING. '
                          'Cette heightmap ignore par definition les blocs sans collision '
                          '(neige fine, tapis, herbes, fleurs, neige poudreuse) : ce sont '
                          'exactement les blocs que le dev voit flotter dans les airs.')
        if 'WORLD_SURFACE' not in expr:
            echecs.append('V1 : sommetVeg[i] doit etre releve avec WORLD_SURFACE (premier '
                          'bloc NON AIR) pour couvrir toute la famille, mods compris.')

    # ---- V2 : les deux ecritures directes de palette marquent leur chunk ----
    for nom, entete in (('appliquerChunk', 'private void appliquerChunk'),
                        ('clearChunkDirect', 'private long clearChunkDirect')):
        b = corps(lac, entete)
        if b is None:
            echecs.append('V2 : methode %s introuvable -- une ecriture directe de palette '
                          'a ete supprimee ou renommee.' % nom)
            continue
        if not re.search(r'(getStates\(\)|states)\s*\.\s*set\s*\(', b):
            echecs.append('V2 : %s n ecrit plus en palette ; verrou a reviser.' % nom)
        if 'markChunkModified' not in b:
            echecs.append('V2 : %s ecrit directement en palette sans marquer son chunk '
                          '(markChunkModified). Les clients gardent alors l ancien terrain '
                          'affiche, et casser un bloc fantome le fait revenir comme un '
                          'rollback.' % nom)

    # ---- V3 : la diffusion existe, et apres les passes de finition ----
    iDiff = lac.find('broadcastModifiedChunks')
    if iDiff < 0:
        echecs.append('V3 : le lac ne diffuse jamais les chunks modifies aux clients. '
                      'Sans broadcastModifiedChunks le travail reste invisible cote joueur.')
    else:
        iPurge = lac.find('clearFlyingCover')
        iSweep = lac.find('sweepFloatingNaturalPass')
        for nomp, ip in (('clearFlyingCover', iPurge), ('sweepFloatingNaturalPass', iSweep)):
            if ip >= 0 and ip > iDiff:
                echecs.append('V3 : %s est appele APRES broadcastModifiedChunks ; ses '
                              'ecritures ne seraient jamais diffusees.' % nomp)

    # ---- V4 : fixwater branche et accessible ----
    if 'fixWaterAround' not in lac:
        echecs.append('V4 : le lac n appelle pas fixwater. Le dev : « tu as oublie de '
                      'fixwater aussi, on a une fonction pour ca normalement ».')
    if not re.search(r'public\s+static\s+void\s+fixWaterAround\s*\(', prep):
        echecs.append('V4 : fixWaterAround doit etre public dans StructureTerrainPrep '
                      '(fixWaterNearStructure est prive et donc inatteignable du lac).')
    if 'fixWaterNearStructure' not in (corps(prep, 'public static void fixWaterAround') or ''):
        echecs.append('V4 : fixWaterAround doit deleguer a fixWaterNearStructure, la '
                      'fonction existante -- pas en reecrire une autre.')

    # ---- V5 : purge appliquee a l anneau, pas a la seule emprise ----
    if 'clearFlyingCover' not in lac:
        echecs.append('V5 : la purge des couvertures volantes n est pas appelee par le lac.')
    else:
        app = re.search(r'clearFlyingCover\s*\(([^;]{0,160})\)', lac)
        if app and not re.search(r'\ba[Mm](in|ax)\b|anneau', app.group(1)):
            echecs.append('V5 : clearFlyingCover semble appele sur l emprise seule. Les '
                          'blocs suspendus signales sont sur le talus, donc hors emprise : '
                          'la purge doit porter sur l anneau.')
    if not re.search(r'public\s+static\s+void\s+clearFlyingCover\s*\(', prep):
        echecs.append('V5 : clearFlyingCover doit etre public dans StructureTerrainPrep.')

    # ---- V6 : la chaine de lissage debranchee en T469 ne revient pas ----
    for interdit in ('fuseGroundToStructure', 'enforceGlacisGradient', 'decorateFinish'):
        if interdit in lac:
            echecs.append('V6 : le lac rappelle %s. Cette chaine de lissage a ete '
                          'debranchee en T469 apres cinq rafistolages rates ; la '
                          'rebrancher ramene tranchees et crevasses.' % interdit)

    # ---- V7 : les chunks tenus jusqu a la fin de la finition ----
    # Le fichier compte plusieurs release() sur les chemins d'abandon : un simple
    # « il en existe un plus loin » serait satisfait par eux et ne mordrait sur rien.
    # On verifie donc les deux moities du ROLE, dans la fenetre de la finition.
    rels = [m.start() for m in re.finditer(r'ChunkKeeper\.release', lac)]
    if not rels:
        echecs.append('V7 : plus aucun release de ChunkKeeper -- fuite de chunks tenus.')
    elif iDiff >= 0:
        # (a) le relachement doit suivre la diffusion DANS LE MEME BLOC.
        if not any(iDiff < r < iDiff + 300 for r in rels):
            echecs.append('V7 : aucun ChunkKeeper.release ne suit immediatement la '
                          'diffusion. Le relachement doit clore la finition, sinon les '
                          'chunks restent tenus ou sont lachés trop tot.')
        # (b) rien ne doit relacher les chunks entre le debut de la finition et elle.
        # Prendre la DERNIERE borne avant la diffusion : la premiere du fichier
        # appartient au chemin d'abandon, qui relache legitimement ses chunks.
        bornes = [m.start() for m in re.finditer(r'lakeOceanRelocs = 0;', lac)
                  if m.start() < iDiff]
        iFin = bornes[-1] if bornes else -1
        if iFin >= 0 and any(iFin < r < iDiff for r in rels):
            echecs.append('V7 : un ChunkKeeper.release intervient ENTRE la fin de la pose '
                          'et la diffusion. Les chunks peuvent se decharger pendant la '
                          'finition, qui travaillerait alors sur des chunks absents.')

    # ---- V8 : le critere de purge reste generique ----
    dec = corps(prep, 'private static boolean isSurfaceDecor')
    if dec is None:
        echecs.append('V8 : isSurfaceDecor introuvable -- le critere generique de la '
                      'purge a disparu.')
    else:
        if 'instanceof' not in dec:
            echecs.append('V8 : isSurfaceDecor ne raisonne plus par classe de bloc ; la '
                          'couverture des blocs moddes n est plus garantie.')
        if '.is(net.minecraft.tags.BlockTags' not in dec and 'BlockTags.' not in dec:
            echecs.append('V8 : isSurfaceDecor ne raisonne plus par tag ; le dev a demande '
                          'un correctif preventif « moddes inclus », donc pas une liste.')

    # ---- V9 : releve des arbres avant le creusement, remis a zero par chantier ----
    if 'captureTreesInChunk' not in lac:
        echecs.append('V9 : aucun releve d arbres dans le lac. replantTrees() n aurait '
                      'alors rien a replanter : le dev « tu n as pas replante les arbres ».')
    else:
        mes = corps(lac, 'private void mesurerChunk')
        if mes is None or 'captureTreesInChunk' not in mes:
            echecs.append('V9 : le releve des arbres doit se faire dans mesurerChunk, '
                          'c est-a-dire AVANT le creusement et sur un balayage deja '
                          'budgete. Apres le clear les arbres n existent plus.')
        elif re.search(r'if\s*\(\s*(false|0\s*[=!]=\s*1|1\s*==\s*0)\s*\)[\s\S]{0,160}$',
                       mes[:mes.find('captureTreesInChunk')]):
            # Un verrou de PRESENCE ne verifie pas l'EFFET : « if (false) capture... »
            # laisse le texte en place tout en desactivant le releve.
            echecs.append('V9 : le releve des arbres est desactive par une garde '
                          'toujours fausse. Le texte est la, l effet non.')
        # Le releve doit avoir lieu a la MESURE, jamais a l'application : a ce
        # moment le clear est passe et il n y a plus d arbre a relever.
        app = corps(lac, 'private void appliquerChunk') or ''
        if 'captureTreesInChunk' in app:
            echecs.append('V9 : un releve d arbres a lieu dans appliquerChunk, donc '
                          'APRES le creusement : il ne releverait que du vide.')
    if 'resetCapturedTrees' not in lac:
        echecs.append('V9 : le releve d arbres n est jamais vide ; un chantier '
                      'replanterait les arbres du chantier precedent.')
    if not re.search(r'public\s+static\s+void\s+captureTreesInChunk\s*\(', prep):
        echecs.append('V9 : captureTreesInChunk doit etre public dans StructureTerrainPrep.')
    capt = corps(prep, 'public static void captureTreesInChunk') or ''
    if 'scanTrees' not in capt:
        echecs.append('V9 : captureTreesInChunk doit deleguer a scanTrees, la fonction '
                      'existante -- pas en reecrire une autre.')

    # ---- V10 : replantation, re-ancree sur le sol courant ----
    if 'replantCapturedTrees' not in lac:
        echecs.append('V10 : les arbres releves ne sont jamais replantes.')
    rep = corps(prep, 'public static void replantCapturedTrees') or ''
    if 'replantTrees' not in rep:
        echecs.append('V10 : replantCapturedTrees doit deleguer a replantTrees.')
    job = corps(prep, 'private static final class ReplantJob') or ''
    if 'findNaturalGroundY' not in job:
        echecs.append('V10 : ReplantJob ne cherche plus le sol courant '
                      '(findNaturalGroundY). Sur un terrain abaisse par le talus, les '
                      'arbres seraient replantes a leur ancienne altitude, donc '
                      'suspendus -- precisement le defaut qu on corrige.')

    # ---- V11 : repeinture et revegetalisation ----
    if 'dressAndRevegetate' not in lac:
        echecs.append('V11 : le sol n est ni repeint ni revegetalise. Le dev : « t as '
                      'pas repeint ni remis de la vegetation sur le sol repeint ».')
    dre = corps(prep, 'public static void dressAndRevegetate') or ''
    if 'dressOrLegacy' not in dre:
        echecs.append('V11 : dressAndRevegetate doit deleguer a dressOrLegacy, qui '
                      'habille avec la palette naturelle puis repose la vegetation.')
    iDress = lac.find('dressAndRevegetate')
    iPlant = lac.find('replantCapturedTrees')
    if iDress >= 0 and iPlant >= 0 and iPlant < iDress:
        echecs.append('V11 : les arbres sont replantes AVANT la repeinture du sol ; '
                      'l habillage repasserait sur leurs pieds.')

    # ---- V12 : emprise protegee pendant l habillage, protection levee ensuite ----
    iProt = lac.find('protectFootprint')
    if iProt < 0:
        echecs.append('V12 : l emprise n est pas protegee pendant l habillage ; la '
                      'repeinture passerait par-dessus la structure posee.')
    elif iDress >= 0 and iProt > iDress:
        echecs.append('V12 : protectFootprint est pose APRES l habillage, donc trop tard.')
    iLeve = lac.find('clearFootprintProtection')
    if iLeve < 0:
        echecs.append('V12 : la protection d emprise n est jamais levee ; elle fuirait '
                      'sur le chantier suivant.')
    elif iDiff >= 0 and not (iDiff < iLeve < iDiff + 300):
        # L'ordre du TEXTE ne dit rien ici : les etapes sont des lambdas definies
        # dans l'ordre inverse de leur execution. On verifie donc le ROLE -- la
        # levee doit se faire dans le bloc final, celui de la diffusion.
        echecs.append('V12 : la protection d emprise n est pas levee dans le bloc final '
                      '(celui de la diffusion). Levee trop tot, l habillage deborderait '
                      'sur la structure ; jamais levee, elle fuirait sur le chantier '
                      'suivant.')

    # ---- V14 : empreinte de pose connue avant peinture du Crimson Lake ----
    paste = corps(lac, 'private static boolean placeCrimsonOne') or ''
    install = corps(lac, 'private static void installLakeStructureContext') or ''
    if 'j.pastedOccupied.add(BlockPos.asLong(wx, wy, wz))' not in paste:
        echecs.append('V14 : la pose du lac ne collecte pas les positions non-air reelles.')
    if 'j.baseYByColumn.put(colKey, wy)' not in paste:
        echecs.append('V14 : les colonnes de base du NBT ne sont pas collectees pendant la pose.')
    if ('setPastedStructureContext(j.pastedOccupied, baseSet, structureY0)' not in install
            or 'baseY.long2IntEntrySet()' not in install):
        echecs.append('V14 : le contexte exact de structure n est pas publie a partir des blocs poses.')
    iInstall = lac.find('installLakeStructureContext(j);')
    water_photo = re.search(r'captureWaterReferenceForFix\s*\(\s*flvl, fMin, fMax', lac)
    iWaterPhoto = water_photo.start() if water_photo else -1
    iDress = lac.find('dressAndRevegetate(flvl, fMin, fMax')
    if iInstall < 0 or iWaterPhoto < 0 or iDress < 0 or iInstall > iWaterPhoto or iInstall > iDress:
        echecs.append('V14 : le contexte exact doit etre installe avant la photographie d eau et l habillage de finition.')
    if 'StructureTerrainPrep.clearPastedStructureContext();' not in lac:
        echecs.append('V14 : le contexte de la structure doit etre efface a la fin du chantier.')

    # ---- V15 : habillage et replantation couvrent aussi les chunks absents au depart ----
    if 'standaloneFinishMargin(TALUS_LARGEUR)' not in lac:
        echecs.append('V15 : le ChunkKeeper ne couvre pas le halo complet peinture/replantation.')
    if 'if (!level.hasChunk(cx, cz)) continue' in prep:
        echecs.append('V15 : ChunkMajorZone exclut encore les chunks absents de la file de rattrapage.')
    if ('return Math.max(Math.max(0, surveyedMargin) + 16' not in prep
            or 'terrainRing() + NATURALIZE_EXTRA_RING' not in prep):
        echecs.append('V15 : la marge autonome n inclut pas le ring de peinture et le halo des arbres.')

    # ---- V16 : le fixwater couvre TOUTE l'emprise, ou le dit ----
    # Reproche du dev, run du 29/11 : « ah ! le fixwater a manque une zone ! ».
    # Son log disait pourtant « TERMINE » : la phase 2/3 avait ete coupee par un
    # plafond de securite apres 1 000 001 cellules, avec 211 767 cellules hors
    # chunk charge jetees en silence.
    #
    # Le dev a ete clair : pas de securite supplementaire, il veut que le lac
    # soit draine en entier. Le verrou interdit donc tout compteur qui arrete la
    # propagation -- ce n'est pas une orthographe qu'on verifie, c'est l'absence
    # d'un plafond.
    fix = corps(prep, 'private static final class FixWaterJob') or ''
    if not fix:
        echecs.append('V16 : FixWaterJob introuvable.')
    else:
        # a) plus AUCUN plafond de cellules : ni constante, ni test qui coupe.
        if re.search(r'FIXWATER_SEEN_MAX', prep + fix):
            echecs.append('V16 : FIXWATER_SEEN_MAX est de retour. Ce plafond a coupe '
                          'la phase 2/3 du 29/11 a 1 000 001 cellules sur un lac '
                          'legitime de 122 346 sources, et la zone manquante est '
                          'exactement le trou que le dev a vu.')
        if re.search(r'if\s*\(\s*\w*(?:visite|visited|seen)\w*\s*[>\]]', fix):
            echecs.append('V16 : le BFS compare encore son compteur de cellules a un '
                          'seuil : la propagation peut s arreter avant la rive.')
        # b) le budget de TEMPS, lui, est legitime : il ajourne et reprend.
        if 'FIXWATER_PHASE_BUDGET_MS' not in fix:
            echecs.append('V16 : plus de budget de temps par phase : une passe d eau '
                          'pourrait faire tomber le serveur en « Can t keep up ! » '
                          'et affamer la repeinture du sol.')
        # c) une cellule ecartee faute de chunk force une passe de plus.
        if not re.search(r'skipped\w*\+\+', fix):
            echecs.append('V16 : les cellules ecartees faute de chunk charge ne sont '
                          'plus comptees : une colonne sautee ne serait jamais reprise.')
        if not re.search(r'resteADire\s*=\s*[^;]*skipped', fix):
            echecs.append('V16 : la decision de refaire une passe ne regarde pas les '
                          'cellules sautees. Les 211 767 cellules du 29/11 ne seraient '
                          'jamais reprises.')
        # d) la sortie doit conditionner le verdict a l etat, et non l ignorer.
        if not re.search(r'if\s*\(\s*resteADire\s*\)\s*\{[\s\S]{0,300}?incomplete\s*=\s*true', fix):
            echecs.append('V16 : la sortie de phase ne teste pas resteADire avant de se '
                          'declarer complete. C est exactement la sortie silencieuse du '
                          'run du 29/11 : 211 767 cellules sautees, et « TERMINE ».')
        if not re.search(r'incomplete\s*\?', fix):
            echecs.append('V16 : le log final n affiche pas l etat incomplete : la phase '
                          'peut encore imprimer un succes sans mention contraire.')
        # e) l arret incomplet doit CRIER. Les messages vivent dans des litteraux,
        #    que sans_commentaires() blanchit : on relit la source BRUTE ici.
        brut = corps(open(pprep, encoding='utf-8').read(),
                     'private static final class FixWaterJob') or ''
        if not re.search(r'LOGGER\.error\("[^"\n]*ALERTE[^"\n]*INCOMPLETE', brut):
            echecs.append('V16 : l arret incomplet ne leve pas d alerte INCOMPLETE au '
                          'niveau erreur. Une phase d eau non couverte doit crier.')

    # ---- V13 : la diffusion ne depend pas d'un registre qu'un tiers peut vider ----
    if 'broadcastChunkKeys' not in lac:
        echecs.append('V13 : le lac ne diffuse que via le registre global '
                      'MODIFIED_CHUNK_KEYS. prepZoneInternal() le remet a zero, donc '
                      'toute autre structure apparue pendant les 540 s du chantier '
                      'efface les chunks du lac avant diffusion : le joueur garderait '
                      'l ancien terrain affiche, par intermittence.')
    else:
        if not re.search(r'(private\s+static\s+final\s+)?java\.util\.Set<Long>\s+LAKE_CHUNKS_REECRITS',
                         lac):
            echecs.append('V13 : le lac n a pas de liste propre de chunks reecrits.')
        for nom, entete in (('appliquerChunk', 'private void appliquerChunk'),
                            ('clearChunkDirect', 'private long clearChunkDirect')):
            b = corps(lac, entete) or ''
            if 'LAKE_CHUNKS_REECRITS' not in b:
                echecs.append('V13 : %s n alimente pas la liste propre du lac ; ses '
                              'chunks ne seraient jamais diffuses.' % nom)
        # Trois exigences de ROLE, verifiees separement : un simple « il existe un
        # clear quelque part » est satisfait par n'importe lequel des deux et ne
        # mord sur rien.
        lm = corps(lac, 'void lancerMesure') or ''
        if 'LAKE_CHUNKS_REECRITS.clear()' not in lm:
            echecs.append('V13 : la liste propre n est pas videe au demarrage du '
                          'chantier (lancerMesure) ; un chantier rediffuserait les '
                          'chunks du chantier precedent.')
        # DERNIERE occurrence : la premiere est celle de la pompe, qui retire ses
        # chunks un a un par iterateur et n'a donc pas a les « clear ».
        iB = lac.rfind('broadcastChunkKeys')
        iC = [m.start() for m in re.finditer(r'LAKE_CHUNKS_REECRITS\.clear\(\)', lac)]
        if iB >= 0:
            if not any(iB < c < iB + 400 for c in iC):
                echecs.append('V13 : la liste propre n est pas videe APRES la '
                              'diffusion ; elle enflerait d un chantier a l autre.')
            if any(iB - 400 < c < iB for c in iC):
                echecs.append('V13 : la liste propre est videe juste AVANT la '
                              'diffusion, qui partirait alors a vide.')
    if not re.search(r'public\s+static\s+void\s+broadcastChunkKeys\s*\(', prep):
        echecs.append('V13 : broadcastChunkKeys doit etre public dans StructureTerrainPrep.')

    # ---- V14 : diffusion etalee, bornee, et pompee avant toute sortie ----
    if 'pomperDiffusion' not in lac:
        echecs.append('V14 : aucune pompe de diffusion. Les ~870 chunks du chantier '
                      'partiraient tous dans le meme tick, sur un serveur qui affiche '
                      'deja « Can\'t keep up! » jusqu a 23 s.')
    else:
        pompe = corps(lac, 'private static int pomperDiffusion') or ''
        # Chercher la constante N IMPORTE OU dans la pompe serait aveugle : elle
        # figure aussi dans la taille initiale de la liste. C'est la CONDITION DE
        # BOUCLE qui doit la porter, sinon la pompe draine tout en un tick.
        def conditions_de_boucle(code):
            out = []
            for m in re.finditer(r'\b(while|for)\s*\(', code):
                i = m.end() - 1
                prof, k = 0, i
                while k < len(code):
                    if code[k] == '(':
                        prof += 1
                    elif code[k] == ')':
                        prof -= 1
                        if prof == 0:
                            out.append(code[i + 1:k])
                            break
                    k += 1
            return out
        if not any('DIFFUSION_CHUNKS_PAR_TICK' in c for c in conditions_de_boucle(pompe)):
            echecs.append('V14 : la boucle de la pompe n est pas bornee par '
                          'DIFFUSION_CHUNKS_PAR_TICK ; elle enverrait tous les chunks '
                          'dans le meme tick, ce qui annule son interet.')
        if not re.search(r'private\s+static\s+final\s+int\s+DIFFUSION_CHUNKS_PAR_TICK\s*=\s*\d+',
                         lac):
            echecs.append('V14 : la borne par tick doit etre une constante chiffree.')
        if 'it.remove()' not in pompe and 'remove(' not in pompe:
            echecs.append('V14 : la pompe ne retire pas les chunks envoyes ; elle '
                          'renverrait indefiniment les memes.')
        # La pompe doit tourner AVANT la sortie anticipee du tick, sinon le
        # reliquat reste en attente des que les files du lac se vident.
        tick = corps(lac, 'public static void onServerTick') or ''
        iP = tick.find('pomperDiffusion')
        iR = tick.find('return;')
        if iP < 0:
            echecs.append('V14 : la pompe n est pas appelee dans le tick serveur.')
        else:
            sortie = re.search(r'if\s*\(PASTE_Q\.isEmpty\(\)[^;]*\)\s*return;', tick)
            if sortie and iP > sortie.start():
                echecs.append('V14 : la pompe est appelee APRES la sortie anticipee du '
                              'tick. Des que les files du lac se vident, le reliquat de '
                              'chunks ne serait plus jamais diffuse.')

    # ---- V17 : un chunk epingle mais sorti de memoire est REDEMANDE ----
    # Run du 29/11 : la repeinture a abandonne 42960 colonnes « z 384..527 » en
    # annoncant « le chargeur est au repos depuis plus de 20 s (0 en attente) ».
    # Les deux affirmations etaient exactes et se contredisaient : `keep()` ne
    # demande que les chunks JAMAIS epingles ; un chunk epingle puis evince (vu :
    # par lots de 2 a 4, la signature du pipeline vanilla) n'etait redemande par
    # personne. La zone se croyait au repos, le rattrapage la croyait, et le sol
    # restait nu.
    keep = corps(open(os.path.join(racine, 'src', 'main', 'java', 'deepluckyblock',
                                   'util', 'ChunkKeeper.java'), encoding='utf-8').read(),
                 'public static boolean progressing') or ''
    if not keep:
        echecs.append('V17 : ChunkKeeper.progressing introuvable.')
    else:
        # a) le juge du repos doit regarder les chunks epingles manquants.
        if not re.search(r'\bpinned\b', keep) and 'missingPinned' not in keep:
            echecs.append('V17 : progressing ne regarde QUE la file `pending`. Un chunk '
                          'epingle puis decharge n y figure plus : la zone se declare '
                          'au repos avec des chunks absents, et le rattrapage conclut '
                          '(c est le run du 29/11).')
    ck = open(os.path.join(racine, 'src', 'main', 'java', 'deepluckyblock',
                           'util', 'ChunkKeeper.java'), encoding='utf-8').read()
    if 'reRequestMissingPinned' not in ck:
        echecs.append('V17 : aucune re-demande des chunks epingles sortis de memoire. '
                      'Un ticket re-arme maintient un chunk present, il ne regenere '
                      'jamais un chunk absent.')
    else:
        relance = corps(ck, 'public static int reRequestMissingPinned') or ''
        if 'requestThen' not in relance:
            echecs.append('V17 : la re-demande doit passer par SafeSurface.requestThen, '
                          'qui rend le compteur d appels en vol ; sans lui le debit '
                          'finit par tomber a zero et plus RIEN ne se charge.')
        # b) l effort doit etre BORNE, sinon on remplace un abandon par une attente infinie.
        if 'MAX_RELANCE_PAR_CHUNK' not in relance:
            echecs.append('V17 : les relances ne sont pas bornees par chunk. Redemander '
                          'sans compter transforme un abandon premature en attente sans '
                          'fin : le rattrapage ne conclurait plus jamais.')
        if not re.search(r'lostPinnedCount', keep):
            echecs.append('V17 : le repos doit exclure les chunks dont le budget de '
                          'relance est epuise, sinon la zone ne sera plus jamais '
                          'declaree au repos.')
    # c) les deux rattrapages doivent REDEMANDER a chaque tour, pas seulement attendre.
    # ATTENTION : ne PAS relire le fichier brut dans `prep`. La version d'avant
    # ecrasait ici la copie sans commentaires par le texte brut (ligne 552), si
    # bien que TOUTES les regles suivantes -- V17 comme V18/V19/V20 -- lisaient
    # les commentaires. Un `skippedPasse++` cite dans un COMMENTAIRE suffisait a
    # faire echouer V20, et un correctif annonce en commentaire aurait suffi a la
    # faire passer : un banc qui juge les commentaires ne juge pas le code.
    prep_brut = open(pprep, encoding='utf-8').read()
    if prep.count('reRequestMissingPinned') < 2:
        echecs.append('V17 : la repeinture et la replantation doivent toutes deux '
                      'redemander leurs chunks manquants a chaque tour de rattrapage '
                      '(trouve %d appel(s)).' % prep.count('reRequestMissingPinned'))
    # (prep_brut ne sert qu'aux chaines litterales, jamais au code.)

    # ---- V18 : une zone tenue ne se relache pas SOUS le chantier ----
    # Run du 29/11 : la repeinture et la replantation etaient deja instrumentees
    # et ont pourtant annonce « 50408 colonne(s) NON HABILLEES (0 en attente,
    # chargeur au repos) ». Zero en attente ET au repos ne peut vouloir dire
    # qu'une chose : ChunkKeeper ne tient plus de zone pour ce niveau. Le
    # garde-fou de duree de keep() rendait la zone au bout de 10 minutes de
    # detention TOTALE, sans regarder si le pipeline travaillait encore, et le
    # faisait par warn() -- muet tant que DebugLog.ENABLED est faux.
    keep_txt = corps(ck, 'private static void keep(ServerLevel level, boolean preuveDeVie)') or ''
    if not keep_txt:
        echecs.append('V18 : keep() n a plus sa variante preuveDeVie : la pompe '
                      'autonome et les passes ne peuvent plus etre distinguees, et '
                      'le garde-fou de duree ne peut plus rien mesurer de juste.')
    else:
        # a) la mesure doit partir du DERNIER APPEL, pas du debut de la detention.
        #    (Verifier la seule presence du champ ne suffit pas : il peut n'etre
        #    qu'affecte, pendant que le garde-fou continue de lire holdStartMs.)
        # T509 : et la mesure doit passer par l HORLOGE DE CHANTIER, pas par le
        # temps reel nu. En solo le jeu se met en pause : un garde-fou en temps
        # reel expire pendant qu aucune tranche ne tourne, et la zone est rendue
        # au chunk system au milieu du chantier. C est le meme defaut que le
        # run du 29/11, vu par l autre bout : la zone disparait alors que le
        # pipeline n a jamais eu le temps de travailler.
        if not re.search(r'sinceCall\s*=\s*(?:deepluckyblock\.util\.)?ModeJeu\.maintenantMs\(level\)\s*-\s*z\.lastKeepCallMs',
                         keep_txt):
            echecs.append('V18 : le garde-fou de duree ne se mesure pas depuis le '
                          'dernier appel reel a keep(), sur l horloge de chantier '
                          '(ModeJeu.maintenantMs) : en solo une pause du jeu suffit '
                          'a rendre la zone en plein chantier -- c est exactement '
                          'le run du 29/11 (0 en attente, chargeur au repos, '
                          '50408 colonnes nues).')
        if not re.search(r'if\s*\(\s*sinceCall\s*>', keep_txt):
            echecs.append('V18 : le garde-fou de duree ne teste pas sinceCall.')
        # b) un pipeline vivant rappelle keep() : il doit REARMER le compte, et la
        #    pompe autonome ne doit PAS le rearmer (sinon le garde-fou ne se
        #    declencherait plus jamais sur une zone orphelinee).
        if 'preuveDeVie' not in keep_txt:
            echecs.append('V18 : rien ne distingue l appel des passes de celui de la '
                          'pompe autonome : soit la pompe s auto-rearme (le garde-fou '
                          'ne se declenche plus jamais), soit les passes ne rearment '
                          'pas (la zone meurt sous le chantier).')
        if 'keep(level, false)' not in ck:
            echecs.append('V18 : la pompe autonome ne s declare pas comme telle '
                          '(keep(level, false) introuvable) : elle rearme le '
                          'garde-fou et la zone orphelinee ne serait plus jamais '
                          'relachee.')
        if re.search(r'DebugLog\.warn\(LOGGER,\s*"\[DLB-CHUNKS\] zone tenue', keep_txt):
            echecs.append('V18 : le relachement de la zone passe par warn(), muet par '
                          'defaut -- c est le silence qui a fait chercher le defaut '
                          'ailleurs pendant deux runs. Il doit alerter.')
    if 'lastKeepCallMs' not in ck:
        echecs.append('V18 : le champ lastKeepCallMs n existe pas dans ChunkKeeper.')
    # cote passes : on ne juge pas une zone qu on ne tient plus.
    # ET il doit la retablir si elle a disparu : constater le vide sans le combler
    # laisserait la passe lire un monde decharge en le signalant poliment.
    if not re.search(r'ChunkKeeper\.held\(\s*level\s*\)', prep):
        echecs.append('V18 : l habillage ne verifie pas que la zone est encore tenue '
                      'avant de juger le chargeur.')
    elif not re.search(r'if\s*\(\s*deepluckyblock\.util\.ChunkKeeper\.held\(', prep):
        echecs.append('V18 : la verification de zone ne sort pas tot quand la zone '
                      'est encore tenue.')
    if prep.count('retenirZone(') < 3:
        echecs.append('V18 : retenirZone n est pas appele par les DEUX rattrapages '
                      '(repeinture + replantation) : trouve %d reference(s).'
                      % prep.count('retenirZone('))
    if 'ChunkKeeper.held(' not in prep:
        echecs.append('V18 : l habillage ne verifie pas que la zone est encore tenue '
                      'avant de juger le chargeur.')
    # e) un chunk deja demande qui n arrive pas a ete DECHARGE : le re-demander.
    #    Attendre passivement un chunk decharge ne le ramene jamais (voir les 12
    #     tours du run du 29/11 passes a attendre que quelque chose revienne).
    dm = corps(prep, 'private static int demanderChunksManquants') or ''
    if not dm:
        echecs.append('V18 : demanderChunksManquants est absent : au-dela du premier '
                      'tour, le rattrapage attend encore des chunks qu il a deja '
                      'demandes et qui ne reviendront pas.')
    else:
        if 'reRequest' not in dm:
            echecs.append('V18 : le rattrapage ne RE-DEMANDE pas les chunks qu il a '
                          'deja demandes : attendre un chunk decharge ne le ramene '
                          'jamais.')
        if 'DRESS_DEMANDES_PAR_TOUR' not in dm:
            echecs.append('V18 : les demandes de chunks ne sont pas bornees : elles '
                          'noyaderaient le chunk system (deja vu, gel de plusieurs '
                          'secondes).')
        if 'vus.add' not in dm:
            echecs.append('V18 : les demandes comptent des COLONNES au lieu de chunks : '
                          '256 colonnes consecutives partagent un chunk, le debit '
                          'reel serait 256 fois trop faible.')
    if 'demanderChunksManquants(' not in prep.replace(
            'private static int demanderChunksManquants(', ''):
        echecs.append('V18 : le tour de rattrapage de la repeinture n utilise pas '
                      'demanderChunksManquants.')

    # ---- V19 : la neige poudree n'est pas du sol ----
    # Consigne dev (run du 29/11, en jeu) : « lors du smooth tu n'inclus pas la
    # powdered snow ». PowderSnowBlock BLOQUE LE MOUVEMENT : la heightmap
    # (MOTION_BLOCKING_NO_LEAVES) s'arrete donc SUR elle, et le lissage prenait
    # son sommet pour le terrain. Elle est une COUVERTURE, pas un sol.
    if not re.search(r'descendreNeigePoudree\(\s*level\s*,\s*orig', prep):
        echecs.append('V19 : la heightmap du lissage n est pas redescendue sous la '
                      'neige poudree : elle bloque le mouvement, le lissage lisse '
                      'donc la croute au lieu du sol (consigne dev du 29/11).')
    nb = corps(prep, 'private static void descendreNeigePoudree') or ''
    if not nb:
        echecs.append('V19 : descendreNeigePoudree est absent.')
    else:
        if 'POWDER_SNOW' not in nb:
            echecs.append('V19 : la descente ne teste pas POWDER_SNOW.')
        if 'SafeSurface.state' not in nb:
            echecs.append('V19 : la descente lit un bloc sans passer par SafeSurface : '
                          'un chunk absent rendrait null et on conclurait sur du vide.')
    # la neige poudree doit etre une COUVERTURE traversable, comme la neige fine
    cov = corps(prep, 'private static boolean isSkippableCover') or ''
    if 'POWDER_SNOW' not in cov:
        echecs.append('V19 : isSkippableCover ignore la neige poudree. Elle bloque le '
                      'mouvement, donc `!blocksMotion()` ne la voit pas : l '
                      'echantillonneur de palette s arrete dessus sans conclure.')
    # ... et un DECOR de surface, pas du sol
    if not re.search(r'POWDER_SNOW[^\n]*VINE|VINE[^\n]*POWDER_SNOW',
                     corps(prep, 'private static boolean isSurfaceDecor') or ''):
        echecs.append('V19 : isSurfaceDecor ne classe pas la neige poudree avec la '
                      'neige : les passes qui cherchent le sol sous les couvertures '
                      'la prennent pour du terrain.')

    # ---- V20 : UNE PASSE D'EAU NE S'ACHETE QUE SI ELLE PEUT TROUVER QUELQUE CHOSE
    # Run du 29/11 : phase 3/3, trois scans a « 0 source(s) collectees », 1 850 ms,
    # et « PHASE INCOMPLETE » annoncee sur une nappe deja drainee. Cause : le rayon
    # de 300 gonfle l'emprise a 1 411 200 colonnes (min -292, max +300) alors que
    # le serveur ne charge que 25 chunks de rayon ; chaque colonne non chargee
    # forcait un re-scan complet depuis x0. Deux garde-fous sont exiges ici.
    # `corps()` renvoie None sur une CLASSE (il renvoie None des que le nom cherche
    # n'est pas suivi d'une accolade ouvrable ; ici il s'arretait au premier '}'
    # interieur). On mesure donc sur le fichier deja nettoye : `chunksOntAugmente`
    # n'apparait que dans la decision de rejouer.
    if 'chunksChargesEmprise()' not in prep:
        echecs.append('V20 : aucun comptage des chunks charges avant de rejouer une passe : '
                      'le re-scan est paye a l aveugle sur la meme emprise.')
    # La COMPARAISON, pas le nom : un premier jet testait la seule presence de
    # `chunksOntAugmente`, donc un `= true;` (mutant evident) passait au vert.
    if 'chargesMaintenant > chunksChargesPasse' not in prep:
        echecs.append('V20 : la decision de rejouer ne COMPARE pas les chunks charges a ceux '
                      'de la passe precedente. Une passe de plus sur une emprise inchangee '
                      'rend le meme resultat.')
    scan = corps(prep, 'private void seedColumn') or ''
    # La presence de `horsZone++` ne suffit pas : un `skippedPasse++` ajoute a cote
    # laissait le compte d'angles morts repartir. Le scan ne doit RIEN decider.
    if 'horsZone++' not in scan or 'skippedPasse' in scan:
        echecs.append('V20 : une colonne du scan non chargee compte encore comme angle mort. '
                      'Les anneaux jamais charges (rayon 300 contre 25 chunks simules) '
                      'commandent donc des passes infinies.')
    # Le TEXTE du bilan vit dans une chaine litterale, que `sans_commentaires` blanchit
    # aussi : cette regle-la doit lire la source brute. C'est le seul cas ou c'est
    # voulu -- on verifie un message destine au dev, pas une instruction.
    if 'hors de portee du chargement' not in prep_brut or 'horsZone' not in prep_brut:
        echecs.append('V20 : le bilan doit distinguer les cellules hors de portee du chargement '
                      'des vrais angles morts, sinon INCOMPLETE ne veut plus rien dire.')

    # ---- V21 : INCOMPLETE NE PARLE QUE DES CELLULES QUI PEUVENT ENCORE ARRIVER
    # Run du 1er/12 : « phase 3/3 INCOMPLETE : 410 cellule(s) hors chunk charge »,
    # alors que 410 des 863 812 cellules non lues etaient de l'anneau exterieur,
    # que le serveur ne chargera JAMAIS (rayon 300 contre 25 chunks simules).
    # Une phase ne doit plus promettre un travail impossible, ni noyer un vrai
    # angle mort dans 863 000 cellules hors d'atteinte.
    if 'chunkSeraCharge' not in prep:
        echecs.append('V21 : une passe d eau ne demande jamais si le chunk manquant '
                      'reviendra un jour. Elle traite donc un anneau jamais charge comme '
                      'un simple retard et crie INCOMPLETE dessus.')
    # Trois sites de saut (colonne du scan, cellule du BFS, voisin du BFS) : un
    # compteur incremente a un seul endroit laisse les deux autres en retard pur.
    if prep.count('horsAtteinte++') < 3:
        echecs.append('V21 : seules %d incrementation(s) du compteur hors d atteinte '
                      'pour 3 sites de saut : INCOMPLETE melange encore « reviendra » '
                      'et « ne reviendra jamais ».' % prep.count('horsAtteinte++'))
    # La GARDE, pas la declaration : un compteur incremente sans conditionner la
    # decision ne change rien au verdict.
    # Chaque site de saut doit trier, pas seulement « un » site : un premier jet
    # cherchait chunkSeraCharge n'importe ou, et un `if (true)` sur la cellule du
    # BFS passait au vert parce que le tri du VOISIN, lui, restait en place.
    sites = [
        (r'isLoadedAt\(level, x, z\)\)\s*\{.{0,900}?chunkSeraCharge\(level, x >> 4, z >> 4\)',
         'la cellule du BFS'),
        (r'isLoadedAt\(level, nx, nz\)\)\s*\{.{0,500}?chunkSeraCharge\(level, nx >> 4, nz >> 4\)',
         'le voisin du BFS'),
        (r'isLoadedAt\(level, x, z\)\)\s*\{.{0,900}?horsAtteinte\+\+', 'la colonne du scan'),
    ]
    for motif, quoi in sites:
        if not re.search(motif, prep, re.S):
            echecs.append('V21 : %s n est pas triee par chunkSeraCharge : un angle mort '
                          'impossible y compte encore comme un retard.' % quoi)
    if not re.search(r'if\s*\(resteADire\)', prep):
        echecs.append('V21 : le verdict INCOMPLETE a disparu -- on ne signale plus '
                      'un vrai angle mort.')
    if 'chunk SUIVI' not in prep_brut:
        echecs.append('V21 : INCOMPLETE doit dire qu il parle des cellules d un chunk SUIVI, '
                      'sinon il annonce un echec sur l anneau hors de portee.')
    if "hors d'atteinte" not in prep_brut:
        echecs.append('V21 : le bilan doit dire combien de cellules sont hors d atteinte '
                      'et qu elles ne comptent pas comme un echec.')

    if echecs:
        for e in echecs:
            print('!! ' + e)
        print('!! lakefinitioncheck : %d probleme(s)' % len(echecs))
        return 1
    print('lakefinitioncheck : OK (21 verrous)')
    return 0


if __name__ == '__main__':
    sys.exit(controler(sys.argv[1] if len(sys.argv) > 1 else '.'))
