#!/usr/bin/env python3
"""Package pre-built workflows and documentation, no generation occurs here."""
from pathlib import Path
import json,shutil,zipfile,re
r=Path('scratch/rdflow_lot_05_auras_vision');dest=Path('deliverables/rdflow_lot_05_auras_vision');full=Path('deliverables/rdflow_lot_05_auras_vision_full')
items=json.loads((r/'ordre_lot_05.json').read_text());idx=json.loads((r/'index.json').read_text());concept=json.loads((r/'concepts.json').read_text())
assert len(items)==30 and sum(x['levels'] for x in items)==72 and len(idx)==2
for f in ('reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png'):shutil.copyfile(full/f,dest/f)
readme='''# Lot 05 — auras, yeux et motifs simplifiés

## Utilisation

Importer et exécuter **séparément** `lot_05_partie_01.json` et `lot_05_partie_02.json`. Les deux fichiers réunis produisent **72 PNG finaux 64×64**, sans upscale ni fichier image intermédiaire enregistré. Les nœuds GLSL peuvent néanmoins produire des aperçus temporaires.

| Partie | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for j in idx:readme+=f"| {j['part']:02d} | {len(j['names'])} | {j['levels']} | {j['generators']} | {j['estimated_ui_links']} / 1000 |\n"
readme+='''
Le nombre de liens inclut les images d'entrée et l'aperçu de chaque nœud GLSL ainsi que les PNG finaux. C'est une estimation, pas une mesure Cloud. Les deux familles et tous les niveaux de chaque enchantement restent dans une même partie. Cette correction concerne le lot 05 uniquement : les archives des lots précédents restent inchangées.

## Logos et projection

RD Flow 64 produit le grand emblème et le petit sprite thématique par **deux calculs distincts**. Pour `echolocation` / `omniscient_perception` et `basic_leap_power` / `leap_power`, les deux membres de chaque famille partagent réellement les mêmes deux calculs, prompts et seed ; les variantes de base conservent leurs couleurs d'origine et les variantes supérieures ont une teinte réglable, une boîte plus grande et une couverture différente. `leap_power` ajoute une aura aux niveaux III–V ; `basic_leap_power` n'a pas d'aura. Les sept auras ont un calcul distinct chacune. Au total : **63 générations**, potentiellement payantes, seed **1002**, batch 1, 16 étapes, fond transparent et génération native 64×64.

