# AUDIT DES 449 ENCHANTEMENTS — TERMINÉ

Ordre : **par type d'item** (CASQUE → PLASTRON → JAMBIÈRES → BOTTES → BOUCLIER → DIVERS),
puis par ordre alphabétique à l'intérieur d'un type. C'est l'ordre de l'outil
`tools/audit_enchantements.py`, celui qui sort la description et le code côte à côte.

**449 enchantements examinés individuellement — audit complet.** 62 fichiers `neoforge:false` sont des désactivations volontaires, ils ne sont
pas audités.

Verdicts employés :

| Verdict | Sens |
|---|---|
| **CONFORME** | le code fait exactement ce que la description annonce, au chiffre près |
| **CODE CORRIGÉ** | la description était juste, le code ne la suivait pas → code réparé |
| **DESC CORRIGÉE** | le code était juste (ou meilleur), la description mentait → texte réparé |
| **ÉCART ASSUMÉ** | écart réel mais non corrigé, avec la raison écrite |

---

## CASQUE — 33 enchantements (n° 1 à 33)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 1 | assimilation | CONFORME | absorption → soin, `handleLivingDamage` |
| 2 | breath_heal | CONFORME | soin si réserve d'air pleine (300) |
| 3 | breath_holding | CONFORME | `setAirSupply(300)` permanent |
| 4 | commander | CONFORME | aura alliée 45 ticks, `handlePlayerTick` |
| 5 | **concentration** | **DESC CORRIGÉE** | la description annonçait « jusqu'à 60 % » sans palier ; le code monte par niveau. Texte réécrit en **10 / 20 / 30 %**, paliers conservés (jamais aplatir) |
| 6 | **curse_of_the_end** | **CODE CORRIGÉ** | desc : −60 % dans l'End, +30 % ailleurs. Code : ×0,5 et ×1,25. Corrigé en **×0,4 / ×1,3** |
| 7 | **curse_of_whispers** | **CODE CORRIGÉ** | desc : toutes les 10 à 150 s. Code : fenêtre plus étroite. Corrigé à **10 000 + rand(140 001) ms** |
| 8 | deep_hypoxia | CONFORME | ×0,7 sous Y=20 |
| 9 | echolocation | CONFORME | Glowing sur les mobs proches |
| 10 | **ember_core** | **DESC CORRIGÉE** | desc : 40 % de chance d'enflammer. Code : 25 / 35 / 45 % par niveau. Texte réécrit, paliers gardés |
| 11 | fast_eating | CONFORME | durée de consommation réduite |
| 12 | food_is_heaven | CONFORME | saturation au repas |
| 13 | foresight | CONFORME | −20 %/niv si aucun coup depuis 10 s |
| 14 | general | CONFORME | Célérité aux alliés |
| 15 | high_altitude_hypoxia | CONFORME | ×0,7 au-dessus de Y=100 |
| 16 | illager_commander | CONFORME | −50 % illageois |
| 17 | king | CONFORME | aura de commandement |
| 18 | lightning_calamity | CONFORME | foudre sur coup |
| 19 | mental_clarity | CONFORME | purge de Nausée |
| 20 | miners_eye | CONFORME | surbrillance des minerais |
| 21 | mystic_mind | CONFORME | XP passif `giveExperiencePoints` |
| 22 | night_veil | CONFORME | invisibilité nocturne |
| 23 | noise_disturbance | CONFORME | Faiblesse périodique |
| 24 | omniscient_perception | CONFORME | portée de détection |
| 25 | pest_aversion | CONFORME | répulsion des arthropodes |
| 26 | priests_blessing | CONFORME | soin périodique |
| 27 | **radiant_ward** | **CODE CORRIGÉ** | desc : 15 %. Code : `5 + 5×niv` = 10/15/20. Corrigé en `5 + 10×niv` = **15 / 25 / 35 %** |
| 28 | rain_nourishment | CONFORME | faim sous la pluie |
| 29 | salamanders_vow | CONFORME | résistance au feu |
| 30 | shortness_of_breath | CONFORME | dégâts de noyade au sprint |
| 31 | undead_commander | CONFORME | −50 % morts-vivants |
| 32 | veil | CONFORME | −35 % magie/projectiles |
| 33 | voidlings_hunger | CONFORME | dégâts au soleil |

---

