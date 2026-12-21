# Livres progressifs 64 × 64 — prototype PixelLab

## État important

**Prototype préparé et vérifié avec un fournisseur et des tenseurs simulés, mais pas importé ni exécuté dans Comfy Cloud, et aucune image n’a été générée.** Ce kit n’est donc pas une solution Cloud confirmée. Il utilise **PixelLab uniquement**, pas Retro Diffusion. Il n’utilise plus FLUX ni la LoRA 32 : le service externe n’accepte pas ce chargeur LoRA local dans cet appel.

La configuration sécurisée de `PIXELLAB_API_KEY` comme variable d’environnement du processus d’un Custom Build Comfy Cloud Creator **n’a pas été démontrée**. La documentation Comfy sur les Secrets concerne des fournisseurs précis et ne garantit pas que ce secret soit exposé aux nœuds personnalisés. La connectivité sortante du Build vers PixelLab n’a pas non plus été vérifiée. **Tant que ces deux points ne sont pas confirmés, l’exécution sur ton Cloud est bloquée.** Ne place pas une clé dans un JSON de workflow, un prompt, un fichier du dépôt ou une image, et ne la partage pas dans une conversation.

## Contenu

- `workflow_50_enchantements.json` : 50 branches, une sortie PNG par niveau, soit **264 sorties**.
- `workflows/` : 50 fichiers autonomes, un enchantement par fichier, pour éviter de dépendre d’une seule exécution massive. On peut les sélectionner séparément ; ils ne se lancent pas automatiquement en une seule opération.
- `noeud_comfy_pixellab.zip` : pack de trois nœuds Python à ajouter au Custom Build ; voir `custom_node/` pour le code lisible.
- `custom_node/reference.png` : copie exacte du PNG 64 × 64 transmis sur GitHub. Il est intégré au nœud `DLB — Livre original`.
- `apercu_masques.png` : aperçu agrandi pour vérifier visuellement le découpage des matières (ce n’est pas une image de sortie).
- `custom_node/masques/` : six images de masques **binaires** à importer dans Comfy Cloud. Les six nœuds `CHARGER MASQUE` du JSON donnent les noms : `cuir.png`, `bandeau.png`, `boucle.png`, `pages.png`, `contour.png`, `fond.png`. Les masques ont été construits pour cette seule référence ; ils sont des prototypes à examiner avant usage. Aucun masque utilisateur précédent n’a été modifié.
- `niveaux_et_prompts.json` : inventaire des 50 enchantements, maxima, palettes, descriptions et graines.

## Progression et niveaux

Chaque niveau envoie au endpoint PixelLab `/v2/inpaint` :
1. le **résultat du niveau précédent** comme `inpainting_image` ; pour le niveau I, c’est la référence ;
2. la **référence originale** comme `init_image` ;
3. le masque de la couverture et, aux niveaux permis, une zone de fond proche pour les effets.

C’est le modèle Bitforge d’inpainting classique, plus ancien que Inpaint v3, choisi parce que son schéma documente les deux images, un masque et une palette. Les deux entrées et les connexions sont contrôlées dans des tests simulés, mais l’influence réelle de chaque référence et l’évolution visuelle n’ont pas été testées. Un chaînage ne garantit pas des motifs réussis ou de plus en plus complexes.

Les niveaux proviennent des JSON de registre et de `NormalEnchantLevels` : maximum normal `min(maximum déclaré, 10)` pour le namespace du mod. Dans le code lu, `LuckyChestAutofillProcedure.maybeAddEnchantedBook` parcourt le registre et tire directement un entier entre 1 et ce maximum pour les livres de coffre ; la procédure `GenerateLuckyItem` n’est pas utilisée pour fixer ces nombres. Ce constat est statique, non une validation client en jeu. Les niveaux créés par commande au-dessus du plafond normal ne sont pas ajoutés ici.

Les anciens prompts décrivaient cinq candidats, même pour d’autres maxima. Ici, chaque niveau réel reçoit une indication thématique issue d’un ancien candidat, répartie du premier au dernier. Pour les séries de plus de cinq niveaux, certaines consignes thématiques se répètent : le niveau, l’image précédente et la graine changent, mais une différence visible n’est **pas garantie**. Les prompts de l’ancien workflow ne sont pas modifiés.

