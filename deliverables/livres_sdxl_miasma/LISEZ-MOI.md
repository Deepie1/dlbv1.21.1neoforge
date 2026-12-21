# Premier essai — Miasme uniquement

Ce workflow contient **un seul enchantement**, `miasma_shroud`, avec ses **trois niveaux normalement accessibles**. Il s'agit d'un prototype SDXL + ControlNet Canny + img2img masqué, pas de PixelLab ni de Retro Diffusion. Aucun essai réel ComfyUI, Cloud, modèle, GPU ou Minecraft n'a été effectué.

## Coût avant exécution

Une exécution complète peut lancer **10 passes KSampler facturées** et produire **3 PNG** :

- niveau I : couverture, bandeau et boucle ;
- niveau II : couverture, bandeau et boucle, en partant du niveau I ;
- niveau III : couverture, bandeau, boucle et effets extérieurs, en partant du niveau II.

La durée et le prix réels sont inconnus. Ne lancez pas avant de vérifier le coût, les deux modèles et les masques. Le travail est réduit à un enchantement ; il ne génère pas les 49 autres.

## Ouvrir le workflow

1. Décompressez le ZIP. Dans Comfy Cloud, ouvrez son seul JSON `deep_lucky_block_livres_enchantes.json` avec **Ctrl + O**. Ce workflow utilise des nœuds standards, sans les sous-graphes de la version précédente.
2. Dans **01 — CHARGER reference_livre.png**, chargez `reference_livre.png` depuis ce ZIP.
3. Chargez les six images suivantes dans les nœuds correspondants :
   - **02** `masque_couverture_maskeditor.png` : cuir de la couverture ;
   - **03** `masque_bandeau_maskeditor.png` : les deux segments du bandeau ;
   - **04** `masque_boucle_maskeditor.png` : boucle ;
   - **05** `masque_pages_protegees_maskeditor.png` : pages à protéger ;
   - **06** `masque_contour_protege_maskeditor.png` : contour à protéger ;
   - **07** `masque_effets_exterieurs_maskeditor.png` : fond où les effets sont autorisés.
4. Par clic droit sur chaque nœud de masque → **Open in MaskEditor**, vérifiez la sélection, corrigez-la si nécessaire et enregistrez. Les zones effacées dans l'alpha sont sélectionnées. Les autres fichiers `masque_*.png` sans suffixe sont des aperçus binaires (blanc = sélection), à ne pas charger à la place des images `_maskeditor.png`.
5. Dans **SDXL base 1.0**, sélectionnez `sd_xl_base_1.0.safetensors`. Dans **ControlNet Canny SDXL**, sélectionnez `diffusers_xl_canny_full.safetensors`. Si vous l'avez déjà importé et qu'il apparaît dans la liste, inutile de le réimporter. Sinon, l'importer dans la catégorie `controlnet` depuis : https://huggingface.co/lllyasviel/sd_control_collection/resolve/main/diffusers_xl_canny_full.safetensors . Aucun modèle n'est inclus dans le ZIP et la compatibilité effective n'est pas encore confirmée.
6. Après vérification de tous les points ci-dessus et du prix, une exécution complète déclenche les trois niveaux en ordre. Si un chargement ou un modèle pose problème, ne lancez pas et vérifiez d'abord la configuration.

## Ce que fait le graphe

La référence est agrandie en 512 × 512 avec nearest-neighbor pour Canny. Chaque passe réencode le résultat précédent ; le guide Canny utilise la référence d'origine, à 0,85, et le débruitage est réglé sur 0,60. Chaque résultat est ramené à 64 × 64, quantifié à 32 couleurs sans tramage, puis collé uniquement dans la zone de sa passe. Les prompts de la couverture demandent une matière vert sale avec verrues jaunes ; le résultat n'est pas garanti.

Les masques ont été produits automatiquement à partir des couleurs de la référence et sont **approximatifs**. Assurez-vous de couvrir entièrement les pages, y compris leurs ombres, avec le masque de protection, ainsi que le contour à préserver. La protection ne couvre pas une zone oubliée dans ces masques. Le bandeau doit rester continu et la boucle reste dorée par défaut, mais l'IA ne le garantit pas.

La passe d'effets du niveau III est limitée au fond transparent choisi, et ne peut pas modifier la silhouette initiale. Le fond autorisé est à 12 pixels au plus de la silhouette par défaut. Le livre touchant les bords gauche et droit, les effets peuvent y être coupés. La transparence des effets est estimée par un seuil de luminosité : elle peut laisser un bloc opaque ou effacer un effet sombre. Une retouche manuelle peut être nécessaire.

Le collage protège les pixels hors des zones sélectionnées, sous réserve de masques corrects. Canny ne garantit pas la forme ; la quantification ne garantit pas trois couleurs par matière, ni une grille de pixels régulière. La fidélité à la référence, la qualité et la progression doivent être vérifiées visuellement. Aucun contrôle visuel autonome n'est inclus.

Contrôles effectués : structure et liens, trois niveaux enchaînés, nombre de passes, protection des masques et composition simulées. Ils ne remplacent pas un chargement ou un rendu réel dans Comfy Cloud.
