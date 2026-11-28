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
