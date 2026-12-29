# Complément de revue avant / après — lots 5 et 6

Cette comparaison décrit les consignes présentes dans les JSON, **pas des rendus observés**. La mécanique citée vient des descriptions françaises du dépôt source ; les prompts exacts en anglais figurent dans le CSV pour permettre la vérification. La revue courte d’origine est conservée dans `REVUE_60.md`.

Les symboles des sept cœurs sont aussi ajoutés par masque GLSL après génération : le prompt du cœur commun seul ne contient pas le signe. La présence et la lisibilité de ce signe restent à vérifier. Les shaders d’aura sont ceux de la livraison précédente, avec leur découpe près du livre.

## 121 — null_shot

- **Mécanique déclarée :** Tir du Vide : l'impact du vide attire la cible vers le tireur.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche vers cible violette et flèche de retour pâle.
- **Motif demandé maintenant :** Une flèche touche une cible violette et une flèche de retour montre l’attraction vers le tireur.
- **Limite :** Le tireur n’est pas dessiné.
- **Fil :** #AD85C2 → #D2C8E9 (lavande pâle du vide contre couverture violette) ; couverture #4C405E.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 122 — entropy_bolt

- **Mécanique déclarée :** Carreau d'Entropie : inflige un malus aléatoire, en couleurs changeantes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pointe à trois facettes violette, turquoise et ambre, avec fissures.
- **Motif demandé maintenant :** Une grosse pointe aux trois couleurs évoque l’effet aléatoire de chaos.
- **Limite :** Le type exact de malus n’est pas visible.
- **Fil :** #B6A2CF → #9DE9D2 (turquoise prismatique contre le fond chaotique) ; couverture #594B65.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 123 — brimstone

- **Mécanique déclarée :** Soufre : Déclenche à l'impact une explosion soufrée qui enflamme les ennemis proches et leur inflige Wither.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pointe enveloppée de flammes soufrées et fissure sombre.
- **Motif demandé maintenant :** Une flèche traverse une flamme soufrée pour l’explosion incendiaire.
- **Limite :** Le dépérissement n’est pas montré séparément.
- **Fil :** #C28B4B → #F1D779 (jaune soufre clair contre couverture brune) ; couverture #604B37.
- **Aura précédemment demandée :** Flamme soufrée large, deux branches orange et braises.
- **Aura demandée maintenant :** Nuage soufré éclaté et braises sèches pour l’impact Brimstone. Niveaux actifs : 3,4,5.

## 124 — scatter

- **Mécanique déclarée :** Dispersion : Projette un cône dispersé de flèches supplémentaires redoutable à courte portée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Trois flèches en éventail vers le haut.
- **Motif demandé maintenant :** Trois flèches épaisses en éventail montrent la dispersion.
- **Limite :** Le nombre exact de projectiles n’est pas indiqué.
- **Fil :** #9EA9A4 → #E0E8DF (blanc cassé des empennages contre gris ardoise) ; couverture #58646B.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 125 — torch

- **Mécanique déclarée :** Torche : Les flèches plantent une torche là où elles atterrissent.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche plantée près d’une torche allumée.
- **Motif demandé maintenant :** Une flèche et une torche distinctes montrent la pose de lumière.
- **Limite :** Le bloc où la torche est posée n’est pas dessiné.
- **Fil :** #C19859 → #F9D278 (or de flamme contre couverture brune) ; couverture #69503A.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 126 — poison_arrow

- **Mécanique déclarée :** Flèche Empoisonnée : Déploie un nuage toxique acide dont le rayon, la durée et le poison augmentent avec le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche frappant un nuage de poison vert.
- **Motif demandé maintenant :** Une flèche entre dans un nuage vert pour le poison de zone.
- **Limite :** Le rayon et la durée ne sont pas dessinés.
- **Fil :** #99BC6A → #DDE9AB (jaune-vert acide clair contre vert sombre) ; couverture #496247.
- **Aura précédemment demandée :** Traînée verte toxique avec deux lobes en gouttes descendantes.
- **Aura demandée maintenant :** Trois volutes acides poreuses s’écartent à l’horizontale sans coulure. Niveaux actifs : 2,3.

## 127 — warp

- **Mécanique déclarée :** Distorsion : Téléporte aléatoirement la cible frappée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cible entrant dans un portail et réapparaissant, avec flèche de direction.
- **Motif demandé maintenant :** Deux positions reliées par une flèche violette évoquent la téléportation de la cible.
- **Limite :** Le caractère aléatoire du lieu n’est pas explicitement montré.
- **Fil :** #AD86D6 → #E2D3F5 (lavande lumineuse du portail contre violet foncé) ; couverture #55446D.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 128 — leech

