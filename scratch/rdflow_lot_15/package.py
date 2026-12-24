#!/usr/bin/env python3
from pathlib import Path
import json,zipfile,sys
sys.path.insert(0,'scratch/rdflow_lot_15')
from concepts import C, AURA_PALETTES
p=Path('deliverables/rdflow_lot_15');items=json.loads((p/'DETAILS_29.json').read_text());parts=json.loads((p/'INDEX_PARTIES.json').read_text())
assert len(items)==29 and sum(x['levels'] for x in items)==83
assert sum(bool(e['aura_levels']) for e in items)==29
readme='''# Lot 15 — enchantements 421 à 449

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 29 enchantements et leurs niveaux déclarés sont listés dans `DETAILS_29.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {len(x['enchantments'])} | {x['levels']} | {x['generators']} | {x['ui_estimate']} / 1000 |\n"
readme+='''
L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Formes des auras

Les 29 auras prévues ont chacune une direction décrite séparément selon l'effet : pêche vide ou hostile, trajectoire de trident, recul vers le lanceur, rebond sur un bloc et vol au ras du sol, entre autres. `DIRECTIONS_AURAS.md` contient les 29 descriptions exactes. Aucun motif périodique commun n'est superposé au sprite : sa forme vient de RD Flow, puis elle est limitée autour du livre par les masques et rayons de progression. Cette limitation ou un sprite mal placé peut couper l'effet ou le rendre invisible.

Chaque aura dispose de sa propre palette thématique, indépendante de la couverture. Les auras partent de la couleur de leur sprite, ajustée pour un contraste avec la **couleur de base** de la couverture. Pour ce lot, une aura est prévue dès le premier niveau pour chaque enchantement, avec un rayon progressif de 5 à 8 pixels (8 pour les enchantements à un niveau) et le même réglage d’intensité renforcée que le lot 14. Leur alpha décroît néanmoins vers l'extérieur et les bords, avec trois pixels sans aura aux limites du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Le contraste est calculé avant transparence et n'est pas garanti après composition sur un fond ou contre chaque partie du livre ; Minecraft peut aussi seuiller l'alpha. Les prompts ne garantissent pas que les dessins réels seront différents ou visibles.

Les emblèmes et auras suivent les mécaniques de chaque effet, détaillées dans `REVUE_MECANIQUES.md` : en particulier, le harpon qui tire la victime vers le lanceur (`harpoon`), le courant qui attire vers l’impact (`abyssal_undertow`) et le rappel du trident à la main (`sincere_loyalty`) sont clairement différenciées. Ces directions sont des consignes, pas des rendus vérifiés.

## Ressources et calcul

Les nœuds `LoadImage` gardent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Logo et petits sprites visibles ont des calculs distincts. Les livres sans petits sprites n'exécutent aucun générateur décoratif séparé. Les logos et outils sont demandés détaillés, épais et carrés, dans un style pixel art Minecraft. La taille de chaque logo reste fixe entre ses niveaux. Aucune famille d’amélioration enregistrée ne comprend les enchantements de ce lot. Les cannes, tridents et élytres possèdent chacun un vocabulaire visuel commun, mais les effets ont leurs propres générateurs et compositions.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban est fixe par enchantement, mais son aspect ombré peut varier. Les 4 boucles recolorées suivent le plan global de 67 sur 449 ; ce sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut faire perdre des détails.

## Point de divergence relevé

