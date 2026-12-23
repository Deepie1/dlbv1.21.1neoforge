# Lots 01–05 harmonisés

## Importer

Les **14 JSON** doivent être exécutés **séparément**, jamais fusionnés en un seul job Cloud. Ils couvrent **150 enchantements** et **598 PNG finaux 64×64** ; aucun upscale ni fichier intermédiaire n'est enregistré par un nœud SaveImage. Les nœuds GLSL peuvent cependant rapporter des aperçus temporaires.

| Lot | JSON | PNG finaux | Générations RD Flow | Liens UI estimés |
|---:|---|---:|---:|---:|
| 01 | `lot_01_partie_01.json` | 42 | 37 | 644 / 1000 |
| 01 | `lot_01_partie_02.json` | 70 | 5 | 850 / 1000 |
| 01 | `lot_01_partie_03.json` | 64 | 13 | 828 / 1000 |
| 01 | `lot_01_partie_04.json` | 3 | 2 | 46 / 1000 |
| 02 | `lot_02_partie_01.json` | 61 | 14 | 762 / 1000 |
| 02 | `lot_02_partie_02.json` | 55 | 21 | 740 / 1000 |
| 02 | `lot_02_partie_03.json` | 26 | 13 | 372 / 1000 |
| 03 | `lot_03_partie_01.json` | 54 | 35 | 808 / 1000 |
| 03 | `lot_03_partie_02.json` | 59 | 27 | 828 / 1000 |
| 03 | `lot_03_partie_03.json` | 8 | 2 | 106 / 1000 |
| 04 | `lot_04_partie_01.json` | 54 | 41 | 838 / 1000 |
| 04 | `lot_04_partie_02.json` | 30 | 23 | 460 / 1000 |
| 05 | `lot_05_partie_01.json` | 51 | 48 | 832 / 1000 |
| 05 | `lot_05_partie_02.json` | 21 | 15 | 312 / 1000 |

L'estimation compte les PNG finaux et, pour chaque shader, chaque image d'entrée et son aperçu de sortie. Elle dépend de la version étudiée du nœud GLSL ; **le comptage réel Cloud n'a pas été mesuré**. Les familles restent dans une même partie.

## Ressources

Les trois images utiles dans chaque workflow sont fournies : `reference_livre_64.png` pour le livre original, `masques_livre_couverture_bande_boucle.png` pour les masques RGB et `masques_pages_ombres_aura.png` pour pages, ombres et aura. Si les noms hachés des nœuds LoadImage ne se résolvent pas, sélectionner les trois fichiers correspondants. L'identité des fichiers locaux avec les fichiers Cloud hachés d'origine n'a **pas** été démontrée : vérifier leur correspondance avant lancement. `couverture_aplatie_64_estimee.png` est une référence informative approximative, pas une entrée des JSON.

## Règles harmonisées

- RD Flow 64 natif, seed **1002**, fond transparent, batch 1, 16 étapes. Un calcul dessine le grand emblème et un calcul distinct dessine les petits sprites. Les membres d'une famille partagent leur base, mais les versions plus puissantes utilisent des couleurs, une taille et/ou des effets différenciés. Les sept Sharpness partagent une même grande épée centrée à 86 % ; Supreme conserve épée et couverture dorées.
- La taille du grand emblème est fixée par enchantement entre **40 et 90 % par côté**, constante entre ses niveaux et ajustable via `taille du logo`. Les yeux de `sense`, `burrowing`, `echolocation` et `omniscient_perception` sont explicitement demandés et remontés pour limiter l'occlusion par le bandeau. Le modèle peut néanmoins ne pas les dessiner correctement.
- Les petits sprites sont asymétriques lorsqu'ils sont utilisés, sans quatre clous en coins. **40 enchantements** sont montés sans petit sprite quand leur logo suffit. Pour conserver les calculs demandés, les générateurs et leurs aperçus restent présents et sont exécutés même dans ces cas : cela n'économise pas de coût.
- La projection directe part des sprites recadrés et ne rasterise pas de montage à plat intermédiaire. Sa géométrie est toujours **approximative** ; le bandeau et la boucle peuvent masquer une partie du sujet, et le nearest peut perdre des détails. La silhouette et la composition du bandeau, de la boucle et des pages restent inchangées par le motif. **L’ombre calculée dans le masque d’origine s’applique aussi au ruban et aux autres zones concernées**, comme demandé ; sa teinte apparente peut donc varier avec le niveau.
- Les familles conservent leurs niveaux et auras précédemment prévus : **46 enchantements ont une aura**, pas nécessairement à tous les niveaux. Les 46 prompts d'aura décrivent chacun une silhouette et une direction propres. Le shader utilise les pixels du sprite sans y superposer de motif périodique ; derrière le livre, leur alpha s'atténue vers l'extérieur et vers les bords du canevas, avec une marge de 3 pixels sans aura. Le livre lui-même peut toucher le bord. Un sprite vide ou caché sous le livre peut ne produire aucune aura visible ; sa visibilité et sa transparence en jeu restent à vérifier.
- Les rubans ont une couleur de base par enchantement, fixe entre ses niveaux et réglable par `couleur bandeau` ; l’ombre prévue par le masque peut ensuite en modifier la teinte visible. La boucle change d'apparence pour **22 des 150 enchantements** livrés, selon le plan global de **67 sur 449** (les 45 autres concernent les futurs lots). Argent, cuivre ou teintes de pierres précieuses sont des recolorations ombrées de la boucle d'origine, non des géométries de gemmes. `couleur boucle` est réglable ; `16777216` conserve l'original.

## Coût et limites

Les 14 parties comprennent **296 générations RD Flow** potentiellement payantes. Le coût réel, le temps d'exécution et la comptabilisation Cloud sont inconnus : les vérifier avant lancement. Aucune génération Cloud, inférence RD, exécution GPU, validation en jeu ou comparaison avec un vrai sprite n'a été effectuée ici. Les graphes, paramètres, masques et placements ont été vérifiés statiquement et sur des mires synthétiques ; la syntaxe a été compilée après adaptation GLSL ES 3.10. Cela **ne garantit pas la qualité visuelle réelle** ni la bonne apparence des auras.

Les 125 descriptions de petits sprites ont été enrichies par sujet. Les familles partagent toujours leurs générateurs et prompts de base, conformément au choix demandé : ils ne sont pas uniques par enchantement. Consulter `AUDIT_PROMPTS_COULEURS_AURAS.md` avant utilisation. Consulter aussi `CHOIX_DES_LOGOS_ET_AURAS.md`, `PROMPTS_ET_EFFETS.md` et `PLAN_BOUCLES_449.md`.

Cette version ajoute un contraste calculé entre l'aura et le réglage de couverture, épaissit légèrement dans les prompts les épées et outils concernés, et rétablit la recoloration dorée de l'épée Supreme sans changer sa forme de base partagée. Remplacer les versions précédentes plutôt que les mélanger. Voir `AUDIT_CONTRASTE_OUTILS.md` et `AUDIT_AURAS_TRANSPARENCE.md` pour les limites.