- **Mécanique déclarée :** Sangsue : Draine 8 %/niv. des dégâts de mêlée en PV, ralentit brièvement la cible et réduit votre épuisement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Goutte de sang rouge chevauchant un croc.
- **Motif demandé maintenant :** Un cœur et un retour rouge vers lui évoquent le soin obtenu en frappant.
- **Limite :** La lenteur et l’épuisement réduit ne sont pas montrés.
- **Fil :** #B57B8A → #F0D3C6 (ivoire de croc contre couverture rouge sombre) ; couverture #673F4B.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 129 — thunderstruck

- **Mécanique déclarée :** Foudroyé : Électrocute la cible touchée (+3 dégâts magiques/niv. et paralysie électrique Lenteur III).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche frappant une cible sous un éclair jaune.
- **Motif demandé maintenant :** Une flèche et un éclair à son extrémité montrent l’impact foudroyant.
- **Limite :** La paralysie et les dégâts magiques ne sont pas détaillés.
- **Fil :** #C7AD58 → #FFE276 (jaune éclair contre bleu orage) ; couverture #40586B.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 130 — meteor

- **Mécanique déclarée :** Météore : Appelle du ciel une météorite ardente qui s'écrase sur le point d'impact après une traînée de flammes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche, petit impact et grosse météorite enflammée.
- **Motif demandé maintenant :** Une météorite enflammée tombe vers la pointe d’une flèche.
- **Limite :** L’étendue des dégâts n’est pas figurée.
- **Fil :** #BD7A52 → #F5C980 (or de météore contre brun chaud) ; couverture #694439.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 131 — disarm

- **Mécanique déclarée :** Désarmement : Confère une chance de forcer un monstre frappé à lâcher l'arme qu'il tient en main.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée s’éloignant d’une main blindée ouverte.
- **Motif demandé maintenant :** Une main ouverte et une épée qui s’en éloigne représentent le désarmement.
- **Limite :** La chance de déclenchement n’est pas montrée.
- **Fil :** #AAA69C → #E5D1AA (ivoire métallique contre acier foncé) ; couverture #5D6066.
- **Aura précédemment demandée :** Torsion argentée ouverte et court arc de recul.
- **Aura demandée maintenant :** Un trait de torsion s’échappe du côté opposé à un petit recul pour le désarmement. Niveaux actifs : 2,3.

## 132 — grapple

- **Mécanique déclarée :** Flèche-Grappin : Traction LONGUE et puissante vers le point d'impact (force aléatoire x1,2–x2,2), ou attire la cible touchée vers vous si accroupi.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Grappin à deux crochets avec corde enroulée.
- **Motif demandé maintenant :** Un gros grappin et sa corde identifient l’accroche.
- **Limite :** Le sens différent de traction en accroupissement reste implicite.
- **Fil :** #B5A875 → #E8D3A9 (chanvre de corde clair contre gris du grappin) ; couverture #5A5950.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 133 — commander

- **Mécanique déclarée :** Commandant : Transforme Armée du Chaos en une force mixte de loups et de Golems de Fer.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de golem et petite silhouette de loup.
- **Motif demandé maintenant :** Une tête de golem et une tête de loup représentent les deux unités invoquées.
- **Limite :** Le rôle de modification de Summon Army n’est pas dessiné.
- **Fil :** #B7AD81 → #E6E2CD (ivoire de golem contre gris sombre) ; couverture #6C7066.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 134 — illager_commander

- **Mécanique déclarée :** Commandant Illageois : Les attaques de Pillards infligent 50 % de dégâts en moins ; Armée du Chaos invoque des troupes illageoises.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Visage d’Illageois gris aux yeux verts.
- **Motif demandé maintenant :** Une grosse tête d’illageois hostile identifie les troupes appelées.
- **Limite :** La réduction de leurs dégâts n’est pas représentée.
- **Fil :** #A7B081 → #DDD398 (or fané de bannière contre vert-gris illageois) ; couverture #5D665E.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 135 — undead_commander

- **Mécanique déclarée :** Commandant de Morts-Vivants : Réduit de 50 % les dégâts des Zombies/Squelettes ; Armée du Chaos invoque des morts-vivants.
- **Contrôle du code :** Le texte parle de zombies et squelettes ; le code d’invocation choisit plus précisément des husks et des wither skeletons. Le visage générique ne reproduit pas ces variantes.
- **Motif précédemment demandé :** Crâne de squelette coiffé d’un petit casque zombie vert.
- **Motif demandé maintenant :** Un seul visage moitié squelette et moitié zombie évoque les deux types de troupes.
- **Limite :** La résistance aux attaques mortes-vivantes n’est pas dessinée.
- **Fil :** #B4B99B → #E3DEC4 (os clair contre vert mort-vivant) ; couverture #566352.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 136 — echolocation

- **Mécanique déclarée :** Écholocation : Dans l'obscurité (< 8), émet une onde sonar révélant en surbrillance les créatures proches.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Grand œil cyan avec signe de perception.
- **Motif demandé maintenant :** Un œil cyan et un seul arc de sonar représentent la détection des créatures.
- **Limite :** La condition d’obscurité ou la portée exacte ne sont pas montrées sur la base commune.
- **Fil :** #86B9C3 → #B6F0EB (cyan sonar clair contre bleu pétrole) ; couverture #405A61.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 137 — omniscient_perception

