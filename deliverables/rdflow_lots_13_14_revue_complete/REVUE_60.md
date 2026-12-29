# Revue complète — lots 13 et 14

Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.

Les 60 enchantements ont chacun leur générateur de motif propre dans la source. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.

## 361 — windrunner

- **Mécanique déclarée :** Coureur des Vents : En sprint à ciel ouvert, confère Vitesse selon le niveau (+1 palier supplémentaire au-dessus de Y=100).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sous un ciel et un nuage, trois traits de vent et une petite flèche de hauteur.
- **Motif demandé maintenant :** Une botte et deux traînées de vent montrent le sprint à ciel ouvert. *Consigne exacte :* One thick brown Minecraft boot faces right. Two broad pale blue wind streaks curve behind its heel.
- **Limite :** La condition de ciel dégagé et le bonus au-dessus de Y=100 ne sont pas dessinés.
- **Fil :** #C9F1F8 → #FFF8EC (ivoire de nuage sur bleu de vent) ; couverture #165B91, contraste nominal 5.93 → 6.77.
- **Aura précédemment demandée :** Ruban de vent, nuage et flèche de hauteur.
- **Aura demandée maintenant :** Deux longs souffles filent puis se soulèvent vers une petite volute nuageuse. Niveaux actifs : 2,3.

## 362 — mental_clarity

- **Mécanique déclarée :** Clarté Mentale : Réduit chaque seconde de 1 seconde par niveau la durée de Nausée, Cécité et Ténèbres.
- **Contrôle du code :** Le handler réduit toutes les 20 ticks les durées de Nausée, Cécité et Ténèbres ; le cerveau avec ses rayons est dans le motif, et ce workflow ne comporte pas d’aura active.
- **Motif précédemment demandé :** Œil bleu encadré, fragments de brume et flèche sortante ; aucun cerveau.
- **Motif demandé maintenant :** Un cerveau rose reconnaissable est entouré de quatre rayons clairs directement dans le motif pixel art. *Consigne exacte :* One large unmistakable pink blocky human brain fills the center, with a thick dark outline, a central vertical cleft and two broad dark stepped folds. Four separate short golden-white light rays radiate outward around the BRAIN ITSELF, at upper left, upper right, lower left and lower right. The rays are part of this icon, not an external book aura.
- **Limite :** Les trois effets réduits et la durée gagnée ne sont pas explicités ; aucune aura active n’est ajoutée.
- **Fil :** #D6F2F5 → #FFF5F4 (rose pâle du cerveau sur bleu de clarté) ; couverture #245F8C, contraste nominal 5.78 → 6.35.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 363 — foresight

- **Mécanique déclarée :** Prévision : Après 10 secondes sans subir de dégâts, réduit le prochain coup reçu de 20 % par niveau.
- **Contrôle du code :** Le handler vérifie 200 ticks depuis le dernier coup et applique une réduction selon le niveau ; le motif montre la prévision et le temps, pas un bouclier ni un blocage total.
- **Motif précédemment demandé :** Bouclier face à une flèche rouge avec petite horloge.
- **Motif demandé maintenant :** Un œil tourné vers l’avenir accompagné d’une petite horloge représente la prévision après attente, sans bouclier. *Consigne exacte :* One large open pale eye with a dark blue pupil faces forward at center. One small but clearly readable gold clock face sits above its upper right corner, separate from the eye; use two thick clock hands. No shield, cross or liquid.
- **Limite :** La réduction du prochain coup et les dix secondes ne sont pas représentées littéralement.
- **Fil :** #F0D67B → #F0D67B (fil conservé) ; couverture #593B87, contraste nominal 6.09 → 6.09.
- **Aura précédemment demandée :** Quart d’horloge, rebord de bouclier et trait rouge.
- **Aura demandée maintenant :** Un quart de cadran ouvert et une fine ligne de regard évoquent l’anticipation après attente, sans bouclier ni coulure. Niveaux actifs : 2,3.

## 364 — miners_eye

