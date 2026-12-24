# Lots 1 à 11 — deuxième revue des symboles

Cette archive contient les 26 JSON mis à jour et les ressources communes. Importez chaque partie séparément dans ComfyUI, en remplacement des versions précédentes ; ne fusionnez pas les workflows.

## Revue des effets

Les 330 effets ont été comparés au sujet demandé dans le générateur réellement relié au livre. 105 entrées (97 bases de génération, les familles partageant leurs bases) ont reçu un nouveau sujet ; les autres restent à tester et ne sont pas déclarées visuellement réussies. `REVUE_330.csv` montre, pour chaque enchantement, l'effet source, les sujets avant/après, la décision et les réglages de couleur. `DECISIONS.md` explique les corrections ciblées.

Inverted Arrows conserve la flèche Minecraft complète devant le grand symbole de demi-tour rouge-orange déjà demandé. Exemples supplémentaires : racines qui retiennent une cible pour Thorn Maw ; soldats et bannière pour Army Summon ; volée parallèle pour Toy ; houe Minecraft en L pour les deux Sickle.

## Couleurs et limites

Les shaders de famille recoloraient jusqu'à 75 % de tous les pixels du motif, puis les assombrissaient : les couleurs naturelles promises par les prompts pouvaient donc disparaître. Pour 39 membres dont la teinte était active (174 compositions de niveau), le mélange est réduit à 20 % et l'assombrissement supplémentaire retiré. La forme et le générateur commun restent partagés ; la couleur personnalisée, la taille et les effets peuvent toujours différencier les paliers. Supreme Sharpness conserve son traitement doré spécifique. La couleur finale dépend toujours du sprite généré, de la projection et des ombres : elle n'est pas garantie visuellement.

Ombres du ruban et shaders d'aura inchangés. Pas de rendu RD Flow, de shader GPU, de job Cloud ni de test Minecraft pour cette révision. La lisibilité des motifs et le contraste après projection doivent être vérifiés sur des rendus réels. Les images déjà produites ne changent pas : les workflows doivent être réexécutés, avec un coût éventuel.

**Lot 1 :** Advanced, Ultra, Extreme et Supreme Sharpness restent plafonnés à 10 niveaux dans les fichiers publiés, contre 25, 15, 20 et 100 déclarés. Les 120 niveaux manquants ne sont pas ajoutés ici.

Les `LoadImage` conservent les noms hachés ; vérifier la correspondance des ressources et le coût Cloud. La couverture aplatie est indicative et n'est pas une entrée du calcul.

| Lot | JSON | PNG prévus | Générations RD possibles |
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

## Parties et budgets UI estimés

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
