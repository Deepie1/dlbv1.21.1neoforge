# Miasme I — pilote complet RD Flow 64

Ce dossier contient **un essai niveau I**, pas encore les niveaux II et III. Il prépare un livre décoré et ses images de contrôle à partir d'une seule génération RD Flow 64. Il ne dépend pas du gros JSON 666 ni de SDXL ; la référence et les masques déjà présents dans le projet ont servi à préparer les trois PNG ci-joints.

## Avant de lancer

1. Importer `miasme_I_rdflow64_complet.json` dans ComfyUI / Comfy Cloud.
2. Dans les trois nœuds « Charger », importer et sélectionner les PNG de ce dossier :
   - `reference_livre_64.png` : le livre de base ;
   - `couverture_aplatie_64_estimee.png` : la couverture à plat ;
   - `masque_autorise_livre_64.png` : blanc = pixels de couverture autorisés ; noir = protection.
   Le JSON ne contient pas les PNG : les placer dans l'espace d'entrée ou les téléverser via les nœuds. Ne pas remplacer le masque par une image d'un autre livre.
3. Vérifier que les nœuds **RD Flow 64 Loader**, **RD Flow 64 Generate** et **GLSL Shader** sont disponibles, que les poids du modèle RD Flow sont accessibles et que le nœud shader fonctionne dans cet environnement. Le shader est un nœud Comfy expérimental : sa présence et son exécution dans ton Cloud ne sont pas confirmées. Si un nœud est absent ou rouge, ne lance pas ; envoie une capture du message d'erreur.
4. Vérifier le coût affiché par ton Cloud et les conditions de licence avant lancement. Je ne connais pas le tarif de ton compte. Il y a **une seule génération** (seed 1002 fixe, batch 1, 16 étapes) et quatre sauvegardes du même essai. Aucun appel LLM ou modèle d'image autre que RD Flow n'est utilisé. RD Flow 64 est publié avec une licence propre : https://github.com/Retro-Diffusion/rd-flow-64/blob/5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b/MODEL_LICENSE.md.

## Ce que fait le workflow

- RD Flow génère **un sprite autonome RGBA 64 × 64** sur fond transparent. Le prompt demande une excroissance organique de Miasme ; le modèle ne voit pas le livre et la lisibilité n'est pas garantie.
- Le même sprite est placé deux fois, à deux tailles, sur la couverture à plat. La réduction utilise un échantillonnage sans lissage ; l'alpha est seuillé à 50 %. Des détails d'un pixel peuvent disparaître. Il n'y a pas de seconde génération pour la deuxième occurrence.
- Une transformation affine approximative reprojette **les sprites seulement**, et non toute la couverture reconstituée, sur le livre de base. Cela évite de remplacer les couleurs originales par des pixels estimés de la couverture. Les ombres portées sont appliquées après le placement, seulement sur la zone autorisée.
- Le masque autorisé est calculé à partir des masques de couverture, de bande, de boucle et de pages déjà disponibles. Bande et boucle ne sont pas redessinées ou recollées à partir d'une seconde image : elles restent les pixels d'origine, préservés par le masque. Il en va de même des pages et de la silhouette.
- La couverture à plat récupérée comporte **195 cases observées et 61 estimées sur 256**. Les coins de projection sont approximatifs : `(36,4)`, `(68,24)`, `(28,44)`, `(-4,24)`. L'alignement et le rendu final devront être contrôlés ; il ne s'agit pas d'une projection exacte garantie.

## Quatre sorties

1. `01_sprite_rdflow64` : sprite natif transparent 64 × 64 ;
2. `02_couverture_a_plat_64` : aperçu de placement sur la couverture ;
3. `03_livre_final_64` : livre recomposé à sa taille native ;
4. `04_apercu_livre_x4` : même livre agrandi en 256 × 256 par nearest, sans nouveau détail.

Les tailles et emplacements du niveau I se règlent dans le shader : constantes `PETIT_1` et `PETIT_2` = `(x, y, taille)` sur la couverture 64 × 64. Ne les modifie pas avant le premier contrôle si tu veux que l'on puisse diagnostiquer le résultat ensemble.

## Vérifications et limites

Le câblage et les paramètres ont été contrôlés statiquement. Un test CPU avec une forme **synthétique, pas un rendu IA** a contrôlé les calculs de projection et le respect des protections. Le code shader a aussi passé une compilation de syntaxe après adaptation ES 3.10 pour le compilateur de test, ce qui ne vérifie pas son exécution dans Comfy.

**Aucun rendu RD Flow, import dans Comfy Cloud ou exécution du shader n'a pu être testé ici** : le contexte graphique n'est pas disponible dans l'environnement de vérification. La présence des nœuds et poids, la compatibilité effective avec ton Cloud, la qualité du sprite, son placement et son coût ne sont donc pas garantis. Si le test fonctionne, regarde d'abord le sprite puis le livre 64 et son aperçu avant de poursuivre avec les niveaux suivants.