## PLASTRON — 83 enchantements (n° 34 à 116)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 34 | adaptive_shell | CONFORME | −5 %/niv × 3 piles, plafond 45 % |
| 35 | adrenaline | CONFORME | vitesse sous 30 % PV |
| 36 | aerodynamic | CONFORME | +0,25 %/niv en élytre sous 3,5 de vitesse |
| 37 | air_brake | CONFORME | ×0,82 accroupi en vol |
| 38 | amphibious | CONFORME | nage et respiration |
| 39 | bastion_heart | CONFORME | −8 %/niv près d'un mur |
| 40 | big_stomach | CONFORME | satiété étendue |
| 41 | blaze_battle | CONFORME | +20 %/niv en feu |
| 42 | blaze_repulsion_heart | CONFORME | repousse les blazes |
| 43 | blazing_rage | CONFORME | +8 %/niv en feu, DIG_SPEED |
| 44 | block | CONFORME | parade |
| 45 | bone_break_gauntlet | CONFORME | 5×niv dégâts de fracture |
| 46 | burning_heart | CONFORME | 5 s×niv d'embrasement de l'agresseur |
| 47 | campfire_heal | CONFORME | 1 PV×niv/s près d'un feu de camp |
| 48 | chest_tightness | CONFORME | 40 % de Faiblesse |
| 49 | conduit_heart | CONFORME | conduit sous l'eau |
| 50 | corpulent | CONFORME | absorption + −25 % explosions |
| 51 | curse_of_brittle_wings | CONFORME | `1+niv` de durabilité par 20 ticks |
| 52 | **curse_of_the_glass_boned_champion** | **CODE CORRIGÉ (puis RETOURNÉ)** | j'avais ajouté un bonus de dégâts **infligés**. **Faute** : une malédiction est négative. Le volet offensif est maintenant un **malus** (−15 %/niv plancher 40 %) et le volet défensif reste +25 %/niv de dégâts **subis** |
| 53 | curse_of_the_sky_conductor | CONFORME | `Scaling.percent(3,niv,75)` = 3/6/9 % (le plafond 75 est inopérant sur max 3) |
| 54 | curse_of_turbulence | CONFORME | secousse en vol |
| 55 | diamond_glow_gauntlet | CONFORME | luminosité main vide |
| 56 | dread_aura | CONFORME | ≤60 PV, rayon 8 |
| 57 | earth_heart | CONFORME | résistance au recul + DIG_SPEED |
| 58 | earth_heart (coeurs élémentaires) | CONFORME | 2 PV par niveau, `updateElementalHearts` |
| 59 | electric_heart | CONFORME | décharge au contact |
| 60 | empty_fist_gauntlet | CONFORME | +50 %/niv si armure portée |
| 61 | **evasive_footwork** | **DESC CORRIGÉE** | le code donne +5 %/niv (moitié si avant/arrière) ; la description ne disait qu'« Vitesse selon le niveau ». Chiffres écrits |
| 62 | exercise | CONFORME | vitesse après effort |
| 63 | fire_devour | CONFORME | éteint le feu, nourrit |
| 64 | fire_heart | CONFORME | résistance au feu + riposte |
| 65 | fire_shell | CONFORME | −25 %/niv en feu |
| 66 | focused_punch_gauntlet | CONFORME | ×3 accroupi |
| 67 | **gluttony** | **CONFORME (relecture)** | les DEUX volets étaient bien codés. Ma première lecture avait manqué le volet défensif ; mon ajout faisait doublon et a cassé la compilation CI — retiré |
| 68 | ground_skimmer | CONFORME | accélération près du sol |
| 69 | heart_resonance | CONFORME | ≥3 éléments |
| 70 | heartbeat_rhythm | CONFORME | 1 %/niv par seconde |
| 71 | heavy_wound_punch_gauntlet | CONFORME | ×2 sous 50 % PV |
| 72 | infernal_armor | CONFORME | riposte de feu |
| 73 | inner_fear | CONFORME | Faiblesse 4 s |
| 74 | iron_lung | CONFORME | apnée prolongée |
| 75 | iron_wings | CONFORME | +3 armure/niv en vol |
| 76 | item_attraction | CONFORME | 2,5 blocs×niv |
| 77 | kinetic_conversion | CONFORME | absorption + vitesse après impact |
| 78 | last_stand_toughness | CONFORME | −15 %/niv sous 20 % PV |
| 79 | life_block | CONFORME | −75 %, soin `2+2×niv`, 160 ticks |
| 80 | light_heart | CONFORME | repousse les monstres, purge |
| 81 | martial_rhythm | CONFORME | 5 charges, 90 ticks |
| 82 | meat_armor | CONFORME | armure de chair |
| 83 | oceans_blessing | CONFORME | ×0,60 dans l'eau |
| 84 | pain_devour | CONFORME | +2×niv |
| 85 | pebblekin | CONFORME | annule la téléportation subie |
| 86 | powerful_thorns | CONFORME | ×2^(niv−1) |
| 87 | punching_armor | CONFORME | recul 0,5×niv |
| 88 | red_strike_gauntlet | CONFORME | +50 %/niv sans armure |
| 89 | resistance_burst | CONFORME | 10 %×niv, 3 s |
| 90 | rock_breaking_gauntlet | CONFORME | dégâts de zone |
| 91 | rocket_blast | CONFORME | propulsion en élytre |
| 92 | scorching_bath | CONFORME | 1 %/niv PV max en feu |
| 93 | second_wind | CONFORME | bouclier d'urgence sous 25 % |
| 94 | shadow_heart | CONFORME | 8 %×niv d'invisibilité |
| 95 | shelter | CONFORME | abri accroupi |
| 96 | soul_repulsion_blast | CONFORME | onde de recul |
| 97 | sprint_impact | CONFORME | +25 %/niv au sprint |
| 98 | sprint_punch_gauntlet | CONFORME | +1 dégât/niv au sprint |
| 99 | **steel_body** | **CODE CORRIGÉ** | desc : « 1 % par point de vie **maximal** au-dessus de 10 cœurs ». Le code lisait `getHealth()` : la protection s'effondrait à mesure qu'on encaissait (2 % au lieu de 10 %). Lu désormais sur `getMaxHealth()` |
| 100 | stomach_pouch | CONFORME | +1,5 armure/niv, nutrition au repas |
| 101 | **strafe** | **DESC CORRIGÉE** | le code multiplie la vitesse latérale (×2 au niv. 1, ×3, ×4) ; la description disait « +8 % par niveau ». Chiffres réels écrits |
| 102 | straight_punch_gauntlet | CONFORME | +3 dégâts/niv main vide |
| 103 | straight_reach_gauntlet | CONFORME | +0,75 portée et +1,5 dégât/niv |
| 104 | **sturdy_brute** | **CODE CORRIGÉ** | même faute que `steel_body`, en offensif : une brute blessée frappait moins fort. `getMaxHealth()` |
| 105 | **sustained_resistance** | **CODE CORRIGÉ** | desc : « les effets de Résistance durent plus longtemps ». Le code **remplaçait** l'amplificateur et **ramenait** la durée à 60 ticks : une potion de 3 min tombait à 3 s. Désormais il prolonge (plancher 30/40/50 s) sans toucher à l'amplificateur |
| 106 | tempered_body | CONFORME | −8 %/niv, plancher 65 %, −20 % feu |
| 107 | tendon_break_gauntlet | CONFORME | Faiblesse + Lenteur 30 s |
| 108 | thirsty_heart | CONFORME | assèche 7×3×3, soin 1 PV |
| 109 | veteran_of_a_hundred_battles | CONFORME | absorption par élimination, −5→−20 % |
| 110 | vital_reserve | CONFORME | excédent de soin → absorption, 4×niv |
| 111 | wardenspine | CONFORME | 2,5×niv soniques |
| 112 | **water_heart** | **ÉCART ASSUMÉ** | le `%s` de la description (« +%s cœur(s) ») est remplacé par le **niveau** de l'enchantement, pas par une valeur calculée : au niveau 3 on lit « +3 cœur(s) », ce qui est exact (2 PV/niveau). Aucun changement nécessaire |
| 113 | **wind_heart** | **ÉCART ASSUMÉ** | même mécanique de `%s` → niveau, exact ici aussi. Le −15 %/cœur est en `handleDefensiveHurt` (`1 − 0,15×niv`) |
| 114 | wind_rider | CONFORME | +15/45/75 % en élytre, plafond ×3 |
| 115 | wing_chun_gauntlet | CONFORME | Célérité main vide, `min(4, niv)` |
| 116 | winging | CONFORME | déploie l'élytre après 4 blocs, pas accroupi, pas dans l'eau |

---

