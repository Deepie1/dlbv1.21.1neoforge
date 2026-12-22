# Référence réelle de couverture remise à plat — pilote I en attente

## Arrêt avant exécution

**Ne lance pas encore le JSON.** Le dépôt permet d'identifier les deux fichiers enregistrés dans ton JSON `666`, mais pas de confirmer si ce sont bien les deux modèles spécialisés pixel art dont tu parles :

- `sd_xl_base_1.0.safetensors` : checkpoint SDXL généraliste ;
- `lllyasviel__sd_control_collection__diffusers_xl_canny_full.safetensors` : ControlNet Canny SDXL qui guide les contours, pas un modèle spécialisé pixel art.

Le pilote précédent à plat ne chargeait que le premier. Celui-ci remet les deux références enregistrées dans `666`, et applique Canny à la référence **à plat**, mais ils ne prouvent pas la présence d'un modèle pixel art. Un workflow plus ancien du dépôt mentionne aussi `flux3-image-klein-base-int8-convrot.safetensors` et la LoRA `klein_pixel_32.safetensors` ; je ne sais pas si ce sont les modèles que tu as installés. Aucune sélection Cloud ni compatibilité supplémentaire n'a été vérifiée.

## La référence issue du vrai livre

Les trois images 64 × 64 proviennent de `deliverables/livres_miasma_progression/reference_livre.png` et des masques fournis, par géométrie et échantillonnage ; **elles ne sont pas des rendus IA**.

- `couverture_aplatie_zones_visibles.png` : couleurs échantillonnées dans les zones visibles de couverture ; les cases non observables sont transparentes.
- `masque_zones_reellement_visibles.png` : blanc = couleur échantillonnée, noir = couleur inconnue.
- `couverture_aplatie_approximation_complete.png` : image complète destinée au futur img2img, dans laquelle les cases inconnues ont été remplies par copie de la case connue la plus proche. **Ce remplissage est estimé, pas la texture d'origine récupérée sous le bandeau.**

Les couleurs de l'image complète viennent toutes des pixels visibles du livre d'origine ; elles ne sont pas recolorisées en vert. Elle conserve une grille de gros blocs de 4 × 4 pixels. La géométrie à plat est une approximation : 195 cases de 4 × 4 sont observées et 61 sont estimées, parce que des zones sont cachées, exclues par les masques ou hors cadre. Les coins sont approximatifs, donc l'image n'est pas une reconstruction exacte garantie. `calibration.json` documente les coins et les empreintes des sources.

## Ce que contient le pilote

`pilote_reference_aplatie_NIVEAU_I.json` charge l'image complète ci-dessus, l'agrandit en nearest-exact à 512, encode cette image et extrait ses contours pour Canny. Le prompt demande une transformation subtile pour Miasme I, un motif organique réellement reconnaissable et détaillé par des pixels 1 × 1, sans bruit, tout en conservant les gros blocs de base. Il ne dessine pas le motif par seuils ou formes préfabriquées et ne force pas de palette après génération.

Il ne comprend qu'**un sampler, niveau I**, et sauvegarde deux diagnostics du même rendu : le brut 512 et sa réduction 64 avant palette. Ce sont des **textures à plat**, pas des sprites de livre finaux. Les promesses de lisibilité et progression ne sont pas vérifiées : un prompt ne garantit pas que l'IA produise le bon dessin.

Il **ne comprend pas** encore la reprojection sur le livre, les niveaux II/III, ni leurs ombres finales. Le masque de couverture existant n'est pas une preuve de la forme exacte de la surface plane ; l'ancien essai de projection n'en couvre pas toute la surface et doit être corrigé. Ne pas considérer ce pilote comme le workflow final.

## Plus tard, après clarification des modèles

Importer explicitement `couverture_aplatie_approximation_complete.png` dans le nœud `CHARGER la couverture aplatie fournie` ; le JSON n'embarque pas l'image. Vérifier les modèles réellement choisis, leur compatibilité et le coût affiché par Cloud avant tout lancement. Un seul sampler de 24 étapes est prévu, mais son coût n'a pas été mesuré. Il n'y a eu **aucune génération IA, ouverture Comfy ou exécution Cloud** de ma part ; seuls les branchements et les pixels de la référence ont été testés localement.
