# Lot 14 — enchantements 391 à 420

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 30 enchantements et leurs niveaux déclarés sont listés dans `DETAILS_30.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
| `lot_14_partie_01.json` | 19 | 54 | 57 | 838 / 1000 |
| `lot_14_partie_02.json` | 11 | 32 | 33 | 494 / 1000 |

L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Formes des auras

Les 30 auras prévues ont chacune une direction décrite séparément selon l'effet : représailles dirigées, sélection de blocs identiques, ronces à baies, recul de tir et lignes de pêche aux fonctions distinctes, entre autres. `DIRECTIONS_AURAS.md` contient les 30 descriptions exactes. Aucun motif périodique commun n'est superposé au sprite : sa forme vient de RD Flow, puis elle est limitée autour du livre par les masques et rayons de progression. Cette limitation ou un sprite mal placé peut couper l'effet ou le rendre invisible.

Chaque aura dispose de sa propre palette thématique, indépendante de la couverture. Les auras partent de la couleur de leur sprite, ajustée pour un contraste avec la **couleur de base** de la couverture. Pour ce lot, une aura est prévue dès le premier niveau pour chaque enchantement, avec un rayon progressif de 5 à 8 pixels (8 pour les enchantements à un niveau) et une intensité de base plus élevée que dans le lot précédent. Leur alpha décroît néanmoins vers l'extérieur et les bords, avec trois pixels sans aura aux limites du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Le contraste est calculé avant transparence et n'est pas garanti après composition sur un fond ou contre chaque partie du livre ; Minecraft peut aussi seuiller l'alpha. Les prompts ne garantissent pas que les dessins réels seront différents ou visibles.

Les emblèmes et auras suivent les mécaniques de chaque effet, détaillées dans `REVUE_MECANIQUES.md` : en particulier, la traction de la cible (`pulling_power`), la traction du joueur (`grappling_hook`) et sa téléportation (`ender_hook`) sont clairement différenciées. Ces directions sont des consignes, pas des rendus vérifiés.

## Ressources et calcul

Les nœuds `LoadImage` gardent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Logo et petits sprites visibles ont des calculs distincts. Les livres sans petits sprites n'exécutent aucun générateur décoratif séparé. Les logos et outils sont demandés détaillés, épais et carrés, dans un style pixel art Minecraft. La taille de chaque logo reste fixe entre ses niveaux. Aucune famille d’amélioration enregistrée ne comprend les enchantements de ce lot : chaque emblème possède donc son propre générateur.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban est fixe par enchantement, mais son aspect ombré peut varier. Les 5 boucles recolorées suivent le plan global de 67 sur 449 ; ce sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut faire perdre des détails.

## Point de divergence relevé

Pour `cooked_catch`, la description anglaise indique un poisson cuit en plus, mais le code actuel remplace le poisson cru par sa version cuite. Le motif suit l'implémentation : un seul poisson cuit. À confirmer si la description ou le code change.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les formes, la visibilité et le contraste effectif des auras doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
