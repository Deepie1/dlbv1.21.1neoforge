# Lot 03 — logos lisibles sans décoration en quatre coins

## Utilisation

Importe et exécute **séparément** chacun des trois JSON, un job à la fois. Les familles restent ensemble. Ce lot continue l’ordre des deux premiers : enchantements 061 à 090. Il produit 121 textures finales PNG 64 × 64 (aucun upscale enregistré). Des aperçus temporaires internes aux nœuds GLSL peuvent néanmoins être rapportés par Cloud.

| Partie | JSON | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---|---:|---:|---:|---:|
| 01 | `lot_03_partie_01.json` | 14 | 44 | 30 | 800 / 1000 |
| 02 | `lot_03_partie_02.json` | 10 | 48 | 23 | 820 / 1000 |
| 03 | `lot_03_partie_03.json` | 6 | 29 | 11 | 485 / 1000 |

Les liens estimés comptent une image par entrée et une image de sortie pour chaque shader, plus les PNG finaux, avec batch 1. C’est un calcul d’après le code ComfyUI GLSL consulté : **Cloud n’a pas été exécuté**, et le décompte réel peut dépendre de sa version. Les graphes restent volumineux et peuvent être lents à ouvrir ou à exécuter.

## Emblèmes et niveaux

Chaque grand emblème privilégie une **forme principale reconnaissable**, inspirée du nom ou de l’effet décrit dans le jeu, plutôt qu’une scène complexe. Par exemple, Lone Wolf demande une tête de loup blanc de face et Blaze Sanctuary une tête carrée de Blaze Minecraft. `CHOIX_DES_LOGOS.md` résume les 30 choix. Chaque enchantement a aussi un prompt pour un **petit sprite complémentaire** répété autour. `PROMPTS_ET_EFFETS.md` rassemble les descriptions de référence et les prompts complets en anglais utilisés par RD Flow. Les nœuds RD Flow permettent de les modifier avant exécution. Tree Felling et Lumberjack partagent la même base de famille, le même prompt et la seed ; la coloration et la progression diffèrent.

La position du grand emblème et des petits sprites varie selon le livre. Aucune disposition en cadre ou en clous aux quatre coins : les petits motifs forment des accents asymétriques. Conserver ce principe pour les lots suivants. En montant de niveau, l’emblème s’agrandit, les petits sprites augmentent en taille et passent de deux à trois, disposés asymétriquement hors des quatre coins, leur luminosité et les ombres évoluent ; des auras progressives sont prévues pour certains enchantements. **Blaze Sanctuary n’a qu’un niveau** dans le registre et n’a donc pas de progression entre niveaux. Les auras sont des images fixes, pas des animations.

Projection derrière les masques de couverture, bandeau, boucle et pages ; ces éléments sont protégés. Le recadrage et la projection nearest peuvent faire perdre des petits détails. La couverture redressée est approximative : 195 cases sur 256 observées et 61 estimées.

## Coût et configuration

RD Flow 64 natif, seed **1002**, 16 étapes, batch 1, images transparentes. Il y a **64 générations RD Flow** au total : 29 grands emblèmes et 29 petits sprites (la famille Tree Felling/Lumberjack partage sa base), plus 6 sprites d’aura. Ces générations sont potentiellement payantes ; les jobs séparés peuvent entraîner plusieurs chargements et démarrages. Vérifie le coût Cloud avant de les lancer : le coût réel n’est pas connu ici.

Les quatre PNG joints sont les ressources utilisées auparavant. Les noms hachés du workflow Cloud d’origine restent dans les nœuds `LoadImage`. Si les images ne sont pas retrouvées, recharge et sélectionne les PNG correspondants ; leur identité avec les fichiers hachés du Cloud n’a pas été démontrée.

## Contrôles et limites

Liaisons, couverture des niveaux, paramètres et conservation des familles ont été vérifiés hors ligne. Les placements ont été testés avec des formes synthétiques, et la syntaxe des shaders après adaptation GLSL ES 3.10. **Aucune inférence RD Flow, exécution GPU ni validation Cloud ou visuelle n’a été effectuée.** Les prompts ne garantissent pas que l’IA dessinera fidèlement les emblèmes ni que les petits sprites ou auras resteront visibles après projection : un vrai rendu devra le confirmer.

## Contenu par partie

### Partie 01

- `brutal`
- `mighty_strike`
- `sighing_strike`
- `flint_strike`
- `poison_scar`
- `predators_scent`
- `sense`
- `desperate_kill`
- `food_power_strike`
- `devour`
- `experience_harvest`
- `blaze_sanctuary`
- `straight_punch_gauntlet`
- `lone_wolf`

### Partie 02

- `mass_slaughter`
- `sluggish_weakness`
- `heavy_slow_hit`
- `duelists_mastery`
- `blazing_trauma`
- `blazing_soul_sweep`
- `sweeping_strike`
- `sweeping_slash`
- `agony_breaker`
- `focused_ambush`

### Partie 03

- `cavalier`
- `leader`
- `peerless`
- `poison_fang`
- `tree_felling`
- `lumberjack`
