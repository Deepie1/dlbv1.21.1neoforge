# Lot 04 — projection directe et taille de logo réglable

## Importer

Exécute **séparément** les deux JSON. Les deux réunis couvrent les enchantements 091–120 et produisent **84 textures finales PNG 64×64**. Aucun upscale ni image intermédiaire n’est enregistré ; le nœud GLSL peut toutefois rapporter des aperçus temporaires. Les six enchantements déclarés à un seul niveau n’ont pas de progression entre niveaux.

| Partie | JSON | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---|---:|---:|---:|---:|
| 01 | `lot_04_partie_01.json` | 20 | 54 | 41 | 838 / 1000 |
| 02 | `lot_04_partie_02.json` | 10 | 30 | 23 | 460 / 1000 |

L’estimation compte chaque image d’entrée et de sortie UI de chaque shader, plus les PNG finaux, batch 1, selon la version du nœud GLSL étudiée. **Le comptage réel et la vitesse Cloud n’ont pas été testés.**

## Comment sont obtenus les logos

Le grand sujet est dessiné par **un nœud RD Flow 64 dédié**, à partir de son prompt détaillé ; un **autre nœud RD Flow** génère son petit sprite thématique. Ensuite seulement, les shaders recentrent les deux puis les échantillonnent directement sur la couverture, sans image intermédiaire de montage à plat. La famille `vein_miner` / `extracting` partage les mêmes deux générateurs, prompt et seed, pour conserver sa base commune ; leurs sorties et paramètres restent distincts.

Une valeur de **40 à 90 % par côté**, définie pour chaque enchantement, règle la boîte de son grand logo ; cette valeur reste identique d’un niveau à l’autre. Elle est modifiable dans le nœud `taille du logo (% de chaque côté, 40 à 90)` de l’enchantement concerné. Le shader borne la valeur entre 40 et 90, puis l’arrondit à 26–57 cases sur 64. Le pourcentage concerne la boîte, pas la surface effectivement dessinée. Le bandeau reste protégé et peut masquer des détails. Le nœud `décalage vertical du logo` est partagé par tous les niveaux : il vaut -4 par défaut, 0 centre la boîte et les valeurs négatives la remontent, entre -12 et +12. Les bords contraignent le déplacement pour garder la boîte dans la grille. Deux à trois petits sprites sont placés asymétriquement, jamais en cadre de quatre coins. D’un niveau à l’autre, ce sont les petits sprites, leur placement, la luminosité, les ombres et certaines auras qui évoluent ; la taille du grand logo ne change pas. Les auras sont fixes, pas animées.

Seed **1002**, RD Flow 64 natif, batch 1, 16 étapes. Les champs palette des logos et petits sprites sont vides afin que RD Flow choisisse des nuances ; le fond de couverture reste uni et sa couleur est réglée séparément. `CHOIX_DES_LOGOS.md` résume les sujets, `PROMPTS_ET_EFFETS.md` donne les prompts complets, et `DIAGNOSTIC.md` explique les causes possibles des logos précédents.

## Coût, ressources et limites

Il y a **64 générations RD Flow potentiellement payantes** : 29 logos, 29 petits sprites et 6 auras. Le coût réel est inconnu ; vérifie-le avant chaque exécution. Les deux jobs peuvent aussi entraîner plusieurs chargements de modèle. Aucune dépense ni exécution Cloud n’a été engagée ici.

Les trois images nécessaires sont le livre original et les deux masques RGB ; si Cloud ne retrouve pas les noms hachés des `LoadImage`, recharge les PNG correspondants. Les ressources locales fournies ne sont pas nécessairement identiques aux fichiers Cloud d’origine : leur identité n’a pas été démontrée. La quatrième image de couverture à plat est incluse à titre de référence seulement, elle n’est plus utilisée par le workflow.

Liaisons, familles, sorties, génération séparée, alpha RGBA et masques ont été contrôlés statiquement ; le recadrage et les placements ont été testés sur des données synthétiques. Les shaders ont été compilés après adaptation GLSL ES 3.10. **Aucune inférence RD Flow, exécution GPU ni validation visuelle ou Cloud n’a été effectuée.** La lisibilité réelle, les couleurs, la progression et le décompte exact restent à vérifier ; un logo vide en sortie RD reste vide.

## Répartition

### Partie 01

- `vein_miner`
- `extracting`
- `core_harvesting`
- `molten`
- `burrowing`
- `shovel_halberd`
- `heavy_hit`
- `armor_pry`
- `shovel_blade`
- `scooping`
- `snow_remover`
- `phasing_bolts`
- `storm_strike`
- `delay`
- `sniper`
- `fan_volley`
- `chaos`
- `chaos_entropy`
- `chaos_nexus`
- `chaos_rupture`

### Partie 02

- `prismatic_brand`
- `timber_arrow`
- `miasma_arrow`
- `cinder_volley`
- `sandburst_shot`
- `piercing_barb`
- `riptide_barb`
- `voltaic_shot`
- `radiant_bolt`
- `bloodletting_bolt`
