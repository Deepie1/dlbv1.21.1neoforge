# Revue complète — lots 11 et 12

Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.

Les trois familles de la source gardent leur générateur de base commun ; leurs variations restent individuelles. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.

## 301 — shadow_sprint

- **Mécanique déclarée :** Sprint de l'Ombre : Augmente votre vitesse de sprint de +8 % par niveau dans l'obscurité ou pendant la nuit.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sortant d’une ombre en croissant avec trois traînées.
- **Motif demandé maintenant :** Une botte et une lune évoquent le sprint nocturne ou dans l’ombre. *Consigne exacte :* One thick dark-gray Minecraft boot faces right; one large pale crescent moon floats separately above its heel.
- **Limite :** Le seuil de luminosité et le bonus de vitesse ne sont pas indiqués.
- **Fil :** #897FAD → #E2D9F0 (lavande lunaire claire sur ombre sombre) ; couverture #454054, contraste nominal 2.70 → 7.29.
- **Aura précédemment demandée :** Ruban violet nocturne divisé en trois traits de sprint.
- **Aura demandée maintenant :** Deux traînées d’ombre filent vers la droite sous un reflet lunaire. Niveaux actifs : 2,3.

## 302 — light_walker

- **Mécanique déclarée :** Marcheur Léger : Confère +5 %/niv. de vitesse en zone éclairée (≥ 10) sans jamais piétiner les cultures.
- **Contrôle du code :** Le code applique un bonus de déplacement sous une luminosité d’au moins 10 et protège les cultures du piétinement ; les deux effets ne sont pas simultanément dessinés.
- **Motif précédemment demandé :** Botte au-dessus de trois pousses, avec soleil au-dessus du talon.
- **Motif demandé maintenant :** Une botte ne piétinant pas une pousse montre la protection des cultures. *Consigne exacte :* One thick gray Minecraft boot floats above one large green crop sprout; a visible transparent gap separates its sole from the leaves.
- **Limite :** La lumière nécessaire au bonus de vitesse n’est pas dessinée.
- **Fil :** #9DAD73 → #F5E5A7 (or de lumière sur vert de culture) ; couverture #5A6846, contraste nominal 2.47 → 4.75.
- **Aura précédemment demandée :** Trois pavés de lumière dorée et petites pousses.
- **Aura demandée maintenant :** Trois rayons solaires descendent vers une volute verte légère. Niveaux actifs : 2,3.

## 303 — slope_strider

- **Mécanique déclarée :** Marche-Pente : Ajoute +0,45 hauteur de pas, +3 %/niv. vitesse, élan en côte et immunité neige poudreuse.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur pente à trois marches et petit bloc de neige.
- **Motif demandé maintenant :** Une botte franchit une pente pour représenter la hauteur de pas. *Consigne exacte :* One thick gray Minecraft boot steps right onto a broad two-step brown hillside, with its sole clearly above the lower step.
- **Limite :** La vitesse, l’élan et l’immunité à la neige poudreuse ne sont pas détaillés.
- **Fil :** #91AD8B → #E4E4C8 (pierre claire sur pente verte) ; couverture #596757, contraste nominal 2.44 → 4.63.
- **Aura précédemment demandée :** Quatre marches de terrain, neige et traits de vitesse.
- **Aura demandée maintenant :** Une trajectoire ocre monte en pente vers un flocon clair. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 304 — shortness_of_breath

- **Mécanique déclarée :** Essoufflement : Sprinter vous étouffe (2 dégâts par seconde).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, bulle comprimée entre deux marques rouges et souffle brisé.
- **Motif demandé maintenant :** Une botte et une bulle d’air barrée évoquent l’essoufflement en sprintant. *Consigne exacte :* One thick gray Minecraft boot faces right at left; one large pale-blue air bubble crossed by a thick red diagonal bar stands at right.
- **Limite :** Les dégâts par seconde et la condition exacte de sprint restent implicites.
- **Fil :** #AD8288 → #D6EBEF (air pâle sur brun rouge) ; couverture #5F4A50, contraste nominal 2.45 → 6.58.
- **Aura précédemment demandée :** Deux équerres rouges comprimant des fragments de souffle.
- **Aura demandée maintenant :** Deux traits de compression encadrent des fragments de souffle qui s’éteignent. Niveaux actifs : 1.

## 305 — enemys_pursuit

- **Mécanique déclarée :** Poursuite Ennemie : En sprintant, octroie Vitesse III pendant 3 s à tous les monstres dans un rayon de 8 blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte poursuivie par un petit visage de monstre.
- **Motif demandé maintenant :** Un monstre derrière une botte évoque la poursuite pendant la fuite. *Consigne exacte :* One large dark square monster face with two pale eyes sits on the left; one thick gray boot faces right separately on the right.
- **Limite :** Le bonus de vitesse octroyé aux monstres et le rayon ne sont pas chiffrés.
- **Fil :** #AD857D → #F1D4C0 (ivoire de poursuite sur brun sombre) ; couverture #654E4B, contraste nominal 2.34 → 5.44.
- **Aura précédemment demandée :** Trois silhouettes sombres poursuivantes et traînées rouges.
- **Aura demandée maintenant :** Trois traînées de poursuite décalées avancent vers la droite. Niveaux actifs : 1.

## 306 — chest_tightness

- **Mécanique déclarée :** Oppression Thoracique : Subir des dégâts a une chance de vous infliger Faiblesse temporaire.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse comprimée et petite épée abaissée.
- **Motif demandé maintenant :** Deux flèches compriment une cuirasse pour l’oppression thoracique. *Consigne exacte :* One large gray Minecraft chestplate is squeezed horizontally by two broad red arrows pointing INWARD from its left and right.
- **Limite :** La faiblesse temporaire déclenchée sur dégâts reste implicite.
- **Fil :** #AD7980 → #E9D9D4 (ivoire de cuirasse sur rouge sombre) ; couverture #66494B, contraste nominal 2.22 → 5.86.
- **Aura précédemment demandée :** Deux plaques rouges comprimant un espace central.
- **Aura demandée maintenant :** Deux arcs rouges convergent sans se fermer pour la compression thoracique. Niveaux actifs : 1.

## 307 — fracture

- **Mécanique déclarée :** Fracture : Les chutes peuvent vous fracturer les jambes : lenteur et faiblesse.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Jambe et botte traversées par une fracture rouge avec éclat osseux.
- **Motif demandé maintenant :** Une jambe fracturée indique le malus déclenché par la chute. *Consigne exacte :* One large blocky gray lower leg and boot stand upright; one thick red zigzag fracture crosses the ankle.
- **Limite :** La chute elle-même, la lenteur et la faiblesse ne sont pas séparées.
- **Fil :** #AD897F → #F0E1CF (ivoire d’os sur brun) ; couverture #65504D, contraste nominal 2.37 → 5.83.
- **Aura précédemment demandée :** Fissure rouge diagonale et deux éclats osseux.
- **Aura demandée maintenant :** Une fracture rouge discontinue sépare deux petits éclats ivoire. Niveaux actifs : 1.

## 308 — wound_crack

