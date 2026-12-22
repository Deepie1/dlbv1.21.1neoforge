# Miasme — essai SDXL avec dessin de l'IA mieux conservé

Ce kit expérimental reprend ton JSON, tes sélections d'images et les ombres finales. Il ne concerne volontairement que **Miasme I, II et III**, avec l'effet extérieur de III : il n'écrase pas le kit des onze enchantements. Il ne change ni de checkpoint, ni de ControlNet, et n'ajoute ni LoRA ni nœud personnalisé.

**Aucun rendu Comfy/GPU n'a été effectué.** Cette version peut encore produire du bruit, des formes illisibles ou trop peu de détails : elle sert à identifier où les détails disparaissent et à donner plus de liberté à SDXL, pas à promettre un résultat déjà réussi.

**Mise à jour :** les dix groupes vides hérités des autres enchantements ont été retirés du canevas. C'est uniquement une correction d'affichage : elle ne répare pas les modèles signalés manquants par Cloud et ne garantit pas l'accès aux images. Les noms et branchements enregistrés restent conservés.

## Ce qui a changé

- Les prompts de Miasme sont remplacés par des descriptions anglaises plus courtes, distinctes pour I, II, III et l'effet, qui décrivent la matière, les excroissances et les fissures. Il n'y a plus de consigne résiduelle demandant cinq variantes dans l'effet III.
- Le Canny de la **référence** guide la structure, plutôt que celui des guides thématiques imposés. Sa force passe de **0,85 à 0,50** ; c'est le point de départ proposé par la fiche du ControlNet pour la généralisation, pas une garantie pour ce livre.
- Le `denoise` de couverture passe de **0,45 à 0,65 / 0,55 / 0,55** pour I / II / III. Ce sont des choix expérimentaux permettant davantage de changement, pas des réglages officiels optimaux. Plus de liberté peut aussi déformer ou dégrader les motifs.
- Les traits thématiques prédessinés ne sont plus incrustés dans l'image de départ ni reposés en dur sur le résultat. L'ancien filtre qui ne conservait les détails IA qu'autour de ces traits et qui supprimait certains pixels fins a été retiré du chemin de sortie. **Il n'y a donc plus de verrues garanties par dessin fixe : elles doivent effectivement être créées par l'IA.**
- La sortie IA est réduite directement **512 → 64**, au lieu de **512 → 32 → 64**. La palette est attribuée avec les **trois canaux RVB** : chaque pixel est ramené à la plus proche des trois couleurs fixées (distance RVB). Cela conserve plus d'information qu'un seuil sur le seul canal vert, mais ne crée pas de formes manquantes et peut encore supprimer des nuances.
- L'effet III passe aussi directement en 64 × 64 et n'est plus érodé ; cela peut préserver des détails mais aussi laisser passer du bruit. Son détourage par seuil reste approximatif.
- Pages, bandeau et boucle restent protégés par les mêmes masques et collages ; les ombres finales restent après les objets et l'effet. Les niveaux II et III retouchent désormais toute la couverture : le motif du niveau précédent peut être modifié ou perdu malgré le prompt.

La couverture conserve sa couleur principale et ses deux couleurs de détail avant ombrage. Les **ombres translucides créent toujours des variantes plus sombres**, donc le résultat final peut dépasser trois couleurs distinctes, comme dans la version précédente.

## Ouvrir sans ambiguïté

1. Ouvre **l'unique JSON** `deep_lucky_block_livres_enchantes.json` dans Comfy Cloud.
2. Vérifie les images déjà sélectionnées : **01 référence**, **02 couverture**, **03 bandeau**, **04 boucle**, **05 pages**, **07 effets extérieurs**, **08 ombres de couverture**. Le nœud 06 est conservé mais inutilisé. Les fichiers doivent encore exister dans ton environnement ; leurs noms enregistrés ne prouvent pas qu'ils sont disponibles.
3. Au nœud **09**, charge `atlas_guides_thematiques.png` du ZIP. Il sert ici **uniquement aux ombres finales**, pas à imposer les motifs. Il est identique à l'atlas du kit « ombres finales » ; si le bon fichier est déjà chargé et disponible, il n'est pas nécessaire de le remplacer.
4. Vérifie **SDXL base 1.0** et le ControlNet Canny SDXL dans leurs chargeurs. Ce kit ne télécharge pas de modèle.
5. Avant de lancer, vérifie le coût. Le workflow comporte **4 passages IA au maximum** : une couverture par niveau et l'effet III. Les autres enregistrements réutilisent ces passages ; ils n'ajoutent pas de sampler. Aucun temps ni coût réel n'a été mesuré.

## Quelles images regarder ?

- `miasme_sdxl_final/niveau_01`, `niveau_02`, `niveau_03` : les **trois sorties 64 × 64**, avec transparence et ombres finales.
- `miasme_sdxl_diagnostic/*_01_brut_512` : sortie directe du VAE avant réduction et palette ; **ce n'est pas une texture de jeu**, et les parties non masquées ne sont pas garanties intactes.
- `*_02_avant_palette_64` : la même sortie réduite avant attribution de la palette.
- `*_03_palette_64` : palette de couverture avant son collage sur le livre ; le fond visible ici ne représente pas le sprite final.
- `niveau_03_effet_brut_512` : effet brut avant détourage, pas une texture de jeu.

Il y a **3 sorties finales et 10 diagnostics**, soit 13 images enregistrées. Les diagnostics permettent de voir si le problème vient de l'IA, de la réduction, de la palette ou du collage. Tu peux les télécharger ensemble depuis Assets si ton interface le permet.

## Points à surveiller

- La quantification à trois couleurs et le passage à 64 × 64 peuvent effacer ou simplifier des détails ; le nearest-neighbor peut aussi rater des pixels et produire du bruit. SDXL n'est pas un moteur de pixel art natif.
- Le test garde **512 × 512**, comme demandé pour ce workflow. La documentation SDXL privilégie normalement une résolution plus élevée ; changer à 1024 peut modifier le coût et les résultats, et n'a pas été testé ici.
- Un masque Cloud différent de la référence locale peut couper les détails, les ombres ou les protections. Les pages et la boucle ne sont protégées que si leurs masques sont corrects. L'effet reste soumis à son masque extérieur et à un seuil de détourage.
- La version n'est pas dotée d'un contrôle visuel autonome. Les trois niveaux peuvent se ressembler ou perdre leur progression, et il n'y a pas de garantie d'objets thématiques reconnaissables.

Le fichier `RAPPORT-RECHERCHE.md` explique les sources, les constats et les compromis. Les contrôles locaux ont vérifié le graphe et calculé la palette sur des données synthétiques, sans exécuter Comfy ou les modèles.
