# Lots 1 à 11 — concepts revus pour leur lisibilité

Ces 26 JSON remplacent les anciennes parties : **importer chaque JSON séparément**, sans fusionner ni exécuter les anciennes versions en parallèle. `AUDIT_330.csv` réunit les effets source, les concepts conservés ou corrigés et les prompts avant/après. `CORRECTIONS.md` explique les corrections ciblées.

Pour Inverted Arrows : flèche Minecraft gris/bois/blanc devant un grand symbole rouge-orange de demi-tour vers la gauche ; couverture bleu-gris et bandeau beige au lieu du violet arbitraire. Les petits motifs satellites sont masqués pour dégager la couverture ; leur générateur reste connecté et peut donc toujours être facturé. Ce sont des consignes, pas une image déjà produite.

Les trois améliorations de vol de vie Bloodthirst / Bloodthirsty / Blood-Drinker's Edge conservent leur base commune. Blood Pact (dépense de vie), Blood Transfusion (soigne la cible) et Blood Edge (vol de vie + poison) ont leurs propres générateurs : ce ne sont pas les mêmes effets ni les trois paliers enregistrés de la famille. Cela ajoute six générations RD possibles au lot 2. Leurs couleurs de sprite ne sont plus écrasées par l'ancienne teinte commune.

Les auras existantes, leurs masques, le fondu, la marge transparente et les ombres, y compris sur le ruban, sont conservés. Leur contraste est calculé avant transparence, pas garanti sur tous les fonds. Les prompts ne garantissent pas que RD Flow dessine correctement les symboles ni qu'ils soient visibles après projection sur le livre.

**Ancienne limite du lot 1 inchangée :** Advanced Sharpness, Ultra Sharpness, Extreme Sharpness et Supreme Sharpness s'arrêtent à 10 niveaux dans les JSON, contre 25, 15, 20 et 100 déclarés. Les 120 niveaux manquants ne sont pas ajoutés ici.

Les `LoadImage` gardent leurs noms hachés ; vérifier les ressources et, au besoin, sélectionner les fichiers dans `ressources/`. `couverture_aplatie_64_estimee.png` est indicative, pas une entrée du calcul. Vérifier le coût et la compatibilité Cloud avant lancement. Aucun rendu RD Flow, GPU, Cloud ou Minecraft n'a été effectué pour cette révision.

| Lot | Parties | PNG prévus | Générations RD possibles |
|---|---:|---:|---:|
| 01 | 4 | 179 | 57 |
| 02 | 3 | 142 | 54 |
| 03 | 3 | 121 | 64 |
| 04 | 2 | 84 | 64 |
| 05 | 2 | 72 | 63 |
| 06 | 2 | 95 | 59 |
| 07 | 2 | 77 | 69 |
| 08 | 2 | 95 | 68 |
| 09 | 2 | 94 | 68 |
| 10 | 2 | 68 | 82 |
| 11 | 2 | 78 | 84 |

## Parties et liens UI estimés

- `lot_01/lot_01_partie_01.json` : 42 PNG, 37 générations, 644 liens UI estimés.
- `lot_01/lot_01_partie_02.json` : 70 PNG, 5 générations, 850 liens UI estimés.
- `lot_01/lot_01_partie_03.json` : 64 PNG, 13 générations, 828 liens UI estimés.
- `lot_01/lot_01_partie_04.json` : 3 PNG, 2 générations, 46 liens UI estimés.
- `lot_02/lot_02_partie_01.json` : 61 PNG, 20 générations, 792 liens UI estimés.
- `lot_02/lot_02_partie_02.json` : 55 PNG, 21 générations, 740 liens UI estimés.
- `lot_02/lot_02_partie_03.json` : 26 PNG, 13 générations, 372 liens UI estimés.
- `lot_03/lot_03_partie_01.json` : 54 PNG, 35 générations, 808 liens UI estimés.
- `lot_03/lot_03_partie_02.json` : 59 PNG, 27 générations, 828 liens UI estimés.
- `lot_03/lot_03_partie_03.json` : 8 PNG, 2 générations, 106 liens UI estimés.
- `lot_04/lot_04_partie_01.json` : 54 PNG, 41 générations, 838 liens UI estimés.
- `lot_04/lot_04_partie_02.json` : 30 PNG, 23 générations, 460 liens UI estimés.
- `lot_05/lot_05_partie_01.json` : 51 PNG, 48 générations, 832 liens UI estimés.
- `lot_05/lot_05_partie_02.json` : 21 PNG, 15 générations, 312 liens UI estimés.
- `lot_06/lot_06_partie_01.json` : 59 PNG, 32 générations, 848 liens UI estimés.
- `lot_06/lot_06_partie_02.json` : 36 PNG, 27 générations, 507 liens UI estimés.
- `lot_07/lot_07_partie_01.json` : 54 PNG, 54 générations, 838 liens UI estimés.
- `lot_07/lot_07_partie_02.json` : 23 PNG, 15 générations, 336 liens UI estimés.
- `lot_08/lot_08_partie_01.json` : 52 PNG, 51 générations, 819 liens UI estimés.
- `lot_08/lot_08_partie_02.json` : 43 PNG, 17 générations, 581 liens UI estimés.
- `lot_09/lot_09_partie_01.json` : 57 PNG, 45 générations, 844 liens UI estimés.
- `lot_09/lot_09_partie_02.json` : 37 PNG, 23 générations, 529 liens UI estimés.
- `lot_10/lot_10_partie_01.json` : 52 PNG, 60 générations, 824 liens UI estimés.
- `lot_10/lot_10_partie_02.json` : 16 PNG, 22 générations, 262 liens UI estimés.
- `lot_11/lot_11_partie_01.json` : 47 PNG, 70 générations, 804 liens UI estimés.
- `lot_11/lot_11_partie_02.json` : 31 PNG, 14 générations, 412 liens UI estimés.
