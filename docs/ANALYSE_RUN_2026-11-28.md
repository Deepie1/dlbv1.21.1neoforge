# Analyse du run MCreator du 28 novembre 2026

## Confirmé par les fichiers fournis

- L'empreinte exécutée est `10c9a014bb7c` (226 fichiers Java) et le journal de démarrage fourni confirme `:compileJava`, `:classes` et `:runClient` réussis.
- Le scan Crimson Lake couvre `480 x 496` colonnes. À `4_FIN`, il a lu `207 104` colonnes et en a laissé `30 976` non mesurables parce que leurs chunks n'étaient pas chargés. L'ancienne exception d'index ne réapparaît pas.
- Le scan annonce explicitement que le relief théorique est arrêté avant rédaction; les sections théoriques sont donc vides. Les `18 634 ms` cités ailleurs concernent un autre scan `112 x 112`, et ne prouvent pas que la grille Crimson Lake ait été calculée.
- Comparaison directe de la carte 9d `EAU` entre `05_3_APRES_PASTE` et `06_4_FIN` : les `89 041` colonnes de fluide présentes dans les deux mesures gardent toutes exactement le même Y de surface. Le rapport final observe `8 155` colonnes de fluide supplémentaires, parce que davantage de chunks sont mesurables à la fin. Ces mesures ne montrent donc pas de remontée générale de la surface de l'eau causée pendant la finition. Elles ne permettent pas d'identifier une cellule isolée, une source ajoutée dans un chunk précédemment absent, ni la hauteur de l'eau visible sur la capture.
- La carte observée 9g (`snow` dans les 48 blocs autour de la surface, canopée comprise) contient `61 758` colonnes enneigées sur `207 104` mesurées à `4_FIN` (29,8 %). À `3_APRES_PASTE`, elle en contient `50 386` sur `193 536` mesurées (26,0 %). Parmi les `193 536` colonnes comparables, `42 333` passent de sans couche détectée à couche détectée et `35 615` font l'inverse. Le solde positif n'identifie pas la passe responsable : le scan voit toute neige dans sa fenêtre, y compris celle de la canopée, et ne distingue pas neige vanilla, spread, couches replacées ou chargement tardif.
- Les rapports TXT sont des observations passives. Ils ne contiennent pas les compteurs d'exécution de `dressAndPlant`, de peinture ou de replantation; ils ne valident donc pas à eux seuls la paint, la végétation ou les arbres. La capture montre bien un relief enneigé et une bande sombre à la surface de l'eau, mais elle ne donne ni coordonnées ni Y permettant de confirmer les « 7 blocs ».

## Correction de sûreté du fixwater

Le chemin Crimson Lake contourne `prepZone`; il n'avait donc pas la photographie `NATURAL_WATER` normalement utilisée par `StructureTerrainPrep`. Dans `fillSlice`, une référence absente signifiait historiquement que toute poche d'air atteignable était admissible. C'était un chemin réel de création d'eau non bornée par une carte de nappe, même si les cartes de surface disponibles ne montrent pas une remontée générale.

Le correcteur est maintenant appelé après la pose et avant fixwater pour photographier les colonnes où l'eau existe déjà. Les blocs d'air ne sont remplis que si cette référence existe et que la colonne est autorisée; sans référence, le correcteur peut encore stabiliser l'eau courante, mais ne crée pas de nouvelles sources. Le journal de fin précise maintenant combien de blocs d'air ont été convertis, combien d'eaux courantes promues et l'intervalle Y réellement édité. Cette barrière réduit le risque d'inondation artificielle; elle ne constitue pas encore une validation en jeu de l'écart de 7 blocs signalé.

## Neige, paint et arbres : statut

