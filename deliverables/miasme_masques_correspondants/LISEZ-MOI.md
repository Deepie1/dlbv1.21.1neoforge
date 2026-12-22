# Miasme — correction des masques latents II et III

Ce JSON est construit **à partir de ton fichier GitHub `deep_lucky_block_livres_enchantes666.json`** (SHA-256 `aef87d9e242dd1e6d2ed7c49017daac7eab1848e70612191b99caced5626a77f`). Il conserve les nœuds d'images et leurs sélections, y compris l'atlas 09 que tu avais chargé, ainsi que les modèles, les prompts, tes modifications, les graines et les réglages des samplers. Les images et modèles ne sont pas inclus dans le JSON : il faut qu'ils restent accessibles dans ton environnement Cloud.

## L'erreur corrigée

Dans la version précédente, j'avais indiqué que les niveaux II et III retouchaient la couverture entière, mais ce n'était **pas réellement le cas** : j'avais changé le masque de collage final sans changer les masques latents des deux KSamplers. Les samplers utilisaient encore des zones héritées des anciennes verrues fixes :

- **Niveau I** : nœud `1061`, masque latent issu du masque de couverture `30`.
- **Niveau II** : nœud `1094`, ancien masque local `1255` ; il utilisait une zone limitée à gauche, avec des exclusions héritées.
- **Niveau III** : nœud `1127`, ancien masque local `1258` ; il utilisait une zone limitée en bas à gauche, avec d'autres exclusions héritées.

Avec les masques que j'avais fournis et la référence présente dans le dépôt, le masque complet compte 1 568 pixels, contre 304 pour l'ancien niveau II et 224 pour l'ancien niveau III. Ces chiffres sont une simulation locale, pas une lecture des fichiers de ton Cloud.

**Correction :** les trois samplers reçoivent désormais le même masque de couverture `30`. Le masque `18` sous-jacent enlève les pages et limite la couverture à la silhouette. Le bandeau et la boucle restent recomposés ensuite et les ombres restent en fin de chaîne. Les nœuds des anciennes zones locales devenus inutiles ont été retirés. Aucune image de masque de ta part n'a été modifiée.

La correction évite aussi de quantifier et recoller toute la couverture après avoir demandé à l'IA de ne modifier qu'un petit rectangle. En contrepartie, II et III peuvent modifier ou effacer une partie des détails précédents : leur progression n'est pas garantie.

## Ce que cette correction ne résout pas encore

Dans tes images diagnostiques, **le niveau I ne présente déjà pas de verrues reconnaissables**, alors que son masque utilisait bien toute la couverture. Cette correction ne touche pas à son prompt, à son sampler ou à sa palette et **ne prouve donc pas que le problème visuel global soit réglé**. Les niveaux II/III ne sont pas garantis non plus ; l'effet brut III pouvait lui aussi rester absent. Un rendu réel est nécessaire pour juger l'ensemble.

Le modèle reste SDXL et le contrôle reste le même ControlNet Canny. Pas de nouveau LoRA, pas de modèle supplémentaire, pas de masque à réimporter tant que tes fichiers existants restent accessibles. La quantification et les ombres peuvent toujours réduire des détails ou ajouter des variantes de teinte.

## Ouverture et coût

Ouvre l'unique JSON `deep_lucky_block_livres_enchantes.json` dans le même environnement que ton fichier `666`. L'identifiant du workflow a été conservé ; pour éviter d'écraser ton original dans Cloud, enregistre-le sous un autre nom si l'interface le propose. Vérifie les aperçus des images 01 à 09 et les deux chargeurs de modèles : les mêmes noms sont conservés, mais je n'ai pas d'accès à ton stockage Cloud pour garantir qu'ils s'ouvrent.

Le graphe contient toujours **4 samplers**, **3 images finales** et **10 diagnostics**. Les diagnostics réutilisent les générations ; il n'y a pas de passe IA supplémentaire. Vérifie le coût avant tout lancement. Les contrôles ont porté sur le graphe, les sélections et les masques locaux ; **aucune génération ou ouverture Comfy n'a été lancée par moi**.
