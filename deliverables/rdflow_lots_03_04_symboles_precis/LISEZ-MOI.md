# Lots 3 et 4 — symboles précis et simplifiés

Cinq workflows à importer séparément, en remplacement de la revue précédente. Les 60 enchantements et 205 niveaux sont conservés ; `REVUE_60.md` et `.csv` décrivent chaque nouveau motif et ce qu’il ne montre pas. Le prompt est en anglais dans le nœud de génération RD. Les instructions demandent une composition simple, des formes épaisses et un style équivalent à une grille 16 × 16 agrandie à 64 × 64 ; le modèle peut ne pas suivre ces instructions.

Le petit motif satellite a été retiré de la **composition visible** de chaque niveau pour éviter d’ajouter une troisième forme ; ses anciens nœuds restent connectés par compatibilité, et peuvent donc encore entraîner une génération RD et son coût. Aucune aura, couleur, taille de logo, famille, niveau, raccordement ou équation d’ombre n’a été changé ; les auras transparentes de la révision précédente restent en place.

## Images à associer aux trois LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds : les anciens noms hachés ne correspondent pas nécessairement à votre session. `couverture_aplatie_64_estimee.png` est une référence non requise.

## Étude Food Power Strike

`etude_synthetique_food_power_strike/food_power_strike_etude_16px.png` est un **dessin manuel synthétique**, non produit par RD, qui illustre pilon à gauche et épée à droite. Le fichier `...projection_dessin_cpu_-4.png` est une **approximation CPU** de sa projection sans petit satellite ; elle ne simule ni les choix de RD ni tous les détails de ComfyUI et ne prouve pas la lisibilité du résultat réel. On constate notamment que l’os peut se perdre près du ruban. Aucun autre enchantement n’a d’image testée ici.

## Parties

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_03/lot_03_partie_01.json` | 54 | 35 | 808 |
| `lot_03/lot_03_partie_02.json` | 59 | 27 | 828 |
| `lot_03/lot_03_partie_03.json` | 8 | 2 | 106 |
| `lot_04/lot_04_partie_01.json` | 54 | 41 | 838 |
| `lot_04/lot_04_partie_02.json` | 30 | 23 | 460 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test Minecraft n’a été exécuté.** Des éléments peuvent disparaître, le ruban ou la boucle masquer une partie du motif, et l’aura générée être opaque ou mal formée malgré le prompt. Les couleurs d’une famille peuvent aussi teinter les motifs. L’exemple CPU n’est pas une validation esthétique de tous les livres ; tester quelques familles et niveaux réellement avant de lancer tout le lot.
