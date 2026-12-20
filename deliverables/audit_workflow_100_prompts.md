# Audit statique du workflow Black Magik — 100 prompts

**Fichier audité :** `deliverables/workflow_black_magik_100_prompts.json`, commit `f91ec32a5c2c95cc03732f594b4ed7f1e32ae557`. Le fichier n’a pas été modifié. Aucun workflow Comfy Cloud ni génération n’a été lancé.

## Résultats vérifiés

- Les 100 identifiants correspondent aux 100 premiers enchantements du registre local ; ils sont tous différents. Les deux prompts préexistants apparaissent en premier, ce qui explique que les sorties ne suivent pas strictement l’ordre du registre.
- Les 100 textes et les 500 sections `<obj_1>` à `<obj_5>` sont distincts par comparaison exacte ; les 100 préfixes de sortie sont différents. Les textes ont volontairement des instructions communes répétées : aucune comparaison textuelle ne prouve que les images seront visuellement uniques.
- Les 98 prompts de 003 à 100 contiennent chacun cinq à sept codes de couleur hexadécimaux ; aucune de ces 98 palettes n’est strictement identique à une autre en ensemble de codes. Les prompts 001 et 002, conservés tels que fournis, décrivent certaines couleurs mais n’ont pas de palette chiffrée dédiée.
- Le graphe contient 931 nœuds et 2 024 liens : identifiants et extrémités réciproques vérifiés, aucun cycle détecté. Les 100 sorties sont actives ; chaque sortie a un chemin statique vers son prompt, le texte commun, la référence, les boîtes, le masque, le modèle, la LoRA et le négatif. Chaque KSampler est à CFG 1,5. Ces contrôles ne prouvent pas que Comfy Cloud acceptera ou exécutera le workflow.
- Le masque et les modèles ne sont pas inclus dans le JSON. Les noms des deux images chargées dans les nœuds 54 et 78 sont des noms hashés : leur contenu effectif dans Comfy Cloud ne peut pas être confirmé à partir du JSON seul.

## Points à corriger ou arbitrer avant le test

