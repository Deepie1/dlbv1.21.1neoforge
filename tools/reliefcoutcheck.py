#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VERROUS SUR LA FINITION ET SUR LE CANAL D'ALERTE.

Histoire. Le 26/11, la repeinture du sol a termine sur un reliquat de colonnes
jamais habillees, et le compte-rendu est passe par DebugLog.warn() -- eteint par
defaut : le correctif etait muet chez le dev, qui a vu le sol nu sans une ligne
de journal. Le 28/11, meme defaut par une autre porte : le rattrapage a conclu
« 6258 colonnes NON HABILLEES ... leur chunk n'est jamais arrive » apres douze
tours, alors que ces chunks etaient toujours en generation. Le compteur de tours
mesurait notre attente, pas le travail du monde.

Ce banc interdit le retour de chacun de ces points : le reliquat doit etre dit,
il doit nommer la VRAIE cause (chargeur encore actif / chargeur au repos), et le
rattrapage doit etre pilote par le progres du chargement tout en garantissant sa
terminaison.

Les huit verrous de « cout du diagnostic » qui vivaient ici ont ete retires avec
leur sujet : le calcul de relief theorique appartenait au scan de terrain, que le
dev a fait supprimer (« cette fonction ne devait servir qu'a toi »). Les garder
aurait fait d'un fichier absent une serie d'echecs sans objet.
"""
import io, os, re, sys

RACINE = os.path.dirname(os.path.abspath(__file__))
if os.path.basename(RACINE) == 'tools':
    RACINE = os.path.dirname(RACINE)

DEBUG = os.path.join(RACINE, 'src/main/java/deepluckyblock/util/DebugLog.java')
PREP  = os.path.join(RACINE, 'src/main/java/deepluckyblock/procedures/StructureTerrainPrep.java')

echecs = []


def lire(p):
    if not os.path.exists(p):
        echecs.append("fichier absent : %s" % p)
        return ""
    return io.open(p, encoding='utf-8').read()


def bloc(code, depuis):
    """Corps {...} de la declaration qui commence a `depuis` (appariement reel)."""
    i = code.find('{', depuis)
    if i < 0:
        return ""
    p = 0
    j = i
    e = None
    while j < len(code):
        c = code[j]
        if e is None:
            if code.startswith('//', j):
                j = code.find('\n', j)
                if j < 0:
                    break
                continue
            if code.startswith('/*', j):
                j = code.find('*/', j) + 2
                continue
            if c in '"\'':
                e = c
            elif c == '{':
                p += 1
            elif c == '}':
                p -= 1
                if p == 0:
                    return code[i:j + 1]
        elif c == '\\':
            j += 2
            continue
        elif c == e:
            e = None
        j += 1
    return ""


def corps(code, signature):
    m = re.search(signature, code)
    if not m:
        return None
    return bloc(code, m.start())


# ---------------------------------------------------------------- 9
def v9_canal_alerte_inextinguible(c):
    """alerte() doit exister et NE PAS dependre de ENABLED."""
    b = corps(c, r'public\s+static\s+void\s+alerte\s*\(')
    if b is None:
        return "DebugLog.alerte() absent."
    if 'ENABLED' in b or 'STRUCTURE' in b:
        return ("alerte() consulte ENABLED/STRUCTURE : elle s'eteindrait comme warn(), "
                "et un travail incomplet redeviendrait silencieux.")
    if not re.search(r'LOGGER\s*\.\s*(warn|error)\s*\(', b):
        return "alerte() n'ecrit rien dans le log."
    return None


# ---------------------------------------------------------------- 10
def v10_reliquats_en_alerte(c):
    """Les deux compte-rendus d'incomplétude doivent passer par alerte()."""
    manquants = []
    for motif, nom in ((r'NON HABILLEES', 'habillage'), (r'NON REPLANTES', 'replantation')):
        # T501 : on vise l'OCCURRENCE EN MESSAGE, pas la premiere chaine venue --
        # la documentation du correctif cite elle aussi l'alerte du 28/11, et une
        # regle qui mord sur un commentaire est un faux positif (lecon du VERROU 7
        # de devscancheck : lire le code, pas la prose).
        m = None
        for cand in re.finditer(motif, c):
            avant = c[max(0, cand.start() - 700):cand.start()]
            if 'DebugLog.alerte' in avant:
                m = cand
                break
        if not m:
            manquants.append("%s : compte-rendu absent ou passe par un canal "
                             "extinguible (warn/structure), il serait invisible "
                             "chez le dev" % nom)
            continue
        amont = c[max(0, m.start() - 1600):m.start()]
        if 'DebugLog.alerte' not in amont:
            manquants.append("%s : le reliquat passe par un canal extinguible "
                             "(warn/structure), il serait invisible chez le dev" % nom)
        # T501 : le rapport doit nommer la VRAIE cause. Le 28/11, la repeinture a
        # annonce « leur chunk n'est jamais arrive » alors que ChunkKeeper chargeait
        # encore : un rapport qui se trompe sur la cause envoie le prochain
        # diagnostic sur une fausse piste. Les deux cas doivent etre distingues.
        if 'ChunkKeeper.progressing' not in amont:
            manquants.append("%s : la cause de l'abandon n'est pas identifiee "
                             "(ChunkKeeper.progressing absent du compte-rendu) -- "
                             "« jamais arrive » et « date butoir » sont deux defauts "
                             "differents" % nom)
    return " | ".join(manquants) if manquants else None


# ---------------------------------------------------------------- 11
def v11_alerte_bornee(c):
    """alerte() ne doit pas etre appelee dans une boucle par colonne."""
    for m in re.finditer(r'DebugLog\.alerte\s*\(', c):
        amont = c[max(0, m.start() - 300):m.start()]
        # un for/while immediatement amont, sans fermeture, trahit un appel en boucle
        if re.search(r'\b(for|while)\s*\([^)]*\)\s*\{[^{}]*$', amont):
            lig = c[:m.start()].count('\n') + 1
            return ("alerte() appelee dans une boucle (ligne %d) : un canal "
                    "inextinguible dans une boucle est un spam garanti." % lig)
    return None


# ---------------------------------------------------------------- 12
def v12_rattrapage_pilote_par_progres(c):
    """L'habillage conserve un critere prudent de stagnation; la replantation, non."""
    manquants = []
    for suffixe, role in (('STAGNATION_MAX', 'critere de stagnation'),
                          ('GRACE_TOURS', 'tours de grace')):
        nom = 'DRESS_RETRY_' + suffixe
        m = re.search(r'static\s+final\s+int\s+' + nom + r'\s*=\s*([0-9_]+)\s*;', c)
        if not m:
            manquants.append("habillage : %s absent" % nom)
        elif int(m.group(1).replace('_', '')) < 1 or len(re.findall(nom + r'\b', c)) < 2:
            manquants.append("habillage : %s inoperant ou non utilise" % role)
    # Pour la replantation, seule la butee explicite est admise : le log a
    # montre un abandon a 13 tours alors que 551 arbres attendaient des chunks.
    if 'REPLANT_RETRY_STAGNATION_MAX' in c or 'REPLANT_RETRY_GRACE_TOURS' in c:
        manquants.append("replantation : abandon anticipe par stagnation encore present")
    return " | ".join(manquants) if manquants else None


# ---------------------------------------------------------------- 13
def v13_rattrapage_termine(c):
    """Les deux rattrapages ont une butee; la replantation attend son plafond entier."""
    m = re.search(r'DRESS_RETRY_TOURS\s*=\s*([0-9_]+)\s*;', c)
    if not m:
        return "DRESS_RETRY_TOURS introuvable"
    if int(m.group(1).replace('_', '')) > 200:
        return "DRESS_RETRY_TOURS trop grand : la terminaison n'est plus garantie."
    i = c.find('tours[0] < DRESS_RETRY_TOURS')
    if i < 0:
        return "la condition de poursuite du rattrapage d'habillage est introuvable"
    cond = c[i:i + 480]
    # T501 : le juge de la poursuite doit etre le CHARGEUR (ChunkKeeper.progressing),
    # borne par un silence maximal et une date butoir dure. Un compteur de tours ne
    # peut pas voir le travail du monde : c'est ce qui a fait abandonner 6258
    # colonnes du sud le 28/11 pendant que leurs chunks arrivaient encore.
    for nom in ('DRESS_RETRY_STAGNATION_MAX', 'DRESS_RETRY_HARD_DEADLINE_MS'):
        if nom not in cond:
            return "la poursuite du rattrapage d'habillage ne consulte pas %s" % nom
    j = c.find('tourRattrapage < REPLANT_RETRY_TOURS')
    if j < 0:
        return "la condition de poursuite de la replantation est introuvable"
    r = re.search(r'REPLANT_RETRY_TOURS\s*=\s*([0-9_]+)\s*;', c)
    if not r or int(r.group(1).replace('_', '')) > 100:
        return "la replantation doit avoir un plafond raisonnable et explicite"
    if 'REPLANT_RETRY_STAGNATION_MAX' in c[j:j + 320]:
        return "la replantation s'arrete encore avant son plafond sur stagnation"
    # T501 : la replantation consulte elle aussi le chargeur, et sa date butoir.
    reprise = c[max(0, j - 240):j + 480]
    for nom in ('DRESS_RETRY_STAGNATION_MAX', 'DRESS_RETRY_HARD_DEADLINE_MS'):
        if nom not in reprise:
            return "la poursuite de la replantation ne consulte pas %s" % nom
    return None


# ---------------------------------------------------------------- 14
def v14_reprises_chunks_dedup(c):
    """Les colonnes manquantes se re-demandent sans marteler le meme chunk."""
    delay = re.search(r'MISS_RETRY_TICKS\s*=\s*([0-9_]+)\s*;', c)
    retries = re.search(r'MAX_MISS_RETRIES\s*=\s*([0-9_]+)\s*;', c)
    if not delay or int(delay.group(1).replace('_', '')) < 20:
        return "reprises des colonnes trop rapprochées sous charge"
    if not retries or int(retries.group(1).replace('_', '')) < 90:
        return "fenetre de rattrapage des colonnes trop courte"
    start = c.find('private static void reregisterMissedColumnChunks(')
    end = c.find('\n    }', start)
    body = c[start:end]
    if 'seenChunks' not in body or '!seenChunks.add(key)' not in body:
        return "les demandes de chunks ne sont pas dedoublonnees"
    return None


VERROUS = [
    ("9  canal d'alerte inextinguible",        DEBUG, v9_canal_alerte_inextinguible),
    ("10 reliquats dits a voix haute",         PREP,  v10_reliquats_en_alerte),
    ("11 alerte jamais en boucle",             PREP,  v11_alerte_bornee),
    ("12 rattrapage pilote par le progres",    PREP,  v12_rattrapage_pilote_par_progres),
    ("13 rattrapage qui termine",              PREP,  v13_rattrapage_termine),
    ("14 rattrapage chunks dedoublonne",        PREP,  v14_reprises_chunks_dedup),
]


def main():
    caches = {}
    for nom, chemin, fn in VERROUS:
        if chemin not in caches:
            caches[chemin] = lire(chemin)
        try:
            pb = fn(caches[chemin])
        except Exception as ex:
            pb = "verrou casse : %r" % (ex,)
        if pb:
            echecs.append("%s -> %s" % (nom, pb))
            print("  ECHEC  %s" % nom)
            print("         %s" % pb)
        else:
            print("  ok     %s" % nom)

    print()
    if echecs:
        print("reliefcoutcheck : %d ECHEC(S) sur %d verrous" % (len(echecs), len(VERROUS)))
        sys.exit(1)
    print("reliefcoutcheck : %d/%d verrous OK" % (len(VERROUS), len(VERROUS)))


if __name__ == '__main__':
    main()
