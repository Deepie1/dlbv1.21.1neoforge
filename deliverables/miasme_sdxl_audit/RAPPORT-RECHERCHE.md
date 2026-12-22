# Audit des modèles et du workflow — Miasme

## Périmètre et méthode

Analyse statique du JSON `livres_ombres_finales` publié au commit `5f7a56a` : SDXL base 1.0, son VAE de checkpoint, ControlNet SDXL Canny, images et masques sélectionnés. Documentation des auteurs et code public des nœuds Comfy consultés ; aucun appel au modèle et aucun essai Cloud. Les fichiers effectivement présents dans le Cloud ne peuvent pas être vérifiés depuis ce JSON. Les résultats rejetés par l'utilisateur restent le constat visuel principal.

## Constats sur notre propre graphe

1. **Les prompts étaient surchargés et partiellement contradictoires.** Par exemple, l'ancien positif Miasme III comptait 4 496 caractères et environ 700 mots ; celui des effets, 4 488 caractères et environ 689 mots, incluait encore une demande de « fifth » et de cinq options alors que les niveaux réels sont I–III. Ce constat ne prouve pas une troncature : Comfy peut découper les textes, et le comportement dépend de la version. Cela ne prouve pas non plus que raccourcir le texte améliore à coup sûr l'image.
2. **Le modèle ne contrôlait qu'une partie du résultat visible.** Sa sortie était réduite à 32 × 32 puis agrandie à 64 ; deux seuils sur le canal vert décidaient des couleurs, un filtre morphologique et une petite zone proche d'un guide excluaient des pixels, puis les formes prédessinées étaient recollées au-dessus. Ces choix pouvaient détruire des détails produits par l'IA. Leur retrait présente le risque inverse : laisser du bruit et n'offre plus de formes garanties.
3. **Le Canny recevait les guides thématiques imposés**, pas seulement la structure du livre. Avec une force 0,85 sur toute la diffusion, il pouvait encourager l'adhérence à ces guides, mais nous n'avons pas mesuré son effet visuel.
4. **Le traitement de l'effet III était très réducteur** : 512 → 16 → 64 et érosion, plus extraction approximative au seuil. Il pouvait supprimer de petits éléments ; sans érosion, des points parasites peuvent réapparaître.
5. **Le VAE n'est pas sans perte.** Même les régions hors masque latent peuvent passer par un encodage/décodage ; la protection stricte se fait ici par le collage final à partir de la référence et des masques, pas par une simple instruction dans le prompt.

## Ce que disent les sources

- [Fiche SDXL base 1.0 — Stability AI](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) : la base peut être utilisée seule ; son autoencodeur est avec perte et les compositions complexes restent difficiles. Aucun résultat pixel art garanti. La carte du ControlNet ci-dessous décrit son entraînement haute résolution ; cela ne démontre pas qu'un passage 1024 sera meilleur pour ce sprite précis.
- [Fiche du ControlNet Canny SDXL](https://huggingface.co/diffusers/controlnet-canny-sdxl-1.0) : entraîné avec SDXL base, exemple à force **0,5** pour une bonne généralisation ; les exemples de la fiche ne sont pas des tests sur nos livres pixel art. [Collection utilisée](https://huggingface.co/lllyasviel/sd_control_collection) : le fichier `diffusers_xl_canny_full.safetensors` est la version distribuée pour ce modèle. Sa disponibilité dans le Cloud reste à confirmer.
- [ComfyUI — image-to-image](https://docs.comfy.org/tutorials/basic/image-to-image) : diminuer `denoise` conserve davantage l'entrée ; l'augmenter permet davantage de changement. Les valeurs choisies ici sont expérimentales. 24 steps restent 24 steps de sampling ; baisser denoise n'est pas une promesse de temps de calcul inférieur.
- [Diffusers — inpainting](https://huggingface.co/docs/diffusers/using-diffusers/inpaint) : masque blanc = région à modifier ; pour préserver exactement l'extérieur, recoller l'image originale hors masque est une solution, avec un possible compromis de raccord. Le checkpoint de ce kit reste le modèle de base, pas un checkpoint spécifiquement entraîné pour l'inpainting.
- [ComfyUI — prompt CLIP](https://docs.comfy.org/built-in-nodes/ClipTextEncode) : texte positif/négatif et pondération sont encodés par le CLIP du checkpoint. [SDXL — Diffusers](https://huggingface.co/docs/diffusers/api/pipelines/stable_diffusion/stable_diffusion_xl) : deux encodeurs, et possibilité de textes distincts ; cela ne prouve pas qu'un nœud SDXL séparé améliorerait notre cas. Nous gardons donc l'encodeur déjà présent au lieu d'ajouter un bloc sans preuve.
- [ComfyUI — ImageQuantize](https://docs.comfy.org/built-in-nodes/ImageQuantize) : réduit le nombre de couleurs mais ne promet pas une palette prédéfinie. Ici, des nœuds de masques natifs calculent la distance RVB vers les trois couleurs imposées et choisissent la plus proche. C'est un choix d'ingénierie, pas une recommandation spécifique de SDXL ; la distance RVB n'est pas une garantie de fidélité perceptuelle.
- [Code public ComfyUI — opérations de masque](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_mask.py) : `MaskComposite` effectue additions, soustractions et multiplications bornées à [0,1], `ThresholdMask` compare au seuil. La mise à l'échelle par 0,5 dans le nouveau graphe évite le débordement de la somme des trois carrés. La compatibilité précise avec la version Cloud n'a pas été exécutée.

## Ce que ce kit ne démontre pas

Ni le prompt, ni la valeur de ControlNet, ni la quantification ne prouvent que SDXL produira un sprite détaillé, lisible et pixel-perfect. La qualité dépend également de la référence, des masques, du VAE, de la graine et du cadre 64 × 64. Un prompt ne garantit pas qu'un code hexadécimal sera respecté ; la palette est donc appliquée explicitement après la génération.

La fiche du [LoRA Pixel Art XL](https://huggingface.co/nerijs/pixel-art-xl) décrit un adaptateur SDXL distinct et des recommandations pour sa propre recette. Il **n'est pas utilisé ici** : l'utilisateur souhaite d'abord exploiter les modèles existants, et sa compatibilité précise avec notre inpainting et notre palette n'a pas été vérifiée. Nous ne présentons pas non plus SDXL comme objectivement le meilleur modèle pour toutes ces contraintes sans comparaison contrôlée.

## Réglages du kit

SDXL base + VAE du checkpoint ; ControlNet Canny SDXL, force 0,5, début 0 et fin 1 ; Canny 0,3/0,6 ; 512 × 512 ; 24 steps ; CFG 7 ; Euler / normal ; graines fixes existantes ; denoise couverture 0,65/0,55/0,55 ; effet 0,6. Réduction nearest-exact 64 × 64 puis palette RVB fixe, collage, ombres finales. Ces valeurs sont un **point de départ non testé visuellement**, pas un réglage optimal démontré.

La couverture II et III est intégralement retouchée pour laisser l'IA former une structure cohérente. En contrepartie, la continuité des détails précédents n'est pas garantie. Les diagnostics sauvegardés aux étapes clés réutilisent les mêmes 4 samplers.
