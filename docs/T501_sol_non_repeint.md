# T501 — « sol toujours pas repeint » : la finition condamnait des colonnes qui arrivaient

Run du 28/11, monde `TEST2 (14)`, lac Crimson. Le journal de finition portait :

```
[DLB-ALERTE] 6258 colonne(s) NON HABILLEES apres 12 tour(s) : leur chunk
n'est jamais arrive (z 496..516). Le sol y reste celui laisse par la coupe
-- c'est exactement le defaut « sol non repeint » signale.
```

et le joueur a effectivement vu une bande de sol brut au sud du lac.

## Ce que la phrase dit, et ce qui s'est vraiment passe

Le message est faux, et c'est ce mensonge qui a coute le plus de temps : les
chunks du sud **n'etaient pas absents**, ils **n'etaient pas encore arrives**.
Deux mecanismes distincts se cachaient derriere la meme alerte.

### 1. Le rattrapage comptait ses tours, pas le travail du monde

`dressAndPlant` rejoue les colonnes dont le chunk manque, par tours de 40 ticks
(2 s), avec deux juges :

- `DRESS_RETRY_TOURS = 40` (plafond, jamais atteint) ;
- `DRESS_RETRY_STAGNATION_MAX = 2` : deux tours ou le **nombre de colonnes
  restantes** ne baisse pas, et on conclut « rien n'arrivera ».

Or ces colonnes ne *peuvent pas* progresser tant que les chunks ne sont pas la.
Le compteur mesurait donc notre propre impatience. Douze tours de 2 s font 24 s ;
generer 180 chunks sur le poste du dev en prend davantage. Le rattrapage a
tranche sur un chantier en cours, et a laisse 6 258 colonnes au sol brut.

### 2. La passe d'eau « 2/3 » mangeait le temps de la repeinture

Chaine reelle de finition du lac :

```
fixwater 1/3 -> talus -> clear -> fixwater 2/3 -> PASTE
   -> dressAndPlant -> replantTrees -> fixwater 3/3 -> purge
```

La repeinture vient **apres** `fixwater 2/3`. Mesure de ce run pour cette phase :

```
phase='2/3 apres talus et lissage' TERMINE : rayon 100, 2 passes,
303 397 sources re-scannees, 2 000 002 cellules visitees,
303 397 eaux courantes sourcees, 249 tranches, 60 133 ms
```

60 s pour re-scanner deux fois une emprise entiere, juste avant les passes qui
habillent le sol, sur un serveur deja en `Can't keep up !`. Chaque seconde prise
ici etait une seconde de moins pour la repeinture — et le garde-fou global du
chantier (540 s) approchait.

## Correctif

### ChunkKeeper : un temoin de progres

Deux champs par zone (`lastProgressMs`, `progressSerial`) alimentes la ou le
travail se fait reellement : a l'emission d'une demande et a l'entree d'un chunk
en memoire. Deux lectures publiques :

```java
public static boolean progressing(ServerLevel level, long quietMs)
public static int pendingCount(ServerLevel level)
```

`progressing` repond a la seule question qui compte : « est-ce que quelque chose
arrive encore, ou le monde est-il au repos ? ». Definition volontairement large :
un chunk entre en memoire, **ou** une demande a ete emise il y a moins de
`quietMs` (la generation d'un chunk de lac prend plusieurs secondes ; entre deux
arrivees, le compteur ne bouge pas alors que le travail est en cours).

### Repeinture et replantation : le chargeur est le seul juge

- on ne rend la main que si `ChunkKeeper.progressing(level, 20_000)` est faux
  pendant `DRESS_RETRY_STAGNATION_MAX` tours consecutifs ;
- une date butoir **dure** (`DRESS_RETRY_HARD_DEADLINE_MS = 480_000`) garantit la
  terminaison meme si les chunks arrivent au goutte-a-goutte ;
- le compte-rendu nomme la **vraie** cause : « la date butoir a coupe un
  chargement encore en cours » et « le chargeur est au repos », au lieu de
  « leur chunk n'est jamais arrive » dans les deux cas ;
- `replantTrees` suit la meme regle (le 26/11, tout le sud du lac etait reste
  sans un arbre pour la meme raison).

### Passe d'eau : bornee par phase

- `FIXWATER_PHASE_BUDGET_MS = 90_000`, verifie **avant** l'attente de zone (une
  phase qui n'obtient jamais ses chunks doit pouvoir s'arreter) ;
- `FIXWATER_RESCAN_ROUNDS = 1` pour les phases `1/3` et `2/3` ; la phase finale
  `3/3`, qui travaille sur un terrain deja habille, garde ses deux passes ;
- quand le budget tombe, la phase le dit (`DebugLog.alerte`) et rend la main. Un
  coin d'eau non nivelle se voit en regardant le lac de pres ; un sol nu se voit
  de loin.

## Retrait de l'outil de diagnostic

Condition posee par le dev des le debut : « cette fonction ne devait servir qu'a
toi ». Le mod n'en depend plus.

