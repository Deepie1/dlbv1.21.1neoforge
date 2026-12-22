# Reprise expérimentale — formes guidées, sans bruit isolé

Le précédent workflow produisait du bruit au lieu de détails reconnaissables. Celui-ci tente de corriger la cause, pour Miasme et les dix enchantements 007 à 016, chacun aux niveaux I à III.

**Ce n'est pas un rendu vérifié dans Comfy Cloud.** Aucun modèle ni GPU n'a été lancé. Les aperçus inclus sont des dessins de guides sur une couverture plate, pas des générations IA ; regarde-les avant d'engager des frais. Ils peuvent être trop simples ou ne pas te convenir artistiquement.

## Différence importante : ce que l'IA fait et ne fait pas

Le précédent graphe demandait toute la structure par texte, puis seuillait l'image : les petites variations sont devenues des pixels dispersés. Cette version ajoute, pour chaque enchantement et niveau, un **guide de formes dessiné à l'avance**. Le guide est incrusté dans l'image de départ et son Canny est utilisé pour guider l'img2img. Après la passe, certaines formes sont reposées sur la couverture pour qu'elles ne soient pas détruites par la quantification.

**L'IA ne crée donc pas seule les formes garanties.** Elle peut modifier la texture à proximité et l'effet extérieur ; les contours ancrés sont déterministes. Ils peuvent paraître trop simples ou plaqués et ne garantissent pas, à eux seuls, que le thème sera suffisamment reconnaissable. Les zones d'ombre peuvent aussi masquer certains contours sombres.

Un filtre enlève les pixels IA isolés : il conserve les amas et peut récupérer les détails d'un pixel attachés à ces amas. Les pixels fins des guides restent possibles en 1 × 1. Compromis : des détails IA isolés ou des formes trop fines peuvent disparaître ; des variations IA peuvent également ressembler encore à du bruit à côté des guides. Le filtre peut faire disparaître tout ou partie d'une aura.

## Voir les guides sans frais

Ouvre `apercus_guides/index.html` après décompression. Les images sont des **aperçus synthétiques**, avec les anciens masques locaux, sans IA, sans aura et sans contrôle des images dans ton Cloud. Les motifs dessinés ne sont pas des promesses de résultats Comfy. Ton propre masque peut couper une partie des guides. Les pages et la boucle de la référence restent visibles dans ces aperçus.

## Ouvrir le workflow

1. Ouvre l'unique JSON, `deep_lucky_block_livres_enchantes.json`, dans le même environnement Cloud. Les sélections des huit anciens nœuds d'images **01 à 08** et des modèles sont conservées, sous réserve que les fichiers existent toujours dans ton Cloud.
2. Charge **une seule nouvelle image** dans le nœud **09 — CHARGER atlas_guides_thematiques.png** : `atlas_guides_thematiques.png`. Ce PNG technique fait **64 × 2112** ; le workflow découpe automatiquement ses 33 guides en images 64 × 64. Ne charge pas un aperçu à la place et ne redimensionne pas cet atlas.
3. Vérifie référence, couverture complète, ombres, bandeau, boucle, pages et effets extérieurs. Les guides sont intersectés avec la couverture hors bandeau ; le bandeau puis la boucle sont reposés au-dessus. Les pages ne sont protégées que si ton masque chargé est correct. La palette de chaque couverture reste limitée à trois couleurs.
4. Vérifie le coût avant toute exécution : les **33 sorties peuvent encore lancer 44 passes IA facturables**. Cette version comporte **1 947 nœuds**, plus que la précédente ; son ouverture et ses performances Cloud sont inconnues. Aucun gain de vitesse n'est promis.

## Progression et effets

Les niveaux II et III reçoivent bien le composite précédent et les guides deviennent plus étendus. Les nouvelles branches 007–016 retouchent toujours la couverture entière : l'IA peut perdre ses détails précédents en dehors des formes ancrées. Miasme conserve ses zones locales de retouche, avec ses anciens repères de fistules remplacés dans la sortie par les nouveaux guides.

Les effets III restent générés séparément et limités au masque extérieur. Leur extraction est approximative ; ils peuvent être absents, déformés, coupés, ou présenter un fond indésirable dans la zone autorisée. Cette version n'ajoute pas de vérification visuelle autonome et ne corrige pas automatiquement un livre dont le thème est illisible.

## Vérifications effectuées

Vérification locale des ports et du graphe sans cycle, des sélections d'images et modèles, des 33 découpes de l'atlas, des branchements I → II → III et des trois sorties par enchantement. Simulations synthétiques : protection pages/bandeau, conservation des ancres et élimination d'un pixel isolé tout en préservant un petit détail rattaché. Ce ne sont **ni une ouverture Comfy, ni une mesure de performance, ni un rendu IA**.
