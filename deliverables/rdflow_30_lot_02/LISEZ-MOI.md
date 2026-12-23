# RD Flow 64 — lot 02, 30 enchantements

## Avant de lancer

Ce JSON contient **30 enchantements**, 142 niveaux et 31 générateurs RD Flow 64. Une exécution complète peut donc déclencher **31 générations potentiellement payantes** et enregistrer jusqu’à 142 PNG, un par niveau. Seed fixe **1002**, batch 1, 16 étapes, images natives **64 × 64** ; aucune sortie agrandie ni sprite intermédiaire n’est enregistrée dans le dossier de résultats.

Le graphe est volumineux (**668 nœuds, 2315 liens**) : son ouverture, l’interface et l’exécution peuvent être lentes ou échouer dans certains environnements. Le calcul de l’aura ajoute des passages GLSL. Vérifie l’estimation Cloud avant toute exécution ; le temps et le coût réels ne sont pas connus. Le nœud GLSL peut en outre créer des images internes temporaires distinctes des fichiers de sortie.

**Aucun rendu ComfyUI, RD Flow ou Cloud n’a été effectué pour ce JSON.** Les vérifications sont hors ligne ; les auras produites, leur transparence et la reconnaissance des sprites restent à tester dans ton environnement. L’exécution peut être coûteuse : évite les relances répétées en cas d’erreur.

## Chargement

Le workflow est construit à partir de ton `workflow_unique_enchantements_11_20999.json` (SHA-256 `4e431618968421843f7d2d5e5325d44d7517b3486fecbf58ce539666b98f091d`), dont les quatre noms de fichiers Cloud ont été conservés dans les nœuds `LoadImage` : livre, couverture à plat, atlas couverture/bande/boucle et atlas pages/ombres/aura. Si ces quatre images sont toujours présentes dans ton environnement, vérifie qu’elles sont reconnues. Sinon, importe les quatre PNG joints et sélectionne-les dans les nœuds 01 à 04 ; le Cloud peut leur attribuer d’autres noms.

Les fichiers joints sont les ressources précédemment fournies, mais l’identité exacte de leurs pixels avec les fichiers hachés de ton Cloud n’a pas été démontrée. Les deux atlas contiennent plusieurs masques dans leurs canaux RGB et doivent correspondre à la référence. La couverture redressée est approximative : 61 cases sur 256 étaient estimées.

## Tri, familles et niveaux

Le registre `ModEnchantments` du dépôt a servi de liste de départ. Les familles d’amélioration de `UPGRADE_FAMILIES` sont regroupées sans coupure entre les deux lots ; `sharpened_sharpness` a été rattaché visuellement aux Sharpness. Pour garder les thèmes ensemble, les trois autres effets de sang sont regroupés visuellement avec la famille Sang, et les deux Wither ensemble : cela ne prétend pas que tous ces regroupements thématiques sont des améliorations officielles.

L’ordre suit celui du registre au premier membre rencontré, en rapprochant ses autres membres, y compris ceux placés plus loin. Si une famille ne tient pas en fin de lot, un autre enchantement est avancé pour compléter 30 ; la famille commence dans le lot suivant. Les positions ci-dessous sont les **nouvelles positions**. Les 50 anciennes entrées gardent leurs maxima « normaux » de l’ancien catalogue ; les nouvelles sont limitées à 10 niveaux si nécessaire. Ainsi, par exemple, Supreme Sharpness est représenté ici aux niveaux 1 à 10, même si le registre déclare un maximum supérieur.

