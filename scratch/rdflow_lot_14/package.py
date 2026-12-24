#!/usr/bin/env python3
from pathlib import Path
import json,zipfile,sys
sys.path.insert(0,'scratch/rdflow_lot_14')
from concepts import C, AURA_PALETTES
p=Path('deliverables/rdflow_lot_14');items=json.loads((p/'DETAILS_30.json').read_text());parts=json.loads((p/'INDEX_PARTIES.json').read_text())
assert len(items)==30 and sum(x['levels'] for x in items)==86
assert sum(bool(e['aura_levels']) for e in items)==30
readme='''# Lot 14 — enchantements 391 à 420

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 30 enchantements et leurs niveaux déclarés sont listés dans `DETAILS_30.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {len(x['enchantments'])} | {x['levels']} | {x['generators']} | {x['ui_estimate']} / 1000 |\n"
readme+='''
L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Formes des auras

Les 30 auras prévues ont chacune une direction décrite séparément selon l'effet : représailles dirigées, sélection de blocs identiques, ronces à baies, recul de tir et lignes de pêche aux fonctions distinctes, entre autres. `DIRECTIONS_AURAS.md` contient les 30 descriptions exactes. Aucun motif périodique commun n'est superposé au sprite : sa forme vient de RD Flow, puis elle est limitée autour du livre par les masques et rayons de progression. Cette limitation ou un sprite mal placé peut couper l'effet ou le rendre invisible.

Chaque aura dispose de sa propre palette thématique, indépendante de la couverture. Les auras partent de la couleur de leur sprite, ajustée pour un contraste avec la **couleur de base** de la couverture. Pour ce lot, une aura est prévue dès le premier niveau pour chaque enchantement, avec un rayon progressif de 5 à 8 pixels (8 pour les enchantements à un niveau) et une intensité de base plus élevée que dans le lot précédent. Leur alpha décroît néanmoins vers l'extérieur et les bords, avec trois pixels sans aura aux limites du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Le contraste est calculé avant transparence et n'est pas garanti après composition sur un fond ou contre chaque partie du livre ; Minecraft peut aussi seuiller l'alpha. Les prompts ne garantissent pas que les dessins réels seront différents ou visibles.

Les emblèmes et auras suivent les mécaniques de chaque effet, détaillées dans `REVUE_MECANIQUES.md` : en particulier, la traction de la cible (`pulling_power`), la traction du joueur (`grappling_hook`) et sa téléportation (`ender_hook`) sont clairement différenciées. Ces directions sont des consignes, pas des rendus vérifiés.

## Ressources et calcul

Les nœuds `LoadImage` gardent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Logo et petits sprites visibles ont des calculs distincts. Les livres sans petits sprites n'exécutent aucun générateur décoratif séparé. Les logos et outils sont demandés détaillés, épais et carrés, dans un style pixel art Minecraft. La taille de chaque logo reste fixe entre ses niveaux. Aucune famille d’amélioration enregistrée ne comprend les enchantements de ce lot : chaque emblème possède donc son propre générateur.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban est fixe par enchantement, mais son aspect ombré peut varier. Les 5 boucles recolorées suivent le plan global de 67 sur 449 ; ce sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut faire perdre des détails.

## Point de divergence relevé