- **Mécanique déclarée :** Plaie Béante : Fissure votre protection en retirant 2 points d'armure et 1 point de robustesse par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse à grande fissure rouge sombre.
- **Motif demandé maintenant :** Une fissure rouge dans une cuirasse évoque la perte de protection. *Consigne exacte :* One broad gray Minecraft chestplate faces forward with one thick dark-red branching crack across its center.
- **Limite :** La perte de robustesse et ses valeurs ne sont pas chiffrées.
- **Fil :** #AD888A → #F0D5CA (rose clair de fissure sur acier sombre) ; couverture #615052, contraste nominal 2.40 → 5.43.
- **Aura précédemment demandée :** Fissure marron ramifiée et trois éclats métalliques.
- **Aura demandée maintenant :** Une fissure d’armure descend et se ramifie au bord inférieur. Niveaux actifs : 2,3.

## 309 — crippled

- **Mécanique déclarée :** Estropié : Retire 1 point d'armure et 4 % de vitesse par niveau, et vous ralentit lorsque vous subissez un coup.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte à attelle brisée, flèche descendante et plaque fissurée.
- **Motif demandé maintenant :** Une botte et une flèche descendante montrent le ralentissement. *Consigne exacte :* One thick gray Minecraft boot stands on the left; one large red downward arrow stands separately on the right.
- **Limite :** La perte d’armure et le déclenchement aggravé au coup ne sont pas figurés.
- **Fil :** #AD8788 → #F1D9CD (ivoire de mouvement sur brun rouge) ; couverture #625052, contraste nominal 2.37 → 5.58.
- **Aura précédemment demandée :** Barre d’appui rouge-brun brisée et marques descendantes.
- **Aura demandée maintenant :** Un trait de mouvement brisé s’affaisse puis se dissipe. Niveaux actifs : 1,2.

## 310 — armor_damage

- **Mécanique déclarée :** Usure d'Armure : Chaque coup encaissé inflige une usure régulière supplémentaire à votre armure.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse à trois impacts et barre de durabilité descendante.
- **Motif demandé maintenant :** Une cuirasse bosselée et une flèche basse représentent l’usure supplémentaire. *Consigne exacte :* One broad gray Minecraft chestplate faces forward with two large dark shallow dents; one red downward arrow stands separately at right.
- **Limite :** La répétition à chaque coup et la durabilité exacte restent implicites.
- **Fil :** #AD8B8F → #EDE1DA (acier clair sur gris sombre) ; couverture #60575A, contraste nominal 2.28 → 5.45.
- **Aura précédemment demandée :** Quatre stries métalliques descendantes et éclats rouges.
- **Aura demandée maintenant :** Trois stries métalliques décroissantes et des éclats figurent l’usure. Niveaux actifs : 2,3.

## 311 — armor_shatter

- **Mécanique déclarée :** Fracasse-Armure : Les coups reçus ont une chance de fissurer brutalement 8 % de la durabilité max de votre armure.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse en trois morceaux séparés par des fractures rouges.
- **Motif demandé maintenant :** Une cuirasse en deux morceaux représente la cassure brutale. *Consigne exacte :* One broad gray Minecraft chestplate is broken into two large separate pieces by one thick dark-red diagonal gap.
- **Limite :** La probabilité et les 8 % de durabilité maximale ne sont pas visibles.
- **Fil :** #AD8B8F → #F1E2D6 (éclats d’acier clair sur ardoise) ; couverture #65565B, contraste nominal 2.26 → 5.47.
- **Aura précédemment demandée :** Trois dalles d’acier projetées depuis une fracture.
- **Aura demandée maintenant :** Trois éclats d’acier s’éloignent d’une cassure basse. Niveaux actifs : 1,2.

## 312 — noise_disturbance

- **Mécanique déclarée :** Tapage : Applique Faiblesse pendant 3 secondes, renouvelée chaque seconde tant que l’objet est porté.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cloche sonore, épée abaissée et flèche rouge.
- **Motif demandé maintenant :** Une cloche et une onde sonore rouge représentent le tapage. *Consigne exacte :* One large brown bell sits on the left; one thick red jagged sound stroke points right beside it.
- **Limite :** La faiblesse permanente et son renouvellement ne sont pas montrés.
- **Fil :** #AD8A9B → #F1D7CE (ivoire de cloche sur prune grise) ; couverture #64545D, contraste nominal 2.32 → 5.17.
- **Aura précédemment demandée :** Trois bandes sonores rouges en zigzag.
- **Aura demandée maintenant :** Trois ondes sonores rouges irrégulières se propagent vers la droite. Niveaux actifs : 1.

## 313 — lightning_calamity

- **Mécanique déclarée :** Calamité Foudroyante : Être blessé peut foudroyer votre propre tête.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Éclair jaune tombant sur un casque.
- **Motif demandé maintenant :** Un éclair tombe sur un casque pour la foudre dirigée contre le porteur. *Consigne exacte :* One thick yellow lightning bolt falls vertically onto one square gray Minecraft helmet beneath it.
- **Limite :** Le déclenchement sur blessure et sa probabilité restent implicites.
- **Fil :** #AD8BA5 → #FFE48C (éclair doré sur gris orage) ; couverture #5C565F, contraste nominal 2.38 → 5.67.
- **Aura précédemment demandée :** Éclair jaune descendant, deux branches et nuage sombre.
- **Aura demandée maintenant :** Un éclair jaune descendant se ramifie dans une faible traîne d’orage. Niveaux actifs : 1.

## 314 — wing_toughness_armor

- **Mécanique déclarée :** Armure d'Endurance Ailée : Réduit de 28 % les dégâts subis dans les airs ou en vol d'Élytres et octroie de l'Absorption en planant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse entourée de deux ailes à plumes carrées.
- **Motif demandé maintenant :** Une cuirasse et une aile évoquent la protection aérienne. *Consigne exacte :* One broad silver Minecraft chestplate faces forward; one large pale-blue blocky wing extends separately to its right.
- **Limite :** L’absorption et la réduction de 28 % ne sont pas figurées.
- **Fil :** #BCDAF0 → #BCDAF0 (fil conservé) ; couverture #516477, contraste nominal 4.19 → 4.19.
- **Aura précédemment demandée :** Trois plaques ailées bleu-argent et appui protecteur.
- **Aura demandée maintenant :** Deux souffles en forme de plume montent au-dessus d’un court arc protecteur. Niveaux actifs : 1.

## 315 — earth_bound

- **Mécanique déclarée :** Chaînes de la Terre : Accélère fortement votre vitesse de chute dans les airs comme sous une gravité écrasante.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte tirée vers une dalle avec poids aux chevilles.
- **Motif demandé maintenant :** Une botte descend vers la pierre pour la chute accélérée. *Consigne exacte :* One thick gray Minecraft boot points downward above one broad dark-brown stone block.
- **Limite :** La gravité supplémentaire et sa permanence ne sont pas chiffrées.
- **Fil :** #AD998A → #E6D8BC (pierre claire sur terre sombre) ; couverture #5A514C, contraste nominal 2.84 → 5.49.
- **Aura précédemment demandée :** Trois blocs lourds descendant vers une dalle.
- **Aura demandée maintenant :** Trois traînées lourdes tombent vers un nuage de poussière bas. Niveaux actifs : 1.

## 316 — undead_curse