- **Mécanique déclarée :** Œil du Mineur : Rend la roche semi-transparente autour de vous (jusqu'à 30 blocs) pour révéler minerais et liquides.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Œil regardant à travers la roche, avec minerai et eau.
- **Motif demandé maintenant :** Un œil regarde du minerai visible à travers une ouverture dans la roche. *Consigne exacte :* One large pale eye with a turquoise pupil faces one square gray stone block on the right; a broad green ore patch is visible through a square opening in the stone.
- **Limite :** Les liquides et la portée ne sont pas représentés ; une ouverture dessinée ne prouve pas la transparence en jeu.
- **Fil :** #90F0C5 → #F1E8C9 (pierre claire sur vert minerai) ; couverture #176342, contraste nominal 5.33 → 5.91.
- **Aura précédemment demandée :** Coupe de roche avec fenêtres de minerai et d’eau et rayon de vision.
- **Aura demandée maintenant :** Un balayage traverse deux reflets distincts de minerai et de liquide. Niveaux actifs : 3,4,5.

## 365 — concentration

- **Mécanique déclarée :** Concentration : Rester immobile charge la précision et jusqu’à 60 % de dégâts de projectile supplémentaires.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche au centre d’une cible et petit sablier.
- **Motif demandé maintenant :** Une flèche épaisse touche le centre de la cible pour la précision concentrée. *Consigne exacte :* One thick complete gray arrow points right into the red center of one large square target; its brown shaft and white feathers remain clearly visible.
- **Limite :** L’immobilité, le temps de charge et le bonus de dégâts ne sont pas dessinés.
- **Fil :** #F4DA78 → #F4DA78 (fil conservé) ; couverture #304783, contraste nominal 6.43 → 6.43.
- **Aura précédemment demandée :** Trois blocs de charge et ligne vers une cible.
- **Aura demandée maintenant :** Trois impulsions de concentration se resserrent vers une ligne de tir fine. Niveaux actifs : 2,3.

## 366 — curse_of_whispers

- **Mécanique déclarée :** Malédiction des Murmures : Toutes les 10 à 150 secondes, joue simultanément 1 à 3 faux bruits de monstres hostiles proches.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Tête de monstre, oreille et trois ondes sonores.
- **Motif demandé maintenant :** Une tête de monstre, une oreille et une onde indiquent les faux murmures. *Consigne exacte :* One blocky dark monster face with two pale eyes stands on the left; one broad pale pixel-art ear stands separately on the right, with one short jagged sound line between them.
- **Limite :** La fausseté des sons, leur nombre aléatoire et leur intervalle ne sont pas visibles.
- **Fil :** #DDAEDC → #F1E0CA (ivoire d’oreille sur violet de murmure) ; couverture #482753, contraste nominal 6.60 → 9.61.
- **Aura précédemment demandée :** Ondes issues de bouches de monstre et coin d’oreille.
- **Aura demandée maintenant :** Trois murmures irréguliers proviennent de directions distinctes. Niveaux actifs : 1.

## 367 — adaptive_shell

- **Mécanique déclarée :** Carapace Adaptative : Réduit progressivement les dégâts lorsque le même type de source vous frappe plusieurs fois.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier recevant trois flèches aux impacts décroissants.
- **Motif demandé maintenant :** Une cuirasse recouverte de grandes écailles évoque la carapace qui s’adapte. *Consigne exacte :* One broad gray Minecraft chestplate has three large overlapping silver shell scales across its center, each clearly outlined.
- **Limite :** La répétition d’une même source et la progression de réduction ne se lisent pas dans cette image fixe.
- **Fil :** #C8DFD7 → #F1E2C4 (ivoire de carapace sur vert-gris) ; couverture #425C54, contraste nominal 5.19 → 5.68.
- **Aura précédemment demandée :** Trois impacts rouges sur une carapace segmentée.
- **Aura demandée maintenant :** Trois impacts semblables diminuent devant un arc adaptatif ouvert. Niveaux actifs : 2,3.

## 368 — second_wind

- **Mécanique déclarée :** Second Souffle : Sous 25 % PV : purge Poison/Wither et octroie 4+2/niv. Absorption + Résistance II (45 s).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur vide dans un bouclier, croix et goutte de poison.
- **Motif demandé maintenant :** Un cœur presque vide et une croix dorée figurent le secours d’urgence. *Consigne exacte :* One large red Minecraft heart has only its lower quarter filled; one broad bright gold cross stands separately to its right.
- **Limite :** La purge, Résistance et les valeurs d’Absorption ne sont pas détaillées.
- **Fil :** #F8DC7F → #F8DC7F (fil conservé) ; couverture #145C3B, contraste nominal 5.92 → 5.92.
- **Aura précédemment demandée :** Pulsation, croix verte et coin de bouclier doré.
- **Aura demandée maintenant :** Une volute verte de purification précède deux rayons dorés de secours. Niveaux actifs : 1.

## 369 — bastion_heart

- **Mécanique déclarée :** Cœur de Bastion : Près d’un mur, réduit les dégâts subis de 8 % par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur près d’un mur avec petit bouclier.
- **Motif demandé maintenant :** Un cœur placé près d’un mur montre la protection du Cœur de Bastion. *Consigne exacte :* One large red Minecraft heart stands immediately left of one broad vertical gray stone wall, with a small clear gap between them.
- **Limite :** La portée de proximité et le pourcentage de réduction ne sont pas chiffrés.
- **Fil :** #EFA9A7 → #F3E3C8 (pierre claire sur gris de bastion) ; couverture #4E4A50, contraste nominal 4.51 → 6.87.
- **Aura précédemment demandée :** Trois blocs de mur, bouclier et cœur.
- **Aura demandée maintenant :** Une pulsation rouge longe une traînée de poussière de mur. Niveaux actifs : 2,3.

## 370 — kinetic_conversion

- **Mécanique déclarée :** Conversion Cinétique : Subir un coup confère de l'Absorption et un bonus de vitesse de déplacement pendant 2 secondes selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Impact entrant sur cœur doré et flèche de vitesse sortante.
- **Motif demandé maintenant :** Un impact sur un cœur doré produit un trait de vitesse cyan. *Consigne exacte :* One large golden Minecraft absorption heart stands at center; one thick red impact wedge touches its left edge and one pale cyan speed streak exits from its right edge.
- **Limite :** La durée et la quantité exacte d’Absorption ne sont pas visibles.
- **Fil :** #F7D677 → #E5F1E9 (cyan pâle de vitesse sur cuivre) ; couverture #8A461F, contraste nominal 4.99 → 6.08.
- **Aura précédemment demandée :** Impact rouge, plaque dorée et ruban cyan.
- **Aura demandée maintenant :** Un choc rouge se convertit en étincelle dorée puis en vitesse cyan. Niveaux actifs : 2,3.

## 371 — vital_reserve

- **Mécanique déclarée :** Réserve Vitale : Convertit les soins excédant la vie maximale en Absorption, jusqu’à 4 PV par niveau.
- **Contrôle du code :** La conversion des soins excédentaires vers l’Absorption ne peut pas être déduite du seul dessin des deux cœurs.
- **Motif précédemment demandé :** Cœur rouge plein, flèche et cœur doré.
- **Motif demandé maintenant :** Un cœur rouge plein dirige les soins excédentaires vers un cœur doré. *Consigne exacte :* One full red Minecraft heart stands on the left and one full gold Minecraft heart stands on the right; a short thick white arrow points from the red heart to the gold one.
- **Limite :** Le plafond d’Absorption et la condition exacte de vie maximale restent implicites.
- **Fil :** #F8D47B → #F8D47B (fil conservé) ; couverture #8B2747, contraste nominal 5.93 → 5.93.
- **Aura précédemment demandée :** Courant rouge liquide d’un cœur vers un réservoir et gouttes.
- **Aura demandée maintenant :** Une pulsation de soin se transforme en trois reflets dorés d’Absorption. Niveaux actifs : 2,3.

## 372 — curse_of_the_glass_boned_champion

- **Mécanique déclarée :** Malédiction du Champion aux Os de Verre : Vous infligez +50 %/niv. de dégâts, mais vous subissez +100 %/niv. de dégâts.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée, os de verre fendu et deux flèches rouges.
- **Motif demandé maintenant :** Une épée et un os de verre fissuré opposent puissance offensive et fragilité. *Consigne exacte :* One thick silver Minecraft sword stands on the left; one large pale blue glass-like bone with a wide dark fracture stands separately on the right.
- **Limite :** Les deux hausses de dégâts ne sont pas chiffrées et leur direction reste à déduire.
- **Fil :** #F3B0AE → #DBF0F4 (verre clair sur prune sombre) ; couverture #542D58, contraste nominal 6.14 → 9.39.
- **Aura précédemment demandée :** Frappe, os de verre fendu et éclats.
- **Aura demandée maintenant :** Trois éclats de verre divergent sous une traînée offensive rouge. Niveaux actifs : 2,3.

## 373 — phantom_step

- **Mécanique déclarée :** Pas Fantôme : Après 4 s hors combat, s'accroupir confère Invisibilité et sème les monstres proches.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Silhouette accroupie qui s’efface, tête de monstre et flèche.
- **Motif demandé maintenant :** Une silhouette accroupie qui s’efface représente l’invisibilité du pas fantôme. *Consigne exacte :* One large crouching dark-blue blocky player silhouette has its right half replaced by three pale transparent-looking square gaps.
- **Limite :** Les quatre secondes hors combat et la perte d’attention des monstres ne sont pas montrées.
- **Fil :** #C8D0FF → #EAF0E2 (blanc spectral sur violet) ; couverture #403271, contraste nominal 7.28 → 9.44.
- **Aura précédemment demandée :** Empreintes se dissipant et ligne d’attention déviée.
- **Aura demandée maintenant :** Une traînée fantomatique se dissipe tandis qu’une ligne d’attention s’écarte. Niveaux actifs : 1,2.

## 374 — pivot

- **Mécanique déclarée :** Pivot : Changer brusquement de direction au sol déclenche une brève accélération de déplacement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte et grande flèche de demi-tour.
- **Motif demandé maintenant :** Une botte et une grande flèche de demi-tour montrent le changement brusque de direction. *Consigne exacte :* One thick brown Minecraft boot faces right; one broad white square-stepped U-turn arrow above it bends back LEFT.
- **Limite :** L’accélération courte et la condition au sol ne sont pas chiffrées.
- **Fil :** #D1ECF0 → #F8E6C5 (ivoire d’élan sur bleu de pivot) ; couverture #275A78, contraste nominal 6.02 → 6.07.
- **Aura précédemment demandée :** Ligne de demi-tour et encoche de vitesse.
- **Aura demandée maintenant :** Une trajectoire ouverte effectue un virage serré puis repart en sens inverse. Niveaux actifs : 2,3.

## 375 — anchoring

- **Mécanique déclarée :** Ancrage : S’accroupir réduit la vitesse horizontale mais augmente la résistance au recul.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur pierre, flèche descendante et flèches de poussée.
- **Motif demandé maintenant :** Une botte bien ancrée résiste à une poussée latérale. *Consigne exacte :* One thick brown Minecraft boot stands flat on a broad gray stone block; one short red push arrow from the right stops just before the boot.
- **Limite :** L’accroupissement et la réduction de vitesse horizontale ne sont pas représentés.
- **Fil :** #CFDDE0 → #CFDDE0 (fil conservé) ; couverture #3D4F55, contraste nominal 6.16 → 6.16.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 376 — combat_roll

- **Mécanique déclarée :** Roulade de Combat : Tomber en avançant déclenche une roulade à la réception qui réduit fortement la chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, personne, sol et flèche courbe de roulade.
- **Motif demandé maintenant :** Une personne en boule au contact du sol représente la roulade à la réception. *Consigne exacte :* One blocky blue player silhouette curls forward into a tight roll immediately above a broad gray ground slab.
- **Limite :** La condition de chute en avançant et la réduction exacte des dégâts restent implicites.
- **Fil :** #C3EFF1 → #FFF8EC (ivoire de sol sur bleu de roulade) ; couverture #23526A, contraste nominal 6.81 → 8.00.
- **Aura précédemment demandée :** Trajectoire descendante, sol, courbe de roulade et éclats.
- **Aura demandée maintenant :** Une trajectoire descendante touche le sol puis forme une courte roulade ouverte. Niveaux actifs : 2,3.

## 377 — hunters_pace

- **Mécanique déclarée :** Foulée du Chasseur : Augmente votre vitesse de déplacement lorsque vous avancez vers une créature ayant moins de 50 % de ses PV.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte vers tête de monstre, barre de vie et flèche de vitesse.
- **Motif demandé maintenant :** Une botte se dirige vers un monstre dont la barre de vie est presque vide. *Consigne exacte :* One thick brown Minecraft boot faces right toward a separate dark square monster face. A short red health bar above the face is mostly dark with only its left quarter bright.
- **Limite :** Le bonus de vitesse et le seuil de 50 % ne sont pas chiffrés.
- **Fil :** #F0C78B → #E5EFD1 (vert clair de poursuite sur olive) ; couverture #514B20, contraste nominal 5.57 → 7.40.
- **Aura précédemment demandée :** Traits de poursuite et barre de vie presque vide.
- **Aura demandée maintenant :** Trois traits de poursuite convergent vers une faible pulsation rouge. Niveaux actifs : 2,3.

## 378 — carriers_stride

- **Mécanique déclarée :** Foulée du Porteur : Augmente votre vitesse de déplacement lorsque vous utilisez un objet (bouclier levé, arc bandé ou repas).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sous un bouclier et deux traits de vitesse.
- **Motif demandé maintenant :** Une botte en mouvement et un bouclier évoquent la marche pendant l’utilisation d’un objet. *Consigne exacte :* One thick brown Minecraft boot faces right directly beneath one broad silver shield; two short white speed lines trail behind the boot.
- **Limite :** L’arc et les repas sont des exemples non dessinés ; tenir le bouclier levé reste implicite.
- **Fil :** #D3E8C5 → #F4E5CB (ivoire de bouclier sur bleu-vert) ; couverture #355F63, contraste nominal 5.43 → 5.70.
- **Aura précédemment demandée :** Traces de mouvement, coin de bouclier et miette.
- **Aura demandée maintenant :** Deux courants de marche accompagnent un court arc protecteur. Niveaux actifs : 2,3.

## 379 — curse_of_brittle_knees

- **Mécanique déclarée :** Malédiction des Genoux Fragiles : Chaque saut use les jambières et applique brièvement Lenteur selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Jambières fissurées, flèches de saut et de lenteur.
- **Motif demandé maintenant :** Des jambières fissurées au genou et une flèche de saut figurent les genoux fragiles. *Consigne exacte :* One large pair of gray Minecraft leggings has one thick red crack across its right knee; a broad white upward arrow stands separately at the right.
- **Limite :** La perte de durabilité et la lenteur temporaire ne sont pas chiffrées.
- **Fil :** #E8B7B4 → #E7EEF1 (acier clair sur rouge de fracture) ; couverture #64343F, contraste nominal 5.64 → 8.50.
- **Aura précédemment demandée :** Saut, fissure de genou, fragments et flèche descendante.
- **Aura demandée maintenant :** Un saut s’interrompt sur une fissure rouge et deux éclats de jambières. Niveaux actifs : 2,3.

## 380 — spring_coil_soles

- **Mécanique déclarée :** Semelles à Ressort : Maintenez Accroupi au sol (0,4 s) puis sautez pour bondir haut ; réduit la chute de 25 %/niv.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur ressort, sol et flèche ascendante.
- **Motif demandé maintenant :** Une botte sur un ressort et une flèche ascendante représentent le bond chargé. *Consigne exacte :* One thick brown Minecraft boot presses down on one large silver zigzag spring, with a broad cyan arrow pointing upward to its right.
- **Limite :** La durée d’accroupissement et la réduction des chutes ne sont pas dessinées.
- **Fil :** #D0EAF6 → #F9E7CA (argent chaud de ressort sur bleu) ; couverture #315378, contraste nominal 6.36 → 6.56.
- **Aura précédemment demandée :** Ressort, flèche de saut et marque d’atterrissage.
- **Aura demandée maintenant :** Un zigzag comprimé libère une poussée verticale cyan. Niveaux actifs : 2,3.

## 381 — tidal_step

- **Mécanique déclarée :** Marche des Marées : Augmente votre vitesse de marche dans l'eau peu profonde tant que vos pieds touchent le fond.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur fond solide dans l’eau et flèche de vitesse.
- **Motif demandé maintenant :** Une botte touche le fond dans une faible couche d’eau pour la marche des marées. *Consigne exacte :* One thick brown Minecraft boot stands on one broad brown ground strip; a shallow blue water band surrounds only the bottom half of the boot.
- **Limite :** La vitesse augmentée et le seuil de profondeur exact ne sont pas chiffrés.
- **Fil :** #A8EDFA → #FAEBC9 (sable pâle sur bleu de marée) ; couverture #0B668F, contraste nominal 4.88 → 5.37.
- **Aura précédemment demandée :** Couche d’eau sur corniche avec empreinte.
- **Aura demandée maintenant :** Deux rides d’eau peu profonde glissent sur des éclats de fond sableux. Niveaux actifs : 2,3.

## 382 — frost_trail

- **Mécanique déclarée :** Trace de Givre : Transforme temporairement l’eau sous vos pas en Glace Givrée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte entre eau et glace avec flèche de conversion.
- **Motif demandé maintenant :** Une botte passe de l’eau à une grande dalle de glace givrée. *Consigne exacte :* One thick brown Minecraft boot stands on one broad pale cyan ice tile with a single dark stepped crack; a small dark-blue water tile touches its left side.
- **Limite :** Le caractère temporaire de la glace n’est pas visible.
- **Fil :** #E1FBFF → #FFF8EC (ivoire de glace sur bleu givré) ; couverture #207CA6, contraste nominal 4.33 → 4.42.
- **Aura précédemment demandée :** Carrés d’eau devenant dalles de givre et flocon.
- **Aura demandée maintenant :** Une ride d’eau devient trois facettes de givre et une étincelle de neige. Niveaux actifs : 1,2.

## 383 — ember_step

- **Mécanique déclarée :** Pas de Braise : En sprintant, laisse une courte piste de feu temporaire.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, deux flammes au sol et traits de vitesse.
- **Motif demandé maintenant :** Une botte avance en laissant deux flammes derrière elle. *Consigne exacte :* One thick brown Minecraft boot faces right; two separate orange ground flames trail behind it on the left.
- **Limite :** Le sprint requis et la durée des flammes ne sont pas chiffrés.
- **Fil :** #FFD199 → #F5EBD1 (lumière de flamme sur orange sombre) ; couverture #A33C10, contraste nominal 4.62 → 5.51.
- **Aura précédemment demandée :** Trois flammes au sol et trait de course.
- **Aura demandée maintenant :** Trois braises au sol suivent une direction, avec deux escarbilles montantes. Niveaux actifs : 1,2.

## 384 — surefooted

- **Mécanique déclarée :** Accroche : Ajoute résistance au recul et réduit progressivement la hauteur de chute accumulée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur pierre, flèches de poussée et de chute.
- **Motif demandé maintenant :** Une botte stable sur pierre résiste à une poussée latérale. *Consigne exacte :* One thick brown Minecraft boot stands on a broad gray stone block; one red horizontal arrow points inward from the right and stops before the boot.
- **Limite :** La baisse progressive de hauteur de chute n’est pas représentée.
- **Fil :** #E5E4C9 → #E5E4C9 (fil conservé) ; couverture #555846, contraste nominal 5.67 → 5.67.
- **Aura précédemment demandée :** Sol en pierre et marques de poussée et de réception.
- **Aura demandée maintenant :** Deux poussées s’arrêtent devant un ancrage bas ouvert. Niveaux actifs : 2,3.

## 385 — dimensional_step

- **Mécanique déclarée :** Marche Dimensionnelle : Dans l’Overworld ajoute de la vitesse, dans le Nether confère Résistance au Feu et dans l’End ralentit la chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte au-dessus de trois blocs dimensionnels avec marques d’effet.
- **Motif demandé maintenant :** Une botte sur trois blocs identifiables représente les trois dimensions. *Consigne exacte :* One thick brown Minecraft boot faces right above three broad adjacent square blocks: green grass, dark red netherrack, and pale yellow End stone.
- **Limite :** Les effets propres à chaque dimension ne sont pas écrits dans l’icône.
- **Fil :** #E8D998 → #DDF2E4 (vert pâle interdimensionnel sur violet) ; couverture #463D82, contraste nominal 6.58 → 7.95.
- **Aura précédemment demandée :** Trois fragments dimensionnels et leurs marques.
- **Aura demandée maintenant :** Trois souffles distincts évoquent vitesse de surface, chaleur du Nether et chute lente de l’End. Niveaux actifs : 2,3.

## 386 — curse_of_quicksand

- **Mécanique déclarée :** Malédiction des Sables Mouvants : Ralentit fortement sur sable, sable rouge, gravier, terre et boue.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte enfoncée dans le sable, flèche et barre de vitesse brisée.
- **Motif demandé maintenant :** Une botte enfoncée dans le sable représente le ralentissement. *Consigne exacte :* One thick brown Minecraft boot sinks halfway into one broad tan sand block; a dark surface line crosses the boot at mid-sole.
- **Limite :** Les autres sols concernés et l’intensité exacte ne sont pas montrés.
- **Fil :** #F4D49A → #F2EBCD (sable clair sur brun) ; couverture #865D2E, contraste nominal 4.07 → 4.85.
- **Aura précédemment demandée :** Sol sableux creusé par une empreinte, trois fragments de vitesse décroissants.
- **Aura demandée maintenant :** Un souffle de sable et trois grains s’enfoncent pour le ralentissement. Niveaux actifs : 2,3.

## 387 — echo_strike

- **Mécanique déclarée :** Écho de Frappe : Répète après 0,5 seconde 25 % à 45 % des dégâts du coup selon le niveau.
- **Contrôle du code :** Le handler programme le second coup après 10 ticks avec 15 % + 10 % par niveau ; le délai et les coefficients sont omis de l’icône.
- **Motif précédemment demandé :** Épée, deux impacts et petite horloge.
- **Motif demandé maintenant :** Une épée et deux impacts successifs évoquent la répétition de la frappe. *Consigne exacte :* One thick silver Minecraft sword points toward a large orange impact on its right; a smaller separate pale-orange duplicate impact follows further right.
- **Limite :** Le délai de 0,5 seconde et le pourcentage du second coup ne sont pas chiffrés.
- **Fil :** #F5CA8E → #E6F2E8 (argent pâle d’écho sur violet) ; couverture #683F7B, contraste nominal 5.31 → 7.05.
- **Aura précédemment demandée :** Deux impacts décalés et petite marque d’attente.
- **Aura demandée maintenant :** Un premier trait d’impact est suivi par son écho plus discret. Niveaux actifs : 2,3.

## 388 — interrupting_strike

- **Mécanique déclarée :** Frappe Interruptive : Interrompt immédiatement l’objet utilisé par la cible frappée.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée, main tenant un objet et barre d’arrêt.
- **Motif demandé maintenant :** Une épée et une potion barrée évoquent l’interruption de l’objet utilisé. *Consigne exacte :* One thick silver Minecraft sword points toward one brown potion bottle on the right; a broad red diagonal stop bar crosses the bottle.
- **Limite :** La cible et les autres objets interrompus ne sont pas dessinés.
- **Fil :** #EED3BD → #E3F0EC (acier clair sur rouge d’interruption) ; couverture #8B3329, contraste nominal 5.64 → 6.89.
- **Aura précédemment demandée :** Trait d’épée arrêté par une barre.
- **Aura demandée maintenant :** Une entaille argentée est interrompue par une barre rouge. Niveaux actifs : 2,3.

## 389 — guard_breaker

- **Mécanique déclarée :** Brise-Garde : Frapper un joueur bloquant désactive son bouclier plus longtemps selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée frappant un bouclier fissuré et petit impact.
- **Motif demandé maintenant :** Une épée frappe un bouclier fissuré pour la garde brisée. *Consigne exacte :* One thick silver Minecraft sword strikes one broad gray shield on the right; a thick dark red crack splits the shield vertically.
- **Limite :** La désactivation temporaire et sa durée ne sont pas représentées littéralement.
- **Fil :** #F3C0A0 → #E6F1E8 (acier de bouclier sur rouge) ; couverture #7D2526, contraste nominal 5.94 → 8.37.
- **Aura précédemment demandée :** Bouclier fendu et éclats d’impact.
- **Aura demandée maintenant :** Une faille rouge projette trois éclats de garde autour d’un impact. Niveaux actifs : 2,3.

## 390 — stealth_ambush

- **Mécanique déclarée :** Embuscade Furtive : Frapper de dos, accroupi, invisible ou par surprise inflige +28 %/niv. de dégâts bonus.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée derrière un ennemi et petite silhouette accroupie.
- **Motif demandé maintenant :** Une épée arrive dans le dos d’une silhouette pour l’embuscade. *Consigne exacte :* One dark blocky enemy silhouette faces right; one thick silver sword approaches the enemy from behind on the left, with a clear gap before contact.
- **Limite :** L’accroupissement, l’invisibilité et les autres conditions possibles ne sont pas détaillés.
- **Fil :** #C8B6F2 → #E8E9DC (lumière pâle sur violet furtif) ; couverture #38275B, contraste nominal 7.10 → 10.64.
- **Aura précédemment demandée :** Trajectoire furtive et frappe venant de derrière.
- **Aura demandée maintenant :** Une volute de discrétion précède une frappe venant de l’arrière. Niveaux actifs : 2,3.

## 391 — retaliation

- **Mécanique déclarée :** Vengeance : Dans les 5 s après un coup subi, votre riposte contre cet agresseur inflige +20 % dégâts par niveau.
- **Contrôle du code :** Le handler mémorise l’agresseur pendant 100 ticks et ne donne le bonus qu’une fois contre cet agresseur.
- **Motif précédemment demandé :** Épée contre la tête de l’agresseur, flèche de retour et impact entrant.
- **Motif demandé maintenant :** Une épée et une flèche de retour représentent la riposte après avoir été touché. *Consigne exacte :* One thick silver Minecraft sword stands on the left; one broad orange U-turn arrow curves back toward the sword from the right.
- **Limite :** La durée de la fenêtre et le bonus exact ne sont pas indiqués.
- **Fil :** #FFBE84 → #E6F2E9 (acier de riposte sur rouge) ; couverture #8A261D, contraste nominal 5.45 → 7.68.
- **Aura précédemment demandée :** Flèche de coup, retour de riposte et marque rouge.
- **Aura demandée maintenant :** Une attaque entrante se retourne en trait de riposte autour d’une étincelle. Niveaux actifs : 1,2,3.

## 392 — marked_prey

- **Mécanique déclarée :** Proie Marquée : Pose jusqu'à 5 marques (5 s) : chaque marque ajoute +6 %/niv. de dégâts sur la cible.
- **Contrôle du code :** Le handler cumule au plus cinq marques par attaquant et cible pendant 100 ticks ; le motif réduit les marques à un seul signe lisible.
- **Motif précédemment demandé :** Tête de monstre, cinq marques et épée.
- **Motif demandé maintenant :** Une tête de monstre porte une marque rouge de proie. *Consigne exacte :* One dark square monster face has a thick red square target mark centered on its forehead.
- **Limite :** La condition d’application et les valeurs du bonus restent implicites.
- **Fil :** #F5A7AA → #F3E5C9 (ivoire de marque sur rouge sombre) ; couverture #781C37, contraste nominal 5.44 → 8.35.
- **Aura précédemment demandée :** Cinq marques écarlates et coup argenté.
- **Aura demandée maintenant :** Cinq petites marques rouges s’accumulent le long d’une frappe. Niveaux actifs : 1,2,3.

## 393 — seismic_strike

- **Mécanique déclarée :** Frappe Sismique : Une attaque chargée au sol libère une onde sismique infligeant des dégâts de zone aux ennemis proches.
- **Contrôle du code :** Le handler exige une attaque de mêlée chargée au sol et affecte les monstres voisins ; le symbole ne montre ni charge ni rayon.
- **Motif précédemment demandé :** Épée dans un sol fendu et deux rebords d’onde sismique.
- **Motif demandé maintenant :** Une épée et un sol fracturé représentent la frappe sismique. *Consigne exacte :* One thick silver Minecraft sword points down toward one broad gray ground slab split by a thick dark zigzag crack.
- **Limite :** La forme de zone, le déclenchement et les dégâts exacts ne sont pas dessinés.
- **Fil :** #F2CC88 → #E2EED9 (pierre claire sur brun sismique) ; couverture #79502E, contraste nominal 4.59 → 5.82.
- **Aura précédemment demandée :** Fissure, dalles soulevées et trace d’épée.
- **Aura demandée maintenant :** Une fracture basse diffuse deux ondes de choc irrégulières et de la poussière. Niveaux actifs : 1,2,3.

## 394 — curse_of_mercy

- **Mécanique déclarée :** Malédiction de Miséricorde : L’arme ne peut jamais porter le coup fatal et laisse la cible à au moins 1 PV.
- **Contrôle du code :** Le handler plafonne les dégâts à la vie de la cible moins 1 ; d’autres effets du jeu restent à vérifier en situation.
- **Motif précédemment demandé :** Épée arrêtée par une barre devant un cœur presque vide.
- **Motif demandé maintenant :** Une épée s’arrête devant un cœur n’ayant plus qu’un point lumineux. *Consigne exacte :* One thick silver Minecraft sword stops before one large dark-red Minecraft heart with only one bright red square remaining; leave a clear gap.
- **Limite :** La règle du dernier point de vie et l’absence de coup fatal restent symboliques.
- **Fil :** #F2A7B3 → #F1E9D5 (ivoire de lame sur prune) ; couverture #562744, contraste nominal 6.19 → 9.81.
- **Aura précédemment demandée :** Barre d’arrêt, frappe rouge et fragment de vie.
- **Aura demandée maintenant :** Une frappe s’arrête avant une unique étincelle de vie. Niveaux actifs : 1.

## 395 — selective_excavation

- **Mécanique déclarée :** Excavation Sélective : Mine une petite zone de blocs strictement identiques au bloc initial, avec limite par niveau.
- **Contrôle du code :** Le handler parcourt les blocs du même type et désactive cette excavation en étant accroupi ; l’état exact du bloc n’est pas comparé dans cette branche.
- **Motif précédemment demandé :** Pioche, trois blocs identiques marqués et un bloc différent.
- **Motif demandé maintenant :** Une pioche et deux blocs identiques marqués représentent l’excavation sélective. *Consigne exacte :* One thick gray Minecraft pickaxe with brown handle points at one large gray stone block marked by a cyan square. One smaller matching marked stone block sits separately beside it.
- **Limite :** La taille de zone et la limite par niveau ne sont pas dessinées.
- **Fil :** #B9E9D8 → #F4E6C7 (pierre claire sur bleu de mine) ; couverture #205D65, contraste nominal 5.58 → 6.04.
- **Aura précédemment demandée :** Trois blocs identiques marqués et un bloc différent.
- **Aura demandée maintenant :** Trois éclats similaires marqués se détachent à côté d’une poussière différente. Niveaux actifs : 1,2,3.

## 396 — mining_stability

- **Mécanique déclarée :** Stabilité Minière : Stabilise sable, sable rouge et gravier proches en blocs solides pendant le minage.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche, sable et gravier soutenus et flèche de chute barrée.
- **Motif demandé maintenant :** Une pioche et un bloc de sable soutenu évoquent la stabilité des sols. *Consigne exacte :* One thick gray Minecraft pickaxe with brown handle stands beside one large tan sand block resting on a broad gray support bar.
- **Limite :** Le gravier, la portée et la transformation temporaire ne sont pas représentés.
- **Fil :** #F2DA9A → #F0F0DA (gravier pâle sur ocre) ; couverture #836329, contraste nominal 4.04 → 4.81.
- **Aura précédemment demandée :** Sable et gravier suspendus sur une structure d’appui.
- **Aura demandée maintenant :** Des poussières de sable et de gravier restent suspendues au-dessus d’une ligne stable. Niveaux actifs : 1,2.

## 397 — delicate_extraction

- **Mécanique déclarée :** Extraction Délicate : Donne 15 % de chance par niveau d’obtenir en plus le bloc miné lui-même.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche, bloc intact, cavité et second petit bloc.
- **Motif demandé maintenant :** Une pioche et deux blocs intacts identiques montrent le bloc supplémentaire. *Consigne exacte :* One thick gray Minecraft pickaxe with brown handle stands beside one intact cyan-flecked ore block; a small identical intact block sits separately below it.
- **Limite :** La probabilité et les autres gouttes sont omises.
- **Fil :** #B0F2D8 → #F7E9C6 (ivoire d’extraction sur vert sombre) ; couverture #165E5E, contraste nominal 5.91 → 6.23.
- **Aura précédemment demandée :** Bloc intact, reflet et doublon extrait.
- **Aura demandée maintenant :** Un arc délicat soulève deux reflets minéraux intacts identiques. Niveaux actifs : 1,2,3.

## 398 — prospecting

- **Mécanique déclarée :** Prospection : Après une série de blocs sans minerai, le prochain minerai peut donner un bloc supplémentaire.
- **Contrôle du code :** Le handler ajoute le bloc de minerai après un seuil de blocs sans minerai, sans tirage aléatoire dans cette branche ; le motif montre la recherche mais pas le gain.
- **Motif précédemment demandé :** Pioche, trois blocs de pierre, minerai et bloc supplémentaire.
- **Motif demandé maintenant :** Une pioche va d’une pierre ordinaire vers un minerai pour la recherche préalable. *Consigne exacte :* One thick gray Minecraft pickaxe with brown handle points toward two separate adjacent blocks: one plain gray stone block first, then one cyan-flecked ore block on the right.
- **Limite :** Le bloc supplémentaire, le nombre de pierres et la probabilité ne sont pas dessinés.
- **Fil :** #E0E59B → #E3EEE1 (pierre pâle sur vert olive) ; couverture #4B6127, contraste nominal 5.22 → 5.79.
- **Aura précédemment demandée :** Chemin de blocs communs vers minerai et doublon.
- **Aura demandée maintenant :** Une recherche terne aboutit à deux reflets de minerai. Niveaux actifs : 1,2,3.

## 399 — replanting

- **Mécanique déclarée :** Replantation : Récolter une culture mûre la replante automatiquement en consommant une graine compatible.
- **Contrôle du code :** Le handler consomme une graine compatible, programme la replantation au tick suivant et ne replante que si la case est encore libre.
- **Motif précédemment demandé :** Blé mûr, terre, flèche, graine et petite pousse.
- **Motif demandé maintenant :** Un épi mûr et une pousse dans la terre évoquent la replantation. *Consigne exacte :* One large golden ripe wheat stalk stands on the left; one small green seedling grows from one broad brown soil block on the right.
- **Limite :** La graine consommée et le moment précis de la récolte restent implicites.
- **Fil :** #F4D268 → #E4F1D6 (jeune pousse claire sur vert) ; couverture #326C22, contraste nominal 4.32 → 5.40.
- **Aura précédemment demandée :** Blé coupé, graine et jeune pousse.
- **Aura demandée maintenant :** Une coupe de blé précède une petite poussée verte de replantation. Niveaux actifs : 1.

## 400 — composting

- **Mécanique déclarée :** Compostage : Casser une plante donne une chance par niveau de produire de la Poudre d’Os.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Plante, flèche et poudre d’os.
- **Motif demandé maintenant :** Une plante et de la poudre d’os représentent le compostage. *Consigne exacte :* One broad green plant stalk stands on the left; one large white pile of Minecraft bone meal stands separately on the right.
- **Limite :** La probabilité et le déclenchement lors de la casse ne sont pas dessinés.
- **Fil :** #F2EDD3 → #FFF8EC (blanc cassé de poudre d’os sur vert) ; couverture #3A662B, contraste nominal 5.72 → 6.38.
- **Aura précédemment demandée :** Plante coupée et particules de poudre blanche.
- **Aura demandée maintenant :** Une volute végétale se transforme en poussières blanches de poudre d’os. Niveaux actifs : 1,2,3.

## 401 — curse_of_cave_in

- **Mécanique déclarée :** Malédiction de l’Éboulement : Miner de la roche peut créer du gravier au-dessus et appliquer Fatigue de Minage.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche, pierre, deux graviers tombants et marque de fatigue.
- **Motif demandé maintenant :** Un bloc de gravier tombe au-dessus d’une pioche pour l’éboulement. *Consigne exacte :* One thick gray Minecraft pickaxe with brown handle stands below one large brown-gray gravel block falling toward its head.
- **Limite :** La probabilité et la Fatigue de minage ne sont pas représentées.
- **Fil :** #E6C2AB → #E6E4DD (gravier clair sur brun d’éboulement) ; couverture #5C4141, contraste nominal 5.54 → 7.22.
- **Aura précédemment demandée :** Gravier tombant et spirale de fatigue.
- **Aura demandée maintenant :** Trois fragments de gravier tombent vers une spirale de fatigue minière. Niveaux actifs : 1,2,3.

## 402 — tracer_shot

- **Mécanique déclarée :** Tir Traçant : Marque la cible d'un halo lumineux et d'une traînée persistante (30 à 70s selon le niveau).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche touchant une cible cerclée d’or avec traînée.
- **Motif demandé maintenant :** Une flèche touche une cible cernée d’or et suivie d’une traînée lumineuse. *Consigne exacte :* One thick complete gray arrow points right into one dark square target with a broad bright gold outline and a short gold trail behind it.
- **Limite :** La durée de marquage n’est pas chiffrée.
- **Fil :** #FFF1A6 → #FFF8EC (ivoire de lumière sur or sombre) ; couverture #7C6014, contraste nominal 5.19 → 5.62.
- **Aura précédemment demandée :** Coin de cible brillant et longue traînée dorée.
- **Aura demandée maintenant :** Une longue trace dorée suit un point lumineux et laisse trois reflets persistants. Niveaux actifs : 1,2,3,4,5.

## 403 — briar_arrow

- **Mécanique déclarée :** Flèche de Ronce : Pique et ralentit la cible touchée, et fait pousser des ronces temporaires sur la terre proche.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche, monstre et ronce à baies sur terre.
- **Motif demandé maintenant :** Une flèche et une branche de ronce épineuse montrent le tir de ronce. *Consigne exacte :* One thick complete gray arrow points right beside one broad green thorny vine with two large red berries; the vine and arrow remain separate.
- **Limite :** La lenteur et la pousse temporaire sur terre ne sont pas explicitement dessinées.
- **Fil :** #EC8C8A → #FFE1CF (rose pâle de baie sur vert de ronce) ; couverture #285F30, contraste nominal 3.14 → 6.11.
- **Aura précédemment demandée :** Ronce, baies et trajectoire de flèche.
- **Aura demandée maintenant :** Une branche d’énergie verte porte deux épines et deux lueurs de baie. Niveaux actifs : 1,2,3.

## 404 — suppression_shot

- **Mécanique déclarée :** Tir de Suppression : Applique Lenteur et Faiblesse à la cible, avec durée et puissance selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flèche, monstre, flèche de lenteur et épée brisée.
- **Motif demandé maintenant :** Une flèche vise un monstre accompagné d’une flèche de ralentissement. *Consigne exacte :* One thick complete gray arrow points right toward one dark square monster face; a broad blue downward arrow stands separately beneath the face.
- **Limite :** La Faiblesse et sa durée ne sont pas distinguées.
- **Fil :** #CAD3FB → #ECE9D5 (ivoire de flèche sur violet de suppression) ; couverture #3C3A7A, contraste nominal 6.84 → 8.27.
- **Aura précédemment demandée :** Flèche bleue descendante, lame brisée et tir.
- **Aura demandée maintenant :** Un trait bleu descendant et une ligne grise brisée évoquent lenteur et faiblesse. Niveaux actifs : 1,2,3.

## 405 — elemental_chain

- **Mécanique déclarée :** Chaîne Élémentaire : Ajoute des dégâts élémentaires : feu au Nether, gel sous pluie/eau, lévitation dans l'End et choc ailleurs.
- **Contrôle du code :** La description indique quatre effets selon le milieu ; le petit motif n’en montre que deux pour rester lisible, l’aura les distingue séparément.
- **Motif précédemment demandé :** Flèche et quatre petits emblèmes élémentaires.
- **Motif demandé maintenant :** Une flèche porte deux éléments contrastés : flamme et givre. *Consigne exacte :* One thick complete gray arrow points right; above its shaft sit two separate large symbols: one orange flame on the left and one cyan snowflake on the right.
- **Limite :** Lévitation dans l’End, choc ailleurs et choix selon le milieu ne sont pas tous dessinés.
- **Fil :** #F4D974 → #DDF0EB (givre pâle sur violet élémentaire) ; couverture #513B87, contraste nominal 6.46 → 7.63.
- **Aura précédemment demandée :** Quatre emblèmes élémentaires séparés.
- **Aura demandée maintenant :** Quatre souffles séparés montrent feu, gel, lévitation et choc selon le milieu. Niveaux actifs : 1,2,3.

## 406 — recoil_launch

- **Mécanique déclarée :** Propulsion de Recul : Chaque tir repousse le tireur dans la direction opposée, selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Arc, projectile et grande flèche orange de recul.
- **Motif demandé maintenant :** Un arc tire à droite tandis qu’une grande flèche de recul pointe à gauche. *Consigne exacte :* One complete thick brown Minecraft bow stands on the right with a short gray projectile pointing right; one large orange arrow behind the bow points LEFT.
- **Limite :** La force du recul selon le niveau n’est pas chiffrée.
- **Fil :** #F5CE98 → #EDF0DD (ivoire de projectile sur brun de recul) ; couverture #8C4520, contraste nominal 4.74 → 6.06.
- **Aura précédemment demandée :** Trajectoire de projectile et flèche de recul opposée.
- **Aura demandée maintenant :** Deux trajectoires séparées partent en sens opposés pour le tir et le recul. Niveaux actifs : 1,2,3.

## 407 — ocean_current

- **Mécanique déclarée :** Courant Marin : Accélère le trident lancé de +30 %/niv. sous l'eau/pluie et ajoute +2,5/niv. aux cibles mouillées.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Trident dans l’eau, flèche de courant et cible mouillée.
- **Motif demandé maintenant :** Un trident au-dessus d’une vague évoque le courant marin. *Consigne exacte :* One complete thick turquoise Minecraft trident with three square prongs points right; one broad blue wave curls beneath its shaft.
- **Limite :** La pluie, la cible mouillée et les valeurs exactes ne sont pas dessinées.
- **Fil :** #AFEFF9 → #F5EBCB (écume ivoire sur bleu marin) ; couverture #075D8C, contraste nominal 5.60 → 5.97.
- **Aura précédemment demandée :** Ruban marin, écume, pointe de trident et goutte.
- **Aura demandée maintenant :** Un courant marin courbe et trois crêtes d’écume accompagnent une pointe turquoise. Niveaux actifs : 1,2,3.

## 408 — perfect_parry

- **Mécanique déclarée :** Parade Parfaite : Lever le bouclier juste avant l’impact ralentit fortement et repousse l’assaillant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier bloquant une épée, flèches de poussée et de lenteur.
- **Motif demandé maintenant :** Un bouclier repousse une épée après la parade. *Consigne exacte :* One broad silver Minecraft shield blocks a thick red incoming sword at its right edge; one short pale arrow points away from the shield to the right.
- **Limite :** Le timing très court et la lenteur de l’assaillant ne sont pas montrés.
- **Fil :** #D8EDF4 → #FFF8EC (acier clair sur bleu de parade) ; couverture #24577D, contraste nominal 6.34 → 7.27.
- **Aura précédemment demandée :** Attaque contre rebord de bouclier et marque de poussée.
- **Aura demandée maintenant :** Une frappe touche une étincelle argentée et repart en poussée cyan. Niveaux actifs : 1,2,3.

## 409 — curse_of_resonance

- **Mécanique déclarée :** Malédiction de Résonance : Chaque parade émet un son sinistre qui attire les monstres proches et alourdit les dégâts du prochain coup subi.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier, trois ondes, tête de monstre et flèche entrante.
- **Motif demandé maintenant :** Un bouclier émet des ondes violettes pour la résonance maudite. *Consigne exacte :* One broad dark-gray Minecraft shield faces forward; three unequal violet sound strokes emanate from its right edge.
- **Limite :** L’attraction des monstres et l’aggravation du prochain coup restent implicites.
- **Fil :** #DFA7D8 → #E9E5D7 (ivoire de résonance sur violet) ; couverture #4A2B64, contraste nominal 5.85 → 9.15.
- **Aura précédemment demandée :** Ondes violettes vers un œil et trait rouge de retour.
- **Aura demandée maintenant :** Trois ondes de résonance s’éloignent tandis qu’un trait rouge revient. Niveaux actifs : 1,2,3.

## 410 — pulling_power

- **Mécanique déclarée :** Puissance de Traction : Ramener la ligne tire puissamment la cible ferrée vers vous (jusqu'à 20 blocs au niv. V).
- **Contrôle du code :** Le symbole indique le sens cible vers pêcheur ; les combinaisons avec d’autres enchantements sont à tester en jeu.
- **Motif précédemment demandé :** Canne reliée à une cible ferrée avec flèche vers le pêcheur.
- **Motif demandé maintenant :** Un hameçon tire une cible vers la gauche, vers le pêcheur. *Consigne exacte :* One large thick silver fishing hook catches one dark square monster face on the right; one broad cyan arrow points LEFT from the face toward the hook line.
- **Limite :** Le pêcheur, la portée et la force selon le niveau ne sont pas dessinés.
- **Fil :** #A9E8F1 → #F9E8CC (ivoire de corde sur bleu de traction) ; couverture #165C75, contraste nominal 5.49 → 6.18.
- **Aura précédemment demandée :** Ligne tendue vers une main, flèche et marques de sillage.
- **Aura demandée maintenant :** Une traînée de traction ramène la cible vers la gauche, vers le pêcheur. Niveaux actifs : 1,2,3,4,5.

## 411 — grappling_hook

- **Mécanique déclarée :** Grappin : Un hameçon planté dans un bloc vous tracte longuement vers lui (force aléatoire), portée et puissance croissantes avec le niveau.
- **Contrôle du code :** Le code applique une traction prolongée vers l’hameçon, pas une téléportation ; le motif utilise une ligne continue.
- **Motif précédemment demandé :** Canne, joueur, ligne vers bloc et flèche de traction.
- **Motif demandé maintenant :** Un hameçon planté dans la pierre et une flèche vers le point d’ancrage montrent la traction du grappin. *Consigne exacte :* One thick silver fishing hook is embedded in one gray stone block at upper right; a taut pale line runs down-left from the hook, beside one broad cyan arrow pointing UP-RIGHT toward the block.
- **Limite :** Le joueur et la variabilité de force ne sont pas dessinés.
- **Fil :** #C6EFF2 → #F3E7CD (ivoire de câble sur bleu de grappin) ; couverture #28567E, contraste nominal 6.25 → 6.29.
- **Aura précédemment demandée :** Câble vers un bloc et grande flèche ascendante.
- **Aura demandée maintenant :** Un câble ascendant et trois traits dirigent la traction vers l’ancrage. Niveaux actifs : 1,2,3.

## 412 — abyssal_dredge

- **Mécanique déclarée :** Dragage des Abysses : Confère 15 %/niv. de chance de pêcher des trésors engloutis (prismarine, pépites, émeraude, nautile).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Canne et hameçon remontant prismarine et pépite.
- **Motif demandé maintenant :** Un hameçon remonte un éclat de prismarine depuis l’eau profonde. *Consigne exacte :* One thick silver fishing hook lifts one large green prismarine shard above a dark blue wavy water line.
- **Limite :** Les autres trésors et la probabilité ne sont pas détaillés.
- **Fil :** #A6DCD2 → #F3E6C2 (or de trésor sur bleu abyssal) ; couverture #104A5C, contraste nominal 6.40 → 7.84.
- **Aura précédemment demandée :** Prismarine et pépite remontant avec des bulles.
- **Aura demandée maintenant :** Un courant profond remonte un éclat de prismarine et une lueur dorée. Niveaux actifs : 1,2,3.

## 413 — reliability

- **Mécanique déclarée :** Fiabilité : Les objets endommageables pêchés arrivent avec au moins 60/90 % de durabilité.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Canne relevant un outil et barre de durabilité.
- **Motif demandé maintenant :** Un outil accroché et une barre de durabilité presque pleine représentent la fiabilité. *Consigne exacte :* One thick silver fishing hook holds one gray tool head; a long green durability bar with one dark segment sits separately below.
- **Limite :** Les deux seuils selon le niveau ne sont pas chiffrés.
- **Fil :** #D0E9D5 → #F3E8CF (ivoire de prise sur gris-vert) ; couverture #405F65, contraste nominal 5.36 → 5.67.
- **Aura précédemment demandée :** Coin d’outil ferré et barre de durabilité.
- **Aura demandée maintenant :** Un reflet de prise monte sous une longue pulsation verte de bon état. Niveaux actifs : 1,2.

## 414 — experienced_fishing

- **Mécanique déclarée :** Pêche Expérimentée : Augmente l'expérience gagnée à chaque prise réussie d'environ +37,5 % par niveau.
- **Contrôle du code :** Le code ajoute des points d’expérience calculés à partir du nombre d’objets des prises, pas directement un multiplicateur du total vanilla.
- **Motif précédemment demandé :** Canne, poisson et trois orbes d’expérience.
- **Motif demandé maintenant :** Une prise de poisson est accompagnée de trois orbes d’expérience verts. *Consigne exacte :* One thick silver fishing hook lifts one small silver fish; three large bright green square experience orbs rise separately above the fish.
- **Limite :** Le pourcentage d’expérience supplémentaire n’est pas chiffré.
- **Fil :** #D0F578 → #F5E6CB (ivoire de poisson sur vert expérience) ; couverture #347016, contraste nominal 4.90 → 4.91.
- **Aura précédemment demandée :** Trois orbes d’expérience montant d’une éclaboussure.
- **Aura demandée maintenant :** Trois lueurs vertes d’expérience montent depuis une ride d’eau. Niveaux actifs : 1,2,3.

## 415 — infernal_line

- **Mécanique déclarée :** Ligne Infernale : Permet de pêcher dans la lave des trésors du Nether et du Cabillaud Cuit brûlant, sans détruire le flotteur.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Canne et hameçon dans la lave, pépite et poisson cuit.
- **Motif demandé maintenant :** Un hameçon intact sur la lave et un poisson cuit représentent la pêche infernale. *Consigne exacte :* One thick silver fishing hook hangs on a pale line above a broad orange lava pool; one large golden-brown cooked fish sits separately to its right.
- **Limite :** Les autres trésors du Nether et le flotteur sont omis.
- **Fil :** #FFC181 → #F6EBCF (or pâle de prise sur rouge de lave) ; couverture #8B2D13, contraste nominal 5.32 → 7.13.
- **Aura précédemment demandée :** Ligne intacte dans la lave, pépite et langues de feu.
- **Aura demandée maintenant :** Deux langues de lave entourent une lueur de trésor sans eau bleue. Niveaux actifs : 1.

## 416 — thunder_hook

- **Mécanique déclarée :** Hameçon Foudroyant : Ramener une créature accrochée donne 12 % de chance de foudre par niveau, doublée sous l’orage.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Canne et ligne vers créature foudroyée.
- **Motif demandé maintenant :** Un éclair frappe la créature accrochée à l’hameçon. *Consigne exacte :* One thick silver fishing hook catches one dark square monster face; one large yellow lightning bolt descends directly onto the face.
- **Limite :** La probabilité, son doublement pendant l’orage et le rembobinage ne sont pas dessinés.
- **Fil :** #FFF28A → #F6FAFF (blanc bleuté d’orage sur brun doré) ; couverture #76600E, contraste nominal 5.31 → 5.81.
- **Aura précédemment demandée :** Éclair sur une cible ferrée, ligne et pluie.
- **Aura demandée maintenant :** Un éclair ramifié frappe un point précis sous deux traits de pluie. Niveaux actifs : 1,2,3.

## 417 — barbed_hook

- **Mécanique déclarée :** Hameçon Barbelé : Ramener une cible vivante accrochée inflige 2 + 2,25 dégâts par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Canne tirant un hameçon barbelé dans une cible et marque rouge.
- **Motif demandé maintenant :** Un hameçon barbelé blesse une cible accrochée. *Consigne exacte :* One large thick silver fishing hook with one prominent backward barb catches one dark square monster face; a broad red wound mark touches the hook tip.
- **Limite :** La formule de dégâts et la condition de rembobinage restent implicites.
- **Fil :** #EEC0BE → #F2E7C9 (acier clair sur rouge de blessure) ; couverture #6F3441, contraste nominal 5.76 → 7.60.
- **Aura précédemment demandée :** Hameçon barbelé, blessure et gouttes rouges.
- **Aura demandée maintenant :** Une courbe de traction à pointe barbelée touche une étincelle de blessure. Niveaux actifs : 1,2,3,4,5.

## 418 — cooked_catch

- **Mécanique déclarée :** Prise Cuite : Les prises de morue et saumon donnent également leur version cuite.
- **Contrôle du code :** Le texte français dit également la version cuite, mais le handler remplace la morue ou le saumon cru par sa version cuite dans la liste des prises ; il ne donne pas ici les deux piles.
- **Motif précédemment demandé :** Canne, poisson cuit, eau et marque de chaleur.
- **Motif demandé maintenant :** Un poisson cuit suspendu à l’hameçon représente la prise cuite. *Consigne exacte :* One large golden-brown cooked fish hangs from one thick silver fishing hook; two short white steam strokes rise above the fish.
- **Limite :** Les espèces concernées ne sont pas distinguées ; le code remplace la prise crue au lieu de l’ajouter.
- **Fil :** #F5D59E → #F1EFDD (vapeur pâle sur brun de cuisson) ; couverture #92531F, contraste nominal 4.28 → 5.21.
- **Aura précédemment demandée :** Silhouette de poisson cuit et vapeur au-dessus de l’eau.
- **Aura demandée maintenant :** Une éclaboussure bleue laisse monter trois souffles de cuisson et un reflet doré. Niveaux actifs : 1.

## 419 — anglers_blessing

- **Mécanique déclarée :** Bénédiction du Pêcheur : Offre 12 %/niv. de chance de doubler le poisson pêché, nourrit et accorde Chance I.
- **Contrôle du code :** Le handler double une prise alimentaire selon une probabilité, puis nourrit et accorde Chance si le bonus s’est déclenché.
- **Motif précédemment demandé :** Canne, deux poissons, étincelle et pilon.
- **Motif demandé maintenant :** Deux poissons identiques et un éclat doré évoquent une prise doublée et chanceuse. *Consigne exacte :* Two matching silver fish hang side by side beneath one thick silver fishing hook; one small gold luck sparkle sits above them.
- **Limite :** La nourriture rendue, Chance I et la probabilité ne sont pas chiffrées.
- **Fil :** #F3D77C → #F3E6CE (ivoire de poisson sur bleu de pêche) ; couverture #1D6370, contraste nominal 4.83 → 5.54.
- **Aura précédemment demandée :** Deux poissons, étincelle de chance et miette.
- **Aura demandée maintenant :** Deux reflets de prise identiques montent sous une étoile de chance dorée. Niveaux actifs : 1,2,3,4,5.

## 420 — ender_hook

- **Mécanique déclarée :** Hameçon de l’End : Ramener un hameçon planté dans un bloc sûr vous y téléporte, avec coût de faim et recharge.
- **Contrôle du code :** Le handler téléporte vers la position de l’hameçon si les deux cases vérifiées sont libres, augmente l’épuisement et applique une recharge ; l’icône utilise des particules discontinues plutôt qu’un câble de traction.
- **Motif précédemment demandé :** Canne, ligne ancrée et deux silhouettes reliées par particules violettes.
- **Motif demandé maintenant :** Un hameçon ancré et des particules discontinues représentent la téléportation vers le bloc. *Consigne exacte :* One thick silver fishing hook is embedded in one gray stone block on the right; three separated violet square particles lead from a small dark player silhouette at lower left toward the block, with no connecting line.
- **Limite :** La destination sûre, la faim consommée et la recharge ne sont pas dessinées.
- **Fil :** #E5C4FF → #EAF0DB (ivoire de pierre sur violet de l’End) ; couverture #51287C, contraste nominal 7.03 → 9.25.
- **Aura précédemment demandée :** Deux coins de silhouette reliés par particules, près d’un bloc.
- **Aura demandée maintenant :** Trois particules discontinues rejoignent une lueur d’ancrage dans l’End. Niveaux actifs : 1.
