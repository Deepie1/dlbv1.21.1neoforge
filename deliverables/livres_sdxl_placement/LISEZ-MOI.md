# Livres enchantés — SDXL, placement optimisé expérimental

**Prototype expérimental non exécuté dans Comfy Cloud. Ne lancez pas le graphe complet sans avoir vérifié vos modèles, vos masques et votre budget.** Il contient 50 enchantements, 264 niveaux et **852 passes KSampler potentielles** : trois pour chacun des 264 niveaux et une passe supplémentaire pour 60 niveaux avec effets. Les coûts et la durée réels sont inconnus ; cela peut être très long ou dépasser les limites de Cloud.

Cette variante vise à résoudre un échec de chargement du précédent graphe : les 792 passes de matériaux sont regroupées en instances d'un sous-graphe natif. L'éditeur voit environ 2 828 nœuds principaux au lieu de 9 956 ; le travail demandé à l'exécution reste **exactement aussi important**. Elle conserve les 50 enchantements, 264 niveaux, 60 passes d'effets, les masques, prompts et graines dans le JSON. Ce format exige la prise en charge des sous-graphes par l'interface ComfyUI. **L'ouverture et l'exécution dans Comfy Cloud n'ont pas été testées ; le chargement et l'isolation des valeurs propres à chaque instance restent à confirmer.**

Le kit ne contient qu'**un seul JSON de workflow**. Il n'inclut aucun modèle. Pour commencer, essayez seulement d'ouvrir ce fichier, sans exécuter : si cela marche, vérifiez que les zones 01 à 07 et les blocs de retouche sont visibles. Si la page disparaît encore ou affiche un problème, gardez une capture et ne relancez pas en boucle.

## Essai de fluidité — sans génération

Cette variante reprend **exactement le graphe de la version compacte** : aucun nœud, lien, masque, prompt, graine ou paramètre de génération n'est modifié. Seuls les emplacements, la vue initiale suggérée et l'identifiant du workflow changent. Les enchantements sont rapprochés et regroupés en six colonnes ; les niveaux de chaque enchantement sont regroupés en deux colonnes. La vue initiale tente de cadrer uniquement la zone de configuration, sous réserve que Comfy restaure cette vue.

Dans notre mesure géométrique des positions des nœuds, le rectangle global passe d'environ 114 120 × 149 900 à 36 680 × 88 040 unités de canevas ; la distance moyenne Manhattan entre nœuds reliés passe d'environ 78 412 à 39 921 unités. **Ce ne sont pas des mesures de FPS.** On ne sait pas si cela améliorera la fluidité : le graphe contient toujours 2 828 nœuds principaux et 10 389 liens, en plus de ses sous-graphes. Une vue plus compacte peut aussi rendre plus de blocs visibles à la fois ; ne faites pas « cadrer tout » si cela ralentit. Aucune mesure de performance Comfy Cloud n'a été réalisée.

Pour comparer, ouvrez ce seul JSON dans Comfy **sans appuyer sur Exécuter**, puis dites si le déplacement et le zoom sont plus fluides. Si nécessaire, vérifiez que le mode global de rendu des liens est bien « Caché » dans les paramètres. Les liens restent présents et opérationnels même lorsqu'ils ne sont pas dessinés. Le fichier ne change aucun réglage global de votre compte.

## Chargement

1. Décompressez le ZIP et ouvrez `deep_lucky_block_livres_enchantes.json`. Ne lancez pas le graphe.
2. Chargez `reference_livre.png` dans **01 — CHARGER reference_livre.png**.
3. Chargez les six images correspondantes dans les nœuds **02** à **07** :
   - **02** `masque_couverture_maskeditor.png` : cuir de la couverture ;
   - **03** `masque_bandeau_maskeditor.png` : les deux segments du bandeau, vus comme une seule matière continue ;
   - **04** `masque_boucle_maskeditor.png` : boucle, dorée par défaut ;
   - **05** `masque_pages_protegees_maskeditor.png` : pages à protéger ;
   - **06** `masque_contour_protege_maskeditor.png` : contour à protéger ;
   - **07** `masque_effets_exterieurs_maskeditor.png` : zone autorisée pour les effets sur le fond transparent.
4. Sur chacun des six nœuds de masque : clic droit → **Open in MaskEditor**, contrôlez et corrigez la sélection, puis enregistrez. L'effacement de l'alpha indique la zone sélectionnée. Les images `masque_*.png` sans suffixe sont les masques binaires d'information (blanc = sélection) ; ne les chargez pas à la place des images `_maskeditor.png`. Ces fichiers sont des copies : les masques antérieurs ne sont pas modifiés.
5. Dans **SDXL base 1.0**, choisissez `sd_xl_base_1.0.safetensors`. Dans **ControlNet Canny SDXL**, choisissez `diffusers_xl_canny_full.safetensors` déjà importé, s'il apparaît ; sinon il faut l'importer dans `controlnet` depuis https://huggingface.co/lllyasviel/sd_control_collection/resolve/main/diffusers_xl_canny_full.safetensors . Attendez la fin de l'import et vérifiez sa sélection. La compatibilité réelle n'a pas été testée.
6. Avant une quelconque exécution, vérifiez la file, les masques, les modèles et le coût. **Le bouton Run sur l'ensemble peut déclencher jusqu'à 852 passes et 264 sorties.** Aucune génération n'a été lancée par l'auteur de ce kit.

