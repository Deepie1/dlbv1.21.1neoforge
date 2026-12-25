# Mécaniques et auras — informations conservées

Les douze auras ne sont pas modifiées dans cette révision ; `REVUE_60.csv` reprend leur description et les niveaux concernés.

## Points de mécanique à ne pas confondre

- `sluggish_weakness` : le code actuellement publié empile lenteur et fatigue de minage ; il ne montre pas l’écrasement au troisième coup annoncé par l’ancienne description.
- `desperate_kill` : dans la portion de gestion des coups inspectée, le bonus se déclenche à 35 % de vie ou moins ; l’ancienne description donne un autre barème.
- `food_power_strike` : dans cette portion du code, le seuil est 18 points de faim et non une augmentation continûment proportionnelle.
- `devour` : le code comporte également un soin au coup, en plus du volet à l’élimination ; le motif montre le retour de vie.
- `sweeping_slash` : un dégât retardé de saignement est programmé pour les cibles voisines ; `sweeping_strike` leur applique une lenteur.
- `lumberjack` et `tree_felling`, ainsi que `vein_miner` et `extracting`, sont des familles déclarées dans `CustomEnchantment` : le générateur et le prompt du grand motif restent communs à chaque paire ; tailles, couleurs et nombre de petits motifs varient. Les détails d’effet restent difficiles à distinguer sur le seul emblème partagé.
- Les enchantements élémentaires 112–120 sont traités dans `ElementalEnchantEffects.onElementalHit` avec des chances de déclenchement : le dessin illustre l’effet possible, pas une activation garantie. Le code de `bloodletting_bolt` applique Wither et soigne légèrement le joueur : la goutte est une représentation du nom et non une preuve d’un système de saignement distinct.

Ces constats sont des lectures statiques des blocs inspectés, pas des tests en jeu ; le code du mod n’a pas été modifié.