1. **Forme du livre — consigne conservatrice présente.** Le texte commun 63 demande notamment « Preserve the recognizable silhouette, isometric perspective, page block, binding and ribbon » et « Keep the overall form and proportions close enough ». Il autorise aussi des transformations marquées intrinsèques à la couverture, aux pages et à la reliure. Ces instructions ne fixent pas une limite chiffrée, mais peuvent freiner les silhouettes très transformées. Le négatif 58 contient notamment `distorted book`, `unrecognizable book`, `missing pages`, `missing ribbon` et `changed perspective`. Les bandes de séparation et l’angle de référence sont des contraintes distinctes de la liberté de forme.
2. **Palettes 001–002.** Les deux anciens prompts ne précisent pas de palette hexadécimale propre ; 001 parle surtout de contraste clair/sombre et du ruban rouge, 002 mentionne cuir brun et cramoisi. Ils ont été préservés conformément à la demande antérieure, pas réécrits pendant cet audit. Ajouter une palette nécessite un choix quant à leur modification.
3. **Palettes proches malgré l’absence de doublon exact.** Par exemple 078 `sweeping_strike` / 086 `reinforced_sweeping` utilisent presque les mêmes gris-bleus ; 057 `poison_scar` / 085 `poison_fang` utilisent des verts et violets très proches. Les formes sont décrites différemment, mais aucune distinction visuelle n’est garantie. La proximité est évaluée approximativement en RGB ; ce n’est pas une mesure de qualité perceptuelle ni un résultat de génération. Les codes hexadécimaux sont du texte de prompt, pas une garantie de couleurs exactes ; la métadonnée `palette` des cinq boîtes est vide.
4. **Progression jusqu’à X incohérente entre séries.** Pour 001 et 017–023, 025–027, 030, le cinquième livre est explicitement le niveau V alors que le maximum déclaré dépasse V. D’autres prompts à maximum X donnent cinq propositions couvrant la progression, voire I/III/V/VII/X. Si les cinq propositions doivent couvrir jusqu’à X, il faut harmoniser ces douze prompts, sous réserve de préserver ou de faire autoriser la modification du prompt 001. Les maxima déclarés ne prouvent pas l’obtention normale, et cinq images ne constituent pas automatiquement dix textures.
5. **Commentaires techniques dans des prompts destinés au modèle.** Au moins 29 textes mentionnent `handler` et plusieurs discutent de code, d’incertitudes ou d’animations futures. Ces précautions sont utiles pour l’audit humain mais ne sont pas des descriptions visuelles ; elles peuvent alourdir ou brouiller le prompt. Les placer dans un rapport séparé et garder les consignes visuelles est une amélioration possible, sans garantie de résultat.
6. **Titres obsolètes.** Le titre du nœud 973 annonce encore « 32 sorties actives » et « 68 emplacements vides », alors que son texte et les modes indiquent 100 sorties actives. Le nœud 974 est intitulé « Black Magik 128 » mais sa valeur réelle est `klein_pixel_64.safetensors`, force 1. Ces intitulés sont trompeurs ; aucune valeur de modèle n’a été modifiée.
7. **Masque : un pixel à vérifier, sans le modifier.** Dans le fichier local `masque_zones_modifiables_livres-3.png` (960 × 160), le dernier espace transparent commence à x=794, tandis que la cinquième boîte du nœud 55 commence à x=793 et se termine à x=952. Le pixel x=793 est donc dans une bande rouge opaque du masque local. Si c’est bien le fichier chargé au nœud 78, la première colonne de la cinquième boîte recoupe cette bande. Le JSON ne prouve pas l’identité du fichier Cloud. Le nœud 79 `ImageToMask` est débranché ; les nœuds 85 et 88 utilisent la sortie MASK du nœud 78 (alpha inversé dans l’implémentation ComfyUI consultée). Aucun masque n’a été changé.
8. **Exécution et compatibilité.** 100 sorties sont actives ; elles peuvent consommer des crédits ou dépasser les limites du forfait. Les réglages sont reliés, mais la compatibilité réelle LoRA/modèle quantifié, l’interprétation des prompts longs, la protection des espaces, le rendu et la durée restent non testés. Les indications de mouvement décrivent des images figées ; elles ne créent pas d’animation.

## Inventaire des 100 prompts

Max. = maximum déclaré dans le registre, non preuve d’obtention normale. Les couleurs listées sont des références textuelles présentes dans les prompts, pas des couleurs garanties dans l’image. Nombre de caractères Python, espaces compris.

