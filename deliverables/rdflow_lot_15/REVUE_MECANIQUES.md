# Lot 15 — revue des mécaniques et directions visuelles

Les motifs et auras sont des **intentions de génération**, pas des rendus. Les descriptions et prompts complets sont dans `CHOIX_ET_PROMPTS.md`. Les éléments ci-dessous distinguent notamment vers qui va le mouvement et où se trouve l’impact.

| Enchantement | Mécanique et composition propre |
|---|---|
| monster_fishing | Remonter une créature aquatique : calamar vivant tiré d’une eau peu profonde. |
| curse_of_false_bite | Une touche semble normale mais ne donne rien : flotteur, éclaboussures et carré vide. |
| curse_of_the_abyss | Prise hostile : noyé vert-bleu et signal rouge, distinct du calamar. |
| curse_of_scorching_line | Punition au pêcheur : flamme hors de l’eau, bulle d’air qui disparaît sous l’eau. |
| homing | Direction annoncée vers une cible : trident et trajectoire incurvée vers une créature. Voir anomalie potentielle ci-dessous. |
| hydro_shock | Cible mouillée, sous la pluie ou brûlante : goutte et éclair à l’impact, sur la même cible. |
| sincere_loyalty | Rappel manuel à main vide : flèche de retour vers la main ouverte. |
| scorching_prongs | Cible incendiée par le trident : flammes sur la créature touchée. |
| wind_lance | Impact repoussant : deux coins de vent vers l’extérieur, sans destruction du sol. |
| harpoon | La créature touchée est attirée vers le lanceur : lien tendu et flèche vers la main. |
| abyssal_undertow | Les créatures proches sont attirées vers l’impact : courants convergents, pas vers la main. |
| chain_lightning | Sous la pluie, l’éclair rebondit de cible en cible ; voir écart de comptage ci-dessous. |
| lingering_skewer | Dégâts répétés au fil du temps : trois traits rouges et une horloge. |
| tidecaller | Impact sur un bloc : source d’eau temporaire au-dessus du bloc. |
| sea_pogo | Impact sur un bloc en chute : grande flèche ascendante, rebond du joueur. |
| explosive_return | Retour près du propriétaire : onde de recul émise depuis la main du lanceur. |
| curse_of_the_hostile_boomerang | Retour dangereux : pointes et blessure sur la main du propriétaire. |
| curse_of_the_lightning_rod | Lancer sous la pluie : éclair sur le lanceur, pas sur l’ennemi. |
| curse_of_the_depths | Trident tenu sous l’eau : descente forcée et bulles d’air qui s’épuisent. |
| aerodynamic | Vol à moindre traînée : sillages parallèles et réguliers, sans fusée. |
| air_brake | Freinage horizontal et vertical en vol : barre d’arrêt devant les deux directions. |
| winging | Déploiement automatique après chute : quatre repères de hauteur et ailes qui s’ouvrent. |
| iron_wings | Armure ajoutée par les élytres : ailes métalliques et bouclier, sans vitesse fictive. |
| rocket_blast | Fusée en vol : poussée vers l’avant et marques de recul sur les côtés. |
| wind_rider | Accélération et sillage puissant : longues bandes de vent et flèche cyan. |
| ground_skimmer | Vitesse conservée près du sol : deux sillages au-dessus d’un sol solide. |
| curse_of_turbulence | Dérives latérales aléatoires, pires en orage : rafales irrégulières transversales. |
| curse_of_brittle_wings | Usure répétée en vol : aile fendue, jauge et horloge. |
| curse_of_the_sky_conductor | Orage : éclair sur le joueur équipé des ailes, pas sur une cible. |

## Écarts à vérifier dans le jeu

- **Homing :** l’analyse statique du handler montre un stockage générique `slb_homing` mais une activation qui lit `slb_homing_trident`. Cela pourrait empêcher l’autoguidage ; aucune exécution en jeu n’a confirmé l’effet. Le symbole illustre la mécanique annoncée.
- **Chain Lightning :** la description annonce 2, 3 ou 5 cibles supplémentaires ; la boucle visible dans le handler borne les cibles supplémentaires à `1 + niveau`, soit 2, 3 ou 4. Un test en jeu reste nécessaire pour confirmer le comportement complet ; le symbole n’encode aucun nombre précis.

Les 29 palettes et directions d’aura sont dans `DIRECTIONS_AURAS.md`. Les sprites d’un même type partagent un vocabulaire de base — canne, trident carré à trois pointes ou élytres — mais chaque effet a une génération et une composition propres : aucune famille d’amélioration enregistrée ne recoupe ce lot. Les prompts, la transparence et le contraste effectif exigent un test réel.
