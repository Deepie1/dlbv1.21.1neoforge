# Livres enchantés — SDXL, Canny et couverture masquée

**Prototype non testé sur Comfy Cloud. Ne lancez pas le workflow tant que les modèles et le masque ne sont pas vérifiés.** Une exécution complète peut déclencher **264 générations GPU facturées**, plus le temps de maintien et les éventuels frais de stockage. Ce n'est pas un workflow Retro Diffusion ni PixelLab.

## Contenu

- `deep_lucky_block_livres_enchantes.json` : seul JSON ; 50 enchantements et 264 niveaux issus de l'inventaire antérieur.
- `reference_livre.png` : référence 64 × 64 avec sa transparence, copiée à l'identique.
- `masque_couverture.png` : copie inchangée du masque de couverture précédent, blanc = zone modifiable. **Il est approximatif : contrôlez qu'il ne mord pas sur les pages, le ruban, la boucle ou le contour.**
- `masque_couverture_maskeditor.png` : copie de travail destinée au MaskEditor : l'alpha transparent sélectionne la zone modifiable. Elle est distincte du masque d'origine, qui reste intact.

## À vérifier et brancher dans Comfy

1. Ouvrez le JSON sans le lancer. Chargez `reference_livre.png` dans **01 — CHARGER reference_livre.png** et `masque_couverture_maskeditor.png` dans **02 — CHARGER masque_couverture_maskeditor.png**.
2. Sur le second nœud, clic droit → **Open in MaskEditor** pour contrôler ou modifier la zone à retoucher. L'effacement dans l'alpha crée le masque modifiable. Ne sélectionnez ni pages, ni ruban, ni boucle, ni contour. Enregistrez le masque. La garantie hors masque ne protège pas une zone accidentellement incluse dans celui-ci. Ne touchez pas au masque d'origine `masque_couverture.png`.
3. Dans **09 — SDXL base 1.0**, sélectionnez `sd_xl_base_1.0.safetensors`. Comfy répertorie ce checkpoint pour Cloud : https://comfy.org/hub/models/local/sd-xl-base-1-0/ .
4. Dans **10 — ControlNet Canny compatible SDXL**, sélectionnez `diffusers_xl_canny_full.safetensors`, ou un autre ControlNet Canny compatible SDXL après vérification. Le fichier proposé vient de https://huggingface.co/lllyasviel/sd_control_collection/resolve/main/diffusers_xl_canny_full.safetensors ; sa présence sur Cloud standard n'est pas démontrée. S'il n'apparaît pas dans la liste, il faut l'ajouter à un Custom Build dans la catégorie `controlnet` ou utiliser un modèle compatible déjà disponible. Ce fichier n'est pas inclus dans le ZIP. Ne choisissez pas un ControlNet SD 1.5 ou SD3.5 pour un checkpoint SDXL.
5. Les nœuds de traitement sont des nœuds Comfy natifs selon le code public de ComfyUI v0.49.3 ; leur disponibilité dans votre environnement Cloud effectif reste à confirmer. Un modèle manquant et un type de nœud manquant sont deux problèmes différents.
6. Vérifiez le coût avant toute exécution. **Run sur le graphe entier peut lancer les 264 sorties**. Ne lancez pas la génération sans décision explicite.

## Fonctionnement

L'image précédente est agrandie en 512 × 512 par `nearest-exact`, encodée dans le VAE et reliée à un `SetLatentNoiseMask` ; le `KSampler` utilise un denoise initial de **0,60**. La référence originale est agrandie indépendamment et sert à extraire une carte Canny. Le ControlNet Canny est branché sur chaque niveau, avec une force initiale de **0,85**, de 0 à 1. Chaque niveau repart de la composition du niveau précédent ; chaque enchantement repart de la référence.

Après décodage, l'image est ramenée à 64 × 64 par `nearest-exact`, puis quantifiée à 32 couleurs sans trame. Un `ImageCompositeMasked` copie uniquement les pixels sélectionnés sur l'image précédente. `JoinImageWithAlpha` réapplique la transparence originale avant chaque sortie PNG. Avec un masque binaire, les valeurs hors masque et l'alpha sont mécaniquement préservés par cette composition ; ce comportement a seulement été testé par une simulation numérique, pas dans ComfyUI. Un masque modifié à bords gris crée un mélange sur ces bords : évitez le flou et contrôlez le masque.

Les 50 branches contiennent les textes et plafonds issus du kit précédent. Les niveaux couverts par les coffres ont été vérifiés, mais cela ne prouve pas toutes les autres voies normales d'obtention. Le prompt inclut une palette indicative pour chaque enchantement. Les prompts sont des indications, pas une garantie de forme ou de progression.

## Limites importantes

- Le ControlNet influence les contours ; **0,85 ne garantit pas une silhouette inchangée**. C'est le collage après génération qui protège ce qui est **en dehors** du masque.
- La quantification porte sur l'image générée **avant collage** ; le résultat final ne comporte donc pas nécessairement au maximum 32 couleurs. Elle ne garantit ni trois couleurs par matériau ni une couleur principale constante entre niveaux.
- Un downscale nearest et une quantification ne garantissent pas une grille de gros pixels cohérente ni l'absence de détails perdus ou de bruit visuel.
- Pour respecter la demande de retoucher uniquement la couverture, aucune aura extérieure n'est produite dans cette version. Certains prompts historiques évoquent encore des effets extérieurs ; la restriction de composition les empêche hors masque.
- Le masque approximatif doit être contrôlé visuellement. Aucun contrôle autonome ne vérifie la ressemblance à un livre ou la qualité des textures.
- La LoRA `klein_pixel_32.safetensors` de FLUX Klein n'est pas chargée : elle n'est pas une LoRA SDXL. Aucun remplacement Pixel Art SDXL n'est fourni.
- Pas de test avec les modèles réels, pas de rendu Minecraft, pas de téléchargement de modèles, pas d'appel API et pas d'exécution Cloud réalisés.
