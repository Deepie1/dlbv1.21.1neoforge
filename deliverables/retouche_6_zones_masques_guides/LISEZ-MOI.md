# Six passes de retouche : géométrie des faces et effets progressifs — prototype

Ce kit reprend le workflow à six passes et la LoRA `klein_pixel_32.safetensors` à force 1. Les 100 prompts individuels d’origine, leurs palettes, leurs préfixes de sortie, le prompt commun et le négatif commun sont conservés. Une consigne visuelle propre à chaque enchantement est ajoutée pour sa première passe ; elle ne change pas les données ni les niveaux du mod. Dans cette version, une description de la position et de l’orientation de chaque partie du livre est aussi ajoutée à chacune des six passes pour chacun des 100 enchantements.

## Avant de lancer

**100 sorties actives = 600 passes KSampler de 50 étapes**, sans boucle de jugement ni relance automatique. La durée et les crédits nécessaires peuvent être très élevés ; un travail peut dépasser la limite du forfait. Si le travail est interrompu, les planches qui n’ont pas fini leurs six passes ne sont pas enregistrées. Ce workflow de 5 084 nœuds et 12 196 liens n’a pas été exécuté dans Comfy Cloud ; son import, ses performances et son rendu visuel restent à vérifier.

## Charger les images

1. Importer le JSON comme un **nouveau** workflow pour conserver l’ancien.
2. Vérifier la référence au nœud **54** et le masque de séparation original au nœud **78**. Les nouveaux masques ont été créés sur la référence locale `enchanted_book5-5.jpg` et le masque local `masque_zones_modifiables_livres-3.png` ; les noms hashés dans le JSON ne prouvent pas l’identité des images effectivement chargées dans Cloud.
3. Charger dans chaque nœud l’image correspondante du dossier `masques` : cette même liste est désormais inscrite directement dans la note « LISEZ-MOI — CHARGER LES IMAGES DANS LES NŒUDS » du workflow, à gauche des neuf chargeurs verts. Les noms sont aussi inscrits dans leurs titres.

| Nœud | PNG à charger | Usage |
| ---: | --- | --- |
| 975 | `01_couverture_superieure.png` | Couvertures |
| 978 | `02_ruban_superieur.png` | Rubans supérieurs |
| 981 | `03_boucle_doree.png` | Boucles |
| 984 | `04_ruban_inferieur.png` | Rubans inférieurs |
| 987 | `05_pages_avant.png` | Pages avant |
| 990 | `06_pages_droite.png` | Pages droites |
| 993 | `07_effets_final.png` | Effets autorisés au cinquième livre seulement |
| 5109 | `08_effets_positions_3_4_5.png` | Effets autorisés aux livres 3, 4 et 5 |
| 5112 | `09_effets_positions_2_3_4_5.png` | Effets autorisés aux livres 2 à 5 |

Le JSON ne téléverse pas les PNG automatiquement. Ils doivent être disponibles dans l’espace Cloud. Pour désactiver tous les débordements, charger le PNG noir `effets_desactives.png` dans chacun des trois nœuds 993, 5109 et 5112 ; les trois nœuds ont tout de même besoin d’un fichier valide.

4. Vérifier les modèles et en particulier le nœud **974** : `klein_pixel_32.safetensors`, force 1. Les poids ne sont pas fournis. Ne pas lancer tant que des fichiers ou nœuds manquent.

## Orientation des surfaces

La couverture est traitée comme le dessus oblique du livre ; les deux bandes sont les parties supérieure et avant d’un même ruban, réunies par la boucle ; les pages avant/gauche et droite sont les deux faces visibles du bloc épais. Les consignes décrivent leurs orientations projetées et demandent au modèle d’aligner ses détails sur la surface concernée. Voir `GUIDE_GEOMETRIE.md` ; les textes anglais transmis sont dans `instructions_geometrie_en.json`.

Ces consignes sont du texte : elles ne prouvent pas que le modèle comprend la profondeur ou applique parfaitement la perspective. Elles allongent les prompts ; leur interprétation et une éventuelle troncature restent à vérifier en exécution. Les masques et le graphe sont identiques à la version effets progressifs.

## Effets et limites

- La première passe peut retoucher la couverture, une très fine zone d’accroche sur son bord et les zones blanches proches **uniquement pour les positions et enchantements prévus**. La zone d’accroche peut modifier un peu le contour ; elle sert par exemple à relier une goutte au livre.
- **31 enchantements sur 100** ont une zone extérieure disponible dans cette proposition artistique. Les 69 autres restent contenus dans la couverture. L’effet reste facultatif et peut ne pas être créé par le modèle.
- Les masques empêchent la composition d’effets extérieurs aux positions non autorisées : pas de débordement pour les enchantements dont le maximum déclaré est inférieur à III. Pour certaines séries avec trois niveaux et cinq propositions intermédiaires, seule la cinquième est autorisée ; pour les séries marquées explicitement I, II, III et deux variantes III, les positions 3–5 sont autorisées. Aucune nouvelle valeur de niveau n’est ajoutée au jeu.
- Les indications d’aura sont réservées à neuf identités choisies comme visuellement fortes. C’est une **sélection artistique**, pas un classement de puissance vérifié du mod. Les autres effets sont locaux et rares.
- `profils_effets_100.json` et `INVENTAIRE_EFFETS.md` récapitulent les instructions propres à chaque enchantement et les positions autorisées. Les textes de direction sont en anglais car ils sont transmis au modèle.
- L’aperçu `apercu_limites_effets.png` montre en orange les zones de fond proches et en rose les petits ancrages au bord. Il montre l’ensemble des zones possibles, pas les positions autorisées pour chaque enchantement, et **n’est pas une image générée**.

Le canevas original fait **960 × 160** et les livres occupent presque toute sa hauteur : l’espace au-dessus et surtout en dessous est réduit. Une grande goutte, une longue flamme ou une grande aura risque d’être coupée par le cadre ; ces masques ne créent pas de place supplémentaire. Le masque de séparation original n’a pas été modifié ou remplacé.

## Méthode et vérifications

Les six passes ciblent couverture/effets, ruban supérieur, boucle, ruban inférieur, pages avant puis pages droites. Chacune prend l’image précédente, utilise une zone latente élargie pour le contexte, puis recompose uniquement la zone exacte sur cette image. Chaque masque de zone est croisé avec la sortie MASK du nœud 78. La composition ne change rien hors de sa zone, mais le modèle peut mal dessiner **à l’intérieur** ; elle ne certifie ni le pixel art ni la forme du livre.

Les PNG sont opaques : blanc = zone sélectionnée, noir = non sélectionné. Les nœuds `ImageToMask` utilisent le canal rouge, pas la sortie MASK directe du chargeur de ces PNG.

Vérifications effectuées : instructions de géométrie ajoutées aux 600 consignes de passe, 100 chemins de sortie, six samplers distincts par sortie, 600 samplers utilisés au total, liens réciproques et absence de cycle ; masques binaires 960 × 160, positions autorisées et absence de sélection sous les bandes opaques du masque local. Aucun essai de génération, aucun contrôle visuel automatisé, aucune mesure de durée ou de crédits. Pas de découpe ou redimensionnement final.
