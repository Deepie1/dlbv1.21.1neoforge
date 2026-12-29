# Revue complète — lots 9 et 10

Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.

Les quatre familles de la source gardent leur générateur de base commun ; leurs variations restent individuelles. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.

## 241 — life_block

- **Mécanique déclarée :** Bloc de Vie : Un coup vous descendant sous 35 % PV est réduit de 75 % et vous soigne (recharge 8 s).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur rouge derrière un bouclier à croix verte.
- **Motif demandé maintenant :** Un bouclier et une croix verte montrent la réduction d’urgence et le soin. *Consigne exacte :* A broad intact silver shield stands at left; a large green healing plus sign stands separately at right.
- **Limite :** Le seuil de vie et la recharge ne sont pas dessinés.
- **Fil :** #7BAD7B → #E8DAB8 (ivoire de bouclier et soin sur vert sombre) ; couverture #48634D, contraste nominal 2.56 → 4.78.
- **Aura précédemment demandée :** Deux panneaux de protection verts et pulsation rose.
- **Aura demandée maintenant :** Un arc vert s’ouvre autour d’une pulsation rose de sauvetage. Niveaux actifs : 3,4,5.

## 242 — oceans_blessing

- **Mécanique déclarée :** Bénédiction de l'Océan : Dans l'eau, les dégâts subis sont réduits de 40 %.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier dans une grande vague turquoise enroulée.
- **Motif demandé maintenant :** Un bouclier et une goutte évoquent la protection dans l’eau. *Consigne exacte :* A broad silver shield stands at left; one large turquoise water droplet stands separately at right.
- **Limite :** La réduction de 40 % et la condition d’immersion restent implicites.
- **Fil :** #ACD7F0 → #ACD7F0 (fil conservé) ; couverture #3F6273, contraste nominal 4.28 → 4.28.
- **Aura précédemment demandée :** Grande vague turquoise en crochet et courant de retour.
- **Aura demandée maintenant :** Une crête marine et deux embruns évoquent la protection sous l’eau. Niveaux actifs : 1.

## 243 — iron_lung

- **Mécanique déclarée :** Poumons de Fer : Vous ne pouvez pas suffoquer dans les blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Casque à poumons pressé entre deux blocs, avec bulle au-dessus.
- **Motif demandé maintenant :** Un bloc de pierre et une bulle d’air suggèrent la protection contre la suffocation dans les blocs. *Consigne exacte :* One large square gray stone block has a dark square opening in its center; a pale blue air bubble floats separately to its right.
- **Limite :** Un bloc avec une ouverture peut être interprété comme une grotte : le maintien du souffle n’est pas prouvé par le dessin.
- **Fil :** #8699AD → #D9E8EA (air clair sur acier ardoise) ; couverture #56616A, contraste nominal 2.16 → 5.03.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 244 — last_stand_toughness

- **Mécanique déclarée :** Robustesse du Dernier Recours : Sous 20 % de vie, réduit les dégâts subis de 15 % par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier fissuré et petit cœur derrière la fissure.
- **Motif demandé maintenant :** Un bouclier fissuré et un cœur presque vide évoquent la résistance à très basse vie. *Consigne exacte :* A broad gray shield with a dark crack stands at left; one large red heart with only its bottom third filled stands separately at right.
- **Limite :** Le seuil de 20 % et la réduction par niveau ne sont pas chiffrés.
- **Fil :** #AD837D → #F2D4C9 (rose du cœur contre acier brun) ; couverture #67504D, contraste nominal 2.23 → 5.31.
- **Aura précédemment demandée :** Plaque métallique fissurée, contrefort et pulsation rouge.
- **Aura demandée maintenant :** Une défense métallique fissurée laisse passer une pulsation rouge de dernier recours. Niveaux actifs : 3,4,5.

## 245 — heartbeat_rhythm

- **Mécanique déclarée :** Rythme Cardiaque : Émet à intervalles réguliers une pulsation vitale qui vous soigne légèrement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur rouge à zigzag cardiaque doré.
- **Motif demandé maintenant :** Une pulsation traverse un cœur pour le soin régulier. *Consigne exacte :* One large crimson heart fills the center; a single thick pale gold heartbeat zigzag crosses it horizontally.
- **Limite :** La périodicité et la quantité de soin ne sont pas visibles.
- **Fil :** #F0B4BA → #F0B4BA (fil conservé) ; couverture #6B4148, contraste nominal 4.83 → 4.83.
- **Aura précédemment demandée :** Pulsation rouge-or et écho bref.
- **Aura demandée maintenant :** Un rythme cardiaque rouge et son court écho doré traversent l’espace. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 246 — martial_rhythm

- **Mécanique déclarée :** Rythme Martial : Enchaîner des coups de mêlée cumule jusqu'à 5 charges octroyant chacune +8 % de dégâts ainsi que Célérité.
- **Contrôle du code :** La description annonce cinq charges à +8 % ; le handler plafonne les charges au niveau de l’enchantement et applique +7 % par charge, avec une durée de 90 ticks. Aucun comportement en jeu n’a été vérifié.
- **Motif précédemment demandé :** Poing et trois marques de frappe croissantes.
- **Motif demandé maintenant :** Un poing et trois traits progressifs évoquent les charges de coups successifs. *Consigne exacte :* One thick square gray Minecraft fist points right; three short white strokes of increasing length stand separately above its right side.
- **Limite :** Le plafond de cinq charges, les dégâts et Célérité ne sont pas chiffrés.
- **Fil :** #829FAD → #F4E2B8 (ivoire de cadence contre acier) ; couverture #53616A, contraste nominal 2.29 → 5.00.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 247 — powerful_thorns

- **Mécanique déclarée :** Épines Puissantes : Les assaillants subissent de lourds dégâts renvoyés.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier vert à deux grosses épines.
- **Motif demandé maintenant :** Un bouclier à deux épines sortantes représente les dégâts renvoyés. *Consigne exacte :* One broad dark-green shield faces forward; two thick pale-green thorns project outward from its left and right sides.
- **Limite :** L’attaquant et le barème de dégâts ne sont pas représentés.
- **Fil :** #88AD7C → #E1DCAF (ivoire de pointe sur vert feuillage) ; couverture #4A6248, contraste nominal 2.66 → 4.81.
- **Aura précédemment demandée :** Trois épines vertes et une courte épine recourbée.
- **Aura demandée maintenant :** Trois pointes végétales inégales jaillissent vers l’extérieur. Niveaux actifs : 1,2.

## 248 — soul_repulsion_blast

- **Mécanique déclarée :** Souffle de Répulsion d'Âmes : Lorsque vous êtes frappé, renvoie la moitié des dégâts subis aux monstres proches et les repousse.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Crâne sombre à flamme d’âme et coin de pression latéral.
- **Motif demandé maintenant :** Une âme cyan et une flèche sortante évoquent le souffle qui repousse. *Consigne exacte :* One large cyan soul flame rises at left; one broad pale-blue arrow points outward to the right.
- **Limite :** Le renvoi de la moitié des dégâts et les monstres proches restent implicites.
- **Fil :** #6DA4AD → #C9F3ED (cyan d’âme clair sur bleu sombre) ; couverture #3D5961, contraste nominal 2.70 → 6.26.
- **Aura précédemment demandée :** Éclat d’âme cyan poussant deux nappes spectrales.
- **Aura demandée maintenant :** Un souffle d’âme cyan repousse deux volutes spectrales vers la gauche. Niveaux actifs : 1,2.