- **Mécanique déclarée :** Malédiction des Morts-Vivants : Vos coups portent -60 % contre les morts-vivants et -40 % contre tout le reste. L'arme refuse de servir.
- **Contrôle du code :** Le handler applique une baisse des dégâts aussi aux autres cibles, moins forte que contre les morts-vivants.
- **Motif précédemment demandé :** Épée barrée devant un crâne.
- **Motif demandé maintenant :** Une épée et un crâne montrent la malédiction affectant les coups contre les morts-vivants. *Consigne exacte :* One thick silver Minecraft sword stands on the left; one large white skeleton skull sits separately on the right.
- **Limite :** La réduction est aussi appliquée aux autres cibles ; le signe ne détaille pas les pourcentages.
- **Fil :** #AD8E8B → #EAE0CF (os ivoire sur gris rouge) ; couverture #625455, contraste nominal 2.40 → 5.50.
- **Aura précédemment demandée :** Entaille rouge, petit crâne et fragments.
- **Aura demandée maintenant :** Une entaille rouge discontinue et deux poussières d’os évoquent la malédiction. Niveaux actifs : 1.

## 317 — overworld_curse

- **Mécanique déclarée :** Malédiction de l'Overworld : Vos coups portent -60 % dans l'Overworld et -30 % dans le Nether et l'End.
- **Contrôle du code :** Le handler réduit les dégâts partout, plus fortement dans l’Overworld : le motif ne chiffre pas ce comportement.
- **Motif précédemment demandé :** Épée fissurée et bloc d’herbe de l’Overworld.
- **Motif demandé maintenant :** Une épée abîmée et un bloc d’herbe évoquent la malédiction de l’Overworld. *Consigne exacte :* One thick silver Minecraft sword has a broad dark-red diagonal scratch; one square grass-and-dirt block stands separately on the right.
- **Limite :** Les malus dans les trois dimensions ne sont pas chiffrés.
- **Fil :** #93AD7D → #E6E8BD (herbe claire sur vert sombre) ; couverture #526249, contraste nominal 2.66 → 5.20.
- **Aura précédemment demandée :** Trois dalles de terre en escalier et fissure rouge.
- **Aura demandée maintenant :** Une volute de terre et une fissure rouge évoquent la malédiction de l’Overworld. Niveaux actifs : 1.

## 318 — nether_curse

- **Mécanique déclarée :** Malédiction du Nether : Vos coups portent -60 % dans le Nether et -30 % dans toutes les autres dimensions.
- **Contrôle du code :** Le handler réduit les dégâts partout, plus fortement dans le Nether : le motif ne chiffre pas ce comportement.
- **Motif précédemment demandé :** Épée brisée et bloc de netherrack.
- **Motif demandé maintenant :** Une épée abîmée et du netherrack évoquent la malédiction du Nether. *Consigne exacte :* One thick silver Minecraft sword has a broad dark-red diagonal scratch; one square dark-red netherrack block stands separately on the right.
- **Limite :** Les malus dans les trois dimensions ne sont pas chiffrés.
- **Fil :** #F0B6AC → #F0B6AC (fil conservé) ; couverture #6B403A, contraste nominal 4.96 → 4.96.
- **Aura précédemment demandée :** Deux corniches rouges du Nether et faille orange.
- **Aura demandée maintenant :** Deux souffles rouges du Nether encadrent une fissure orange et des cendres. Niveaux actifs : 1.

## 319 — curse_of_the_end

- **Mécanique déclarée :** Malédiction de l'End : Vos coups portent -60 % dans l'End et -30 % dans toutes les autres dimensions. Une malédiction ne se retourne jamais en avantage.
- **Contrôle du code :** Le handler réduit les dégâts partout, plus fortement dans l’End : le motif ne chiffre pas ce comportement.
- **Motif précédemment demandé :** Épée brisée et pierre pâle de l’End.
- **Motif demandé maintenant :** Une épée abîmée et de la pierre de l’End évoquent la malédiction de l’End. *Consigne exacte :* One thick silver Minecraft sword has a broad dark-red diagonal scratch; one square pale-yellow End stone block stands separately on the right.
- **Limite :** Les malus dans les trois dimensions ne sont pas chiffrés.
- **Fil :** #AD8BA8 → #F0E8C8 (pierre pâle de l’End sur violet sombre) ; couverture #59515F, contraste nominal 2.54 → 6.17.
- **Aura précédemment demandée :** Trois fragments de pierre de l’End en pont et séparation violette.
- **Aura demandée maintenant :** Trois poussières pâles de l’End se dispersent au-dessus d’une fissure violette. Niveaux actifs : 1.

## 320 — battle_scarred

- **Mécanique déclarée :** Cicatrisé au Combat : Réduit progressivement les dégâts infligés à mesure que la durabilité de l'arme diminue.
- **Contrôle du code :** Le code réduit les dégâts selon la durabilité perdue et use aussi l’arme au coup.
- **Motif précédemment demandé :** Épée usée à trois entailles et flèche de dégâts descendante.
- **Motif demandé maintenant :** Une épée usée et une flèche descendante représentent les dégâts qui diminuent avec sa durabilité. *Consigne exacte :* One thick silver Minecraft sword has two large dark notches in its blade; one broad red arrow points downward separately on the right.
- **Limite :** La proportion exacte et la valeur de durabilité ne sont pas visibles.
- **Fil :** #AD908B → #EEE0D5 (acier ivoire sur brun gris) ; couverture #5E5553, contraste nominal 2.46 → 5.61.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 321 — blunt

- **Mécanique déclarée :** Contondant : Vos frappes perdent 1,5 dégât par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée à bout carré aplati et petite bosse.
- **Motif demandé maintenant :** Une épée à bout aplati représente une arme contondante. *Consigne exacte :* One thick gray Minecraft sword stands upright with a broad flat square blade tip instead of a point.
- **Limite :** La perte de 1,5 dégât par niveau n’est pas chiffrée.
- **Fil :** #AD8BAB → #ECE4D9 (acier clair sur gris de lame) ; couverture #5A585B, contraste nominal 2.37 → 5.59.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 322 — exhaustion

- **Mécanique déclarée :** Épuisement : Quand votre barre de faim (6 points ou moins) ou votre souffle est bas, vos attaques infligent 50 % de dégâts en moins.
- **Contrôle du code :** Le code teste une faim à 6 ou moins OU un souffle inférieur à 300 ; seul le pilon est dessiné.
- **Motif précédemment demandé :** Épée tombante et pilon à moitié vide avec traits de fatigue.
- **Motif demandé maintenant :** Une épée abaissée et un pilon évoquent la faiblesse quand la faim est basse. *Consigne exacte :* One thick gray Minecraft sword droops diagonally downward on the left; one brown food drumstick with a white bone stands separately on the right.
- **Limite :** Le souffle bas, autre déclencheur, n’est pas montré.
- **Fil :** #AD977D → #EEDDBD (ivoire de nourriture sur brun sombre) ; couverture #66574C, contraste nominal 2.47 → 5.18.
- **Aura précédemment demandée :** Trois barres de fatigue décroissantes et marque de souffle.
- **Aura demandée maintenant :** Deux traits de fatigue s’affaissent près d’un petit souffle bleu. Niveaux actifs : 1.

## 323 — short_reach

- **Mécanique déclarée :** Portée Réduite : Réduit votre portée d'attaque et d'interaction de 0,45 bloc par niveau.
- **Contrôle du code :** Le modificateur applique -0,45 bloc de portée aux entités et aux blocs et retire aussi 1 dégât par niveau, non signalé dans la description.
- **Motif précédemment demandé :** Épée raccourcie et petite flèche entrante.
- **Motif demandé maintenant :** Une épée courte et une flèche entrante évoquent la portée réduite. *Consigne exacte :* One short thick gray Minecraft sword points right; one broad red arrow points LEFT toward the sword tip from the right.
- **Limite :** La réduction d’interaction et sa valeur ne sont pas visibles.
- **Fil :** #AD888A → #F2DAD3 (acier rosé sur brun de portée) ; couverture #665457, contraste nominal 2.24 → 5.30.
- **Aura précédemment demandée :** Deux courtes barres rouges entrantes.
- **Aura demandée maintenant :** Deux courts traits s’arrêtent prématurément pour la portée réduite. Niveaux actifs : 2,3.