- **Mécanique déclarée :** Perception Omnisciente : Révèle en surbrillance toutes les 2 s les créatures dans un rayon de 24 blocs.
- **Contrôle du code :** La description annonce une détection toutes les deux secondes ; le handler applique l’effet toutes les 30 ticks, soit 1,5 seconde à 20 ticks/s, aux Mob dans une boîte de 24 blocs.
- **Motif précédemment demandé :** Même grand œil cyan partagé avec Echolocation.
- **Motif demandé maintenant :** Le même œil et le même arc sonar qu’Echolocation figurent la perception, avec ses couleurs et tailles propres.
- **Limite :** La portée de 24 blocs et la détection de jour comme de nuit ne sont pas dessinées.
- **Fil :** #D2ACDF → #D2ACDF (fil conservé) ; couverture #4C3A78.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 138 — veil

- **Mécanique déclarée :** Voile : Réduit de 45 % les dégâts de projectiles et de magie, et de 18 % toutes les autres sources de dégâts.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier bordé d’argent couvert d’un pli violet.
- **Motif demandé maintenant :** Un bouclier et un voile violet montrent la réduction de dégâts.
- **Limite :** Les différentes catégories de dégâts ne sont pas séparées.
- **Fil :** #B4A3CA → #E7DAF0 (lavande de voile claire contre violet sombre) ; couverture #554D6B.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 139 — mystic_mind

- **Mécanique déclarée :** Esprit Mystique : Accorde 2 points d’expérience par niveau toutes les 10 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de profil contenant une orbe d’expérience.
- **Motif demandé maintenant :** Une tête et une orbe verte évoquent le gain périodique d’expérience.
- **Limite :** La fréquence et la quantité ne sont pas représentées.
- **Fil :** #A8BC6F → #E8DB9B (or d’expérience contre vert foncé) ; couverture #4C644C.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 140 — assimilation

- **Mécanique déclarée :** Assimilation : Mange automatiquement la nourriture de votre inventaire si vous avez faim.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pomme vers une bouche avec flèche courbe.
- **Motif demandé maintenant :** Une pomme face à une bouche évoque l’alimentation automatique.
- **Limite :** L’inventaire et le seuil de faim ne sont pas dessinés.
- **Fil :** #C69568 → #F2D3A8 (crème de nourriture contre brun sombre) ; couverture #65483C.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 141 — inner_fear

- **Mécanique déclarée :** Peur Intérieure : Les assaillants de mêlée reçoivent Faiblesse et Lenteur pendant 4 secondes ; le niveau augmente leur puissance.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Attaquant repoussé près d’un visage effrayé et d’un signe bleu.
- **Motif demandé maintenant :** Un visage effrayé et un chevron bleu évoquent la faiblesse et la lenteur infligées.
- **Limite :** L’attaquant et la durée ne sont pas représentés séparément.
- **Fil :** #86A9AF → #C8DDE9 (bleu pâle de peur contre ardoise) ; couverture #3F4D58.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 142 — wardenspine

- **Mécanique déclarée :** Épine du Warden : Renvoie 2,5 dégâts soniques par niveau à tout assaillant qui vous frappe au corps à corps.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de Warden émettant une onde vers un petit attaquant.
- **Motif demandé maintenant :** Une tête de Warden et une onde sonore évoquent le renvoi de dégâts soniques.
- **Limite :** Le déclenchement par un attaquant n’est pas montré.
- **Fil :** #7EB9AD → #B0EEE1 (cyan sonore contre vert du Warden) ; couverture #385A5C.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 143 — punching_armor

- **Mécanique déclarée :** Armure Repoussante : Les assaillants sont repoussés lorsqu'ils vous frappent.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse avec un poing blindé sortant.
- **Motif demandé maintenant :** Une cuirasse et un poing sortant évoquent le recul infligé aux attaquants.
- **Limite :** La direction de l’attaque reçue n’est pas dessinée.
- **Fil :** #B6AAA0 → #E6D9C9 (ivoire métallique contre gris de cuirasse) ; couverture #60656A.
- **Aura précédemment demandée :** Front de compression gris-blanc en trois plaques et éperon de recul.
- **Aura demandée maintenant :** Un front de choc blanc et ouvert part droit devant la cuirasse. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 144 — adrenaline

- **Mécanique déclarée :** Adrénaline : Sous 40 % de vie, confère Vitesse et Résistance d'urgence.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur presque vide avec éclair jaune.
- **Motif demandé maintenant :** Un cœur presque vide et un éclair jaune évoquent le bonus d’urgence.
- **Limite :** Le seuil exact et la résistance ne sont pas chiffrés.
- **Fil :** #C68977 → #FFE3A1 (or d’adrénaline contre rouge sombre) ; couverture #6B4247.
- **Aura précédemment demandée :** Pulsation rouge ascendante fourchue avec petit zigzag.
- **Aura demandée maintenant :** Une pulsation rouge en zigzag monte vers un éclat d’urgence doré. Niveaux actifs : 2,3.

