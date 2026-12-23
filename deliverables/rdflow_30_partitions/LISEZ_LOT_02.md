# Lot 02 — trois workflows pour rester sous la limite Cloud

## Utilisation

Importe et exécute **séparément, dans l’ordre**, les trois JSON de ce ZIP. Chacun est un workflow indépendant. Les trois réunis contiennent les 30 mêmes enchantements et les 142 mêmes sorties de l’ancien lot 02. Les familles ne sont pas séparées entre les parties.

| Partie | JSON | Enchantements | Textures finales | Générations RD Flow | Liens de sortie estimés |
|---|---|---:|---:|---:|---:|
| 01 | `lot_02_partie_01.json` | 10 | 61 | 11 | 747 / 1000 |
| 02 | `lot_02_partie_02.json` | 14 | 65 | 14 | 825 / 1000 |
| 03 | `lot_02_partie_03.json` | 6 | 16 | 6 | 217 / 1000 |

Les estimations comptent **une image par entrée et une image de sortie pour chaque nœud GLSL**, plus chaque PNG enregistré, en supposant batch 1 et le comportement du nœud GLSL consulté. Le maximum estimé est inférieur à 850 pour conserver une marge sous 1 000. C’est un contrôle statique : **les trois jobs n’ont pas été exécutés dans ton Cloud**, et le comptage exact peut dépendre de sa version.

## Qualité et coût

Aucun shader de composition, aucun prompt RD Flow, aucun masque, paramètre de couleur ou de génération n’a été modifié : ces fichiers sont des sous-graphes des deux workflows précédents. Les sprites de famille restent ensemble. Seed **1002 fixe**, RD Flow 64, batch 1, 16 étapes, sorties PNG **64 × 64** uniquement. Les auras en transparence et leur progression restent celles de la version précédente.

Les trois parties de ce lot représentent au total **31 générations RD Flow potentiellement payantes**, comme auparavant. En revanche, des jobs séparés peuvent entraîner plusieurs démarrages ou chargements de modèle : vérifie le coût Cloud avant chaque exécution. Les fichiers déjà produits lors d’un essai précédent ne sont pas effacés. Une nouvelle génération peut varier selon l’environnement ; aucune qualité visuelle n’a été vérifiée ici.

## Images d’entrée

Les quatre PNG du ZIP sont les mêmes ressources que précédemment : référence du livre, couverture à plat et deux atlas RGB de masques. Les noms hachés présents dans ton JSON d’origine sont conservés. Si Cloud ne retrouve pas les images, recharge les quatre PNG puis sélectionne-les dans les nœuds `LoadImage` correspondants. L’identité des ressources jointes avec tes fichiers Cloud hachés n’a pas été prouvée.

## Contenu détaillé

### Partie 01 — `lot_02_partie_01.json`

10 enchantements · 61 textures finales · 11 générations RD Flow · environ 747 liens de sortie.

- `bloodthirst`
- `bloodthirsty`
- `blood_drinkers_edge`
- `blood_pact`
- `blood_transfusion`
- `blood_edge`
- `wither_edge`
- `wither_blade`
- `minor_crit_rate`
- `crit_rate`

### Partie 02 — `lot_02_partie_02.json`

14 enchantements · 65 textures finales · 14 générations RD Flow · environ 825 liens de sortie.

- `minor_dive_strike`
- `dive_strike`
- `meteoric_slam`
- `sweeping_enhancement`
- `reinforced_sweeping`
- `annihilating_sweep`
- `sweeping_fire`
- `fiery_sweep`
- `sweeping_burn_slash`
- `unbreakable`
- `soul_bound`
- `beheading`
- `decapitation`
- `guillotine`

### Partie 03 — `lot_02_partie_03.json`

6 enchantements · 16 textures finales · 6 générations RD Flow · environ 217 liens de sortie.

- `army_summon`
- `summon_army`
- `shadow_hunt`
- `plunder_wealth`
- `weakness_wound`
- `weakness_trauma`

## Vérifications

Les graphes ont été contrôlés hors ligne : liaisons, noms des sorties, seed, paramètres des générateurs, shaders identiques aux originaux, couverture des 30 enchantements et familles regroupées. La syntaxe des shaders a été vérifiée après adaptation GLSL ES 3.10. **Aucun rendu ni décompte réel des liens dans Comfy Cloud n’a été effectué.**
