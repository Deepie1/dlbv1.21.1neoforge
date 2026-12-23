# Workflow unique corrigé — 10 enchantements RD Flow 64

Ce paquet contient **un seul workflow JSON**, plus quatre images à charger. Il remplace la version précédente qui n'intégrait pas les auras et n'exposait pas les couleurs par partie.

## Avant de lancer : coût et vérification

Le workflow complet comporte **17 générateurs RD Flow 64** : dix sprites de couverture et sept sprites d'aura. Chaque générateur utilise la **seed 1002 fixe**, un batch de 1, 16 étapes et une image native 64 × 64. Une exécution complète enregistre **39 PNG de textures finales 64 × 64**, soit un par niveau. Les sprites, les couvertures à plat et les aperçus ×4 ne sont pas enregistrés en sortie.

Vérifie l'estimation de ton déploiement Comfy Cloud avant de lancer. Le temps GPU comprend aussi le démarrage, le chargement et le téléchargement éventuel des poids ; le tarif et la durée réelle de cet essai ne sont pas connus ici. Le workflow comporte **212 nœuds** et peut être lent à afficher sur certaines configurations.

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

Chaque enchantement comporte cinq nœuds `INT` nommés **couleur couverture, bandeau, boucle, pages et aura**. Ils contrôlent tous les niveaux de cet enchantement. Les couleurs de couverture et bandeau reprennent les palettes des anciennes données, sauf Supreme Sharpness dont la couverture est désormais dorée. Par défaut, pages, boucle et couleur propre du sprite d'aura sont conservées ; une recoloration des pages ou de la boucle doit être choisie volontairement.

Dans ces nœuds, entre une couleur au format **entier RVB décimal** entre 0 et 16 777 215. La valeur spéciale **16 777 216** veut dire « conserver l'original » : elle peut aussi être utilisée pour préserver les couleurs d'origine de la couverture ou du bandeau. Exemples : noir = 0, bleu = 255, vert = 65280, rouge = 16711680, blanc = 16777215. La conversion d'un hexadécimal `#RRGGBB` est `R × 65536 + V × 256 + B`. Laisse le mode de ces nœuds sur `fixed`.

Les **couleurs des motifs générés** se règlent séparément dans le champ `palette` du générateur RD Flow correspondant. Le générateur d'aura possède son propre champ `palette` ; le réglage INT d'aura peut en plus imposer une couleur unique au collage. Modifier la couleur de fond ne change pas automatiquement la palette du motif.

Quand une couleur de couverture est imposée, le fond est recoloré uniformément ; si tu veux voir les couleurs observées de la couverture originale, mets le contrôle sur 16 777 216. La couverture redressée est issue du livre d'origine, mais 61 cases sur 256 sont estimées car cachées ou hors cadre. La projection reste approximative et peut perdre des pixels de détail.

## Taille des motifs

Le motif principal de chaque enchantement occupe une boîte plus grande et adaptée au thème ; des motifs secondaires plus petits apparaissent selon les niveaux. Pour les autres motifs, la taille reste plafonnée à trois fois celle de la boîte correspondante dans la version initiale et au canevas 64 × 64. Exception voulue pour la famille Sharpness : la boîte de l’épée occupe tout le canevas afin de couvrir la couverture de haut en bas.

Avant la composition, deux shaders détectent la zone opaque du sprite de couverture puis le recentrent avec une petite marge, par échantillonnage nearest : un sprite au centre d'une grande zone transparente ne reste plus automatiquement minuscule. Les proportions sont conservées et aucun PNG intermédiaire n'est enregistré. Cela ne corrige pas un mauvais dessin ; un pixel parasite opaque isolé peut empêcher le recadrage de bien serrer le sujet. La projection et les zones protégées peuvent encore couper une partie du motif. La visibilité réelle n'a pas été testée avec les sprites générés.

## Famille Sharpness : même épée, matériaux différents

Supreme Sharpness partage les mêmes prompt, seed **1002**, palette neutre et réglages RD Flow que l’épée de la famille dans le workflow 11–20. La forme demandée est une épée complète, verticale, centrée, couvrant la hauteur de la couverture. Comme il s’agit de deux générations séparées, ces réglages identiques ne garantissent pas un résultat strictement identique d’un workflow à l’autre.

Par défaut, **Supreme Sharpness** a une couverture dorée `#C69B36` et une épée dorée `#F5C84E`. Un sixième contrôle `INT`, **couleur épée**, règle indépendamment la couleur du matériau. Les nuances originales servent à conserver les ombres de la lame ; la luminosité augmente avec le niveau sans changer la silhouette. La projection et le masque protègent bandeau, pages et boucle : ils peuvent cacher une partie de l’épée sur la texture finale.

La famille est fondée sur les ensembles `UPGRADE_FAMILIES` du jeu : Avancé, Ultra, Extrême et Suprême sont ici traités comme des paliers liés. Les autres familles, dont Sang et Giant/Titan Slayer, sont à prolonger dans les futurs workflows lorsque leurs autres membres seront ajoutés ; ce paquet ne génère pas les enchantements 21 à 50.

## Masques et auras

Les masques locaux de couverture, bande, boucle, pages, ombres et effets extérieurs ont été regroupés dans les PNG 03 et 04. La boucle et les pages restent inchangées par défaut ; l'aura est limitée au masque extérieur et ne recouvre pas les pixels opaques du livre. Les ombres sont appliquées après les motifs, le bandeau et les effets, en excluant les pages et la boucle selon les masques locaux.

Les règles reprises des anciennes données sont :

- **001 Supreme Sharpness** : aura aux niveaux 5 à 10 ;
- **002 Blood Drinkers Edge** : aura aux niveaux 3 à 5 ;
- **003 à 005** : pas d'aura extérieure dans les règles d'origine ;
- **006 à 010** : aura au dernier niveau.

Les prompts d’aura décrivent maintenant une **couronne d’énergie complète** en pixel art, avec une ouverture centrale, des rayons ou des volutes propres au thème (or radiant, sang, miasmes, éclipse, faille…). Le sprite est placé une fois à l’échelle du livre, puis découpé au voisinage de sa silhouette et dans le masque extérieur. Quand l’aura est active sur plusieurs niveaux, la zone autorisée s’élargit et révèle davantage de l’énergie générée ; les niveaux d’activation restent ceux ci-dessus. La taille et la visibilité des branches dépendent du dessin généré : si celui-ci ne chevauche pas la bordure, l’aura peut être faible ou absente.

Références visuelles consultées pour les idées de composition, sans intégrer leurs images : [aura pixel art en flammes](https://particlefx.studio/effects/pixel-art-aura), [rayonnement lumineux](https://spritefusion.com/pixel-art-vfx/holy-light), [effets de feu](https://craftpix.net/product/fire-magic-effects-pixel-art/).

## Vérifications effectuées

Graphe de 212 nœuds / 644 liens, types des ports, seed fixe et règles d'aura contrôlés statiquement. Les protections des masques, le recadrage et les changements entre niveaux ont été testés avec des formes synthétiques, pas des images IA. La syntaxe des 98 shaders a été compilée après adaptation pour un compilateur GLSL ES 3.10 ; cela ne remplace pas une exécution réelle en GLSL ES 3.00 dans ton Cloud. Aucun appel payant ni test GPU n'a été effectué.
