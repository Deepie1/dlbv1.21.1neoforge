# Miasme — bandeau distinct et progression par niveau

Cette version reprend le workflow à masques superposés dérivé du fichier utilisateur `2deep_lucky_block_livres_enchantes.json`. Elle conserve le même enchantement et ses trois niveaux ; elle n'ajoute pas les 49 autres enchantements.

**Aucun chargement ni rendu Comfy Cloud/GPU n'a été testé.** Une exécution complète peut lancer **4 passes facturées** : une couverture par niveau et une passe d'effets au niveau III, pour 3 PNG. Vérifiez le coût avant de lancer.

## Ce qui change

- Le bandeau est uniformément **rose `#E6527E`**. Cette valeur est différente des trois couleurs de la couverture : vert `#4D6945`, violet `#463451` et jaune `#D6C74A`. La distinction numérique est imposée ; sa lisibilité effective doit encore être jugée sur le rendu.
- Niveau I : l'IA retouche la couverture complète ; une première verrue jaune composée de trois blocs 4 × 4 est ensuite posée mécaniquement en haut à droite.
- Niveau II : l'image composite du niveau I est bien agrandie et encodée pour l'img2img. Une zone rectangulaire à gauche, limitée par le masque de couverture et hors bandeau, est proposée à l'IA ; le reste de l'image précédente est conservé au collage. Une deuxième verrue jaune de cinq blocs est posée mécaniquement à gauche.
- Niveau III : l'image composite du niveau II sert de départ. Une zone distincte en bas à gauche est proposée à l'IA ; la zone II et les verrues précédentes sont protégées. Une troisième verrue jaune de six blocs est posée mécaniquement, puis la passe séparée d'effets extérieurs est appliquée.

Les emplacements des verrues II et III sont d'abord réservés en vert au niveau I. Cela rend l'ajout visible aux niveaux suivants, sous réserve que ces emplacements restent à l'intérieur de la couverture et hors bandeau avec vos masques. Les verrues ajoutées sont des formes fixes, **pas des détails inventés par l'IA**. Les retouches locales IA ne garantissent pas à elles seules une progression réussie ou une texture organique.

`apercu_emplacements_progressifs.png` montre ces emplacements sur la référence d'origine : jaune = I, cyan = II, bleu = III. Les couleurs cyan et bleue servent uniquement au repérage ; les trois verrues finales sont jaunes. **Cet aperçu n'est pas un rendu généré.**

## Avant d'exécuter

1. Ouvrez le seul JSON de ce ZIP dans Comfy. Les sélections de référence et de modèles ont été reprises du workflow précédent, y compris le nom du ControlNet importé, mais il faut vérifier qu'elles existent toujours dans votre environnement.
2. Vérifiez les masques pleins dans **02 couverture**, **03 bandeau**, **04 boucle**, ainsi que **05 pages** et **07 effets**. Si les images ne sont pas chargées, utilisez les PNG `_maskeditor` correspondants fournis dans ce ZIP. Les prototypes sont conçus pour `reference_livre.png` ; avec une autre référence ou des masques modifiés, les positions fixes peuvent être partiellement ou totalement exclues.
3. Dans **Open in MaskEditor**, contrôlez les masques : couverture complète sous le bandeau et la boucle, bandeau plein sous la boucle, boucle pleine, et toutes les pages protégées. Les couches se recouvrent ; elles sont collées couverture → bandeau → boucle.
4. Vérifiez le prix et les modèles avant de lancer. Le nœud 06 de l'ancien contour est conservé mais n'est pas utilisé dans ces collages.

## Déplacer les zones et préserver la grille

Les marques sont créées avec des nœuds natifs `SolidMask` et `MaskComposite`, et ne nécessitent pas d'autres images à charger. Cherchez `Niveau 1/2/3 — verrue segment …` : les tailles `width/height` sont dans les nœuds `SolidMask`, et les positions `x/y` dans les nœuds `MaskComposite`. Les nœuds `Niveau 2 — zone locale` et `Niveau 3 — zone locale` règlent les régions où l'IA peut modifier la couverture. Tout déplacement doit rester sur des multiples de **4 pixels**, à l'intérieur de la couverture et hors pages/bandeau/boucle. Une marque déplacée hors de sa zone ou sur une zone protégée peut être coupée et ne plus assurer de différence visible.

Les zones II et III sont des restrictions d'édition **supplémentaires** ; le grand masque plein de couverture est toujours utilisé pour le niveau I et sert de limite aux zones suivantes. Le bandeau et la boucle sont reposés après la couverture à chaque niveau.

## Limites

Les détails IA sont obtenus en img2img/Canny et mappés sur trois couleurs par seuils. La plage du vert a été élargie mais sa domination visuelle n'est pas garantie. Les formes ajoutées mécaniquement assurent une différence dans les simulations avec les masques fournis ; elles peuvent paraître artificielles. Le modèle ne reçoit pas une instruction géométrique parfaitement exécutoire et le workflow n'effectue pas de contrôle visuel autonome.

La grille 4 × 4 n'est conservée que si référence et masques sont alignés sur cette grille. Les effets extérieurs utilisent toujours une estimation d'alpha par seuil et peuvent être absents, opaques ou coupés au bord. Les pages ne sont protégées que si leur masque est correct. La boucle reprend les pixels de la référence ; le bandeau et la boucle ne sont plus régénérés par l'IA.

Contrôles effectués localement : connexions, sélection des modèles, trois niveaux en chaîne, couleurs distinctes, masques et 50 simulations de collages synthétiques. Les modèles, les images effectivement chargées dans votre Cloud et la qualité du rendu réel restent à valider.
