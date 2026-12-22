# RD Flow 64 — les dix premiers enchantements

**Avant tout lancement : le workflow général peut exécuter 10 générations RD Flow.** Ce n'est pas un coût connu : Comfy facture aussi le démarrage GPU, le chargement/téléchargement éventuel des poids et le temps de maintien du worker. Vérifie ton estimation et utilise d'abord un des workflows individuels, qui ne lance qu'une génération. Aucun rendu RD Flow, test GLSL ou import Comfy Cloud n'a été exécuté ici.

## Contenu

- `workflow_10_enchantements_39_niveaux.json` : workflow combiné, 222 nœuds, 10 générateurs, 39 niveaux ; une exécution complète peut enregistrer **127 images** : 10 sprites 64, 39 couvertures à plat 64, 39 livres 64 et 39 aperçus ×4.
- `workflows_par_enchantement/` : les mêmes dix sections en dix fichiers indépendants, pratiques pour contrôler un enchantement à la fois. Chaque fichier génère **un seul sprite** et produit tous les niveaux normaux de cet enchantement, avec une couverture à plat et un aperçu ×4 pour chacun.
- `images/` : les quatre images à charger dans les nœuds numérotés 01 à 04.
- `manifest.json` : palettes, niveaux et placements.

| N° | Enchantement | Niveaux normaux |
|---|---|---:|
| 001 | supreme_sharpness | 10 |
| 002 | blood_drinkers_edge | 5 |
| 003 | feigenbaum_cascade | 3 |
| 004 | sandpile_critical | 3 |
| 005 | titan_grasp | 3 |
| 006 | miasma_shroud | 3 |
| 007 | plague_nova | 3 |
| 008 | eclipse_veil | 3 |
| 009 | null_rift | 3 |
| 010 | horizon_gate | 3 |

Les maxima et palettes viennent des anciennes données du projet. Pour Miasme, la palette provient du JSON `666` (base `#4D6945`, sombre `#263B2C`, détail `#D6C74A`, bandeau `#90AB79`). Pour 007–010, les valeurs proviennent du manifeste des anciens calques. Les autres viennent des données initiales des niveaux.

## Ouvrir et préparer

1. Ouvre de préférence `workflows_par_enchantement/001_supreme_sharpness.json` pour le premier essai. Le workflow général est disponible, mais lance tous les enchantements en une fois si toutes ses sorties sont actives.
2. Charge dans les quatre nœuds les fichiers du ZIP, dans cet ordre :
   - **01** : `reference_livre_64.png` ;
   - **02** : `couverture_aplatie_64_estimee.png` ;
   - **03** : `masque_couverture_autorisee_64.png` ;
   - **04** : `masque_bandeau_et_ombres_64.png`.

   Le JSON utilisateur reçu sur GitHub a fourni le format du graphe et les sélections des trois premiers nœuds : elles peuvent encore porter des noms hachés propres à Cloud. Si une image manque, ou pour assurer l'alignement avec les masques préparés, sélectionne les quatre images de ce ZIP. Ne mélange pas une autre référence avec ces masques fixes.
3. Vérifie les nœuds **RD Flow 64 Loader**, **RD Flow 64 Generate**, et **GLSL Shader** expérimental dans ton déploiement. Le JSON ne les installe pas et ne contient pas les poids. Le shader requiert un contexte graphique fonctionnel sur le worker : non testé ici.
4. Contrôle le prix GPU et les réglages de ton déploiement avant de lancer. Le test individuel comporte une génération RD Flow, pas une par niveau. Les poids peuvent être téléchargés au premier lancement ; cette durée peut être facturée.

## Progression et composition

Chaque enchantement possède un prompt spécifique et une palette à trois couleurs verrouillée pour le sprite. RD Flow génère **un seul sprite natif 64 × 64, seed 1002 fixe, batch 1**, sur fond transparent. Les différents niveaux ne sont pas de nouvelles générations : le même sprite est repris à une taille et en un nombre croissants, à plusieurs positions, tandis que l'ombre s'intensifie. C'est une progression de composition, **pas une transformation sémantique garantie du dessin** ; la lisibilité et les différences réelles dépendent du sprite généré et de la projection. La réduction nearest peut perdre les détails 1 × 1.

Le système réutilise les masques locaux de couverture, bandeau, pages et boucle ainsi que les couleurs des données antérieures. La couverture est remplie avec la couleur principale de chaque enchantement ; le bandeau continu est recoloré avec sa couleur prévue, et la boucle reste celle du livre original. Ce choix est volontaire pour retrouver les palettes : **la couleur de couverture originale est donc modifiée**. Les trois couleurs n'incluent pas nécessairement toutes les variantes créées par les ombres.

Sur l'image à plat, les sprites sont placés avant reprojection. Seuls les sprites sont projetés ; le fond du livre est composé directement avec les couleurs de la palette. Le quatrième PNG regroupe le masque de bandeau (rouge) et des ombres issues de l'ancien atlas et de l'ancien masque d'ombre (vert). Ces ombres sont posées après les motifs et le bandeau, avec intensité progressive, et excluent la boucle et les pages d'après les masques locaux. Les anciens nœuds SDXL, Canny, diagnostics et effets extérieurs ne sont pas recopiés dans ce workflow RD Flow. **Les auras extérieures ne sont pas implémentées.**

La couverture à plat et la reprojection restent approximatives. Les zones masquées du livre d'origine ne sont pas connues : la référence à plat contient 195 cases observées et 61 estimées sur 256. Les masques ont été calculés depuis les fichiers locaux fournis dans ce ZIP ; leur correspondance exacte avec toute ancienne image hachée Cloud n'est pas prouvée.

## Vérifications

- Graphe, ports, ordre, seed, compteurs et couleurs vérifiés statiquement pour le général et les dix fichiers individuels.
- Test numérique sur une forme synthétique : niveaux voisins distincts pour tous les maxima et protections des pages/boucle selon les masques locaux. Ce n'est pas un rendu IA.
- Compilation de syntaxe des 39 shaders après adaptation ES 3.10 ; cela ne valide ni leur exécution GLSL ES 3.00 ni Comfy Cloud.
- **Non vérifiés :** chargement dans Comfy, fonctionnement des nœuds et du GPU, qualité et forme des vrais sprites, différences perçues entre niveaux, coût réel et fidélité de projection.
