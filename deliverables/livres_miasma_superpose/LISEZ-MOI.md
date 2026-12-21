# Miasme — masques pleins superposés

Ce workflow expérimental part du fichier **`2deep_lucky_block_livres_enchantes.json` fourni par l'utilisateur**, récupéré dans le dépôt au commit `e14e5a5`. SHA-256 du fichier d'entrée : `e4d409661d07900c8e06473c0d18f8187f920db7f994444015e827ba9cff3e80`. Le fichier d'origine n'a pas été modifié. Les sélections de référence, pages, effets, SDXL et ControlNet présentes dans ce JSON ont été conservées ; notamment le nom du ControlNet importé.

**Aucun rendu ni chargement Comfy Cloud n'a été testé.** Le workflow est limité à Miasme I, II et III : une exécution complète peut lancer **4 passes KSampler facturées** et enregistrer **3 PNG**. Coût et durée inconnus. Les six passes IA précédentes pour le bandeau et la boucle ont été remplacées par des collages, pour éviter de redessiner leurs formes.

## Ouvrir et configurer

1. Décompressez le ZIP et ouvrez l'unique JSON `deep_lucky_block_livres_enchantes.json` dans Comfy. Ne lancez pas tout de suite.
2. Les nœuds **01**, **05**, **07**, SDXL et ControlNet gardent les valeurs de votre fichier. Vérifiez qu'ils correspondent bien aux images et modèles disponibles dans votre Cloud. Si des images ont disparu, `reference_livre.png`, `masque_pages_protegees_maskeditor.png` et `masque_effets_exterieurs_maskeditor.png` sont fournis comme copies de secours de l'ancien kit : ils ne prouvent pas que vos images Cloud sont identiques.
3. Chargez les **trois nouveaux masques** dans les nœuds indiqués :
   - **02** → `masque_couverture_complete_maskeditor.png` ;
   - **03** → `masque_bandeau_complet_maskeditor.png` ;
   - **04** → `masque_boucle_maskeditor.png`.
4. Vérifiez ces masques et le masque de pages avec **Open in MaskEditor**. L'alpha effacé est sélectionné. Les fichiers sans suffixe `_maskeditor` sont des aperçus binaires (blanc = zone sélectionnée). `apercu_ordre_masques.png` montre l'ordre et les recouvrements sur l'ancienne référence, **ce n'est pas un rendu IA**. Le nœud **06** de l'ancien contour est conservé mais n'intervient plus dans ces couches : il excluait auparavant des pixels de couverture.
5. Vérifiez le coût et les modèles avant l'exécution. Les trois niveaux sont enchaînés ; le niveau II repart du résultat I et le III du résultat II. Aucun appel ni génération n'a été lancé par ce kit.

## Ordre et protections

- **Couverture complète** : masque plein sur la surface supérieure, y compris sous le bandeau et la boucle. Le masque est limité aux pixels opaques du livre, puis les pages protégées sont soustraites.
- **Bandeau complet** : son masque chevauche la couverture et comprend la partie située sous la boucle. Il est collé après la couverture avec une couleur violette uniforme `#463451`, plutôt que régénéré par l'IA.
- **Boucle** : collée en dernier à partir des pixels de la référence, afin de conserver sa forme et sa dorure d'origine. Elle est protégée des modifications extérieures si son masque est correct.
- **Effets III** : passe séparée sur le fond initialement transparent ; la silhouette opaque du livre reste hors de ce masque. Les effets sont ensuite ramenés à trois couleurs claires. Les effets peuvent être coupés aux bords de l'image.

Les trois nouveaux masques ont été construits pour la référence 64 × 64 fournie dans l'ancien kit. Sur cette image, ils sont alignés sur la grille 4 × 4, chacun est connexe et ne contient aucun trou entièrement entouré. Le bandeau contient la boucle et la couverture la recouvre aussi. **Leur interprétation géométrique reste un prototype à vérifier visuellement**, surtout si votre référence chargée est différente. Il faut protéger toutes les pages, y compris leurs ombres : une zone de page oubliée dans le masque 05 pourrait être modifiée si elle est aussi dans un autre masque.

## Couleurs et grille

Les images générées pour la couverture et l'effet sont ramenées à **16 × 16**, puis agrandies sans interpolation en **64 × 64**. Cela donne des blocs 4 × 4 dans ces parties **si les masques et la référence chargés restent eux aussi alignés sur cette grille** ; une retouche manuelle non alignée peut casser la grille.

Pour la couverture, les valeurs produites par l'IA sont converties en trois couleurs fixes : vert `#4D6945`, violet foncé `#463451` et jaune `#D6C74A`. Les couleurs sont imposées mécaniquement, et non simplement demandées dans le prompt. Le bandeau est d'une seule couleur ; la boucle reprend les couleurs dorées de la référence. Après collage, le total de couleurs de l'image entière peut dépasser trois, car les pages et autres matières sont conservées séparément.

**Limites :** le seuil de couleur ne sait pas reconnaître des verrues ; il peut créer de mauvaises formes ou une quantité insuffisante de détails. La couleur de base n'est pas garantie majoritaire, et les niveaux ne sont pas garantis visuellement plus riches. Canny, le VAE et les prompts ne garantissent pas la qualité du pixel art. L'alpha des effets reste estimé par un seuil : un bloc opaque indésirable ou un effet invisible sont possibles. Aucun contrôle autonome de ressemblance ou de qualité n'est inclus.

Contrôles effectués : comparaison des sélections conservées, liens et ordre du graphe, quatre samplers accessibles, trois sorties, connexité et absence de trous des masques fournis, simulation des collages et de la grille. Ces vérifications ne remplacent pas un essai ComfyUI réel ni la vérification des images effectivement sélectionnées dans le Cloud.