## 324 — focused_crit

- **Mécanique déclarée :** Critique Concentré : Les coups critiques se déclenchent en étant accroupi.
- **Contrôle du code :** Le critique concentré nécessite accroupissement et attaque suffisamment chargée ; ce dernier état est omis du motif.
- **Motif précédemment demandé :** Personne accroupie, épée et impact critique doré.
- **Motif demandé maintenant :** Une personne accroupie et une épée montrent la condition du critique concentré. *Consigne exacte :* One large dark-blue blocky person crouches on the left; one short thick silver Minecraft sword stands separately on the right.
- **Limite :** Le caractère critique du coup n’est pas distingué par un troisième symbole.
- **Fil :** #82ADAD → #F9E3B2 (or de critique concentré sur ardoise) ; couverture #535E6A, contraste nominal 2.68 → 5.24.
- **Aura précédemment demandée :** Deux barres convergeant sur un diamant et chevron.
- **Aura demandée maintenant :** Deux fins rayons convergent sur un impact précis de critique concentré. Niveaux actifs : 1.

## 325 — minor_crit_amplifier

- **Mécanique déclarée :** Amplificateur Critique Mineur : Tous vos coups critiques infligent +12 % de dégâts supplémentaires par niveau.
- **Contrôle du code :** Le handler ajoute 12 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.
- **Motif précédemment demandé :** Épée frappant un grand impact doré.
- **Motif demandé maintenant :** Une épée et un impact doré constituent la base commune des trois amplificateurs critiques. *Consigne exacte :* One thick silver Minecraft sword strikes diagonally toward one large golden four-point impact flash on the right; both forms remain separate.
- **Limite :** Le bonus propre à chaque palier et la condition de coup critique ne sont pas chiffrés.
- **Fil :** #ADAD8B → #F5E6B9 (or pâle pour le premier critique) ; couverture #65645B, contraste nominal 2.59 → 4.79.
- **Aura précédemment demandée :** Petit coin d’impact doré à deux facettes.
- **Aura demandée maintenant :** Un petit éclat critique doré à deux rayons marque le premier palier. Niveaux actifs : 3,4,5.

## 326 — crit_amplifier

- **Mécanique déclarée :** Amplificateur Critique : Tous vos coups critiques infligent +25 % de dégâts supplémentaires par niveau.
- **Contrôle du code :** Le handler ajoute 25 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.
- **Motif précédemment demandé :** Même épée et impact que le critique mineur.
- **Motif demandé maintenant :** Même épée et impact que le critique mineur : couleurs, taille et aura distinguent ce palier. *Consigne exacte :* One thick silver Minecraft sword strikes diagonally toward one large golden four-point impact flash on the right; both forms remain separate.
- **Limite :** Le pourcentage propre n’est pas visible sur la base commune.
- **Fil :** #AD9382 → #F6D6A9 (ambre clair pour le critique supérieur) ; couverture #64584E, contraste nominal 2.39 → 4.96.
- **Aura précédemment demandée :** Deux coins d’impact ambrés et petits blocs.
- **Aura demandée maintenant :** Un éclat critique ambré à trois rayons distingue le palier intermédiaire. Niveaux actifs : 3,4,5.

## 327 — overclocked_crit

- **Mécanique déclarée :** Critique Surcadencé : Augmente les dégâts de tous vos coups critiques de +75 % par niveau dans une gerbe d'étincelles électriques.
- **Contrôle du code :** Le handler ajoute 75 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.
- **Motif précédemment demandé :** Même épée et impact que les deux autres critiques.
- **Motif demandé maintenant :** Même épée et impact que les deux amplificateurs critiques : taille accrue et aura électrique différencient le palier surcadencé. *Consigne exacte :* One thick silver Minecraft sword strikes diagonally toward one large golden four-point impact flash on the right; both forms remain separate.
- **Limite :** L’intensité exacte et son coût éventuel ne sont pas dessinés.
- **Fil :** #60A0AD → #C5F3F2 (cyan électrique clair sur bleu sombre) ; couverture #375B68, contraste nominal 2.49 → 6.11.
- **Aura précédemment demandée :** Impact cyan à trois branches et étincelles.
- **Aura demandée maintenant :** Un impact critique cyan se ramifie en électricité pour le palier surcadencé. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 328 — sickle_damage

- **Mécanique déclarée :** Dégâts de Faucille : +3 dégâts par niveau sur les coups de houe.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Houe complète frappant un bloc d’impact rouge.
- **Motif demandé maintenant :** Une houe et un impact montrent les dégâts ajoutés aux coups de houe. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray metal head; one broad red impact wedge stands separately at its right.
- **Limite :** La valeur de +3 par niveau n’est pas chiffrée.
- **Fil :** #A6AD89 → #EDE3BC (métal clair sur vert de houe) ; couverture #5D6151, contraste nominal 2.72 → 4.95.
- **Aura précédemment demandée :** Crochet métallique et impact rouge.
- **Aura demandée maintenant :** Un court arc de coupe métallique se termine par un choc rouge. Niveaux actifs : 2,3.

## 329 — sickle_slash

- **Mécanique déclarée :** Taillade de Faucille : +80 % de dégâts par niveau sur les coups de houe.
- **Contrôle du code :** Le handler multiplie les dégâts du coup ; le dessin ne prouve pas une attaque de zone.
- **Motif précédemment demandé :** Houe complète et large entaille blanche.
- **Motif demandé maintenant :** Une houe et une large entaille montrent le bonus de taillade à la houe. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray metal head; one broad white curved slash lies separately to its right.
- **Limite :** La hausse de 80 % par niveau n’est pas chiffrée.
- **Fil :** #87AD9B → #D9EEDB (vert pâle de coupe sur vert sombre) ; couverture #52645B, contraste nominal 2.54 → 5.16.
- **Aura précédemment demandée :** Deux traits de coupe vert pâle.
- **Aura demandée maintenant :** Deux arcs de taille verts ouverts montrent le balayage de la houe. Niveaux actifs : 3,4,5.

## 330 — bountiful_harvest

- **Mécanique déclarée :** Récolte Abondante : Casser une culture mûre de blé, carottes ou pommes de terre donne une récolte supplémentaire par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épi de blé, carotte et houe.
- **Motif demandé maintenant :** Un épi mûr et un panier évoquent une récolte supplémentaire. *Consigne exacte :* One large golden ripe wheat stalk stands on the left; one brown food basket with a broad open top stands separately on the right.
- **Limite :** Carottes, pommes de terre et nombre de récoltes par niveau ne sont pas détaillés.
- **Fil :** #ADA570 → #F1E4B3 (blé clair sur terre sombre) ; couverture #676343, contraste nominal 2.44 → 4.79.
- **Aura précédemment demandée :** Plateforme dorée portant trois bottes de récolte.
- **Aura demandée maintenant :** Un courant de récolte vert soulève trois éclats dorés de grain. Niveaux actifs : 2,3.

## 331 — loot_harvest

