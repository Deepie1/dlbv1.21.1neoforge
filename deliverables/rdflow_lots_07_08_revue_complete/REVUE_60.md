# Revue complète — lots 7 et 8

Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.

La source de King est son correctif violet et or publié après l’archive des lots 1–11 ; l’ancienne version kaki n’est pas réintroduite.

## 181 — gale_step

- **Mécanique déclarée :** Pas du Vent : Augmente passivement la hauteur de vos sauts de +10 % par niveau et amortit vos réceptions au sol.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte bleu-vert au-dessus d’un souffle, avec deux traits ascendants.
- **Motif demandé maintenant :** Une botte et un souffle ascendant représentent le saut renforcé. *Consigne exacte :* One thick blue-gray Minecraft boot sits above a single pale-cyan upward curved wind stroke, with a transparent gap under its sole.
- **Limite :** L’amortissement de la chute et le bonus exact restent implicites.
- **Fil :** #6DA9AD → #DAF1E5 (écume de vent sur bleu pétrole) ; couverture #43646B, contraste nominal 2.42 → 5.40.
- **Aura précédemment demandée :** Voile de vent turquoise montant à gauche, extrémité fourchue.
- **Aura demandée maintenant :** Un courant ascendant à gauche rappelle la poussée du saut. Niveaux actifs : 2,3.

## 182 — overcharge