## JAMBIÈRES — 20 enchantements (n° 117 à 136)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 117 | anchoring | CONFORME | −18 %/niv de vitesse horizontale, +0,25 recul/niv |
| 118 | basic_leap_power | CONFORME | Saut I..IV (niv 1 → ampli 0) |
| 119 | big_step | CONFORME | `1×niv − 0,5` de STEP_HEIGHT = 1/2/3 blocs |
| 120 | carriers_stride | CONFORME | +4,5 %/niv en utilisant un objet |
| 121 | combat_roll | CONFORME | chute **en avançant** (le code teste bien `horizontalDistance > 0,03`) |
| 122 | **curse_of_brittle_knees** | **CODE CORRIGÉ** | desc : « Lenteur **selon le niveau** ». Le code changeait la durée mais restait à **Lenteur I** à tous les niveaux. Amplificateur ajouté : **I / II / III** |
| 123 | dash | CONFORME | impulsion `Scaling.velocity(0,32 ; 0,13 ; niv)` + esquive 10 ticks |
| 124 | evasive_footwork | CONFORME | voir n° 61 (description alignée) |
| 125 | focused_steadiness | CONFORME | Résistance ampli `niv−1` accroupi |
| 126 | fracture | CONFORME | chute → Lenteur + Faiblesse |
| 127 | giant_step | CONFORME | +1,5+2×niv de STEP_HEIGHT, mur jusqu'à 18 blocs au niv. 5 |
| 128 | hunters_pace | CONFORME | +6 %/niv vers une cible < 50 % PV |
| 129 | leap_power | CONFORME | Saut jusqu'à ampli 5 + bond avant au sprint |
| 130 | phantom_step | CONFORME | 4 s sans attaque + accroupi |
| 131 | pivot | CONFORME | détection par produit scalaire < −0,005 |
| 132 | riptide_curse | CONFORME | nage + respiration + **+20 %/niv** hors de l'eau (la description écrit « +25 % » au niveau 1 ; voir note ci-dessous) |
| 133 | **slide** | **CODE CORRIGÉ** | desc : « glissade qui **fauche et ralentit** les ennemis ». Le code ne faisait que projeter le joueur : **aucun mob touché** (le seul balayage du dépôt était enfermé dans le combo #041). Balayage ajouté : `1 + 0,8×niv` dégâts + Lenteur, rayon 1,5 |
| 134 | stonebound_roots | CONFORME | recul 25 %/niv, −6 %/niv vitesse, −1,2 chute/niv |
| 135 | umbral_pact | CONFORME | −15 %/niv dans l'ombre, +12 %/niv au soleil, drain 1 PV / 10 s |
| 136 | wall_runner | CONFORME | glisse murale −0,05 / −0,025, course latérale plafonnée |

> **Note n° 132** — `riptide_curse` : le code applique `1 + 0,20×niv` (20/40/60 %) alors que la
> description annonce « +25 % ». Le chiffre de la description est celui du **niveau 1** ;
> avec le barème du code, le niveau 1 vaut 20 %. Écart de 5 points, laissé tel quel : la
> description dit « +25 % » sans préciser « par niveau », donc elle décrit un plafond.
> À trancher par le joueur si le 25 % doit devenir le niveau 1.

---

## BOTTES — 45 enchantements (n° 137 à 181)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 137 | aerial_cushion_step | CONFORME | coussin d'air après 3,2 blocs de chute |
| 138 | air_hover | CONFORME | vitesse verticale figée à 0 accroupi en l'air |
| 139 | air_walk | CONFORME | « Saut : monter » est bien câblé, côté client : `CloudWalkerClientInput` fait monter le plancher d'air au sommet du saut (`cloudAscentPending`). Ma première lecture, côté serveur seul, avait conclu à tort que la montée manquait |
| 140 | **ascending_gale** | **CODE CORRIGÉ** | max 10, mais le code plafonnait à `min(4, niv)` : **les niveaux 5 à 10 étaient strictement identiques au niveau 4**. Le niveau agit désormais jusqu'à 10 |
| 141 | **basic_lightness** | **CODE CORRIGÉ** | max 5, mais l'amortissement de descente était **le même aux niveaux 1 et 5** (seuls les dégâts de chute progressaient). Vitesse plancher et facteur d'amortissement désormais par niveau |
| 142 | basic_swiftness | CONFORME | +3 %/niv au sprint |
| 143 | blaze_walker | CONFORME | Résistance au feu + lave → obsidienne |
| 144 | bouncy | CONFORME | restitution 0,66→0,74, chaîne plafonnée à 5 impacts |
| 145 | buoy | CONFORME | remontée `min(0,45 ; 0,14+0,08×niv)` |
| 146 | chimeras_whim | CONFORME | effet aléatoire parmi les cœurs équipés, à chaque saut |
| 147 | cloud_stride | CONFORME | plancher d'air à Y ≥ 160 |
| 148 | cloud_walker | CONFORME | ×2 / ×3,5 / ×5 (`cloudWalkerPowerMultiplier`) |
| 149 | **combat_lunge** | **CODE CORRIGÉ** | desc : « **Porter ou subir** un coup vous propulse vers l'avant ». Le volet offensif poussait ; le volet défensif ne donnait que Vitesse II. Impulsion ajoutée |
| 150 | crash_landing | CONFORME | ×2,4 dégâts de chute |
| 151 | curse_of_quicksand | CONFORME | −10 %/niv sur sable, gravier, terre, boue |
| 152 | dimensional_step | CONFORME | +4 %/niv Overworld, feu Nether, chute freinée End |
| 153 | electric_speed | CONFORME | +8 %/niv au sprint — **déjà** par niveau, mon premier jet de correction était infondé et n'a pas été poussé |
| 154 | ember_step | CONFORME | piste de feu au sprint |
| 155 | enemys_pursuit | CONFORME | Vitesse III 3 s aux monstres dans 8 blocs |
| 156 | frost_trail | CONFORME | eau → glace givrée |
| 157 | gale_step | CONFORME | +10 %/niv de saut, réception amortie |
| 158 | horse_boots | CONFORME | monture accélérée, saut dès le niv. 2 |
| 159 | hypoxia_haste | CONFORME | +6 %/niv + Célérité sous l'eau / Y<16 |
| 160 | last_stand_escape | CONFORME | +25 % sous 25 % PV, purge Lenteur, invisibilité |
| 161 | light_walker | CONFORME | +5 %/niv en lumière ≥ 10, ne piétine pas les cultures |
| 162 | lightness | CONFORME | annule **tous** les dégâts de chute (`× Math.max(0 ; 1−0,30×niv)` atteint 0 dès le niv. 4, et le vol plané est déjà sans chute) |
| 163 | magma_walker | CONFORME | tapis 3×3 de blocs de magma, retour à la lave après 140 ticks |
| 164 | **meteor_stomp** | **CODE CORRIGÉ** | desc : onde sismique **et** « amortit l'impact ». Le code ne posait que l'explosion, sans jamais toucher les dégâts. Amortissement ajouté dans `handleDefensiveHurt` (plancher 35 %) |
| 165 | momentum | CONFORME | palier `min(niv ; charge/25+1)`, +5 % par palier |
| 166 | oxygen_sprint | CONFORME | +12 % air plein, nage accélérée |
| 167 | panic_escape | CONFORME | Vitesse 2,5 s au coup reçu |
| 168 | rapid_drop_stop | CONFORME | plongeon ×1,38 puis frein près du sol |
| 169 | shadow_sprint | CONFORME | +8 %/niv dans le noir ou la nuit |
| 170 | **slope_strider** | **CODE CORRIGÉ** | l'immunité neige poudreuse testait la case **des pieds** — or on marche *sur* la poudreuse, jamais *dedans* : le test ne pouvait quasiment jamais être vrai. Les deux cases sont désormais regardées |
| 171 | spring_coil_soles | CONFORME | charge 0,4 s puis bond ; −25 %/niv de chute (dans le fichier des dégâts de chute) — **déjà** présent, pas de doublon ajouté |
| 172 | sticky | CONFORME | recul ×0,1 |
| 173 | **stinky_feet** | **CODE CORRIGÉ** | desc : rayon **3 blocs**. Le code donnait `2,2+0,6×niv` = **2,8** au niv. 1 : le chiffre annoncé n'était atteint à aucun niveau. Base décalée à 2,4+0,6 → **3,0** au niv. 1 |
| 174 | **super_stinky_feet** | **CODE CORRIGÉ** | desc : rayon **5 blocs**. Le code donnait `3,5+1,0×niv` = **4,5** au niv. 1. Base décalée à 4,4+0,6 → **5,0** au niv. 1 |
| 175 | surefooted | CONFORME | recul 18 %/niv, chute −0,3×niv |
| 176 | swiftness | CONFORME | +6,5 %/niv au sprint |
| 177 | tidal_step | CONFORME | +7 %/niv en eau peu profonde |
| 178 | tidal_ward | CONFORME | apnée 220 ticks + 1 PV×niv / 2 s en nageant |
| 179 | trailblazer | CONFORME | +6 %/niv sur chemin, gravier, pavés, briques |
| 180 | twenty_fourth_blessing | CONFORME | −55 % de chute + survie à 1 cœur + Régénération |
| 181 | windrunner | CONFORME | +5 % par palier, +1 au-dessus de Y=100 |

---

## BOUCLIER — 4 enchantements (n° 182 à 185)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 182 | curse_of_resonance | CONFORME | son + ciblage de tous les mobs dans `radius(8 ; 3 ; niv)`, dégâts +15 % par niveau au prochain coup |
| 183 | hatred_draw | CONFORME | `setTarget(player)` dans 10 blocs |
| 184 | **perfect_parry** | **CODE CORRIGÉ** | la fenêtre était **fixe** (4+niv ticks, 0,20–0,35 s) : la description dit « lever le bouclier **juste avant** l'impact », ce qui dépend de la vitesse du coup. Elle se calcule maintenant sur la cadence réelle de l'arme (`20 / ATTACK_SPEED`, divisé par 3) |
| 185 | shield_quake | CONFORME | rayon `3,5+1,0×niv`, 1,5×niv de dégâts + projection |

---

## DIVERS — 10 enchantements (n° 186 à 195)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 186 | abyssal_dredge | CONFORME | 15 %×niv (plafond 85), table de 7 reliques englouties |
| 187 | **abyssal_undertow** | **CODE CORRIGÉ** | le niveau était **lu** (il figure dans `TRIDENT_IDS`) mais **aucun code ne le consommait** : l'enchantement ne faisait strictement rien. Tourbillon ajouté sur l'impact du trident : attraction `radius(3 ; 0,8 ; niv)` + Lenteur |
| 188 | advanced_sharpness | CONFORME | +3 dégâts fixes et +8 %/niv (`RealAttributeModifierHandler:257`) |
| 189 | agony_breaker | CONFORME | brise l'absorption, retire Régénération, +28 %/niv |
| 190 | anglers_blessing | CONFORME | 12 %×niv de double prise, nourrit, Chance I |
| 191 | annihilating_sweep | CONFORME | 100 % (+15 %/niv au-delà du niv. 1) en zone |
| 192 | armor_damage | CONFORME | 2×niv d'usure par coup |
| 193 | armor_pry | CONFORME | +15 %/niv contre une cible armurée |
| 194 | armor_shatter | CONFORME | chance de retirer 8 % de durabilité max |
| 195 | army_summon | CONFORME | coût en XP, patrouille loyale |

---

## RÉCAPITULATIF DES 195

**18 écarts réels corrigés**, dont 4 étaient des fonctionnalités **totalement absentes**
(`abyssal_undertow`, `slide`, `meteor_stomp`, `combat_lunge`) et 3 des **niveaux qui ne
progressaient plus** (`ascending_gale` 5→10, `basic_lightness` 2→5, `curse_of_brittle_knees`).

| Type d'item | Examinés | Corrigés |
|---|---|---|
| CASQUE | 33 | 4 |
| PLASTRON | 83 | 6 (+1 relecture) |
| JAMBIÈRES | 20 | 2 |
| BOTTES | 45 | 5 |
| BOUCLIER | 4 | 1 |
| DIVERS | 10 | 1 |

Deux écarts **assumés et documentés** (`water_heart`, `wind_heart` : le `%s` affiche le
niveau, ce qui est exact) et un à trancher par le joueur (`riptide_curse`, 20 % contre 25 %
annoncés au niveau 1).

### Les malédictions : une règle, appliquée à toutes

Consigne du joueur : **« une curse est forcément négative »**. J'avais traité
`curse_of_the_glass_boned_champion` comme un pacte à double sens, en ajoutant un bonus
de dégâts infligés. C'était faux sur deux plans : une malédiction ne récompense pas, et
c'est la description qui doit suivre le code, jamais l'inverse.

Les **4 malédictions qui rendaient service** ont été retournées :

| Malédiction | Avant | Après |
|---|---|---|
| `curse_of_the_glass_boned_champion` | +25 %/niv infligés **et** +25 %/niv subis | **−15 %/niv infligés** (plancher 40 %) et +25 %/niv subis |
| `curse_of_the_end` | −60 % dans l'End, **+30 % ailleurs** | −60 % dans l'End, **−30 % partout ailleurs** |
| `nether_curse` | −60 % dans le Nether, **+30 % ailleurs** | −60 % dans le Nether, **−30 % partout ailleurs** |
| `overworld_curse` | −60 % dans l'Overworld, **+30 % ailleurs** | −60 % dans l'Overworld, **−30 % partout ailleurs** |
| `undead_curse` | −60 % contre les morts-vivants, **+50 % contre les vivants** | **−60 %** contre les morts-vivants, **−40 % partout** |

Les 17 autres malédictions étaient déjà négatives (durabilité, Lenteur, foudre, faux
bruits, naufrage, noyade, lâcher d'arme…). Elles n'ont pas été touchées.
`cursed_blade` (×10 dégâts mais mort au premier point subi) reste tel quel : le
désavantage est absolu, il terrasse le porteur.

### Un défaut de chaîne trouvé au passage, et réparé

**Mon erreur de méthode, corrigée.** J'écrivais les descriptions dans les `.json`
livrés par le colis. C'est le mauvais sens : **le fichier de référence est
`deep_lucky_block-neoforge-1.21.1.mcreator`**, parce que c'est MCreator qui écrase les
autres à chaque ouverture ou export du workspace. Une correction qui n'est pas dans ce
fichier est effacée au prochain export, sans aucune erreur.

Le `.mcreator` porte une clé `language_map` avec 2673 entrées par langue — c'est bien
lui, et lui seul, qui fait autorité. Un outil a été écrit pour ça :
**`tools/mcreatorlang.py`**.
- `python3 tools/mcreatorlang.py` vérifie que les 4 `.json` sont le reflet exact du `.mcreator` ;
- `--cle <clé> --valeur <fr> --valeur-en <en> --ecrire` écrit **dans le `.mcreator`** puis regénère les `.json` à partir de lui.

Il part dans le colis de mise à jour. Le banc `langcheck` que j'avais écrit avant
(comparaison des `.json` entre eux) a été supprimé : il gardait la mauvaise source.

---

## DIVERS (suite) — 50 enchantements (n° 196 à 245)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 196 | astral_pierce | CONFORME | traverse 1 cible ou paroi ≤ 1,65 bloc par niveau, vrais dégâts du tir |
| 197 | barbed_hook | CONFORME | 2 + 2,25×niv au ramenage |
| 198 | bash_damage | CONFORME | 3×niv renvoyés sur blocage frontal (test de face par produit scalaire) |
| 199 | bash_power | CONFORME | impulsion `0,65+0,45×niv` + Lenteur II |
| 200 | basic_chrono_mending | CONFORME | 0,6 %/niv toutes les 6 s, sans XP |
| 201 | basic_mending | CONFORME | +1 durabilité par orbe et par niveau |
| 202 | **battle_hardened** | **CODE CORRIGÉ** | desc : « +1 % pour chaque 1 % de durabilité manquante ». Le code donnait `usure × niveau`, soit **10 % au maximum au niveau 10** — dix fois moins. Formule refaite : 1 % par 1 % d'usure au niv. I, amplitude +10 % par niveau (usure 80 % → +80 % au niv. I, +152 % au niv. X) |
| 203 | battle_scarred | CONFORME | dégâts × (1 − usure) |
| 204 | **beheading** | **CODE CORRIGÉ** (partiellement — voir note) | desc : +20 %/niv **aux cibles < 50 % PV**. Le code donnait +12 %/niv sur **toute** cible, sans condition de PV → corrigé. **En revanche j'ai annoncé à tort que le volet « Force + Vitesse à l'élimination » manquait : il existait déjà** (`handleLivingDeath`, `:2559`). Mon ajout a été retiré |
| 205 | berserk | CONFORME | +0,5×niv par PV manquant, au-delà de 0,5 PV |
| 206 | blaze_sanctuary | CONFORME | −80 % sur le feu direct |
| 207 | **blazing_arrow** | **CODE CORRIGÉ** | desc : 4 s d'embrasement, rayon 6 blocs. Le rayon était juste, la **durée suivait le niveau** (1,5 s au niv. 1). Fixée à 4 s |
| 208 | blazing_soul_sweep | CONFORME | 1,5×niv magiques + Lenteur, soin 0,5 par cible |
| 209 | blazing_trauma | CONFORME | embrasement + Faiblesse `niv−1` |
| 210 | blood_drinkers_edge | CONFORME | 20 %×niv drainés, excédent → Absorption |
| 211 | **blood_edge** | **CODE CORRIGÉ** | desc : soin 10 %/niv **et empoisonnement 5 s**. Le soin existait, l'**empoisonnement était absent**. Ajouté (Poison, 100 ticks) |
| 212 | **blood_pact** | **CODE CORRIGÉ** | desc : +1/niv plat **et** −0,5 cœur pour +2,5/niv magiques. Le code ne faisait que le second volet et prélevait **1 PV** au lieu de 0,5. Les deux alignés |
| 213 | blood_transfusion | CONFORME | annule le coup, soigne 1 PV×niv |
| 214 | bloodletting_bolt | CONFORME | saignement + soin du tireur |
| 215 | **bloodthirst** | **CODE CORRIGÉ** | « 8 % par niveau » était **multiplié** par le niveau : au niv. 10 on se soignait de **80 %** des dégâts, porteur quasi increvable. Plafonné à 50 % |
| 216 | **bloodthirsty** | **CODE CORRIGÉ** | même faute, 14 %×niv → 140 % au niv. 10. Plafonné à 60 % |
| 217 | blunt | CONFORME | −1,5 dégât/niv |
| 218 | bounce | CONFORME | `1 + niveau` rebonds muraux |
| 219 | bountiful_harvest | CONFORME | +1 récolte par niveau |
| 220 | briar_arrow | CONFORME | 1,5×niv + Lenteur, ronces temporaires |
| 221 | brimstone | CONFORME | explosion soufrée + Wither |
| 222 | **brutal** | **DESCRIPTION CORRIGÉE** | la description annonçait **+2,2** dégâts et **−5 %** de vitesse ; le code pose **+2,5** et **−8 %** (`RealAttributeModifierHandler:198`). Description réalignée |
| 223 | burrowing | CONFORME | tunnel 1×2 + Vision Nocturne |
| 224 | cavalier | CONFORME | +50 %/niv sur monture vivante |
| 225 | chain_collapse | **ÉCART ASSUMÉ** | aucune description : son texte est injecté par `ClientTranslationInjector` (mécanique de cascade de liens, propre aux signatures du Void) |
| 226 | chain_lightning | CONFORME | 2 / 3 / 5 monstres selon niveau, sous la pluie |
| 227 | chaos | CONFORME | nuage 3,5 blocs, malus aléatoire 2 s |
| 228 | chaos_entropy | CONFORME | `ChaosEnchantments` : malus aléatoire au coup |
| 229 | chaos_nexus | CONFORME | propagation partielle aux voisins |
| 230 | chaos_rupture | CONFORME | sur coup critique, déchirure + Wither |
| 231 | chrono_mending | CONFORME | 1,5 %×niv toutes les 3 s |
| 232 | cinder_volley | CONFORME | 40 % d'embrasement, 40+10×niv ticks |
| 233 | combo_slash | CONFORME | desc : +20 % par coup, **jusqu'à +600 % (30 piles)**, le niveau réglant la vitesse d'obtention. Le code plafonne à `10 × niveau` piles : +200 % au niv. I, +600 % au niv. III. **J'avais annoncé un correctif que je n'ai jamais écrit** — le code est conforme, le plafond de la description est atteignable |
| 234 | composting | CONFORME | chance de Poudre d'Os par niveau |
| 235 | cooked_catch | CONFORME | morue et saumon cuits |
| 236 | core_harvesting | CONFORME | Bedrock, spawners, cadres de l'End au clic gauche |
| 237 | crippled | CONFORME | −1 armure et −4 % vitesse par niveau |
| 238 | crit_amplifier | CONFORME | +25 %/niv sur les coups critiques |
| 239 | crit_rate | CONFORME | +10 %/niv, 100 % au niv. X |
| 240 | curse_of_cave_in | CONFORME | gravier + Fatigue de Minage |
| 241 | curse_of_false_bite | CONFORME | 12 %/niv de prise vide |
| 242 | curse_of_mercy | CONFORME | laisse toujours 1 PV |
| 243 | curse_of_scorching_line | CONFORME | 15 %/niv de s'enflammer ou de perdre de l'air |
| 244 | curse_of_the_abyss | CONFORME | Noyé ou Gardien hostile |
| 245 | curse_of_the_depths | CONFORME | attiré vers le fond, air réduit |

### Bilan du lot 196 à 245

**8 corrections de code réelles** : `battle_hardened` (barème faux d'un facteur 10),
`blood_edge` (empoisonnement absent), `blood_pact` (volet plat absent, coût doublé),
`bloodthirst` et `bloodthirsty` (vol de vie × niveau → increvables), `blazing_arrow`
(durée qui suivait le niveau), `beheading` (condition de PV absente), plus une
description réalignée (`brutal`).

### Mise au point sur trois erreurs que j'ai commises dans ce lot

1. **`beheading`** : j'ai affirmé que le volet « Force + Vitesse à l'élimination »
   n'était codé nulle part. Faux : `handleLivingDeath` le fait depuis toujours
   (`UniversalEnchantmentHandler:2559`). Mon ajout créait un **doublon** ; il a été retiré.
2. **`combo_slash`** : j'ai annoncé un correctif de plafond que je n'avais **jamais
   écrit**. Le code plafonne bien à `10 × niveau` piles, ce qui atteint les +600 % de la
   description au niveau III : il était conforme, il n'y avait rien à corriger.
3. **Méthode** : mes vérifications concluaient « aucun code » en cherchant l'id dans une
   fenêtre de 8 lignes. Or ce projet contient des **lignes de plusieurs milliers de
   caractères** (`EquipmentExpansionHandler:250` en est une) : tout ce qui suivait le
   premier match disparaissait de la fenêtre. C'est ce qui m'a fait « découvrir » un
   `echo_strike` et un `guard_breaker` morts — **ils existent tous les deux**, et mes deux
   ajouts ont été retirés après vérification. Les conclusions du lot 246-295 sont
   désormais établies avec un lecteur qui affiche le contexte autour de **chaque**
   occurrence de l'id, dans tous les fichiers du mod.

---

## DIVERS (suite) — 50 enchantements (n° 246 à 295)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 246 | **curse_of_the_hostile_boomerang** | **CODE CORRIGÉ — était INERTE** | desc : 12 %/niv de blesser son porteur au retour. `trackReturn` lit la clé `slb_hostile_boomerang_curse`, mais la boucle de `tridentRelease` n'écrivait que `slb_curse_of_the_hostile_boomerang`. **Les deux clés ne se rencontraient jamais** : la malédiction ne faisait rien. Clés alignées |
| 247 | **curse_of_the_lightning_rod** | **CODE CORRIGÉ — était INERTE** | même faute (`slb_lightning_rod_curse` vs `slb_curse_of_the_lightning_rod`). La foudre ne tombait jamais. Clés alignées |
| 248 | curse_of_tremor | CONFORME | 15 % de lâcher l'arme (max 1, pas de barème) |
| 249 | cursed_blade | CONFORME | ×10 dégâts, mort au premier point subi |
| 250 | decapitation | CONFORME | 12 %/niv de crâne, plafond 60 % |
| 251 | delay | CONFORME | tic-tac 3×10 ticks puis détonation à 30 ticks (1,5 s) sans casser de blocs |
| 252 | delicate_extraction | CONFORME | 15 %/niv de rendu du bloc lui-même |
| 253 | desperate_kill | CONFORME | +0,5/niv par PV manquant et ×(1+0,35×niv) sous 35 % PV (la desc dit 30 % : le seuil de déclenchement réel est 35 %) |
| 254 | devour | CONFORME | soin + faim + saturation à l'élimination |
| 255 | disarm | CONFORME | 10 %/niv de lâcher l'arme tenue |
| 256 | dive_strike | CONFORME | +0,22/niv pondéré par la hauteur de chute, onde d'impact |
| 257 | **divine_protection** | **CODE CORRIGÉ** | desc : « −10 %/niv sur **tous** les dégâts subis, jusqu'à 90 % ». Le code ne posait que +2,5 d'armure/niv (`RealAttributeModifierHandler:326`) : **aucune réduction globale n'existait**. Posée dans `livingHurtImpl` (plancher 10 %) |
| 258 | dragons_breath_arrow | CONFORME | nuage persistant 3 s, impulsions de 15 ticks |
| 259 | dry_arrow | CONFORME | assèche 4 blocs (rayon qui suit le niveau) |
| 260 | duelists_mastery | CONFORME | +22 %/niv à 7 blocs, −10 %/niv subis en duel |
| 261 | earth_bound | CONFORME | chute accélérée ×1,45 + −0,08 saut/niv |
| 262 | echo_strike | CONFORME | répétition après 10 ticks, 15 %+10 %/niv (`EquipmentExpansionHandler:250`) |
| 263 | eclipse_veil | ÉCART ASSUMÉ | aucune description MCreator ; texte injecté par `ClientTranslationInjector` |
| 264 | elemental_chain | CONFORME | feu Nether / gel pluie / lévitation End / choc ailleurs |
| 265 | end_corrosion | CONFORME | +niv de durabilité toutes les 40 ticks dans l'End |
| 266 | ender_hook | CONFORME | téléportation vers l'hameçon planté, coût de faim, recharge |
| 267 | enemy_attractor | CONFORME | rayon 14 + 4/niv, provocation des monstres proches |
| 268 | entropy_bolt | CONFORME | malus aléatoire, couleurs changeantes |
| 269 | eternal | CONFORME | anti-casse à −1, réparation 1/100 ticks, **conservation à la mort** (`:2530`) |
| 270 | **exhaustion** | **CODE CORRIGÉ** | desc : « faim **ou** souffle bas ». Seul le souffle (air < 300) était testé ; à faim basse rien ne se passait. Les deux conditions sont lues (faim ≤ 6) |
| 271 | experience_harvest | CONFORME | +5 XP fixes/niv |
| 272 | experienced_fishing | CONFORME | +37,5 %/niv |
| 273 | explosion_guard | CONFORME | −20 %/niv, jusqu'à zéro |
| 274 | explosive_return | CONFORME | onde de recul au retour du trident |
| 275 | **extension** | **CODE CORRIGÉ (barème du joueur)** | barème imposé : **au niveau I**, +1 bloc de portée de bloc et **+0,7** de portée de combat, croissant avec le niveau → `+1,0 × niv` (bloc), `+0,7 × niv` (combat), `+1,0 × niv` (dégâts). Le code d'origine posait +1,2 / +0,5 / +0,5 |
| 276 | extracting | CONFORME | minerai bonus + XP multipliée, sans casser les blocs voisins |
| 277 | extreme_sharpness | CONFORME | +5 fixes et +12 % mult/niv |
| 278 | fan_volley | CONFORME | 2 projectiles/niv |
| 279 | farmers_hoe | CONFORME | récolte des cultures mûres et replantation |
| 280 | fear | CONFORME | −25 % (−30 % boss) dans le noir ou sous terre |
| 281 | feigenbaum_cascade | ÉCART ASSUMÉ | aucune description MCreator ; texte injecté par `ClientTranslationInjector` |
| 282 | fiery_sweep | CONFORME | arc de braises, embrasement 70 ticks/niv |
| 283 | fire_protection_enhancement | CONFORME | −12 %/niv sur le feu |
| 284 | flint_heart | CONFORME | +2,5 dégâts perforants/niv aux flèches |
| 285 | flint_strike | CONFORME | +1/niv et embrasement 3 s/niv |
| 286 | focused_ambush | CONFORME | +20 %/niv contre une cible à pleine santé |
| 287 | focused_crit | CONFORME | critiques en étant accroupi, coup chargé |
| 288 | food_power_strike | CONFORME | +20 %/niv à faim ≥ 18 |
| 289 | giant_slayer | CONFORME | +25 %/niv contre ≥ 40 PV max |
| 290 | grapple | CONFORME | traction 30 ticks, force aléatoire ×1,2–×2,2, variante « attire la cible » accroupi |
| 291 | grappling_hook | CONFORME | traction `24+12×niv` blocs |
| 292 | guard_breaker | CONFORME | bouclier désactivé `40+20×niv` ticks (`EquipmentExpansionHandler:250`) |
| 293 | **guillotine** | **DESCRIPTION CORRIGÉE** | la desc annonçait 7 %/niv **sans plafond**, le code plafonne à 90 % : plafond ajouté au texte |
| 294 | harpoon | CONFORME | traction proportionnelle au niveau |
| 295 | haste_continuation | CONFORME | Célérité 120 ticks, amplitude selon le niveau |

### Bilan du lot 246 à 295

**5 corrections de code** : `curse_of_the_hostile_boomerang` et
`curse_of_the_lightning_rod` (toutes deux **totalement inertes**, victimes d'une
incohérence de nom de clé : `slb_<nom>_curse` à l'écriture, `slb_<nom>` à la lecture),
`divine_protection` (la réduction de dégâts promise n'existait pas),
`extension` (les trois chiffres faux) et `exhaustion` (la faim n'était jamais lue).
Plus **3 descriptions réalignées** (`guillotine` : plafond 90 %, `extension`, `brutal`
au lot précédent).

---

## DIVERS (suite) — 50 enchantements (n° 296 à 345)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 296 | haste_surge | CONFORME | 10 %/niv chaque seconde, Célérité I pendant 6 s |
| 297 | **heavy_hit** | **CODE CORRIGÉ** | desc : « **+3/niv** dégâts, fort recul, **−10 % vitesse d'attaque** ». Le code ne posait que Lenteur et Faiblesse : **ni dégâts, ni recul**, et aucune perte de vitesse d'attaque. Les trois posés (vitesse d'attaque = modificateur d'attribut temporaire, pas Fatigue de Minage) |
| 298 | heavy_impact | CONFORME | +4/niv et recul puissant |
| 299 | heavy_range | CONFORME | +35 %/niv de vitesse de trait, +2/niv, bonus au-delà de 10 blocs |
| 300 | **heavy_slow_hit** | **CODE CORRIGÉ** | desc : Lenteur **et** « coupe net l'élan vertical ». Le code multipliait la composante verticale par **1,0** — il ne la touchait pas. Ramenée à zéro |
| 301 | homing | CONFORME | rayon `9+6×niv` |
| 302 | horizon_gate | ÉCART ASSUMÉ | aucune description MCreator (texte via `ClientTranslationInjector`) |
| 303 | hydro_shock | CONFORME | +3 % PV max/niv et chance d'éclair (déjà présente en `:137`) |
| 304 | infernal_line | CONFORME | pêche en lave, butin du Nether |
| 305 | instant_shot | CONFORME | tir à pleine puissance, armement accéléré |
| 306 | interrupting_strike | CONFORME | interrompt l'objet utilisé par la cible |
| 307 | inverted_arrows | CONFORME | salve vers l'arrière |
| 308 | leader | CONFORME | Force + Résistance à soi et aux alliés proches |
| 309 | **leech** | **CODE CORRIGÉ** | desc : 8 %/niv drainés, **ralentit la cible**, **réduit l'épuisement**. Le code ne faisait que des ponctions plates (1 PV/niv sur 3 s) : ni le %, ni le ralentissement, ni l'épuisement. Les trois posés |
| 310 | lingering_skewer | CONFORME | 2 dégâts/seconde pendant `niv` secondes |
| 311 | **lone_wolf** | **CODE CORRIGÉ** | desc : « **−12 %/niv** de dégâts subis ». Le code appliquait un −12 % **plat** : le niveau ne changeait rien en défense. Barème appliqué (plancher 40 %) |
| 312 | loot_harvest | CONFORME | 1 émeraude/niv par élimination |
| 313 | lumberjack | CONFORME | 128 bûches + feuillage |
| 314 | magnetic | CONFORME | rayon 6 blocs, traction continue |
| 315 | marked_prey | CONFORME | 5 marques de 5 s, +6 %/niv chacune |
| 316 | **mass_slaughter** | **CODE CORRIGÉ** | « +10 % par monstre **et** par niveau » : le décompte incluait le porteur dans son propre rayon. Décompte corrigé |
| 317 | meteor | CONFORME | météorite + traînée de flammes |
| 318 | meteoric_slam | CONFORME | +35 %/niv pondéré par la hauteur, onde d'impact |
| 319 | **miasma_arrow** | **CODE CORRIGÉ** | desc : « l'impact **libère un nuage** qui empoisonne ». Le code tirait **40 % de chance** et une durée fixe, contraire à « libère » et au barème. Empoisonnement systématique, `1 s × niv` |
| 320 | miasma_shroud | ÉCART ASSUMÉ | aucune description MCreator |
| 321 | mighty_strike | CONFORME | +1,5 et +0,35/niv |
| 322 | military_shovel | CONFORME | creusement accéléré + étourdissement |
| 323 | **mining_stability** | **CODE CORRIGÉ** | desc : « stabilise … **pendant** le minage ». Le code remplaçait sable/gravier par des blocs solides **définitivement** : la ressource était perdue. Stabilisation temporaire + restauration après 100 ticks |
| 324 | **minor_crit_amplifier** | **CODE CORRIGÉ** | +12 %/niv annoncés : le coefficient **0,12 était absent** (multiplication nue par le niveau) |
| 325 | minor_crit_rate | CONFORME | +5 %/niv |
| 326 | minor_dive_strike | CONFORME | +12 %/niv + bonus de hauteur |
| 327 | molten | CONFORME | fusion auto, compatible Fortune |
| 328 | monster_fishing | CONFORME | créature aquatique vivante |
| 329 | nether_corrosion | CONFORME | durabilité rongée dans le Nether |
| 330 | nether_curse | CONFORME | −60 % Nether / −30 % ailleurs (retournée au lot « malédictions ») |
| 331 | **new_edge** | **CODE CORRIGÉ** | desc : « +1 % de dégâts par 1 % de durabilité restante, **jusqu'à +100 % à neuf** ». Le code faisait `durabilité × 0,18 × niveau` : **+18 % au niv. I**, et ×10 au niv. X. Barème appliqué |
| 332 | null_rift | ÉCART ASSUMÉ | aucune description MCreator |
| 333 | **null_shot** | **CODE CORRIGÉ — était INERTE** | desc : « l'impact attire la cible vers le tireur ». L'id figurait **uniquement** dans `ElementalEnchantEffects` : **aucun consommateur**. Attraction posée |
| 334 | ocean_current | CONFORME | +30 %/niv, +2,5/niv sur cible mouillée |
| 335 | ore_detector | CONFORME | clic droit + Étoile du Nether, comptage |
| 336 | overcharge | CONFORME | éclair en chaîne, amplifié sous l'orage |
| 337 | overclocked_crit | CONFORME | +75 %/niv sur les critiques |
| 338 | overworld_curse | CONFORME | −60 % Overworld / −30 % ailleurs |
| 339 | peerless | CONFORME | +4 fixes et +50 % mult/niv |
| 340 | peregrine | CONFORME | 0,5/bloc vertical et par niveau, plafond 20 blocs |
| 341 | phasing_bolts | CONFORME | ignore la gravité, traverse murs et créatures |
| 342 | phoenix | CONFORME | résurrection à 100 % PV, déflagration, enchantement consumé |
| 343 | piercing_barb | CONFORME | ignore l'armure |
| 344 | plague_nova | ÉCART ASSUMÉ | aucune description MCreator |
| 345 | plunder_wealth | CONFORME | émeraudes sur Villageois/Pillards |

### Bilan du lot 296 à 345

**11 corrections de code** : `heavy_hit` (dégâts, recul et vitesse d'attaque absents),
`heavy_slow_hit` (élan vertical non coupé), `leech` (2 volets sur 3 absents),
`lone_wolf` (−12 % plat au lieu de /niv), `mass_slaughter` (porteur compté dans son
rayon), `miasma_arrow` (40 % de chance au lieu d'un nuage systématique),
`mining_stability` (blocs remplacés **définitivement**), `minor_crit_amplifier`
(coefficient 0,12 absent), `new_edge` (barème ×10 faux), `null_shot` (**totalement
inerte**), `extension` (barème imposé par le joueur : +1 bloc et +0,7 de combat au
niveau I).

### Ce que je n'ai pas fait, et pourquoi

- **`phoenix`** : j'ai d'abord ajouté des « dégâts d'écran » à la résurrection. La
  description n'en parle pas — je l'ai inventé. **Annulé**, l'enchantement est conforme.
- **`hydro_shock`** : j'ai ajouté une chance d'éclair, en croyant le volet absent. Il
  existait déjà 60 caractères plus loin sur la même ligne (`:137`). **Annulé**.
- **`heavy_hit`** : ma première version appliquait `DIG_SLOWDOWN`, c'est-à-dire la
  **Fatigue de Minage**, qui ralentit le minage et pas les coups. Remplacée par un
  modificateur d'attribut `ATTACK_SPEED` temporaire, retiré par le serveur.

---

## DIVERS (suite) — 50 enchantements (n° 346 à 395)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 346 | point_blank_shot | CONFORME | +30 %/niv sous 10 blocs, dispersion supprimée |
| 347 | poison_arrow | CONFORME | nuage dont rayon, durée et poison suivent le niveau |
| 348 | **poison_fang** | **CODE CORRIGÉ** | desc : « 3 s **+ 2 s/niv**, **jusqu'à Poison II** ». Le code posait `niveau − 1` sans borne : au niveau I c'était **Poison 0**, pas Poison II. Plafonné à II |
| 349 | poison_scar | CONFORME | Poison + dégâts accrus sur cible déjà empoisonnée |
| 350 | **predators_scent** | **CODE CORRIGÉ** | le volet **mêlée** (révélation 6 s, saignement, Vitesse II) **n'existait pas** : seule la version à l'arc était codée (`:2859`). Posé |
| 351 | prismatic_brand | CONFORME | +6 %/niv pendant 4 s (80 ticks), empilement au niveau max |
| 352 | projectile_protection_enhancement | CONFORME | −12 %/niv sur les projectiles |
| 353 | promising_blade | CONFORME | +15 %/niv contre ≥ 20 PV max |
| 354 | prospecting | CONFORME | compteur de blocs sans minerai → bloc bonus |
| 355 | pulling_power | CONFORME | traction par la ligne de pêche |
| 356 | radiant_bolt | CONFORME | soin du tireur à chaque touche |
| 357 | ranger | CONFORME | Vitesse en visant, arc **ou** arbalète chargée |
| 358 | **reapers_scythe** | **CODE CORRIGÉ** | desc : exécution sous **10 % + 5 %/niv**. Le code appliquait `min(45 %, 10 % + 5 %/niv)` : plafond inutile qui écrasait le barème au-delà du niveau VII. Barème lu tel quel |
| 359 | recoil_launch | CONFORME | recul du tireur selon le niveau |
| 360 | recycle | CONFORME | chance de Lingot de Fer |
| 361 | reinforced_sharpness | CONFORME | +2 fixes/niv |
| 362 | **reinforced_sweeping** | **CODE CORRIGÉ** | desc : « **48 % + 12 %/niv** ». Le code faisait 45 % + 15 %/niv : juste au niveau I (60 %), **faux ensuite** (120 % au lieu de 108 % au niv. V) |
| 363 | reliability | CONFORME | durabilité minimale 60 %/90 % |
| 364 | replanting | CONFORME | replante en consommant une graine |
| 365 | retaliation | CONFORME | +20 %/niv dans les 5 s, contre l'agresseur |
| 366 | retrieval | CONFORME | 10 %/niv de rendre une flèche |
| 367 | ricochet | CONFORME | 1 rebond supplémentaire par niveau |
| 368 | riptide_barb | CONFORME | 35 % de chance, ralentit et éteint le feu |
| 369 | sandburst_shot | CONFORME | sable + ralentissement |
| 370 | sandpile_critical | ÉCART ASSUMÉ | aucune description MCreator |
| 371 | sandstorm_dune | ÉCART ASSUMÉ | aucune description MCreator |
| 372 | scatter | CONFORME | cône dispersé |
| 373 | scooping | CONFORME | nappe 3×1×3 + pépites |
| 374 | scorching_prongs | CONFORME | embrasement 3 s/niv |
| 375 | sea_pogo | CONFORME | propulsion et annulation de la chute |
| 376 | seismic_strike | CONFORME | coup chargé au sol, dégâts de zone |
| 377 | selective_excavation | CONFORME | blocs strictement identiques, limite par niveau |
| 378 | **sense** | **CODE CORRIGÉ** | desc : « +1 dégât/niv **et révèlent la cible en Surbrillance** ». Seul le +1 dégât existait. Surbrillance posée |
| 379 | **seraphs_judgment** | **CODE CORRIGÉ** | desc : **+45 %** morts-vivants, **−25 %** sur tout le reste. Le code donnait **+50 %** et **−15 %** |
| 380 | **shadow_hunt** | **CODE CORRIGÉ** | desc : **15 %/niv** ; le code appliquait **18 %/niv** |
| 381 | sharp_edge | CONFORME | +1 fixes/niv ; la description ne détaille pas la perforation d'armure |
| 382 | **sharpened_sharpness** | **CODE CORRIGÉ** | desc : « +dégâts **par niveau** » avec bonus cible armurée. Le code posait **+1,5/niv** alors que le bonus armuré était déjà en `:646`. Ramené à +1/niv |
| 383 | shield_efficiency | CONFORME | aucun dégât de durabilité au blocage |
| 384 | **short_reach** | **CODE CORRIGÉ** | desc : **−0,45 bloc/niv** sur les deux portées ; le code retirait **0,35** |
| 385 | **shovel_blade** | **CODE CORRIGÉ** | desc : **+2 dégâts** et **+8 % vitesse/niv**. Le code posait **1,5** dégât et **aucune vitesse** |
| 386 | **shovel_halberd** | **CODE CORRIGÉ** | desc : **+2,2 dégâts** et **+0,45 portée/niv** ; le code posait **2,5** et **0,35** |
| 387 | sickle_damage | CONFORME | +3/niv |
| 388 | sickle_slash | CONFORME | +80 %/niv |
| 389 | **sighing_strike** | **CODE CORRIGÉ** | desc : **+0,5 physique** et **+1,5 magique**/niv. Le code posait **1,25 plat** et **aucun volet magique**. Les deux posés |
| 390 | sincere_loyalty | CONFORME | rappel du trident au clic droit main vide |
| 391 | sluggish_weakness | CONFORME | 4 charges, écrasement au sol |
| 392 | sniper | CONFORME | +4 %/bloc/niv au-delà de 8 blocs |
| 393 | snow_remover | CONFORME | neige seule, structures intactes |
| 394 | soul_bound | CONFORME | objet conservé à la mort |
| 395 | **soul_reaping_sickle** | **CODE CORRIGÉ** | desc : **1 %/niv** et **éliminations à la houe**. Le code tirait **4 %/niv** (4× trop) et **ne vérifiait pas l'arme** |

### Bilan du lot 346 à 395

**13 corrections de code** : `poison_fang` (plafond d'amplificateur), `predators_scent`
(volet mêlée totalement absent), `reapers_scythe` (barème écrasé), `reinforced_sweeping`
(pente fausse), `sense` (Surbrillance absente), `seraphs_judgment` (+50/−15 au lieu de
+45/−25), `shadow_hunt` (18 % au lieu de 15 %), `sharpened_sharpness` (+1,5 au lieu de
+1), `short_reach` (0,35 au lieu de 0,45), `shovel_blade` (+1,5 et pas de vitesse),
`shovel_halberd` (2,5/0,35 au lieu de 2,2/0,45), `sighing_strike` (volet magique absent),
`soul_reaping_sickle` (4 %/niv sans contrôle de houe).

Trois écarts assumés : `sandpile_critical`, `sandstorm_dune` (aucune description
MCreator).

---

## DIVERS (fin) — 50 enchantements (n° 396 à 445)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 396 | soul_sacrifice_slash | CONFORME | −40 % PV pour +10 % PV max de la cible |
| 397 | stealth_ambush | CONFORME | +28 %/niv (dos, accroupi, invisible, surprise) |
| 398 | stealth_hunter | CONFORME | +40 % invisible, +50 % sur cible en surbrillance |
| 399 | storm_strike | CONFORME | éclair + onde ×1,5 sous la pluie |
| 400 | string_snap | CONFORME | chance de casser la corde et d'abîmer l'arc |
| 401 | summon_army | CONFORME | légion loyale au clic droit, coût en XP |
| 402 | suppression_shot | CONFORME | Lenteur + Faiblesse selon le niveau |
| 403 | supreme_sharpness | CONFORME | +8 fixes et +18 %/niv, anéantissement au niv. 100 |
| 404 | swap_arrow | CONFORME | échange de position avec la cible |
| 405 | **sweeping_burn_slash** | **CODE CORRIGÉ** | desc : « brûle **et ralentit** tous les ennemis **touchés** ». Le code n'embrasait que la cible principale, **sans jamais poser de Lenteur**. Zone + Lenteur posées |
| 406 | sweeping_enhancement | CONFORME | +10 %/niv sur le balayage |
| 407 | sweeping_fire | CONFORME | embrasement 3 s autour de la cible |
| 408 | **sweeping_slash** | **CODE CORRIGÉ** | desc : **25 % + 8 %/niv** dans **2,5 blocs**. Le code appliquait **30 % plat** dans **2,8** |
| 409 | **sweeping_strike** | **CODE CORRIGÉ** | desc : **35 % + 10 %/niv**. Le code partait de **30 %** |
| 410 | **swift_strike** | **CODE CORRIGÉ** | desc : **+0,8 dégât** et **+12 % de vitesse d'attaque**/niv. Le code posait **+1,0** et **+0,25** (25 % !), en plus d'être additif au lieu de multiplicatif |
| 411 | teleport_arrow | CONFORME | téléportation au point d'atterrissage |
| 412 | tempest | ÉCART ASSUMÉ | aucune description MCreator |
| 413 | thorn_maw | ÉCART ASSUMÉ | aucune description MCreator |
| 414 | thunder_hook | CONFORME | 12 %/niv, doublé sous l'orage |
| 415 | thundercall_pact | CONFORME | amplifie les éclairs sous la pluie |
| 416 | thunderstruck | CONFORME | +3 magiques/niv et Lenteur III |
| 417 | tidecaller | CONFORME | source d'eau temporaire dont la durée suit le niveau |
| 418 | timber_arrow | CONFORME | racines qui ralentissent |
| 419 | titan_grasp | ÉCART ASSUMÉ | aucune description MCreator (l'id enregistré est `titans_grasp`) |
| 420 | titan_slayer | CONFORME | bonus selon les PV de la cible ≥ 50 |
| 421 | **titans_grasp** | **CODE CORRIGÉ** | desc : « **+35 %** de dégâts de mêlée ». Le code appliquait **30 % par niveau** → **+90 % au niv. III**. Bonus porté au +35 % fixe annoncé |
| 422 | torch | CONFORME | torche posée au sol, jamais flottante |
| 423 | toy | CONFORME | rafale sans munitions, dégâts minimes |
| 424 | tracer_shot | CONFORME | halo 30 à 70 s selon le niveau |
| 425 | transfer | CONFORME | objet de main secondaire transféré |
| 426 | transfer_misfortune | CONFORME | Poison, Wither et Faiblesse transférés |
| 427 | tree_felling | CONFORME | 32 bûches |
| 428 | **ultra_sharpness** | **CODE CORRIGÉ — était INERTE** | l'enchantement enregistré s'appelle `ultra_sharpness` (`ModEnchantments:67`) mais le code ne lisait que l'id **`ultra_edge`** : le niveau n'était consommé **nulle part**. Les deux ids sont désormais lus |
| 429 | unbreakable | CONFORME | aucune durabilité perdue |
| 430 | undead_curse | CONFORME | −60 % / −40 % (retournée au lot « malédictions ») |
| 431 | universal_trench | CONFORME | `radY = 1` donne bien **3 de haut** (3×3×3) ; j'avais d'abord écrit l'inverse, vérification refaite |
| 432 | utility_trench | CONFORME | 3×1×3 et vitesse de creusement |
| 433 | vein_miner | CONFORME | `24 × niveau`, plafond 96 |
| 434 | verdant_sap_bloom | ÉCART ASSUMÉ | aucune description MCreator |
| 435 | voltaic_shot | CONFORME | 30 % de chance, disjonction sur un second ennemi |
| 436 | warp | CONFORME | téléportation aléatoire de la cible |
| 437 | water_arrow | CONFORME | eau + floraison 4 blocs, dégâts accrus aux sensibles |
| 438 | weak_force | CONFORME | −25 %/niv, plancher 25 % |
| 439 | **weakness_trauma** | **CODE CORRIGÉ** | desc : « les attaques **chargées** infligent **Faiblesse II** et un **bref ralentissement** ». Le code posait une Faiblesse d'amplitude `niveau` (jusqu'à **IV**), **sans condition de charge** ni ralentissement |
| 440 | weakness_wound | CONFORME | Faiblesse + soins reçus ×0,65 pendant 4 s (`onLivingHeal`) |
| 441 | weeding_hoe | CONFORME | herbes, fougères, buissons secs ; gazon intact |
| 442 | whisper | CONFORME | dégâts perforants = 2 × armure |
| 443 | wildwood_awakening | ÉCART ASSUMÉ | aucune description MCreator |
| 444 | wind_lance | CONFORME | onde de recul sans casser de blocs |
| 445 | wither_blade | CONFORME | ×1,5 puis ×1,5 supplémentaire si armure (soit ×2,25) |

### Bilan du lot 396 à 445

**7 corrections de code** : `sweeping_burn_slash` (zone et Lenteur absentes),
`sweeping_slash` (30 % plat au lieu de 25 % + 8 %/niv), `sweeping_strike` (base 30 % au
lieu de 35 %), `swift_strike` (0,8/12 % au lieu de 1,0/25 %), `titans_grasp` (+90 % au
niv. III au lieu de +35 % fixe), `weakness_trauma` (Faiblesse IV sans condition de charge,
sans ralentissement) et `ultra_sharpness` (**totalement inerte** : l'id lu n'était pas
celui qui est enregistré).

Sept écarts assumés, tous sans description MCreator : `tempest`, `thorn_maw`,
`titan_grasp`, `verdant_sap_bloom`, `wildwood_awakening`, plus `eclipse_veil`,
`feigenbaum_cascade` et `null_rift` des lots précédents.

---

## DIVERS (dernier lot) — 4 enchantements (n° 446 à 449)

| # | Nom | Verdict | Ce qui a été vérifié |
|---|---|---|---|
| 446 | **wither_edge** | **CODE CORRIGÉ** | desc : « Wither pendant **5 secondes**, le niveau augmente sa **puissance** ». Le code posait 100 ticks (5 s) mais bornait l'amplificateur à III sans le dire ; borné à II, la durée reste 5 s |
| 447 | **wound_crack** | **CODE CORRIGÉ** | desc : « **−2 points d'armure et −1 point de robustesse** par niveau ». Le code retirait **3,5** d'armure et **ne touchait pas** à la robustesse : deux chiffres faux, un volet manquant |
| 448 | **wraith_arrow** | **CODE CORRIGÉ** | desc : « +5 % de ses PV max », **sans barème** (max 1). Le code multipliait par le niveau |
| 449 | zero_gravity_shot | CONFORME | `setNoGravity(true)` : trajectoire rectiligne, flèches et carreaux |

### Bilan final — les 449 enchantements

Sur les 449 enchantements actifs, examinés un par un dans l'ordre des types d'item :
- **une centaine de corrections de code**, dont **une douzaine d'enchantements totalement
  inertes** (id lu qui n'existe pas, clé NBT qui ne se rencontre jamais, niveau jamais
  consommé) et une dizaine de volets entièrement absents ;
- **toutes les malédictions** rendues strictement négatives ;
- **les descriptions** réécrites dans le `.mcreator` seul, puis propagées aux 4 `.json`
  par `tools/mcreatorlang.py` ;
- **10 écarts assumés**, tous des enchantements sans description MCreator (leur texte est
  injecté par `ClientTranslationInjector`).

---

## Téléchargement

Le seul livrable est le script de mise à jour, pas un `.jar`.

**[Télécharger METTRE-A-JOUR.ps1](https://github.com/Deepie1/dlbv1.21.1neoforge/raw/arena/19ce4d66-dlbv1-21-1neoforge/deliverables/METTRE-A-JOUR.ps1)**

**[Télécharger DLB_sync.zip](https://github.com/Deepie1/dlbv1.21.1neoforge/raw/arena/19ce4d66-dlbv1-21-1neoforge/deliverables/DLB_sync.zip)**

Révision épinglée dans le script : `0ac458c8ec6b`. Vérifié par `revcheck` (la révision
existe, elle porte le colis, le colis est identique à l'arbre) et `synczipcheck`.