## Tracer et vérifier les masques

La référence montre un livre fermé en perspective, avec une couverture supérieure en losange incliné, un bandeau traversant la couverture et descendant vers l'avant, une boucle à leur raccord, et des pages claires sur les faces visibles. Les masques fournis sont des **prototypes approximatifs issus d'une classification par couleurs** : vérifiez chaque cellule, surtout les raccords et les ombres. Le graphe contient également ces indications sous forme de consignes spécifiques à chaque passe.

- La couverture doit sélectionner le cuir, pas les pages, le bandeau ou la boucle.
- Le bandeau doit couvrir ses deux parties de part et d'autre de la boucle, pour leur donner la même teinte. Le système ne garantit pas visuellement leur continuité.
- La boucle doit couvrir seulement la boucle.
- Les pages protégées doivent couvrir **toutes** les pages claires, y compris les ombres de page. Le contour protégé doit couvrir les pixels du bord à garder inchangés. Une page ou un bord oublié dans les masques de protection peut être modifié s'il est aussi inclus dans un masque de retouche.
- Les effets autorisés doivent rester sur le fond transparent. Le graphe exclut mécaniquement la silhouette opaque d'origine, même si ce masque déborde. Par défaut, le fond sélectionné est limité à 12 pixels de la silhouette ; vous pouvez l'ajuster. La référence touche les bords gauche et droit : les effets peuvent y être coupés.
- Évitez les contours flous : les masques sont seuillés à 0,5. Les masques matière sont croisés avec la silhouette, puis les pages et le contour protégés sont soustraits. En cas de chevauchement, la boucle a priorité sur le bandeau, qui a priorité sur la couverture.

## Fonctionnement et limites

Chaque enchantement repart de la référence et chaque niveau de l'image du niveau précédent. Chaque niveau réalise successivement une passe masquée de couverture, une de bandeau et une de boucle. Pour les niveaux marqués dans l'inventaire d'effets, une quatrième passe peut ajouter un effet extérieur à partir du niveau III ; ici cela concerne 60 niveaux. Les autres n'ont pas de passe extérieure : l'activation dépend de l'inventaire précédent, pas d'une détection automatique de la puissance. Les effets précédents restent visibles aux niveaux suivants.

Chaque passe utilise l'image précédente en 512 × 512 nearest, SDXL img2img, un masque latent, Canny sur la référence (force initiale 0,85), denoise 0,60, puis retour nearest en 64 × 64. L'image générée est quantifiée à 32 couleurs sans tramage **avant** le collage strict sur la zone correspondante. Pages et contour correctement protégés restent inchangés. Aucune quantification globale n'est faite après collage : 32 couleurs maximum au total et trois couleurs par matière ne sont **pas garantis**.

Pour les effets extérieurs, une estimation de transparence sélectionne les pixels générés dont au moins un canal RVB dépasse 0,35, uniquement dans la zone autorisée et hors silhouette initiale. Elle conserve la visibilité des effets précédents et le livre opaque. C'est une heuristique : un fond généré trop clair peut devenir un gros bloc opaque, un effet sombre peut disparaître, et des retouches manuelles peuvent être nécessaires. Les prompts demandent des effets plus clairs et différents des couleurs du livre, sans pouvoir le garantir.

Le système ne garantit ni la lisibilité du livre, ni l'alignement du bandeau, ni la constance exacte des palettes, ni une grille parfaite de gros pixels, ni la qualité des effets. Il n'y a pas de vérification visuelle autonome. Les plafonds de l'inventaire ont été vérifiés pour les coffres, pas pour toutes les voies possibles d'obtention. La LoRA FLUX `klein_pixel_32.safetensors` n'est pas compatible avec ce checkpoint SDXL et n'est pas chargée. Ce n'est ni Retro Diffusion ni PixelLab.

Contrôles effectués : structure et connexions du JSON, nombre de passes, simulation numérique de la protection et de la transparence à partir des masques fournis. **Aucun chargement ni rendu réel ComfyUI/Cloud, modèle, GPU ou Minecraft n'a été testé.**

## À propos de la compaction

Le sous-graphe natif représente une passe matière (couverture, bandeau ou boucle). Les prompts et graines sont portés par les instances. Une vérification statique a comparé tous les liens externes, les textes et les graines à la version précédente, mais n’établit pas que Comfy Cloud charge ou exécute correctement les sous-graphes. Les 60 passes d’effets demeurent sous forme de nœuds ordinaires. N’exécutez pas tant que le chargement et les réglages ne sont pas vérifiés.