## 249 — item_attraction

- **Mécanique déclarée :** Attraction d'Objets : En vous accroupissant, attire les objets au sol dans un rayon de 2,5 blocs par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Aimant, cube et courte ligne d’attraction.
- **Motif demandé maintenant :** Un aimant attire un cube d’objet comme pour Magnetic. *Consigne exacte :* A large red horseshoe magnet with silver tips faces right; one small brown item cube sits separately near its open tips.
- **Limite :** L’accroupissement et la portée propre à cet enchantement ne sont pas figurés.
- **Fil :** #AD8789 → #E8D8CB (argent chaud d’aimant sur prune sombre) ; couverture #625053, contraste nominal 2.37 → 5.41.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 250 — dread_aura

- **Mécanique déclarée :** Aura d'Effroi : Affaiblit, repousse et dissuade les monstres ordinaires proches de vous prendre pour cible.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Visage sombre sous capuche violette.
- **Motif demandé maintenant :** Un visage effrayé et une flèche sortante évoquent les monstres dissuadés. *Consigne exacte :* One large violet frightened square face fills the left half; one broad pale arrow points away to the right.
- **Limite :** La faiblesse et le changement de cible ne sont pas montrés séparément.
- **Fil :** #8E7AAD → #DBD7EE (lavande nocturne contre violet d’effroi) ; couverture #443B52, contraste nominal 2.78 → 7.51.
- **Aura précédemment demandée :** Rideau violet descendant en trois plis et plaque sombre.
- **Aura demandée maintenant :** Deux volutes de peur se retirent avec des extrémités sombres et transparentes. Niveaux actifs : 1.

## 251 — thirsty_heart

- **Mécanique déclarée :** Cœur Assoiffé : Assèche automatiquement l'eau proche autour de vous chaque seconde et vous soigne de 0,5 cœur par absorption.
- **Contrôle du code :** Le handler retire les blocs d’eau dans une zone puis ne soigne qu’une fois par passage si au moins un bloc a été retiré ; ce n’est pas un soin séparé par bloc.
- **Motif précédemment demandé :** Cœur bleu avec goutte et courant entrant.
- **Motif demandé maintenant :** Une goutte et une croix verte représentent l’absorption d’eau qui soigne. *Consigne exacte :* One large blue water droplet sits at left; one large green healing plus sign sits separately at right.
- **Limite :** Le fait que l’eau proche soit retirée et la quantité de soin ne sont pas explicités.
- **Fil :** #ACD9F0 → #ACD9F0 (fil conservé) ; couverture #3D5B70, contraste nominal 4.76 → 4.76.
- **Aura précédemment demandée :** Deux filets turquoise convergents et une goutte.
- **Aura demandée maintenant :** Deux filets d’eau convergent vers une lueur verte de soin. Niveaux actifs : 1.

## 252 — conduit_heart

- **Mécanique déclarée :** Cœur du Conduit : Confère le pouvoir du Conduit dans l'eau ou sous la pluie.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur turquoise à cristal de conduit et deux marques de vague.
- **Motif demandé maintenant :** Un cœur et un cristal de conduit évoquent le pouvoir aquatique. *Consigne exacte :* One large dark-teal Minecraft heart fills the canvas; one bright cyan square conduit-like crystal sits inside its center.
- **Limite :** La pluie, l’immersion et les effets précis du conduit ne sont pas montrés.
- **Fil :** #66ADAD → #D9F3EA (écume de conduit contre bleu-vert) ; couverture #395D63, contraste nominal 2.79 → 6.15.
- **Aura précédemment demandée :** Deux équerres d’eau cyan avec trois bulles carrées.
- **Aura demandée maintenant :** Des bulles montantes et un petit courant turquoise évoquent le conduit. Niveaux actifs : 1.

## 253 — pebblekin

- **Mécanique déclarée :** Peau de Galet : Les téléportations de perles de l'Ender ne vous blessent plus.
- **Contrôle du code :** Le contrôle du type de dégâts « teleport » se trouve dans le traitement offensif, après une exigence de source vivante ; son efficacité contre les dégâts de perle reçus mérite un test en jeu.
- **Motif précédemment demandé :** Perle de l’Ender au-dessus d’un bouclier avec marque descendante.
- **Motif demandé maintenant :** Une perle de l’Ender et un bouclier indiquent la protection associée à sa téléportation. *Consigne exacte :* One large teal-green Ender pearl sits at left; one broad intact silver shield stands separately at right.
- **Limite :** L’arrivée et l’absence de dégâts ne sont pas explicitement montrées.
- **Fil :** #958BAD → #C4F0DC (vert perle de l’Ender contre gris violet) ; couverture #57545F, contraste nominal 2.32 → 5.93.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 254 — heavy_wound_punch_gauntlet

- **Mécanique déclarée :** Gantelet Poing Ravageur : Les coups à mains nues infligent le double de dégâts aux cibles sous 50 % de vie.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing, cœur à moitié vide et marque d’impact.
- **Motif demandé maintenant :** Un poing et un cœur à moitié vide évoquent les coups renforcés contre une cible blessée. *Consigne exacte :* One large blocky gray fist points right on the left half; one red heart with only its bottom half filled stands separately on the right.
- **Limite :** Le doublement, la cible et la condition mains nues ne sont pas tous visibles.
- **Fil :** #AD867E → #F4D1C3 (ivoire de blessure sur brun rouge) ; couverture #68504E, contraste nominal 2.28 → 5.18.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 255 — empty_fist_gauntlet

- **Mécanique déclarée :** Gantelet Main Vide : À mains nues, inflige +50 %/niv. de dégâts bonus aux ennemis portant une armure.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing frappant une plaque d’armure bosselée.
- **Motif demandé maintenant :** Un poing frappe une cuirasse pour les dégâts bonus contre une cible équipée. *Consigne exacte :* One thick gray Minecraft fist points right into one broad silver chestplate; the plate has one large dark central dent.
- **Limite :** La condition de main vide et le bonus par niveau restent implicites.
- **Fil :** #82A0AD → #E2E6D8 (acier clair contre ardoise) ; couverture #53616A, contraste nominal 2.31 → 5.04.
- **Aura précédemment demandée :** Plan de compression acier et trois plaques de choc.
- **Aura demandée maintenant :** Un impact métallique bref et deux éclats évoquent le coup sur une armure. Niveaux actifs : 2,3.

## 256 — red_strike_gauntlet

