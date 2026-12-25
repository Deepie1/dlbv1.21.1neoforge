# Lots 1 et 2 — symboles précis et simplifiés

Importer séparément les sept JSON `lot_01` et `lot_02`, en remplacement de la revue précédente. `REVUE_60.md` et `.csv` présentent pour chaque enchantement le motif prévu et ce qu’il ne montre pas ; les prompts des générateurs sont en anglais. Les formes demandées sont épaisses et limitées, avec un style équivalent à une grille 16 × 16 agrandie à 64 × 64 : le modèle reste libre de ne pas respecter ces consignes.

Les générateurs principaux déjà partagés restent communs. Les petits motifs satellites ont été retirés de la **composition visible** pour éviter des objets supplémentaires ; leurs nœuds restent connectés par compatibilité et peuvent encore entraîner un coût de génération. Les 27 auras, leurs niveaux, les couleurs, tailles, raccordements et équations d’ombres — y compris sur le ruban — sont conservés.

## Blood Transfusion

La couverture reste vert clair `#C5F2C8`, le ruban blanc `#FAFFFA`, et le grand motif est une croix verte ; le code annule les dégâts et soigne la cible touchée. Pour ne générer que ses dix niveaux, importer `correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json` **ou** la partie complète `lot_02/lot_02_partie_01.json`, pas les deux pour la même sortie. L’aura conserve ses croix vertes aux niveaux 5–10.

## Niveaux manquants

Les fichiers ont **321 niveaux sur 441 déclarés** : Advanced Sharpness 10/25, Ultra 10/15, Extreme 10/20 et Supreme 10/100. Les **120 niveaux absents** ne sont pas créés par cette revue.

## Images à associer aux LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds ; les noms hachés peuvent provenir d’une ancienne session. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_01/lot_01_partie_01.json` | 42 | 37 | 644 |
| `lot_01/lot_01_partie_02.json` | 70 | 5 | 850 |
| `lot_01/lot_01_partie_03.json` | 64 | 13 | 828 |
| `lot_01/lot_01_partie_04.json` | 3 | 2 | 46 |
| `lot_02/lot_02_partie_01.json` | 61 | 20 | 792 |
| `lot_02/lot_02_partie_02.json` | 55 | 21 | 740 |
| `lot_02/lot_02_partie_03.json` | 26 | 13 | 372 |

Aucun rendu RD Flow, exécution GPU, job Cloud ou test Minecraft n’a été effectué : la lisibilité des motifs, la forme des auras et leur contraste réel ne sont pas validés. Le ruban et la boucle peuvent masquer une partie d’un motif ; le modèle peut produire d’autres détails ou un fond opaque. Les estimations UI ne garantissent ni le coût ni l’exécution. Tester quelques livres et niveaux avant un lancement complet.
