# Révision des lots 12 à 15 et correction King

Les 8 JSON des lots 12–15 remplacent leurs anciennes versions : les importer séparément. La révision couvre **119 enchantements et 339 niveaux prévus**. `REVUE_119.csv` présente pour chacun l’effet, les couleurs avant/après, la justification et la forme/direction d’aura retenue. 115 auras possèdent une direction et une palette spécifiques ; les quatre qui n’avaient pas d’aura restent sans aura, elles ne sont pas ajoutées arbitrairement. Les niveaux d’activation restent identiques.

## Pourquoi le rendu pouvait se répéter

Les anciens shaders coupaient les auras dans une bande commune de rayon maximal 8 pixels au voisinage du livre ; les motifs distincts dessinés par RD Flow pouvaient ainsi être effacés ou réduits à des fragments similaires. Les shaders revus conservent la forme et l’alpha du sprite source sur la zone transparente hors du livre, sans imposer cette bande ni injecter de motif. Le fondu conserve trois pixels entièrement transparents au bord. L’intensité suit toujours les niveaux ; contrairement à l’ancien shader, le rayon ne progresse plus : c’est surtout l’opacité qui progresse. La forme finale dépend encore de RD Flow, du masquage par le livre et de son emplacement : elle peut être invisible ou différente du prompt.

Le contraste avec la couverture de base continue d’être calculé **avant** l’alpha : il peut éclaircir les couleurs, et ne garantit pas la visibilité après composition ni contre tous les éléments du livre. Les ombres d’origine restent appliquées, notamment sur le ruban. Les familles Utility/Universal Trench et Big/Giant Step conservent leurs générateurs de motifs et sprites partagés ; leur teinte douce, taille et aura restent propres à chaque membre. Les boucles et leurs couleurs initiales dans chaque lot sont inchangées.

## King, lot 8

La couverture kaki de King a été remplacée par un violet royal `#542278` et un ruban or `#F4D05A`. La couronne et le soin restent le sujet ; l’aura est dorée, avec des croix de soin et une bannière asymétrique. `correctif_king_lot_08/king_seul_05_niveaux.json` ne régénère que King ; `lot_08_partie_01_king_corrige.json` contient toute la partie 1 du lot 8 avec cette même correction. **Choisir l’un ou l’autre**, pas les deux si seul King est nécessaire. Les autres livres du lot 8 et ceux du lot 9 n’ont pas été revus ici.

## Import, ressources et limites

Les `LoadImage` conservent leurs noms hachés ; vérifier leur correspondance avec les PNG de `ressources/` avant lancement. L’image de couverture aplatie est indicative. Les liens UI ci-dessous sont estimés et ne garantissent pas la limite ni le coût Cloud.

| Partie | Livres | PNG prévus | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
| `lot_12/lot_12_partie_01.json` | 20 | 54 | 56 | 838 |
| `lot_12/lot_12_partie_02.json` | 10 | 31 | 28 | 462 |
| `lot_13/lot_13_partie_01.json` | 19 | 54 | 55 | 838 |
| `lot_13/lot_13_partie_02.json` | 11 | 31 | 33 | 482 |
| `lot_14/lot_14_partie_01.json` | 19 | 54 | 57 | 838 |
| `lot_14/lot_14_partie_02.json` | 11 | 32 | 33 | 494 |
| `lot_15/lot_15_partie_01.json` | 17 | 53 | 51 | 806 |
| `lot_15/lot_15_partie_02.json` | 12 | 30 | 36 | 480 |

King seul : 5 PNG, 3 générations RD possibles, 70 liens UI estimés.

**Pas de rendu RD Flow, de shader GPU, de job Cloud ni de test en jeu effectué.** Les descriptions sont des intentions, pas une validation visuelle. Commencer par quelques livres représentatifs : la teinte finale, les formes d’auras, l’alpha Minecraft, la correspondance des ressources et le coût réel restent à vérifier. Les images déjà générées ne changent pas sans réexécution.
