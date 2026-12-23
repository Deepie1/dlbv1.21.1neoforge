#!/usr/bin/env python3
"""Package pre-built workflows and documentation, no generation occurs here."""
from pathlib import Path
import json,shutil,zipfile,re
r=Path('scratch/rdflow_lot_05');dest=Path('deliverables/rdflow_lot_05');full=Path('deliverables/rdflow_lot_05_full')
items=json.loads((r/'ordre_lot_05.json').read_text());idx=json.loads((r/'index.json').read_text());concept=json.loads((r/'concepts.json').read_text())
assert len(items)==30 and sum(x['levels'] for x in items)==72 and len(idx)==2
for f in ('reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png'):shutil.copyfile(full/f,dest/f)
readme='''# Lot 05 — enchantements 121 à 150

## Utilisation

Importer et exécuter **séparément** `lot_05_partie_01.json` et `lot_05_partie_02.json`. Les deux fichiers réunis produisent **72 PNG finaux 64×64**, sans upscale ni fichier image intermédiaire enregistré. Les nœuds GLSL peuvent néanmoins produire des aperçus temporaires.

| Partie | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for j in idx:readme+=f"| {j['part']:02d} | {len(j['names'])} | {j['levels']} | {j['generators']} | {j['estimated_ui_links']} / 1000 |\n"
readme+='''
Le nombre de liens inclut les images d'entrée et l'aperçu de chaque nœud GLSL ainsi que les PNG finaux. C'est une estimation, pas une mesure Cloud. Les deux familles et tous les niveaux de chaque enchantement restent dans une même partie.

## Logos et projection

RD Flow 64 produit le grand emblème et le petit sprite thématique par **deux calculs distincts**. Pour `echolocation` / `omniscient_perception` et `basic_leap_power` / `leap_power`, les deux membres de chaque famille partagent réellement les mêmes deux calculs, prompts et seed ; les couleurs originales des sprites sont conservées par défaut. Les six auras ont un calcul distinct chacune. Au total : **62 générations**, potentiellement payantes, seed **1002**, batch 1, 16 étapes, fond transparent et génération native 64×64.

Les shaders recadrent les sprites puis les projettent directement sur la couverture, sans rasteriser un montage à plat intermédiaire. La boîte du grand logo est réglable entre **40 et 90 % par côté**, avec une valeur définie pour chaque enchantement et constante entre ses niveaux. Le nœud `décalage vertical du logo` vaut -4 par défaut : 0 centre la boîte, les valeurs négatives la remontent (limites -12 à +12 et bornes de l'image). Les petits sprites sont asymétriques, jamais disposés comme quatre clous dans les coins. Le bandeau et la boucle restent devant les motifs, et les pages et la silhouette sont protégées.

La taille, le nombre et la position des petits sprites, les ombres et, pour certains enchantements, les auras évoluent avec les niveaux ; les enchantements à un seul niveau ne possèdent pas de progression. Les auras sont des images fixes, pas des animations. Elles sont prévues pour :
'''
for x in items:
 if x['aura_levels']:readme+=f"- `{x['enchantment']}` : niveaux {', '.join(str(n) for n in x['aura_levels'])}.\n"
readme+='''
## Ressources, coût et limites

Les trois images utilisées sont le livre original et les deux masques RGB. Si Cloud ne retrouve pas les noms hachés des nœuds `LoadImage`, sélectionner les PNG correspondants fournis. Leur identité avec les fichiers Cloud hachés d'origine n'a pas été démontrée : vérifier leur correspondance. L'image de couverture à plat incluse est une **référence approximative**, non utilisée dans le graphe.

**Aucun test Cloud, aucune inférence RD Flow et aucune exécution GPU n'ont été effectués.** Le coût, le comptage réel des liens, le dessin produit par RD Flow et la lisibilité des textures restent inconnus. Vérifier le coût avant toute exécution. Les contrôles effectués sont statiques, synthétiques et de syntaxe GLSL ES 3.10 adaptée.

La projection géométrique reste approximative et n'a pas été calibrée avec une mire réelle. Le recadrage et le nearest peuvent encore perdre des détails ; le bandeau peut masquer une partie du motif. Un sprite déjà vide ou mal dessiné ne peut pas être corrigé par le montage.

## Répartition
'''
for j in idx:
 readme+=f"\n### Partie {j['part']:02d}\n\n"+''.join(f"- `{name}`\n" for name in j['names'])
(dest/'LISEZ-MOI.md').write_text(readme)
choices='# Emblèmes du lot 05\n\nLes tailles concernent chaque côté de la boîte plate, pas la surface opaque réellement dessinée. Les descriptions ci-dessous sont les intentions, pas des rendus.\n\n| N° | Enchantement | Niveaux | Boîte | Emblème demandé |\n|---:|---|---:|---:|---|\n'
for x in items:
 choices+=f"| {x['index']} | `{x['enchantment']}` | {x['levels']} | {x['logo_percent']} % ({x['logo_size']}×{x['logo_size']}) | {concept[x['enchantment']][0]} |\n"
(dest/'CHOIX_DES_LOGOS.md').write_text(choices)
prompts='# Effets et prompts complets — lot 05\n\nPrompts et effets sont des entrées, pas des rendus garantis.\n'
for x in items:
 clean=re.sub('§.','',x['effect_description']);prompts+=f"\n## {x['index']:03d} — {x['enchantment']}\n\n**Effet déclaré :** {clean}\n\n**Emblème :** {x['central_prompt']}\n\n**Petit sprite :** {x['minor_prompt']}\n"
(dest/'PROMPTS_ET_EFFETS.md').write_text(prompts)
files=['lot_05_partie_01.json','lot_05_partie_02.json','LISEZ-MOI.md','CHOIX_DES_LOGOS.md','PROMPTS_ET_EFFETS.md','reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
zip_path=Path('deliverables/rdflow_lot_05_emblemes.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(dest/f,arcname=f)
with zipfile.ZipFile(zip_path) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
print('PASS archive:',zip_path,zip_path.stat().st_size,'bytes',len(files),'files')
