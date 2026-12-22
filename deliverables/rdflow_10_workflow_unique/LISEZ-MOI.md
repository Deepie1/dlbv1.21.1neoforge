# Un seul workflow — les dix premiers enchantements

Le dossier contient **un seul JSON** : `workflow_10_enchantements_39_niveaux.json`. Il couvre les dix premiers enchantements et leurs 39 niveaux normaux, avec RD Flow 64 et la seed 1002.

## Préparation

Importe le JSON dans Comfy Cloud et charge les quatre PNG fournis, dans les nœuds correspondants :

1. `reference_livre_64.png` : livre original ;
2. `couverture_aplatie_64_estimee.png` : couverture redressée ;
3. `masque_couverture_autorisee_64.png` : couverture modifiable ;
4. `masque_bandeau_et_ombres_64.png` : bandeau et ombres préparés à partir des masques antérieurs.

Choisis ces quatre fichiers ensemble : les masques sont calés sur la référence du paquet. La couverture à plat et la projection sont approximatives ; les zones cachées ont été estimées.

## Coût et fonctionnement

Une exécution complète peut lancer **10 générations RD Flow**, une par enchantement, puis enregistrer **127 images** : 10 sprites, 39 couvertures à plat, 39 livres natifs 64 × 64 et leurs 39 aperçus ×4. Vérifie le tarif de ton déploiement avant de lancer. Le coût exact et la durée ne sont pas connus ; le chargement et le téléchargement des poids peuvent être facturés en temps GPU.

Le même sprite est réutilisé pour les niveaux d'un même enchantement, avec changements de taille et de quantité et ombres progressives : ce n'est pas un nouveau dessin IA par niveau. La couverture et le bandeau sont recolorés selon les palettes antérieures ; la boucle et les pages sont protégées par les masques locaux. Les auras extérieures ne sont pas intégrées.

Le câblage, les palettes et les masques ont été vérifiés statiquement, avec une simulation synthétique des progressions. **Aucune exécution de ce workflow dans Comfy Cloud ni aucun rendu réel des dix sprites n'a été testé ici.** Le nœud GLSL et les poids RD Flow doivent être disponibles dans le déploiement ; la qualité visuelle, les détails et l'alignement restent à vérifier.