- **Mécanique déclarée :** Surcharge : Les coups critiques libèrent un éclair en chaîne sur les ennemis proches (amplifié sous l'orage).
- **Contrôle du code :** Dans UniversalEnchantmentHandler.java, la chaîne a une chance de 20 + 10 × niveau % sur critique ; son amplification par temps de pluie exige aussi Thundercall Pact. La phrase de langue seule ne précise pas ces conditions.
- **Motif précédemment demandé :** Épée frappant une cible, éclair vers une deuxième cible.
- **Motif demandé maintenant :** Un éclair relie deux cibles pour la foudre en chaîne. *Consigne exacte :* One broad golden lightning bolt joins two separate dark square targets, one at lower left and one at upper right.
- **Limite :** Le coup critique et le bonus par orage ne sont pas dessinés.
- **Fil :** #64ADA4 → #FFE477 (éclair doré sur bleu d’orage) ; couverture #405773, contraste nominal 2.85 → 5.87.
- **Aura précédemment demandée :** Éclair jaune descendant ramifié en plusieurs branches.
- **Aura demandée maintenant :** Un éclair ramifié relie deux points pour la réaction en chaîne. Niveaux actifs : 2,3.

## 183 — radiant_ward

- **Mécanique déclarée :** Égide Radieuse : Offre 15 % de chance d'annuler un coup reçu et dissipe régulièrement les effets négatifs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier bleu à étoile et bord dorés.
- **Motif demandé maintenant :** Un bouclier et un rayon dévié suggèrent un coup annulé. *Consigne exacte :* One broad silver shield fills the left side; a short golden ray bends away from its upper-right edge.
- **Limite :** La purification périodique et la probabilité ne sont pas montrées.
- **Fil :** #75ADAC → #FFE7AD (ivoire divin sur ardoise) ; couverture #505B75, contraste nominal 2.69 → 5.59.
- **Aura précédemment demandée :** Deux panneaux dorés en auvent et un contrefort.
- **Aura demandée maintenant :** Des rayons divins tombent sur un arc protecteur ouvert, à la place du toit géométrique. Niveaux actifs : 2,3.

## 184 — umbral_pact

- **Mécanique déclarée :** Pacte Ombral : Réduit les dégâts dans l'ombre mais les augmente au soleil ; dépense parfois un peu de PV pour Invisibilité.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier, lune, petit soleil et flèche rouge.
- **Motif demandé maintenant :** Un bouclier sous une lune représente la protection dans l’obscurité. *Consigne exacte :* One large dark-blue shield sits below one pale crescent moon, with a clear gap between the shield and moon.
- **Limite :** Le malus au soleil et l’invisibilité contre des points de vie ne sont pas représentés.
- **Fil :** #8774AD → #DBCDF0 (lune lavande sur violet nuit) ; couverture #463E5B, contraste nominal 2.44 → 6.67.
- **Aura précédemment demandée :** Large voile violet replié et ruban sombre descendant.
- **Aura demandée maintenant :** Un voile d’ombre violet se replie vers le livre sans coulure. Niveaux actifs : 2,3.

## 185 — heart_resonance

- **Mécanique déclarée :** Résonance des Cœurs : Amplifie votre Cœur Élémentaire et octroie Régénération + Absorption dès 3 cœurs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur à pulsation dorée et deux petits reflets.
- **Motif demandé maintenant :** Un cœur rouge traversé d’une pulsation dorée évoque la résonance des cœurs élémentaires. *Consigne exacte :* One large red Minecraft heart fills the canvas; a single thick gold heartbeat zigzag crosses its center.
- **Limite :** La régénération et l’absorption ne sont pas distinguées.
- **Fil :** #F0BBBE → #F0BBBE (fil conservé) ; couverture #6B4851, contraste nominal 4.70 → 4.70.
- **Aura précédemment demandée :** Pulsation rouge-or avec échos.
- **Aura demandée maintenant :** Une pulsation rouge et son écho doré expriment la résonance. Niveaux actifs : 1.

## 186 — salamanders_vow

- **Mécanique déclarée :** Vœu de la Salamandre : En feu : régénère vos PV et accorde +20 % dégâts, mais le contact de l'eau vous blesse (casque).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de salamandre orange entourée de flammes.
- **Motif demandé maintenant :** Un casque et une flamme montrent la condition de brûlure du pacte. *Consigne exacte :* One thick silver Minecraft helmet sits at left; one large orange flame with two broad tips rises separately at right.
- **Limite :** Le soin, le bonus de dégâts et la vulnérabilité à l’eau ne sont pas séparés.
- **Fil :** #F0BBA3 → #F0BBA3 (fil conservé) ; couverture #734936, contraste nominal 4.51 → 4.51.
- **Aura précédemment demandée :** Trois langues de feu et canal de braises.
- **Aura demandée maintenant :** Deux flammes basses et des braises montantes rappellent la brûlure du casque. Niveaux actifs : 2,3.

## 187 — riptide_curse

- **Mécanique déclarée :** Malédiction du Contre-Courant : Nage fulgurante et Respiration Aquatique, mais +25 % de dégâts subis hors de l'eau (jambières).
- **Contrôle du code :** La description indique +25 % hors de l’eau ; le handler applique 20 % par niveau quand isInWaterOrRain() est faux, donc pas sous la pluie. Ce désaccord n’est pas tranché par un test en jeu.
- **Motif précédemment demandé :** Botte sur une vague avec soleil et petit avertissement.
- **Motif demandé maintenant :** Des jambières au-dessus d’une vague corrigent l’ancienne botte et montrent le milieu aquatique. *Consigne exacte :* One large pair of dark-blue Minecraft leggings with two thick legs sits above one broad turquoise wave.
- **Limite :** La respiration et le malus hors de l’eau ne sont pas représentés.
- **Fil :** #A2D7F0 → #A2D7F0 (fil conservé) ; couverture #375D76, contraste nominal 4.52 → 4.52.
- **Aura précédemment demandée :** Masse d’eau plongeante avec écume et gouttes basses.
- **Aura demandée maintenant :** Un courant plongeant et une crête d’écume distinguent la malédiction aquatique. Niveaux actifs : 2,3.

## 188 — titans_grasp

- **Mécanique déclarée :** Étreinte du Titan : Augmente puissamment vos dégâts de mêlée de +35 %, en échange d'une vitesse d'attaque réduite (arme uniquement).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Gros poing de pierre fermé.
- **Motif demandé maintenant :** Un poing massif et une épée évoquent le coup puissant. *Consigne exacte :* One large gray blocky clenched fist fills the left side; one short broad silver Minecraft sword stands separately on the right.
- **Limite :** La lenteur d’attaque en contrepartie ne figure pas.
- **Fil :** #AD9A86 → #EBD9BA (ivoire de pierre sur gris titan) ; couverture #61584F, contraste nominal 2.57 → 5.03.
- **Aura précédemment demandée :** Deux grandes plaques de pression grises et coin ocre.
- **Aura demandée maintenant :** Deux pressions minérales convergent vers des éclats de poussière. Niveaux actifs : 2,3.

## 189 — zephyrs_gambit

- **Mécanique déclarée :** Gambit du Zéphyr : Subir un coup critique offre une chance de vous téléporter à courte distance pour esquiver.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte bondissante, image cyan et trait de mouvement.
- **Motif demandé maintenant :** Une botte et son image décalée évoquent la téléportation d’esquive. *Consigne exacte :* One thick gray Minecraft boot faces right; one separated faint cyan boot-shaped afterimage sits directly behind it on the left.
- **Limite :** Le déclenchement sur coup critique reste implicite.
- **Fil :** #B8E2F0 → #B8E2F0 (fil conservé) ; couverture #4B6675, contraste nominal 4.39 → 4.39.
- **Aura précédemment demandée :** Deux traînées cyan décalées vers la droite.
- **Aura demandée maintenant :** Deux traînées décalées montrent un déplacement instantané latéral. Niveaux actifs : 2,3.

## 190 — thundercall_pact

- **Mécanique déclarée :** Pacte d'Appel-Foudre : Amplifie fortement vos éclairs et arcs électriques lorsqu'il pleut ou tonne (arme uniquement).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée, nuage, éclair et deux gouttes.
- **Motif demandé maintenant :** Un nuage pluvieux et un éclair représentent le renforcement électrique sous la pluie. *Consigne exacte :* One dark-blue rain cloud hangs above a single thick yellow lightning bolt; two short blue rain strokes descend beside it.
- **Limite :** L’arme et les effets électriques déjà actifs ne sont pas montrés.
- **Fil :** #6CADA3 → #FFDC70 (éclair d’or sur bleu d’orage) ; couverture #415269, contraste nominal 3.09 → 5.97.
- **Aura précédemment demandée :** Nuage bas, éclair doré et traits de pluie.
- **Aura demandée maintenant :** Nuage, pluie fine et éclair identifient le pacte lié aux intempéries. Niveaux actifs : 2,3.

## 191 — voidlings_hunger

- **Mécanique déclarée :** Faim du Néant : Puissant vol de vie la nuit, mais draine lentement votre santé en plein soleil (casque).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouche violette aspirant un cœur sous une lune.
- **Motif demandé maintenant :** Une bouche sombre mordant un cœur évoque le vol de vie nocturne. *Consigne exacte :* One large dark-violet open mouth faces left on the right half; one small red heart sits just inside its open jaws.
- **Limite :** La nuit et les dégâts sous le soleil restent implicites.
- **Fil :** #9979AD → #E8CCDE (rose pâle du vol de vie sur violet sombre) ; couverture #493950, contraste nominal 2.87 → 7.12.
- **Aura précédemment demandée :** Canal violet aspirant avec fragments et langue rouge.
- **Aura demandée maintenant :** Une spirale d’aspiration nocturne et une traîne rouge évoquent le vol de vie. Niveaux actifs : 2,3.

## 192 — seraphs_judgment

- **Mécanique déclarée :** Jugement du Séraphin : Inflige +45 % de dégâts sacrés aux morts-vivants, mais -25 % à toutes les autres créatures (arme uniquement).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée dorée entourée de deux ailes pâles.
- **Motif demandé maintenant :** Une épée dorée et un crâne de squelette identifient les morts-vivants visés. *Consigne exacte :* One thick golden Minecraft sword points upward on the left; one large white square skeleton skull sits separately on the right.
- **Limite :** Le malus contre les autres créatures n’est pas montré.
- **Fil :** #AD9B78 → #F9E6B0 (ivoire sacré sur gris chaud) ; couverture #665F48, contraste nominal 2.35 → 5.15.
- **Aura précédemment demandée :** Deux éventails ailés et un mince faisceau vertical.
- **Aura demandée maintenant :** Un faisceau divin vertical et deux rayons fins remplacent les grands panneaux ailés. Niveaux actifs : 2,3.

## 193 — chimeras_whim

- **Mécanique déclarée :** Caprice de la Chimère : Chaque saut déclenche un pouvoir aléatoire parmi vos Cœurs Élémentaires équipés.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sautante portant trois effets élémentaires.
- **Motif demandé maintenant :** Un cœur élémentaire et une flèche de saut suggèrent le déclenchement en sautant. *Consigne exacte :* One large red heart with square lobes fills the left side; one thick pale-cyan upward arrow stands separately on its right.
- **Limite :** Le choix aléatoire parmi les éléments actifs n’est pas précisé.
- **Fil :** #A981AD → #D3F0E4 (menthe élémentaire sur prune) ; couverture #5B526A, contraste nominal 2.25 → 6.07.
- **Aura précédemment demandée :** Flamme, éclaboussure et souffle sur trois côtés.
- **Aura demandée maintenant :** Feu, éclaboussure et souffle occupent chacun une direction pour le hasard élémentaire. Niveaux actifs : 1.

## 194 — nether_corrosion

- **Mécanique déclarée :** Corrosion du Nether : Dans la fournaise du Nether, la durabilité de cet équipement se ronge continuellement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bloc du Nether et cuirasse fissurée.
- **Motif demandé maintenant :** Une cuirasse fissurée et un bloc rouge évoquent la corrosion au Nether. *Consigne exacte :* One gray Minecraft chestplate has one broad dark crack down its center; one small dark-red Nether block sits separately to its left.
- **Limite :** Le temps et les autres types d’objet ne sont pas figurés.
- **Fil :** #AD7C67 → #FFD19D (braise claire sur brun Nether) ; couverture #624439, contraste nominal 2.43 → 6.18.
- **Aura précédemment demandée :** Tache de rouille, fissure et cendres.
- **Aura demandée maintenant :** Une fissure chaude et des cendres sèches rappellent l’usure au Nether. Niveaux actifs : 1.

## 195 — end_corrosion

- **Mécanique déclarée :** Corrosion de l'End : Dans le vide de l'End, cet équipement se désagrège peu à peu avec le temps.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pierre de l’End et armure se brisant en deux.
- **Motif demandé maintenant :** Une cuirasse fissurée et une pierre pâle différencient la corrosion de l’End. *Consigne exacte :* One gray Minecraft chestplate has one broad dark crack down its center; one small pale-yellow End stone block sits separately to its left.
- **Limite :** Le temps et les autres types d’objet ne sont pas figurés.
- **Fil :** #9B7AAD → #F2E7B4 (pierre de l’End sur violet sombre) ; couverture #50435D, contraste nominal 2.51 → 7.33.
- **Aura précédemment demandée :** Escalier de quatre plans violets et fissure magenta.
- **Aura demandée maintenant :** Des éclats de pierre pâle se désagrègent au lieu d’un escalier carré violet. Niveaux actifs : 1.

## 196 — fear

- **Mécanique déclarée :** Peur : Dans le noir ou sous terre : -25 % dégâts (-30 % boss) et vitesse de minage réduite.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Visage effrayé, pioche et flèche rouge descendante.
- **Motif demandé maintenant :** Un visage effrayé et une pioche abaissée évoquent le ralentissement minier. *Consigne exacte :* One large pale square frightened face fills the left side; one thick gray Minecraft pickaxe points down on the right.
- **Limite :** La condition d’obscurité et la perte de dégâts ne sont pas détaillées.
- **Fil :** #8592AD → #8592AD (fil conservé) ; couverture #464957, contraste nominal 2.86 → 2.86.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 197 — haste_surge

- **Mécanique déclarée :** Décharge de Célérité : Chaque seconde, donne 10 % de chance par niveau d’obtenir Célérité I pendant 6 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche sur un éclair de vitesse doré.
- **Motif demandé maintenant :** Une pioche et un éclair de vitesse représentent l’effet Haste. *Consigne exacte :* One thick gray Minecraft pickaxe leans diagonally on the left; one broad yellow acceleration bolt stands separately on the right.
- **Limite :** Le hasard et la durée temporaire ne sont pas figurés.
- **Fil :** #A4AD8B → #F1DDA3 (or de vitesse sur gris minéral) ; couverture #5A5C55, contraste nominal 2.88 → 5.04.
- **Aura précédemment demandée :** Trois traits de vitesse dorés et un coin bleu.
- **Aura demandée maintenant :** Trois traits de vitesse minière dorés montent en diagonale. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 198 — breath_holding

- **Mécanique déclarée :** Apnée : Votre réserve d'air se recharge constamment sous l'eau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bulle contenant deux poumons stylisés.
- **Motif demandé maintenant :** Une bulle contenant une flèche montante représente le renouvellement d’air. *Consigne exacte :* One large round blue air bubble fills the canvas; a thick white upward arrow sits clearly inside its center.
- **Limite :** La condition sous l’eau n’est pas explicitée par une scène.
- **Fil :** #ACDBF0 → #ACDBF0 (fil conservé) ; couverture #426479, contraste nominal 4.25 → 4.25.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 199 — high_altitude_hypoxia

- **Mécanique déclarée :** Hypoxie d'Altitude : Vous subissez 30 % de dégâts en moins en haute altitude (au-dessus de y=100).
- **Contrôle du code :** Le handler ajoute aussi une poussée verticale au saut au-dessus de Y=100 ; le motif ne la montre pas.
- **Motif précédemment demandé :** Bouclier, montagne et petite flèche ascendante.
- **Motif demandé maintenant :** Un bouclier et une montagne représentent la réduction des dégâts en altitude. *Consigne exacte :* One broad silver shield fills the left half; one large white angular mountain peak fills the right half.
- **Limite :** Le seuil Y et le pourcentage ne sont pas visibles.
- **Fil :** #BDDFF0 → #BDDFF0 (fil conservé) ; couverture #526777, contraste nominal 4.20 → 4.20.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 200 — deep_hypoxia

- **Mécanique déclarée :** Hypoxie des Profondeurs : Vous subissez 30 % de dégâts en moins dans les profondeurs (sous y=20).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier, grotte et flèche descendante.
- **Motif demandé maintenant :** Un bouclier et une entrée de grotte représentent la protection en profondeur. *Consigne exacte :* One broad silver shield fills the left half; one dark cave entrance cut into a gray stone arch fills the right half.
- **Limite :** Le seuil Y et le pourcentage ne sont pas visibles.
- **Fil :** #88ADA6 → #DADDD2 (pierre claire sur ardoise profonde) ; couverture #4C5C5A, contraste nominal 2.87 → 5.11.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 201 — curse_of_tremor

- **Mécanique déclarée :** Malédiction du Tremblement : Votre prise vous trahit : 15 % de chance de lâcher votre arme en frappant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Main lâchant une épée, flèche de chute et signes de tremblement.
- **Motif demandé maintenant :** Une épée qui échappe à une main ouverte montre la perte de l’arme. *Consigne exacte :* One broad complete silver Minecraft sword slips diagonally downward from one open brown hand; a transparent gap separates fingers and grip.
- **Limite :** La probabilité et le déclenchement au coup ne sont pas chiffrés.
- **Fil :** #AD8BA5 → #EBD7C6 (ivoire d’arme sur prune gris) ; couverture #61545D, contraste nominal 2.39 → 5.13.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 202 — inverted_arrows

- **Mécanique déclarée :** Flèches Inversées : Toute la salve de flèches peut partir vers l’arrière.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche naturelle devant un grand retour rouge-orange vers la gauche.
- **Motif demandé maintenant :** La flèche naturelle est devant un gros symbole rouge-orange de retour orienté vers l’arrière, conformément à la correction demandée. *Consigne exacte :* One complete Minecraft projectile arrow lies horizontally in front: a broad silver triangular point on the LEFT, brown wooden shaft and white feathers on the RIGHT. Behind it place one MUCH LARGER thick red-orange U-turn direction arrow, curving over the projectile and ending in a broad triangular head pointing LEFT. Keep the two arrows visibly separate; never use purple.
- **Limite :** Le renvoi de toute la volée reste résumé par une seule flèche.
- **Fil :** #DFCAAA → #DFCAAA (fil conservé) ; couverture #384A52, contraste nominal 5.80 → 5.80.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 203 — whisper

- **Mécanique déclarée :** Murmure : Vos flèches infligent des dégâts perforants supplémentaires égaux au double des points d'armure de la cible.
- **Contrôle du code :** Le handler calcule les dégâts additionnels comme deux fois les points d’armure multipliés par le niveau ; la description abrégée ne mentionne pas ce facteur.
- **Motif précédemment demandé :** Pointe perçant une plaque et deux ondes sonores.
- **Motif demandé maintenant :** Une flèche traverse une plaque brisée pour les dégâts perce-armure. *Consigne exacte :* One complete thick silver arrow points right through one large cracked dark-gray armor plate; the arrowhead emerges on the far side.
- **Limite :** Le calcul basé sur le double des points d’armure n’est pas indiqué.
- **Fil :** #BED7F0 → #BED7F0 (fil conservé) ; couverture #4A5B6B, contraste nominal 4.72 → 4.72.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 204 — flint_heart

- **Mécanique déclarée :** Cœur de Silex : Ajoute +2,5 dégâts perforants par niveau aux flèches, en échange d'une légère usure supplémentaire de l'arc.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur de silex traversé par une pointe avec étincelle.
- **Motif demandé maintenant :** Une pointe de silex et un arc fissuré montrent la pénétration au prix de l’usure. *Consigne exacte :* One large dark flint arrowhead points upward on the left; one thick brown bow with a visible cracked limb stands on the right.
- **Limite :** La valeur précise des dégâts supplémentaires ne figure pas.
- **Fil :** #AD998B → #E7D7B1 (silex clair sur roche sombre) ; couverture #5C5552, contraste nominal 2.68 → 5.13.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 205 — ricochet

- **Mécanique déclarée :** Ricochet : À l'impact sur une cible, la flèche ricoche en chaîne vers un ennemi proche supplémentaire par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche touchant une cible et ricochant vers une seconde.
- **Motif demandé maintenant :** Un projectile touche une cible puis repart vers le haut pour le ricochet. *Consigne exacte :* One complete thick silver arrow travels from lower left into a single dark square target at right; a broad gold direction arrow leaves that target upward.
- **Limite :** Les cibles ultérieures et le nombre par niveau restent implicites.
- **Fil :** #CBDFF0 → #CBDFF0 (fil conservé) ; couverture #57646D, contraste nominal 4.45 → 4.45.
- **Aura précédemment demandée :** Trajectoire argentée heurtant un éclat puis remontant.
- **Aura demandée maintenant :** Une trajectoire change une seule fois de direction au point d’impact. Niveaux actifs : 3,4,5.

## 206 — ranger

- **Mécanique déclarée :** Rôdeur : En visant avec un arc ou une arbalète, confère Vitesse selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Arc armé avec deux traits de vitesse cyan.
- **Motif demandé maintenant :** Un arc et une flèche de déplacement évoquent la vitesse en visée. *Consigne exacte :* One thick brown Minecraft bow stands upright on the left; one broad cyan arrow points right on the right side.
- **Limite :** La condition de visée et l’arbalète ne sont pas explicites.
- **Fil :** #82AD85 → #F0DEAE (cuir clair de ranger sur vert sombre) ; couverture #4B604D, contraste nominal 2.68 → 5.12.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 207 — zero_gravity_shot

- **Mécanique déclarée :** Tir Sans Gravité : Vos flèches et carreaux ignorent totalement la gravité et filent en trajectoire parfaitement rectiligne.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche horizontale et ligne droite blanche.
- **Motif demandé maintenant :** Une flèche parallèle à un guide droit montre le tir sans gravité. *Consigne exacte :* One complete thick silver arrow lies horizontally pointing right; one straight cyan horizontal guide line runs just below it without touching it.
- **Limite :** La distance et l’arbalète ne sont pas montrées.
- **Fil :** #B7D5F0 → #B7D5F0 (fil conservé) ; couverture #475B70, contraste nominal 4.60 → 4.60.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 208 — enemy_attractor

- **Mécanique déclarée :** Attracteur d'Ennemis : L'ennemi touché devient la cible des monstres proches.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cible rouge et trois petites têtes tournées vers elle.
- **Motif demandé maintenant :** Deux flèches entrantes vers une cible représentent les ennemis attirés par elle. *Consigne exacte :* One dark square target sits in the center; two thick red arrows point INWARD toward it from opposite sides.
- **Limite :** Le projectile initial et les créatures voisines ne sont pas dessinés.
- **Fil :** #AD807D → #EBD6CC (ivoire de cible sur rouge sombre) ; couverture #654B4B, contraste nominal 2.31 → 5.64.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 209 — astral_pierce

- **Mécanique déclarée :** Perforation Astrale : Vos flèches et carreaux traversent 1 cible ou paroi fine par niveau avant de s'arrêter.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche traversant deux blocs de mur.
- **Motif demandé maintenant :** Une flèche traversant une barrière évoque la perforation astrale. *Consigne exacte :* One complete thick silver arrow points right through one wide violet vertical barrier; its point clearly emerges on the far side.
- **Limite :** Le nombre de cibles ou de murs traversés ne figure pas.
- **Fil :** #C4BBF0 → #C4BBF0 (fil conservé) ; couverture #504B70, contraste nominal 4.54 → 4.54.
- **Aura précédemment demandée :** Rayon cyan traversant deux membranes violettes.
- **Aura demandée maintenant :** Un rayon droit traverse deux membranes disjointes pour la perforation. Niveaux actifs : 3,4,5.

## 210 — heavy_range

- **Mécanique déclarée :** Longue Portée : Propulse les traits d'arbalète 35 % plus vite par niveau et ajoute +2 dégâts/niv. (+bonus à longue distance).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Carreau épais avec deux marques de pression orange.
- **Motif demandé maintenant :** Une arbalète et une grosse pointe évoquent les carreaux rapides et puissants. *Consigne exacte :* One thick brown Minecraft crossbow points right on the left side; one broad orange arrowhead points right separately on the right.
- **Limite :** Le bonus à longue distance et les valeurs exactes restent implicites.
- **Fil :** #AD8F75 → #F6D1A1 (cuivre clair sur brun d’arbalète) ; couverture #665346, contraste nominal 2.41 → 5.03.
- **Aura précédemment demandée :** Coin de pression cuivré et deux traînées épaisses.
- **Aura demandée maintenant :** Une poussée cuivrée horizontale et son sillage évoquent le carreau lourd. Niveaux actifs : 3,4,5.

## 211 — peregrine

- **Mécanique déclarée :** Faucon Pèlerin : Si la cible est plus bas, ajoute 0,5 dégât par bloc vertical et par niveau, jusqu’à 20 blocs.
- **Contrôle du code :** Le handler n’applique le bonus que si la différence verticale est supérieure à un bloc, avec un plafond de 20 blocs.
- **Motif précédemment demandé :** Flèche plongeant vers une cible et ligne de distance.
- **Motif demandé maintenant :** Un faucon et une flèche descendante évoquent l’avantage de hauteur. *Consigne exacte :* One large blocky gray falcon head faces down-right on the left side; one thick yellow arrow points diagonally down on the right.
- **Limite :** La différence de hauteur exacte et son plafond ne figurent pas.
- **Fil :** #B2D9F0 → #B2D9F0 (fil conservé) ; couverture #435A70, contraste nominal 4.80 → 4.80.
- **Aura précédemment demandée :** Courant bleu plongeant et petite facette de plume.
- **Aura demandée maintenant :** Une traînée d’air plongeante évoque l’avantage de hauteur du faucon. Niveaux actifs : 2,3.

## 212 — wraith_arrow

- **Mécanique déclarée :** Flèche Spectre : Vos flèches déchirent l'âme de la cible : infligent +5 % de ses PV max en dégâts et la révèlent en Surbrillance.
- **Contrôle du code :** Le handler soigne aussi le tireur de 10 % de sa vie maximale si ce bonus élimine la cible ; ce volet est absent de la description de langue et du motif.
- **Motif précédemment demandé :** Pointe d’acier contenant une flamme fantomatique.
- **Motif demandé maintenant :** Une flèche traversant une âme cyan évoque les dégâts spectraux. *Consigne exacte :* One thick silver arrow points right through one pale-cyan ghost face with two dark square eyes.
- **Limite :** Les dégâts proportionnels aux points de vie et le surlignage ne sont pas distingués.
- **Fil :** #6FA1AD → #C4F1EA (cyan spectral sur bleu sombre) ; couverture #3E5661, contraste nominal 2.72 → 6.32.
- **Aura précédemment demandée :** Courant spectral cyan avec flamme et queue brisée.
- **Aura demandée maintenant :** Deux flammes spectrales s’élèvent et s’effilochent comme une âme arrachée. Niveaux actifs : 1.

## 213 — blazing_arrow

- **Mécanique déclarée :** Flèche Enflammée : Enflamme pendant 4 secondes les ennemis dans un rayon de 6 blocs autour de l’impact.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pointe entourée de trois flammes orange.
- **Motif demandé maintenant :** Une flèche et une flamme représentent l’incendie à l’impact. *Consigne exacte :* One complete thick silver arrow points right; one large orange flame rises separately above its arrowhead.
- **Limite :** Le rayon de six blocs et la durée ne sont pas figurés.
- **Fil :** #F0BBA8 → #F0BBA8 (fil conservé) ; couverture #6C4837, contraste nominal 4.73 → 4.73.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 214 — dragons_breath_arrow

- **Mécanique déclarée :** Flèche de Souffle de Dragon : Les flèches laissent un nuage de souffle persistant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche, nuage violet et petite tête de dragon.
- **Motif demandé maintenant :** Une flèche entre dans un nuage violet pour le souffle persistant du dragon. *Consigne exacte :* One complete thick silver arrow points right into one large purple cloud with three broad rounded pixel lobes and one dark transparent gap.
- **Limite :** La durée du nuage n’est pas visible.
- **Fil :** #976AAD → #F1D4F0 (lavande du souffle contre violet dragon) ; couverture #543E67, contraste nominal 2.20 → 6.82.
- **Aura précédemment demandée :** Panache de vapeur violet et deux vrilles.
- **Aura demandée maintenant :** Un souffle violet poreux s’étire à l’horizontale puis se dissipe. Niveaux actifs : 1.

## 215 — water_arrow

- **Mécanique déclarée :** Flèche d'Eau : Crée de l'eau et fait fleurir un rayon de 4 blocs à l'impact ; blesse plus les cibles sensibles à l'eau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pointe dans une goutte avec vague et petite feuille.
- **Motif demandé maintenant :** Une flèche entre dans une goutte pour la pose d’eau à l’impact. *Consigne exacte :* One complete thick silver arrow points right into one large bright-blue water droplet.
- **Limite :** La pousse des plantes, les ennemis de feu et le rayon ne sont pas dessinés.
- **Fil :** #A9D7F0 → #A9D7F0 (fil conservé) ; couverture #3D6276, contraste nominal 4.26 → 4.26.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 216 — dry_arrow

- **Mécanique déclarée :** Flèche Sèche : Assèche 4 blocs à l'impact : dissipe l'eau et les herbes, et fige le magma en obsidienne.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche dirigée vers une goutte barrée.
- **Motif demandé maintenant :** Une goutte barrée et une pointe évoquent l’assèchement. *Consigne exacte :* One large blue water droplet fills the left side; one thick ochre diagonal bar crosses it out, while a short silver arrowhead points at it from the right.
- **Limite :** La suppression des herbes et le refroidissement du magma ne sont pas montrés.
- **Fil :** #AD9B7E → #EFD9A1 (sable sec contre brun de terre) ; couverture #655B4C, contraste nominal 2.46 → 4.79.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 217 — heavy_impact

- **Mécanique déclarée :** Impact Lourd : Vos projectiles infligent +4 dégâts supplémentaires par niveau et repoussent puissamment la cible.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche poussant une cible avec choc orange.
- **Motif demandé maintenant :** Une flèche pousse une cible avec un choc orange pour l’impact lourd. *Consigne exacte :* One complete thick silver arrow points right into one dark square target; one large orange impact wedge projects from its far side.
- **Limite :** Le bonus de dégâts par niveau n’est pas chiffré.
- **Fil :** #AD8977 → #F8D5AF (cuivre de choc contre brun) ; couverture #655247, contraste nominal 2.32 → 5.31.
- **Aura précédemment demandée :** Deux plaques de compression orange et dent d’impact.
- **Aura demandée maintenant :** Un choc court projette deux éclats et se distingue du long sillage Heavy Range. Niveaux actifs : 2,3.

## 218 — teleport_arrow

- **Mécanique déclarée :** Flèche de Téléportation : Vous vous téléportez là où votre flèche atterrit.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche vers un portail avec deux silhouettes du joueur.
- **Motif demandé maintenant :** Une flèche atteint un portail contenant le joueur pour sa téléportation. *Consigne exacte :* One thick silver arrow points right into a large open violet portal; one pale blocky player silhouette stands inside the portal opening.
- **Limite :** Le départ du joueur et le lieu exact d’arrivée restent implicites.
- **Fil :** #C9BBF0 → #C9BBF0 (fil conservé) ; couverture #514B70, contraste nominal 4.57 → 4.57.
- **Aura précédemment demandée :** Équerre lumineuse violette et fragments d’arrivée.
- **Aura demandée maintenant :** Un départ violet et une arrivée blanche espacés figurent le saut spatial. Niveaux actifs : 1.

## 219 — swap_arrow

- **Mécanique déclarée :** Flèche d'Échange : Échange votre position avec la cible touchée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Deux silhouettes, deux flèches opposées et petit projectile.
- **Motif demandé maintenant :** Deux silhouettes et deux flèches opposées représentent l’échange de positions. *Consigne exacte :* Two large blocky figures stand apart, a pale player on the left and a dark target on the right; two thick curved cyan arrows between them point in opposite directions.
- **Limite :** La flèche de projectile déclencheuse n’est pas dessinée.
- **Fil :** #AED9F0 → #AED9F0 (fil conservé) ; couverture #415F74, contraste nominal 4.49 → 4.49.
- **Aura précédemment demandée :** Deux pistes de transfert cyan et violette opposées.
- **Aura demandée maintenant :** Deux courants opposés et décalés distinguent l’échange de la téléportation simple. Niveaux actifs : 1.

## 220 — toy

- **Mécanique déclarée :** Jouet : Tire une rafale rapide (~5 flèches/s) sans munitions qui repousse les cibles pour des dégâts minimes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Petite arbalète tirant trois flèches.
- **Motif demandé maintenant :** Trois projectiles parallèles représentent le tir rapide et répété. *Consigne exacte :* Three complete thick silver arrows fly parallel to the right, arranged one above another with transparent gaps.
- **Limite :** L’absence de munitions et les faibles dégâts ne sont pas montrés.
- **Fil :** #AD8B70 → #EBD6B5 (bois clair contre brun sombre) ; couverture #665342, contraste nominal 2.33 → 5.14.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 221 — instant_shot

- **Mécanique déclarée :** Tir Instantané : Permet de tirer à pleine puissance d'un simple clic à l'arc et accélère fortement l'armement de l'arbalète.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Arbalète armée traversée par un éclair.
- **Motif demandé maintenant :** Un arc et un éclair évoquent le tir instantané. *Consigne exacte :* One thick brown Minecraft bow stands upright on the left; one large yellow lightning bolt stands separately on the right.
- **Limite :** Le rechargement d’arbalète et la puissance complète ne sont pas montrés.
- **Fil :** #AD9879 → #FFE181 (éclair de vitesse contre brun d’arc) ; couverture #625846, contraste nominal 2.51 → 5.44.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 222 — transfer

- **Mécanique déclarée :** Transfert : Le joueur touché reçoit votre objet en main secondaire.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Projectile vers une main recevant un cube.
- **Motif demandé maintenant :** Un cube entre deux mains représente le transfert de l’objet. *Consigne exacte :* One large green item cube sits between two open gray hands, with the left hand pointing right and the right hand pointing left.
- **Limite :** Le tir et l’objet exact de la main secondaire ne sont pas dessinés.
- **Fil :** #70A9AD → #D4F1DC (vert d’objet clair contre bleu acier) ; couverture #4A6072, contraste nominal 2.48 → 5.43.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 223 — weak_force

- **Mécanique déclarée :** Force Affaiblie : Réduit les dégâts de base des flèches de 25 % par niveau, avec un multiplicateur minimal de 25 %.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche grise intacte et flèche rouge descendante.
- **Motif demandé maintenant :** Une flèche intacte et un indicateur rouge vers le bas représentent les dégâts réduits. *Consigne exacte :* One complete thick dull-gray arrow points right above one broad red downward arrow; the projectile remains intact.
- **Limite :** La réduction et son minimum ne sont pas chiffrés.
- **Fil :** #8B9EAD → #EAE0D9 (ivoire de projectile contre gris acier) ; couverture #5B6168, contraste nominal 2.26 → 4.82.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 224 — string_snap

- **Mécanique déclarée :** Corde Cassante : La corde peut casser et gravement abîmer l'arc.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Arc à corde rompue et extrémités séparées.
- **Motif demandé maintenant :** Une corde d’arc visiblement rompue représente String Snap. *Consigne exacte :* One broad brown Minecraft bow stands upright; its white bowstring is broken at the center with two visibly separated ends.
- **Limite :** La probabilité et les dégâts de durabilité ne sont pas indiqués.
- **Fil :** #AD9479 → #F4DEC0 (corde claire contre brun) ; couverture #68574A, contraste nominal 2.39 → 5.26.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 225 — retrieval

- **Mécanique déclarée :** Récupération : Les tirs ont 10 % de chance par niveau de rendre une flèche. Incompatible avec Infinité.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche et retour vert vers un carquois.
- **Motif demandé maintenant :** Une flèche et un retour vert montrent la récupération possible du projectile. *Consigne exacte :* One complete thick silver projectile arrow points right; below it one broad mint-green U-turn arrow curves back and points left.
- **Limite :** La probabilité de remboursement et l’incompatibilité avec Infinity restent implicites.
- **Fil :** #7EAD8F → #E9E5BF (ivoire de récupération contre vert sombre) ; couverture #4D6658, contraste nominal 2.46 → 4.89.
- **Aura précédemment demandée :** Piste verte coudée vers la gauche et deuxième trait.
- **Aura demandée maintenant :** Une trajectoire de retour verte évoque le projectile récupéré. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 226 — rain_nourishment

- **Mécanique déclarée :** Nourriture de Pluie : Sous la pluie, soigne 1 PV par niveau toutes les 3 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Croix verte sous nuage et gouttes de pluie.
- **Motif demandé maintenant :** Un cœur sous trois traits de pluie évoque le soin pendant la pluie. *Consigne exacte :* One large red heart fills the lower half; three separate blue rain strokes descend above it without touching.
- **Limite :** La fréquence du soin et les niveaux ne sont pas indiqués.
- **Fil :** #70ADA8 → #DBF4E8 (écume de pluie contre bleu-vert) ; couverture #45646A, contraste nominal 2.51 → 5.52.
- **Aura précédemment demandée :** Pluie bleu-vert et courant de soin bas.
- **Aura demandée maintenant :** Une pluie clairsemée nourrit une ride verte de soin. Niveaux actifs : 3,4,5.

## 227 — fast_eating

- **Mécanique déclarée :** Restauration Éclair : Accélère nettement la consommation des aliments et des boissons selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pilon avec deux traits de vitesse orange.
- **Motif demandé maintenant :** Un pilon et un éclair évoquent la consommation rapide. *Consigne exacte :* One large brown food drumstick with a white bone fills the left side; one broad yellow lightning bolt stands separately on the right.
- **Limite :** Les potions à boire et la vitesse exacte ne sont pas représentées.
- **Fil :** #F0C7B2 → #F0C7B2 (fil conservé) ; couverture #6B5140, contraste nominal 4.70 → 4.70.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 228 — pest_aversion

- **Mécanique déclarée :** Répulsion des Nuisibles : Repousse automatiquement les Phantoms, Abeilles, Vex, Poissons d'argent et Endermites qui s'approchent de vous.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Insecte repoussé par un bouclier et une flèche.
- **Motif demandé maintenant :** Un insecte et une flèche sortante évoquent le repoussement des nuisibles. *Consigne exacte :* One large blocky gray insect head with two square eyes sits on the left; one broad red arrow points away to the right.
- **Limite :** Les fantômes et les autres espèces concernées ne sont pas détaillés.
- **Fil :** #8BAD8F → #E9DEB4 (sable clair contre vert sombre) ; couverture #59665D, contraste nominal 2.43 → 4.47.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 229 — king

- **Mécanique déclarée :** Roi : Soigne régulièrement le porteur ainsi que tous les joueurs alliés proches selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Couronne dorée et croix pâle, sur la couverture violette corrigée.
- **Motif demandé maintenant :** Une couronne dorée et une croix verte représentent le soin royal ; la couverture violette corrigée remplace le kaki. *Consigne exacte :* One large golden Minecraft crown with three broad square points fills the upper half; one large green healing plus sign sits below it with a transparent gap.
- **Limite :** Les alliés proches et la périodicité du soin ne sont pas dessinés.
- **Fil :** #F4D05A → #F4D05A (fil conservé) ; couverture #542278, contraste nominal 7.47 → 7.47.
- **Aura précédemment demandée :** Bannière royale dorée, croix de soin et silhouette alliée : correctif plus récent.
- **Aura demandée maintenant :** Des rayons royaux dorés et deux croix vertes évoquent le soin des alliés sur fond violet royal. Niveaux actifs : 3,4,5.

## 230 — general

- **Mécanique déclarée :** Général : Confère Force et Célérité au porteur ainsi que Force et Vitesse aux alliés et troupes invoquées proches.
- **Contrôle du code :** Le handler inclut les autres joueurs proches sans vérifier leur appartenance à une équipe, ainsi que certaines créatures possédées ou invoquées ; le mot alliés de la description est plus restrictif.
- **Motif précédemment demandé :** Bannière bleue à chevron et petit symbole d’épées.
- **Motif demandé maintenant :** Une bannière et une flèche montante évoquent les bonus de commandement. *Consigne exacte :* One large golden command banner with a short brown pole fills the left side; one red blocky upward arrow stands separately on the right.
- **Limite :** Force, célérité et vitesse des alliés ne sont pas différenciées.
- **Fil :** #76ADA2 → #F9D583 (or de commandement contre bleu acier) ; couverture #4E5D70, contraste nominal 2.65 → 4.76.
- **Aura précédemment demandée :** Trois rangs de lumière bleue et or vers la droite.
- **Aura demandée maintenant :** Trois courants ordonnés vers l’avant évoquent le ralliement du général. Niveaux actifs : 2,3.

## 231 — priests_blessing

- **Mécanique déclarée :** Bénédiction du Prêtre : Chaque seconde, retire Poison, Wither, Faiblesse et Lenteur.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Croix dorée dans un bouclier et onde de purification.
- **Motif demandé maintenant :** Une croix verte et une goutte de poison barrée évoquent la purification des malus. *Consigne exacte :* One large bright-green healing plus sign fills the left side; one dark-purple poison droplet crossed by a broad pale slash fills the right side.
- **Limite :** Wither, faiblesse et lenteur ne sont pas représentés séparément.
- **Fil :** #87ADA9 → #E5F3D9 (ivoire vert de purification contre gris) ; couverture #5C6570, contraste nominal 2.42 → 5.11.
- **Aura précédemment demandée :** Large voile de lumière ivoire balayant les impuretés.
- **Aura demandée maintenant :** Des rayons clairs et un balayage vert emportent les impuretés des malus. Niveaux actifs : 1.

## 232 — breath_heal

- **Mécanique déclarée :** Souffle Curatif : Avec la réserve d’air pleine, soigne 2 PV toutes les 2 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bulle contenant une croix dorée.
- **Motif demandé maintenant :** Une bulle contenant une croix verte montre le soin lié à l’air. *Consigne exacte :* One large blue air bubble fills the canvas; one thick green healing plus sign sits clearly inside its center.
- **Limite :** La condition de réserve d’air pleine et le rythme restent implicites.
- **Fil :** #AFDEF0 → #AFDEF0 (fil conservé) ; couverture #426574, contraste nominal 4.34 → 4.34.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 233 — night_veil

- **Mécanique déclarée :** Voile Nocturne : En étant accroupi, renouvelle Vision Nocturne pendant 30 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Œil sous une lune et petit chevron d’accroupissement.
- **Motif demandé maintenant :** Un œil et une lune évoquent la vision nocturne. *Consigne exacte :* One large pale-cyan eye with a dark square pupil fills the lower half; one pale crescent moon sits separately above it.
- **Limite :** L’accroupissement et la durée ne sont pas dessinés.
- **Fil :** #7888AD → #D8E7F6 (lune claire contre indigo) ; couverture #38394F, contraste nominal 3.17 → 8.94.
- **Aura précédemment demandée :** Large voile indigo replié et trois étoiles.
- **Aura demandée maintenant :** Une volute nocturne indigo bordée de cyan et deux étoiles évoquent la vision de nuit. Niveaux actifs : 1.

## 234 — resistance_burst

- **Mécanique déclarée :** Explosion de Résistance : En étant frappé, donne 10 % de chance par niveau d’obtenir Résistance pendant 3 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier de fer avec éclat d’impact doré.
- **Motif demandé maintenant :** Un bouclier heurté évoque la résistance déclenchée en recevant un coup. *Consigne exacte :* One broad gray shield fills the left side; one large orange impact wedge touches its right edge.
- **Limite :** La probabilité et la durée restent implicites.
- **Fil :** #8BAD8B → #F2DBB8 (ivoire de défense contre gris) ; couverture #5C625E, contraste nominal 2.51 → 4.64.
- **Aura précédemment demandée :** Éclat d’impact et trois coins trapus.
- **Aura demandée maintenant :** Une brève éclaboussure de choc évoque la résistance déclenchée au coup. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 235 — sustained_resistance

- **Mécanique déclarée :** Résistance Prolongée : Les effets de Résistance sur vous durent plus longtemps.
- **Contrôle du code :** Lors du traitement du coup reçu, le handler impose à une Résistance existante un plancher de durée de 30 + 10 × niveau secondes ; ce n’est pas une addition uniforme à toute durée.
- **Motif précédemment demandé :** Bouclier et horloge entourée d’une flèche de durée.
- **Motif demandé maintenant :** Un bouclier et un sablier indiquent la prolongation de résistance. *Consigne exacte :* One broad gray shield fills the left side; one gold hourglass with two wide sand bulbs stands separately on the right.
- **Limite :** La durée supplémentaire n’est pas quantifiée.
- **Fil :** #74ADAD → #F5DFAD (sable de sablier contre bleu sombre) ; couverture #4C5B70, contraste nominal 2.74 → 5.28.
- **Aura précédemment demandée :** Long contrefort doré coudé en auvent.
- **Aura demandée maintenant :** Un arc durable et ouvert distingue la résistance prolongée de l’éclat bref. Niveaux actifs : 2,3.

## 236 — pain_devour

- **Mécanique déclarée :** Dévoreur de Douleur : Subir des dégâts restaure 2 points de faim par niveau, sans dépasser la barre maximale.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur fissuré chevauchant un pilon.
- **Motif demandé maintenant :** Un cœur blessé et un pilon évoquent la faim restaurée quand on subit des dégâts. *Consigne exacte :* One large red heart with a thick dark crack fills the left side; one brown food drumstick with a white bone fills the right side.
- **Limite :** Le sens de conversion et le nombre de points ne sont pas explicites.
- **Fil :** #F0C0B4 → #F0C0B4 (fil conservé) ; couverture #6C4942, contraste nominal 4.83 → 4.83.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 237 — stomach_pouch

- **Mécanique déclarée :** Poche Ventrale : Ajoute de l'Armure native et confère un bonus de nutrition et de saturation à chaque aliment consommé.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse argentée à côté d’un pilon.
- **Motif demandé maintenant :** Une cuirasse et un pilon résument armure et nutrition. *Consigne exacte :* One broad silver chestplate fills the left side; one brown food drumstick with a white bone fills the right side.
- **Limite :** La saturation supplémentaire et son déclenchement en mangeant restent implicites.
- **Fil :** #AD926B → #EDD5A8 (pain clair contre brun) ; couverture #67543F, contraste nominal 2.43 → 5.03.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 238 — big_stomach

- **Mécanique déclarée :** Gros Estomac : Confère 25 % de chance d'absorber plus de la moitié d'un coup reçu et de repousser violemment l'assaillant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse bombée avec petit choc sortant.
- **Motif demandé maintenant :** Une cuirasse et un choc sortant évoquent l’absorption suivie du recul. *Consigne exacte :* One broad gray Minecraft chestplate faces forward on the left; one large orange outward impact wedge projects to the right from its center.
- **Limite :** La probabilité et la fraction absorbée ne sont pas chiffrées.
- **Fil :** #99AD8B → #EBD8BC (ivoire de cuirasse contre gris) ; couverture #5D615B, contraste nominal 2.62 → 4.53.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 239 — sprint_impact

- **Mécanique déclarée :** Impact Sprinté : Frapper en plein sprint inflige +25 % de dégâts supplémentaires par niveau et projette fortement l'ennemi.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte frappant un choc orange, avec deux traits de vitesse.
- **Motif demandé maintenant :** Une botte frappant un choc orange évoque l’attaque en sprint. *Consigne exacte :* One thick gray Minecraft boot faces right into one broad orange impact wedge; its square toe, cuff and dark sole stay visible.
- **Limite :** Le bonus exact et le recul de la cible restent implicites.
- **Fil :** #AD8776 → #F7D1A5 (cuivre clair de choc contre brun) ; couverture #665247, contraste nominal 2.27 → 5.11.
- **Aura précédemment demandée :** Longue nappe de vitesse bleue et coin de choc cuivré.
- **Aura demandée maintenant :** Une longue vitesse bleue se termine par un choc orange pour l’attaque en sprint. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 240 — block

- **Mécanique déclarée :** Blocage : Confère 12 % + 10 % de chance par niveau (jusqu'à 45 %) d'annuler complètement une attaque reçue.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier à bord relevé et petite marque de déviation.
- **Motif demandé maintenant :** Un bouclier face à une attaque représente le blocage. *Consigne exacte :* One broad silver shield fills the left half; one short red attack arrow points left into its right edge.
- **Limite :** La probabilité et le blocage complet ne sont pas chiffrés.
- **Fil :** #85ABAD → #E8E2D2 (acier clair contre bleu-gris) ; couverture #55636A, contraste nominal 2.49 → 4.81.
- **Aura précédemment demandée :** Plan acier, contact doré et trait dévié.
- **Aura demandée maintenant :** Un trait d’attaque est dévié en un seul contact lumineux. Niveaux actifs : 3,4,5.
