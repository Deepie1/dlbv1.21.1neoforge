# Revue complète — lot 15

Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_29.csv`.

Les 29 enchantements ont chacun leur générateur de motif propre dans la source. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.

## 421 — monster_fishing

- **Mécanique déclarée :** Pêche aux Monstres : Les prises réussies peuvent faire apparaître une créature aquatique vivante.
- **Contrôle du code :** Le handler fait apparaître un calmar au niveau I, puis un Noyé ou un Gardien à partir du niveau II dans cette branche ; l’image ne montre que le calmar.
- **Motif précédemment demandé :** Canne complète remontant un calmar avec eau et grande flèche.
- **Motif demandé maintenant :** Un hameçon et un calmar vivant remplacent la canne, l’eau et la flèche surchargées. *Consigne exacte :* One thick silver Minecraft fishing hook hangs from a short pale line, with a clearly visible square-stepped curved point. The hook lifts one large blocky dark-blue squid by its upper body; the squid has two pale square eyes and four broad hanging tentacles.
- **Limite :** Les niveaux supérieurs peuvent aussi faire apparaître un Noyé ou un Gardien ; le calmar seul ne le montre pas.
- **Fil :** #BCE9F2 → #B9F2B4 (vert pâle de créature marine sur bleu profond) ; couverture #17526D, contraste nominal 6.52 → 6.66.
- **Aura précédemment demandée :** Calmar sur hameçon au-dessus d’eau et trois bulles.
- **Aura demandée maintenant :** Un courant marin soulève quatre volutes rappelant les tentacules et trois bulles : pêche d’une créature. Niveaux actifs : 1,2,3.

## 422 — curse_of_false_bite

- **Mécanique déclarée :** Malédiction de la Fausse Morsure : 12 % de chance par niveau qu’une touche normale ne donne aucun butin.
- **Contrôle du code :** Le handler annule la prise sur un tirage de 12 % par niveau plafonné à 90 %, use la canne et joue un son ; aucune prise n’a été simulée.
- **Motif précédemment demandé :** Canne, éclaboussure, case vide et poisson barré.
- **Motif demandé maintenant :** Un hameçon vide et un poisson barré rendent la fausse prise explicite. *Consigne exacte :* One thick silver Minecraft fishing hook hangs from a short pale line, with a clearly visible square-stepped curved point. The hook hangs empty on the left; one large pale-blue fish silhouette on the right is crossed by one thick red diagonal cancellation bar.
- **Limite :** La probabilité, le fait qu’une touche ait eu lieu et l’usure ne sont pas chiffrés.
- **Fil :** #DEB5E6 → #FBC5BA (rose de fausse touche sur violet) ; couverture #4C315F, contraste nominal 6.20 → 7.22.
- **Aura précédemment demandée :** Éclaboussure, flotteur, carré vide et barre d’annulation.
- **Aura demandée maintenant :** Deux rides annoncent une touche, interrompue par un trait rouge autour d’un centre vide. Niveaux actifs : 1,2,3.

## 423 — curse_of_the_abyss

- **Mécanique déclarée :** Malédiction de l’Abysse : Chaque prise de pêche a une chance croissante avec le niveau de faire surgir un Noyé ou un Gardien hostile.
- **Contrôle du code :** Le handler crée un Noyé ou un Gardien selon une probabilité 6 × niveau + 2 %, plafonnée à 60 %.
- **Motif précédemment demandé :** Canne relevant une tête de Noyé avec avertissement rouge.
- **Motif demandé maintenant :** Un hameçon et une tête reconnaissable de Noyé montrent la prise hostile des abysses. *Consigne exacte :* One thick silver Minecraft fishing hook hangs from a short pale line, with a clearly visible square-stepped curved point. The hook lifts one large square green-blue Drowned monster head with two pale eyes and one dark rectangular mouth.
- **Limite :** Le Gardien possible, la chance et le comportement hostile ne sont pas tous visibles.
- **Fil :** #D9A797 → #FFDB80 (avertissement doré sur vert abyssal) ; couverture #244B50, contraste nominal 4.52 → 7.14.
- **Aura précédemment demandée :** Visage de Noyé, fond sombre, avertissement et ligne.
- **Aura demandée maintenant :** Un jaillissement abyssal vert sombre et un avertissement rouge distinguent la prise hostile. Niveaux actifs : 1,2,3.

## 424 — curse_of_scorching_line

- **Mécanique déclarée :** Malédiction de la Ligne Brûlante : Chaque prise a 15 % de chance par niveau de vous enflammer, ou retirer de l’air sous l’eau.
- **Contrôle du code :** Sous l’eau le handler retire de l’air ; sinon il enflamme le pêcheur. Ce sont deux branches exclusives, non deux effets simultanés.
- **Motif précédemment demandé :** Canne et deux dangers : flamme sur joueur et bulle perdue sous l’eau.
- **Motif demandé maintenant :** Le crochet voisine avec un joueur enflammé et une bulle d’air brisée : les deux dangers touchent le pêcheur. *Consigne exacte :* One thick silver Minecraft fishing hook hangs from a short pale line, with a clearly visible square-stepped curved point. A large pale blocky player head on the right has one broad orange flame touching its top; one blue air bubble with a red diagonal break stands just below the head.
- **Limite :** Le feu et la perte d’air se produisent dans des situations différentes, pas simultanément ; la probabilité est omise.
- **Fil :** #F1BA8F → #C8E5FF (bleu d’air sur rouge brûlant) ; couverture #842D22, contraste nominal 5.11 → 6.77.
- **Aura précédemment demandée :** Ligne d’eau séparant flamme sur pêcheur et bulle d’air brisée.
- **Aura demandée maintenant :** Une flamme sèche en haut et une bulle de souffle brisée en bas évoquent les deux risques alternatifs. Niveaux actifs : 1,2,3.

## 425 — homing

- **Mécanique déclarée :** Guidage : Les tridents lancés corrigent progressivement leur trajectoire vers une cible proche ; le rayon augmente.
- **Contrôle du code :** Dans FishingTridentElytraHandler, la transmission générique écrit slb_homing alors que le guidage lit slb_homing_trident ; aucune écriture de cette dernière clé n’a été trouvée dans les sources Java du commit. Risque d’effet inactif à vérifier en jeu ; le dessin illustre l’intention déclarée.
- **Motif précédemment demandé :** Trident, trajectoire courbe et tête de cible.
- **Motif demandé maintenant :** Un trident et une trajectoire courbe vers une cible distinguent le guidage. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. The trident points up-right; one broad cyan square-stepped curved arrow bends from behind its shaft toward a dark square target head above right.
- **Limite :** Le rayon selon le niveau et la correction progressive ne sont pas chiffrés.
- **Fil :** #B7F0F3 → #F4E2FF (lavande de visée sur bleu de trident) ; couverture #155B86, contraste nominal 5.84 → 5.98.
- **Aura précédemment demandée :** Trajectoire cyan courbée vers un coin de cible.
- **Aura demandée maintenant :** Une trajectoire cyan se corrige vers un point de visée, avec deux marques de réorientation. Niveaux actifs : 1,2,3,4.

## 426 — hydro_shock

- **Mécanique déclarée :** Choc Hydraulique : Inflige +3 % PV max/niv. aux cibles mouillées, sous la pluie ou en feu, avec chance d'éclair.
- **Contrôle du code :** Le choc s’applique à une cible dans l’eau, sous la pluie à sa position ou en feu ; l’éclair éventuel est conditionné à cette même branche.
- **Motif précédemment demandé :** Trident, cible mouillée et petit éclair.
- **Motif demandé maintenant :** Un trident vise une cible marquée d’une grande goutte : l’élément humide est dans le motif. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point right toward one large dark square target head bearing one bright blue water droplet on the forehead.
- **Limite :** La pluie, la cible en feu, les dégâts proportionnels et la chance de foudre ne sont pas représentés.
- **Fil :** #F7E171 → #FFEEA6 (or d’éclair sur bleu hydraulique) ; couverture #075C91, contraste nominal 5.41 → 6.12.
- **Aura précédemment demandée :** Grande goutte cyan, éclair jaune et sillage de trident.
- **Aura demandée maintenant :** Une éclaboussure ouverte traversée d’un éclair représente le choc hydraulique sans cercle de goutte. Niveaux actifs : 1,2,3,4,5.

## 427 — sincere_loyalty

- **Mécanique déclarée :** Loyauté Sincère : Un clic droit main vide rappelle votre trident enchanté actif.
- **Contrôle du code :** Le handler rappelle le trident suivi à la position de l’œil lors du clic droit main vide ; le prompt distingue ce rappel du retour explosif.
- **Motif précédemment demandé :** Trident, main vide et flèche de retour à gauche.
- **Motif demandé maintenant :** Le trident revient vers une main ouverte sous une grande flèche de retour dorée. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. The trident is on the right with its prongs pointing left toward one open pale blocky hand on the left. One broad gold U-turn arrow above it bends LEFT toward the hand.
- **Limite :** Le clic droit main vide et le fait que le trident soit actif restent implicites.
- **Fil :** #E1F0E1 → #F3F6C1 (ivoire doré de retour sur bleu marin) ; couverture #245D79, contraste nominal 6.09 → 6.43.
- **Aura précédemment demandée :** Flèche de retour vers une main et courte trace de départ.
- **Aura demandée maintenant :** Un trajet clair fait demi-tour et revient franchement à gauche vers le propriétaire. Niveaux actifs : 1.

## 428 — scorching_prongs

- **Mécanique déclarée :** Pointes Incandescentes : Les impacts de trident enflamment les cibles pendant 3 secondes par niveau.
- **Contrôle du code :** Le handler enflamme la cible touchée pour trois secondes par niveau ; la flamme est placée sur la cible dans le motif.
- **Motif précédemment demandé :** Trident enflammant une tête de cible.
- **Motif demandé maintenant :** Le trident touche une tête de cible surmontée d’une flamme orange : c’est la cible qui brûle. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point right into one dark square enemy head; one broad orange flame rises directly from the top of that head.
- **Limite :** Les trois secondes de feu par niveau ne sont pas chiffrées.
- **Fil :** #FFD29B → #FFDB80 (or de flamme sur rouge incandescent) ; couverture #A13314, contraste nominal 4.98 → 5.23.
- **Aura précédemment demandée :** Trois flammes sur la cible et sillage de trident.
- **Aura demandée maintenant :** Trois langues de feu d’intensités différentes s’élèvent à l’impact, avec deux braises. Niveaux actifs : 1,2,3.

## 429 — wind_lance

- **Mécanique déclarée :** Lance des Vents : Les impacts de trident créent une forte onde de recul sans détruire les blocs.
- **Contrôle du code :** Le handler applique une poussée aux entités proches de l’impact et produit des particules de vent ; cette branche ne détruit pas les blocs.
- **Motif précédemment demandé :** Trident, tête de cible et deux flèches de recul.
- **Motif demandé maintenant :** Deux rafales s’écartent des pointes du trident pour l’onde de recul. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point right toward two separate broad white wind wedges that spread outward above and below the tip.
- **Limite :** La cible repoussée et l’absence de destruction des blocs sont implicites.
- **Fil :** #D8F7FA → #F3F6C1 (ivoire de souffle sur bleu de lance) ; couverture #305D84, contraste nominal 6.15 → 6.20.
- **Aura précédemment demandée :** Deux pointes de vent et sillage de trident.
- **Aura demandée maintenant :** Deux rafales aériennes divergentes matérialisent l’onde qui repousse. Niveaux actifs : 1,2,3.

## 430 — harpoon

- **Mécanique déclarée :** Harpon : Attire violemment vers vous toute créature touchée par votre trident (jusqu'à 20 blocs au niveau V).
- **Contrôle du code :** Le handler calcule la direction cible-vers-porteur et impose une vitesse à la cible touchée. La valeur annoncée de 20 blocs n’est pas déductible de cette seule formule de vitesse.
- **Motif précédemment demandé :** Trident frappant une cible avec câble, main et flèche vers le lanceur.
- **Motif demandé maintenant :** Le trident touche une créature et une grande flèche la ramène vers le lanceur. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs strike a dark square creature head on the right. One broad cyan arrow BELOW the trident points LEFT from the creature toward the unseen thrower.
- **Limite :** Le lanceur et la portée selon le niveau ne sont pas représentés.
- **Fil :** #B9F1F0 → #FFE9B8 (sable clair de câble sur bleu profond) ; couverture #0B627A, contraste nominal 5.56 → 5.78.
- **Aura précédemment demandée :** Câble entre cible et main, flèche gauche et marques de sillage.
- **Aura demandée maintenant :** Une ligne tendue et un mouvement cyan tirent clairement la cible vers le lanceur à gauche. Niveaux actifs : 1,2,3,4,5.

## 431 — abyssal_undertow

- **Mécanique déclarée :** Vortex des Abysses : L'impact de votre trident génère un tourbillon marin qui attire les créatures proches vers le point touché.
- **Contrôle du code :** Deux branches de traction coexistent : une sur impact d’entité pour les voisins, et une branche générale ciblant les entités dans l’eau ; une entité aquatique peut être concernée par les deux. Interaction à tester en jeu.
- **Motif précédemment demandé :** Trident dans un tourbillon, deux têtes et deux flèches entrantes.
- **Motif demandé maintenant :** Un trident frappe un tourbillon dont les deux flèches convergent vers l’impact, pas vers le joueur. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point right into a large open dark-blue water spiral; two broad cyan arrowheads on opposite ends point INWARD toward the spiral center.
- **Limite :** Les créatures proches et la portée selon le niveau ne sont pas dessinées.
- **Fil :** #A9E5F1 → #B9F2B4 (vert de courant sur bleu abyssal) ; couverture #143F6E, contraste nominal 7.71 → 8.35.
- **Aura précédemment demandée :** Deux rubans marins avec flèches vers le point d’impact.
- **Aura demandée maintenant :** Deux courants opposés convergent vers le point d’impact, avec écume et spirale ouverte. Niveaux actifs : 1,2,3.

## 432 — chain_lightning

- **Mécanique déclarée :** Éclair en Chaîne : Sous la pluie, l'impact propage des arcs de foudre vers 2, 3 ou 5 monstres proches selon le niveau.
- **Contrôle du code :** La description annonce 2, 3 ou 5 monstres ; la boucle de ce handler plafonne à 1 + niveau, soit 2, 3 ou 4 aux niveaux I–III. La propagation exige la pluie ; aucune correction de code du jeu n’est incluse.
- **Motif précédemment demandé :** Trident, pluie, trois cibles et éclair ramifié.
- **Motif demandé maintenant :** Un trident et un éclair jaune ramifié représentent la propagation électrique. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point right toward one large yellow lightning zigzag that forks into two separate short branches.
- **Limite :** La pluie, les cibles voisines et le nombre réel d’arcs selon le code ne sont pas dessinés.
- **Fil :** #FFF076 → #C2FFF2 (cyan électrique clair sur violet d’orage) ; couverture #6D4A83, contraste nominal 6.08 → 6.38.
- **Aura précédemment demandée :** Pluie, éclair bifurqué et yeux de cibles voisines.
- **Aura demandée maintenant :** Un éclair bifurque vers deux directions sous trois traits de pluie distincts. Niveaux actifs : 1,2,3.

## 433 — lingering_skewer

- **Mécanique déclarée :** Empalement Persistant : Une cible touchée reçoit 2 dégâts supplémentaires chaque seconde pendant une seconde par niveau.
- **Contrôle du code :** Le handler programme des dégâts de 2 à intervalles de 20 ticks tant que la cible est en vie ; les trois marques ne sont pas un chronomètre exact.
- **Motif précédemment demandé :** Trident dans une cible avec trois marques de dégâts et une horloge.
- **Motif demandé maintenant :** Un trident empale une cible et trois marques rouges distinctes évoquent les dégâts répétés. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs stick into one dark square creature head on the right; three separated small red square damage marks descend beside the head.
- **Limite :** Les marques ne chiffrent ni le délai ni la durée exacte selon le niveau.
- **Fil :** #EFB4B4 → #FFBFC8 (rose de blessure sur rouge sombre) ; couverture #722A38, contraste nominal 5.64 → 6.44.
- **Aura précédemment demandée :** Impact, trois marques rouges et carré d’horloge.
- **Aura demandée maintenant :** Trois pulsations rouges séparées prolongent un impact argenté dans le temps. Niveaux actifs : 1,2,3.

## 434 — tidecaller

- **Mécanique déclarée :** Appel des Marées : À l'impact sur un bloc, crée une source d'eau temporaire dont la durée augmente avec le niveau.
- **Contrôle du code :** La branche bloc crée de l’eau seulement dans la case adjacente libre, puis programme son retrait si cette case contient encore de l’eau.
- **Motif précédemment demandé :** Trident dans un bloc, case d’eau et petite horloge.
- **Motif demandé maintenant :** Un trident planté dans un bloc libère une grosse goutte d’eau. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point down-right into one broad gray stone block; one large blue water droplet rises from the contact point.
- **Limite :** La source temporaire et sa durée ne sont pas littéralement montrées.
- **Fil :** #C7F3F6 → #FFE9B8 (sable clair sur bleu de marée) ; couverture #14638A, contraste nominal 5.53 → 5.53.
- **Aura précédemment demandée :** Case d’eau au-dessus d’un bloc avec filet et horloge.
- **Aura demandée maintenant :** Une source bleue jaillit puis s’écoule en deux filets distincts. Niveaux actifs : 1,2,3.

## 435 — sea_pogo

- **Mécanique déclarée :** Pogo Marin : Frapper un bloc en chutant propulse le propriétaire vers le haut et annule la distance de chute.
- **Contrôle du code :** La branche exige un impact sur bloc et une distance de chute positive ; elle remet cette distance à zéro et propulse le porteur vers le haut.
- **Motif précédemment demandé :** Trident dans un bloc, joueur, botte et grande flèche montante.
- **Motif demandé maintenant :** Un trident frappe un bloc et propulse une botte vers le haut. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. Its prongs point down into one broad gray block. A large cyan arrow rises UP from beside the impact toward a small brown boot above.
- **Limite :** La condition de chute et l’annulation de la distance de chute restent implicites.
- **Fil :** #CDF7F6 → #F3F6C1 (pierre claire sur bleu de pogo) ; couverture #126A8E, contraste nominal 5.24 → 5.39.
- **Aura précédemment demandée :** Descente vers bloc, grande flèche ascendante et éclaboussures.
- **Aura demandée maintenant :** Une descente touche un point pierreux puis repart en puissante impulsion marine ascendante. Niveaux actifs : 1,2,3.

## 436 — explosive_return

- **Mécanique déclarée :** Retour Explosif : Lorsque le trident revient près de son propriétaire, il crée une onde de recul.
- **Contrôle du code :** Le traitement de retour vérifie la proximité du propriétaire, puis repousse les monstres alentour avec une onde de vent ; il ne détruit pas le terrain dans cette branche.
- **Motif précédemment demandé :** Trident revenant vers la main, deux souffles et têtes repoussées.
- **Motif demandé maintenant :** Un trident rejoint la main du propriétaire, d’où partent deux rafales de recul. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. The trident points left toward one pale open hand. Two unequal white outward gust wedges spread above and below the hand.
- **Limite :** Les créatures repoussées et la portée exacte ne sont pas dessinées ; ce n’est pas une explosion de terrain.
- **Fil :** #E0EEF2 → #FFEEA6 (or de retour sur bleu marin) ; couverture #3A587A, contraste nominal 6.19 → 6.31.
- **Aura précédemment demandée :** Trajectoire vers une main et deux rafales de retour.
- **Aura demandée maintenant :** Une trajectoire revient vers le propriétaire puis libère deux souffles opposés. Niveaux actifs : 1,2.

## 437 — curse_of_the_hostile_boomerang

- **Mécanique déclarée :** Malédiction du Boomerang Hostile : Un trident revenant a 12 % de chance par niveau de blesser son propriétaire.
- **Contrôle du code :** Le traitement de retour peut blesser le propriétaire près du trident avec une probabilité de 12 % par niveau plafonnée à 90 %.
- **Motif précédemment demandé :** Trident revenant blesser une main avec grande flèche rouge.
- **Motif demandé maintenant :** Le trident revenant blesse la main du propriétaire : la blessure est sur le motif. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. The trident returns LEFT into one pale open hand on the left; one thick red wound mark lies on the hand where the prongs touch it.
- **Limite :** La probabilité par niveau et le mécanisme de retour ne sont pas chiffrés.
- **Fil :** #F0B8B3 → #C8E5FF (cyan du trident sur rouge hostile) ; couverture #6F243C, contraste nominal 6.13 → 8.08.
- **Aura précédemment demandée :** Flèche rouge de retour vers une main blessée et trace cyan.
- **Aura demandée maintenant :** Une traînée de retour rouge frappe à gauche et libère deux éclats de blessure. Niveaux actifs : 1,2,3.

## 438 — curse_of_the_lightning_rod

- **Mécanique déclarée :** Malédiction du Paratonnerre : Lancer sous la pluie donne 8 % de chance par niveau d’attirer la foudre sur le propriétaire.
- **Contrôle du code :** La branche de création du trident teste la pluie et peut faire apparaître un éclair à la position du porteur.
- **Motif précédemment demandé :** Nuage de pluie, porteur de trident, éclair et flèche de lancer.
- **Motif demandé maintenant :** La foudre frappe le porteur du trident sous la pluie, pas un ennemi. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. A large yellow lightning bolt descends onto one pale blocky player head beneath the trident; one short pale-blue rain stroke stands separately beside the bolt.
- **Limite :** Le lancer et la probabilité par niveau ne sont pas montrés.
- **Fil :** #FFE37B → #C5F3DC (éclair clair sur violet d’orage) ; couverture #493D69, contraste nominal 7.67 → 8.00.
- **Aura précédemment demandée :** Pluie et éclair sur le joueur, avec trait de lancer séparé.
- **Aura demandée maintenant :** Sous trois traits de pluie, l’éclair frappe à gauche tandis que le lancer part à droite. Niveaux actifs : 1,2,3.

## 439 — curse_of_the_depths

- **Mécanique déclarée :** Malédiction des Profondeurs : Tenir le trident maudit sous l’eau vous attire vers le fond et réduit l’air.
- **Contrôle du code :** La branche active sous l’eau ajoute une vitesse vers le bas et retire de l’air périodiquement lorsque le trident est tenu.
- **Motif précédemment demandé :** Porteur sous l’eau, trident, flèche descendante et bulles.
- **Motif demandé maintenant :** Un porteur et une flèche descendante, avec une bulle brisée, montrent l’attraction vers le fond et la perte d’air. *Consigne exacte :* One complete thick turquoise Minecraft trident has three broad squared prongs, a straight sturdy shaft and a dark navy outline. One dark-blue blocky player head stands below it, with one broad navy arrow pointing DOWN beside the head and one broken pale-blue air bubble above.
- **Limite :** Le fond marin et la condition de trident tenu sous l’eau restent implicites.
- **Fil :** #A5D8EC → #FBC5BA (rose de souffle menacé sur bleu profond) ; couverture #172F5C, contraste nominal 8.53 → 8.64.
- **Aura précédemment demandée :** Flèche bleue vers le fond et trois bulles qui rétrécissent.
- **Aura demandée maintenant :** Trois courants lourds s’enfoncent tandis que les bulles d’air s’amenuisent. Niveaux actifs : 1,2,3.

## 440 — aerodynamic

- **Mécanique déclarée :** Aérodynamisme : En vol plané, réduit la traînée et conserve davantage de vitesse par niveau.
- **Contrôle du code :** En vol plané et sous le seuil de vitesse du handler, celui-ci applique un léger multiplicateur et émet des particules de sillage.
- **Motif précédemment demandé :** Ailes, trois lignes d’air et longue flèche de vitesse.
- **Motif demandé maintenant :** Deux lignes d’air régulières accompagnent les ailes pour le plané aérodynamique. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. Two long thin pale-blue wind streamlines pass rightward behind the wings without bending.
- **Limite :** La conservation graduelle de vitesse ne se chiffre pas dans l’icône.
- **Fil :** #D3EFF3 → #FFE9B8 (ivoire chaud de vent sur bleu de vol) ; couverture #315C80, contraste nominal 5.86 → 5.92.
- **Aura précédemment demandée :** Trois filets d’air sous un bord d’aile.
- **Aura demandée maintenant :** Trois filets d’air parallèles et réguliers accompagnent le plané efficace. Niveaux actifs : 1,2,3.

## 441 — air_brake

- **Mécanique déclarée :** Aérofrein : S’accroupir en vol réduit rapidement la vitesse horizontale et verticale.
- **Contrôle du code :** Le handler multiplie la vitesse par 0,82 chaque tick de vol lorsque le porteur est accroupi ; le signe de frein ne représente pas séparément les axes.
- **Motif précédemment demandé :** Ailes, barre d’arrêt et deux flèches de freinage.
- **Motif demandé maintenant :** Des ailes sont freinées par une grande barre rouge et une courte trace de vitesse. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. One broad red vertical stop bar stands immediately to their right; one short cyan horizontal speed line ends before that bar.
- **Limite :** L’accroupissement et le freinage vertical ne sont pas figurés.
- **Fil :** #EED3C6 → #C8E5FF (bleu d’air sur rouge de frein) ; couverture #773A36, contraste nominal 6.05 → 6.59.
- **Aura précédemment demandée :** Trajectoires horizontale et descendante contre une barre rouge.
- **Aura demandée maintenant :** Deux trajectoires, horizontale et descendante, s’arrêtent devant un frein rouge. Niveaux actifs : 1.

## 442 — winging

- **Mécanique déclarée :** Déploiement Automatique : Déploie automatiquement les élytres utilisables après quatre blocs de chute, sauf accroupi ou sous l’eau.
- **Contrôle du code :** Le déploiement exige quatre blocs de chute, des ailes utilisables, et que le joueur ne soit ni accroupi ni dans l’eau.
- **Motif précédemment demandé :** Ailes, silhouette chutant, repère de quatre blocs et flèche d’ouverture.
- **Motif demandé maintenant :** Une silhouette en chute au-dessus d’ailes déployées montre l’ouverture automatique. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. A small dark blocky player silhouette falls directly above their central hinge; the wings spread clearly to left and right.
- **Limite :** Les quatre blocs, l’accroupissement et l’exclusion sous l’eau ne sont pas chiffrés.
- **Fil :** #D8F4F8 → #F3F6C1 (ivoire doré d’aile sur bleu de chute) ; couverture #365F87, contraste nominal 5.79 → 5.97.
- **Aura précédemment demandée :** Quatre carrés de hauteur et aile déployée.
- **Aura demandée maintenant :** Quatre repères de chute débouchent sur deux souffles qui s’ouvrent comme des ailes. Niveaux actifs : 1.

## 443 — iron_wings

- **Mécanique déclarée :** Ailes de Fer : Ajoute 3 points d’armure par niveau lorsque les élytres sont portées.
- **Contrôle du code :** Le modificateur d’attribut ajoute trois points d’armure par niveau pour les élytres équipées ; les plaques ne chiffrent pas le bonus.
- **Motif précédemment demandé :** Ailes, bouclier central et deux plaques de fer.
- **Motif demandé maintenant :** Une grande plaque de fer renforce clairement le centre des ailes. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. One broad dark-gray iron armor plate with a thick white edge is fixed across the central hinge.
- **Limite :** Les trois points d’armure par niveau ne sont pas chiffrés.
- **Fil :** #E0EBF1 → #FFE9B8 (fer clair sur bleu-gris) ; couverture #4B586E, contraste nominal 5.93 → 6.03.
- **Aura précédemment demandée :** Deux plaques d’armure et encoche de bouclier.
- **Aura demandée maintenant :** Deux facettes de métal protègent le bas de part et d’autre du livre. Niveaux actifs : 1,2,3.

## 444 — rocket_blast

- **Mécanique déclarée :** Explosion de Fusée : Utiliser une fusée en vol d'Élytres déclenche une forte poussée immédiate et repousse les créatures proches.
- **Contrôle du code :** Pendant le vol, utiliser une fusée ajoute une poussée dans le regard et repousse les monstres proches dans le handler.
- **Motif précédemment demandé :** Ailes, fusée, flèche de poussée, deux flèches et créatures.
- **Motif demandé maintenant :** Une fusée rouge et blanche allumée près des ailes représente la poussée de feu d’artifice. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. One large red-and-white Minecraft firework rocket rises beside the right wing; a broad orange exhaust flame points down behind the rocket.
- **Limite :** Le recul des créatures proches et la condition de vol ne sont pas montrés.
- **Fil :** #FFD09E → #C8E5FF (bleu de ciel sur orange de fusée) ; couverture #9A3F20, contraste nominal 4.75 → 5.19.
- **Aura précédemment demandée :** Fusée, échappement, ligne de poussée et deux marques de recul.
- **Aura demandée maintenant :** Une poussée de fusée projette trois étincelles et deux ondes de recul. Niveaux actifs : 1.

## 445 — wind_rider

- **Mécanique déclarée :** Chevaucheur des Vents : Augmente la vitesse de vol des élytres de 15/45/75 % avec un sillage éolien.
- **Contrôle du code :** Le handler applique un multiplicateur selon le niveau tant que la vitesse est sous son seuil et émet un sillage ; les traînées ne chiffrent pas le bonus.
- **Motif précédemment demandé :** Ailes, grande flèche cyan et trois rubans de vitesse.
- **Motif demandé maintenant :** Trois traînées cyan croissantes donnent aux ailes un sillage de vent énergique. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. Three broad cyan speed streaks grow progressively longer behind the left wing, each separate and square-ended.
- **Limite :** Les pourcentages de vitesse par niveau ne sont pas chiffrés.
- **Fil :** #C3F7F8 → #F3F6C1 (ivoire de vent sur cyan de vol) ; couverture #087394, contraste nominal 4.62 → 4.82.
- **Aura précédemment demandée :** Trois rubans cyan de longueurs croissantes avec pointe.
- **Aura demandée maintenant :** Trois courants de vent puissants s’allongent et se divisent en pointes blanches. Niveaux actifs : 1,2,3.

## 446 — ground_skimmer

- **Mécanique déclarée :** Rase-Mottes : Voler près d’un sol solide conserve davantage de vitesse par niveau.
- **Contrôle du code :** Le handler vérifie des blocs solides sous le joueur et applique une légère multiplication de vitesse selon le niveau.
- **Motif précédemment demandé :** Ailes au-dessus d’un sol herbeux et ligne de vitesse.
- **Motif demandé maintenant :** Les ailes passent très près d’un sol herbeux pour le rase-mottes. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. A broad brown ground strip with a green grass top sits immediately BELOW the wings, leaving a thin visible gap.
- **Limite :** La vitesse conservée et la distance précise au sol ne sont pas dessinées.
- **Fil :** #E3E5BA → #F4E2FF (lavande de ciel sur vert herbe) ; couverture #466233, contraste nominal 5.30 → 5.62.
- **Aura précédemment demandée :** Corniche herbeuse et deux sillages au ras du sol.
- **Aura demandée maintenant :** Deux souffles rasent un mince sillage de sol vert sans former de dalle opaque. Niveaux actifs : 1,2,3.

## 447 — curse_of_turbulence

- **Mécanique déclarée :** Malédiction des Turbulences : Ajoute périodiquement une dérive latérale aléatoire en vol, renforcée sous l’orage.
- **Contrôle du code :** Le handler ajoute une dérive horizontale aléatoire périodique, renforcée en cas d’orage.
- **Motif précédemment demandé :** Ailes, flèche de vol, deux vents latéraux et nuage.
- **Motif demandé maintenant :** Deux courants irréguliers opposés perturbent les ailes : turbulence latérale. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. Two broad dark-gray jagged crosswind strokes cross diagonally behind the wings from opposite directions.
- **Limite :** Le caractère aléatoire, l’orage et sa fréquence restent implicites.
- **Fil :** #D6C6E1 → #FFDB80 (ambre de tempête sur gris-violet) ; couverture #4D405B, contraste nominal 5.92 → 7.13.
- **Aura précédemment demandée :** Trois vents irréguliers déviant la trajectoire et coin d’orage.
- **Aura demandée maintenant :** Trois rafales latérales désaxent une trajectoire de vol sous une faible volute d’orage. Niveaux actifs : 1,2,3.

## 448 — curse_of_brittle_wings

- **Mécanique déclarée :** Malédiction des Ailes Fragiles : Consomme 1 + niveau de durabilité des élytres chaque seconde de vol.
- **Contrôle du code :** Pendant le vol, le handler use les élytres toutes les 20 ticks de 1 + niveau ; la fissure ne montre pas le compteur.
- **Motif précédemment demandé :** Ailes fissurées, barre de durabilité et petite horloge.
- **Motif demandé maintenant :** Une grande fissure rouge traverse une aile pour l’usure répétée. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. One thick red zigzag crack crosses the right wing from its upper edge to its lower tip.
- **Limite :** La durabilité perdue chaque seconde et son niveau ne sont pas chiffrés.
- **Fil :** #E7C3C5 → #B9F2B4 (vert pâle de durabilité sur rouge fissuré) ; couverture #6E3B4B, contraste nominal 5.44 → 6.87.
- **Aura précédemment demandée :** Fragment d’aile fissuré, marques rouges, barre et horloge.
- **Aura demandée maintenant :** Une fissure rouge perd trois fragments d’aile métallique vers le bas. Niveaux actifs : 1,2,3.

## 449 — curse_of_the_sky_conductor

- **Mécanique déclarée :** Malédiction du Paratonnerre Céleste : Sous l’orage, donne toutes les 5 secondes 3 % de chance de foudre par niveau.
- **Contrôle du code :** Pendant le vol et sous l’orage, le handler effectue un tirage toutes les 100 ticks et peut faire apparaître la foudre sur le joueur.
- **Motif précédemment demandé :** Ailes portées, nuage d’orage, éclair et pluie.
- **Motif demandé maintenant :** Un éclair frappe directement les ailes sous la pluie pour le paratonnerre céleste. *Consigne exacte :* One matched pair of broad silver-gray Minecraft elytra wings has square-stepped outer edges, dark inner hinges and light upper planes. One large yellow lightning bolt descends directly into their central hinge; one short blue rain stroke hangs beside the bolt.
- **Limite :** La condition d’orage, la fréquence et la probabilité ne sont pas chiffrées.
- **Fil :** #FFE88F → #FFE9B8 (or de foudre sur violet d’orage) ; couverture #493E68, contraste nominal 7.91 → 8.10.
- **Aura précédemment demandée :** Nuage, éclair frappant un coin de planeur et pluie.
- **Aura demandée maintenant :** Sous un souffle d’orage et trois traits de pluie, un éclair frappe le porteur au centre bas. Niveaux actifs : 1,2,3.
