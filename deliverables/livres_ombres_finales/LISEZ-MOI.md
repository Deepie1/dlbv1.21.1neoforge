# Livres guidés — ombres finales progressives

Cette version reprend le workflow guidé précédent pour Miasme et les dix enchantements 007 à 016, aux niveaux I à III. **Elle n'a pas été ouverte ni exécutée dans Comfy Cloud : aucun rendu IA/GPU n'a été testé.** Les aperçus fournis sont des simulations locales, pas des résultats du modèle.

## Ce qui change

- Les anciennes ombres opaques, posées avant les motifs et utilisant la couleur sombre des détails, ont été retirées du chemin des 33 sorties.
- Chaque livre reçoit maintenant **une dernière couche d'ombre après les motifs, le bandeau, la boucle et, au niveau III, l'effet extérieur**. Il s'agit d'un voile noir translucide : il assombrit la couleur déjà présente au lieu de remplacer tous les pixels par la couleur des motifs. Les formes restent à leur place, mais leur couleur peut naturellement s'assombrir.
- Ton masque d'ombres de couverture, nœud **08**, contribue à hauteur de 10 %, hors bandeau, boucle et pages. Une géométrie supplémentaire, contenue dans le canal bleu du nouvel atlas, ajoute des paliers d'ombre sur la bordure de couverture et la petite face avant du bandeau. Le bandeau reste continu ; on n'y découpe pas de trous. Les paliers restent pixelisés au lieu d'un flou photographique.
- Les masques de silhouette, de pages et de boucle limitent les ombres. La bordure d'origine peut être ombrée même si elle est hors du masque de couverture. Leur protection dépend des images réellement chargées dans ton Cloud.
- Les niveaux suivants repartent de la version précédente **avant** le voile final pour éviter d'assombrir plusieurs fois les mêmes pixels. Le voile est ajouté séparément à chaque image enregistrée.

**Compromis de palette :** les trois couleurs de base/détail de chaque couverture ne changent pas, mais un assombrissement progressif crée des variantes plus sombres de ces couleurs. Le résultat peut donc dépasser strictement trois couleurs distinctes dans le masque de couverture. C'est nécessaire ici pour obtenir des ombres douces sans effacer les motifs.

## Regarder les simulations sans frais

Après décompression, ouvre `apercus_avant_apres/index.html`. Chaque niveau présente une simulation **avant / après** sur les anciens masques et la référence disponibles localement, sans IA ni effet extérieur. La version « avant » ne contient plus l'ancienne ombre opaque : elle sert à isoler le changement demandé. Ce ne sont pas des captures Comfy et elles ne vérifient pas les masques réellement présents dans ton Cloud.

La géométrie de la bordure et du bandeau est calée sur cette référence 64 × 64. Si ta référence ou tes masques Cloud ne correspondent pas, les ombres peuvent être décalées, incomplètes ou absentes. Le masque personnel d'ombres est toujours utilisé, mais n'a pas été modifié.

## Ouvrir le workflow

1. Charge l'unique JSON `deep_lucky_block_livres_enchantes.json`. Les sélections des huit anciens nœuds d'images et des modèles ont été conservées dans le JSON, sous réserve que ces fichiers existent encore dans ton Cloud.
2. **Remplace impérativement l'atlas du nœud 09** par le fichier `atlas_guides_thematiques.png` de ce ZIP, même si tu avais déjà chargé un atlas de la version précédente. Il fait toujours 64 × 2112 ; ses canaux rouge et vert gardent les guides, son canal bleu contient les nouvelles ombres. Ne le redimensionne pas et ne charge pas un aperçu à sa place.
3. Vérifie les nœuds **01 référence**, **02 couverture**, **03 bandeau**, **04 boucle**, **05 pages**, **07 effets extérieurs** et **08 ombres de couverture**, ainsi que les modèles. Le nœud 06 est un ancien contour conservé mais non utilisé pour ces couches. Des masques incorrects ne peuvent pas garantir la protection des pages ou de la boucle.
4. Avant toute exécution, vérifie le coût : les 33 sorties peuvent encore déclencher **44 passes IA facturables**. Le graphe comporte **1 880 nœuds et 3 278 liens** ; son ouverture, son temps d'exécution et ses performances ne sont pas vérifiés.

## Limites et contrôles

Les guides de formes sont dessinés à l'avance et réappliqués après la retouche IA ; l'IA ne crée donc pas seule les formes garanties. Ils peuvent rester trop simples, et le filtre anti-bruit peut aussi retirer de vrais détails ou une partie des effets. Il n'y a pas de vérification visuelle autonome ; les détails thématiques ne sont pas garantis par ces tests. Les effets III peuvent être absents, déformés, coupés ou présenter un fond indésirable.

Contrôles locaux effectués : ports et ordre du graphe, absence de cycle, sélections des images/modèles, 33 ombres finales après les objets et effets, absence de réapplication cumulative entre niveaux, atlas, et simulations de protection des pages, de la boucle et de l'alpha. **Aucune de ces vérifications ne remplace un rendu Comfy.**
