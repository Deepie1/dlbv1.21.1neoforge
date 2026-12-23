# Audit des prompts, couleurs, auras et ombres

## Ombre restaurée

Sur les 598 compositions, le shader d'origine applique de nouveau l'ombre finale selon la valeur du masque d'ombres, y compris sur le ruban et toute autre zone que ce masque couvre. Le coefficient progressif et les données des masques ne sont pas changés. La couleur de base du ruban est fixe, mais son apparence ombrée peut changer selon le niveau. Aucun rendu réel ou GPU n'a été effectué.

## Résultat de la vérification des prompts

**Les 150 enchantements n'ont pas chacun un prompt de logo différent.** Les 13 familles ci-dessous partagent intentionnellement leurs vrais générateurs et prompts de base : il y a 125 prompts/générateurs de logo distincts pour 150 enchantements, et aussi 125 pour les sprites complémentaires. Les couleurs et/ou dimensions sont réglées séparément. Ceci était destiné à conserver la même forme dans une famille, notamment l'épée des Sharpness ; il faut choisir si cette contrainte doit céder la place à un générateur et prompt uniques pour chaque enchantement.

- `sharp_edge`, `reinforced_sharpness`, `sharpened_sharpness`, `advanced_sharpness`, `ultra_sharpness`, `extreme_sharpness`, `supreme_sharpness`
- `promising_blade`, `giant_slayer`, `titan_slayer`
- `bloodthirst`, `bloodthirsty`, `blood_drinkers_edge`, `blood_pact`, `blood_transfusion`, `blood_edge`
- `wither_edge`, `wither_blade`
- `minor_crit_rate`, `crit_rate`
- `minor_dive_strike`, `dive_strike`, `meteoric_slam`
- `sweeping_enhancement`, `reinforced_sweeping`, `annihilating_sweep`
- `sweeping_fire`, `fiery_sweep`
- `army_summon`, `summon_army`
- `tree_felling`, `lumberjack`
- `vein_miner`, `extracting`
- `echolocation`, `omniscient_perception`
- `basic_leap_power`, `leap_power`

Les prompts de logo complets font 150 à 200 mots et ceux des petits sprites 136 à 160 mots. **La longueur ne prouve pas un niveau de détail satisfaisant** : beaucoup de phrases sont communes. La partie décrivant spécifiquement le sujet principal fait 17 à 73 mots ; celle du petit sprite est de 12 mots ou moins pour 105 enchantements. Les petits objets méritent donc un travail de description plus précis. Quarante enchantements ne les affichent pas, mais les calculs restent dans les graphes.

Les palettes RD Flow des logos et petits sprites sont vides : leurs prompts peuvent décrire certaines couleurs, mais le modèle n'est pas verrouillé à une palette. On ne peut donc pas garantir les couleurs ni la reconnaissance de ses dessins sans rendu réel.

## Colorimétrie des parties

Chaque enchantement a un réglage RVB de couverture et de bandeau (150 de chaque), fixe comme valeur d'entrée entre ses niveaux. Le bandeau reçoit ensuite l'ombre du masque. Les 150 boucles ont aussi un réglage : 22 recolorées, 128 à l'original. Les 150 réglages de pages et d'aura sont actuellement sur `16777216` : **pages originales et couleurs issues du sprite d'aura**, pas des couleurs personnalisées définies pour chaque livre. Les couleurs d'aura sont guidées par la palette envoyée au générateur, sans garantie visuelle. Les masques locaux ne sont pas prouvés identiques aux ressources Cloud hachées.

## Auras

46 enchantements ont un générateur d'aura, avec les niveaux listés dans `CHOIX_DES_LOGOS_ET_AURAS.md` ; tous n'en ont pas à chaque niveau. Les 46 utilisent seed 1002 et une palette, et leurs 46 prompts sont maintenant distincts : ceux de `blood_pact` et `blood_transfusion` ont été précisés pour ne plus reproduire respectivement ceux de `bloodthirst` et `bloodthirsty`. Les autres paramètres de génération sont inchangés. Le shader ne peut pas créer une aura si le sprite est vide, et aucune visibilité réelle n'a été vérifiée.

## Limites

Tests structurels, arithmétiques sur masques locaux et syntaxe uniquement : aucun sprite RD Flow, shader GPU, rendu Minecraft ou job Cloud n'a été exécuté. **Coût réel inconnu**. La projection reste approximative.
