# Audit des prompts, couleurs, auras et ombres

## Ombre restaurée

Sur les 598 compositions, le shader d'origine applique de nouveau l'ombre finale selon la valeur du masque d'ombres, y compris sur le ruban et toute autre zone que ce masque couvre. Le coefficient progressif et les données des masques ne sont pas changés. La couleur de base du ruban est fixe, mais son apparence ombrée peut changer selon le niveau. Aucun rendu réel ou GPU n'a été effectué.

## Résultat de la vérification des prompts

**Les 150 enchantements n'ont pas chacun un prompt de logo différent.** Les 13 familles ci-dessous partagent intentionnellement leurs vrais générateurs et prompts de base : il y a 125 prompts/générateurs de logo distincts pour 150 enchantements, et aussi 125 pour les sprites complémentaires. Les couleurs et/ou dimensions sont réglées séparément. Ce partage est conservé selon le choix explicite de l'utilisateur, notamment pour l'épée des Sharpness ; les prompts ne sont donc pas uniques par enchantement.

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

Les 125 prompts de petits sprites ont chacun reçu une phrase propre à leur sujet : forme, arêtes, facettes, couleurs ou traits distinctifs. Le partage des bases et les 125 générateurs existants sont conservés ; seules leurs descriptions changent. Sur les 150 entrées, la section avant les consignes communes fait désormais 35 à 63 mots, et le prompt complet 152 à 180 mots. Cette mesure inclut le préambule technique ; la longueur ne démontre ni la qualité ni la lisibilité du résultat.

Quarante enchantements ne montrent pas de petits sprites. Leurs générateurs restent présents et peuvent être exécutés et facturés ; enrichir leurs prompts ne les active pas dans la composition. Les prompts des logos représentant des épées ou outils et certains petits objets correspondants ont ensuite été précisés pour demander un style Minecraft légèrement plus épais, en conservant les générateurs communs aux familles. Les auras conservent leurs directions individuelles.

Les palettes RD Flow des logos et petits sprites sont vides : leurs prompts peuvent décrire certaines couleurs, mais le modèle n'est pas verrouillé à une palette. On ne peut donc pas garantir les couleurs ni la reconnaissance de ses dessins sans rendu réel.

## Colorimétrie des parties

Chaque enchantement a un réglage RVB de couverture et de bandeau (150 de chaque), fixe comme valeur d'entrée entre ses niveaux. Le bandeau reçoit ensuite l'ombre du masque. Les 150 boucles ont aussi un réglage : 22 recolorées, 128 à l'original. Les 150 réglages de pages et d'aura sont actuellement sur `16777216` : **pages originales et couleur de départ issue du sprite d'aura**, pas des couleurs personnalisées définies pour chaque livre. La couleur d'aura est ensuite éclaircie ou assombrie en fonction de la couverture, comme décrit dans `AUDIT_CONTRASTE_OUTILS.md`. Les couleurs d'aura sont guidées par la palette envoyée au générateur, sans garantie visuelle. Les masques locaux ne sont pas prouvés identiques aux ressources Cloud hachées.

## Auras

46 enchantements ont un générateur d'aura, avec les niveaux listés dans `CHOIX_DES_LOGOS_ET_AURAS.md` ; tous n'en ont pas à chaque niveau. Les 46 utilisent seed 1002 et une palette, et leurs prompts ont été réécrits avec une direction propre à chaque enchantement, y compris `blood_pact` et `blood_transfusion`. Les autres paramètres RD sont inchangés. Le shader ne rajoute plus les motifs sinusoïdaux ni la recherche radiale ; le sprite et la variation de distance pilotent la forme. Son alpha est atténué vers l'extérieur et les bords, avant 3 pixels totalement sans aura au bord. Un sprite vide ou caché sous le livre peut rester invisible. Aucune visibilité réelle n'a été vérifiée ; voir `AUDIT_AURAS_TRANSPARENCE.md`.

## Limites

Tests structurels, arithmétiques sur masques locaux et syntaxe uniquement : aucun sprite RD Flow, shader GPU, rendu Minecraft ou job Cloud n'a été exécuté. **Coût réel inconnu**. La projection reste approximative.
