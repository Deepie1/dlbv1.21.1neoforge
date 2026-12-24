# Lot 06 — enchantements 151 à 180

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 30 enchantements et tous leurs niveaux déclarés figurent dans `DETAILS_30.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
| `lot_06_partie_01.json` | 18 | 59 | 32 | 848 / 1000 |
| `lot_06_partie_02.json` | 12 | 36 | 27 | 507 / 1000 |

L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Ressources et calcul

Les nœuds `LoadImage` conservent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Le logo et les petits sprites visibles ont des calculs distincts. Pour les livres sans petits sprites, aucun générateur décoratif séparé n'est exécuté. Les membres Basic Chrono Mending / Chrono Mending partagent le même générateur et prompt de base, avec couleurs et taille différenciées. Leurs niveaux sont conservés.

Les 16 auras prévues possèdent chacune un prompt thématique. Leur alpha décroît vers l'extérieur, avec trois pixels sans aura au bord du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Leur couleur est ajustée selon la couverture : contraste calculé sur la couleur RVB avant transparence, non garanti après composition. Un sprite vide ou masqué par le livre peut produire une aura invisible ; Minecraft peut seuiller son alpha. Les motifs déjà dessinés par le modèle ne sont pas garantis uniques.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban reste fixe par enchantement, mais son aspect ombré peut varier. Les 5 boucles recolorées suivent le plan global de 67 sur 449 ; elles sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut perdre de petits détails.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les auras, leur contraste effectif, la géométrie projetée et les sprites doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
