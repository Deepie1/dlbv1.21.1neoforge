# Miasme I–III — masque d'ombres de la couverture

Le workflow reprend la dernière version construite depuis ton fichier GitHub. Les sélections et connexions des sept nœuds d'images existants **01 à 07** et les modèles sélectionnés sont conservés. Un seul nouveau nœud d'image est ajouté : **08 — OMBRES**.

## Charger et ajuster le nouveau masque

1. Ouvre le seul JSON de ce dossier dans ComfyUI. Dans le nœud **08 — CHARGER masque_ombres_couverture_maskeditor.png — OMBRES**, charge le fichier `masque_ombres_couverture_maskeditor.png` fourni. C'est le seul nouveau fichier à charger ; le JSON ne peut pas l'importer automatiquement dans ton Cloud.
2. Ouvre ce nœud dans le **Mask Editor** et vérifie les zones d'ombre de la couverture, puis corrige-les et sauvegarde si nécessaire. Le masque fourni est un **point de départ approximatif** déduit des parties sombres de la référence d'origine, pas un masque validé sur les images effectivement chargées dans ton Cloud. Il peut comprendre des parties sous le bandeau et la boucle.
3. `apercu_zones_ombres.png` montre ce masque indicatif en cyan sur l'ancienne référence. Le cyan sert uniquement au repérage : il ne sera pas appliqué au livre. Pour le nœud 08, utilise bien le fichier **`_maskeditor.png`**, dont l'alpha porte le masque ; le PNG noir et blanc est uniquement fourni pour inspection.
4. Vérifie que tes images 01 à 07 et tes modèles sont toujours disponibles dans ce même environnement. Vérifie notamment les pages protégées, la couverture pleine sous le bandeau et la boucle, et le bandeau plein sous la boucle. Puis vérifie le prix avant de lancer : **quatre passes IA** possibles pour trois sorties, dont la passe d'effets III.

## Fonctionnement

Le masque 08 est intersecté avec la couverture effective, déjà limitée par la silhouette et privée des pages. Dans cette zone, les pixels de **fond vert** deviennent vert sombre. Les détails jaunes et les pixels déjà sombres ne sont pas recouverts par cette opération ; les fistules fines sont ensuite reposées. Enfin, le bandeau et la boucle sont collés par-dessus. La même opération existe dans chacun des trois niveaux, sans passe IA supplémentaire.

Pour ne pas ajouter une quatrième couleur à la couverture, le vert sombre d'ombre est aussi celui des creux des fistules : `#263B2C`, avec le fond `#4D6945` et les reliefs `#D6C74A`. Compromis : un creux sombre peut se confondre avec une ombre sombre. Le bandeau reste `#90AB79`. Si les couleurs de la palette sont modifiées ultérieurement, les seuils de sélection du vert de fond (`0,35` et `0,60`) peuvent devoir être ajustés.

Les trois `apercu_synthetique_niveau_*.png` illustrent le montage avec fond plat, masque proposé et détails dessinés, **sans IA** et avec les anciens masques locaux : les résultats Cloud peuvent être différents.

## Vérifications et limites

Les sept anciens nœuds d'images ont été comparés à la version précédente ; les liens, les trois circuits d'ombre et l'alpha du masque ont été contrôlés, ainsi que 25 simulations synthétiques. **Aucune ouverture ni génération Comfy/GPU réelle n'ont été testées.** Le masque est à ajuster selon ta référence et tes masques chargés. Les effets extérieurs et la qualité du rendu IA restent à contrôler ; aucune vérification visuelle autonome n'a été ajoutée.
