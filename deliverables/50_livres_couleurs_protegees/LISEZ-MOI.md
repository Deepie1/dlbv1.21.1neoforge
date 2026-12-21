# 50 livres — prototype à couleurs et pages protégées

Importe `workflow_50_livres_couleurs_protegees.json` comme workflow Comfy. Il reprend les **50 premiers enchantements du dernier JSON**, les 50 prompts individuels correspondants sont conservés. Les six passes IA et la LoRA 32 restent branchées.

## Changements effectifs dans le graphe

- **Couverture :** sur la partie du masque de couverture qui n’empiète pas sur les autres masques, le rendu final est composé à partir d’une couleur principale et deux couleurs de détail définies par enchantement. Ces trois couleurs sont les mêmes pour les cinq livres de la planche. Les détails sont extraits par différence entre le rendu IA et l’image de référence, puis filtrés : ce procédé ne comprend pas le motif et peut produire trop peu de détails ou des formes sans intérêt. Il ne garantit pas que la couleur de base reste majoritaire.
- **Bandeau :** les masques supérieur et inférieur reçoivent exactement la même couleur unie pour chaque planche. La couleur varie selon l’enchantement, pas selon la position du livre.
- **Boucle :** couleur unie or `#C6A365`, identique sur les cinq livres et les 50 planches.
- **Pages :** les deux zones de pages sont copiées depuis la référence d’origine après les six passes. Aucun nouveau dessin n’est appliqué à ces pixels. Le pourtour et les autres pixels non sélectionnés reviennent eux aussi de la référence d’origine.
- **Masques :** binarisation avant composition ; la couverture exclut les masques du bandeau, de la boucle et des pages. Priorité aux pages en cas de chevauchement.
- **Denoise :** les six KSampler passent expérimentalement de `1` à `0,55`, en gardant 50 étapes, CFG 1,5 et la LoRA 32 force 1. Les réglages peuvent nécessiter des ajustements ; aucune qualité n’est garantie.

### Limite essentielle des masques

Ces protections s’appliquent **aux pixels délimités par les PNG effectivement chargés**, pas à une segmentation sémantique magique. Les PNG actuels sont des prototypes tracés sur une grille grossière : un vrai morceau de page, de bandeau ou de contour qui se trouve hors de son masque peut encore être mal traité. Les aperçus Cloud et la correspondance avec la référence 54 doivent être vérifiés. Les couleurs de la référence en dehors des masques restent inchangées et peuvent inclure des nuances JPEG ; la limite de trois couleurs concerne uniquement le masque de couverture corrigé.

## Auras et poussières

Par sécurité, le nœud **« AURAS — 0 désactivées (recommandé), 1 autorisées » est à 0**. Aucun effet extérieur ne sera visible ainsi, **y compris les poussières maximales de Miasme** : ce point reste à valider et ne doit pas être considéré comme terminé.

Si tu choisis de passer sa valeur à `1`, le graphe peut laisser apparaître certains effets autorisés par les masques précédents. Il les recolore dans une couleur claire associée au thème, vérifie cette couleur contre l’image protégée et annule l’aura en cas de collision. La vérification utilise une réduction 1×1 **interne au contrôle**, pas un redimensionnement de l’image finale. Un filtrage retire les très petits points, mais ne sait pas dire si l’effet représente quelque chose de beau ou de pertinent : des formes incohérentes restent possibles. La couleur claire est comparée à la palette thématique, pas au blanc des pages ou du fond.

## Vérifier les fichiers Cloud

Les sélections d’images du JSON précédent ont été conservées, pas les fichiers eux-mêmes. Vérifie la référence au **54** et ton masque original au **78**. Les masques restent aux nœuds 975, 978, 981, 984, 987 et 990 pour les matières, 993 et 5109 pour les effets ; 5112 est conservé mais inutilisé pour ces 50 premières sorties. Si nécessaire, recharge les PNG correspondants depuis le dossier `masques`. L’ancienne note du workflow les énumère également. Le masque original utilisateur n’a pas été modifié ou remplacé.

## Coût et état de validation

**50 sorties actives × 6 KSampler × 50 étapes = 300 passes**, comme demandé auparavant. Le post-traitement ajoute beaucoup de nœuds et agrandit le fichier : il ne garantit pas de résoudre `Fetch timeout`. Vérifie la file et l’historique avant toute relance pour éviter les doublons et crédits imprévus.

Les vérifications livrées sont statiques et synthétiques. **Aucun import ou rendu Comfy Cloud n’a été exécuté**, la disponibilité exacte des nœuds dans ta version n’est pas prouvée et aucun juge visuel ni circuit autonome de correction n’a été ajouté. Aucun recadrage ou redimensionnement final n’a été ajouté.

`palettes_50.json` est un inventaire lisible ; il n’est pas à charger dans Comfy. Les couleurs sont directement dans les nœuds du workflow et peuvent y être ajustées.