## 145 — strafe

- **Mécanique déclarée :** Esquive Latérale : Augmente votre vitesse de déplacement latéral de +8 % par niveau et offre une chance d'esquiver les projectiles.
- **Contrôle du code :** La description annonce +8 % par niveau ; la constante utilisée par applyLateralSpeedBonuses vaut 1,0 par niveau avant le facteur d’intention. Le comportement réel n’a pas été testé en jeu.
- **Motif précédemment demandé :** Deux flèches horizontales opposées et petits traits cyan.
- **Motif demandé maintenant :** Deux flèches opposées représentent l’esquive latérale.
- **Limite :** La vitesse exacte et la chance d’esquive ne sont pas indiquées.
- **Fil :** #93B6C5 → #D5E8E2 (blanc-vert de mouvement contre bleu ardoise) ; couverture #4B6472.
- **Aura précédemment demandée :** Deux courants latéraux cyan opposés et inégaux.
- **Aura demandée maintenant :** Deux traînées latérales opposées montrent le déplacement de côté. Niveaux actifs : 2,3.

## 146 — amphibious

- **Mécanique déclarée :** Amphibie : Confère Respiration Aquatique et Grâce du Dauphin dans l'eau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Dauphin bleu et bulle d’air.
- **Motif demandé maintenant :** Un dauphin et une bulle évoquent la nage et la respiration aquatique.
- **Limite :** La durée des effets n’est pas montrée.
- **Fil :** #78B3C8 → #D6F2EE (écume claire contre bleu aquatique) ; couverture #406578.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 147 — slide

- **Mécanique déclarée :** Glissade : S'accroupir en plein sprint lance une longue glissade rapide qui fauche et ralentit les ennemis.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur un trait de glissade avec petits traits de vitesse.
- **Motif demandé maintenant :** Une botte au-dessus d’un trait horizontal représente la glissade.
- **Limite :** La condition d’accroupissement et le ralentissement des ennemis ne sont pas dessinés.
- **Fil :** #A2BDCB → #E7D8B4 (sable clair de glissade contre ardoise) ; couverture #526774.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 148 — dash

- **Mécanique déclarée :** Ruée : Entamer un sprint déclenche une ruée fulgurante vers l'avant accompagnée d'une brève esquive des projectiles.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, grande flèche avant et traînée.
- **Motif demandé maintenant :** Une botte et une flèche avant représentent la ruée.
- **Limite :** La fenêtre d’esquive des projectiles n’est pas montrée.
- **Fil :** #8FB4D6 → #F3D8AC (ivoire chaud de vitesse contre bleu sombre) ; couverture #4C637A.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 149 — basic_leap_power

- **Mécanique déclarée :** Saut Renforcé Basique : Confère en permanence un bonus de Saut Amélioré proportionnel au niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte épaisse et deux traits ascendants attachés.
- **Motif demandé maintenant :** Une botte et une flèche verticale représentent le saut de la famille.
- **Limite :** La poussée en avant du palier supérieur n’est pas détaillée sur la base commune.
- **Fil :** #BBA469 → #E9D991 (or de saut contre vert sombre) ; couverture #465D46.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 150 — leap_power

- **Mécanique déclarée :** Puissance de Saut : Confère un puissant bonus de Saut Amélioré et projette vers l'avant lorsque vous sautez en sprintant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Même botte à deux traits ascendants que Basic Leap Power.
- **Motif demandé maintenant :** La même botte et la même flèche que Basic Leap Power figurent le saut, avec ses couleurs, tailles et son aura propres.
- **Limite :** La poussée avant spécifique reste implicite sur la base partagée.
- **Fil :** #D6AD58 → #D6AD58 (fil conservé) ; couverture #354E7C.
- **Aura précédemment demandée :** Deux souffles ascendants or-bleu et onde de recul basse.
- **Aura demandée maintenant :** Une trajectoire de saut dorée monte en diagonale depuis un court souffle d’appui. Niveaux actifs : 3,4,5.

## 151 — ascending_gale

- **Mécanique déclarée :** Bourrasque Ascendante : Appuyer sur Accroupi en l'air libère un courant ascendant qui propulse vers le haut et annule la chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte au-dessus d’un courant ascendant avec deux volutes.
- **Motif demandé maintenant :** Une botte portée par une volute ascendante représente le souffle vers le haut.
- **Limite :** La commande en l’air et la protection contre la chute ne sont pas montrées.
- **Fil :** #AAE7F0 → #AAE7F0 (fil conservé) ; couverture #3B6270.
- **Aura précédemment demandée :** Large courant turquoise montant avec deux branches.
- **Aura demandée maintenant :** Trois filets d’air montent en spirale ouverte, distincts du simple arc de saut. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 152 — buoy

