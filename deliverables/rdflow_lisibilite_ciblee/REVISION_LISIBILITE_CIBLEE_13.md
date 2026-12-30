# Correctif lisibilité ciblé — casque du mineur et cibles
#
Ce correctif est partiel : il ne constitue pas une nouvelle revue de tous les motifs ni une vérification de tous les rendus. Aucun rendu RD Flow, GPU, Cloud ou essai en jeu n’a été effectué.

## Modifications

- **003** : Une main de pierre claire serre une tête sombre aux yeux ivoire ; l’immobilisation reste suggérée.
- **004** : Une tête aux yeux clairs remplace le carré anonyme dans un nuage vert clair ; sa durée ne se voit pas.
- **012** : Deux ronces claires saisissent une tête identifiable ; les huit morsures restent implicites.
- **079** : La flamme touche la tête ennemie au lieu d’un carré et d’un chevron ambigu ; la Faiblesse reste implicite.
- **097** : Une pelle claire frappe une tête reconnaissable, avec un seul choc de recul ; l’étourdissement reste implicite.
- **121** : La cible devient une tête lisible et la flèche inférieure indique l’attraction vers le tireur.
- **127** : Une sphère de vide brisée entoure une tête, au lieu de deux carrés qui suggéraient un échange.
- **182** : Un éclair relie deux têtes identifiables au lieu de deux carrés ; le critique et la pluie restent implicites.
- **205** : Un projectile touche une tête puis une flèche dorée montre le ricochet ; la cible suivante reste implicite.
- **208** : Deux flèches convergent vers une tête cible, au lieu d’un carré ; les monstres attirés restent implicites.
- **217** : Le projectile repousse une tête identifiable ; les dégâts supplémentaires restent implicites.
- **364** : Un grand casque doré porte un seul gros œil blanc et bleu à l’emplacement de la lampe ; aucun bloc de pierre. La révélation des minerais reste implicite.
- **402** : Une tête reconnaissable remplace le carré, cernée de clair avec une courte traînée ; la durée reste implicite.

## Placement et contraste

Miner’s Eye : la taille de logo est passée de 80 à 90 (maximum de la plage existante), sans déplacement vertical ni changement de couverture, ruban, auras ou ombres. La couverture nominale est vert foncé #176342, le casque demandé doré clair et l’œil blanc à pupille sombre. Ce contraste n’est qu’une intention de prompt : le modèle peut le modifier, et les shaders modulent la luminosité selon le niveau.

Une simulation géométrique utilisant un rectangle fictif placé à l’emplacement demandé pour l’œil indique que cette région pourrait échapper au masque du ruban avec le réglage actuel. Elle ne simule pas le modèle génératif ni le GPU et ne garantit ni l’œil, ni la silhouette, ni la visibilité réelle : le ruban peut toujours masquer une partie du casque. Observer les cinq niveaux rendus et ajuster au besoin.

Les 12 autres changements remplacent des cibles décrites comme carrés anonymes par des têtes aux yeux clairs, avec des formes et palettes plus précises. Aucune taille, couverture, aura, ombre ou famille partagée n’a été modifiée pour ces cas. Les anciens comptes rendus de lots peuvent décrire les motifs antérieurs : cette note prévaut pour les 13 numéros ci-dessus.

Contrôles statiques : 13 générateurs non partagés, cinq sorties Miner’s Eye reliées à la même base, graphes et shaders intacts ; seule la taille Miner’s Eye est modifiée en plus des prompts. Le modèle peut mal dessiner, fusionner des couleurs ou masquer des yeux. Aucun mécanisme automatique de contraste n’a été ajouté ; les autres cas doivent être examinés à partir de vrais rendus.
