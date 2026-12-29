# Revue 1–15 : premier correctif partiel, pas la revue complète

Cette livraison ne remplace que cinq parties de workflows de l’archive 1–15 précédente. Elle ne constitue **pas** une revue individuelle complète des 449 enchantements ; l’inventaire est effectué, mais les décisions individuelles et corrections restantes ne sont pas finalisées. Les autres parties restent celles de l’archive antérieure. Aucun résultat réel n’a été rendu.

## Cinq motifs modifiés

- **13 Verdant Sap Bloom** : la racine saisit une tête de monstre, moins abstraite qu’un carré sombre ; le délai et l’explosion ne sont pas montrés.
- **77 Heavy Slow Hit** : une flèche descendante près de la cible remplace la flèche montante stoppée, peu représentative de l’impulsion descendante visible dans le code ; la lenteur et la faiblesse restent implicites.
- **109 Chaos Nexus** : une tête de monstre et deux flèches divergentes remplacent trois carrés abstraits ; les ennemis secondaires ne sont pas dessinés et le modèle peut produire des flèches mal orientées.
- **139 Mystic Mind** : un cerveau reconnaissable et une orbe verte remplacent la tête de profil ; le rythme et la quantité d’expérience restent implicites.
- **316 Undead Curse** : une grande encoche abîme l’épée près du crâne, pour mieux suggérer une malédiction plutôt qu’un bonus contre morts-vivants ; le malus sur les autres cibles reste implicite.

Seuls les prompts des générateurs principaux changent : aucun shader, aucune aura, aucun ruban, couleur, ombre ou connexion n’a été modifié. Les bases partagées et les nombres de niveaux restent inchangés. Les prompts sont des intentions, pas une preuve que le générateur les suivra ni qu’ils seront lisibles après projection sur le livre.

## Conflits description / code identifiés, pas de code de jeu changé

Dans `UniversalEnchantmentHandler.java` aux blocs `heavySlowHit` / `slowHvyWeak` :
- **76 Sluggish Weakness** : le code lu cumule jusqu’à quatre charges, applique Lenteur et Fatigue de minage, et augmente les dégâts ; la description française annonce Faiblesse et écrasement à trois charges. Aucun écrasement n’apparaît dans ce bloc. Vérifier les autres chemins et tester en jeu avant de conclure globalement.
- **77 Heavy Slow Hit** : le code applique Lenteur et Faiblesse, réduit le mouvement horizontal et ajoute −0,15 à la vitesse verticale ; il ne coupe pas simplement l’élan vertical comme le dit la description.

Dans le même fichier, blocs `sweepStrike` / `sweepSlash` :
- **81 Sweeping Strike** : le bloc utilise 30 % + 10 % par niveau, applique Lenteur aux mobs secondaires dans une boîte gonflée de 3 et ne contient pas de recul ; la description dit 35 % + 10 % et recul.
- **82 Sweeping Slash** : le bloc utilise une boîte gonflée de 2,8, 30 % de dégâts puis 1,5 dégât magique par niveau après 30 ticks ; la description annonce un rayon de 2,5 et 25 % + 8 % par niveau.
Ces observations concernent ces blocs précis, pas nécessairement tous les handlers ou mécanismes ; les descriptions de jeu n’ont pas été modifiées.

## Cœurs élémentaires : risque mesuré, correction non validée

Pour 171–177, une simulation géométrique des ressources et masques fournis indique que le ruban et d’autres masques recouvrent une fraction importante des emplacements de leurs signes. Elle suppose un logo opaque et ne simule ni le résultat RD, ni la texture ou l’alpha réels du cœur, ni le GPU : elle ne prouve pas l’aspect final. Déplacer le signe pourrait le placer hors de la silhouette générée ; aucune modification de shader n’a donc été appliquée sans rendu.

## Utilisation et limites

Les cinq JSON portent les mêmes chemins que dans l’archive globale précédente. Importer uniquement ceux à remplacer et recharger les trois images de `ressources` dans les nœuds LoadImage. Les sept cœurs ont le même prompt de base mais des générateurs séparés : ils ne garantissent pas des pixels identiques.

La source lots 1–2 ne contient que 321 des 441 niveaux déclarés (120 manquants), non inventés. Aucun rendu RD Flow/GPU/Cloud ni essai en jeu n’a été effectué. Contrôles : JSON parsés, comparaison des graphes avant/après et égalité intégrale hors cinq champs de prompt ; pas de test fonctionnel des générations.
