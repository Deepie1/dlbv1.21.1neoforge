# Contraste des auras et style des outils

## Auras

Pour les 139 niveaux actifs, le shader lit le réglage de couleur de couverture réel, au moyen de 139 nouvelles connexions INT depuis le nœud de couverture existant. Aucun nœud de génération ou de sortie d'image n'a été ajouté ; les palettes et prompts d'aura restent inchangés.

La clarté calculée est une moyenne pondérée de RVB encodé (0,2126 R + 0,7152 V + 0,0722 B), pas un ratio WCAG. Si elle est au plus 0,70, chaque couleur d'aura est éclaircie seulement si nécessaire pour dépasser celle de la couverture d'au moins 0,26 ; sinon, elle est assombrie d'au moins 0,26. Les 46 couleurs de couverture livrées sont en dessous du seuil : ces auras sont donc éclaircies. Quand la couverture est réglée sur l'original (16777216), l'estimation vient du pixel central du livre, qui peut contenir un motif.

Cette garantie porte sur la couleur RVB du pixel d'aura avant composition, par rapport à la couleur de base de la couverture, pas sur chaque partie ombrée, le ruban, les pages, ni sur sa couleur apparente après transparence et arrière-plan. Le fondu et la marge de 3 pixels sans aura sont conservés. Un sprite vide ou caché reste invisible ; Minecraft peut seuiller l'alpha. Les tons peuvent être éclaircis de façon sensible pour atteindre le contraste.

## Épées et outils

Les 21 bases de logos et 6 bases de petits motifs ci-dessous ont reçu une consigne ciblée pour un dessin un peu plus épais, carré et lisible, dans un style pixel art Minecraft. Les membres d'une famille continuent à partager le même prompt, sprite et seed ; ce sont des intentions, pas des géométries garanties.

### Logos

- `sharp_edge`, `reinforced_sharpness`, `sharpened_sharpness`, `advanced_sharpness`, `ultra_sharpness`, `extreme_sharpness`, `supreme_sharpness`
- `swift_strike`
- `extension`
- `cursed_blade`
- `new_edge`
- `wither_edge`, `wither_blade`
- `beheading`
- `decapitation`
- `brutal`
- `sighing_strike`
- `heavy_slow_hit`
- `duelists_mastery`
- `sweeping_strike`
- `peerless`
- `vein_miner`, `extracting`
- `shovel_halberd`
- `heavy_hit`
- `shovel_blade`
- `scooping`
- `snow_remover`
- `disarm`

### Petits motifs

- `extension`
- `cursed_blade`
- `beheading`
- `tree_felling`, `lumberjack`
- `shovel_halberd`
- `disarm`


## Correction Supreme Sharpness

Contrôle supplémentaire : malgré la notice précédente, l'épée Supreme partageait le sprite argenté et ne recevait qu'un assombrissement, sans recoloration dorée. Les 10 compositions Supreme recolorent désormais ce même sprite en or, en conservant son alpha, ses détails de clarté et sa forme partagée. Cette correction ne modifie ni masque, ombre, placement ou niveau.

## Validation et limites

Comparaison des graphes, calculs de contraste et simulations sur masques locaux uniquement ; compilation syntaxique séparée après adaptation GLSL ES 3.10. Aucun rendu RD Flow ou GPU, job Cloud, test en jeu ou validation visuelle. La qualité réelle, la transparence affichée, le coût et le comptage Cloud restent inconnus.