- **Mécanique déclarée :** Gantelet Frappe Rouge : À mains nues, vos coups infligent +50 % de dégâts supplémentaires par niveau contre les cibles sans armure.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing frappant une cible nue avec impact rouge.
- **Motif demandé maintenant :** Un poing face à une tête sans casque distingue la cible sans armure. *Consigne exacte :* One thick gray Minecraft fist points right toward one bare blocky pale head with no helmet; a transparent gap separates the fist and head.
- **Limite :** La tête nue ne prouve pas à elle seule l’absence de toute armure.
- **Fil :** #F0C2BC → #F0C2BC (fil conservé) ; couverture #6A4948, contraste nominal 4.94 → 4.94.
- **Aura précédemment demandée :** Trait rouge diagonal et retour acier pâle.
- **Aura demandée maintenant :** Une fine frappe rouge part en diagonale et se termine par deux étincelles. Niveaux actifs : 2,3.

## 257 — tendon_break_gauntlet

- **Mécanique déclarée :** Gantelet Brise-Tendon : Les coups à mains nues estropient les cibles (Faiblesse + Lenteur).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Gantelet frappant une bande de tendon avec interruption violette.
- **Motif demandé maintenant :** Un poing et une jambe marquée symbolisent le coup qui affaiblit et ralentit. *Consigne exacte :* One thick gray Minecraft fist points right toward one upright blocky brown leg with a single broad red zigzag across its calf.
- **Limite :** La blessure est une métaphore : le jeu applique des effets, pas une fracture anatomique.
- **Fil :** #9989AD → #F2D2CB (rose de blessure contre gris violet) ; couverture #575262, contraste nominal 2.34 → 5.33.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 258 — bone_break_gauntlet

- **Mécanique déclarée :** Gantelet Brise-Os : Les coups à mains nues infligent +5 dégâts de fracture par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Gantelet frappant un grand os cassé.
- **Motif demandé maintenant :** Un poing et un os brisé évoquent les dégâts de fracture. *Consigne exacte :* One thick gray Minecraft fist points right toward one large white bone broken into two separate pieces.
- **Limite :** L’os cassé est symbolique : le code ajoute des dégâts, sans simuler de fracture.
- **Fil :** #A08BAD → #F0E3C4 (ivoire d’os contre gris acier) ; couverture #5F6065, contraste nominal 2.03 → 4.93.
- **Aura précédemment demandée :** Fissure ivoire fourchue et éclats de fracture.
- **Aura demandée maintenant :** Une fracture ivoire fourchue projette deux petits éclats. Niveaux actifs : 3,4,5.

## 259 — focused_punch_gauntlet

- **Mécanique déclarée :** Gantelet Poing Concentré : Les coups à mains nues en étant accroupi infligent le triple de dégâts.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing, cible et chevron d’accroupissement.
- **Motif demandé maintenant :** Un poing et une personne accroupie montrent la condition du coup concentré. *Consigne exacte :* One thick square gray fist fills the left half; one large dark-blue crouching blocky person fills the right half.
- **Limite :** Le triple de dégâts et la main vide ne sont pas chiffrés.
- **Fil :** #86AAAD → #E9E3CC (ivoire de gantelet contre acier sombre) ; couverture #555F69, contraste nominal 2.59 → 5.06.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 260 — straight_reach_gauntlet

- **Mécanique déclarée :** Gantelet Allonge : À mains nues, allonge vos directs (+1,5 bloc de portée par niveau) et ajoute +1,5 dégât par niveau.
- **Contrôle du code :** La description annonce +1,5 bloc de portée par niveau ; EquipmentExpansionHandler applique +0,75 bloc de portée aux entités et +0,5 aux blocs, tandis que le handler ajoute bien 1,5 dégât par niveau.
- **Motif précédemment demandé :** Gantelet sur une longue traînée droite.
- **Motif demandé maintenant :** Un poing et une flèche longue suggèrent l’allonge accrue. *Consigne exacte :* One thick square gray fist points right; one large pale-blue horizontal arrow points right separately in front of it.
- **Limite :** Le bonus précis de portée et de dégâts ne figure pas.
- **Fil :** #BDDFF0 → #BDDFF0 (fil conservé) ; couverture #4D6070, contraste nominal 4.65 → 4.65.
- **Aura précédemment demandée :** Long couloir de force bleu et couloir plus court.
- **Aura demandée maintenant :** Un long trait de force droit se distingue d’un court écho pour l’allonge. Niveaux actifs : 2,3.

## 261 — wing_chun_gauntlet

- **Mécanique déclarée :** Gantelet Wing Chun : Avec la main principale vide, confère continuellement Célérité selon le niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing vide et deux longs traits de vitesse.
- **Motif demandé maintenant :** Un poing vide et deux traits de cadence évoquent Célérité. *Consigne exacte :* One thick square gray fist points right; two short pale-gold speed strokes lie separately behind its cuff on the left.
- **Limite :** Le poing seul ne montre ni l’effet continu ni la main principale vide.
- **Fil :** #86A6AD → #F6DC9A (or de cadence contre acier bleu) ; couverture #56636A, contraste nominal 2.38 → 4.61.
- **Aura précédemment demandée :** Quatre traits de cadence en escalier avec lueur dorée.
- **Aura demandée maintenant :** Quatre traits alternés donnent une cadence martiale sans former un escalier plein. Niveaux actifs : 3,4,5.

## 262 — sprint_punch_gauntlet

- **Mécanique déclarée :** Gantelet Poing Sprinté : À mains nues, +1 dégât par niveau en sprintant.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Gantelet avec deux marques de vitesse orange.
- **Motif demandé maintenant :** Un poing et une traînée vers l’arrière évoquent le coup en sprint. *Consigne exacte :* One thick square gray fist points right; one broad orange speed streak extends separately behind its cuff.
- **Limite :** Le bonus de dégâts et la condition mains nues ne sont pas chiffrés.
- **Fil :** #AD8979 → #F7D1AD (cuivre de vitesse contre brun) ; couverture #665249, contraste nominal 2.31 → 5.12.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 263 — rock_breaking_gauntlet

- **Mécanique déclarée :** Gantelet Brise-Roche : À mains nues, vos coups brisent jusqu'à 6 blocs rocheux connectés d'un seul impact.
- **Contrôle du code :** Le minage groupé est déclenché lors de la destruction d’un bloc étiqueté minable à la pioche, main vide ; le symbole ne montre ni ce tag ni les six blocs.
- **Motif précédemment demandé :** Gantelet frappant un bloc de pierre fissuré.
- **Motif demandé maintenant :** Un poing frappe un bloc de roche fissuré : base commune aux deux gantelets de minage. *Consigne exacte :* One thick square gray Minecraft fist punches one broad gray stone block on its right; a single dark jagged crack divides the stone face.
- **Limite :** Le nombre de blocs connectés et la limite aux roches ne sont pas indiqués.
- **Fil :** #ADA388 → #E6DFC5 (pierre claire contre roche sombre) ; couverture #615B50, contraste nominal 2.68 → 5.04.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 264 — diamond_glow_gauntlet

