# Lots 3 et 4 — revue des symboles et auras

Importer séparément les cinq JSON des dossiers `lot_03` et `lot_04`. Dans chaque workflow, réassocier les trois LoadImage aux fichiers du dossier `ressources` :

- `01 — Livre original` → `reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `masques_pages_ombres_aura.png`.

Les noms hachés visibles dans les JSON viennent de l’ancienne session : recharger les images et sélectionner les fichiers ci-dessus dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée. `REVUE_60.md` décrit chaque enchantement, `REVUE_60.csv` les anciens et nouveaux briefs.

Les deux familles déclarées conservent le même générateur et prompt de base : Tree Felling / Lumberjack et Vein Miner / Extracting. Les petits motifs répétés ont été réduits à un par niveau, sauf au maximum deux pour les paliers supérieurs de ces deux familles. Les couleurs de quatre livres ont été adaptées à l’effet. Tous les niveaux déjà présents sont conservés.

Les douze auras existantes ont des directions individualisées, avec alpha et transparence aux bords ; leurs niveaux d’activation ne changent pas. Le shader ne les découpe plus en bande étroite près du livre : il conserve leur alpha hors du livre et applique un fondu sur les bords. **La distance de croissance précédente disparaît : l’opacité reste progressive selon les niveaux, pas l’étendue.** Le contraste est calculé par rapport à la couleur de couverture avant alpha et ne garantit pas un contraste perceptif après composition. Les ombres restent actives, y compris sur le ruban.

| Partie | PNG | Générateurs RD | Liens UI estimés |
|---|---:|---:|---:|
| `lot_03/lot_03_partie_01.json` | 54 | 35 | 808 |
| `lot_03/lot_03_partie_02.json` | 59 | 27 | 828 |
| `lot_03/lot_03_partie_03.json` | 8 | 2 | 106 |
| `lot_04/lot_04_partie_01.json` | 54 | 41 | 838 |
| `lot_04/lot_04_partie_02.json` | 30 | 23 | 460 |

Les estimations UI ne garantissent ni le coût ni le fonctionnement Cloud. Le générateur est libre d’ignorer une partie des consignes ou de produire un fond opaque. La projection sur le livre peut cacher les petits détails. Aucune image RD, exécution GPU, Cloud ou test Minecraft n’a été réalisée ; ni la lisibilité ni l’esthétique ni le contraste réel ne sont certifiés. Essayer d’abord quelques niveaux (une aura, un symbole et une famille), puis ajuster selon les vrais rendus.