Les shaders recadrent les sprites puis les projettent directement sur la couverture, sans rasteriser un montage à plat intermédiaire. La boîte du grand logo est réglable entre **40 et 90 % par côté**, avec une valeur définie pour chaque enchantement et constante entre ses niveaux. Le nœud `décalage vertical du logo` vaut -4 par défaut, ou -8 pour les deux emblèmes de perception : 0 centre la boîte, les valeurs négatives la remontent (limites -12 à +12 et bornes de l'image). Les yeux demandés pour `echolocation` et `omniscient_perception` sont ainsi placés plus haut, pour limiter leur masquage par le ruban. Les petits sprites sont asymétriques quand ils sont utilisés, jamais disposés comme quatre clous dans les coins ; 13 enchantements utilisent uniquement leur grand logo. Chaque enchantement possède un ruban RGB défini séparément de la couverture et **constant pour tous ses niveaux**, réglable via `couleur bandeau`. Pour les familles, `couleur motif` ajuste la teinte des sprites ; `16777216` conserve leurs couleurs d'origine. Le bandeau et la boucle restent devant les motifs, et les pages et la silhouette sont protégées.

Selon l’enchantement, la luminosité, les ombres, la taille et la position des petits sprites lorsqu’ils existent, ainsi que certaines auras évoluent avec les niveaux ; les enchantements à un seul niveau ne possèdent pas de progression. Les auras sont des images fixes, pas des animations. Elles sont prévues pour :
'''
for x in items:
 if x['aura_levels']:readme+=f"- `{x['enchantment']}` : niveaux {', '.join(str(n) for n in x['aura_levels'])}.\n"
readme+='''
## Ce qui change pour les auras et les petits sprites

L’ancien shader ne cherchait le sprite d’aura qu’à sa position d’origine et sa solution de repli était très transparente : si le sprite était dessiné sous le livre, il pouvait être presque invisible. La nouvelle version cherche aussi le long d’un rayon vers le centre et augmente l’opacité du sprite effectivement trouvé, tout en gardant l’aura derrière la silhouette et une atténuation vers l’extérieur. Les branches restent modulées selon le type d’énergie. Cela peut modifier la silhouette et ne garantit pas un bon dessin : **si RD Flow produit un sprite vide, aucune aura n’est inventée**. Les captures et le comportement en jeu n’ont pas été testés ; le rendu et la transparence en jeu restent à vérifier.

Les 13 logos seuls sont : `scatter`, `torch`, `warp`, `commander`, `illager_commander`, `undead_commander`, `echolocation`, `omniscient_perception`, `veil`, `mystic_mind`, `assimilation`, `inner_fear`, `amphibious`. Les petits sprites ne sont pas composés sur ces couvertures. **Leurs calculs RD Flow restent présents et exécutés**, afin de ne pas supprimer de calcul par rapport au lot précédent ; le coût n’est donc pas réduit.

## Différenciation des familles

| Famille | Version de base | Version supérieure |
|---|---|---|
| Saut | `basic_leap_power` : couverture vert mousse, ruban sable, logo 66 %, sans aura | `leap_power` : couverture bleue, ruban doré, logo 84 %, teinte dorée, aura III–V |
| Perception | `echolocation` : couverture bleu-vert, ruban cyan, logo 65 % | `omniscient_perception` : couverture violette, ruban mauve clair, logo 82 %, teinte dorée |

Ces choix sont des paramètres du workflow, non des garanties visuelles : le bandeau peut masquer une partie du logo et RD Flow décide du dessin initial.

## Ressources, coût et limites

Les trois images utilisées sont le livre original et les deux masques RGB. Si Cloud ne retrouve pas les noms hachés des nœuds `LoadImage`, sélectionner les PNG correspondants fournis. Leur identité avec les fichiers Cloud hachés d'origine n'a pas été démontrée : vérifier leur correspondance. L'image de couverture à plat incluse est une **référence approximative**, non utilisée dans le graphe.

**Aucun test Cloud, aucune inférence RD Flow et aucune exécution GPU n'ont été effectués.** Le coût, le comptage réel des liens, le dessin produit par RD Flow et la lisibilité des textures restent inconnus. Vérifier le coût avant toute exécution. Les contrôles effectués sont statiques, synthétiques (dont la composition d’aura sur sprites artificiels et la position de la zone centrale des yeux) et de syntaxe GLSL ES 3.10 adaptée ; ils ne prouvent pas la visibilité avec de vrais sprites RD.

La projection géométrique reste approximative et n'a pas été calibrée avec une mire réelle. Le recadrage et le nearest peuvent encore perdre des détails ; le bandeau peut masquer une partie du motif. Un sprite déjà vide ou mal dessiné ne peut pas être corrigé par le montage.

## Répartition
'''
for j in idx:
 readme+=f"\n### Partie {j['part']:02d}\n\n"+''.join(f"- `{name}`\n" for name in j['names'])
(dest/'LISEZ-MOI.md').write_text(readme)
choices='# Emblèmes du lot 05\n\nLes tailles concernent chaque côté de la boîte plate, pas la surface opaque réellement dessinée. Les descriptions ci-dessous sont les intentions, pas des rendus.\n\n| N° | Enchantement | Niveaux | Boîte | Couverture | Ruban | Emblème demandé |\n|---:|---|---:|---:|---|---|---|\n'
for x in items:
 choices+=f"| {x['index']} | `{x['enchantment']}` | {x['levels']} | {x['logo_percent']} % ({x['logo_size']}×{x['logo_size']}) | `{x['palette'][0]}` | `{x['band']}` | {concept[x['enchantment']][0]} |\n"
(dest/'CHOIX_DES_LOGOS.md').write_text(choices)
prompts='# Effets et prompts complets — lot 05\n\nPrompts et effets sont des entrées, pas des rendus garantis.\n'
for x in items:
 clean=re.sub('§.','',x['effect_description']);prompts+=f"\n## {x['index']:03d} — {x['enchantment']}\n\n**Effet déclaré :** {clean}\n\n**Emblème :** {x['central_prompt']}\n\n**Petit sprite :** {x['minor_prompt']}\n"
(dest/'PROMPTS_ET_EFFETS.md').write_text(prompts)
files=['lot_05_partie_01.json','lot_05_partie_02.json','LISEZ-MOI.md','CHOIX_DES_LOGOS.md','PROMPTS_ET_EFFETS.md','reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
zip_path=Path('deliverables/rdflow_lot_05_auras_vision_emblemes.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(dest/f,arcname=f)
with zipfile.ZipFile(zip_path) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
print('PASS archive:',zip_path,zip_path.stat().st_size,'bytes',len(files),'files')
