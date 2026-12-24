#!/usr/bin/env python3
from pathlib import Path
import json,zipfile,sys
sys.path.insert(0,'scratch/rdflow_lot_12')
from concepts import C, AURA_PALETTES
p=Path('deliverables/rdflow_lot_12');items=json.loads((p/'DETAILS_30.json').read_text());parts=json.loads((p/'INDEX_PARTIES.json').read_text())
assert len(items)==30 and sum(x['levels'] for x in items)==85
assert sum(bool(e['aura_levels']) for e in items)==28
readme='''# Lot 12 — enchantements 331 à 360

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 30 enchantements et leurs niveaux déclarés sont listés dans `DETAILS_30.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {len(x['enchantments'])} | {x['levels']} | {x['generators']} | {x['ui_estimate']} / 1000 |\n"
readme+='''
L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Formes des auras

Les 28 auras prévues ont chacune une direction décrite séparément selon l'effet : rebond sur un mur, récolte et replantation, fouille peu profonde ou profonde, courses murales et sauts dans les nuages, entre autres. `DIRECTIONS_AURAS.md` contient les 28 descriptions exactes. Aucun motif périodique commun n'est superposé au sprite : sa forme vient de RD Flow, puis elle est limitée autour du livre par les masques et rayons de progression. Cette limitation ou un sprite mal placé peut couper l'effet ou le rendre invisible.

Chaque aura dispose de sa propre palette thématique, indépendante de la couverture. Les auras partent de la couleur de leur sprite, ajustée pour un contraste avec la **couleur de base** de la couverture. Leur alpha décroît vers l'extérieur et les bords, avec trois pixels sans aura aux limites du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Le contraste est calculé avant transparence et n'est pas garanti après composition sur un fond ou contre chaque partie du livre ; Minecraft peut aussi seuiller l'alpha. Les prompts ne garantissent pas que les dessins réels seront différents ou visibles.

Les emblèmes suivent les mécaniques : une flèche rebondit sur un mur pour `bounce` (pas sur une créature), une houe Minecraft apparaît avec un œuf pour `soul_reaping_sickle`, et les deux fouilles partagent leur pelle mais utilisent une structure d'aura propre à leur profondeur. Ces directions sont des consignes, pas des rendus vérifiés.

## Ressources et calcul

Les nœuds `LoadImage` gardent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Logo et petits sprites visibles ont des calculs distincts. Les livres sans petits sprites n'exécutent aucun générateur décoratif séparé. Les logos et outils sont demandés détaillés, épais et carrés, dans un style pixel art Minecraft. La taille de chaque logo reste fixe entre ses niveaux. Utility Trench / Universal Trench et Big Step / Giant Step partagent chacun leurs générateurs et prompts de base ; leurs couleurs, tailles et effets différencient leurs versions. Pour ces familles, la teinte ne mélange que 20 % de la couleur réglée au motif, pour éviter d’écraser ses couleurs naturelles.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban est fixe par enchantement, mais son aspect ombré peut varier. Les 4 boucles recolorées suivent le plan global de 67 sur 449 ; ce sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut faire perdre des détails.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les formes, la visibilité et le contraste effectif des auras doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
'''
(p/'LISEZ-MOI.md').write_text(readme)
lines=['# Lot 12 — choix et prompts','','Les prompts sont des intentions, pas des images générées. Les couleurs de couverture et ruban sont les valeurs de base avant ombre.','']
for e in items:
 lines += [f"## {e['index']:03d} — {e['enchantment']}",'',f"**Niveaux :** 1–{e['levels']} · **Logo :** {e['logo_percent']} % par côté · **Petits sprites :** {'oui' if e['show_minors'] else 'non'} · **Aura :** {', '.join(map(str,e['aura_levels'])) or 'aucune'}",'',f"**Couverture :** `{e['palette'][0]}` · **Ruban :** `{e['band']}` · **Boucle :** `{e['material']}`",'',f"**Effet enregistré :** {e['effect_description']}",'',f"**Emblème :** {e['main_prompt']}",'']
 if e['minor_prompt']:lines += [f"**Petit sprite :** {e['minor_prompt']}",'']
 if e['aura_prompt']:lines += [f"**Aura :** {e['aura_prompt']}",'']
(p/'CHOIX_ET_PROMPTS.md').write_text('\n'.join(lines))
a=['# Directions individuelles des 28 auras','','Voici les consignes propres à chaque effet, avant les consignes techniques communes. Elles ne sont pas des rendus : le modèle et les masques peuvent ne pas les respecter.','']
for e in items:
 if e['aura_levels']:
  text=C[e['enchantment']][4];assert text in e['aura_prompt']
  a += [f"## {e['index']:03d} — {e['enchantment']} · niveaux {', '.join(map(str,e['aura_levels']))}",'',f"**Palette RD :** `{', '.join(e['aura_palette'])}`",'',text,'']
(p/'DIRECTIONS_AURAS.md').write_text('\n'.join(a))
zipname=Path('deliverables/rdflow_lot_12.zip')
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(p.iterdir()):
  if f.is_file():z.write(f,arcname=f.name)
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None and set(z.namelist())=={f.name for f in p.iterdir() if f.is_file()}
print('Archive',zipname,zipname.stat().st_size)