| Fichier | Sort |
|---|---|
| `dev/DevTerrainScan.java` (2 964 l., `/dlbscan`, ~40 Mo ecrits par run) | supprime |
| `SlbDiagnostics.java` (banniere `[SLB-V8]`, dernier appelant) | supprime |

Le script de reparation Gradle les **supprime aussi du workspace** : un colis de
sources ajoute et ecrase, il n'efface jamais ; sans cette entree, les copies du
poste continueraient de compiler et de tourner en silence.

Bancs mis a jour : `devscancheck` verifie desormais leur **absence** (5 verrous,
dont « le script Gradle les supprime ») ; `reliefcoutcheck` perd ses huit verrous
sans objet ; `snowspreadcheck` ne lit plus le scan ; `laketaluscheck` VERROU 9
juge la **propriete** (marge >= `TALUS_LARGEUR`) au lieu d'un litteral qu'il ne
reconnaissait plus — il etait rouge depuis T496 sur du code sain.

## A verifier en jeu

1. Console, premier build : `[DLB-PATCH] empreinte des sources Java : 18dbdb7bc727 (224 fichiers)`.
2. Plus de banniere `[SLB-V8]`, plus de commande `/dlbscan`.
3. Sur un lac : plus de `[DLB-ALERTE] ... NON HABILLEES`, ou alors une alerte qui
   dit « date butoir » **avec** des chunks encore en attente.
4. `replantTrees` doit planter en un seul passage dans la grande majorite des cas.
5. `[DLB-WATER] ... TERMINE sur budget de temps` doit rester **exceptionnel**.

---

## T502 — le kit du workspace écrasait le code corrigé

Build du 28/11 chez le dev :

```
DeepLuckyBlockMod.java:94: error: cannot find symbol
        SlbDiagnostics.banner();
```