- **Mécanique déclarée :** Récolte de Butin : Chaque élimination donne une Émeraude supplémentaire par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Émeraude au-dessus d’un petit crâne et flèche de butin.
- **Motif demandé maintenant :** Une émeraude et un crâne identifient le butin obtenu après élimination. *Consigne exacte :* One large bright-green Minecraft emerald stands on the left; one dark square defeated monster skull with two pale eye sockets stands separately on the right.
- **Limite :** La quantité par niveau et le fait que chaque élimination compte restent implicites.
- **Fil :** #ACF1AC → #FCEAB9 (or de butin sur couverture émeraude) ; couverture #075B36, contraste nominal 6.23 → 6.88.
- **Aura précédemment demandée :** Trois émeraudes descendant vers une forme de paume.
- **Aura demandée maintenant :** Trois reflets d’émeraude montent en diagonale pour le butin. Niveaux actifs : 2,3.

## 332 — farmers_hoe

- **Mécanique déclarée :** Houe du Fermier : Récolte uniquement les cultures mûres proches et replante aussitôt les pousses.
- **Contrôle du code :** Le handler ne récolte que les cultures mûres et replante ; le motif ne montre pas la replantation.
- **Motif précédemment demandé :** Houe, blé mûr et petite pousse de replantation.
- **Motif demandé maintenant :** Une houe et un épi mûr montrent la récolte des cultures. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray head; one large golden ripe wheat stalk stands separately on its right.
- **Limite :** La replantation immédiate et la condition de maturité ne sont pas entièrement exprimées.
- **Fil :** #F8D977 → #E4F0C3 (jeune pousse claire sur brun de blé) ; couverture #785111, contraste nominal 5.09 → 5.88.
- **Aura précédemment demandée :** Épi coupé, grains et pousse dans un sillon.
- **Aura demandée maintenant :** Une coupe dorée se termine par deux souffles verts de repousse. Niveaux actifs : 1.

## 333 — weeding_hoe

- **Mécanique déclarée :** Houe Désherbante : Fauche automatiquement herbes, fougères et buissons secs proches sans abîmer le gazon.
- **Contrôle du code :** Le code épargne explicitement les blocs de gazon ; le motif ne peut pas montrer toutes les plantes concernées.
- **Motif précédemment demandé :** Houe coupant une herbe sur un bloc de gazon intact.
- **Motif demandé maintenant :** Une houe et une mauvaise herbe représentent le désherbage. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray head; one large green weed stands separately on its right.
- **Limite :** La protection du gazon et les autres plantes acceptées ne sont pas montrées.
- **Fil :** #C3E879 → #F0E5B9 (paille claire sur vert de désherbage) ; couverture #25652A, contraste nominal 5.09 → 5.59.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 334 — soul_reaping_sickle

- **Mécanique déclarée :** Faucille Faucheuse d'Âmes : Les éliminations à la houe ont 1 %/niv. de chance de lâcher l'œuf d'apparition du monstre.
- **Contrôle du code :** Le handler ne donne un œuf que pour les zombies, squelettes et creepers, malgré la formulation générale ; il vérifie la houe et limite la probabilité à 10 %.
- **Motif précédemment demandé :** Houe, œuf d’apparition et petite volute d’âme.
- **Motif demandé maintenant :** Une houe et un œuf d’apparition représentent le butin après élimination à la houe. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray head; one large pale green speckled spawn egg stands separately on its right.
- **Limite :** La probabilité de 1 % par niveau et l’âme de la cible restent implicites.
- **Fil :** #CEB7F2 → #CEB7F2 (fil conservé) ; couverture #285D67, contraste nominal 4.10 → 4.10.
- **Aura précédemment demandée :** Volute d’âme entrant dans un contour d’œuf.
- **Aura demandée maintenant :** Une âme turquoise s’élève puis se disperse en trois étincelles. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 335 — soul_sacrifice_slash

- **Mécanique déclarée :** Entaille du Sacrifice d'Âme : Sacrifiez 40 % de votre vie pour ajouter 10 % de la vie max de la cible en dégâts bonus.
- **Contrôle du code :** Le handler retire 40 % des PV maximaux du porteur si sa vie dépasse ce seuil ; les dégâts ajoutés dépendent des PV maximaux de la cible.
- **Motif précédemment demandé :** Épée, cœur entamé et flèche rouge vers la lame.
- **Motif demandé maintenant :** Un cœur entamé et une épée évoquent la vie sacrifiée pour frapper. *Consigne exacte :* One large red Minecraft heart with one dark missing square fills the left half; one thick silver Minecraft sword stands separately on the right.
- **Limite :** Les 40 % de vie sacrifiés et les dégâts basés sur la cible ne sont pas dessinés.
- **Fil :** #F6A9A3 → #FFE2C7 (ivoire de lame sur rouge de sacrifice) ; couverture #851B2A, contraste nominal 5.08 → 7.75.
- **Aura précédemment demandée :** Pulsation rouge, encoche de cœur et entaille ascendante.
- **Aura demandée maintenant :** Une pulsation rouge interrompue précède une entaille argentée ascendante. Niveaux actifs : 1.

## 336 — reapers_scythe

- **Mécanique déclarée :** Faux de la Faucheuse : À la houe : exécute sous 10 % + 5 %/niv. PV (dégâts bonus aux boss), soigne 2 PV/niv. et Célérité II.
- **Contrôle du code :** Le seuil est 10 % + 5 % par niveau ; les cibles ayant au moins 100 PV maximaux reçoivent des dégâts supplémentaires au lieu de la branche d’exécution directe.
- **Motif précédemment demandé :** Houe, cœur presque vide et petite croix de soin.
- **Motif demandé maintenant :** Une houe et un cœur presque vide évoquent l’exécution à bas points de vie. *Consigne exacte :* One complete thick Minecraft hoe has a straight brown handle and an L-shaped gray head; one large red heart with only its bottom third filled stands separately on its right.
- **Limite :** Le soin, Célérité et le seuil selon le niveau ne sont pas visibles.
- **Fil :** #B6EDCF → #B6EDCF (fil conservé) ; couverture #472856, contraste nominal 9.38 → 9.38.
- **Aura précédemment demandée :** Arc de faux, petite croix et deux volutes d’âme.
- **Aura demandée maintenant :** Un arc de fauche descend vers une pulsation verte de soin. Niveaux actifs : 3,4,5.

## 337 — utility_trench

- **Mécanique déclarée :** Tranchée Utilitaire : Excave une nappe de 3×1×3 de sols meubles et augmente la vitesse de creusement à la pelle.
- **Contrôle du code :** Le code parcourt une nappe 3×1×3 pour l’utilitaire et un volume 3×3×3 pour l’universelle, malgré un commentaire ancien différent ; les deux gardent volontairement leur même motif de base.
- **Motif précédemment demandé :** Pelle et bloc de terre entamé.
- **Motif demandé maintenant :** Une pelle et un bloc de terre constituent la base commune des deux tranchées. *Consigne exacte :* One complete thick Minecraft shovel has a broad gray spade and a straight brown handle; one large brown dirt block stands separately on its right.
- **Limite :** La profondeur et le volume distincts de chaque palier ne sont pas lisibles sur la base.
- **Fil :** #E9C790 → #E9C790 (fil conservé) ; couverture #754622, contraste nominal 4.91 → 4.91.
- **Aura précédemment demandée :** Coupe de sol peu profonde et marque de pelle.
- **Aura demandée maintenant :** Un sillage de terre bas et peu profond termine la tranchée utilitaire. Niveaux actifs : 1.