- **Mécanique déclarée :** Gantelet Éclat de Diamant : À mains nues, vos coups brisent jusqu'à 16 blocs rocheux connectés dans un éclat lumineux.
- **Contrôle du code :** Le même mécanisme de destruction à main vide utilise une limite de 16 blocs et ajoute des particules lumineuses ; le motif est partagé avec Brise-Roche.
- **Motif précédemment demandé :** Même gantelet et bloc fissuré que Brise-Roche.
- **Motif demandé maintenant :** Le même poing et la même pierre que Brise-Roche forment la base ; le palier diamant garde ses couleurs, dimensions et son aura cristalline. *Consigne exacte :* One thick square gray Minecraft fist punches one broad gray stone block on its right; a single dark jagged crack divides the stone face.
- **Limite :** Le nombre de blocs et l’éclat diamant ne sont pas dessinés sur la base commune.
- **Fil :** #ABE4F0 → #ABE4F0 (fil conservé) ; couverture #3C6570, contraste nominal 4.59 → 4.59.
- **Aura précédemment demandée :** Front de fracture cyan en trois plans de cristal.
- **Aura demandée maintenant :** Trois éclats diamant cyan rayonnent depuis une fracture de roche. Niveaux actifs : 1.

## 265 — blaze_battle

- **Mécanique déclarée :** Combat Enflammé : Tant que vous êtes en feu, vos attaques infligent +20 % de dégâts par niveau et enflamment la cible.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Épée entourée de deux flammes et d’un impact.
- **Motif demandé maintenant :** Une épée et une flamme figurent le combat lorsque le porteur brûle. *Consigne exacte :* One thick silver Minecraft sword stands at left; one large orange flame with two broad tips rises separately at right.
- **Limite :** Le feu sur la cible et le bonus par niveau restent implicites.
- **Fil :** #F0BFA9 → #F0BFA9 (fil conservé) ; couverture #70473A, contraste nominal 4.80 → 4.80.
- **Aura précédemment demandée :** Entaille de flamme orange et traîne de braises.
- **Aura demandée maintenant :** Une entaille de feu diagonale avec deux pointes évoque l’attaque enflammée. Niveaux actifs : 3,4,5.

## 266 — blaze_repulsion_heart

- **Mécanique déclarée :** Cœur de Répulsion du Blaze : Renvoie une partie des dégâts de mêlée aux assaillants et les enflamme à l'impact.
- **Contrôle du code :** Le renvoi et l’embrasement du handler demandent notamment un coup supérieur à 5 % des PV maximaux et une source vivante.
- **Motif précédemment demandé :** Cœur enflammé avec deux marques de renvoi.
- **Motif demandé maintenant :** Un cœur de feu et une flèche sortante évoquent la riposte incendiaire. *Consigne exacte :* One large red-orange heart fills the left half; one broad orange arrow points outward to the right.
- **Limite :** Le renvoi d’une fraction des dégâts et l’embrasement ne sont pas distingués.
- **Fil :** #F0ACA2 → #F0ACA2 (fil conservé) ; couverture #743F36, contraste nominal 4.44 → 4.44.
- **Aura précédemment demandée :** Deux ailes de pression rouge-or et petites flammes.
- **Aura demandée maintenant :** Deux poussées de feu opposées expriment la riposte du cœur. Niveaux actifs : 1.

## 267 — scorching_bath

- **Mécanique déclarée :** Bain Brûlant : Rester dans le feu vous soigne régulièrement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Flamme entourant une petite croix de soin.
- **Motif demandé maintenant :** Une flamme et une croix verte montrent le soin lorsqu’on reste dans le feu. *Consigne exacte :* One large orange flame fills the left half; one large green healing plus sign stands separately at right.
- **Limite :** Le caractère périodique et la condition de rester dans le feu ne sont pas figurés.
- **Fil :** #F0C2A8 → #F0C2A8 (fil conservé) ; couverture #71483A, contraste nominal 4.83 → 4.83.
- **Aura précédemment demandée :** Nappe de chaleur ambrée et langues de feu.
- **Aura demandée maintenant :** Une chaleur basse, une flamme courbe et une lueur verte évoquent le soin dans le feu. Niveaux actifs : 3,4,5,6,7,8,9,10.

## 268 — fire_devour

- **Mécanique déclarée :** Dévoreur de Feu : Lorsque vous prenez feu, éteint immédiatement les flammes et restaure 1 point de faim par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouche carrée se refermant sur une flamme.
- **Motif demandé maintenant :** Une flamme barrée et un pilon montrent l’extinction contre de la faim restaurée. *Consigne exacte :* One large orange flame sits on the left with one thick dark slash crossing it out; one brown food drumstick with a white bone stands separately on the right.
- **Limite :** Le déclenchement lorsqu’on prend feu et le nombre de points ne sont pas visibles.
- **Fil :** #F0BCAE → #F0BCAE (fil conservé) ; couverture #6B493C, contraste nominal 4.73 → 4.73.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 269 — burning_heart

- **Mécanique déclarée :** Cœur Brûlant : Subir un coup vous enflamme pendant 5 s par niveau, activant immédiatement vos bonus liés au feu.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cœur rouge d’où montent trois flammes.
- **Motif demandé maintenant :** Un cœur blessé et une flamme évoquent l’embrasement quand on subit un coup. *Consigne exacte :* One large red heart has one broad black damage crack; one orange flame rises separately on its right.
- **Limite :** La durée de feu et les autres bonus ne sont pas montrés.
- **Fil :** #F0ACA9 → #F0ACA9 (fil conservé) ; couverture #703F3A, contraste nominal 4.54 → 4.54.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 270 — fire_shell

- **Mécanique déclarée :** Carapace de Feu : Tant que vous brûlez, vous subissez 25 % de dégâts en moins par niveau.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier dans une enveloppe de feu ouverte.
- **Motif demandé maintenant :** Un bouclier et une flamme montrent la protection liée au feu. *Consigne exacte :* One broad silver shield fills the left half; one large orange flame rises separately on the right.
- **Limite :** La nécessité que le porteur brûle et le pourcentage ne sont pas explicites.
- **Fil :** #AD7E60 → #FFD69E (or de flamme contre brun) ; couverture #694638, contraste nominal 2.34 → 6.06.
- **Aura précédemment demandée :** Mur de flammes replié en trois plaques.
- **Aura demandée maintenant :** Deux langues de feu latérales forment une protection ouverte, sans paroi carrée. Niveaux actifs : 2,3.

## 271 — blazing_rage

- **Mécanique déclarée :** Rage Enflammée : Tant que vous brûlez, confère +12 % de dégâts de mêlée, de vitesse de sprint et de Célérité par niveau.
- **Contrôle du code :** Le handler ajoute +8 % de vitesse de sprint par niveau et, à l’impact, des dégâts de feu aux monstres proches ; la description annonce +12 % de dégâts et de vitesse. Le comportement effectif reste à tester.
- **Motif précédemment demandé :** Poing avec trois flammes et noyau rouge.
- **Motif demandé maintenant :** Un poing et une flamme évoquent la puissance en état de brûlure. *Consigne exacte :* One thick gray Minecraft fist points right; one large orange flame rises separately on its left.
- **Limite :** La vitesse de sprint et Célérité ne sont pas montrées.
- **Fil :** #F0B29C → #F0B29C (fil conservé) ; couverture #713A2F, contraste nominal 4.92 → 4.92.
- **Aura précédemment demandée :** Trois rubans de feu parallèles et étincelles.
- **Aura demandée maintenant :** Trois traînées de feu ascendantes expriment la vitesse de la rage. Niveaux actifs : 2,3.

