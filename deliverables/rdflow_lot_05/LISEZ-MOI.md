# Lot 05 — enchantements 121 à 150

## Utilisation

Importer et exécuter **séparément** `lot_05_partie_01.json` et `lot_05_partie_02.json`. Les deux fichiers réunis produisent **72 PNG finaux 64×64**, sans upscale ni fichier image intermédiaire enregistré. Les nœuds GLSL peuvent néanmoins produire des aperçus temporaires.

| Partie | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---:|---:|---:|---:|
| 01 | 23 | 51 | 48 | 832 / 1000 |
| 02 | 7 | 21 | 14 | 312 / 1000 |

Le nombre de liens inclut les images d'entrée et l'aperçu de chaque nœud GLSL ainsi que les PNG finaux. C'est une estimation, pas une mesure Cloud. Les deux familles et tous les niveaux de chaque enchantement restent dans une même partie.

## Logos et projection

RD Flow 64 produit le grand emblème et le petit sprite thématique par **deux calculs distincts**. Pour `echolocation` / `omniscient_perception` et `basic_leap_power` / `leap_power`, les deux membres de chaque famille partagent réellement les mêmes deux calculs, prompts et seed ; les couleurs originales des sprites sont conservées par défaut. Les six auras ont un calcul distinct chacune. Au total : **62 générations**, potentiellement payantes, seed **1002**, batch 1, 16 étapes, fond transparent et génération native 64×64.

Les shaders recadrent les sprites puis les projettent directement sur la couverture, sans rasteriser un montage à plat intermédiaire. La boîte du grand logo est réglable entre **40 et 90 % par côté**, avec une valeur définie pour chaque enchantement et constante entre ses niveaux. Le nœud `décalage vertical du logo` vaut -4 par défaut : 0 centre la boîte, les valeurs négatives la remontent (limites -12 à +12 et bornes de l'image). Les petits sprites sont asymétriques, jamais disposés comme quatre clous dans les coins. Le bandeau et la boucle restent devant les motifs, et les pages et la silhouette sont protégées.

La taille, le nombre et la position des petits sprites, les ombres et, pour certains enchantements, les auras évoluent avec les niveaux ; les enchantements à un seul niveau ne possèdent pas de progression. Les auras sont des images fixes, pas des animations. Elles sont prévues pour :
- `brimstone` : niveaux 3, 4, 5.
- `poison_arrow` : niveaux 2, 3.
- `disarm` : niveaux 2, 3.
- `punching_armor` : niveaux 3, 4, 5, 6, 7, 8, 9, 10.
- `adrenaline` : niveaux 2, 3.
- `strafe` : niveaux 2, 3.

## Ressources, coût et limites

Les trois images utilisées sont le livre original et les deux masques RGB. Si Cloud ne retrouve pas les noms hachés des nœuds `LoadImage`, sélectionner les PNG correspondants fournis. Leur identité avec les fichiers Cloud hachés d'origine n'a pas été démontrée : vérifier leur correspondance. L'image de couverture à plat incluse est une **référence approximative**, non utilisée dans le graphe.

**Aucun test Cloud, aucune inférence RD Flow et aucune exécution GPU n'ont été effectués.** Le coût, le comptage réel des liens, le dessin produit par RD Flow et la lisibilité des textures restent inconnus. Vérifier le coût avant toute exécution. Les contrôles effectués sont statiques, synthétiques et de syntaxe GLSL ES 3.10 adaptée.

La projection géométrique reste approximative et n'a pas été calibrée avec une mire réelle. Le recadrage et le nearest peuvent encore perdre des détails ; le bandeau peut masquer une partie du motif. Un sprite déjà vide ou mal dessiné ne peut pas être corrigé par le montage.

## Répartition

### Partie 01

- `null_shot`
- `entropy_bolt`
- `brimstone`
- `scatter`
- `torch`
- `poison_arrow`
- `warp`
- `leech`
- `thunderstruck`
- `meteor`
- `disarm`
- `grapple`
- `commander`
- `illager_commander`
- `undead_commander`
- `echolocation`
- `omniscient_perception`
- `veil`
- `mystic_mind`
- `assimilation`
- `inner_fear`
- `wardenspine`
- `punching_armor`

### Partie 02

- `adrenaline`
- `strafe`
- `amphibious`
- `slide`
- `dash`
- `basic_leap_power`
- `leap_power`
