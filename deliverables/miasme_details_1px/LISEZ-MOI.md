# Test Miasme I — motifs fins de 1 × 1 pixel

> **Retiré : ne pas lancer ce test.** L'extraction par couleur laisse passer des pixels isolés et ne vérifie pas qu'un motif est un sprite lisible. Un contre-exemple synthétique a montré que 49 points jaunes isolés sur 49 traversent la sélection. La présence de pixels 1 × 1 ne prouve pas la présence d'un motif détaillé. Les indications ci-dessous documentent le fonctionnement de cette version, pas une solution validée.

## Principe

La référence fait 64 × 64 pixels et ses gros blocs sont de 4 × 4 pixels. La sortie reste en 64 × 64 : les détails ajoutés peuvent donc utiliser le pixel élémentaire **1 × 1**, quatre fois plus fin en largeur et en hauteur que les gros blocs d'origine. Ce n'est pas un agrandissement flou.

Le JSON repart du test précédent issu de ton export `666` et utilise les mêmes sélections de fichiers, le même modèle SDXL et le même ControlNet Canny. **C'est un pilote du niveau I, avec un seul KSampler ; il ne produit pas les niveaux II et III.**

## Chaîne

1. Fond de couverture uni vert `#4D6945` dans le masque de couverture, sans modifier la silhouette d'origine.
2. Une génération IA en 512 × 512, avec une consigne demandant un motif organique détaillé sur une grille 64 × 64 et des détails de 1 pixel à l'intérieur des gros blocs.
3. Réduction à 64 × 64 par nearest-exact, puis sélection des pixels jaunâtres, un par un : rouge > 0,50, vert > 0,47, bleu ≤ 0,60, rouge − bleu > 0,12. Cette sélection est limitée à la couverture, hors bandeau et boucle.
4. Les pixels sélectionnés sont recollés sur le fond uni. Les zones sombres effectivement présentes dans l'image à moins de deux pixels d'un motif jaune sont aussi sélectionnées comme creux ; l'agrandissement ne dessine pas de contour artificiel. Quelques pixels très clairs deviennent des reflets. Palette fixe : creux `#263B2C`, jaune `#D6C74A`, reflet `#F2E998`.
5. Recomposition du bandeau et de la boucle, puis application des ombres et de la transparence d'origine. Les ombres peuvent créer des variations de couleur en fin de chaîne.

**Limites :** cette méthode extrait des couleurs, pas la signification d'une verrue. Elle peut conserver une forme jaune incorrecte, supprimer un détail IA non jaune, sélectionner du bruit ou ne rien sélectionner. Elle ne crée pas magiquement des détails absents de l'image générée et ne garantit pas une grille parfaite à l'intérieur du rendu IA. La réduction 512 → 64 peut encore perdre de petits détails. Le modèle doit encore produire la bonne forme : le résultat est à juger visuellement avant tout déploiement I–III.

## Avant lancement

- Ouvrir `test_miasme_details_1px.json` dans le même environnement Cloud que le fichier `666`, puis vérifier les chargeurs : le JSON garde les sélections mais ne contient ni modèles ni images.
- Vérifier le coût affiché par Cloud avant exécution. Le workflow a **un seul sampler de 24 étapes**, mais je ne connais pas le tarif ni le coût total de ton compte. Les quatre images enregistrées réutilisent le même passage IA.
- Son identifiant de workflow est distinct des précédents. Aucun test Comfy ou rendu GPU n'a été réalisé par moi.

## Images produites

Dans le dossier `miasme_1px` :

- `01_brut_512` : sortie IA brute avant réduction ; une verrue absente ici ne sera pas inventée par les seuils.
- `02_avant_selection_64` : réduction avant sélection ; permet de voir si les détails survivent au passage à la grille fine.
- `03_selection_jaune` : masque blanc/noir des pixels jaunes choisis ; il révèle les omissions et faux positifs.
- `final` : texture composite avec motif, bandeau, boucle, ombres et transparence.

Les vérifications locales ont contrôlé les branchements et un cas synthétique avec des pixels de 1 × 1 ; elles ne remplacent pas un rendu du modèle ni une validation visuelle de la forme.
