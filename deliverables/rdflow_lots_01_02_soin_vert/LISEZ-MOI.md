# Lots 1 et 2 — revue des emblèmes et auras

Les 7 JSON sont à importer **séparément** dans ComfyUI, à la place des anciennes parties. `REVUE_60.md` et `REVUE_60.csv` documentent l’effet et la décision pour chacun des 60 enchantements, avec les couleurs avant/après et les niveaux réellement présents.

## Ce qui change

- Les 42 bases d’emblèmes et leurs 42 petits motifs ont été réexaminés selon les mécaniques ; les membres de chaque famille conservent le même générateur et le même prompt de base. Par exemple, Blood Transfusion donne la vie à la cible ; Bloodthirst la récupère vers le porteur.
- Les 27 auras existantes ont chacune une direction d’énergie propre : filaments de vent, brume toxique, rayons sacrés, lumière coupante, sève, etc. Les enchantements sans aura restent sans aura ; les niveaux d’activation existants ne changent pas.
- Les copies répétées des petits motifs ont été limitées à une par niveau pour limiter l’encombrement. Les ombres originales restent actives, y compris sur le ruban. Les couleurs ont été revues en fonction des effets ; les boucles existantes ne changent pas.
- L’ancien shader découpait les auras dans une bande proche du livre. La révision conserve plutôt la forme et l’alpha de l’image générée hors du livre, avec trois pixels transparents aux bords. L’opacité progresse selon les niveaux mais l’ancien rayon de croissance n’est plus appliqué. Le contraste avec la couleur de base de la couverture est calculé avant alpha ; il ne garantit pas le contraste sur tous les fonds et peut éclaircir les teintes.

## Correctif Blood Transfusion

Le coup annule ses dégâts et soigne la créature touchée. Selon la demande, la couverture est vert clair `#C5F2C8`, le ruban blanc `#FAFFFA` et l’emblème est une croix de soin verte. Les petits motifs et l’aura portent aussi des croix vertes ; la lueur est verte et blanche, sans sang rouge. L’aura reste active aux niveaux 5 à 10 comme avant.

Pour régénérer uniquement ces 10 textures, importer `correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json` et utiliser les ressources fournies. La partie complète `lot_02/lot_02_partie_01.json` contient elle aussi le correctif : choisir la partie complète **ou** le JSON isolé, inutile de lancer les deux pour Blood Transfusion. Le générateur peut ne pas respecter les prompts ; aucun rendu n’a été vérifié.

## Niveaux manquants

Ces fichiers contiennent **les mêmes 321 niveaux que la source**, pas les 441 niveaux déclarés : Advanced Sharpness 10/25, Ultra 10/15, Extreme 10/20 et Supreme 10/100. Les 120 niveaux manquants ne sont pas créés dans cette revue.

## Parties

| Partie | PNG prévus | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_01/lot_01_partie_01.json` | 42 | 37 | 644 |
| `lot_01/lot_01_partie_02.json` | 70 | 5 | 850 |
| `lot_01/lot_01_partie_03.json` | 64 | 13 | 828 |
| `lot_01/lot_01_partie_04.json` | 3 | 2 | 46 |
| `lot_02/lot_02_partie_01.json` | 61 | 20 | 792 |
| `lot_02/lot_02_partie_02.json` | 55 | 21 | 740 |
| `lot_02/lot_02_partie_03.json` | 26 | 13 | 372 |

Les `LoadImage` gardent les noms hachés : vérifier leur correspondance avec les images de `ressources/`. Les estimations UI ne garantissent ni le coût ni la réussite Cloud.

**Aucun rendu RD Flow, shader GPU, job Cloud ou test Minecraft réel n’a été effectué.** Les prompts et les formes d’énergie sont des intentions : le modèle peut dessiner un autre objet, perdre des détails à la projection ou donner une aura peu visible. Le contraste après alpha et l’apparence sur les fonds Minecraft restent à vérifier. Il est conseillé de tester d’abord quelques enchantements, sans lancer la totalité à l’aveugle ; les images existantes ne changent pas sans réexécution.
