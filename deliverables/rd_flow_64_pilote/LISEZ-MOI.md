# RD Flow 64 — pilote de motif, graine 1002

## Choix fixés

- **Modèle de génération : RD Flow 64**, via les nœuds officiels `RD Flow 64 Loader` et `RD Flow 64 Generate`. Pas de SDXL, FLUX, LoRA ni ControlNet dans ce fichier.
- **Graine 1002 fixe**, batch de **1 image**, 16 étapes, guidance 4, fond transparent.
- Le modèle produit une image native **64 × 64**, enregistrée en RGBA. Une seconde sauvegarde est **la même image** agrandie en **256 × 256, nearest-exact ×4**, pour l'aperçu ; elle ne demande pas une seconde génération et n'ajoute pas de détails.
- On interprète ainsi le « ×4 » de la photo promotionnelle : les auteurs indiquent que les exemples 64 × 64 sont montrés à quatre fois leur taille. Si tu voulais plutôt quatre variantes, le batch est modifiable ; la version officielle utilise alors les graines 1002, 1003, 1004 et 1005 et le coût peut changer.

## Ce que fait réellement ce fichier

C'est un **pilote autonome d'un motif de Miasme I**, pas le workflow complet du livre. Il demande un seul amas de verrues organiques, cohérent et lisible, avec des lobes, des creux et quelques accents d'un pixel ; ce texte ne garantit pas que le modèle dessinera une verrue satisfaisante plutôt qu'un symbole ou du bruit.

**La référence du livre et sa couverture aplatie ne sont pas envoyées au modèle.** Dans le code officiel examiné, `RDFlow64Generate` reçoit le modèle, le texte, la graine, le batch, la transparence, les étapes, la guidance, l'échelle et éventuellement une palette ; il ne reçoit **ni image, ni masque, ni ControlNet**. Il ne fait donc pas d'img2img/inpainting sur notre référence. Il serait trompeur d'affirmer que ce pilote la préserve pendant la génération.

Le compositing sur la couverture aplatie, sa projection isométrique, la protection exacte de la silhouette/pages/bandeau/boucle, les ombres finales et les niveaux II–III **ne sont pas encore implémentés dans ce pilote**. Générer un motif indépendant puis le placer sur l'original est une piste à vérifier, pas une garantie de détails lisibles ni de progression. Le test précédent de projection utilisait des coins approximatifs et ne couvrait que 87 % du masque local.

## Avant d'ouvrir ou lancer

1. Vérifier que ton environnement Comfy propose `RD Flow 64 Loader` et `RD Flow 64 Generate`. Ce sont des **nœuds personnalisés officiels**, pas des nœuds SDXL natifs. Leur présence dans ton Cloud personnel n'a pas été vérifiée par moi. Comfy Cloud possède un catalogue géré ; un Custom Build peut être nécessaire si les nœuds n'y sont pas disponibles, avec des coûts possibles de GPU et de stockage. Ne pars pas du principe qu'un JSON installe les nœuds ou les poids.
2. Le modèle et son lecteur de texte pèsent ensemble environ 6,8 Go d'après les auteurs ; ils ne sont **pas inclus** dans le ZIP. Leur téléchargement et leur disponibilité dans ton environnement ne sont pas garantis.
3. Avant tout lancement, vérifier le coût affiché et les conditions de licence applicables. Le pilote exécute **une génération**, avec deux sauvegardes. Je ne connais pas le coût réel de ton compte Cloud et aucune génération n'a été lancée par moi.

Les auteurs indiquent que les poids sont destinés à un usage non commercial, que les images créées peuvent être utilisées commercialement sous les conditions de la licence, et interdisent l'entraînement d'un autre modèle sur ces images. Vérifie les conditions pour ton usage, notamment si le modèle est proposé au public via un service payant.

## Vérifications réalisées et sources

Le JSON a été comparé statiquement aux contrats des classes officielles au commit `5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b` : noms de nœuds, entrée, graine, batch, échelle et sortie `rgba`. Aucun import de ce workflow dans ComfyUI/Cloud, chargement de poids ou rendu réel n'a été effectué. Ce test statique ne démontre ni disponibilité Cloud ni qualité visuelle.

- Code et workflow officiels : https://github.com/Retro-Diffusion/rd-flow-64/tree/5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b
- Licence des poids : https://github.com/Retro-Diffusion/rd-flow-64/blob/5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b/MODEL_LICENSE.md
- Nœuds et Custom Builds Cloud : https://support.comfy.org/articles/6791455062-custom-nodes-on-cloud et https://support.comfy.org/articles/2990334646-custom-builds-run-your-own-custom-nodes-and-models-on-comfy-cloud
