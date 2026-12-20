# Géométrie des livres : sprite 2D représentant un volume

Ces indications décrivent la référence **locale** `enchanted_book5-5.jpg`. Elles sont approximatives : la référence est une image JPEG 2D, pas un modèle 3D ni une carte de profondeur. Avant utilisation, il faut vérifier que le nœud 54 de Comfy Cloud charge bien la même image et que les contours des masques lui correspondent.

## Repère commun

Les cinq livres utilisent la même vue oblique, proche d’une vue isométrique. Dans l’image, **x va vers la droite et y vers le bas**. La couverture supérieure est un plan raccourci en perspective : ses directions principales sont des diagonales en escalier qui montent vers la droite et descendent vers la droite. L’épaisseur du livre descend globalement dans l’image.

Le bloc clair des pages se trouve sous la couverture. On distingue une face visible vers le bas/gauche et une autre sur la droite ; elles forment deux faces différentes d’un même bloc épais. Une bande traverse la couverture en diagonale, rejoint une petite boucle vers l’avant/droite, puis continue vers le bas sur la face avant.

Ce sont des repères d’écran, **pas** des directions géographiques ni un calcul de perspective exacte. Les consignes demandent de conserver le point de vue, l’échelle, la continuité des volumes et l’éclairage apparent de la référence. Elles demandent des contours en escaliers et des aplats, sans transformer le sprite en rendu 3D lissé.

## Les six passes

Les plages ci-dessous donnent seulement la boîte englobante approximative des pixels blancs du masque pour le **troisième livre**, sur une case locale de 160 × 160. Ce ne sont pas des rectangles de sélection : les masques ont des formes irrégulières et ont été tracés manuellement sur une grille grossière.

1. **Couverture supérieure** — x ≈ 10–139, y ≈ 20–99. Surface du dessus, vue obliquement. Les nervures, verrues, fissures et changements de matière doivent suivre ses deux diagonales. Les effets autorisés peuvent partir de son bord, dans les limites prévues.
2. **Ruban supérieur** — x ≈ 40–99, y ≈ 30–89. Bande posée sur la couverture, allant globalement du haut/gauche vers le bas/droite, jusqu’à la boucle. Les détails suivent la bande et non les pages.
3. **Boucle** — x ≈ 90–109, y ≈ 80–99. Petite attache sur le ruban, au passage entre le dessus et l’avant du livre. Ses éventuelles facettes restent attachées et lisibles.
4. **Ruban inférieur** — x ≈ 90–109, y ≈ 100–139. Suite de la bande sous la boucle, descendant sur la face avant. Elle doit rester visuellement reliée au ruban supérieur.
5. **Pages avant/gauche** — x ≈ 20–89, y ≈ 80–129. Grande face claire sous la couverture, du côté inférieur/gauche de l’image. Les traits de pages suivent cette face et conservent l’épaisseur du bloc.
6. **Pages droite** — x ≈ 110–149, y ≈ 70–109. Partie claire à droite de la boucle et de la bande avant. Elle appartient au même bloc de pages, mais suit l’autre orientation projetée et garde un contraste lisible avec la face avant.

Les consignes géométriques anglaises effectivement ajoutées dans les nœuds sont également fournies dans `instructions_geometrie_en.json`. Elles complètent, sans les remplacer, les 100 descriptions d’enchantement.

## Effets et limites

Une goutte visqueuse est décrite comme attachée au bord et descendant dans l’image ; une flammèche ou une fumée monte généralement ; les autres mouvements suivent l’enchantement concerné. Ces indications ne créent pas d’animation. Les positions de débordement restent limitées par les masques progressifs et les bandes de séparation.

Chaque passe ne conserve que les pixels de sa zone exacte ; le masque de bruit latent est temporairement élargi pour fournir du contexte. **Le masque ne communique pas automatiquement une signification 3D au modèle** : les textes ajoutés la suggèrent, sans garantie qu’il la comprenne ou que les pixels générés respectent le plan. La composition protège les autres zones à chaque étape, mais ne garantit pas la forme à l’intérieur de la zone retouchée.

Les livres occupent presque toute la hauteur du canevas original de 960 × 160 : les effets au-dessus ou en dessous peuvent être coupés. Aucun masque de séparation original n’a été modifié, et aucune découpe ni aucun redimensionnement final n’ont été ajoutés.
