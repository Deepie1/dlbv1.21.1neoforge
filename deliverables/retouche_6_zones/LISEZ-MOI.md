# Retouche des livres en six passes — prototype à vérifier

Ce kit part de `image_flux3_klein_image_edit 888.json`, transmis avec la LoRA `klein_pixel_32.safetensors` à force 1. Les 100 prompts individuels, leur prompt commun et le négatif commun sont conservés. Un nouveau fichier de workflow a été créé ; le JSON transmis n’a pas été écrasé.

## Avant toute génération

**Le workflow contient 100 sorties actives et 600 KSampler : six passes par planche, à 50 étapes chacune.** C’est potentiellement long et coûteux ; il peut dépasser la durée autorisée ou les crédits du forfait. Les sorties ne sont enregistrées qu’après la sixième passe de leur planche : une interruption précoce peut donc ne rien sauvegarder pour les planches en cours. La durée et le coût ne sont pas mesurés.

**Ne pas lancer immédiatement :** ce fichier est vérifié statiquement, mais n’a pas été importé ni exécuté dans Comfy Cloud. Le bon fonctionnement des nœuds, la durée, la cohérence des masques et le résultat visuel restent à contrôler. Les noms et IDs ci-dessous permettent le contrôle sans lancer de génération.

## Installation des images et modèles

1. Importer `workflow_100_livres_6_passes_lora32.json` dans Comfy Cloud, idéalement comme nouveau workflow pour conserver l’ancien.
2. Vérifier le nœud **54** : il doit afficher la même référence 960 × 160 que celle qui a servi à créer les masques. Les masques ont été tracés à partir du fichier local `enchanted_book5-5.jpg` ; le JSON seul ne prouve pas que le fichier chargé dans Cloud est identique.
3. Vérifier le nœud **78** : il doit contenir le masque de séparation original avec ses bandes rouges et les zones transparentes. Ne pas le remplacer par les masques sémantiques. Sa sortie MASK est croisée avec ceux-ci pour protéger les bandes.
4. Pour les sept nœuds ci-dessous, ouvrir chaque nœud `MASQUE … — IMPORTER …` et sélectionner ou téléverser le PNG indiqué depuis le dossier `masques`. Les fichiers doivent être accessibles au serveur Cloud ; un nom écrit dans le JSON n’y téléverse pas automatiquement l’image.

| Nœud | Fichier à charger | Zone |
| --- | --- | --- |
| 975 | `01_couverture_superieure.png` | Couverture |
| 978 | `02_ruban_superieur.png` | Ruban supérieur |
| 981 | `03_boucle_doree.png` | Boucle |
| 984 | `04_ruban_inferieur.png` | Ruban inférieur |
| 987 | `05_pages_avant.png` | Pages avant |
| 990 | `06_pages_droite.png` | Pages à droite |
| 993 | `07_effets_fond_proche.png` | Fond voisin, effets éventuels |

Pour désactiver les effets extérieurs, sélectionner à la place `07_effets_desactives.png` dans le nœud 993. C’est une image noire 960 × 160 : le nœud doit tout de même contenir un fichier valide.

5. Vérifier les modèles : nœud **974** = `klein_pixel_32.safetensors`, force **1** ; ainsi que le modèle FLUX, l’encodeur et le VAE demandés par le workflow. La LoRA n’est pas fournie. Vérifier les avertissements de nœuds ou modèles manquants avant de lancer.

## Comment fonctionne la retouche

Chaque planche suit six passes successives : couverture et effets proches éventuels ; ruban supérieur ; boucle ; ruban inférieur ; pages avant ; pages droite. Pour chaque passe, le prompt de l’enchantement est complété par une consigne propre à la zone. La diffusion prend pour référence l’image issue de la passe précédente.

Le masque latent est élargi de 12 pixels pour fournir du contexte à la diffusion, puis limité par le masque original. **La composition finale de chaque passe utilise le masque exact non élargi**, et conserve l’image précédente partout ailleurs. C’est une contrainte de composition, pas une garantie que l’IA a dessiné correctement à l’intérieur du masque.

Le masque 07 autorise la première passe à garder de petits effets dans une bande de fond proche des livres, sans ajouter une septième génération. Il a été calculé sur la référence locale : s’il ne correspond pas à l’image réellement chargée, les effets peuvent être mal placés. Les masques sémantiques sont des tracés approximatifs sur une grille de la référence JPEG ; ils nécessitent une inspection aux bords.

Les PNG sont opaques : **blanc = zone sélectionnée, noir = non sélectionné**. Les nœuds `ImageToMask` lisent leur canal rouge ; la sortie MASK directe de ces PNG n’est pas utilisée.

Le flux ne contient ni boucle automatique de jugement, ni correction automatique de la grille de pixels. Il ne garantit ni silhouette parfaite dans les zones retouchées, ni aspect pixel art impeccable, ni fidélité aux enchantements. La composition n’effectue aucune découpe ni aucun redimensionnement final.

## Vérifications réalisées

- 100 sorties actives reliées aux 600 KSampler distincts ; six passes successives par planche.
- Masques et références de chaque passe reliés aux images précédentes ; cohérence des 12 165 liens et absence de cycle vérifiées.
- Sept masques binaires 960 × 160 ; aucun pixel sélectionné sous les bandes opaques du masque local. Simulation de composition : pixels hors masque et sous ces bandes conservés.
- Aucun essai de génération, aucun test réel Comfy Cloud, aucune mesure de coût ni de durée.
