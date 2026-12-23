#!/usr/bin/env python3
"""Documents and packages the fourteen already-built workflows, offline."""
from pathlib import Path
import json,zipfile,re,shutil
root=Path('deliverables/rdflow_lots_harmonises');idx=json.loads(Path('scratch/rdflow_lots_harmonises/index.json').read_text())
items=[]
for lot in range(1,5):items+=json.loads(Path(f'scratch/rdflow_lots_harmonises/ordre_lot_{lot:02d}.json').read_text())
items+=json.loads(Path('scratch/rdflow_lots_harmonises/ordre_lot_05.json').read_text())
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text()); byname={e['enchantment']:e for e in plan['records']}
shutil.copyfile('deliverables/rdflow_boucles_precieuses/PLAN_449.md',root/'PLAN_BOUCLES_449.md')
shutil.copyfile('scratch/rdflow_boucles_precieuses/plan_global_449.json',root/'plan_boucles_449.json')
# Recompute the input/output count from the supplied final JSONs.
parts=[]
for lot in range(1,6):
 for path in sorted(root.glob(f'lot_{lot:02d}_partie_*.json')):
  w=json.loads(path.read_text());ns=w['nodes'];saved=[n for n in ns if n['type']=='SaveImage'];gens=[n for n in ns if n['type']=='RDFlow64Generate'];sh=[n for n in ns if n['type']=='GLSLShader']
  cost=len(saved)+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n['inputs']) for n in sh)
  assert cost<=850
  parts.append({'lot':lot,'file':path.name,'levels':len(saved),'generators':len(gens),'ui_estimate':cost})