- Le champ de spread et le peintre restent dans `StructureTerrainPrep`; le TXT reste découplé et ne consomme pas le champ théorique.
- Pour le run joint, le pipeline Crimson Lake personnalisé n'a pas démarré le contexte `TerrainMother` de `prepZone`; il retombait donc au fallback biome dans `snowCoverHere`. La couverture observée ne prouve pas le spread continu piloté par les sources de `TerrainMother` pour ce run.
- Le correctif courant initialise désormais un contexte autonome de `TerrainMother` avant le relevé pré-clear du talus. Les chunks relevés alimentent les sources neige/poids terre dans `StructureTerrainPrep`, puis le contexte est fermé après la finition. Au prochain run, vérifier la ligne `[DLB-SNOW] contexte autonome...` et les diagnostics `[DLB-SNOW] champ TerrainPrep...`; ceci améliore le chemin, mais ne transforme pas le rapport du 28 novembre en validation rétroactive.
- La peinture est bien atteignable par `dressAndPlant`, mais aucun compteur paint de son journal d'exécution n'est inclus dans les fichiers joints. Son succès visuel reste à confirmer par les logs dédiés (`dressAndPlant ... appels paint / ... blocs de sous-sol peints`).
- Le rapport de scan ne contient pas de preuve permettant d'évaluer la replantation des arbres; le compteur `[DLB-LAKE] ... arbres releves avant creusement` et les résultats du callback de replantation sont nécessaires.

## À relever au prochain run

1. Garder le journal MCreator complet, notamment la ligne finale `fixWaterNearStructure` avec les Y édités, le compteur d'air converti et les eaux promues.
2. Pour quantifier le décalage de niveau, relever les coordonnées X/Z et le Y de la source incriminée avant/après fixwater, plus le Y de surface dans la même colonne avant le chantier. Une capture seule ne donne pas ce repère.
3. Conserver les compteurs `dressAndPlant` (appels paint/blocs peints/plantes/colonnes sautées), les lignes `[DLB-SNOW]` et le nombre d'arbres capturés/replantés.
4. Laisser le calcul théorique terminer ou préserver son délai indépendant de la rédaction TXT; ne pas inclure le spread théorique dans le scanner passif.

## Addendum — run TEST2 (11), démarré à 04:17:24

Le nouveau journal fourni confirme `applyMcreatorPatch` à l'empreinte `eae7b4b29d53` (226 fichiers), puis `:compileJava`, `:classes` et `:runClient` réussis. Le scan Crimson Lake de `448 x 496` a produit un relief théorique de `222 208` colonnes en `35 536 ms` (pas 16, 928 sondes, 16,13 ms/colonne mesurée). Les huit fichiers du scan ont été écrits en 22 s (43 969 Kio). Une estimation distincte de `464 x 512` à 67 s a été refusée par le budget de 45 s; ce n'est pas un échec du calcul principal. Le journal signale aussi des retards « Can't keep up » de plusieurs centaines de ticks.

Le journal s'arrête sans résultat terminal de fixwater ni fin de pipeline. Il ne prouve donc ni que les deux passes d'eau ont été exécutées, ni que neige et paint ont terminé. Les symptômes rapportés par le joueur restent ouverts.

### Correctif apporté après cette trace

- Fixwater parcourt maintenant l'emprise demandée (rayon Crimson Lake 100), après le talus/lissage et le paste. Chaque colonne chargée est relue depuis le relief final courant; les sources d'une colonne de surface sont recensées jusqu'à 48 blocs de profondeur de nappe, sans traverser le sol. Pour éviter d'aggraver la lenteur par un chargement massif, le fixwater ne force pas la génération du nouvel anneau: il compte les colonnes/chunks absents et les rapporte au bilan.
- La propagation est strictement horizontale au Y de chaque source: air et eau non-source deviennent une source d'eau, tandis qu'un bloc plein arrête le front. Aucun voisin vertical n'est modifié. La deuxième passe efface son plan et son ensemble visité, puis rescane le terrain déjà modifié.
- Le scan et le BFS journalisent leur progression, l'attente de chunks et un bilan terminal avec sources, cellules visitées et niveaux Y édités. La finition journalise aussi l'avancement de repaint et, à son terme, les appels/blocs paint, couches de neige, refus, plantes et colonnes sautées.
- La purge finale des couvertures est synchrone et précède la diffusion des chunks aux clients. Elle journalise désormais ses trois sous-étapes et leurs durées/progrès. Ainsi, l'absence d'un changement visible avant le message de fin ne permet pas de conclure que la paint/neige n'a pas été posée; les compteurs serveur puis la diffusion finale trancheront.

