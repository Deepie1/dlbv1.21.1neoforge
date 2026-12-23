#!/usr/bin/env python3
"""Patch copies of delivered workflows; no nodes, links, prompts or saves removed."""
from pathlib import Path
import json,re,uuid,shutil,zipfile,collections
R=Path('deliverables/rdflow_boucles_precieuses');R.mkdir(parents=True,exist_ok=True)
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text());records=plan['records'];byix={x['index']:x for x in records}
sources={1:Path('deliverables/rdflow_aura_variee'),2:Path('deliverables/rdflow_aura_variee'),3:Path('deliverables/rdflow_lot_03_sans_clous'),4:Path('deliverables/rdflow_lot_04_projection_corrigee'),5:Path('deliverables/rdflow_lot_05_auras_vision')}
old='if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*max(max(orig.r,orig.g),orig.b);'
new='if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*clamp(2.0*dot(orig.rgb,vec3(0.2126,0.7152,0.0722))-0.4,0.3,1.0);'
assert len(records)==449 and plan['selected_count']==67
materials={'or_original':'or original','emeraude':'émeraude','rubis':'rubis','saphir':'saphir','amethyste':'améthyste','diamant':'diamant','argent':'argent','cuivre':'cuivre'}
report='# Plan des boucles — 449 enchantements\n\n'
report+='Le registre de métadonnées contient 449 identifiants uniques. **67** ont une boucle non dorée (14,92 %) ; **382** conservent leur couleur d’origine. La sélection est reproductible, répartie par lots de 30, indépendamment du nombre de niveaux. Les 22 attributions des lots 1 à 5 sont appliquées ici ; les 45 des lots futurs sont indicatives tant que leurs workflows ne sont pas créés.\n\n'
report+='Les pierres/métaux sont des **teintes et deux valeurs d’éclairage sur la boucle pixelisée d’origine**, pas des textures photoréalistes ni de nouvelles géométries. Couverture, bandeau, pages et silhouette ne sont pas recolorés par cette opération. Les teintes sont réglables par enchantement avec le nœud `couleur boucle` : entier RVB décimal ; `16777216` conserve la boucle d’origine. La boucle garde la même valeur pour tous les niveaux d’un enchantement.\n\n'
report+='La référence et les masques locaux sont fournis ; leur identité avec les images Cloud hachées n’a pas été prouvée. Les archives des lots précédents ne sont pas écrasées. Les faiblesses d’aura des lots 1 à 4 n’ont **pas** été corrigées par cette modification ; le lot 5 conserve la version auras/vision. Aucun rendu RD Flow, GPU, jeu ou Cloud n’a été effectué.\n\n'
for lot in range(1,16):
 report+=f'## Lot {lot:02d}'+(' — workflows fournis' if lot<=5 else ' — futur, attribution indicative')+'\n\n| N° | Enchantement | Apparence de la boucle | RVB hex |\n|---:|---|---|---|\n'
 for e in records:
  if e['lot']==lot and e['material']!='or_original':report+=f"| {e['index']:03d} | `{e['enchantment']}` | {materials[e['material']]} | `{e['rgb']}` |\n"
 report+='\n'
(R/'PLAN_449.md').write_text(report)
(R/'plan_global_449.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
for f in assets:shutil.copyfile(sources[5]/f,R/f)
all_workflows=[];summary=[]
for lot,src in sources.items():
 dest=R/f'lot_{lot:02d}';dest.mkdir(exist_ok=True)
 paths=sorted(src.glob(f'lot_{lot:02d}_partie_*.json'))
 assert len(paths)==({1:3,2:3,3:3,4:2,5:2}[lot])
 chosen=[e for e in records if e['lot']==lot and e['material']!='or_original'];changed=set();shader_count=0;seen=[]
 for path in paths:
  w=json.loads(path.read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-boucles-449-v1-'+path.name+'-'+w['id']))
  for n in w['nodes']:
   title=n.get('title','')
   if n['type']=='PrimitiveInt' and re.match(r'^\d{3} — couleur boucle ',title):
    ix=int(title[:3]);e=byix[ix];assert e['lot']==lot and n['widgets_values'][0]==16777216
    seen.append(ix)
    if e['material']!='or_original':
     v=int(e['rgb'][1:],16);n['widgets_values'][0]=v
     if n.get('widgets_values_named') is not None:n['widgets_values_named']['value']=v
     changed.add(ix)
   if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
    code=n['widgets_values'][0];assert code.count(old)==1,(path,title)
    code=code.replace(old,new);n['widgets_values'][0]=code
    if n.get('widgets_values_named') is not None:n['widgets_values_named']['fragment_shader']=code
    shader_count+=1
  out=dest/path.name;out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n');all_workflows.append(out)
 assert len(seen)==len(set(seen))==30 and changed=={e['index'] for e in chosen}
 local=f'# Lot {lot:02d} — boucles en matériaux variés\n\nCette variante reprend les workflows fournis précédemment et ne change que le réglage de couleur de certaines boucles et leur ombrage. Importer chaque JSON séparément. Les noms et nombres des sorties, les générations, seeds, auras et masques sont conservés.\n\n| Enchantement | Aspect | RVB hex | Valeur à saisir |\n|---|---|---|---:|\n'
 for e in chosen:local+=f"| `{e['enchantment']}` | {materials[e['material']]} | `{e['rgb']}` | {int(e['rgb'][1:],16)} |\n"
 local+='\nLes autres enchantements gardent leur boucle d’origine. Même couleur pour tous les niveaux ; `16777216` signifie original. Il s’agit d’une coloration pixel art, pas d’un nouveau dessin réaliste du matériau.\n\nAttention : les auras des lots 1 à 4 restent celles des archives précédentes, sans correction nouvelle. Aucun rendu réel ni essai Cloud n’a été effectué ; les sources d’images locales ne sont pas prouvées identiques aux noms Cloud hachés. Voir `PLAN_449.md` et les notices antérieures incluses.\n'
 (dest/'LISEZ-MOI-BOUCLES.md').write_text(local)
 docnames=[f'LISEZ_LOT_{lot:02d}.md'] if lot in (1,2) else ['LISEZ-MOI.md','CHOIX_DES_LOGOS.md','PROMPTS_ET_EFFETS.md']
 for f in docnames:
  if (src/f).exists():shutil.copyfile(src/f,dest/f)
 for f in assets:shutil.copyfile(R/f,dest/f)
 shutil.copyfile(R/'PLAN_449.md',dest/'PLAN_449.md')
 archive=Path(f'deliverables/rdflow_lot_{lot:02d}_boucles_precieuses.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in sorted(dest.iterdir()):
   if f.is_file():z.write(f,arcname=f.name)
 with zipfile.ZipFile(archive) as z:assert z.testzip() is None
 summary.append({'lot':lot,'workflows':len(paths),'boucles_modifiees':len(chosen),'composition_shaders':shader_count,'archive':str(archive),'bytes':archive.stat().st_size})
 print('PASS lot',lot,'workflow parts',len(paths),'modified buckles',len(chosen),'shader nodes',shader_count,'archive',archive.stat().st_size)
allzip=Path('deliverables/rdflow_lots_01_05_boucles_precieuses.zip')
with zipfile.ZipFile(allzip,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(R.rglob('*')):
  if f.is_file():z.write(f,arcname=str(f.relative_to(R)))
with zipfile.ZipFile(allzip) as z:assert z.testzip() is None
Path('scratch/rdflow_boucles_precieuses/build_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print('PASS combined archive',allzip,allzip.stat().st_size,'bytes')