## 272 — meat_armor

- **Mécanique déclarée :** Armure de Viande : Tant que vous êtes rassasié (faim >=12), régénère périodiquement jusqu'à 3 cœurs d'Absorption charnelle.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pilon et cœur d’absorption doré.
- **Motif demandé maintenant :** Un pilon et un cœur d’absorption doré représentent la réserve liée à la faim. *Consigne exacte :* One brown food drumstick with a white bone fills the left half; one large golden absorption heart fills the right half.
- **Limite :** Le seuil de satiété et les trois cœurs maximum ne sont pas chiffrés.
- **Fil :** #F0AFAB → #F0AFAB (fil conservé) ; couverture #71413D, contraste nominal 4.52 → 4.52.
- **Aura précédemment demandée :** Trois plaques rouge chair et petite pulsation.
- **Aura demandée maintenant :** Deux pulsations charnelles et dorées suggèrent l’absorption. Niveaux actifs : 3,4,5.

## 273 — veteran_of_a_hundred_battles

- **Mécanique déclarée :** Vétéran de Cent Batailles : Chaque élimination octroie de l'Absorption et forge jusqu'à 20 % de réduction de dégâts.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier entaillé avec trois petits traits de décompte.
- **Motif demandé maintenant :** Un bouclier entamé et un cœur doré évoquent la défense et l’absorption accumulées. *Consigne exacte :* One broad gray shield with one dark notch stands at left; one large golden absorption heart stands separately at right.
- **Limite :** Les éliminations nécessaires et le plafond ne sont pas représentés.
- **Fil :** #ADA48B → #F4E4BC (or de vétéran contre gris sombre) ; couverture #514F47, contraste nominal 3.31 → 6.51.
- **Aura précédemment demandée :** Trois plaques de bouclier brisées empilées.
- **Aura demandée maintenant :** Trois arcs de garde ébréchés évoquent la protection acquise au combat. Niveaux actifs : 3,4,5.

## 274 — tempered_body

- **Mécanique déclarée :** Corps Trempé : Réduit tous les dégâts subis de 8 % par niveau (avec 20 % de réduction supplémentaire contre le feu).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse d’acier avec barre de chaleur orange.
- **Motif demandé maintenant :** Une cuirasse d’acier et une flamme résument la résistance générale et au feu. *Consigne exacte :* One broad dark-steel chestplate faces forward at left; one large orange flame rises separately at right.
- **Limite :** Le bonus de résistance générale et celui contre le feu ne sont pas séparés.
- **Fil :** #AD9A8B → #F2D8B2 (ambre de forge contre acier sombre) ; couverture #514B48, contraste nominal 3.17 → 6.22.
- **Aura précédemment demandée :** Coude d’acier avec veine de chaleur ambrée.
- **Aura demandée maintenant :** Un arc d’acier et une veine de chaleur évoquent le corps trempé. Niveaux actifs : 2,3.

## 275 — gluttony

- **Mécanique déclarée :** Gloutonnerie : Manger octroie Régénération et Absorption ; l'estomac plein (>=16), vous subissez 12 % de dégâts en moins.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouche ouverte mordant une pomme.
- **Motif demandé maintenant :** Une pomme et une croix verte évoquent le soin après avoir mangé. *Consigne exacte :* One large red apple with a short green leaf fills the left half; one large green healing plus sign fills the right half.
- **Limite :** L’absorption et la résistance à faim élevée ne sont pas montrées.
- **Fil :** #F0B6AC → #F0B6AC (fil conservé) ; couverture #694239, contraste nominal 4.92 → 4.92.
- **Aura précédemment demandée :** Arc de repas ambré, miettes et croix de soin.
- **Aura demandée maintenant :** Une pulsation verte et deux reflets dorés évoquent les effets après le repas. Niveaux actifs : 3,4,5.

## 276 — sturdy_brute

- **Mécanique déclarée :** Brute Solide : Ajoute des dégâts de mêlée fixes proportionnels à vos PV maximaux au-dessus de 10 cœurs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Poing de fer devant un cœur rouge.
- **Motif demandé maintenant :** Un cœur et un poing évoquent les dégâts basés sur les points de vie maximaux. *Consigne exacte :* One large red Minecraft heart fills the left half; one thick square gray fist points right on the right half.
- **Limite :** Le seuil de dix cœurs et le fait qu’il s’agisse de vie maximale restent implicites.
- **Fil :** #AD787B → #F2CEC6 (rose du cœur contre brun rouge) ; couverture #604446, contraste nominal 2.38 → 5.98.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 277 — steel_body

- **Mécanique déclarée :** Corps d'Acier : Réduit les dégâts subis de 1 % par point de vie maximal au-dessus de 10 cœurs (jusqu'à 80 %).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse argentée et cœur avec petite marque de protection.
- **Motif demandé maintenant :** Une cuirasse et un cœur représentent la protection liée aux points de vie maximaux. *Consigne exacte :* One broad silver chestplate fills the left half; one large red Minecraft heart fills the right half.
- **Limite :** La formule, le plafond et la notion de maximum ne sont pas visibles.
- **Fil :** #86A3AD → #F2D9D6 (rouge pâle du cœur contre bleu acier) ; couverture #4E5960, contraste nominal 2.69 → 5.36.
- **Aura précédemment demandée :** Quatre panneaux d’acier rectangulaires empilés.
- **Aura demandée maintenant :** Deux traits d’acier parallèles et une lueur suggèrent la solidité. Niveaux actifs : 1.

## 278 — corpulent

- **Mécanique déclarée :** Corpulent : Ajoute +2 Armure, anti-recul, -25 % explosions et Absorption hors combat.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Cuirasse massive et bombée avec deux appuis latéraux.
- **Motif demandé maintenant :** Une cuirasse large évoque le corps massif et l’armure. *Consigne exacte :* One broad, rounded-square gray chestplate faces forward with extra-wide shoulders and a thick dark belt.
- **Limite :** L’anti-recul, la protection contre les explosions et l’absorption hors combat ne sont pas distingués.
- **Fil :** #AD977A → #EEDAB3 (or d’absorption contre brun acier) ; couverture #625447, contraste nominal 2.60 → 5.32.
- **Aura précédemment demandée :** Trois appuis rectangulaires de compression.
- **Aura demandée maintenant :** Un arc de pression bas et deux appuis évoquent la stabilité du corps massif. Niveaux actifs : 1.

## 279 — shelter

- **Mécanique déclarée :** Abri : En étant accroupi, au sol et immobile, renouvelle Régénération.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Personnage accroupi, croix verte et petit trait d’immobilité.
- **Motif demandé maintenant :** Une personne accroupie et une croix verte représentent la régénération. *Consigne exacte :* One large dark-blue blocky player crouches on the left; one large green healing plus sign stands separately on the right.
- **Limite :** L’immobilité et le contact avec le sol ne sont pas explicités.
- **Fil :** #8EAD80 → #E4F0D6 (vert de soin clair contre vert de repos) ; couverture #52624B, contraste nominal 2.63 → 5.53.
- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.

