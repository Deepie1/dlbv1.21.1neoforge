# Retouche des livres — directions de matière individualisées

## Le fichier à ouvrir

Importe dans Comfy Cloud **`workflow_livres_masques_et_matieres_individualisees.json`** comme workflow, pas comme image. Ce JSON est dérivé du fichier que tu as fourni : `workflow_100_livres_masques_a_charger1.json` (SHA-256 : `c63ef53b3d49700a7594cff6a4f015d45aa8b7cdcf5027300f33dfbf6aa06a72`).

Les noms de fichiers d’images sélectionnés dans ton export, les réglages, les 100 prompts individuels et les branchements ont été conservés. **Le JSON ne contient pas les images elles-mêmes.** Si les fichiers sélectionnés sont toujours accessibles dans ton espace Cloud et que les aperçus sont corrects, il peut les retrouver ; sinon, recharge-les aux nœuds ci-dessous. Les noms stockés ne prouvent pas à eux seuls le contenu des images Cloud.

## Où remettre les images si nécessaire

Vérifie d’abord l’**image de référence au nœud 54** et ton **masque original de séparation au nœud 78**. Le masque original n’a été ni remplacé ni modifié.

Les neuf PNG de ce kit se trouvent dans `masques/`. Une note dans le workflow et les titres des chargeurs rappellent ces noms :

| Nœud | Fichier PNG | Zone |
|---:|---|---|
| 975 | `01_couverture_superieure.png` | Couverture |
| 978 | `02_ruban_superieur.png` | Ruban du dessus |
| 981 | `03_boucle_doree.png` | Boucle |
| 984 | `04_ruban_inferieur.png` | Ruban avant |
| 987 | `05_pages_avant.png` | Pages avant/gauche |
| 990 | `06_pages_droite.png` | Pages droite |
| 993 | `07_effets_final.png` | Effets : cinquième position |
| 5109 | `08_effets_positions_3_4_5.png` | Effets : positions 3–5 |
| 5112 | `09_effets_positions_2_3_4_5.png` | Effets : positions 2–5 |

Pour désactiver tous les débordements, utiliser `effets_desactives.png` dans les trois derniers nœuds. Ces PNG sont opaques ; les conversions `ImageToMask` du canal rouge sont déjà reliées. Ne pas refaire les branchements.

## Ce qui a été amélioré

- Les **six consignes effectives** de chacun des 100 enchantements comprennent une géométrie raccourcie mais complète : dessus oblique, deux faces de pages, rubans et raccord de la boucle.
- **100 directions artistiques individualisées** décrivent un traitement du ruban, de la boucle et des pages lié au thème propre ; elles sont directement intégrées aux nœuds de texte, pas chargées depuis un fichier séparé.
- Dans les passes 2 à 6, cinq rappels courts, extraits des cinq descriptions existantes, demandent d’adapter chaque composition à la matière ciblée sans recopier toute la couverture sur une petite surface. Les descriptions complètes et les palettes d’origine restent en amont de chaque passe. Ces rappels ne constituent pas 3 000 scènes de matière écrites indépendamment.
- Le prompt commun distingue les séries à progression et les **cinq alternatives d’un enchantement à un seul niveau**, sans forcer un faux cinquième niveau supérieur.
- Pour **Miasme**, cinq états détaillent explicitement la salissure verte, la progression des verrues et les poussières grossières au maximum. Ce sont des propositions visuelles : les trois niveaux de jeu ne deviennent pas cinq niveaux. Le débordement reste limité à la cinquième position par le masque existant.
- Les couleurs restent celles des 100 prompts d’origine. `inventaire_directions_100.json` permet d’inspecter les directions intégrées ; il est informatif et n’est **pas** nécessaire à l’exécution.

## Limites avant lancement

**100 sorties actives = 600 KSampler de 50 étapes.** Durée et coût potentiellement très élevés ; le workflow peut dépasser la limite de ton forfait. Si une planche n’a pas fini ses six passes, sa sortie finale n’est pas enregistrée. Les effets extérieurs ne sont pas garantis, sont limités par les masques et peuvent être coupés par le petit canevas 960 × 160.

Les douze séries relevées dans l’audit précédent qui décrivent I–V malgré un maximum déclaré supérieur à V restent inchangées : ce maximum n’établit pas les niveaux normalement accessibles, et il serait risqué de les inventer. Les prompts 001 et 002 restent aussi inchangés. Les cinq propositions n’inventent pas de nouveaux niveaux de jeu.

Les masques sémantiques sont des approximations manuelles en gros blocs sur la référence locale. Le modèle peut ne pas respecter la perspective ou le pixel art à l’intérieur d’une zone. Les prompts restent longs ; leur interprétation et une éventuelle troncature ne sont pas mesurées. Leur présence et les connexions vérifiées ne garantissent pas un résultat visuel.

**Aucun import ni génération de cette version n’a été exécuté dans Comfy Cloud. Aucun contrôle visuel autonome, arrêt conditionnel ou boucle de correction n’a été ajouté.** Le modèle et la LoRA 32 ne sont pas inclus. Vérifie les fichiers, notamment la LoRA `klein_pixel_32.safetensors`, force 1, au nœud 974.

## Contrôles réalisés

Comparaison statique avec ton fichier : les 100 prompts individuels, 12 196 liens, réglages, graines et références des images sont inchangés. Les 600 textes de passe, les passages du prompt commun sur les variantes et deux notes sont les changements utiles ; le numéro d’identité du workflow a aussi changé. Graphe sans cycle, 100 sorties actives, six samplers distincts par sortie, masques et barrières logiques contrôlés sur les fichiers locaux. Aucun découpage ni redimensionnement final ajouté.
