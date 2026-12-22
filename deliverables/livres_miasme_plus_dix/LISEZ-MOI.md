# Miasme + les dix enchantements suivants

Ce dossier contient **un seul JSON de workflow**. Il part du fichier que tu as enregistré sur GitHub (commit `52431ac`, SHA-256 du JSON source `662c2398434320be14e504546baafa084a02eff87e503fc29fc0f66e2062cf82`). Miasme est conservé ; les dix nouveaux enchantements sont les entrées **007 à 016**, qui le suivent dans l'inventaire utilisé précédemment. Leurs fichiers d'enchantement du registre indiquent tous un maximum de **III**.

## Ce qui est ajouté

| N° | Enchantement | Transformation demandée à l'IA et effet extérieur III |
|---|---|---|
| 007 | `plague_nova` | Plaques maladives rompues, front de spores vers l'extérieur ; pas le voile collant de Miasme. |
| 008 | `eclipse_veil` | Éclipse enchâssée et plis de voile ; croissant/couronne incomplète. |
| 009 | `null_rift` | Déchirure violette aux lèvres décalées ; éclats attirés vers la faille. |
| 010 | `horizon_gate` | Passage sombre encadré par le cuir replié ; trace qui entre et ressort. |
| 011 | `chain_collapse` | Segments liés qui se brisent en séquence ; fragments vers le point d'effondrement. |
| 012 | `sandstorm_dune` | Crêtes de dunes creusées dans la couverture ; grains portés horizontalement. |
| 013 | `tempest` | Courants turquoise et entonnoir à œil ouvert ; facettes ascendantes. |
| 014 | `thorn_maw` | Racines articulées et épines en mâchoire ; pointe de racine qui se recourbe. |
| 015 | `verdant_sap_bloom` | Racines, pousse et sève ambrée ; goutte et couronne de facettes dorées. |
| 016 | `wildwood_awakening` | Racines épaisses, troncs et canopée de banyan ; quelques spores ascendantes. |

Chaque nouvelle entrée possède trois prompts de couverture distincts, avec une progression thématique, et un prompt séparé pour l'effet extérieur du niveau III. Les effets ne sont pas tous des auras circulaires : leur direction et leur forme sont propres à l'enchantement. Les 30 couvertures et les dix formes d'effets sont **demandées à l'IA**, pas dessinées mécaniquement avec les fistules de Miasme. La forme effectivement produite n'est pas garantie.

## Attention avant de lancer

Une exécution de **toutes** les sorties peut lancer **44 passes IA facturables** : 40 nouvelles (trois couvertures et un effet III par enchantement), plus les quatre passes Miasme déjà présentes. Elle peut enregistrer 33 PNG. Aucun calcul GPU n'a été lancé pour préparer ce fichier ; le temps, le prix et la qualité ne sont pas connus.

Le graphe contient **1 286 nœuds** contre 356 dans ton fichier source. Même s'il est plus petit que l'ancien workflow qui ne s'ouvrait pas, **son ouverture et ses performances dans ton Cloud n'ont pas été testées**. Vérifie d'abord qu'il s'ouvre et que les éléments sont sélectionnés avant de lancer une génération facturée.

## Images et masques

Les sélections de tes huit nœuds d'images **01 à 08** et les modèles du fichier source ont été conservés ; les mêmes images doivent encore exister dans ton environnement Cloud. Si Comfy en signale une comme manquante, il faudra la sélectionner à nouveau. Vérifie le masque **08 — ombres**, la couverture pleine sous le bandeau et la boucle, le bandeau continu sous la boucle, les pages protégées et la zone autorisée pour les effets extérieurs.

Les nouvelles branches sont regroupées et nommées par numéro et identifiant. Elles réutilisent la référence, les masques, le checkpoint, le ControlNet Canny et le négatif commun. Chaque branche part de la référence pour I ; II part de I ; III part de II. Leurs fichiers s'enregistrent sous `livres_007_016/<numéro>_<identifiant>/niveau_01`, `niveau_02` et `niveau_03`. Les chemins Miasme ne changent pas.

## Couleurs, ombres et limites

- Chaque nouvelle couverture utilise une couleur principale identique aux trois niveaux, une couleur sombre et une couleur de détail. Le bandeau est uniforme, proche de la couverture mais distinct de ces trois couleurs ; la boucle reprend la référence. Le masque d'ombres s'applique avant le bandeau et la boucle et préserve les détails clairs.
- Le résultat 512 × 512 de l'IA est ramené directement en **64 × 64 au plus proche voisin** : il peut donc contenir des détails d'un pixel plus petits que les gros pixels de la forme de base. Cela ne garantit pas qu'ils seront beaux, lisibles ou exempts de bruit.
- Une quantification par deux seuils ramène chaque couverture aux trois couleurs du thème. Le canal de couleur est choisi selon la palette, notamment pour ne pas traiter systématiquement le violet comme du noir. Malgré cela, les seuils peuvent supprimer les détails ou produire des aplats ; les nœuds `seuil détail sombre 0,30` et `seuil détail clair 0,68` sont modifiables individuellement.
- II et III retouchent la **couverture entière**, pas seulement une nouvelle petite zone : ils reçoivent bien l'image du niveau précédent, mais peuvent modifier ou perdre ses motifs. Canny, l'inpainting et les prompts ne garantissent pas la progression, la ressemblance ou les détails thématiques.
- Les effets III sont limités au masque extérieur et recolorés en une teinte pâle distincte du thème. Leur alpha est estimé par seuil : ils peuvent disparaître, se transformer en fond opaque dans la zone autorisée, ou être coupés au bord. Les pages sont protégées seulement si le masque chargé est correct.
- Il n'y a pas de vérification ou correction visuelle autonome. Contrôles effectués localement uniquement : structure et liens du graphe, maintien des sélections d'images/modèles, niveaux déclarés dans les dix fichiers de registre, chaîne I → II → III, palettes et simulations synthétiques de collage. **Aucune ouverture ni génération Comfy/GPU réelle n'a été testée.**