## Protections et auras

- Le livre original et les sorties restent **64 × 64**, sans recadrage ni redimensionnement. La référence 64 × 64 est elle-même constituée de cellules uniformes de **4 × 4 pixels**. Le compositeur remet les zones générées sur cette grille en choisissant une couleur par cellule ; cela peut simplifier ou dégrader un motif.
- Les masques doivent être disjoints, complets, 64 × 64 et respecter les blocs 4 × 4. Le masque `fond` doit correspondre à la transparence originale. Si ces conditions ne sont pas remplies, le nœud s’arrête. La validité géométrique ne prouve pas que chaque cellule appartient à la bonne matière.
- Les pixels de `pages` et de `contour` sont copiés depuis la référence ; les pixels du bandeau sont d’une couleur uniforme et ceux de la boucle sont or. La zone `cuir` est restreinte à trois couleurs par enchantement ; cette limite ne concerne pas le contour, les pages ou l’aura. Un contour brun d’origine peut donc rester visible autour d’une couverture d’une autre couleur.
- Les effets sont autorisés selon les anciens profils : pour les thèmes concernés à partir du niveau III, ou uniquement au dernier niveau selon le profil. Pour Miasme, la zone extérieure est activée au niveau maximal. L’effet est borné au fond proche et au canevas 64 × 64 : **il peut être coupé aux bords**. Sa teinte est éclaircie par rapport à la couleur principale et différente des couleurs connues de la référence ; elle n’est pas garantie plus claire que chaque pixel du livre. Le modèle peut ne rien dessiner, dessiner un effet incohérent ou trop rempli. Aucun juge visuel automatique n’est fourni.

## Mise en place envisagée

1. Utiliser un **Custom Build** Comfy Cloud, et y inclure `noeud_comfy_pixellab.zip` comme pack privé/interne. Le forfait Creator doit permettre les Custom Builds ; suivre la documentation officielle et vérifier les coûts de déploiement, stockage et calcul. La compatibilité effective de ce pack reste à vérifier.
2. Ouvrir un workflow JSON et charger les six PNG correspondants dans les nœuds `CHARGER MASQUE` avant exécution. Le nœud source utilise la référence intégrée : changer le livre exige de nouveaux masques et une nouvelle version du pack.
3. Vérifier auprès de Comfy qu’un secret PixelLab peut être injecté de façon sûre au **processus du Custom Build** sous le nom `PIXELLAB_API_KEY` et que ce processus peut atteindre l’API PixelLab. La page Secrets de Comfy ne suffit pas à le prouver. Si ce n’est pas possible, le nœud s’arrête avant l’appel.
4. Les appels sont bloqués tant que `APPELS PAYANTS — OFF PAR DÉFAUT` n’est pas activé. Activer ce bouton dans un workflow autorise **tous les niveaux de ce workflow** : pour le global, jusqu’à 264 appels. Chaque appel peut être facturé par PixelLab indépendamment des crédits et frais Comfy. Vérifier le tarif et le budget avant activation.
5. Les `SaveImage` produisent les PNG au fil du graphe, sous réserve de l’ordonnancement et de l’exécution Cloud. Si elles sont disponibles dans Assets → Generated, sélectionner les sorties voulues et utiliser le téléchargement groupé ZIP de Comfy. Ce parcours n’a pas été testé pour ce kit.

Les appels POST ne sont **jamais relancés automatiquement**. Après une erreur de réseau, un délai ou un plantage, vérifier l’historique PixelLab et les sorties Cloud avant toute relance : un appel peut avoir été accepté ou facturé malgré une réponse manquante. Une relance du workflow peut répéter des générations et des frais. Le workflow global peut dépasser les délais Cloud ; aucun résultat de performance n’est promis.

## Sources de référence

- Schéma et coût indicatif PixelLab : https://www.pixellab.ai/pixellab-api
- Comfy Cloud Custom Builds : https://docs.comfy.org/development/deploy/cloud-custom-builds
- Portée des Secrets Comfy Cloud : https://docs.comfy.org/cloud/api-keys-and-secrets