## 338 — universal_trench

- **Mécanique déclarée :** Tranchée Universelle : Excave d'un coup un volume de 3×3×3 de sols meubles et roches tendres à grande vitesse.
- **Contrôle du code :** Le code parcourt une nappe 3×1×3 pour l’utilitaire et un volume 3×3×3 pour l’universelle, malgré un commentaire ancien différent ; les deux gardent volontairement leur même motif de base.
- **Motif précédemment demandé :** Même pelle et bloc de terre que Tranchée Utilitaire.
- **Motif demandé maintenant :** Même pelle et bloc de terre que la tranchée utilitaire ; couleurs, taille et aura différencient la version universelle. *Consigne exacte :* One complete thick Minecraft shovel has a broad gray spade and a straight brown handle; one large brown dirt block stands separately on its right.
- **Limite :** Les dimensions 3×3×3 ne sont pas dessinées sur la base commune.
- **Fil :** #8DD1D4 → #E4DDBF (terre et pierre claires sur bleu de tranchée) ; couverture #38545A, contraste nominal 4.72 → 5.96.
- **Aura précédemment demandée :** Excavation cubique à trois étages et bloc soulevé.
- **Aura demandée maintenant :** Trois niveaux de fissures et un éclat de pierre distinguent la tranchée universelle. Niveaux actifs : 1.

## 339 — shield_quake

- **Mécanique déclarée :** Séisme du Bouclier : Bloquer au bouclier déclenche une onde sismique circulaire qui blesse et projette tous les ennemis alentour.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier sur sol fendu et deux flèches de choc.
- **Motif demandé maintenant :** Un bouclier au-dessus d’un sol fendu représente le séisme au blocage. *Consigne exacte :* One broad silver Minecraft shield stands above one wide gray ground slab split by one thick dark zigzag crack.
- **Limite :** La projection, les dégâts et la portée circulaire ne sont pas dessinés.
- **Fil :** #EAC98B → #F6E7CB (acier clair du bouclier sur brun sismique) ; couverture #69442D, contraste nominal 5.36 → 6.98.
- **Aura précédemment demandée :** Deux failles de sol, une dalle haute et fractures.
- **Aura demandée maintenant :** Deux fissures sismiques s’écartent d’un point bas avec de la poussière. Niveaux actifs : 1,2.

## 340 — hatred_draw

- **Mécanique déclarée :** Tension Haineuse : Bloquer attire sur vous la haine de tous les monstres proches.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier, marque de cible et deux petites têtes de monstres.
- **Motif demandé maintenant :** Deux flèches convergeant vers un bouclier montrent la haine attirée sur son porteur. *Consigne exacte :* One broad silver Minecraft shield stands at center; two thick red arrows point INWARD toward it from left and right.
- **Limite :** Les monstres proches et la condition de blocage ne sont pas représentés séparément.
- **Fil :** #EFB0A7 → #EFB0A7 (fil conservé) ; couverture #791C2E, contraste nominal 5.67 → 5.67.
- **Aura précédemment demandée :** Trois paires d’yeux de monstre et flèche entrante.
- **Aura demandée maintenant :** Trois traits rouges convergent vers le porteur pour la haine attirée. Niveaux actifs : 1.

## 341 — ore_detector

- **Mécanique déclarée :** Détecteur de Minerais : Clic droit avec une Étoile du Nether en main pour compter les minerais proches.
- **Contrôle du code :** Le code compte les minerais même sans Étoile du Nether ; la tenir permet en plus d’afficher le minerai le plus proche. Le motif ne montre ni le clic ni le délai.
- **Motif précédemment demandé :** Minerai, Étoile du Nether et arc de recherche.
- **Motif demandé maintenant :** Un minerai et une Étoile du Nether représentent l’objet de détection. *Consigne exacte :* One square gray ore block with two large cyan ore flecks stands on the left; one large white four-point Nether Star stands separately on the right.
- **Limite :** Le clic droit, le comptage et le rayon ne sont pas dessinés.
- **Fil :** #9DE7DC → #FFF2C7 (ivoire de l’Étoile du Nether sur bleu minerai) ; couverture #12525D, contraste nominal 6.23 → 7.85.
- **Aura précédemment demandée :** Équerre de balayage reliant deux cristaux.
- **Aura demandée maintenant :** Un balayage cyan fait ressortir deux reflets de minerai. Niveaux actifs : 2,3.

## 342 — horse_boots

- **Mécanique déclarée :** Bottes Équestres : Éperons enchantés : accélère votre monture et améliore son saut selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de cheval, flèche montante et deux traits de vitesse.
- **Motif demandé maintenant :** Une tête de cheval et une flèche montante évoquent le saut de la monture. *Consigne exacte :* One large brown blocky Minecraft horse head faces right; one broad golden arrow points upward separately on its right.
- **Limite :** La vitesse de la monture et les éperons ne sont pas montrés.
- **Fil :** #F2C56F → #FCE6BF (ivoire de selle sur brun de cheval) ; couverture #754016, contraste nominal 5.19 → 6.88.
- **Aura précédemment demandée :** Trois empreintes de sabot et arc de saut.
- **Aura demandée maintenant :** Une trajectoire dorée bondit au-dessus de deux traits de galop. Niveaux actifs : 2,3.

## 343 — food_is_heaven

- **Mécanique déclarée :** Nourriture Divine : Vous ne pouvez pas subir de dégâts en mangeant ou en buvant une potion.
- **Contrôle du code :** Le handler annule les dégâts pendant l’utilisation d’un aliment ou d’une potion ; le motif ne montre que l’aliment.
- **Motif précédemment demandé :** Bouclier protégeant un pilon.
- **Motif demandé maintenant :** Un bouclier et un pilon représentent la protection pendant la consommation. *Consigne exacte :* One broad silver Minecraft shield stands on the left; one large brown food drumstick with a white bone stands separately on the right.
- **Limite :** Les potions et la fenêtre exacte pendant laquelle manger ou boire ne sont pas représentées.
- **Fil :** #FBE0A0 → #FBE0A0 (fil conservé) ; couverture #8C541B, contraste nominal 4.79 → 4.79.
- **Aura précédemment demandée :** Volet de bouclier doré, miettes et goutte de potion.
- **Aura demandée maintenant :** Trois rayons protecteurs descendent vers un arc ouvert sans dessiner de nourriture. Niveaux actifs : 1.

## 344 — transfer_misfortune

- **Mécanique déclarée :** Transfert de Malchance : Peut transférer votre Poison, Wither ou Faiblesse à la cible frappée.
- **Contrôle du code :** Le handler ne transfère ici que poison, Wither et faiblesse, selon une probabilité ; la portée du symbole générique est donc limitée.
- **Motif précédemment demandé :** Goutte de poison quittant une main vers une cible, avec flèche.
- **Motif demandé maintenant :** Une goutte de poison et une flèche sortante évoquent le transfert de malus. *Consigne exacte :* One large green poison droplet stands on the left; one thick white horizontal arrow points right separately beside it.
- **Limite :** La cible, Wither et Faiblesse ne sont pas distingués.
- **Fil :** #B8ED76 → #B8ED76 (fil conservé) ; couverture #4B2C72, contraste nominal 8.10 → 8.10.
- **Aura précédemment demandée :** Chaîne de trois gouttes vers une cible.
- **Aura demandée maintenant :** Un courant vert-violet transporte trois fragments de malus vers la droite. Niveaux actifs : 2,3.