Pour `cooked_catch`, la description anglaise indique un poisson cuit en plus, mais le code actuel remplace le poisson cru par sa version cuite. Le motif suit l'implémentation : un seul poisson cuit. À confirmer si la description ou le code change.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les formes, la visibilité et le contraste effectif des auras doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
'''
(p/'LISEZ-MOI.md').write_text(readme)
review="""# Lot 14 — revue des mécaniques et directions visuelles

Les symboles et auras ci-dessous sont des **intentions de génération**, pas des images observées. Les effets ont été rapprochés du registre et du code côté Java ; les descriptions exactes et prompts complets se trouvent dans `CHOIX_ET_PROMPTS.md`.

| Enchantement | Mécanique clé et composition distinctive |
|---|---|
| retaliation | Réplique au même agresseur dans le délai : frappe entrante et flèche de retour opposées. |
| marked_prey | Une seule cible, cinq marques cumulables : cinq crans croissants, pas cinq cibles. |
| seismic_strike | Frappe chargée au sol : faille centrale et deux gradins sismiques asymétriques. |
| curse_of_mercy | Coup non létal : barre d’arrêt devant un cœur réduit à un point. |
| selective_excavation | Seuls les blocs identiques sont sélectionnés ; un bloc différent reste intact. |
| mining_stability | Sable et gravier maintenus temporairement : poutre de soutien et chute interrompue. |
| delicate_extraction | Bloc intact supplémentaire : extraction et petite copie, sans explosion. |
| prospecting | Plusieurs pierres puis minerai bonus : progression vers un minerai et sa copie. |
| replanting | Récolte puis graine compatible consommée : graine rendue à la même terre. |
| composting | Plante vers poudre d’os : feuilles descendantes et poudre blanche. |
| curse_of_cave_in | Gravier au-dessus et fatigue minière : chute verticale et crochet sombre. |
| tracer_shot | Cible marquée et lumineuse : bord doré et traînée persistante. |
| briar_arrow | Flèche blessante, ralentissement et ronces : tige épineuse issue du sol et baies rouges. |
| suppression_shot | Deux affaiblissements : flèche bleue vers le bas et lame grise brisée. |
| elemental_chain | Effet dépendant du contexte : feu, eau/froid, lévitation du End, choc ailleurs ; pas de chaîne de cibles inventée. |
| recoil_launch | Projectile à droite, recul du tireur à gauche : deux directions contraires. |
| ocean_current | Trident accéléré en eau/pluie et bonus sur cible mouillée : courant et goutte distincts. |
| perfect_parry | Bouclier levé juste avant l’impact : déviation, recul et ralentissement de l’attaquant. |
| curse_of_resonance | Son de blocage, monstres attirés et prochain coup amplifié : ondes et impact entrant. |
| pulling_power | La cible hameçonnée est tirée vers le joueur : flèche de retour vers la canne. |
| grappling_hook | Le joueur est physiquement tiré vers un bloc : flèche vers l’ancrage, sans portail. |
| abyssal_dredge | Trésors engloutis supplémentaires : prismarine et pépite remontées, pas de poisson doublé. |
| reliability | Équipement pêché peu endommagé : outil et jauge de durabilité presque pleine. |
| experienced_fishing | XP de prise augmentée : trois orbes vertes ascendantes. |
| infernal_line | Pêche dans la lave : ligne intacte, lave et trésor, distincts de la pêche cuite normale. |
| thunder_hook | Éclair possible sur la créature hameçonnée, au rembobinage : foudre à l’hameçon. |
| barbed_hook | Dégâts à la cible vivante au rembobinage : ardillon et blessure, sans foudre. |
| cooked_catch | L’implémentation remplace morue/saumon crus par leur version cuite : un poisson cuit. La description anglaise dit « aussi » ; divergence à vérifier si le jeu change. |
| anglers_blessing | Chance de doubler les prises alimentaires, faim et chance : deux poissons, étincelle et nourriture. |
| ender_hook | Téléportation du joueur vers un bloc sûr : disparition/réapparition séparées, pas une traction continue. |

Les 30 palettes et les 30 directions détaillées sont consultables dans `DIRECTIONS_AURAS.md`. Les tailles et variations de niveau restent des réglages de workflow ; leurs résultats visuels, la transparence effective et le contraste après composition ne sont pas garantis sans test réel.
"""
(p/'REVUE_MECANIQUES.md').write_text(review)
lines=['# Lot 14 — choix et prompts','','Les prompts sont des intentions, pas des images générées. Les couleurs de couverture et ruban sont les valeurs de base avant ombre.','']
for e in items:
 lines += [f"## {e['index']:03d} — {e['enchantment']}",'',f"**Niveaux :** 1–{e['levels']} · **Logo :** {e['logo_percent']} % par côté · **Petits sprites :** {'oui' if e['show_minors'] else 'non'} · **Aura :** {', '.join(map(str,e['aura_levels'])) or 'aucune'}",'',f"**Couverture :** `{e['palette'][0]}` · **Ruban :** `{e['band']}` · **Boucle :** `{e['material']}`",'',f"**Effet enregistré :** {e['effect_description']}",'',f"**Emblème :** {e['main_prompt']}",'']
 if e['minor_prompt']:lines += [f"**Petit sprite :** {e['minor_prompt']}",'']
 if e['aura_prompt']:lines += [f"**Aura :** {e['aura_prompt']}",'']
(p/'CHOIX_ET_PROMPTS.md').write_text('\n'.join(lines))
a=['# Directions individuelles des 30 auras','','Voici les consignes propres à chaque effet, avant les consignes techniques communes. Elles ne sont pas des rendus : le modèle et les masques peuvent ne pas les respecter.','']
for e in items:
 if e['aura_levels']:
  text=C[e['enchantment']][4];assert text in e['aura_prompt']
  a += [f"## {e['index']:03d} — {e['enchantment']} · niveaux {', '.join(map(str,e['aura_levels']))}",'',f"**Palette RD :** `{', '.join(e['aura_palette'])}`",'',text,'']
(p/'DIRECTIONS_AURAS.md').write_text('\n'.join(a))
zipname=Path('deliverables/rdflow_lot_14.zip')
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(p.iterdir()):
  if f.is_file():z.write(f,arcname=f.name)
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None and set(z.namelist())=={f.name for f in p.iterdir() if f.is_file()}
print('Archive',zipname,zipname.stat().st_size)
