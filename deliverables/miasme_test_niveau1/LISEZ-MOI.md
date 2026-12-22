# Test ciblé — Miasme niveau I

**Ce fichier est un test du niveau I seulement, pas le workflow final I–III.** Il reprend le JSON corrigé issu de ton export `666`, avec les mêmes sélections d'images et modèles, le même modèle SDXL, le même ControlNet Canny, la même graine 6001 et les mêmes 24 étapes. Il comporte **1 seul KSampler** au lieu de 4, pour limiter le coût de l'essai.

## Modifications expérimentales

- Consigne réécrite pour demander une verrue identifiable, des fissures sombres, du relief et de vrais groupes de pixels lisibles plutôt que des points isolés.
- Canny : force `0,35` au lieu de `0,5`, jusqu'à `0,75` au lieu de `1`. Objectif : laisser davantage de liberté au modèle pour ajouter du relief. C'est une hypothèse, pas une valeur optimale prouvée.
- Denoise : `0,80` au lieu de `0,65`. Objectif : permettre une modification plus marquée de la couverture. Cela peut aussi déformer ou changer des détails ; les pages, bandeau et boucle sont ensuite recomposés et les ombres appliquées en dernier, selon les masques du workflow.
- À partir du **même rendu IA**, deux versions finales sont calculées : l'ancienne palette fixe de 3 couleurs, et une quantification automatique de 16 couleurs maximum, sans trame. La seconde traite l'image entière avant de coller uniquement la couverture ; elle peut donc choisir des couleurs différentes et ne garantit pas la palette Minecraft exacte.

Plusieurs réglages ont changé à la fois : si l'aspect change, cette comparaison ne permettra pas d'attribuer la différence à un réglage précis. Les deux palettes, elles, se comparent sur le même rendu IA.

## Avant de lancer

1. Ouvre `test_miasme_niveau_1.json` dans le même environnement Cloud que ton export `666`. Il a un identifiant distinct pour ne pas remplacer ton workflow I–III.
2. Vérifie que les chargeurs de modèles et d'images affichent toujours tes ressources habituelles. Le JSON conserve tes sélections mais ne contient pas les fichiers d'images ni les modèles.
3. Vérifie le coût Cloud affiché avant lancement. Je ne connais pas le tarif de ton compte. Il y a un seul passage de 24 étapes ; les 6 images partagent ce passage, mais le temps ou le coût total ne se déduit pas forcément exactement du nombre de samplers.

## Résultats à regarder

Le dossier `miasme_test_I` contient :

- `01_brut_512` : image IA complète, avant réduction et collage.
- `02_avant_palette_64` : réduction brute ; image de diagnostic, pas texture finale.
- `03_palette_3_avant_collage` et `04_palette_16_avant_collage` : diagnostics des deux traitements, pas textures finales.
- **`final_palette_3_couleurs` et `final_16_couleurs`** : deux sprites composites avec pages, bandeau, boucle, ombres et transparence. Ce sont eux à comparer visuellement.

Si la verrue n'apparaît pas sur `01_brut_512`, changer la palette ne suffira pas. Si elle apparaît en brut mais disparaît en 64 ou après palette, la perte se situe plus loin dans la chaîne. Les résultats restent à vérifier visuellement : aucun rendu GPU/Comfy n'a été exécuté par moi.