## 345 — point_blank_shot

- **Mécanique déclarée :** Tir à Bout Portant : Supprime toute dispersion au tir et inflige +30 % de dégâts par niveau contre les cibles à moins de 10 blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche juste devant une cible carrée.
- **Motif demandé maintenant :** Une flèche presque au contact d’une cible représente le tir à bout portant. *Consigne exacte :* One complete thick Minecraft arrow points right; its silver tip stops just short of one large red-and-cream square target.
- **Limite :** La suppression de dispersion, la portée exacte et le bonus ne sont pas chiffrés.
- **Fil :** #F4C693 → #F4C693 (fil conservé) ; couverture #872F24, contraste nominal 5.42 → 5.42.
- **Aura précédemment demandée :** Trait de vol très court et encoche de cible.
- **Aura demandée maintenant :** Une trajectoire très courte s’achève sur un petit impact doré. Niveaux actifs : 2,3.

## 346 — recycle

- **Mécanique déclarée :** Recyclage : Casser des blocs peut rendre un Lingot de Fer.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bloc fissuré relié à un lingot par une flèche de retour.
- **Motif demandé maintenant :** Un bloc brisé et un lingot de fer évoquent le recyclage. *Consigne exacte :* One square gray cracked stone block stands on the left; one large silver iron ingot stands separately on the right.
- **Limite :** La probabilité et le sens de conversion sont laissés implicites.
- **Fil :** #D2E3E7 → #D2E3E7 (fil conservé) ; couverture #445560, contraste nominal 5.85 → 5.85.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 347 — cloud_walker

- **Mécanique déclarée :** Marcheur des Nuages : Triple Saut propulsé sur les nuages (x2 / x3.5 / x5 selon Niv. I–III) et zéro dégât de chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, trois nuages et trois flèches montantes.
- **Motif demandé maintenant :** Une botte et un nuage évoquent les sauts aériens. *Consigne exacte :* One thick gray Minecraft boot floats above one pale-blue cloud with three broad square-stepped lobes.
- **Limite :** Le triple saut, la progression et l’immunité à la chute ne sont pas chiffrés.
- **Fil :** #D2F6FF → #F2F1E4 (blanc de nuage sur bleu du ciel) ; couverture #245F91, contraste nominal 5.89 → 5.92.
- **Aura précédemment demandée :** Trois plateformes nuageuses et petits traits de saut.
- **Aura demandée maintenant :** Trois petites volutes de nuage montent avec des souffles distincts. Niveaux actifs : 2,3.

## 348 — stealth_hunter

- **Mécanique déclarée :** Chasseur Furtif : Attaquer en étant invisible inflige plus de dégâts (bonus accru sur cibles en surbrillance).
- **Contrôle du code :** Le coup consomme l’invisibilité et bénéficie aussi d’un bonus séparé contre une cible lumineuse ; cette seconde condition n’est pas dessinée.
- **Motif précédemment demandé :** Épée, silhouette en partie invisible et œil de cible.
- **Motif demandé maintenant :** Une épée et une silhouette partiellement effacée évoquent l’attaque invisible. *Consigne exacte :* One thick silver Minecraft sword stands on the left; one dark-blue blocky player silhouette with a transparent gap in its middle stands on the right.
- **Limite :** Le bonus accru contre une cible en surbrillance n’est pas montré.
- **Fil :** #B6D5F0 → #E7E6DA (ivoire discret sur bleu furtif) ; couverture #183B55, contraste nominal 7.67 → 9.32.
- **Aura précédemment demandée :** Empreintes transparentes et œil traversé par une frappe.
- **Aura demandée maintenant :** Une volute de furtivité se dissipe avant une frappe argentée. Niveaux actifs : 2,3.

## 349 — berserk

- **Mécanique déclarée :** Berserk : Augmente les dégâts de mêlée selon votre vie manquante.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée, cœur presque vide et flèche de dégâts montante.
- **Motif demandé maintenant :** Une épée et un cœur presque vide représentent les dégâts liés à la vie manquante. *Consigne exacte :* One thick silver Minecraft sword stands on the left; one large red heart with only its bottom third filled stands on the right.
- **Limite :** Le sens exact de la progression des dégâts n’est pas chiffré.
- **Fil :** #FFD09D → #FFD09D (fil conservé) ; couverture #9A1D20, contraste nominal 5.74 → 5.74.
- **Aura précédemment demandée :** Barre de vie décroissante et pointe de dégâts orange.
- **Aura demandée maintenant :** Une pulsation de vie basse précède une montée de force orange. Niveaux actifs : 2,3.

## 350 — bounce

- **Mécanique déclarée :** Rebond : Les flèches rebondissent physiquement contre les murs et les sols jusqu'à 1 + niveau fois.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche heurtant un mur et grande flèche orange de rebond.
- **Motif demandé maintenant :** Une flèche heurte un mur et un grand retour orange indique le rebond physique. *Consigne exacte :* One complete thick silver Minecraft arrow points right into a broad gray vertical wall; one large orange bent direction arrow above the projectile turns back LEFT from the wall. Keep the projectile and the return symbol visibly separate.
- **Limite :** Le nombre de rebonds selon le niveau et les rebonds sur le sol ne sont pas montrés.
- **Fil :** #FBE1A5 → #FBE1A5 (fil conservé) ; couverture #9A4D10, contraste nominal 4.77 → 4.77.
- **Aura précédemment demandée :** Trajectoire contre un mur et grand angle orange de rebond.
- **Aura demandée maintenant :** Une trajectoire rebondit au contact puis repart vers le haut à gauche. Niveaux actifs : 3,4,5.

## 351 — exercise

- **Mécanique déclarée :** Entraînement : Sprinter régulièrement restaure votre saturation, octroie Vitesse et maintient un cœur d'Absorption.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, pilon, petit cœur doré et traits de vitesse.
- **Motif demandé maintenant :** Une botte et un pilon évoquent le sprint et la saturation restaurée. *Consigne exacte :* One thick gray Minecraft boot faces right on the left; one brown food drumstick with a white bone stands separately on the right.
- **Limite :** Vitesse et Absorption ne sont pas détaillées.
- **Fil :** #E3D75A → #E3D75A (fil conservé) ; couverture #315B2D, contraste nominal 5.30 → 5.30.
- **Aura précédemment demandée :** Trois pulsations, cœur d’absorption et miette.
- **Aura demandée maintenant :** Trois pulsations de course se terminent par une lueur d’absorption. Niveaux actifs : 2,3.

## 352 — haste_continuation

- **Mécanique déclarée :** Célérité Prolongée : Casser un bloc octroie un bref bonus de Célérité permettant d'enchaîner le minage rapidement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche cassant un bloc et flèche de continuation.
- **Motif demandé maintenant :** Une pioche et un éclair de vitesse représentent la Célérité au minage. *Consigne exacte :* One complete thick Minecraft pickaxe has a broad gray head and brown handle; one large yellow lightning bolt stands separately on its right.
- **Limite :** Le déclenchement en cassant un bloc et la durée restent implicites.
- **Fil :** #FFF09B → #FFF09B (fil conservé) ; couverture #806016, contraste nominal 5.05 → 5.05.
- **Aura précédemment demandée :** Trois éclats de pierre et mouvement de pioche jaune.
- **Aura demandée maintenant :** Deux poussières de pierre précèdent un trait doré de célérité. Niveaux actifs : 2,3.

## 353 — military_shovel

