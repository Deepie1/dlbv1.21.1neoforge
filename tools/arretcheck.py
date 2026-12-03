#!/usr/bin/env python3
"""arretcheck -- la fermeture du monde doit etre mesurable, pas devinee.

Le 1er/12, la croix de fermeture a pris un temps fou. Le journal s'arrete sur
« Saving worlds » sans jamais dire « All chunks are saved » : la sauvegarde de
fin n'a pas termine. Impossible de savoir si c'est le mod sans publier, AU
MOMENT DE LA CROIX, ce que le mod tient encore.

Ce banc verrouille la sonde de fermeture (T523) :
  - elle ecoute ServerStoppingEvent (avant la sauvegarde, pas apres) ;
  - elle publie les chunks epingles et les chargements en vol ;
  - elle chronometre sa propre duree (une sonde lente serait le probleme) ;
  - elle ne peut pas lever d'exception (une sonde ne casse pas une fermeture) ;
  - les accesseurs existent vraiment dans ChunkKeeper (pas d'API inventee).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RACINE = Path("src/main/java/deepluckyblock")
MOD = RACINE / "DeepLuckyBlockMod.java"
KEEPER = RACINE / "util/ChunkKeeper.java"
DEBUGLOG = RACINE / "util/DebugLog.java"


def sans_commentaires(src: str) -> str:
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    return src


def main() -> int:
    echecs: list[str] = []
    mod = sans_commentaires(MOD.read_text(encoding="utf-8"))
    keeper = sans_commentaires(KEEPER.read_text(encoding="utf-8"))
    if not DEBUGLOG.is_file():
        print("!! DebugLog.java introuvable : %s" % DEBUGLOG)
        return 1
    debuglog = sans_commentaires(DEBUGLOG.read_text(encoding="utf-8"))

    # 1) La sonde ecoute le bon moment : ServerStoppingEvent, avant la sauvegarde.
    if "ServerStoppingEvent" not in mod:
        echecs.append(
            "aucune sonde sur ServerStoppingEvent : on ne mesure pas l'etat du mod "
            "au moment ou la sauvegarde de fin commence")
    if "onServerStopping" not in mod:
        echecs.append("le gestionnaire onServerStopping est absent")

    # 2) Elle doit publier les deux suspects mesures.
    for motif, quoi in [
        (r"pinnedCount\(", "les chunks epingles par le mod"),
        (r"inFlightCount\(", "les chargements de chunks encore en vol"),
    ]:
        if not re.search(motif, mod):
            echecs.append(f"la sonde de fermeture ne publie pas {quoi}")

    # 3) Elle chronometre sa propre duree : une sonde lente serait le probleme.
    if "sonde terminee en" not in mod:
        echecs.append("la sonde de fermeture ne chronometre pas sa propre duree")

    # 4) Une sonde ne casse pas une fermeture.
    m = re.search(r"onServerStopping\s*\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m:
        echecs.append("corps de onServerStopping introuvable : le banc ne peut rien prouver")
    elif "catch (Throwable" not in m.group(1):
        echecs.append("onServerStopping peut lever : une sonde doit etre inoffensive")

    # 5) La fenetre vanilla doit etre bornee : entre l'arret demande et l'arret
    # effectif, il n'y a que l'ecriture des chunks. Sans ce chiffre on ne peut pas
    # distinguer « le mod retient » de « il y a trop de chunks a ecrire ».
    # Le depart doit etre POSE dans la sonde, pas seulement declare.
    if not re.search(r"arretDebutNs\s*=\s*t0", mod):
        echecs.append("le debut de la fermeture n'est pas enregistre : la duree vanilla"
                      " ne peut pas etre calculee")
    # Et la fin doit etre calculee a partir de ce depart, pas d'une valeur en l'air.
    if not re.search(r"System\.nanoTime\(\)\s*-\s*arretDebutNs", mod):
        echecs.append("la duree de la sauvegarde vanilla n'est pas calculee depuis le depart")
    if "sauvegarde vanilla terminee" not in mod:
        echecs.append("la duree de la sauvegarde vanilla n'est pas publiee")

    # 6) T524 : une pause ne doit JAMAIS entrer dans le pire tick.
    # Mesure du 1er/12 : « pire tick execute 370879 ms » a 05:05:48 alors que le jeu
    # etait en pause depuis 04:59:37 et que vanilla n'avait rien signale.
    # La barriere doit etre POSEE dans la branche de pause, pas seulement declaree.
    if not re.search(r"tickApresPause\s*=\s*true", mod):
        echecs.append(
            "aucune barriere de pause posee : la duree du menu ouvert atterrit dans "
            "« pire tick » (370879 ms mesures le 1er/12)")
    # ... et consommee par le chronometre, sinon elle ne sert a rien.
    if not re.search(r"tickApresPause\)\s*\{", mod):
        echecs.append(
            "le chronometre de tick n'utilise pas la barriere de pause : le premier "
            "tick apres le menu compterait toute la duree du menu")

    # T525 : le parallelisme elargi doit etre audite a l'arret.
    # Le mod elargit Util.backgroundExecutor a CPUS pendant un chantier. S'il ne le
    # rend pas, la sauvegarde de fin tourne sur un executeur encore elargi, et c'est
    # un candidat serieux pour un blocage de fermeture qui dure des minutes.
    # ATTENTION : la chaine « parallelisme du chargeur » apparait deux fois depuis
    # T526 (sonde d'arret ET audit de sortie). Une regle sur le seul libelle ne
    # prouvait donc plus rien -- constate par mutation (M10 passait). On exige la
    # forme exacte du rapport d'arret.
    if not re.search(r'append\(", parallelisme du chargeur "\)', mod):
        echecs.append(
            "l'arret n'audite pas le parallelisme du chargeur : impossible de savoir "
            "si la sauvegarde de fin tourne sur un executeur elargi par le mod")
    for nom in ("parallelismeActuel", "parallelismeRendu"):
        if not re.search(rf"public static \w+ {nom}\(", keeper):
            echecs.append(f"ChunkKeeper n'expose pas {nom}()")

    # T526 : une JVM ne sort pas tant qu'un fil NON-daemon vit. L'audit de sortie
    # doit exister, ne retenir personne lui-meme, et etre lance APRES l'arret du
    # serveur -- pas avant, sinon il photographie un etat qui n'est pas le bon.
    if "auditerSortieProcessus" not in mod:
        echecs.append(
            "aucun audit de sortie : on ne sait pas si un fil non-daemon retient la JVM "
            "apres « All dimensions are saved »")
    # T530 : l'audit est decoupe (auditerSortieProcessus -> photographierFils,
    # sommetPile, comparerFils). Une regle qui ne lirait qu'un corps ne verrait
    # plus rien : on assemble le texte des quatre fonctions.
    m_audit = re.search(r"private static void auditerSortieProcessus\(\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    m_photo = re.search(r"photographierFils\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    m_comp = re.search(r"comparerFils\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m_audit:
        echecs.append("le corps de auditerSortieProcessus est introuvable")
    if not m_photo:
        echecs.append("aucune fonction de photographie des fils : l'audit a disparu")
    # T538 : les photos vivent desormais dans photoDeSortieDue, appelee par un
    # tick client. On la localise une seule fois, ici, pour tous les verrous.
    m_pds = re.search(r"public static void photoDeSortieDue\(\)\s*\{(.*?)\n\t\}",
                      mod, flags=re.S)
    corps = "".join(g.group(1) for g in (m_audit, m_photo, m_comp) if g)
    if m_audit and "isDaemon()" not in corps:
        echecs.append("l'audit de sortie ne distingue pas les fils daemon des non-daemon")
    # T538 : l'audit ne fait plus que poser une echeance ; c'est la fonction de
    # photo qui touche aux piles de fils, donc qui doit etre inoffensive.
    if m_pds and "catch (Throwable" not in m_pds.group(1):
        echecs.append("l'audit de sortie peut lever : il doit etre inoffensif")
    # T527 : NOMMER TOUS LES VIVANTS NE PROUVE RIEN. Un jeu qui demarre
    # normalement a deja un « Render thread » non-daemon et des IO-Worker.
    # L'audit doit separer ceux qui sont EN ATTENTE (etat de blocage, avec
    # leur pile) de ceux qui travaillent.
    if "getAllStackTraces" not in corps:
        echecs.append("l'audit de sortie n'a aucune pile : il nomme sans preuve")
    if ".getState()" not in corps:
        echecs.append("l'audit de sortie ne lit jamais getState()")
    if "bloques" not in corps:
        echecs.append("l'audit de sortie ne separe pas les fils bloques des fils vivants")
    # T529 : UN OUVRIER AU REPOS N'EST PAS UN COUPABLE.
    # Le run du 1er/12 a rendu cinq IO-Worker en TIMED_WAITING, tous au meme
    # point (Unsafe.park) : un pool qui attend des taches. Les compter comme
    # des blocages, c'etait accuser l'innocent et ne jamais regarder le
    # « Render thread », le seul qui travaillait.
    m529 = None
    tri = None
    for cand in re.finditer(r"if \(([^)]*)\)\s*\{", corps):
        if "Thread.State.BLOCKED" in cand.group(1):
            tri = cand.group(1); break
    if tri is None:
        echecs.append(
            "l'audit ne classe pas les fils par ce qui retient vraiment la sortie "
            "(BLOCKED = verrou tenu, WAITING = attente sans limite, NEW = jamais demarre)")
    else:
        for requis in ("Thread.State.BLOCKED", "Thread.State.WAITING", "Thread.State.NEW"):
            if requis not in tri:
                echecs.append("l'audit ne compte pas %s comme un retien de sortie" % requis)
        if "TIMED_WAITING" in tri:
            echecs.append(
                "l'audit compte encore TIMED_WAITING comme un blocage : un ouvrier de "
                "pool au repos passe sa vie la, et ce n'est pas un coupable")
    if m529 is None:
        m529 = tri
    # La CONDITION qui produit la liste, pas la simple presence du mot : un premier
    # jet testait « Thread.State.RUNNABLE est quelque part », donc un mutant sur le
    # tri des attentes passait au vert (constate : M17).
    if not re.search(r"else if \(st == Thread\.State\.RUNNABLE\)\s*\{", corps):
        echecs.append(
            "l'audit ne classe pas les fils AU TRAVAIL par leur etat reel : sans ca, "
            "on ne distingue pas un fil qui retient la JVM d'un fil qui tourne encore")
    if not re.search(r"auRepos\.add\(\s*t\.getName\(\)\s*\)", corps):
        echecs.append("l'audit ne NOMME pas les fils innocents (au repos)")
    # T540 : CE VERROU DISAIT L'INVERSE, ET LA MESURE L'A REFUTE.
    # Il exigeait l'armement dans onServerStopped, « apres l'arret ». Le run 13
    # a montre le prix : onServerStopped n'arrive qu'apres l'ecriture des
    # chunks, donc la premiere photo est tombee 31 s apres la croix au lieu de
    # 3 s, et les 28,4 s de sauvegarde sont restees non mesurees.
    m3 = re.search(r"onServerStopping\s*\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m3 or "auditerSortieProcessus()" not in m3.group(1):
        echecs.append(
            "l'audit de sortie n'est pas arme des le debut de la fermeture : sa "
            "premiere photo tomberait apres la sauvegarde (mesure : 31 s au run 13)")

    # ---- T530 : UNE PHOTO NE TRANCHE PAS ENTRE « IL TRAVAILLE » ET « IL TOURNE A VIDE »
    # Run du 1er/12 : le Render thread est RUNNABLE et absent des attentes, 13 s
    # apres « Stopping! ». Une photo unique ne peut pas dire s'il avance. Deux
    # photos a 20 s d'ecart, si. Il faut donc les deux, la pile complete, et une
    # comparaison qui NOMME les fils figes.
    # T538 : les photos ne vivent plus dans auditerSortieProcessus mais dans
    # photoDeSortieDue, appelee par un tick. L'intention du verrou ne change pas :
    # plusieurs photos, et une comparaison qui NOMME les fils figes.
    if not m_pds:
        echecs.append("T530 : photoDeSortieDue introuvable : plus aucune photo des fils")
    else:
        a = m_pds.group(1)
        if a.count("photographierFils(") < 1:
            echecs.append(
                "T530 : une seule photo des fils. Un fil RUNNABLE peut avancer ou "
                "tourner en rond ; sans seconde photo, on ne peut pas le dire")
        if "comparerFils(" not in a:
            echecs.append("T530 : les deux photos ne sont jamais comparees")
        elif "comparaison 5 s -> 20 s" not in a:
            echecs.append(
                "T542 : la comparaison n'est pas publiee -- sans elle, on ne peut pas "
                "dire qu'un fil a CHANGE d'etat entre les deux photos (cas du run 14)")
        # La CONDITION, pas seulement l'appel : un mutant qui remplace
        # « premierePhoto != null » par « false » laisse comparerFils( en place
        # dans une branche morte. Constat : M51 survivait avec la version faible.
        elif not re.search(r"\} else if \(premierePhoto != null\) \{", a):
            echecs.append(
                "T530 : la comparaison n'est pas branchee sur la premiere photo -- si "
                "la reference manque, le code doit le dire, pas sauter en silence")
    # ---- T534 : CHAQUE PHOTO ARRIVE, MEME SI L'AUTRE ECHOUE
    # Run du 2/12 05:59 : la photo de 5 s est publiee, puis plus rien -- ni
    # comparaison, ni ligne d'echec. Un audit qui se tait ne se distingue pas
    # d'un audit qui n'a rien vu, et c'est ce qu'on reproche au mod depuis le
    # debut. Chaque tour doit avoir son propre essai, et la fin doit se dire.
    if m_pds:
        a2 = m_pds.group(1)
        if a2.count("catch (Throwable") < 2:
            echecs.append(
                "T534 : un seul essai pour les deux photos -- si la photo de 20 s "
                "echoue, le journal reste muet et on ne peut pas le distinguer "
                "d'un audit qui n'a rien vu")
        if "audit termine" not in a2:
            echecs.append(
                "T534 : l'audit ne dit jamais qu'il est alle au bout -- une fin "
                "silencieuse est exactement ce qu'on cherche a eliminer")
        if "photo de sortie impossible" not in a2:
            echecs.append(
                "T534 : une photo qui echoue ne se signale pas : on confondrait "
                "« le journal s'est arrete » avec « la mesure a leve »")
    # ---- T535 : LA MESURE DOIT SURVIVRE AU JOURNAL
    # Deux runs de suite, la ligne decisive n'est jamais arrivee : soit l'audit
    # s'est tu, soit latest.log s'est arrete avant lui. Une mesure qui ne peut pas
    # distinguer « rien vu » de « rien ecrit » ne vaut rien.
    if not re.search(r"public static void traceFichier\(Object", debuglog):
        echecs.append(
            "T535 : DebugLog n'a pas de sortie fichier independante du journal du jeu : "
            "si le logger se ferme, la mesure disparait avec lui")
    else:
        m_tf = re.search(r"public static void traceFichier\(Object msg\)\s*\{(.*?)\n    \}", debuglog, flags=re.S)
        corps_tf = m_tf.group(1) if m_tf else ""
        if "ENABLED" in corps_tf:
            echecs.append(
                "T535 : la sortie fichier depend encore de ENABLED -- c'est le defaut "
                "de DebugLog.out, qui a deja avale deux lignes de mesure")
        if "catch (Throwable" not in corps_tf:
            echecs.append("T535 : la sortie fichier peut lever : elle doit etre inoffensive")
    # T538 : les ecritures fichier ont migre vers photoDeSortieDue ; l'audit ne
    # garde que la ligne de demarrage. On exige donc le debut ICI et les photos LA.
    # T541 : l'ecriture ne se fait plus directement -- elle passe par la memoire,
    # qui n'est videe que sur fermeture anormale. C'est ce chemin qu'on exige.
    if m_pds and "memoireSonde(" not in m_pds.group(1):
        echecs.append(
            "T535 : les photos de sortie ne passent pas par la sonde -- elles "
            "disparaiteraient avec le journal du jeu, au moment ou il se tait")
    if m_audit:
        a3 = m_audit.group(1)
        if "memoireSonde(" not in a3:
            echecs.append(
                "T535 : l'audit de sortie ne passe pas par la sonde : sa mesure "
                "depend entierement du logger du jeu")
        elif a3.count("memoireSonde(") < 1:
            echecs.append(
                "T535 : l'audit n'ecrit pas sa ligne de demarrage dans le fichier")
        if "audit de sortie : debut" not in a3:
            echecs.append(
                "T535 : le fichier ne dit pas quand l'audit demarre : un fichier absent "
                "et un audit muet resteraient confondus")
    # ---- T536 : MESURER LA FENETRE QUI ETAIT MUETTE
    # Run du 2/12 15:36 : derniere ligne du journal « Saving worlds », puis plus
    # rien du tout. Vanilla n'imprime rien entre « Saving worlds » et « All
    # dimensions are saved » (verifie sur les runs 1 a 9 : 17 a 35 s de silence).
    # L'audit d'arret, lui, ne demarrait qu'a ServerStoppedEvent, donc APRES.
    # La seule fenetre ou le jeu se bloque etait la seule qu'on ne regardait pas.
    if "demarrerVeilleSauvegarde()" not in mod:
        echecs.append(
            "T536 : aucune veille pendant la sauvegarde de fin : la seule fenetre ou "
            "le jeu se bloque (entre « Saving worlds » et « All dimensions are "
            "saved ») reste non mesuree")
    else:
        m_stop = re.search(r"public void onServerStopping\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
        if not m_stop:
            echecs.append("T536 : onServerStopping illisible")
        elif "demarrerVeilleSauvegarde()" not in m_stop.group(1):
            echecs.append(
                "T536 : la veille n'est pas lancee au debut de la fermeture -- "
                "lancee plus tard, elle ne couvre pas la sauvegarde")
        m_veille = re.search(r"private static void demarrerVeilleSauvegarde\(\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
        if not m_veille:
            echecs.append("T536 : demarrerVeilleSauvegarde est appelee mais absente")
        else:
            v = m_veille.group(1)
            if "setDaemon(true)" not in v:
                echecs.append(
                    "T536 : la veille n'est pas un fil daemon -- un fil ajoute pour "
                    "mesurer retiendrait lui-meme la JVM, ce qui aggraverait le defaut")
            # T537 : l'ecriture est passee dans journaliserVeille. Compter les
            # traceFichier DANS la veille ne mesure donc plus la bonne chose : on
            # exige que la veille appelle le journal de fichier ET que ce
            # journal ecrive vraiment dans dlb_arret.txt.
            if "journaliserVeille(" not in v:
                echecs.append(
                    "T536 : la veille n'ecrit pas dans le fichier : elle disparaitrait "
                    "avec le journal du jeu, exactement au moment ou il se tait")
            # Chaque verrou ci-dessous vise l'EXPRESSION EXACTE que le defaut
            # produirait. Un verrou qui se contente d'un mot present ailleurs dans
            # la methode laisse passer le mutant : c'est la lecon M32 (un banc peut
            # valider un mutant quand il cherche une chaine plus faible que celle
            # que le mutant change).
            if "etatFilServeur()" not in v:
                echecs.append(
                    "T536 : la veille ne nomme pas la cause : chaque releve doit dire "
                    "ou en est le fil serveur, sinon on ne sait que « c'est lent »")
            if "s <= 600" not in v:
                echecs.append(
                    "T536 : la veille n'est pas bornee par un compteur de secondes "
                    "(attendu : s <= 600) : une veille sans fin ecrit sans limite")
            if "Thread.currentThread().interrupt()" not in v:
                echecs.append(
                    "T536 : la veille avale son interruption au lieu de la repropager : "
                    "le fil survivrait a l'arret qu'on lui demande")
            # T537 : une alerte UNIQUE ne tranche pas. Mesure des runs 7, 8 et 9 :
            # il s'ecoule 27 s, 21,6 s et 31 s entre « Saving worlds » et la
            # premiere ecriture de dimension. Cette attente est NORMALE ; ce qui
            # distingue une attente normale d'un blocage, c'est une SUITE de
            # releves, pas un seul. Le banc exige donc une photo par seconde.
            if not re.search(r"Thread\.sleep\(1_000L\)", v):
                echecs.append(
                    "T537 : la veille ne releve pas chaque seconde -- un releve unique "
                    "ne distingue pas une attente normale (21 a 31 s mesurees) d'un "
                    "blocage definitif")
            if "s <= 30" not in v:
                echecs.append(
                    "T537 : la veille ne releve pas TOUTE la fenetre normale (30 "
                    "premieres secondes) : les mesures 7/8/9 montrent qu'elle dure "
                    "jusqu'a 31 s, donc un releve s'arretant avant ne verrait rien")
            if "t+" not in v or '" s : "' not in v:
                echecs.append(
                    "T537 : les releves ne sont pas horodates (attendu : \"t+\" + s) : sans "
                    "le numero de seconde, un arret du fichier ne dit pas QUAND")
            if "journaliserVeille" not in v:
                echecs.append(
                    "T537 : chaque ecriture de veille n'a pas son propre garde-fou : "
                    "une exception d'ecriture tuerait la veille en silence")
            m_sommet = re.search(
                r"private static String sommetFilServeur\(\)\s*\{(.*?)\n\t\}",
                mod, flags=re.S)
            if not m_sommet:
                echecs.append("T536 : sommetFilServeur est appelee mais absente")
            elif not re.search(r"Math\.min\(5, pile\.length\)", m_sommet.group(1)):
                echecs.append(
                    "T536 : le sommet de pile ne publie pas ses frames (attendu : "
                    "Math.min(5, pile.length)) : une pile vide ne nomme rien")
            # Le point de T535 : la veille ne peut PAS dependre du logger du jeu.
            # Si l'alerte passait par LOGGER_SONDE, elle disparaitrait exactement
            # dans le scenario qu'on mesure (journal ferme). Le mutant qui
            # remplace traceFichier par LOGGER_SONDE doit tomber ici.
            m_jv = re.search(r"private static void journaliserVeille\(String msg\)\s*\{"
                             r"(.*?)\n\t\}", mod, flags=re.S)
            if not m_jv:
                echecs.append("T537 : journaliserVeille est appelee mais absente")
            elif "memoireSonde(" not in m_jv.group(1):
                echecs.append(
                    "T537 : journaliserVeille ne passe pas par la sonde : la veille "
                    "dependrait du logger du jeu, celui-la meme dont on soupconne "
                    "qu'il ne repond plus")
            elif "catch (Throwable" not in m_jv.group(1):
                echecs.append(
                    "T537 : journaliserVeille peut lever : une ecriture ratee tuerait "
                    "la veille au lieu d'etre absorbee")
            if "LOGGER_SONDE" in v:
                echecs.append(
                    "T536 : la veille utilise le logger du jeu : sa mesure depend de "
                    "l'objet dont on soupconne qu'il ne repond plus")
            # Une concatenation peut etre coupee sur plusieurs lignes : on
            # aplatit le corps de la methode avant de chercher la duree plutot
            # que d'imposer une mise en forme (premier essai : regex trop
            # stricte, le verrou a refuse du code correct).
            plat = re.sub(r"\s+", " ", v)
            m_term = re.search(
                r'"veille sauvegarde : sauvegarde terminee apres "\s*\+\s*\(\s*'
                r'\(System\.nanoTime\(\) - debut\) / 1_000_000L\s*\)\s*\+\s*" ms"',
                plat)
            if not m_term:
                echecs.append(
                    "T536 : la veille ne publie pas une duree CHIFFREE en ms (attendu : "
                    "\"sauvegarde terminee apres \" + ((System.nanoTime() - debut) / "
                    "1_000_000L) + \" ms\") : une ligne sans chiffre ne distingue pas "
                    "3 s de 3 minutes")
        if "sauvegardeFinie = true" not in mod:
            echecs.append(
                "T536 : rien n'arrete la veille quand la sauvegarde se termine -- "
                "elle continuerait d'ecrire apres coup et brouillerait la lecture")
        m_stopped = re.search(r"public void onServerStopped\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
        if not m_stopped or "sauvegardeFinie = true" not in m_stopped.group(1):
            echecs.append(
                "T536 : la fin de sauvegarde n'est pas signalee dans onServerStopped, "
                "qui est le seul evenement posterieur a l'ecriture des chunks")
    if not re.search(r"private static String sommetFilServeur\(\)", mod):
        echecs.append("T536 : sommetFilServeur est appelee mais absente")
    # ---- T538/T539 : L'AUDIT DOIT VIVRE DANS UN FIL NOMME, BORNE, NON-DAEMON
    # Trois tentatives, deux refutations mesurees :
    #   - pool commun : releases de 15 s jamais emises (runs 9, 11) ;
    #   - tick client : la classe EST abonnee en jeu (log du run 12), mais aucun
    #     ClientTickEvent n'est emis pendant Minecraft.stop, qui appelle runTick
    #     directement ;
    #   - fil nomme non-daemon : le pool commun a encore publie a +5 s apres la
    #     croix (runs 9 et 11), donc cinq secondes de vie sont garanties.
    # Il doit etre BORNE : un fil non-daemon sans fin retiendrait la JVM, ce
    # serait remplacer un defaut par un autre.
    if "CompletableFuture.runAsync" in mod:
        echecs.append(
            "T538 : l'audit de sortie tourne encore dans un pool : ses releases n'ont "
            "pas lieu quand le jeu se ferme (mesure des runs 9 et 11)")
    if "ClientTickEvent" in mod.split("CLASSE_PHOTO")[0] and "PhotoDeSortieClient" in mod:
        echecs.append(
            "T539 : l'audit depend encore de ClientTickEvent -- aucun tick client n'est "
            "emis pendant Minecraft.stop (log du run 12), donc rien ne serait publie")
    m_audit2 = re.search(r"private static void auditerSortieProcessus\(\)\s*\{(.*?)\n\t\}",
                         mod, flags=re.S)
    a4 = m_audit2.group(1) if m_audit2 else ""
    if not a4:
        echecs.append("T539 : auditerSortieProcessus introuvable")
    else:
        # Un bloc de code (lambda ou boucle) suffit : ce qui compte est qu'un fil
        # soit cree et demarre, pas la mise en forme.
        if "new Thread(" not in a4:
            echecs.append(
                "T539 : l'audit ne cree aucun fil a lui -- pool et tick sont tous deux "
                "refutes par la mesure")
        if not re.search(r'"DLB-PHOTO-SORTIE"', a4):
            echecs.append(
                "T539 : le fil de l'audit n'est pas nomme : dans une photo de piles, un "
                "fil anonyme ne se reconnait pas")
        # T542 : DAEMON, ET C'EST LA MESURE QUI L'A IMPOSE.
        # Le run 14 a montre que ce fil, non-daemon, survivait 20 s en retardant
        # la sortie de la JVM -- et qu'il capturait au passage un « Server thread
        # [WAITING] » qui n'etait pas bloque mais en attente d'ecriture. Un fil
        # ajoute pour mesurer ne doit jamais retenir la JVM qu'il mesure.
        if re.search(r"t\.setDaemon\(false\)", a4):
            echecs.append(
                "T542 : le fil de l'audit est non-daemon : il retient lui-meme la JVM "
                "qu'il est cense mesurer (mesure du run 14)")
        if not re.search(r"t\.setDaemon\(true\)", a4):
            echecs.append("T542 : le fil de l'audit n'est pas declare daemon")
        if not re.search(r"s <= 25", a4):
            echecs.append(
                "T542 : le fil de l'audit n'est pas borne a 25 s -- il doit couvrir la "
                "photo de 20 s sans durer plus que necessaire")
        if "Thread.sleep(1_000L)" not in a4:
            echecs.append("T539 : le fil de l'audit ne compte pas les secondes")
        if "s == 3" not in a4 or "s == 20" not in a4:
            echecs.append(
                "T539 : les deux photos ne sont pas placees a 3 s et 20 s -- 3 s tient "
                "dans les 5 s de vie mesurees, 20 s borne le fil")
    if not re.search(r"public static void photoDeSortieDue\(\)", mod):
        echecs.append(
            "T539 : aucune fonction de photo appelable : la mesure serait vide")
    if not m_pds:
        echecs.append("T530 : photoDeSortieDue introuvable : plus aucune photo des fils")
    else:
        a = m_pds.group(1)
        if a.count("photographierFils(") < 1:
            echecs.append("T530 : la photo ne prend pas les fils")
        if "comparerFils(" not in a:
            echecs.append("T530 : les deux photos ne sont jamais comparees")
        elif "comparaison 5 s -> 20 s" not in a:
            echecs.append(
                "T542 : la comparaison n'est pas publiee -- sans elle, on ne peut pas "
                "dire qu'un fil a CHANGE d'etat entre les deux photos (cas du run 14)")
        elif not re.search(r"\} else if \(premierePhoto != null\) \{", a):
            echecs.append(
                "T530 : la comparaison n'est pas branchee sur la premiere photo -- si "
                "la reference manque, le code doit le dire, pas sauter en silence")
    if not re.search(r"auditesRestants = 2\s*;", a4):
        echecs.append("T539 : le nombre de photos n'est pas fixe au demarrage de l'audit")
    # ---- T541 : AUCUN FICHIER POUR UN JOUEUR QUI FERME NORMALEMENT
    # Le developpeur l'a signale : depuis T535 le jeu ecrivait dlb_arret.txt a
    # CHAQUE fermeture, y compris normale. Le fichier doit devenir un dossier de
    # diagnostic, pas un dechet laisse chez le joueur.
    m_tf = re.search(r"public static void traceFichier\(Object msg\)\s*\{(.*?)\n    \}",
                     debuglog, flags=re.S)
    if not m_tf:
        echecs.append("T541 : traceFichier introuvable")
    else:
        tf = m_tf.group(1)
        if "ARROSAGE_AUTORISE" not in tf:
            echecs.append(
                "T541 : traceFichier ecrit sans condition -- un joueur qui ferme "
                "normalement se retrouve avec un fichier de diagnostic dans son dossier")
        elif tf.index("ARROSAGE_AUTORISE") > tf.index("Files.write"):
            echecs.append(
                "T541 : le drapeau est teste APRES l'ecriture : il ne sert a rien")
    if not re.search(r"private static volatile boolean ARROSAGE_AUTORISE\s*;", debuglog):
        echecs.append(
            "T541 : le drapeau n'est pas declare a FAUX au demarrage -- le fichier "
            "s'ecrirait des la premiere fermeture")
    if "memoireSonde(" not in mod:
        echecs.append(
            "T541 : la sonde n'accumule rien en memoire : elle ne pourrait ecrire le "
            "diagnostic qu'en direct, donc a chaque fermeture")
    else:
        m_mem = re.search(r"private static void memoireSonde\(Object msg\)\s*\{(.*?)\n\t\}",
                          mod, flags=re.S)
        mem = m_mem.group(1) if m_mem else ""
        if "MEMOIRE_SONDE.add" not in mem:
            echecs.append("T541 : memoireSonde n'accumule pas la ligne")
        if "SEUIL_ECRITURE_MS" not in mem:
            echecs.append(
                "T541 : memoireSonde n'evalue aucun seuil : elle ecrirait tout, tout de "
                "suite, ce qui est exactement le defaut signale")
        if "ecrireMemoireSonde()" not in mem:
            echecs.append("T541 : memoireSonde ne declenche jamais l'ecriture")
    m_ecr = re.search(r"private static void ecrireMemoireSonde\(\)\s*\{(.*?)\n\t\}",
                      mod, flags=re.S)
    if not m_ecr:
        echecs.append("T541 : ecrireMemoireSonde est appelee mais absente")
    else:
        ecr = m_ecr.group(1)
        if "autoriserFichier()" not in ecr:
            echecs.append(
                "T541 : ecrireMemoireSonde n'ouvre pas le drapeau : ses ecritures "
                "seraient refusees et le diagnostic resterait vide")
        if "MEMOIRE_SONDE" not in ecr:
            echecs.append(
                "T541 : ecrireMemoireSonde n'ecrit pas la memoire : on perdrait tout ce "
                "qui s'est passe avant le seuil, donc le debut de la fermeture")
    # T541 : le seuil doit etre evalue AUSSI par le fil, sinon un blocage qui ne
    # produit aucune ligne apres 10 s n'ecrirait jamais rien -- le pire cas.
    m_fil = re.search(r"private static void auditerSortieProcessus\(\)\s*\{(.*?)\n\t\}",
                      mod, flags=re.S)
    if m_fil and "ecrireMemoireSonde()" not in m_fil.group(1):
        echecs.append(
            "T541 : le fil ne verifie jamais le seuil lui-meme : un jeu bloque des le "
            "debut ne produit aucune ligne apres 10 s, donc rien ne serait ecrit")
    if not re.search(r"SEUIL_ECRITURE_MS = 10_000L", mod):
        echecs.append(
            "T541 : le seuil d'ecriture n'est pas de 10 s : en dessous, une fermeture "
            "normale (5 a 8 s mesurees) laisserait un fichier")
    # T541 : l'echeance du cas fige doit rester courte. Un blocage ne produit
    # aucune ligne, donc seul ce delai peut decider d'ecrire ; s'il est enorme,
    # le cas du run 10 resterait sans temoin.
    # T541 : c'est la VEILLE DE SAUVEGARDE qui tranche le cas fige, parce qu'un
    # blocage ne produit aucune ligne. Si elle n'evalue pas l'echeance, le run 10
    # n'ecrirait jamais rien.
    m_veille2 = re.search(r"private static void demarrerVeilleSauvegarde\(\)\s*\{(.*?)\n\t\}",
                          mod, flags=re.S)
    if m_veille2:
        v2 = m_veille2.group(1)
        if "echeanceBlocageNs" not in v2:
            echecs.append(
                "T541 : la veille de sauvegarde n'evalue pas l'echeance du cas fige -- un "
                "jeu bloque des la croix ne produirait aucune ligne apres 10 s, donc "
                "aucun diagnostic")
        elif not re.search(r"System\.nanoTime\(\) > echeanceBlocageNs", v2):
            echecs.append(
                "T541 : la veille cite l'echeance sans la comparer a l'horloge -- elle "
                "ne deciderait donc jamais d'ecrire")
    m_ech = re.search(r"ECHEANCE_BLOCAGE_MS = ([\d_]+)L", mod)
    if not m_ech:
        echecs.append("T541 : ECHEANCE_BLOCAGE_MS n'est pas declaree")
    elif int(m_ech.group(1).replace("_", "")) > 60_000:
        echecs.append(
            "T541 : l'echeance du cas fige vaut %s ms -- au-dela d'une minute, un jeu "
            "bloque n'aurait pas le temps d'ecrire son diagnostic"
            % m_ech.group(1))
    # ---- T540 : LA PHOTO ENTIERE DOIT ALLER DANS LE FICHIER
    # Run 13 : les sept lignes de la photo n'ont ete ecrites que par
    # LOGGER_SONDE. dlb_arret.txt n'a recu que l'en-tete. Or c'est precisement
    # le logger dont on soupconne qu'il ne repond plus quand le jeu ne se
    # ferme pas : dans le seul cas qui nous interesse, les lignes qui nomment
    # les fils figes auraient ete perdues. Troisieme fois que je corrige ce
    # defaut ; cette fois le banc l'empeche de revenir.
    m_phot = re.search(r"private static java\.util\.Map<String, String> photographierFils"
                       r"\(int tour\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m_phot:
        echecs.append("T540 : photographierFils introuvable")
    else:
        ph = m_phot.group(1)
        if "signalSortie(" not in ph:
            echecs.append(
                "T540 : la photo des fils ne passe pas par signalSortie : ses lignes "
                "n'iront que dans le journal du jeu, celui qui se tait quand le jeu ne "
                "se ferme pas")
        if re.search(r"LOGGER_SONDE\s*\.\s*(info|warn)\s*\(\s*\"\[DLB-SORTIE\]", ph):
            echecs.append(
                "T540 : une ligne de photo est encore ecrite au logger seul : elle serait "
                "perdue exactement dans le scenario mesure")
        if ph.count("signalSortie(") < 4:
            echecs.append(
                "T540 : seules %d ligne(s) de photo passent par le fichier -- l'en-tete, "
                "le tri, les fils au travail et les fils au repos doivent tous y aller"
                % ph.count("signalSortie("))
    m_sig = re.search(r"private static void signalSortie\(String modele, Object\.\.\. args\)"
                      r"\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m_sig:
        echecs.append("T540 : signalSortie est appelee mais absente")
    else:
        sg = m_sig.group(1)
        if "memoireSonde(" not in sg:
            echecs.append(
                "T540 : signalSortie ne passe pas par la sonde : la photo ne survivrait "
                "pas a la fermeture du journal")
        if "LOGGER_SONDE" not in sg:
            echecs.append(
                "T540 : signalSortie n'ecrit plus dans le journal -- on perdrait le "
                "confort de lecture dans latest.log sans rien gagner")
        if sg.count("catch (Throwable") < 2:
            echecs.append(
                "T540 : signalSortie peut lever : une ecriture ratee tuerait la photo")
    if "auditerSortieProcessus();" in mod:
        m_stopped3 = re.search(r"public void onServerStopped\([^)]*\)\s*\{(.*?)\n\t\}",
                               mod, flags=re.S)
        if m_stopped3 and "auditerSortieProcessus()" in m_stopped3.group(1):
            echecs.append(
                "T540 : l'audit est encore arme dans onServerStopped -- c'est cet "
                "evenement tardif qui rendait la premiere photo inutile")
    # ---- T538b : UN SYMBOLE EMPLOYE MAIS JAMAIS DECLARE
    # Ma reecriture de l'audit a avale la declaration de FRAMES_PUBLIEES en
    # remplacant un bloc de code. Le fichier restait EQUILIBRE : ni
    # /tmp/jparse/check.py ni symbolescheck ne pouvaient le voir, et le colis est
    # parti avec. Seule la compilation l'a dit -- apres le push.
    # Ce verrou a d'ailleurs ete SUPPRIME une seconde fois par un remplacement
    # de bloc ulterieur ; c'est le banc de mutation (M55) qui l'a vu, pas moi.
    # Perimetre volontairement etroit : un scan de tout l'arbre produit 224 faux
    # positifs (noms de classes vanilla, constantes d'enum), et un garde qui crie
    # au loup finit desactive.
    zone = ""
    for motif in (r"public static void photoDeSortieDue\(\)\s*\{(.*?)\n\t\}",
                  r"private static String sommetPile\(StackTraceElement\[\] pile\)\s*\{(.*?)\n\t\}",
                  r"private static String sommetFilServeur\(\)\s*\{(.*?)\n\t\}"):
        mz = re.search(motif, mod, flags=re.S)
        if mz:
            zone += mz.group(1)
    declarees = set(re.findall(r"\b(?:static\s+final|final\s+static)\s+[\w<>\[\],. ?]+\s+"
                               r"([A-Z][A-Z0-9_]{2,})\s*=", mod))
    employees = set(re.findall(r"(?<![\.\w])([A-Z][A-Z0-9_]{3,})(?![\w])", zone))
    orphelins = sorted(employees - declarees - {"DLB", "TEST2"})
    if orphelins:
        echecs.append(
            "T538b : identifiant(s) employe(s) mais jamais declare(s) dans le fichier : "
            + ", ".join(orphelins) + " -- c'est exactement le defaut qui a casse la "
            "compilation apres le push (FRAMES_PUBLIEES)")
    m_pile = re.search(r"sommetPile\(StackTraceElement\[\] pile\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m_pile:
        echecs.append("T530 : aucune fonction qui compose le chemin de pile")
    elif "FRAMES_PUBLIEES" not in m_pile.group(1):
        echecs.append("T530 : le chemin de pile ne publie pas plusieurs frames")
    if m_comp is None:
        echecs.append("T530 : aucune comparaison des deux photos")
    elif not re.search(r"figes\.add\(\s*e\.getKey\(\)\s*\)", m_comp.group(1)):
        echecs.append(
            "T530 : la comparaison ne designe pas les fils FIGES sur le meme point -- "
            "c'est pourtant la seule chose qui distingue un blocage d'un travail")

    # ---- T532 : LA SONDE MESURAIT AVANT D'AGIR, ET LE MOD GARDAIT SES CHUNKS
    # Run du 1er/12 (16:46:56) : « chunks epingles 604 sur 3 dimension(s), zone
    # tenue OUI, parallelisme 8 (NON RENDU) », puis 17 s de silence avant la
    # premiere ligne de sauvegarde et 29 216 ms en tout. Un second
    # enregistrement de zone a eu lieu PENDANT la sauvegarde : le mod reprenait
    # donc des chunks apres avoir annonce les siens.
    # ---- T533 : UNE MESURE QUI NE S'IMPRIME PAS N'EST PAS UNE MESURE
    # Run du 2/12 : ni « chunks rendus avant sauvegarde » ni « comparaison a 20 s
    # d'ecart » n'apparaissaient dans latest.log. Les deux passaient par
    # DebugLog.out, muet tant que ENABLED est faux -- et il l'est par defaut.
    # J'ai annonce ces lignes au dev comme la preuve attendue, puis livre une
    # version qui ne pouvait pas les ecrire. Regle : tout ce qu'une sonde
    # d'arret publie passe par un LOGGER, jamais par DebugLog.
    for nom_ligne in ("chunks rendus avant sauvegarde", "comparaison a 20 s",
                      "a {} apres l'arret", "RETIENNENT LA SORTIE", "AU TRAVAIL",
                      "aucun fil BLOQUE"):
        for m_l in re.finditer(re.escape(nom_ligne), mod):
            debut = mod.rfind("\n", 0, m_l.start())
            ligne = mod[debut:m_l.start()]
            if "DebugLog" in ligne:
                echecs.append(
                    "T533 : la ligne « %s » passe par DebugLog, muet par defaut : "
                    "elle n'apparaitra jamais dans le journal du dev" % nom_ligne)
                break

    m_stop = re.search(r"onServerStopping\s*\([^)]*\)\s*\{(.*?)\n\t\}", mod, flags=re.S)
    if not m_stop:
        echecs.append("T532 : onServerStopping introuvable")
    else:
        corps_stop = m_stop.group(1)
        if "rendreTout(" not in corps_stop:
            echecs.append(
                "T532 : l'arret ne rend pas les chunks du mod. 604 chunks epingles "
                "au moment de la croix, c'est 29 s de sauvegarde et une zone que "
                "personne ne viendra finir")
        else:
            # LA POSITION, pas la presence : rendre les chunks APRES le releve
            # ne changerait rien a ce que la sauvegarde attend.
            i_rendre = corps_stop.index("rendreTout(")
            i_releve = corps_stop.index("pinnedCount(") if "pinnedCount(" in corps_stop else -1
            if i_releve >= 0 and i_releve < i_rendre:
                echecs.append(
                    "T532 : le releve des epingles precede la liberation -- c'est "
                    "exactement le defaut du 1er/12 : la sonde publie l'etat d'AVANT "
                    "sa propre action, puis la sauvegarde demontre le contraire")
        if "restants" not in corps_stop:
            echecs.append(
                "T532 : le releve ne dit pas qu'il parle des epingles RESTANTS apres "
                "liberation -- le chiffre publie doit decrire le monde apres l'action")
    if not re.search(r"public static int rendreTout\(String", keeper):
        echecs.append("T532 : ChunkKeeper n'expose pas rendreTout(String)")

    if echecs:
        for e in echecs:
            print("!! " + e)
        print(f"!! arretcheck : {len(echecs)} probleme(s)")
        return 1
    print("arretcheck : OK (sonde de fermeture branchee, inoffensive, chronometree, "
          "fenetre vanilla bornee, pause hors chronometre)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