| Position | Enchantement | Niveaux | Niveaux avec aura |
|---:|---|---:|---|
| 031 | `bloodthirst` | 10 | 5, 6, 7, 8, 9, 10 |
| 032 | `bloodthirsty` | 5 | 3, 4, 5 |
| 033 | `blood_drinkers_edge` | 5 | 3, 4, 5 |
| 034 | `blood_pact` | 5 | 3, 4, 5 |
| 035 | `blood_transfusion` | 10 | 5, 6, 7, 8, 9, 10 |
| 036 | `blood_edge` | 5 | 3, 4, 5 |
| 037 | `wither_edge` | 5 | 3, 4, 5 |
| 038 | `wither_blade` | 1 | — |
| 039 | `minor_crit_rate` | 5 | 3, 4, 5 |
| 040 | `crit_rate` | 10 | — |
| 041 | `minor_dive_strike` | 3 | — |
| 042 | `dive_strike` | 5 | — |
| 043 | `meteoric_slam` | 5 | 3, 4, 5 |
| 044 | `sweeping_enhancement` | 5 | — |
| 045 | `reinforced_sweeping` | 5 | — |
| 046 | `annihilating_sweep` | 5 | 3, 4, 5 |
| 047 | `sweeping_fire` | 5 | — |
| 048 | `fiery_sweep` | 5 | 3, 4, 5 |
| 049 | `sweeping_burn_slash` | 5 | 3, 4, 5 |
| 050 | `unbreakable` | 1 | — |
| 051 | `soul_bound` | 1 | — |
| 052 | `beheading` | 5 | 3, 4, 5 |
| 053 | `decapitation` | 5 | — |
| 054 | `guillotine` | 10 | — |
| 055 | `army_summon` | 1 | — |
| 056 | `summon_army` | 1 | — |
| 057 | `shadow_hunt` | 5 | 3, 4, 5 |
| 058 | `plunder_wealth` | 3 | — |
| 059 | `weakness_wound` | 3 | — |
| 060 | `weakness_trauma` | 3 | — |

## Sprites, couleurs et auras

Les membres d’une famille dans ce lot partagent un même sprite de couverture généré une fois ; leur couleur et leur luminosité varient. Pour Sharpness, il s’agit d’une épée entière, verticale et centrée : **Supreme** a couverture et épée dorées par défaut. Les contrôles `INT` couvrent couverture, bandeau, boucle, pages et aura ; les familles ont en plus `couleur motif` ou `couleur épée`. Les couleurs sont des entiers RVB décimaux entre 0 et 16 777 215 ; **16 777 216** signifie conserver la couleur d’origine. Les palettes des générateurs restent modifiables.

Pour conserver des auras compréhensibles, RD Flow reçoit une consigne de couronne d’énergie en pixel art, avec centre vide et détails propres au thème. Le modèle texte-seul ne garantit pas une ouverture aux dimensions exactes : le shader utilise donc la silhouette réelle du livre pour placer l’énergie **derrière** les pixels opaques. Une étroite accroche synthétique d’un pixel évite un trou juste contre le livre ; l’extérieur suit le masque d’aura existant. Une transparence RGBA dégressive, en paliers pixel art, atténue les contours vers l’extérieur. Les niveaux actifs élargissent progressivement la bande. Les trous plus loin, la qualité des branches et les découpes aux limites de l’image dépendent du sprite généré et des masques.

Les règles d’aura antérieures restent actives ; un tirage reproductible (seed 1002) a choisi **12 enchantements sur les 60** ayant au moins 5 niveaux pour une aura progressive dès III, et deux auras auparavant limitées au dernier niveau ont été avancées au niveau précédent. Cela ne signifie pas que seuls 12 enchantements auront une aura : les auras historiques sont également conservées.

## Vérifications

Les noms, 30 enchantements distincts, niveaux, liaisons, sorties, seed, regroupements de familles et règles d’activation ont été contrôlés statiquement. Le fondu et l’absence de trou immédiat ont été simulés avec une silhouette synthétique ; ils n’ont pas été vérifiés sur un rendu RD Flow. Les 337 shaders distincts des deux lots ont été compilés après adaptation en GLSL ES 3.10 pour vérification de syntaxe seulement ; cela ne prouve pas l’exécution réelle en GLSL ES 3.00 ou dans Comfy Cloud.
