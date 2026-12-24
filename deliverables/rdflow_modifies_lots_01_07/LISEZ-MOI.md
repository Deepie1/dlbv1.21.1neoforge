# Enchantements modifiés — lots 01 à 07

Sélection exacte du dernier message : 95 enchantements, dont 79 avec un nouveau sujet et 28 avec une teinte de famille atténuée ; certains figurent dans les deux catégories. Les 16 corrections de teinte seules sont bien incluses. `LISTE_95.json` les détaille. `inverted_arrows` (202) n’en fait pas partie : il avait été modifié lors de la révision précédente, pas dans le dernier message.

`workflow_unique_tous_modifies_01_07.json` est le JSON unique demandé : **337 PNG prévus, 194 générations RD possibles et 4824 liens UI estimés**. Cette estimation dépasse le budget Cloud de 1000 : ne pas le lancer sur Cloud sans vérifier la limite ; il est fourni pour un environnement capable de charger ce volume, sans garantie d'exécution.

Le dossier `parties_cloud/` contient la même sélection découpée en 8 JSON aux budgets conservateurs de 850 liens UI estimés maximum. Les importer et exécuter **séparément**. Les générations, effets, shaders et noms de sortie sont repris des workflows les plus récents ; les familles partagent toujours leurs bases à l'intérieur de leur partie. Les compteurs sont des estimations, pas un résultat Cloud garanti.

| Fichier | Enchantements | PNG | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
| `modifies_01_07_partie_01.json` | 13 | 39 | 35 | 598 |
| `modifies_01_07_partie_02.json` | 6 | 37 | 9 | 484 |
| `modifies_01_07_partie_03.json` | 7 | 41 | 11 | 522 |
| `modifies_01_07_partie_04.json` | 12 | 50 | 19 | 670 |
| `modifies_01_07_partie_05.json` | 15 | 51 | 29 | 752 |
| `modifies_01_07_partie_06.json` | 14 | 42 | 27 | 624 |
| `modifies_01_07_partie_07.json` | 19 | 56 | 42 | 847 |
| `modifies_01_07_partie_08.json` | 9 | 21 | 22 | 327 |

Les `LoadImage` gardent leurs noms hachés : vérifier leur correspondance avec `ressources/` ; la couverture aplatie est une référence indicative. Les anciens PNG ne changent pas sans réexécution, qui peut être payante. Aucun rendu RD Flow, shader GPU, job Cloud ni test Minecraft n'a été réalisé pour cette extraction ; qualité et coût réels restent inconnus.