- **Mécanique déclarée :** Torpille Aquatique : Vous propulse rapidement vers la surface de l'eau selon le niveau (Accroupi pour plonger).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Goutte à flèche montante et vague latérale.
- **Motif demandé maintenant :** Une goutte bleue contenant une flèche vers le haut représente la remontée.
- **Limite :** La plongée en accroupissement n’est pas montrée.
- **Fil :** #A7D8F0 → #E1F2F1 (écume blanche contre bleu profond) ; couverture #3C6177.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 153 — bouncy

- **Mécanique déclarée :** Bondissant : Le rebond suit la chute et perd de l’élan à chaque impact, jusqu’à s’arrêter. Aucun dégât de chute (maintenez Accroupi pour atterrir sans rebond).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte verte rebondissant sur un ressort avec marque montante.
- **Motif demandé maintenant :** Une botte au-dessus d’un ressort évoque le rebond.
- **Limite :** La perte progressive d’énergie ne figure pas.
- **Fil :** #7EAD7C → #FFE0A9 (or de ressort contre vert sombre) ; couverture #49634A.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 154 — electric_speed

- **Mécanique déclarée :** Vitesse Électrique : Augmente votre vitesse de sprint de +8 % par niveau dans un sillage d'étincelles électriques.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte bleue à éclair jaune et trait de vitesse.
- **Motif demandé maintenant :** Une botte bleue marquée d’un éclair jaune évoque la vitesse électrique.
- **Limite :** La condition de sprint et la valeur exacte restent implicites.
- **Fil :** #69ADA0 → #FFE36D (jaune électrique contre bleu ardoise) ; couverture #435A70.
- **Aura précédemment demandée :** Traînée électrique jaune vers la droite et retour bleu.
- **Aura demandée maintenant :** Un éclair horizontal et sa traînée bleue évoquent la vitesse électrique. Niveaux actifs : 2,3.

## 155 — sticky

- **Mécanique déclarée :** Adhérent : Réduit de 90 % le recul et la projection subis lorsque vous encaissez une attaque.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Semelle prise dans une masse de slime et deux liens collants.
- **Motif demandé maintenant :** Une semelle retenue par une masse de slime montre la résistance au recul.
- **Limite :** Le pourcentage précis ne figure pas.
- **Fil :** #81AD78 → #E8DCAC (ivoire chaud contre vert slime) ; couverture #496346.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 156 — blaze_walker

- **Mécanique déclarée :** Marcheur des Flammes : Confère Résistance au Feu et fige la lave directement sous vos pas en Obsidienne solide.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur obsidienne avec lave et petite flamme.
- **Motif demandé maintenant :** Une botte sur de l’obsidienne au bord de la lave représente la marche ignifugée.
- **Limite :** La résistance au feu n’est pas chiffrée.
- **Fil :** #F0C6AA → #F5D477 (or de lave contre brun sombre) ; couverture #6A4938.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 157 — bash_power

- **Mécanique déclarée :** Puissance Contondante : Bloquer de face au bouclier repousse puissamment l'assaillant et l'étourdit brièvement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier et coin de force sortant.
- **Motif demandé maintenant :** Un bouclier et une pointe de choc sortante montrent la bourrade.
- **Limite :** L’étourdissement et la condition de blocage frontal ne sont pas figurés.
- **Fil :** #C2E2F0 → #F0E4C7 (ivoire de bouclier contre acier bleu) ; couverture #526371.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 158 — bash_damage

- **Mécanique déclarée :** Dégâts Contondants : Chaque blocage frontal au bouclier renvoie 3 dégâts par niveau à l’assaillant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier à impact rouge et deux rayons sortants.
- **Motif demandé maintenant :** Un bouclier et une flèche rouge sortante évoquent les dégâts renvoyés.
- **Limite :** La quantité de dégâts n’est pas dessinée.
- **Fil :** #F0BAB5 → #ECE0D6 (acier ivoire contre couverture rouge de choc) ; couverture #694741.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 159 — shield_efficiency

- **Mécanique déclarée :** Efficacité du Bouclier : Les blocages réussis ne consomment aucune durabilité du bouclier.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier intact avec petite marque de réparation.
- **Motif demandé maintenant :** Un bouclier intact et un cadenas évoquent la durabilité préservée.
- **Limite :** La condition de blocage réussi reste implicite.
- **Fil :** #84A7AD → #F6DC87 (or de verrou contre acier foncé) ; couverture #56656C.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 160 — basic_chrono_mending