## 280 — campfire_heal

- **Mécanique déclarée :** Soin du Feu de Camp : Régénère passivement 1 PV (0,5 cœur) par niveau chaque seconde.
- **Contrôle du code :** Le handler soigne chaque seconde sans rechercher de feu de camp ; il émet néanmoins périodiquement une particule de fumée de feu de camp.
- **Motif précédemment demandé :** Cœur à croix de soin et pulsation dorée, sans feu de camp.
- **Motif demandé maintenant :** Un cœur et une croix verte représentent le soin passif, sans feu de camp inventé. *Consigne exacte :* One large red Minecraft heart fills the left half; one large green healing plus sign fills the right half.
- **Limite :** La fréquence et le niveau ne sont pas représentés.
- **Fil :** #AD7D62 → #D8EFDC (vert de soin contre brun, sans suggérer un feu obligatoire) ; couverture #654A37, contraste nominal 2.27 → 6.68.
- **Aura précédemment demandée :** Lit de braises, chaleur ambrée et particules vertes.
- **Aura demandée maintenant :** Une pulsation de soin sans flamme corrige l’ancien effet de feu de camp non requis par la mécanique. Niveaux actifs : 1.

## 281 — focused_steadiness

- **Mécanique déclarée :** Constance Concentrée : Confère Résistance en étant accroupi ; les niveaux augmentent sa puissance.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Bouclier au-dessus d’un petit personnage accroupi.
- **Motif demandé maintenant :** Un bouclier et une personne accroupie représentent Résistance en position accroupie. *Consigne exacte :* One broad gray shield fills the left half; one large dark-blue blocky crouching player fills the right half.
- **Limite :** La puissance liée au niveau n’est pas visible.
- **Fil :** #7FAAAD → #E9E2C8 (ivoire du bouclier contre bleu-vert) ; couverture #495D60, contraste nominal 2.74 → 5.36.
- **Aura précédemment demandée :** Deux bandes horizontales et un appui vertical.
- **Aura demandée maintenant :** Un trait bas immobile et une lueur verte évoquent la constance. Niveaux actifs : 2,3.

## 282 — magma_walker

- **Mécanique déclarée :** Marcheur du Magma : Confère Résistance au Feu et forme un tapis temporaire de Blocs de Magma 3×3 sur la lave.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur trois blocs de magma.
- **Motif demandé maintenant :** Une botte sur un bloc de magma évoque la marche sur lave. *Consigne exacte :* One thick gray Minecraft boot stands above one dark magma block with one broad orange crack.
- **Limite :** La surface 3 × 3, son caractère temporaire et Résistance au feu restent implicites.
- **Fil :** #AD8368 → #F9D19A (magma clair contre brun roche) ; couverture #62443A, contraste nominal 2.59 → 6.07.
- **Aura précédemment demandée :** Trois plaques de croûte à fissures de magma et goutte.
- **Aura demandée maintenant :** Une croûte basse à fissures orange évoque le tapis de magma. Niveaux actifs : 1.

## 283 — meteor_stomp

- **Mécanique déclarée :** Écrasement Météore : Convertit votre chute en onde sismique écrasant les ennemis proches et amortit l'impact.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte frappant une dalle fissurée avec traînée de feu.
- **Motif demandé maintenant :** Une botte frappe une dalle fissurée pour le choc d’atterrissage. *Consigne exacte :* One thick gray Minecraft boot lands on one broad cracked gray stone slab; one large orange impact wedge projects sideways.
- **Limite :** L’amortissement de la chute et les ennemis proches ne sont pas figurés.
- **Fil :** #AD877A → #F4D1B5 (poussière de roche contre brun impact) ; couverture #5D4743, contraste nominal 2.67 → 5.98.
- **Aura précédemment demandée :** Traînée de chute cuivrée et éclats horizontaux.
- **Aura demandée maintenant :** Une descente cuivrée se termine par deux éclats de choc au sol. Niveaux actifs : 1.

## 284 — cloud_stride

- **Mécanique déclarée :** Foulée des Nuages : En haute altitude (Y ≥ 160), condense l'air sous vos pas pour marcher librement parmi les nuages.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur une plateforme nuageuse à trois lobes.
- **Motif demandé maintenant :** Une botte sur un nuage représente la marche en haute altitude. *Consigne exacte :* One thick gray Minecraft boot stands above one pale-blue cloud with three broad blocky lobes.
- **Limite :** Le seuil Y ≥ 160 et la génération d’air sous les pas ne sont pas chiffrés.
- **Fil :** #BCE2F0 → #BCE2F0 (fil conservé) ; couverture #526979, contraste nominal 4.18 → 4.18.
- **Aura précédemment demandée :** Long banc de nuage et deux bandes de brume.
- **Aura demandée maintenant :** Un banc de nuages léger se dissipe sous les pas. Niveaux actifs : 1.

## 285 — basic_lightness

- **Mécanique déclarée :** Légèreté Basique : Ralentit sensiblement votre descente dans les airs et réduit les dégâts d'atterrissage.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte, plume et flèche descendante.
- **Motif demandé maintenant :** Une botte et une plume descendante constituent la base commune de légèreté. *Consigne exacte :* One thick gray Minecraft boot floats at left; one large pale feather points downward on the right with a transparent gap.
- **Limite :** Le niveau de réduction des dégâts de chute n’est pas indiqué sur cette base.
- **Fil :** #BFE6F0 → #BFE6F0 (fil conservé) ; couverture #5A7180, contraste nominal 3.84 → 3.84.
- **Aura précédemment demandée :** Courant en plume descendant et petites facettes.
- **Aura demandée maintenant :** Un petit souffle en plume descend doucement pour la légèreté de base. Niveaux actifs : 3,4,5.

## 286 — lightness

- **Mécanique déclarée :** Légèreté : Vous fait planer doucement sans aucun dégât de chute (maintenez Accroupi pour descendre normalement).
- **Contrôle du code :** En chute contrôlée sans accroupissement, la physique remet la distance de chute à zéro ; le traitement de dégâts résiduels applique en outre une réduction de 30 % par niveau. Il ne faut pas déduire une immunité dans toutes les situations du seul prompt.
- **Motif précédemment demandé :** Même botte, plume et flèche que Légèreté Basique.
- **Motif demandé maintenant :** La même botte et la même plume que Légèreté Basique forment la base, avec les couleurs, dimensions et l’aura de plané du palier supérieur. *Consigne exacte :* One thick gray Minecraft boot floats at left; one large pale feather points downward on the right with a transparent gap.
- **Limite :** La commande d’accroupissement et les différences exactes de dégâts ne sont pas dessinées.
- **Fil :** #A8D8F0 → #A8D8F0 (fil conservé) ; couverture #39596F, contraste nominal 4.85 → 4.85.
- **Aura précédemment demandée :** Grande aile d’air diagonale à trois plumes.
- **Aura demandée maintenant :** Deux courants de plume plus étendus évoquent le plané du palier supérieur. Niveaux actifs : 3,4,5.

## 287 — basic_swiftness

