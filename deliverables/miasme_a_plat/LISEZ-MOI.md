# Pilote Miasme — génération à plat avant projection

> **Retiré : ne pas lancer ce pilote.** Il utilisait un fond vert synthétique au lieu de la vraie couverture et ne chargeait pas le ControlNet du fichier `666`. L'utilisateur a rejeté son rendu. La nouvelle référence documentée dans `deliverables/couverture_reference_aplatie` est extraite du livre d'origine ; elle est encore approximative et les modèles spécialisés restent à confirmer.

## Ce qui est prêt

`pilote_miasme_a_plat.json` teste **uniquement la génération de la couverture à plat**. Il reprend le checkpoint sélectionné dans ton fichier précédent (`sd_xl_base_1.0.safetensors`), sans changer d'IA ni ajouter de LoRA. Le ControlNet Canny isométrique n'est pas utilisé pour cette expérience ; il reste dans ton workflow précédent, qui n'est pas modifié.

Le pilote utilise un fond vert uni `#4D6945` en 512 × 512, un prompt demandant une verrue organique lisible et des détails fins cohérents, puis un seul sampler SDXL (graine 6001, 24 étapes, denoise 0,85). Il enregistre trois diagnostics d'un même rendu :

1. `01_brut_512` : génération à plat ;
2. `02_64_avant_palette` : réduction à 64 × 64 par nearest-exact ;
3. `03_64_palette16` : même image à plat, quantifiée automatiquement à 16 couleurs maximum, sans trame.

**Ce n'est pas un sprite final, et ce fichier ne projette rien sur le livre.** L'image brute doit montrer une verrue reconnaissable, avec des volumes et des amas de pixels cohérents ; un symbole ou des points isolés seraient un échec, même s'ils sont nets. La version 16 couleurs n'utilise pas obligatoirement la palette exacte du livre et ne garantit pas un fond parfaitement uni. La réduction peut faire disparaître de petits détails. Si la forme échoue sur le brut ou à 64 pixels, ne pas passer à une production I–III.

## Projection : résultat réel de la calibration

`calibration_SOURCE_NON_IA.png` et `calibration_projection_NON_IA.png` sont une **grille technique synthétique**, pas une image générée ni un modèle de sprite. Le script `scratch/miasme_a_plat/calibrer_projection.py` a essayé localement un parallélogramme **approximatif** sur la référence et les masques fournis dans le dépôt, sans IA et sans GPU. Il utilise un échantillonnage au plus proche, puis exclut pages, bandeau et boucle.

Avec ces coins d'essai, la projection ne recouvre que **1 364 / 1 568 pixels (87,0 %) du masque de couverture local** ; sur la couverture hors bandeau et boucle, elle n'en recouvre que **1 080 / 1 264 (85,4 %)**. Ce n'est donc pas un alignement correct ni la preuve que les quatre coins proposés conviennent à la couverture réelle : le masque inclut aussi des zones en bord et l'image est coupée aux limites. Les coins doivent encore être calibrés et les éventuelles parties latérales traitées correctement.

Cette simulation a prélevé 1 080 pixels distincts parmi les 4 096 pixels de la texture à plat pour la zone visible retenue. Même sans flou, projeter une image entière sur une surface plus petite peut donc perdre des pixels : quantifier avant déformation et utiliser nearest-neighbor ne garantissent pas que tous les détails restent lisibles.

Aucune projection utilisable dans Comfy Cloud n'a encore été branchée au pilote. Le nœud natif GLSL Shader pourrait servir à expérimenter la projection, mais il est marqué expérimental et sa présence ou son fonctionnement sur ton espace Cloud n'a pas été vérifié. Un nœud Corner Pin tiers demanderait lui aussi une vérification de disponibilité Cloud. Ne pas installer de nœuds supplémentaires en supposant qu'ils sont supportés.

## Coût et vérifications

Vérifie le checkpoint et le coût affiché par Cloud avant de lancer quoi que ce soit. Un seul sampler ne garantit pas une réduction chiffrée du coût total, et je n'ai pas de mesure permettant d'affirmer une économie de 30–40 %. Le graphe a été vérifié statiquement ; la géométrie a été simulée localement. **Aucun rendu IA ou test d'ouverture Comfy/Cloud n'a été effectué.**