- **Mécanique déclarée :** Chrono-Réparation Basique : Restaure automatiquement 0,5 % de la durabilité maximale toutes les 6 secondes sans consommer d'XP.
- **Contrôle du code :** La description annonce 0,5 % toutes les six secondes ; le handler calcule 0,6 % × niveau avec un minimum en points de durabilité toutes les 120 ticks.
- **Motif précédemment demandé :** Sablier dans une flèche de réparation avec petite couture.
- **Motif demandé maintenant :** Un sablier et une flèche de réparation ouverte évoquent la réparation avec le temps.
- **Limite :** Le rythme de réparation des deux paliers n’est pas visible.
- **Fil :** #8099AD → #F0DEB2 (sable de sablier contre gris bleuté) ; couverture #53616C.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 161 — chrono_mending

- **Mécanique déclarée :** Réparation Temporelle : Restaure automatiquement 1,5 % de la durabilité maximale par niveau toutes les 3 secondes.
- **Contrôle du code :** Le handler répare toutes les 60 ticks : 1,5 % de durabilité maximale par niveau, avec un minimum de deux points ; les arrondis ne sont pas représentés.
- **Motif précédemment demandé :** Même sablier et flèche que Basic Chrono Mending.
- **Motif demandé maintenant :** Le même sablier et la même flèche que Basic Chrono Mending figurent la réparation dans le temps, avec son aura propre.
- **Limite :** La fréquence et la quantité de réparation ne sont pas dessinées.
- **Fil :** #9662AD → #F8D775 (or temporel contre violet sombre) ; couverture #423F74.
- **Aura précédemment demandée :** Courant temporel doré avec marques violettes et fil descendant.
- **Aura demandée maintenant :** Une courbe temporelle dorée et trois marques violettes rythment la réparation. Niveaux actifs : 3,4,5.

## 162 — basic_mending

- **Mécanique déclarée :** Raccommodage Basique : Répare cet objet lorsque vous ramassez de l'XP (+1 durabilité par orbe et par niveau).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Orbe verte touchant une plaque fissurée avec couture réparée.
- **Motif demandé maintenant :** Une orbe d’expérience et un outil évoquent la réparation par XP.
- **Limite :** L’enchantement peut aussi concerner d’autres objets.
- **Fil :** #7AAD7E → #F0E2A7 (or d’XP contre vert profond) ; couverture #4A664D.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 163 — phoenix

- **Mécanique déclarée :** Phénix : Sur coup fatal, vous ressuscite à 100 % PV dans une déflagration solaire puis se consume.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de phénix au-dessus d’un cœur et d’une croix.
- **Motif demandé maintenant :** Une tête de phénix et une croix verte évoquent la résurrection et le soin.
- **Limite :** La consommation de la rune et le déclenchement mortel ne sont pas dessinés.
- **Fil :** #F0B4A5 → #F7D382 (or de renaissance contre rouge sombre) ; couverture #76463A.
- **Aura précédemment demandée :** Feu ascendant asymétrique et traîne de braises.
- **Aura demandée maintenant :** Deux ailes de feu asymétriques remontent pour la renaissance du phénix. Niveaux actifs : 2,3.

## 164 — eternal

- **Mécanique déclarée :** Éternel : Empêche la casse à 0 durabilité, répare lentement l'objet et le conserve à la mort.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Boucle infinie entourant un petit bouclier intact.
- **Motif demandé maintenant :** Une boucle infinie autour d’un outil intact évoque l’objet éternel.
- **Limite :** La conservation après la mort et la réparation ne sont pas distinguées.
- **Fil :** #C1CBF0 → #DFDAF0 (argent-violet clair contre ardoise éternelle) ; couverture #525C72.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 165 — magnetic

- **Mécanique déclarée :** Magnétique : Champ magnétique passif : fait glisser en continu vers vous tous les objets tombés dans un rayon de 6 blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Aimant rouge et argent attirant un cube.
- **Motif demandé maintenant :** Un aimant et un cube voisin représentent l’attraction des objets.
- **Limite :** La portée exacte ne figure pas.
- **Fil :** #AD8288 → #D4E4E7 (argent d’aimant contre rouge sombre) ; couverture #614C50.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 166 — explosion_guard

- **Mécanique déclarée :** Garde Anti-Explosion : Réduit les dégâts d’explosion de 20 % par niveau, jusqu’à zéro.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier face à une explosion orange.
- **Motif demandé maintenant :** Un bouclier intact face à une explosion représente la protection contre les explosions.
- **Limite :** Le niveau exact de réduction n’est pas indiqué.
- **Fil :** #AD8A75 → #F6D28B (or de déflagration contre brun sombre) ; couverture #665346.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 167 — fire_protection_enhancement

- **Mécanique déclarée :** Protection contre le Feu Renforcée : Réduit les dégâts de feu de 12 % par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier face à une flamme orange.
- **Motif demandé maintenant :** Un bouclier intact face à une flamme représente la protection contre le feu.
- **Limite :** Le niveau exact de réduction n’est pas indiqué.
- **Fil :** #AD8068 → #F6D890 (jaune de feu contre brun sombre) ; couverture #68493D.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 168 — projectile_protection_enhancement