| N° | Identifiant | Max. déclaré | Caractères | Palette hexadécimale dans le prompt |
|---:|---|---:|---:|---|
| 001 | `supreme_sharpness` | 100 | 3380 | Aucune palette chiffrée dédiée |
| 002 | `blood_drinkers_edge` | 5 | 3344 | Aucune palette chiffrée dédiée |
| 003 | `feigenbaum_cascade` | 3 | 6282 | `#262533` `#545366` `#B7B4C4` `#59E4E6` `#A561DF` `#EB74BD` |
| 004 | `sandpile_critical` | 3 | 6188 | `#302C31` `#65616B` `#A39CA7` `#D3CDD0` `#66D8D6` `#A56BE0` |
| 005 | `titan_grasp` | 3 | 5834 | `#483323` `#554E49` `#857769` `#AE825E` `#D4B08A` |
| 006 | `miasma_shroud` | 3 | 5889 | `#4D6945` `#463451` `#7D9B4C` `#B4D36B` `#DBE7A0` `#77537F` |
| 007 | `plague_nova` | 3 | 5981 | `#3D5134` `#654F75` `#82A34B` `#B6D752` `#E4ED94` |
| 008 | `eclipse_veil` | 3 | 5912 | `#161222` `#2D224B` `#52377B` `#A16ED3` `#D7B7EA` `#F4E7CB` |
| 009 | `null_rift` | 3 | 5673 | `#100E19` `#38224B` `#70647A` `#9518E2` `#D7B4F7` `#4B5295` |
| 010 | `horizon_gate` | 3 | 5771 | `#111323` `#292944` `#4B5295` `#7951A6` `#9518E2` `#D7B4F7` `#D8D2A4` |
| 011 | `chain_collapse` | 3 | 5754 | `#171521` `#383146` `#716B83` `#7951A6` `#9518E2` `#D7B4F7` |
| 012 | `sandstorm_dune` | 3 | 5649 | `#513B2B` `#A9784B` `#C99A5B` `#E2BD7D` `#F1D9A6` `#6E7373` |
| 013 | `tempest` | 3 | 6521 | `#253C4D` `#677F8C` `#50B7BE` `#A8DDE0` `#E5F4EB` `#F2D277` |
| 014 | `thorn_maw` | 3 | 6305 | `#382719` `#76503A` `#D2BD82` `#31513A` `#5D8448` `#94B859` |
| 015 | `verdant_sap_bloom` | 3 | 6351 | `#4B3526` `#866244` `#3E7B45` `#88BA60` `#E2B84F` `#F1DDA2` |
| 016 | `wildwood_awakening` | 3 | 6302 | `#42372A` `#76624A` `#586C42` `#36563C` `#A8B57C` `#D7DEAE` |
| 017 | `advanced_sharpness` | 25 | 6300 | `#253B50` `#607D91` `#AEC6CF` `#70D5DF` `#D6B975` |
| 018 | `extreme_sharpness` | 20 | 6249 | `#262833` `#525D68` `#8F384A` `#C4D0D6` `#F5EFE7` |
| 019 | `ultra_sharpness` | 15 | 6164 | `#26253A` `#635C8A` `#ADB9D4` `#A889E3` `#E5E9F5` |
| 020 | `titan_slayer` | 10 | 6226 | `#373434` `#55545A` `#8B674A` `#BE8A51` `#C8B499` `#F1DFC2` |
| 021 | `giant_slayer` | 10 | 6117 | `#44372F` `#887B6C` `#738065` `#B9936B` `#D3C7AF` `#CCD8D6` |
| 022 | `swift_strike` | 10 | 6124 | `#25394B` `#4F7D9B` `#B6CED5` `#79DDE0` `#E7D4A7` `#D3B36D` |
| 023 | `extension` | 10 | 6413 | `#272B45` `#565173` `#77AFC6` `#B4E4DE` `#DBE3D8` |
| 024 | `cursed_blade` | 1 | 6249 | `#211D2A` `#51465F` `#B4AAA1` `#673443` `#D5CDCA` |
| 025 | `battle_hardened` | 10 | 6175 | `#654A37` `#494B4D` `#A27850` `#9B5550` `#CFBFA1` |
| 026 | `new_edge` | 10 | 6049 | `#343E50` `#BFCAD4` `#E9E7DB` `#86B6CA` `#D5BC7C` |
| 027 | `bloodthirst` | 10 | 6076 | `#4F2533` `#7D3345` `#BF4C51` `#D86C67` `#EAB9A7` `#302830` |
| 028 | `bloodthirsty` | 5 | 6108 | `#3E1F2B` `#7D2C3A` `#CF4A50` `#ECB1A6` `#83CDD2` |
| 029 | `blood_pact` | 5 | 6146 | `#542435` `#A93A4C` `#69476F` `#D589B2` `#E9D6BA` `#C2A46C` |
| 030 | `blood_transfusion` | 10 | 6156 | `#A54250` `#673043` `#D9807B` `#F0C5B0` `#E8D9BF` `#A3BB95` |
| 031 | `blood_edge` | 5 | 6146 | `#642437` `#BD4751` `#41634D` `#80AC67` `#E8D4B8` `#C4D493` |
| 032 | `wither_edge` | 5 | 6026 | `#242328` `#665F65` `#B2A6A1` `#514052` `#80515B` `#D5CBC3` |
| 033 | `wither_blade` | 1 | 6589 | `#25212C` `#66616A` `#B8ACA0` `#38343B` `#79647B` `#DFD4BD` |
| 034 | `crit_rate` | 10 | 6158 | `#1B2B47` `#506E8A` `#D9A93F` `#F5D77A` `#F3EAD4` `#A3453D` |
| 035 | `dive_strike` | 5 | 5954 | `#315774` `#536C7B` `#AAC9CE` `#293741` `#D1C3A1` `#F1EAD5` |
| 036 | `meteoric_slam` | 5 | 6117 | `#28252B` `#54362F` `#B4542C` `#EE9D38` `#F4D797` `#73615A` |
| 037 | `combo_slash` | 3 | 6091 | `#3C253A` `#624166` `#C4A9D0` `#B96E54` `#F1C6A6` `#262333` |
| 038 | `annihilating_sweep` | 5 | 6002 | `#27313A` `#536978` `#A8BBC2` `#E5E5D9` `#A99068` `#394953` |
| 039 | `fiery_sweep` | 5 | 5919 | `#2D2425` `#8F3327` `#DC6328` `#F6A83D` `#FFE399` `#604239` |
| 040 | `sweeping_burn_slash` | 5 | 6072 | `#44282A` `#CC4E2C` `#C47742` `#F0BD72` `#69505B` `#302D32` |
| 041 | `unbreakable` | 1 | 6168 | `#35444D` `#788E96` `#C7D2CF` `#E7DFCC` `#AE986F` `#252E34` |
| 042 | `soul_bound` | 1 | 6161 | `#29273F` `#514C79` `#5DA9A5` `#A5DFD2` `#E8E6D6` `#8D9BA4` |
| 043 | `beheading` | 5 | 6329 | `#482B30` `#66666B` `#AA654A` `#DD9A60` `#E4D4BE` `#29272B` |
| 044 | `decapitation` | 5 | 6156 | `#463730` `#C6B69A` `#E3D6BA` `#9F7950` `#292828` `#827A70` |
| 045 | `guillotine` | 10 | 6146 | `#343438` `#5D3439` `#92979A` `#A55549` `#D5D6CB` `#242327` |
| 046 | `summon_army` | 1 | 6328 | `#273D39` `#687A70` `#745F47` `#80BC91` `#E3DCC6` `#BAA16A` |
| 047 | `shadow_hunt` | 5 | 6009 | `#222334` `#49445F` `#465A72` `#A4B5BB` `#887B9D` `#CFCAC0` |
| 048 | `plunder_wealth` | 3 | 6171 | `#304039` `#62493B` `#218254` `#63C789` `#C0E4BC` `#B99A56` `#E5D9BC` |
| 049 | `weakness_wound` | 3 | 6017 | `#70494B` `#8A6F78` `#45464D` `#BC9696` `#DCCDC0` `#8B9990` |
| 050 | `weakness_trauma` | 3 | 6005 | `#35383F` `#6B6475` `#87949C` `#DFD9C6` `#9A8569` `#A69DA7` |
| 051 | `brutal` | 3 | 6010 | `#302C2C` `#78483B` `#AD6B50` `#605451` `#C6B8A5` `#DED0BC` |
| 052 | `mighty_strike` | 3 | 6011 | `#293D47` `#597984` `#B7A287` `#BCCDD0` `#E8DCCA` `#25323A` |
| 053 | `sighing_strike` | 3 | 7425 | `#283847` `#65A7A7` `#A5C4C4` `#DBE4D9` `#666E80` `#D7CFBD` |
| 054 | `flint_strike` | 3 | 7106 | `#333338` `#74716B` `#A0442B` `#DF6B2D` `#F6B34F` `#EAD8B4` |
| 055 | `promising_blade` | 3 | 7045 | `#304559` `#A5BAC1` `#45545D` `#C3A168` `#E6DFC9` `#252F37` |
| 056 | `minor_dive_strike` | 3 | 6802 | `#486878` `#718990` `#BCD0C9` `#E4D6BA` `#344852` `#C9D5CE` |
| 057 | `poison_scar` | 3 | 6964 | `#273C32` `#4B8D46` `#9BC85A` `#D4D66F` `#514254` `#D5D2B3` |
| 058 | `predators_scent` | 3 | 7029 | `#4A303A` `#A34C4D` `#61546C` `#E7A49A` `#E7D9C8` `#3C4651` |
| 059 | `sense` | 3 | 6857 | `#28374D` `#355C63` `#6DC6C6` `#C2EBDF` `#D2BD7A` `#E7E1D2` |
| 060 | `desperate_kill` | 3 | 7001 | `#35262C` `#794149` `#D98063` `#D3BBA8` `#494044` `#E8D5BE` |
| 061 | `food_power_strike` | 3 | 6781 | `#694938` `#C39555` `#D9BD82` `#4D5942` `#E9DAB7` `#3A3935` |
| 062 | `devour` | 3 | 6966 | `#452C38` `#7E434B` `#AD6460` `#D3A75F` `#E6D7C1` `#789986` |
| 063 | `experience_harvest` | 3 | 7247 | `#28443C` `#41956A` `#B4D76B` `#E6EDB8` `#95835F` `#DCD8BD` |
| 064 | `blaze_sanctuary` | 1 | 6943 | `#342E32` `#743E36` `#AE7650` `#E07A3A` `#E4CCAB` `#F2E5CB` |
| 065 | `straight_punch_gauntlet` | 5 | 6738 | `#745749` `#AE7958` `#3B4146` `#B1B8AC` `#E5D7BE` `#F2E5D0` |
| 066 | `lone_wolf` | 5 | 6714 | `#293746` `#353A40` `#9BA9A7` `#C8D1C6` `#625C70` `#D9D2BC` |
| 067 | `mass_slaughter` | 5 | 6688 | `#352D32` `#75474E` `#9F5E50` `#DF9B79` `#D9C9B8` `#514253` |
| 068 | `sluggish_weakness` | 5 | 6859 | `#55545E` `#363A44` `#87969A` `#766A7B` `#C8C8BB` `#D5CFBE` |
| 069 | `heavy_slow_hit` | 3 | 6687 | `#303D46` `#586F7D` `#87969A` `#CAD0C7` `#554E5F` `#DCD3BF` |
| 070 | `duelists_mastery` | 5 | 6619 | `#283A50` `#8CA6AC` `#B69B6A` `#DFDFCF` `#36545B` `#242E3C` |
| 071 | `sharp_edge` | 10 | 6703 | `#2E4053` `#4C6070` `#A5BBC2` `#E0E5D9` `#A89169` `#27343C` |
| 072 | `reinforced_sharpness` | 10 | 6689 | `#343C42` `#776656` `#85979A` `#C1C9C0` `#E4DDCD` `#293138` |
| 073 | `sharpened_sharpness` | 10 | 6813 | `#2B3B50` `#687E88` `#B0C6C9` `#27333C` `#AE956C` `#E3E2D3` |
| 074 | `blazing_trauma` | 5 | 6447 | `#342A2A` `#68443D` `#AF4830` `#DF7436` `#8F8177` `#E6D2B5` |
| 075 | `blazing_soul_sweep` | 5 | 6584 | `#253D47` `#3D8490` `#80C6CA` `#C8E9DE` `#504958` `#D8DDCF` |
| 076 | `sweeping_fire` | 5 | 6558 | `#46322B` `#973E2A` `#D96A2B` `#F3AC49` `#D8C7A5` `#322B28` |
| 077 | `sweeping_enhancement` | 5 | 6412 | `#31414A` `#728D96` `#C0D0CE` `#B9A47E` `#3D5960` `#E4DFCE` |
| 078 | `sweeping_strike` | 5 | 6483 | `#2E3B45` `#708996` `#B4C4C5` `#E6E6D7` `#A99675` `#43545B` |
| 079 | `sweeping_slash` | 5 | 6441 | `#382D3A` `#783B47` `#AF6064` `#D99D97` `#777A7B` `#DED4C4` |
| 080 | `agony_breaker` | 5 | 6563 | `#332D3B` `#BCA16D` `#D8CFB7` `#8C5258` `#827E82` `#4A4854` |
| 081 | `focused_ambush` | 5 | 6361 | `#253D48` `#69838A` `#BDCFCA` `#E7E3D2` `#B7A474` `#27333A` |
| 082 | `cavalier` | 5 | 6594 | `#503D35` `#886747` `#82949A` `#D1AC6C` `#E4D9C2` `#312E2E` |
| 083 | `leader` | 3 | 7019 | `#303C50` `#B99C66` `#829CA2` `#E4DFCC` `#3F6062` `#D6B77A` |
| 084 | `peerless` | 10 | 6670 | `#28394E` `#3A4652` `#A6BAC1` `#E4E9DE` `#C4AA78` `#6B728B` |
| 085 | `poison_fang` | 3 | 6676 | `#294036` `#487A50` `#99C45D` `#D1D677` `#534855` `#D7D6B9` |
| 086 | `reinforced_sweeping` | 5 | 6370 | `#303D45` `#718A91` `#B5C9C7` `#A9916E` `#E3E3D5` `#3A535A` |
| 087 | `lumberjack` | 5 | 6540 | `#594538` `#A47A50` `#D2B183` `#668253` `#394A38` `#E2D2B7` |
| 088 | `tree_felling` | 3 | 6638 | `#4E4037` `#84654B` `#CFAC7D` `#E4D4B7` `#352D2A` `#748162` |
| 089 | `extracting` | 1 | 6658 | `#36434A` `#6C7978` `#6DAC9A` `#C5DDC3` `#B9A06E` `#DED9C5` |
| 090 | `core_harvesting` | 1 | 6576 | `#353539` `#574666` `#C2B991` `#527C76` `#DEDAC4` `#27272D` |
| 091 | `molten` | 1 | 6543 | `#383536` `#76513E` `#DB8138` `#E8B35D` `#A5AAA1` `#E3D5BC` |
| 092 | `vein_miner` | 3 | 6745 | `#343E43` `#647570` `#65A59A` `#BCD8C1` `#AD986C` `#DDD6C0` |
| 093 | `burrowing` | 3 | 7313 | `#343F43` `#765F4B` `#87948D` `#668F85` `#BEDAC4` `#DED5BD` |
| 094 | `shovel_halberd` | 5 | 6829 | `#39464A` `#839A9B` `#80644D` `#CED7CF` `#B09B6E` `#E2D7C3` |
| 095 | `heavy_hit` | 3 | 6818 | `#404346` `#70564A` `#915D4C` `#B9C1B8` `#756D76` `#DED3C1` |
| 096 | `armor_pry` | 3 | 6809 | `#303D45` `#72858C` `#B9C8C8` `#A48C70` `#4E4651` `#DDDCD0` |
| 097 | `shovel_blade` | 3 | 6738 | `#31484D` `#718E94` `#C1D0C9` `#8A7058` `#B7A17D` `#E2D9C8` |
| 098 | `scooping` | 3 | 6661 | `#755E4A` `#C2A47C` `#50443A` `#8E9690` `#D6B56B` `#E3D5BA` |
| 099 | `snow_remover` | 1 | 6651 | `#E9F1ED` `#A8C5CD` `#6A8B98` `#65564C` `#8C9994` `#D9D4C2` |
| 100 | `phasing_bolts` | 1 | 6874 | `#2D304A` `#625674` `#70ADB2` `#C5E6DF` `#ACB9BF` `#DEDACB` |

## Portée de l’audit

L’unicité textuelle, les couleurs déclarées et le graphe sont vérifiés sur les 100 entrées ; la cohérence sémantique des effets a été examinée à partir du registre, des descriptions et d’exemples ciblés du code, mais pas prouvée exhaustivement pour toutes les mécaniques. Les 500 descriptions ne garantissent pas 500 dessins distincts. Pas de benchmark, test Cloud, aperçu généré, découpage ni redimensionnement effectués.
