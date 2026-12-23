# Lot 01 — auras variées, trois workflows

## Utilisation

Importe et exécute **séparément, dans l’ordre**, les trois JSON de ce ZIP. Chacun est un workflow indépendant. Les trois réunis contiennent les 30 mêmes enchantements et les 179 mêmes sorties de l’ancien lot 01. Les familles ne sont pas séparées entre les parties.

| Partie | JSON | Enchantements | Textures finales | Générations RD Flow | Liens de sortie estimés |
|---|---|---:|---:|---:|---:|
| 01 | `lot_01_partie_01.json` | 14 | 42 | 23 | 574 / 1000 |
| 02 | `lot_01_partie_02.json` | 7 | 70 | 4 | 845 / 1000 |
| 03 | `lot_01_partie_03.json` | 9 | 67 | 8 | 839 / 1000 |

Les estimations comptent **une image par entrée et une image de sortie pour chaque nœud GLSL**, plus chaque PNG enregistré, en supposant batch 1 et le comportement du nœud GLSL consulté. Le maximum estimé est inférieur à 850 pour conserver une marge sous 1 000. C’est un contrôle statique : **les trois jobs n’ont pas été exécutés dans ton Cloud**, et le comptage exact peut dépendre de sa version.

## Auras et qualité

Les prompts et les shaders de composition des auras ont été modifiés pour proposer des silhouettes et des directions distinctes : fumée, croissant, rayons, bandes de vent, flammes, vrilles, impacts, etc. Le profil et le placement varient aussi au fil des niveaux où l’aura est active. Certains enchantements gardent volontairement une aura tardive ou aucune aura. Ce sont des **images fixes** : le mouvement est suggéré, pas animé.

Les autres paramètres, le nombre de générations, les familles, les niveaux, les masques et les sorties sont conservés par rapport à la version partitionnée précédente. Seed **1002 fixe**, RD Flow 64, batch 1, 16 étapes, uniquement des textures finales PNG **64 × 64**. Des aperçus techniques internes peuvent néanmoins être produits par les nœuds GLSL. L’échantillonnage nearest peut faire perdre de petits détails.

La variation a été vérifiée sur des données synthétiques, pas sur les sprites RD Flow réels. Une aura peut rester discrète ou disparaître si son sprite généré ne recouvre pas la zone extérieure du livre ; les silhouettes, les couleurs et la progression ne sont pas garanties sans rendu. La référence de couverture redressée est approximative (195 cases sur 256 observées, 61 estimées).

## Coût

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

Les graphes ont été contrôlés hors ligne : liaisons, sorties, seed, paramètres, familles et 30 enchantements. Les modifications par rapport aux anciens graphes se limitent aux prompts et shaders d’aura. Les partitions préservent tous les calculs des nouveaux graphes complets. Les profils ont été comparés sur un sprite synthétique ; la syntaxe des shaders a été vérifiée après adaptation GLSL ES 3.10, pas sur le GPU Cloud. **Aucun rendu ni décompte réel des liens dans Comfy Cloud n’a été effectué.**