- **Mécanique déclarée :** Protection contre les Projectiles Renforcée : Réduit les dégâts de projectiles de 12 % par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier frappé par une flèche diagonale.
- **Motif demandé maintenant :** Un bouclier intact face à une flèche représente la protection contre les projectiles.
- **Limite :** Le niveau exact de réduction n’est pas indiqué.
- **Fil :** #C3DBF0 → #EAE7D8 (ivoire de bouclier contre acier bleu) ; couverture #52616F.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.

## 169 — divine_protection

- **Mécanique déclarée :** Protection Divine : Réduit tous les dégâts subis de 10 % par niveau total sur l'armure, jusqu'à 90 %.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier doré à croix pâle centrale.
- **Motif demandé maintenant :** Un bouclier à étoile dorée représente la protection divine générale.
- **Limite :** Le cumul entre pièces d’armure n’est pas dessiné.
- **Fil :** #A27BAD → #FFDF83 (or divin contre violet de protection) ; couverture #565575.
- **Aura précédemment demandée :** Trois rayons protecteurs dorés et arc de garde.
- **Aura demandée maintenant :** Trois rayons divins descendent vers un arc protecteur ouvert. Niveaux actifs : 3,4,5.

## 170 — infernal_armor

- **Mécanique déclarée :** Armure Infernale : Réduit les dégâts de feu et de lave de 90 % et vous éteint.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse sombre bordée de rouge et deux flammes latérales.
- **Motif demandé maintenant :** Une cuirasse sombre et une flamme évoquent la protection contre le feu et la lave.
- **Limite :** L’extinction et le pourcentage exact ne sont pas figurés.
- **Fil :** #AD7B62 → #FFD17C (or infernal contre rouge brun) ; couverture #613C35.
- **Aura précédemment demandée :** Courant de chaleur rouge-orange montant en flamme.
- **Aura demandée maintenant :** Deux voiles de chaleur s’écartent du livre pour la protection infernale. Niveaux actifs : 1.

## 171 — fire_heart

- **Mécanique déclarée :** Cœur de Feu : Accorde +%s cœur(s) près du feu ou de la lave ; perdre un cœur libère une onde répulsive sûre.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur rouge avec flamme jaune-orange.
- **Motif demandé maintenant :** Un cœur partagé et un symbole de feu distinct identifient le cœur élémentaire de feu.
- **Signe du cœur ajouté par GLSL :** feu : flamme dorée.
- **Limite :** Le bonus de cœur et son déclenchement près du feu ne sont pas chiffrés.
- **Fil :** #F0B39F → #F9CA83 (ambre de feu contre couverture rouge sombre) ; couverture #743D33.
- **Aura précédemment demandée :** Flamme rouge-orange montante à trois langues.
- **Aura demandée maintenant :** Une langue de feu étroite monte avec de petites braises pour le cœur de feu. Niveaux actifs : 2,3.

## 172 — water_heart

- **Mécanique déclarée :** Cœur d'Eau : Accorde +%s cœur(s) (régénérés dans l'eau) et restaure régulièrement faim et saturation.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur bleu avec goutte cyan.
- **Motif demandé maintenant :** Un cœur commun bleu porte une goutte claire pour l’eau.
- **Signe du cœur ajouté par GLSL :** eau : goutte claire.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #A5D0F0 → #E2F5EB (écume claire contre bleu aquatique) ; couverture #3A5B77.
- **Aura précédemment demandée :** Courant turquoise en crête avec deux lobes de gouttes descendants.
- **Aura demandée maintenant :** Une ride d’eau basse et deux gouttes de projection expriment le cœur aquatique. Niveaux actifs : 2,3.

## 173 — earth_heart

- **Mécanique déclarée :** Cœur de Terre : Accorde +%s cœur(s) sous terre, réduit les dégâts subis, ajoute une chance de parade et hâte le minage.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur brun avec feuille verte et racine.
- **Motif demandé maintenant :** Un cœur commun brun porte une feuille verte pour la terre.
- **Signe du cœur ajouté par GLSL :** terre : feuille verte.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #9DAD7C → #E1D0A1 (sable clair contre vert terre) ; couverture #596047.
- **Aura précédemment demandée :** Deux terrasses de terre ocre et racine verte.
- **Aura demandée maintenant :** Une fissure ocre et une poussière minérale évoquent la terre. Niveaux actifs : 2,3.

## 174 — wind_heart

