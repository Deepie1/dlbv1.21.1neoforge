#!/usr/bin/env python3
from pathlib import Path
import json,zipfile,collections
p=Path('deliverables/rdflow_lot_06');items=json.loads((p/'DETAILS_30.json').read_text());parts=json.loads((p/'INDEX_PARTIES.json').read_text())
assert len(items)==30 and sum(x['levels'] for x in items)==95
readme='''# Lot 06 — enchantements 151 à 180

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les fichiers en un seul job. Les 30 enchantements et tous leurs niveaux déclarés figurent dans `DETAILS_30.json` et `CHOIX_ET_PROMPTS.md`.

| Fichier | Livres | PNG finaux 64×64 | Générations RD Flow possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {len(x['enchantments'])} | {x['levels']} | {x['generators']} | {x['ui_estimate']} / 1000 |\n"
readme+='''
L'estimation inclut les PNG finaux ainsi que les aperçus et entrées des shaders GLSL ; la comptabilisation Cloud exacte reste à vérifier. Le workflow complet de construction n'est pas fourni comme job Cloud.

## Ressources et calcul

Les nœuds `LoadImage` conservent les noms hachés du workflow source. Si nécessaire, sélectionner manuellement `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. La correspondance exacte avec les ressources Cloud hachées n'a pas été démontrée : la vérifier avant exécution. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée du calcul.

RD Flow 64 natif 64×64, seed 1002, fond transparent, batch 1, 16 étapes ; seules les textures finales sont enregistrées, sans upscale. Le logo et les petits sprites visibles ont des calculs distincts. Pour les livres sans petits sprites, aucun générateur décoratif séparé n'est exécuté. Les membres Basic Chrono Mending / Chrono Mending partagent le même générateur et prompt de base, avec couleurs et taille différenciées. Leurs niveaux sont conservés.

Les 16 auras prévues possèdent chacune un prompt thématique. Leur alpha décroît vers l'extérieur, avec trois pixels sans aura au bord du 64×64 ; la silhouette du livre peut, elle, toucher le bord. Leur couleur est ajustée selon la couverture : contraste calculé sur la couleur RVB avant transparence, non garanti après composition. Un sprite vide ou masqué par le livre peut produire une aura invisible ; Minecraft peut seuiller son alpha. Les motifs déjà dessinés par le modèle ne sont pas garantis uniques.

L'ombre d'origine s'applique aussi au ruban et aux parties couvertes par son masque. La couleur de base du ruban reste fixe par enchantement, mais son aspect ombré peut varier. Les 5 boucles recolorées suivent le plan global de 67 sur 449 ; elles sont des teintes de la boucle existante, pas de nouvelles géométries de pierres. La projection et le recadrage restent approximatifs ; nearest peut perdre de petits détails.

## Coût et limites

Aucun rendu RD Flow, shader GPU, job Cloud, validation Minecraft ou contrôle visuel réel n'a été exécuté. La syntaxe des shaders a été compilée après adaptation GLSL ES 3.10 seulement. Les auras, leur contraste effectif, la géométrie projetée et les sprites doivent être vérifiés sur un petit test approuvé. Le coût Cloud réel est **inconnu** ; vérifier le prix avant tout lancement, aucune dépense n'a été engagée.
'''
(p/'LISEZ-MOI.md').write_text(readme)
lines=['# Lot 06 — choix et prompts','','Les prompts sont des intentions, pas des images générées. Les couleurs de couverture et de ruban sont les valeurs de base avant ombre.','']
for e in items:
 ix=e['index'];lines.extend([f"## {ix:03d} — {e['enchantment']}",'',f"**Niveaux :** 1–{e['levels']} · **Logo :** {e['logo_percent']} % par côté · **Petits sprites :** {'oui' if e['show_minors'] else 'non'} · **Aura :** {', '.join(map(str,e['aura_levels'])) or 'aucune'}",'',f"**Couverture :** `{e['palette'][0]}` · **Ruban :** `{e['band']}` · **Boucle :** `{e['material']}`",'',f"**Effet enregistré :** {e['effect_description']}",'',f"**Emblème :** {e['main_prompt']}",''])
 if e['minor_prompt']:lines.extend([f"**Petit sprite :** {e['minor_prompt']}",''])
 if e['aura_prompt']:lines.extend([f"**Aura :** {e['aura_prompt']}",''])
(p/'CHOIX_ET_PROMPTS.md').write_text('\n'.join(lines))
zipname=Path('deliverables/rdflow_lot_06.zip')
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(p.iterdir()):
  if f.is_file():z.write(f,arcname=f.name)
with zipfile.ZipFile(zipname) as z:
 assert z.testzip() is None and set(z.namelist())=={f.name for f in p.iterdir() if f.is_file()}
print('Archive',zipname,zipname.stat().st_size)
