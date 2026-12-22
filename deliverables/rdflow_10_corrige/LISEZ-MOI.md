# Workflow unique corrigé — 10 enchantements RD Flow 64

Ce paquet contient **un seul workflow JSON**, plus quatre images à charger. Il remplace la version précédente qui n'intégrait pas les auras et n'exposait pas les couleurs par partie.

## Avant de lancer : coût et vérification

Le workflow complet comporte **17 générateurs RD Flow 64** : dix sprites de couverture et sept sprites d'aura. Chaque générateur utilise la **seed 1002 fixe**, un batch de 1, 16 étapes et une image native 64 × 64. Une exécution complète enregistre **39 PNG de textures finales 64 × 64**, soit un par niveau. Les sprites, les couvertures à plat et les aperçus ×4 ne sont pas enregistrés en sortie.

Vérifie l'estimation de ton déploiement Comfy Cloud avant de lancer. Le temps GPU comprend aussi le démarrage, le chargement et le téléchargement éventuel des poids ; le tarif et la durée réelle de cet essai ne sont pas connus ici. Le workflow comporte **211 nœuds** et peut être lent à afficher sur certaines configurations.

**Aucun rendu ni exécution de ce JSON dans Comfy Cloud n'a été réalisé ici.** Les branchements, masques locaux, règles d'activation et shaders ont été contrôlés hors Cloud, mais la compatibilité effective du nœud expérimental GLSL Shader, des nœuds RD Flow et du déploiement n'est pas garantie. Si tu observes un message de nœud manquant ou une erreur, ne relance pas plusieurs fois : conserve le message.

Les PNG déjà enregistrés par un ancien workflow ne sont ni supprimés ni modifiés. Le nœud GLSL peut créer ses propres images temporaires internes pour l'interface, distinctes des textures sauvegardées en sortie.

## Charger le workflow

1. Importe `workflow_unique_10_enchantements_corrige.json`.
2. Dans les nœuds 01 à 04, charge les images **de ce même paquet** :
   - 01 : `reference_livre_64.png` ;
   - 02 : `couverture_aplatie_64_estimee.png` ;
   - 03 : `masques_livre_couverture_bande_boucle.png` ;
   - 04 : `masques_pages_ombres_aura.png`.
3. Vérifie qu'aucun de ces nœuds ne signale une image manquante et que RD Flow 64 Loader, RD Flow 64 Generate et GLSL Shader sont disponibles.

Les PNG 03 et 04 sont des **atlas de masques RGB** : leurs canaux représentent différentes parties. Ne les remplace pas par un masque en niveaux de gris. Ils sont calés sur la référence fournie ; l'identité avec les anciens fichiers hachés de Cloud n'a pas été démontrée.

## Couleurs par partie

Chaque enchantement comporte cinq nœuds `INT` nommés **couleur couverture, bandeau, boucle, pages et aura**. Ils contrôlent tous les niveaux de cet enchantement. Les couleurs de couverture et bandeau reprennent les palettes des anciennes données. Par défaut, pages, boucle et couleur propre du sprite d'aura sont conservées ; une recoloration des pages ou de la boucle doit être choisie volontairement.

Dans ces nœuds, entre une couleur au format **entier RVB décimal** entre 0 et 16 777 215. La valeur spéciale **16 777 216** veut dire « conserver l'original » : elle peut aussi être utilisée pour préserver les couleurs d'origine de la couverture ou du bandeau. Exemples : noir = 0, bleu = 255, vert = 65280, rouge = 16711680, blanc = 16777215. La conversion d'un hexadécimal `#RRGGBB` est `R × 65536 + V × 256 + B`. Laisse le mode de ces nœuds sur `fixed`.

Les **couleurs des motifs générés** se règlent séparément dans le champ `palette` du générateur RD Flow correspondant. Le générateur d'aura possède son propre champ `palette` ; le réglage INT d'aura peut en plus imposer une couleur unique au collage. Modifier la couleur de fond ne change pas automatiquement la palette du motif.

Quand une couleur de couverture est imposée, le fond est recoloré uniformément ; si tu veux voir les couleurs observées de la couverture originale, mets le contrôle sur 16 777 216. La couverture redressée est issue du livre d'origine, mais 61 cases sur 256 sont estimées car cachées ou hors cadre. La projection reste approximative et peut perdre des pixels de détail.

## Taille des motifs

Le motif principal de chaque enchantement occupe une boîte plus grande et adaptée au thème ; des motifs secondaires plus petits apparaissent selon les niveaux. La taille reste plafonnée à trois fois celle de la boîte correspondante dans la version initiale et au canevas 64 × 64.

Avant la composition, deux shaders détectent la zone opaque du sprite de couverture puis le recentrent avec une petite marge, par échantillonnage nearest : un sprite au centre d'une grande zone transparente ne reste plus automatiquement minuscule. Les proportions sont conservées et aucun PNG intermédiaire n'est enregistré. Cela ne corrige pas un mauvais dessin ; un pixel parasite opaque isolé peut empêcher le recadrage de bien serrer le sujet. La projection et les zones protégées peuvent encore couper une partie du motif. La visibilité réelle n'a pas été testée avec les sprites générés.

## Masques et auras

Les masques locaux de couverture, bande, boucle, pages, ombres et effets extérieurs ont été regroupés dans les PNG 03 et 04. La boucle et les pages restent inchangées par défaut ; l'aura est limitée au masque extérieur et ne recouvre pas les pixels opaques du livre. Les ombres sont appliquées après les motifs, le bandeau et les effets, en excluant les pages et la boucle selon les masques locaux.

Les règles reprises des anciennes données sont :

- **001 Supreme Sharpness** : aura aux niveaux 5 à 10 ;
- **002 Blood Drinkers Edge** : aura aux niveaux 3 à 5 ;
- **003 à 005** : pas d'aura extérieure dans les règles d'origine ;
- **006 à 010** : aura au dernier niveau.

Le même sprite de couverture est réutilisé pour les niveaux du même enchantement, avec augmentation de taille, de nombre et d'ombres : c'est une progression de composition, pas une génération distincte à chaque niveau. Le sprite d'aura est lui aussi réutilisé là où les règles l'activent. Pour 001 et 002, sa composition s'agrandit, se déplace et gagne des branches entre ses niveaux actifs ; les auras de 006 à 010 restent limitées au dernier niveau. Les masques limitent le placement ; ils ne garantissent pas que le sprite généré soit reconnaissable ni que toutes les parties de l'aura restent visibles.

## Vérifications effectuées

Graphe de 211 nœuds / 634 liens, types des ports, seed fixe et règles d'aura contrôlés statiquement. Les protections des masques, le recadrage et les changements entre niveaux ont été testés avec des formes synthétiques, pas des images IA. La syntaxe des 98 shaders a été compilée après adaptation pour un compilateur GLSL ES 3.10 ; cela ne remplace pas une exécution réelle en GLSL ES 3.00 dans ton Cloud. Aucun appel payant ni test GPU n'a été effectué.