Le fichier était corrigé. Mais le script Gradle de réparation **ne lit pas**
`src\main\java` : il **restaure** 8 fichiers cadre depuis le kit du workspace
(`src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\`), avant chaque
`compileJava`. Le kit du poste était resté sur l'ancienne version et a recopié
l'ancien fichier par-dessus le bon.

Cause : le colis ne livrait que `src\main\java` — le miroir du workspace n'était
jamais resynchronisé. La CI ne pouvait pas le voir : **dans le dépôt**, kit et
sources étaient d'accord ; l'écart ne naît que chez le dev, où les deux copies
vivent séparément.

Correctifs : étape **4b** du script (re-miroir complet + suppression des `.java`
du kit qui n'ont plus de source) ; `mirrorcheck` refuse désormais un `.java` du
miroir sans contrepartie ; étape CI bloquante qui applique le patch puis exige
que le fichier *restauré* contienne la correction.

## T503 — le script s'arrêtait au milieu, et se taisait

```
Remove-Item : Impossible de trouver le chemin d'acces
«C:\Users\Nazario Delucci\SlbDiagnostics.java»
Au caractere Ligne:334 : 13
```

Une instruction d'**entretien** (nettoyage du kit) a reçu un chemin non qualifié.
Comme le script tourne en `$ErrorActionPreference = "Stop"`, tout s'est arrêté
là : sources installées, mais script Gradle **non** installé, `.class` non
invalidés, preuve d'empreinte jamais affichée. Le dev croyait la mise à jour
terminée.

C'est le défaut le plus vicieux de la série : un script qui s'arrête sans le dire
est pire qu'un script qui échoue.

- chemins pleins (`.FullName`) et `-LiteralPath` partout ;
- étape 3 (sauvegarde) non bloquante ; étapes 4 et 4b sous `try/catch` qui **dit**
  la ligne fautive et **continue** ; chaque fichier du miroir est un essai
  indépendant ;
- dossier du rapport : `GetFolderPath('Desktop')` peut renvoyer une chaîne vide
  (`Join-Path` mourait alors **avant** tout affichage) ;
- `-Colis` : installe un colis local, pour éprouver le script lui-même.

`tools/ps1execcheck.py` **exécute** le script contre un faux workspace (sources
et kit périmés, `.class`, dossier vide) et exige six engagements, dont l'absence
de toute erreur de chemin. `ps1asciicheck` vérifiait le texte ; il ne pouvait pas
voir un échec à la 334e ligne.

---

## T504 — le script s'arrêtait à la 334e ligne (28/11)

Dernier verrou de la série : `Expand-Archive` lève `MethodCountCouldNotFindBest`
sous PowerShell 5.1, et le script mourait **après** avoir installé les sources
mais **avant** d'avoir prouvé quoi que ce soit. Trois défauts, tous dans le même
angle mort : l'échec d'un outil pris pour l'échec de l'opération.

- extraction par `[System.IO.Compression.ZipFile]::ExtractToDirectory`, avec
  `Expand-Archive` en simple repli ;
- message d'abandon explicite (« le workspace n'a PAS été modifié ») ;
- le banc Windows ré-émet **chaque** ligne du journal en annotation
  `::error::[$i/$n]`, sinon la troncature à 10 annotations cache la vraie ligne.

Run `46199599543` : les deux tâches vertes, `18dbdb7bc727` / 224 fichiers, et le
kit restauré conforme. Le dev a exécuté le script dans MCreator :
`[DLB-PATCH] empreinte des sources Java : 18dbdb7bc727 (224 fichiers)`, puis
`61 fichiers restaurés`.

---

## T505 — « ah ! le fixwater a manqué une zone ! » (29/11)

Le log du dev désignait le coupable sans ambiguïté :

```
phase='2/3 apres talus et lissage' … 122346 sources, 1000001 cellules visitees,
400099 remplis, 110471 eaux sourcees, Y 47..62,
plafond de securite atteint (109 tranches, 25787 ms)
```

et, dans la même ligne, **`TERMINE`**. Un lac légitime — 122 346 sources — avait
été pris pour un océan par `FIXWATER_SEEN_MAX = 1 000 000`, coupé net, et
annoncé comme un succès. La phase 3/3, elle, était propre (1 cellule modifiée) :
ce n'était donc **pas** un problème de rayon (`FIXWATER_RADIUS = 300`). La piste
« 300 → 500 » proposée par le dev aurait déplacé le plafond, pas supprimé le
mensonge.

Quatre défauts, un seul thème : **une phase qui n'a pas tout vu s'annonçait
terminée.**

1. **Le plafond fermait la phase au lieu de l'ajourner.** Il est devenu un
   simple garde-fou anti-océan, porté à 8 M — un océan le franchit en quelques
   secondes, un lac de cette taille jamais. Quand il se déclenche vraiment, la
   propagation s'arrête (`arretOcean`) : relancer 8 M de cellules sur une mer ne
   rendrait pas le lac plus étanche, ça mangerait le budget de la repeinture.
2. **Le plafond se comptait en cumulé** (`visitedTotal > MAX * maxRounds`), donc
   le nombre de passes autorisées servait d'unité de mesure à un compteur qui,
   lui, ne se remettait jamais à zéro. Il se compte maintenant **par passe**.
3. **Les cellules écartées faute de chunk chargé étaient jetées** — 211 767 au
   run du 29/11, une cellule sur cinq de l'emprise. C'est exactement la zone que
   le dev a vue manquer. Elles sont désormais réinscrites (`rejouer`) et la
   passe suivante les reprend ; s'il en reste, la phase se déclare `INCOMPLETE`
   et lève une alerte au niveau **erreur**.
4. **La graine d'une nappe était plafonnée à la source.** Une graine écartée
   n'était jamais rejouée : la nappe ne perdait pas seulement des cellules, elle
   perdait son point de départ. Ce plafond-là est supprimé.

Le nombre de passes suit la couverture, pas l'inverse : la première vérification
du monde modifié (T490) reste due, et une passe supplémentaire n'est payée que
si la précédente a laissé un angle mort. Une passe dont les chunks n'étaient pas
chargés force donc le tour suivant ; une passe qui a tout vu s'arrête d'elle-même.

`lakefinitioncheck` **V16** verrouille la propriété, pas l'orthographe : le
garde-fou doit être dimensionné pour un lac, le plafond ne doit plus être
multiplié par le nombre de passes, la coupure doit marquer l'état, la sortie doit
tester `resteADire`, le log final doit porter le verdict, la file de rejeu doit
recevoir les cellules écartées, et l'arrêt incomplet doit lever une alerte
`INCOMPLETE` en niveau erreur. Cinq mutations du correctif (plafond à 1 M,
coupure muette, sortie inconditionnelle, file vide, alerte rétrogradée en `info`,
verdict retiré du log) sont **toutes** attrapées.

Empreinte : `539e28390c8c` / 224 fichiers.


### Le prix d'un rebasage : deux cycles CI pour une declaration

Le premier envoi du correctif a echoue sur neuf `cannot find symbol`. Ce n'était
pas le correctif : la résolution de conflit du rebasage avait gardé le **corps**
en version corrigée et un bloc de **déclarations** en version d'origine, qui
citait encore `FIXWATER_MAX_ROUNDS`. Le fichier restait équilibré, les 18 bancs
Python étaient verts — aucun ne compile — et seule la CI a vu la faute.

Un conflit ne se juge pas hunk par hunk, il se juge sur l'ensemble des noms que
le fichier emploie. `tools/symbolescheck.py` fait exactement cela, en **bloquant**
et non en avertissement : marqueurs de conflit, équilibrage, chaque constante
`FIXWATER_*` / `DRESS_*` / `SNOW_*` employée doit être déclarée dans le fichier,
et le miroir `FIXES_MCREATOR` doit être identique à la source. Contre-épreuve
faite : il est **rouge** sur le commit exact qui a cassé la CI, vert sur le
correctif.

Il ne prétend pas vérifier les champs ni les locaux : une première version le
tentait par expression régulière et produisait vingt faux positifs sur du code
sain. Un garde qui crie au loup finit désactivé, et un garde désactivé ne
protège rien.