- **Mécanique déclarée :** Vélocité Instable : Augmente votre vitesse de déplacement de +3 % par niveau lorsque vous sprintez.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte épaisse inclinée avec deux encoches de vent.
- **Motif demandé maintenant :** Une botte et une traînée horizontale constituent la base commune de vélocité. *Consigne exacte :* One thick gray Minecraft boot faces right; one broad pale-cyan horizontal speed streak extends separately behind its heel.
- **Limite :** Le bonus de sprint propre à chaque palier ne se lit pas sur la base.
- **Fil :** #DDF0CB → #DDF0CB (fil conservé) ; couverture #626D57, contraste nominal 4.53 → 4.53.
- **Aura précédemment demandée :** Trois petits traits de vent horizontaux.
- **Aura demandée maintenant :** Trois courts traits de vent indiquent le sprint de base. Niveaux actifs : 2,3.

## 288 — swiftness

- **Mécanique déclarée :** Vélocité : Augmente votre vitesse de sprint de +6,5 % par niveau dans un sillage de vent.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Même botte et encoches que Vélocité Instable.
- **Motif demandé maintenant :** La même botte et la même traînée que Vélocité Instable forment la base, avec couleurs, dimensions et sillage propres. *Consigne exacte :* One thick gray Minecraft boot faces right; one broad pale-cyan horizontal speed streak extends separately behind its heel.
- **Limite :** Le bonus de sprint de ce palier ne se lit pas sur la base commune.
- **Fil :** #A6E2F0 → #A6E2F0 (fil conservé) ; couverture #395F72, contraste nominal 4.83 → 4.83.
- **Aura précédemment demandée :** Deux longs rubans cyan et un trait de vitesse.
- **Aura demandée maintenant :** Deux longues traînées cyan ouvertes accentuent la vélocité supérieure. Niveaux actifs : 2,3.

## 289 — rapid_drop_stop

- **Mécanique déclarée :** Frein de Chute : Maintenir S'accroupir en l'air accélère votre plongeon puis freine automatiquement juste avant l'impact au sol.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte descendante au-dessus d’une barre et flèche vers le bas.
- **Motif demandé maintenant :** Une botte descendante et une barre d’air représentent le frein avant l’impact. *Consigne exacte :* One thick gray Minecraft boot points downward above one broad pale-blue horizontal air-brake bar.
- **Limite :** La plongée volontaire et l’accroupissement ne sont pas dessinés.
- **Fil :** #C0E2F0 → #C0E2F0 (fil conservé) ; couverture #526873, contraste nominal 4.29 → 4.29.
- **Aura précédemment demandée :** Colonne descendante, plateforme d’air et deux volutes montantes.
- **Aura demandée maintenant :** Une descente d’air s’arrête sur une ride de frein et deux petits rebonds. Niveaux actifs : 1.

## 290 — twenty_fourth_blessing

- **Mécanique déclarée :** Vingt-Quatrième Bénédiction : Réduit les chutes de 55 % et vous garde à 1 cœur sur chute fatale avec Régénération.
- **Contrôle du code :** Le handler réduit d’abord le montant de chute et cherche à laisser 2 PV, mais ne remonte pas une vie déjà inférieure à 2 PV ; d’autres modificateurs peuvent encore intervenir.
- **Motif précédemment demandé :** Plume en diagonale sur un bouclier à petit cœur.
- **Motif demandé maintenant :** Un cœur presque vide et une plume évoquent le sauvetage après une chute fatale. *Consigne exacte :* One large red heart with only its lowest quarter filled sits at left; one large pale feather stands separately at right.
- **Limite :** Le seuil d’un cœur, la régénération et la réduction de chute ne sont pas distingués.
- **Fil :** #AD8BA6 → #F5D4DA (rose de cœur sur prune) ; couverture #655A65, contraste nominal 2.19 → 4.78.
- **Aura précédemment demandée :** Berceau rose en U avec petit cœur.
- **Aura demandée maintenant :** Un arc rose ouvert et une lueur verte évoquent le sauvetage de justesse. Niveaux actifs : 1.

## 291 — air_walk

- **Mécanique déclarée :** Marche Aérienne : Vous contrôlez l'air sous vos pieds pour voyager librement dans les airs (Saut : monter, Accroupi : plonger).
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Deux bottes sur trois plateformes aériennes.
- **Motif demandé maintenant :** Une botte et deux marches flottantes évoquent le déplacement aérien. *Consigne exacte :* One thick gray Minecraft boot steps right above two separated pale-blue floating rectangular air steps.
- **Limite :** Les commandes de montée et de plongée ne sont pas dessinées.
- **Fil :** #B2D3F0 → #B2D3F0 (fil conservé) ; couverture #49647A, contraste nominal 3.98 → 3.98.
- **Aura précédemment demandée :** Quatre marches aériennes rectangulaires montantes.
- **Aura demandée maintenant :** Trois traits aériens ascendants suggèrent la marche dans l’air sans gros blocs. Niveaux actifs : 1.

## 292 — aerial_cushion_step

- **Mécanique déclarée :** Pas d'Amorti Aérien : Après plus de 3 blocs de chute, condense brièvement l'air sous vos pieds pour stopper votre chute.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur un coussin d’air à deux couches.
- **Motif demandé maintenant :** Une botte et un coussin d’air représentent l’arrêt d’une chute. *Consigne exacte :* One thick gray Minecraft boot lands above one broad pale-cyan cushion with two rounded pixel lobes; a clear gap remains beneath the sole.
- **Limite :** Le seuil de plus de trois blocs et la courte durée restent implicites.
- **Fil :** #BEDFF0 → #BEDFF0 (fil conservé) ; couverture #597180, contraste nominal 3.66 → 3.66.
- **Aura précédemment demandée :** Deux coussins d’air aplatis et petit souffle.
- **Aura demandée maintenant :** Une ride d’air écrasée au centre amortit la chute. Niveaux actifs : 1.

## 293 — panic_escape

- **Mécanique déclarée :** Fuite Paniquée : Encaisser un coup déclenche immédiatement une poussée de Vitesse pendant 2,5 secondes.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte passant au-dessus d’un impact avec trois traits de vitesse.
- **Motif demandé maintenant :** Une botte et une traînée de fuite représentent la poussée de vitesse. *Consigne exacte :* One thick gray Minecraft boot faces right; one broad red-orange speed streak extends behind its heel.
- **Limite :** Le coup reçu comme déclencheur et les 2,5 secondes ne sont pas visibles.
- **Fil :** #F0CACA → #F0CACA (fil conservé) ; couverture #6A5554, contraste nominal 4.61 → 4.61.
- **Aura précédemment demandée :** Impact rouge et deux traînées de fuite pêche.
- **Aura demandée maintenant :** Un choc rouge déclenche deux traînées de fuite couleur pêche. Niveaux actifs : 2,3.

## 294 — last_stand_escape