- **Mécanique déclarée :** Pelle Militaire : Accélère fortement le creusement sur tous les sols meubles et étourdit brièvement les ennemis frappés.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pelle frappant une cible avec impact jaune.
- **Motif demandé maintenant :** Une pelle et une cible évoquent la frappe étourdissante. *Consigne exacte :* One complete thick Minecraft shovel has a broad gray spade and straight brown handle; one dark square enemy face stands separately on its right.
- **Limite :** La vitesse de creusement et la durée de l’étourdissement ne sont pas figurées.
- **Fil :** #D1D9A0 → #F4EBCB (ivoire de pelle sur vert militaire) ; couverture #404D33, contraste nominal 6.08 → 7.56.
- **Aura précédemment demandée :** Empreinte de pelle, étoile et deux mottes de terre.
- **Aura demandée maintenant :** Une trace de creusement rejoint une étincelle d’étourdissement et deux poussières. Niveaux actifs : 2,3.

## 354 — momentum

- **Mécanique déclarée :** Élan : Maintenir un sprint au sol accumule de l'élan et octroie progressivement Vitesse.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte et trois barres de vitesse croissantes.
- **Motif demandé maintenant :** Une botte et trois traits croissants représentent l’élan accumulé. *Consigne exacte :* One thick gray Minecraft boot faces right; three separate white horizontal speed bars grow progressively longer from bottom to top behind its heel.
- **Limite :** Le temps nécessaire et la condition de sprint au sol restent implicites.
- **Fil :** #A9F4F7 → #EAF8EC (blanc de vent sur cyan sombre) ; couverture #076C84, contraste nominal 4.87 → 5.49.
- **Aura précédemment demandée :** Trois bandes cyan croissantes et pointe de flèche.
- **Aura demandée maintenant :** Trois traînées cyan de longueur croissante montrent l’élan progressif. Niveaux actifs : 2,3.

## 355 — trailblazer

- **Mécanique déclarée :** Traceur : Sur chemin, gravier, pavés ou briques de pierre, confère Vitesse selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur trois pavés et trait de vitesse.
- **Motif demandé maintenant :** Une botte sur un pavé évoque le bonus de vitesse sur chemin. *Consigne exacte :* One thick gray Minecraft boot faces right above one broad gray cobblestone path block with two dark seams.
- **Limite :** Le gravier et les briques de pierre ne sont pas distingués.
- **Fil :** #D4E9D2 → #D4E9D2 (fil conservé) ; couverture #6C5439, contraste nominal 5.53 → 5.53.
- **Aura précédemment demandée :** Ruban de pavés et empreintes espacées.
- **Aura demandée maintenant :** Une ligne de chemin brisée et deux traits menthe montrent la progression sur voie. Niveaux actifs : 2,3.

## 356 — wall_runner

- **Mécanique déclarée :** Coureur Mural : Adhère aux parois verticales : glisse sans dégât de chute et permet de courir le long des murs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte contre un mur avec flèche cyan montante.
- **Motif demandé maintenant :** Une botte contre un mur représente la course et l’adhérence murales. *Consigne exacte :* One thick gray Minecraft boot touches the left side of one broad vertical gray stone wall, with its dark sole facing the wall.
- **Limite :** La glissade sans dégâts et la direction de course ne sont pas explicitées.
- **Fil :** #AEE9F6 → #F2EBDD (pierre claire sur bleu mural) ; couverture #264C83, contraste nominal 6.46 → 7.24.
- **Aura précédemment demandée :** Mur bleu-gris et deux marques de bottes montantes.
- **Aura demandée maintenant :** Deux traînées montent le long d’une paroi suggérée par une poussière. Niveaux actifs : 1,2.

## 357 — big_step

- **Mécanique déclarée :** Grand Pas : Permet de franchir automatiquement 1 à 3 blocs de hauteur (selon le niveau) simplement en avançant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte franchissant deux marches.
- **Motif demandé maintenant :** Une botte franchit deux marches : base commune de Grand Pas et Pas de Géant. *Consigne exacte :* One thick gray Minecraft boot steps upward right onto two broad square-edged gray stone steps.
- **Limite :** La hauteur exacte et l’immunité à la chute du palier supérieur ne sont pas chiffrées.
- **Fil :** #EAD5A7 → #F8EBD0 (pierre claire sur brun de marche) ; couverture #665033, contraste nominal 5.28 → 6.44.
- **Aura précédemment demandée :** Deux corniches basses et petite marque montante.
- **Aura demandée maintenant :** Deux courts traits ascendants évoquent le franchissement du premier palier. Niveaux actifs : 2,3.

## 358 — giant_step

- **Mécanique déclarée :** Pas de Géant : Franchit les parois simplement en avançant (4 à 18 blocs selon le niveau) sans dégât de chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Même botte et mêmes marches que Grand Pas.
- **Motif demandé maintenant :** Même botte et marches que Grand Pas ; taille, couleurs et courant d’ascension différencient Pas de Géant. *Consigne exacte :* One thick gray Minecraft boot steps upward right onto two broad square-edged gray stone steps.
- **Limite :** La hauteur selon le niveau et l’immunité aux chutes ne sont pas chiffrées.
- **Fil :** #B1DBFA → #F0F1E8 (pierre claire sur bleu de paroi) ; couverture #414C71, contraste nominal 5.76 → 7.39.
- **Aura précédemment demandée :** Haute falaise à cinq corniches et trait d’ascension.
- **Aura demandée maintenant :** Un long courant cyan plus haut distingue le pas de géant. Niveaux actifs : 3,4,5.

## 359 — evasive_footwork

- **Mécanique déclarée :** Jeu de Jambes Évasif : Sans sprinter, un déplacement latéral par rapport à votre regard confère Vitesse selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte entre deux flèches latérales opposées.
- **Motif demandé maintenant :** Une botte et deux flèches latérales opposées représentent les déplacements de côté. *Consigne exacte :* One thick gray Minecraft boot faces forward at center; two broad cyan arrows point horizontally away from the boot, left and right.
- **Limite :** La condition sans sprint et l’orientation du regard ne sont pas montrées.
- **Fil :** #A9F4E2 → #F0F8E1 (blanc de mouvement sur vert bleuté) ; couverture #176B70, contraste nominal 4.96 → 5.70.
- **Aura précédemment demandée :** Deux empreintes latérales et flèches opposées.
- **Aura demandée maintenant :** Deux traits cyan opposés représentent l’évitement latéral. Niveaux actifs : 2,3.

## 360 — combat_lunge

- **Mécanique déclarée :** Impulsion de Mêlée : Porter ou subir un coup vous propulse vers l'avant et confère Vitesse II pendant 2,5 s (recharge 2 à 3 s).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte dans un impact orange et flèche de propulsion.
- **Motif demandé maintenant :** Une botte et un impact vers l’avant évoquent la propulsion de mêlée. *Consigne exacte :* One thick gray Minecraft boot faces right into one broad orange impact wedge; the dark sole and square toe remain visible.
- **Limite :** Le déclenchement aussi bien en frappant qu’en étant frappé et la recharge restent implicites.
- **Fil :** #FFD49D → #FFD49D (fil conservé) ; couverture #9A4824, contraste nominal 4.56 → 4.56.
- **Aura précédemment demandée :** Carré d’impact rouge et grand coin de propulsion.
- **Aura demandée maintenant :** Un choc rouge lance une étroite poussée claire vers l’avant. Niveaux actifs : 2,3.
