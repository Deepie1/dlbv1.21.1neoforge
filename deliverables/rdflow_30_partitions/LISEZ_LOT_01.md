# Lot 01 — trois workflows pour rester sous la limite Cloud

## Utilisation

Importe et exécute **séparément, dans l’ordre**, les trois JSON de ce ZIP. Chacun est un workflow indépendant. Les trois réunis contiennent les 30 mêmes enchantements et les 179 mêmes sorties de l’ancien lot 01. Les familles ne sont pas séparées entre les parties.

| Partie | JSON | Enchantements | Textures finales | Générations RD Flow | Liens de sortie estimés |
|---|---|---:|---:|---:|---:|
| 01 | `lot_01_partie_01.json` | 14 | 42 | 23 | 574 / 1000 |
| 02 | `lot_01_partie_02.json` | 7 | 70 | 4 | 845 / 1000 |
| 03 | `lot_01_partie_03.json` | 9 | 67 | 8 | 839 / 1000 |

Les estimations comptent **une image par entrée et une image de sortie pour chaque nœud GLSL**, plus chaque PNG enregistré, en supposant batch 1 et le comportement du nœud GLSL consulté. Le maximum estimé est inférieur à 850 pour conserver une marge sous 1 000. C’est un contrôle statique : **les trois jobs n’ont pas été exécutés dans ton Cloud**, et le comptage exact peut dépendre de sa version.

## Qualité et coût

Aucun shader de composition, aucun prompt RD Flow, aucun masque, paramètre de couleur ou de génération n’a été modifié : ces fichiers sont des sous-graphes des deux workflows précédents. Les sprites de famille restent ensemble. Seed **1002 fixe**, RD Flow 64, batch 1, 16 étapes, sorties PNG **64 × 64** uniquement. Les auras en transparence et leur progression restent celles de la version précédente.

Les trois parties de ce lot représentent au total **35 générations RD Flow potentiellement payantes**, comme auparavant. En revanche, des jobs séparés peuvent entraîner plusieurs démarrages ou chargements de modèle : vérifie le coût Cloud avant chaque exécution. Les fichiers déjà produits lors d’un essai précédent ne sont pas effacés. Une nouvelle génération peut varier selon l’environnement ; aucune qualité visuelle n’a été vérifiée ici.

## Images d’entrée

Les quatre PNG du ZIP sont les mêmes ressources que précédemment : référence du livre, couverture à plat et deux atlas RGB de masques. Les noms hachés présents dans ton JSON d’origine sont conservés. Si Cloud ne retrouve pas les images, recharge les quatre PNG puis sélectionne-les dans les nœuds `LoadImage` correspondants. L’identité des ressources jointes avec tes fichiers Cloud hachés n’a pas été prouvée.

## Contenu détaillé

### Partie 01 — `lot_01_partie_01.json`

14 enchantements · 42 textures finales · 23 générations RD Flow · environ 574 liens de sortie.

- `feigenbaum_cascade`
- `sandpile_critical`
- `titan_grasp`
- `miasma_shroud`
- `plague_nova`
- `eclipse_veil`
- `null_rift`
- `horizon_gate`
- `chain_collapse`
- `sandstorm_dune`
- `tempest`
- `thorn_maw`
- `verdant_sap_bloom`
- `wildwood_awakening`

### Partie 02 — `lot_01_partie_02.json`

7 enchantements · 70 textures finales · 4 générations RD Flow · environ 845 liens de sortie.

- `sharp_edge`
- `reinforced_sharpness`
- `sharpened_sharpness`
- `advanced_sharpness`
- `ultra_sharpness`
- `extreme_sharpness`
- `supreme_sharpness`

### Partie 03 — `lot_01_partie_03.json`

9 enchantements · 67 textures finales · 8 générations RD Flow · environ 839 liens de sortie.

- `promising_blade`
- `giant_slayer`
- `titan_slayer`
- `swift_strike`
- `extension`
- `cursed_blade`
- `battle_hardened`
- `new_edge`
- `combo_slash`

## Vérifications

Les graphes ont été contrôlés hors ligne : liaisons, noms des sorties, seed, paramètres des générateurs, shaders identiques aux originaux, couverture des 30 enchantements et familles regroupées. La syntaxe des shaders a été vérifiée après adaptation GLSL ES 3.10. **Aucun rendu ni décompte réel des liens dans Comfy Cloud n’a été effectué.**