L’analyse statique suggère que `homing` pourrait ne pas s’activer (clés différentes entre écriture et lecture). La limite de cibles de `chain_lightning` dans le handler diffère aussi de la description au niveau III. Voir `REVUE_MECANIQUES.md` ; aucun test en jeu n’a confirmé ces écarts. Les motifs illustrent les mécaniques annoncées.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les formes, la visibilité et le contraste effectif des auras doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
'''
(p/'LISEZ-MOI.md').write_text(readme)
review='# Lot 15 — revue des mécaniques et directions visuelles\n\nLes motifs et auras sont des **intentions de génération**, pas des rendus. Les descriptions et prompts complets sont dans `CHOIX_ET_PROMPTS.md`. Les éléments ci-dessous distinguent notamment vers qui va le mouvement et où se trouve l’impact.\n\n| Enchantement | Mécanique et composition propre |\n|---|---|\n| monster_fishing | Remonter une créature aquatique : calamar vivant tiré d’une eau peu profonde. |\n| curse_of_false_bite | Une touche semble normale mais ne donne rien : flotteur, éclaboussures et carré vide. |\n| curse_of_the_abyss | Prise hostile : noyé vert-bleu et signal rouge, distinct du calamar. |\n| curse_of_scorching_line | Punition au pêcheur : flamme hors de l’eau, bulle d’air qui disparaît sous l’eau. |\n| homing | Direction annoncée vers une cible : trident et trajectoire incurvée vers une créature. Voir anomalie potentielle ci-dessous. |\n| hydro_shock | Cible mouillée, sous la pluie ou brûlante : goutte et éclair à l’impact, sur la même cible. |\n| sincere_loyalty | Rappel manuel à main vide : flèche de retour vers la main ouverte. |\n| scorching_prongs | Cible incendiée par le trident : flammes sur la créature touchée. |\n| wind_lance | Impact repoussant : deux coins de vent vers l’extérieur, sans destruction du sol. |\n| harpoon | La créature touchée est attirée vers le lanceur : lien tendu et flèche vers la main. |\n| abyssal_undertow | Les créatures proches sont attirées vers l’impact : courants convergents, pas vers la main. |\n| chain_lightning | Sous la pluie, l’éclair rebondit de cible en cible ; voir écart de comptage ci-dessous. |\n| lingering_skewer | Dégâts répétés au fil du temps : trois traits rouges et une horloge. |\n| tidecaller | Impact sur un bloc : source d’eau temporaire au-dessus du bloc. |\n| sea_pogo | Impact sur un bloc en chute : grande flèche ascendante, rebond du joueur. |\n| explosive_return | Retour près du propriétaire : onde de recul émise depuis la main du lanceur. |\n| curse_of_the_hostile_boomerang | Retour dangereux : pointes et blessure sur la main du propriétaire. |\n| curse_of_the_lightning_rod | Lancer sous la pluie : éclair sur le lanceur, pas sur l’ennemi. |\n| curse_of_the_depths | Trident tenu sous l’eau : descente forcée et bulles d’air qui s’épuisent. |\n| aerodynamic | Vol à moindre traînée : sillages parallèles et réguliers, sans fusée. |\n| air_brake | Freinage horizontal et vertical en vol : barre d’arrêt devant les deux directions. |\n| winging | Déploiement automatique après chute : quatre repères de hauteur et ailes qui s’ouvrent. |\n| iron_wings | Armure ajoutée par les élytres : ailes métalliques et bouclier, sans vitesse fictive. |\n| rocket_blast | Fusée en vol : poussée vers l’avant et marques de recul sur les côtés. |\n| wind_rider | Accélération et sillage puissant : longues bandes de vent et flèche cyan. |\n| ground_skimmer | Vitesse conservée près du sol : deux sillages au-dessus d’un sol solide. |\n| curse_of_turbulence | Dérives latérales aléatoires, pires en orage : rafales irrégulières transversales. |\n| curse_of_brittle_wings | Usure répétée en vol : aile fendue, jauge et horloge. |\n| curse_of_the_sky_conductor | Orage : éclair sur le joueur équipé des ailes, pas sur une cible. |\n\n## Écarts à vérifier dans le jeu\n\n- **Homing :** l’analyse statique du handler montre un stockage générique `slb_homing` mais une activation qui lit `slb_homing_trident`. Cela pourrait empêcher l’autoguidage ; aucune exécution en jeu n’a confirmé l’effet. Le symbole illustre la mécanique annoncée.\n- **Chain Lightning :** la description annonce 2, 3 ou 5 cibles supplémentaires ; la boucle visible dans le handler borne les cibles supplémentaires à `1 + niveau`, soit 2, 3 ou 4. Un test en jeu reste nécessaire pour confirmer le comportement complet ; le symbole n’encode aucun nombre précis.\n\nLes 29 palettes et directions d’aura sont dans `DIRECTIONS_AURAS.md`. Les sprites d’un même type partagent un vocabulaire de base — canne, trident carré à trois pointes ou élytres — mais chaque effet a une génération et une composition propres : aucune famille d’amélioration enregistrée ne recoupe ce lot. Les prompts, la transparence et le contraste effectif exigent un test réel.\n'
(p/'REVUE_MECANIQUES.md').write_text(review)
lines=['# Lot 15 — choix et prompts','','Les prompts sont des intentions, pas des images générées. Les couleurs de couverture et ruban sont les valeurs de base avant ombre.','']
for e in items:
 lines += [f"## {e['index']:03d} — {e['enchantment']}",'',f"**Niveaux :** 1–{e['levels']} · **Logo :** {e['logo_percent']} % par côté · **Petits sprites :** {'oui' if e['show_minors'] else 'non'} · **Aura :** {', '.join(map(str,e['aura_levels'])) or 'aucune'}",'',f"**Couverture :** `{e['palette'][0]}` · **Ruban :** `{e['band']}` · **Boucle :** `{e['material']}`",'',f"**Effet enregistré :** {e['effect_description']}",'',f"**Emblème :** {e['main_prompt']}",'']
 if e['minor_prompt']:lines += [f"**Petit sprite :** {e['minor_prompt']}",'']
 if e['aura_prompt']:lines += [f"**Aura :** {e['aura_prompt']}",'']
(p/'CHOIX_ET_PROMPTS.md').write_text('\n'.join(lines))
a=['# Directions individuelles des 29 auras','','Voici les consignes propres à chaque effet, avant les consignes techniques communes. Elles ne sont pas des rendus : le modèle et les masques peuvent ne pas les respecter.','']
for e in items:
 if e['aura_levels']:
  text=C[e['enchantment']][4];assert text in e['aura_prompt']
  a += [f"## {e['index']:03d} — {e['enchantment']} · niveaux {', '.join(map(str,e['aura_levels']))}",'',f"**Palette RD :** `{', '.join(e['aura_palette'])}`",'',text,'']
(p/'DIRECTIONS_AURAS.md').write_text('\n'.join(a))
zipname=Path('deliverables/rdflow_lot_15.zip')
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(p.iterdir()):
  if f.is_file():z.write(f,arcname=f.name)
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None and set(z.namelist())=={f.name for f in p.iterdir() if f.is_file()}
print('Archive',zipname,zipname.stat().st_size)