assert len(parts)==14 and sum(x['levels'] for x in parts)==598 and sum(x['generators'] for x in parts)==296
(root/'INDEX_PARTIES.json').write_text(json.dumps(parts,ensure_ascii=False,indent=2)+'\n')
intro='''# Lots 01–05 harmonisés

## Importer

Les **14 JSON** doivent être exécutés **séparément**, jamais fusionnés en un seul job Cloud. Ils couvrent **150 enchantements** et **598 PNG finaux 64×64** ; aucun upscale ni fichier intermédiaire n'est enregistré par un nœud SaveImage. Les nœuds GLSL peuvent cependant rapporter des aperçus temporaires.

| Lot | JSON | PNG finaux | Générations RD Flow | Liens UI estimés |
|---:|---|---:|---:|---:|
'''
for p in parts:intro+=f"| {p['lot']:02d} | `{p['file']}` | {p['levels']} | {p['generators']} | {p['ui_estimate']} / 1000 |\n"
intro+='''
L'estimation compte les PNG finaux et, pour chaque shader, chaque image d'entrée et son aperçu de sortie. Elle dépend de la version étudiée du nœud GLSL ; **le comptage réel Cloud n'a pas été mesuré**. Les familles restent dans une même partie.

## Ressources

Les trois images utiles dans chaque workflow sont fournies : `reference_livre_64.png` pour le livre original, `masques_livre_couverture_bande_boucle.png` pour les masques RGB et `masques_pages_ombres_aura.png` pour pages, ombres et aura. Si les noms hachés des nœuds LoadImage ne se résolvent pas, sélectionner les trois fichiers correspondants. L'identité des fichiers locaux avec les fichiers Cloud hachés d'origine n'a **pas** été démontrée : vérifier leur correspondance avant lancement. `couverture_aplatie_64_estimee.png` est une référence informative approximative, pas une entrée des JSON.

## Règles harmonisées

- RD Flow 64 natif, seed **1002**, fond transparent, batch 1, 16 étapes. Un calcul dessine le grand emblème et un calcul distinct dessine les petits sprites. Les membres d'une famille partagent leur base, mais les versions plus puissantes utilisent des couleurs, une taille et/ou des effets différenciés. Les sept Sharpness partagent une même grande épée centrée à 86 % ; Supreme conserve épée et couverture dorées.
- La taille du grand emblème est fixée par enchantement entre **40 et 90 % par côté**, constante entre ses niveaux et ajustable via `taille du logo`. Les yeux de `sense`, `burrowing`, `echolocation` et `omniscient_perception` sont explicitement demandés et remontés pour limiter l'occlusion par le bandeau. Le modèle peut néanmoins ne pas les dessiner correctement.
- Les petits sprites sont asymétriques lorsqu'ils sont utilisés, sans quatre clous en coins. **40 enchantements** sont montés sans petit sprite quand leur logo suffit. Pour conserver les calculs demandés, les générateurs et leurs aperçus restent présents et sont exécutés même dans ces cas : cela n'économise pas de coût.
- La projection directe part des sprites recadrés et ne rasterise pas de montage à plat intermédiaire. Sa géométrie est toujours **approximative** ; le bandeau et la boucle peuvent masquer une partie du sujet, et le nearest peut perdre des détails. La silhouette, le bandeau, la boucle et les pages restent protégés ; l'ombre finale exclut les zones protégées pour garder la teinte du ruban constante d'un niveau à l'autre.
- Les familles conservent leurs niveaux et auras précédemment prévus : **46 enchantements ont une aura**, pas nécessairement à tous les niveaux. Le shader d'aura recherche les pixels d'énergie générés près de la silhouette et les place derrière le livre avec atténuation et directions variées. Un sprite RD vide ne crée aucune aura ; sa visibilité et son rendu en jeu restent à vérifier.
- Les rubans ont une couleur par enchantement, fixe entre ses niveaux et réglable par `couleur bandeau`. La boucle change d'apparence pour **22 des 150 enchantements** livrés, selon le plan global de **67 sur 449** (les 45 autres concernent les futurs lots). Argent, cuivre ou teintes de pierres précieuses sont des recolorations ombrées de la boucle d'origine, non des géométries de gemmes. `couleur boucle` est réglable ; `16777216` conserve l'original.

## Coût et limites

Les 14 parties comprennent **296 générations RD Flow** potentiellement payantes. Le coût réel, le temps d'exécution et la comptabilisation Cloud sont inconnus : les vérifier avant lancement. Aucune génération Cloud, inférence RD, exécution GPU, validation en jeu ou comparaison avec un vrai sprite n'a été effectuée ici. Les graphes, paramètres, masques et placements ont été vérifiés statiquement et sur des mires synthétiques ; la syntaxe a été compilée après adaptation GLSL ES 3.10. Cela **ne garantit pas la qualité visuelle réelle** ni la bonne apparence des auras.

Consulter `CHOIX_DES_LOGOS_ET_AURAS.md`, `PROMPTS_ET_EFFETS.md` et `PLAN_BOUCLES_449.md` pour les détails.
'''
(root/'LISEZ-MOI.md').write_text(intro)
choices='# Choix par enchantement — lots 01–05\n\nLes pourcentages concernent chaque côté de la boîte à plat, non la surface opaque. Les auras indiquées sont prévues aux niveaux listés ; leur dessin dépend du modèle.\n\n'
prompts='# Prompts et effets — lots 01–05\n\nLes prompts sont des intentions et ne constituent pas des rendus. Les premiers effets spéciaux sans description d’enchantement utilisent les libellés de compétence disponibles.\n'
materials={'or_original':'original','emeraude':'émeraude','rubis':'rubis','saphir':'saphir','amethyste':'améthyste','diamant':'diamant','argent':'argent','cuivre':'cuivre'}
for lot in range(1,6):
 choices+=f'## Lot {lot:02d}\n\n| N° | Enchantement | Niveaux | Logo | Petits sprites | Aura aux niveaux | Couverture | Ruban | Boucle |\n|---:|---|---:|---:|---|---|---|---|---|\n'
 for e in items[(lot-1)*30:lot*30]:
  p=byname[e['enchantment']];show='oui' if e['show_minors'] else 'non';aura=', '.join(map(str,e['aura_levels'])) or '—'
  choices+=f"| {e['index']:03d} | `{e['enchantment']}` | {e['levels']} | {e['logo_percent']} % | {show} | {aura} | `{e['palette'][0]}` | `{e['band']}` | {materials[p['material']]} |\n"
  desc=re.sub('§.','',e['effect_description']);prompts+=f"\n## {e['index']:03d} — {e['enchantment']}\n\n**Effet :** {desc}\n\n**Emblème :** {e['central_prompt']}\n\n**Petit sprite (calculé même si non affiché) :** {e['minor_prompt']}\n"
 choices+='\n'
(root/'CHOIX_DES_LOGOS_ET_AURAS.md').write_text(choices);(root/'PROMPTS_ET_EFFETS.md').write_text(prompts)
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
common=['LISEZ-MOI.md','CHOIX_DES_LOGOS_ET_AURAS.md','PROMPTS_ET_EFFETS.md','PLAN_BOUCLES_449.md','plan_boucles_449.json','INDEX_PARTIES.json']+assets
for lot in range(1,6):
 archive=Path(f'deliverables/rdflow_lot_{lot:02d}_harmonise.zip');selected=[p['file'] for p in parts if p['lot']==lot]
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in common+selected:z.write(root/f,arcname=f)
 with zipfile.ZipFile(archive) as z:assert z.testzip() is None
 print('PASS',archive,'JSON',len(selected),'bytes',archive.stat().st_size)
archive=Path('deliverables/rdflow_lots_01_05_harmonises.zip');files=common+[p['file'] for p in parts]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(root/f,arcname=f)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and set(z.namelist())==set(files)
print('PASS all lots archive',len(parts),'JSON',archive.stat().st_size,'bytes')