Ces changements sont des diagnostics et un comportement à tester au prochain run; ils ne valident pas rétroactivement le run TEST2 (11). Le bac local ne dispose pas de Java (`JAVA_HOME`/`java` absents), donc la compilation ne peut pas être répétée ici; l'utilisateur devra confirmer `:compileJava` dans MCreator.

## Addendum — correction du run `143adde262bb` et demandes du 28 novembre

Le joueur confirme que neige et paint apparaissent finalement après la fin du pipeline. Leur absence visuelle pendant une étape intermédiaire n'était donc pas une preuve d'échec.

### Fixwater Crimson Lake

- Le rayon horizontal de la structure est porté à **300 blocs**.
- Trois jobs indépendants sont maintenant enchaînés : `1/3 debut avant talus`, `2/3 apres talus et lissage` (avant la pose) et `3/3 final apres neige et paint` (après dress/replant). Le correcteur repart à chaque fois avec un scan neuf et réévalue `isLoadedAt` pour chaque colonne et voisin effectivement traité; il n'utilise pas l'ancien relevé d'eau comme liste de graines.
- Les graines sont des blocs d'eau source trouvés à la surface de la colonne (la recherche traverse l'air et les couches d'eau courante, mais s'arrête sur un bloc plein). La propagation reste horizontale, au Y de la source; les blocs pleins arrêtent le front. Aucun remplissage vertical ni colonne d'eau non-source n'est ajouté. Chaque job fait ses deux rescans internes et journalise sa phase, progression et bilan.
- Les chunks absents ne sont pas générés par le scanner; ils sont sautés et comptés. Le comportement ne garantit donc pas la réparation de l'océan si ses chunks ne sont pas présents pendant une passe. Le prochain run doit contrôler les bilans `phase='1/3...'`, `2/3`, `3/3` et les compteurs de chunks sautés.

### DLB-SCAN — analyse de l'exception

Le run MCreator `143adde262bb` a échoué pendant la rédaction avec `Index 71824 out of bounds for length 20736`. Le rapport utilisait une grille relief de taille 20 736 (144×144), alors que l'index 71 824 correspond à une adresse calculée sur une emprise bien plus large. Le chemin de lecture de la liste des chunks absents ne vérifiait que si `idx()` était négatif; un index positif hors tableau était ensuite utilisé tel quel. Le rédacteur travaille en parallèle et la géométrie de session peut s'élargir pendant qu'il lit ses tableaux, ce qui rend cette incohérence plausible et explique le rapport taille/index.

Correction locale : toutes les lectures du relief utilisées dans ces sections sont maintenant bornées par la taille et la génération de géométrie; les valeurs non cohérentes deviennent `ABSENT`. Le rédacteur fige également l'emprise avant son démarrage, sous le même verrou que le remappage des grilles, afin qu'un tick ne redimensionne pas les tableaux pendant la rédaction. `grilleY()` avait déjà un garde-fou de taille, mais il ne protégeait pas les autres lectures directes.

### Vérifications effectuées ici et statut

- `devscancheck.py` : 19 verrous passent, dont un contrôle ajouté contre la régression des index de relief et le redimensionnement concurrent.
- `git diff --check` : aucune erreur d'espacement.
- Analyse syntaxique Tree-sitter Java des trois fichiers modifiés : aucune erreur syntaxique.
- **Non validé** : compilation Gradle/MCreator et test en jeu. `java`/`JAVA_HOME` ne sont pas disponibles dans ce bac; `./gradlew compileJava --no-daemon` s'arrête donc avant compilation. Le miroir MCreator a été resynchronisé et `DLB_sync.zip` (226 sources Java + script Gradle) reconstruit et contrôlé par `mirrorcheck`/`synczipcheck`. `DLB_src.zip` reste non reconstruit : son constructeur dépend d'un commit baseline absent du clone peu profond; ne pas utiliser ce delta périmé. Le ZIP complet de synchronisation est le paquet direct approprié pour le prochain run MCreator, sous réserve de sa compilation côté utilisateur.