- **Mécanique déclarée :** Échappée du Dernier Recours : Sous 25 % PV : +25 % vitesse, purge Lenteur et déclenche une Invisibilité d'urgence.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sortant d’un bouclier brisé et silhouette en train de disparaître.
- **Motif demandé maintenant :** Une botte et une image qui s’efface évoquent la fuite avec invisibilité. *Consigne exacte :* One thick gray Minecraft boot points right; one pale translucent boot-shaped afterimage sits separately behind it on the left.
- **Limite :** Le seuil de vie, le bonus de vitesse et la suppression de Lenteur ne sont pas représentés.
- **Fil :** #917FAD → #E4D7EF (lavande d’invisibilité contre violet sombre) ; couverture #554B63, contraste nominal 2.27 → 5.93.
- **Aura précédemment demandée :** Bande lavande se brisant en trois empreintes transparentes.
- **Aura demandée maintenant :** Une traînée lavande se dissipe progressivement pour l’invisibilité d’urgence. Niveaux actifs : 1.

## 295 — oxygen_sprint

- **Mécanique déclarée :** Sprint Oxygéné : Augmente votre vitesse de sprint lorsque votre réserve d'air est pleine et accélère votre nage sous l'eau.
- **Contrôle du code :** Le bonus de sprint du handler commence à 270 points d’air, pas seulement à la réserve strictement pleine ; la nage accélérée consomme aussi de l’air dans la branche correspondante.
- **Motif précédemment demandé :** Botte sur une bulle et deux lignes de propulsion.
- **Motif demandé maintenant :** Une botte et une bulle évoquent la vitesse liée à la réserve d’air. *Consigne exacte :* One thick gray Minecraft boot faces right on the left half; one large pale-cyan air bubble sits separately on the right.
- **Limite :** La réserve pleine, le sprint et le bonus de nage ne sont pas distingués.
- **Fil :** #ABEDF0 → #ABEDF0 (fil conservé) ; couverture #3D6971, contraste nominal 4.66 → 4.66.
- **Aura précédemment demandée :** Deux sillages d’eau turquoise et trois bulles.
- **Aura demandée maintenant :** Un sillage turquoise et trois bulles évoquent air plein et nage rapide. Niveaux actifs : 1.

## 296 — hypoxia_haste

- **Mécanique déclarée :** Célérité d'Hypoxie : Sous l'eau, en apnée ou sous la couche Y=16, confère Célérité et un bonus de vitesse de déplacement.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Pioche traversant une bulle à moitié sombre et traits de vitesse.
- **Motif demandé maintenant :** Une pioche et une bulle presque vide évoquent Célérité en manque d’air. *Consigne exacte :* One thick gray Minecraft pickaxe leans diagonally on the left; one blue air bubble with only its lower quarter filled sits separately on the right.
- **Limite :** La condition souterraine sous Y=16 et le bonus de déplacement ne sont pas montrés.
- **Fil :** #729EAD → #DFEBCB (ivoire d’air faible contre bleu sombre) ; couverture #465D69, contraste nominal 2.38 → 5.57.
- **Aura précédemment demandée :** Trois panneaux miniers vert sombre, bulles et trait de vitesse.
- **Aura demandée maintenant :** Deux bulles qui s’effacent et un trait doré évoquent la célérité en hypoxie. Niveaux actifs : 2,3.

## 297 — stinky_feet

- **Mécanique déclarée :** Pieds Malodorants : Émet chaque seconde un nuage toxique qui empoisonne les monstres dans un rayon de 3 blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur trois vapeurs et petit os croisé.
- **Motif demandé maintenant :** Une botte au-dessus d’un nuage vert constitue la base commune des pieds malodorants. *Consigne exacte :* One thick gray Minecraft boot floats above one green toxic vapor cloud with three broad pixel lobes and a transparent hole.
- **Limite :** La différence entre Poison et Poison II avec Lenteur ne figure pas sur la base.
- **Fil :** #9FAD74 → #E5E5B1 (jaune-vert du poison sur olive foncé) ; couverture #596444, contraste nominal 2.61 → 4.86.
- **Aura précédemment demandée :** Vapeur olive basse à deux volutes et particules.
- **Aura demandée maintenant :** Deux volutes poreuses et des particules évoquent le poison de base. Niveaux actifs : 2,3.

## 298 — super_stinky_feet

- **Mécanique déclarée :** Pieds Super Malodorants : Inflige chaque seconde Poison II et Lenteur à tous les monstres dans un rayon de 5 blocs.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Même botte à vapeurs que Pieds Malodorants.
- **Motif demandé maintenant :** La même botte et le même nuage que Pieds Malodorants forment la base, avec couleurs, dimensions et vapeur plus ample propres. *Consigne exacte :* One thick gray Minecraft boot floats above one green toxic vapor cloud with three broad pixel lobes and a transparent hole.
- **Limite :** Poison II, Lenteur et les rayons ne sont pas explicités sur la base commune.
- **Fil :** #87AD62 → #E7E9B5 (jaune acide du poison sur vert sombre) ; couverture #4C6034, contraste nominal 2.70 → 5.52.
- **Aura précédemment demandée :** Banc de vapeur vert dense avec deux chevrons descendants.
- **Aura demandée maintenant :** Un nuage toxique plus large et poreux distingue le palier supérieur. Niveaux actifs : 2,3.

## 299 — air_hover

- **Mécanique déclarée :** Sustentation Aérienne : Maintenir S'accroupir dans les airs fige votre vitesse verticale et vous maintient en vol stationnaire.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte flottant au-dessus de deux barres et signe pause.
- **Motif demandé maintenant :** Une botte suspendue au-dessus de deux barres d’air évoque le vol stationnaire. *Consigne exacte :* One thick gray Minecraft boot floats above two short pale-blue horizontal air bars; keep a transparent gap under its sole.
- **Limite :** La commande accroupie et l’annulation de vitesse verticale ne sont pas explicitées.
- **Fil :** #BDE2F0 → #BDE2F0 (fil conservé) ; couverture #526B78, contraste nominal 4.10 → 4.10.
- **Aura précédemment demandée :** Trois barres d’air empilées et petite équerre.
- **Aura demandée maintenant :** Trois traits d’air suspendus à différentes hauteurs suggèrent le stationnement. Niveaux actifs : 1.

## 300 — crash_landing

- **Mécanique déclarée :** Atterrissage Brutal : Alourdit brutalement vos réceptions au sol et multiplie vos dégâts de chute par 2,4.
- **Contrôle du code :** Description de langue utilisée ; aucun écart particulier affirmé ici.
- **Motif précédemment demandé :** Botte sur sol brisé avec flèche rouge descendante.
- **Motif demandé maintenant :** Une botte, un sol fissuré et une flèche descendante montrent la chute dangereuse. *Consigne exacte :* One thick gray Minecraft boot lands on one wide cracked stone slab; one broad red downward arrow points at the boot from above.
- **Limite :** Le multiplicateur 2,4 des dégâts n’est pas chiffré.
- **Fil :** #AD7374 → #F4D0BE (poussière claire contre rouge sombre) ; couverture #654447, contraste nominal 2.22 → 5.91.
- **Aura précédemment demandée :** Colonne rouge descendante, fracture et trois dalles.
- **Aura demandée maintenant :** Une chute rouge frappe une fissure et soulève deux nuages de poussière. Niveaux actifs : 1.