- **Mécanique déclarée :** Cœur de Vent : Accorde +%s cœur(s) (régénérés en l'air ou Y ≥ 150) et réduit de 15 %%/cœur les projectiles.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur bleu-vert avec volute de vent blanche.
- **Motif demandé maintenant :** Un cœur commun turquoise porte un filet blanc pour le vent.
- **Signe du cœur ajouté par GLSL :** vent : filet blanc.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #BBEAF0 → #E6F2DF (blanc de vent contre vert bleuté) ; couverture #4B6B70.
- **Aura précédemment demandée :** Grand arc d’air menthe et souffle de retour.
- **Aura demandée maintenant :** Deux rubans d’air menthe filent en diagonale sans gouttes ni vague. Niveaux actifs : 2,3.

## 175 — electric_heart

- **Mécanique déclarée :** Cœur Électrique : Accorde +%s cœur(s) (régénérés sous l'orage) ; vos coups peuvent électriser, ralentir ou révéler.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur bleu avec éclair jaune.
- **Motif demandé maintenant :** Un cœur commun bleu porte un éclair jaune pour la foudre.
- **Signe du cœur ajouté par GLSL :** foudre : éclair jaune.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #6CADAD → #FFE26D (jaune d’éclair contre bleu sombre) ; couverture #454F70.
- **Aura précédemment demandée :** Branche d’éclair jaune et courant bleu.
- **Aura demandée maintenant :** Une décharge jaune se ramifie en trois branches autour du cœur électrique. Niveaux actifs : 2,3.

## 176 — shadow_heart

- **Mécanique déclarée :** Cœur d'Ombre : Accorde +%s cœur(s) (régénérés la nuit) ; vos coups drainent de la vie et subir un coup peut vous voiler.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur violet avec croissant pâle et deux volutes.
- **Motif demandé maintenant :** Un cœur commun violet porte un croissant clair pour l’ombre.
- **Signe du cœur ajouté par GLSL :** ombre : croissant violet clair.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #8371AD → #D9D2EF (argent lunaire contre violet nocturne) ; couverture #473C5B.
- **Aura précédemment demandée :** Voile violet replié et petite volute pâle.
- **Aura demandée maintenant :** Deux ombres violettes s’attirent vers un vide central sans coulure. Niveaux actifs : 2,3.

## 177 — light_heart

- **Mécanique déclarée :** Cœur de Lumière : Accorde +%s cœur(s) au soleil, repousse les monstres, blesse les morts-vivants et purge les malus.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur doré avec étoile claire.
- **Motif demandé maintenant :** Un cœur commun doré porte une étoile claire pour la lumière.
- **Signe du cœur ajouté par GLSL :** lumière : étoile claire.
- **Limite :** Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.
- **Fil :** #F0D8A8 → #F0D8A8 (fil conservé) ; couverture #75643C.
- **Aura précédemment demandée :** Grand rayon doré et trois rayons obliques.
- **Aura demandée maintenant :** Cinq fins rayons solaires s’ouvrent au-dessus du cœur de lumière. Niveaux actifs : 2,3.

## 178 — ember_core

- **Mécanique déclarée :** Noyau de Braise : Lorsque vous subissez un coup, confère 40 % de chance d'enflammer votre agresseur (casque uniquement).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Casque de fer projetant une flamme vers l’attaquant.
- **Motif demandé maintenant :** Un casque et une flamme évoquent la riposte incendiaire.
- **Limite :** La probabilité et le sens précis de la riposte restent implicites.
- **Fil :** #F0C8AD → #F0C8AD (fil conservé) ; couverture #6A4A3B.
- **Aura précédemment demandée :** Brève flamme de riposte orange avec courant de braises.
- **Aura demandée maintenant :** Une brève poussée de feu part sur le côté pour la riposte du casque. Niveaux actifs : 2,3.

## 179 — tidal_ward

- **Mécanique déclarée :** Garde des Marées : Confère Respiration Aquatique et vous soigne régulièrement lorsque vous nagez (bottes uniquement).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte dans une vague avec petite croix de soin.
- **Motif demandé maintenant :** Une botte au-dessus d’une vague représente la protection aquatique.
- **Limite :** Le soin et la respiration ne sont pas détaillés dans le motif.
- **Fil :** #629FAD → #D5F3E8 (écume claire contre bleu de marée) ; couverture #3C5F6E.
- **Aura précédemment demandée :** Marée cyan, courant de retour et bulles basses.
- **Aura demandée maintenant :** Deux courants d’écume reviennent vers une petite croix verte pour le soin aquatique. Niveaux actifs : 2,3.

## 180 — stonebound_roots

- **Mécanique déclarée :** Racines de Pierre : Réduit fortement le recul et les chutes en échange de -12 % de vitesse (jambières).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte ancrée à une dalle par deux racines.
- **Motif demandé maintenant :** Des jambières enracinées remplacent la botte qui désignait la mauvaise pièce d’armure.
- **Limite :** La réduction des chutes et le ralentissement ne sont pas détaillés.
- **Fil :** #A1AD85 → #DFD4A7 (pierre sableuse contre vert terre) ; couverture #5A604D.
- **Aura précédemment demandée :** Deux branches d’énergie racinaire olive au sol.
- **Aura demandée maintenant :** Deux racines d’énergie basses s’ancrent au sol, sans nuage ascendant. Niveaux actifs : 2,3.
