#!/usr/bin/env python3
"""Extract all last-revision subject OR family-tint changes from lots 1–7."""
from pathlib import Path
import collections,copy,csv,json,re,shutil,uuid,zipfile
root=Path('deliverables');current=root/'rdflow_lots_01_11_revue';prior=root/'rdflow_lots_01_11_lisibles';dst=root/'rdflow_modifies_lots_01_07';dst.mkdir(exist_ok=True);(dst/'parties_cloud').mkdir(exist_ok=True);(dst/'ressources').mkdir(exist_ok=True)
with (current/'REVUE_330.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==330
byix={int(r['index']):r for r in rows};redrawn={i for i,r in byix.items() if i<=210 and r['decision']=='redessiné'}
changed_tint=set();inputs=[]
for p in sorted(current.glob('lot_*/*.json')):
 lot=int(p.parent.name[-2:])
 if lot>7:continue
 old=json.loads((prior/p.parent.name/p.name).read_text());new=json.loads(p.read_text());orig={n['id']:n for n in old['nodes']}
 assert old['links']==new['links']
 for n in new['nodes']:
  if n['type']=='GLSLShader' and 'composition couverture et livre' in n.get('title','') and n['widgets_values'][0]!=orig[n['id']]['widgets_values'][0]:changed_tint.add(int(n['title'][:3]))
 inputs.append((p,new))
selected=redrawn|changed_tint
assert len(redrawn)==79 and len(changed_tint)==28 and len(selected)==95
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:210]
plan={e['index']:e for e in plan}
segments=[];template_note=None
for p,w in inputs:
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 if template_note is None:template_note=next(n for n in w['nodes'] if n['type']=='Note')
 saves=[n['id'] for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3]) in selected]
 if not saves:continue
 keep=set(saves);stack=saves[:]
 while stack:
  n=ns[stack.pop()]
  for inp in n.get('inputs',[]):
   lid=inp.get('link')
   if lid is None:continue
   origin=ls[lid][1]
   if origin not in keep:keep.add(origin);stack.append(origin)
 chosen=[l for l in w['links'] if l[1] in keep and l[3] in keep]
 ids={int(ns[i]['title'][:3]) for i in saves};group=[g for g in w['groups'] if g.get('id') in ids]
 assert {g['id'] for g in group}==ids
 estimate=len(saves)+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in ns[n].get('inputs',[])) for n in keep if ns[n]['type']=='GLSLShader')
 assert estimate<=850
 segments.append({'name':p.name,'nodes':[n for n in w['nodes'] if n['id'] in keep],'links':chosen,'groups':group,'ids':ids,'saves':len(saves),'estimate':estimate,'generators':sum(ns[i]['type']=='RDFlow64Generate' for i in keep)})
assert set.union(*(s['ids'] for s in segments))==selected
assert sum(len(s['ids']) for s in segments)==len(selected)

def merge(segs,tag):
 nodes=[];links=[];groups=[];nextnode=1;nextlink=1;cursor=1200
 note=copy.deepcopy(template_note);note['id']=nextnode;nextnode+=1;note['title']='À LIRE — sélection des lots 01 à 07';note['pos']=[-1200,-700]
 note['widgets_values']=['Préparation en cours'];
 if note.get('widgets_values_named') is not None:note['widgets_values_named']['text']='Préparation en cours'
 nodes.append(note)
 for seg in segs:
  oldnodes=seg['nodes'];oldlinks=seg['links'];oldgroups=seg['groups'];ids={n['id']:nextnode+i for i,n in enumerate(oldnodes)};nextnode+=len(oldnodes)
  lidmap={l[0]:nextlink+i for i,l in enumerate(oldlinks)};nextlink+=len(oldlinks)
  group_y=min(g['bounding'][1] for g in oldgroups);yshift=cursor-group_y
  # Position shared loaders near this segment; do not leave huge empty vertical gaps inherited from source.
  for old in oldnodes:
   n=copy.deepcopy(old);n['id']=ids[old['id']];x,y=n.get('pos',[0,0]);new_y=y+yshift
   if y<group_y-4000:new_y=cursor-850+(y%600)
   n['pos']=[x,new_y]
   for inp in n.get('inputs',[]):
    lid=inp.get('link')
    if lid is not None:assert lid in lidmap;inp['link']=lidmap[lid]
   for out in n.get('outputs',[]):
    if out.get('links') is not None:out['links']=[lidmap[x] for x in out['links'] if x in lidmap]
   nodes.append(n)
  for old in oldlinks:
   lid,a,ss,b,ds,typ=old;links.append([lidmap[lid],ids[a],ss,ids[b],ds,typ])
  for old in oldgroups:
   g=copy.deepcopy(old);g['bounding'][1]+=yshift;groups.append(g)
  cursor=max(g['bounding'][1]+g['bounding'][3] for g in groups)+1300
 for i,n in enumerate(nodes):n['order']=i
 levels=sum(s['saves'] for s in segs);gens=sum(s['generators'] for s in segs);est=sum(s['estimate'] for s in segs);ix=sorted(set().union(*(s['ids'] for s in segs)))
 msg=f"Sélection modifiée lots 01–07 — {tag} : {len(ix)} enchantements, {levels} PNG, {gens} générations RD possibles, {est} liens UI estimés. "
 msg+=('Ce workflow dépasse la limite Cloud estimée : utiliser les parties Cloud séparées. ' if est>850 else 'Importer cette partie séparément des autres. ')
 msg+='Vérifier ressources et coût ; aucun rendu ni exécution Cloud testé.'
 note['widgets_values']=[msg]
 if note.get('widgets_values_named') is not None:note['widgets_values_named']['text']=msg
 workflow={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-modifies-lots-01-07-'+tag)),'revision':0,'last_node_id':nextnode-1,'last_link_id':nextlink-1,'nodes':nodes,'links':links,'groups':groups,'config':{},'extra':{'ds':{'scale':0.25,'offset':[1250,500]}},'version':0.4}
 return workflow,{'enchantments':ix,'levels':levels,'generators':gens,'ui_estimate':est,'source_parts':[s['name'] for s in segs]}

single,full=merge(segments,'workflow unique non cloud');assert full['ui_estimate']>1000
(dst/'workflow_unique_tous_modifies_01_07.json').write_text(json.dumps(single,ensure_ascii=False,indent=2)+'\n')
# Pack already-closed source segments; never split a shared family between parts.
packs=[];pack=[];cost=0
for s in segments:
 if pack and cost+s['estimate']>850:packs.append(pack);pack=[];cost=0
 pack.append(s);cost+=s['estimate']
if pack:packs.append(pack)
index=[]
for i,pack in enumerate(packs,1):
 wf,meta=merge(pack,f'partie {i:02d} sur {len(packs):02d}');assert meta['ui_estimate']<=850
 name=f'modifies_01_07_partie_{i:02d}.json';(dst/'parties_cloud'/name).write_text(json.dumps(wf,ensure_ascii=False,indent=2)+'\n');index.append({'file':name,**meta})
assert sorted(i for x in index for i in x['enchantments'])==sorted(selected)
for file in ('reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','couverture_aplatie_64_estimee.png'):
 shutil.copyfile(current/'ressources'/file,dst/'ressources'/file)
records=[]
for ix in sorted(selected):
 r=byix[ix];e=plan[ix];records.append({'index':ix,'lot':e['lot'],'enchantment':e['enchantment'],'effect':r['effet_source'],'modifications':(['sujet'] if ix in redrawn else [])+(['teinte_famille'] if ix in changed_tint else []),'previous_subject':r['symbole_avant'],'current_subject':r['symbole_apres'],'levels_declared':e['declared_max']})
(dst/'LISTE_95.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
(dst/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme=f'''# Enchantements modifiés — lots 01 à 07

Sélection exacte du dernier message : {len(selected)} enchantements, dont {len(redrawn)} avec un nouveau sujet et {len(changed_tint)} avec une teinte de famille atténuée ; certains figurent dans les deux catégories. Les {len(changed_tint-redrawn)} corrections de teinte seules sont bien incluses. `LISTE_95.json` les détaille. `inverted_arrows` (202) n’en fait pas partie : il avait été modifié lors de la révision précédente, pas dans le dernier message.

`workflow_unique_tous_modifies_01_07.json` est le JSON unique demandé : **{full['levels']} PNG prévus, {full['generators']} générations RD possibles et {full['ui_estimate']} liens UI estimés**. Cette estimation dépasse le budget Cloud de 1000 : ne pas le lancer sur Cloud sans vérifier la limite ; il est fourni pour un environnement capable de charger ce volume, sans garantie d'exécution.

Le dossier `parties_cloud/` contient la même sélection découpée en {len(index)} JSON aux budgets conservateurs de 850 liens UI estimés maximum. Les importer et exécuter **séparément**. Les générations, effets, shaders et noms de sortie sont repris des workflows les plus récents ; les familles partagent toujours leurs bases à l'intérieur de leur partie. Les compteurs sont des estimations, pas un résultat Cloud garanti.

| Fichier | Enchantements | PNG | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in index:readme+=f"| `{x['file']}` | {len(x['enchantments'])} | {x['levels']} | {x['generators']} | {x['ui_estimate']} |\n"
readme+='''
Les `LoadImage` gardent leurs noms hachés : vérifier leur correspondance avec `ressources/` ; la couverture aplatie est une référence indicative. Les anciens PNG ne changent pas sans réexécution, qui peut être payante. Aucun rendu RD Flow, shader GPU, job Cloud ni test Minecraft n'a été réalisé pour cette extraction ; qualité et coût réels restent inconnus.
'''
(dst/'LISEZ-MOI.md').write_text(readme)
zipname=root/'rdflow_modifies_lots_01_07.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(dst.rglob('*')):
  if f.is_file():z.write(f,f.relative_to(dst).as_posix())
with zipfile.ZipFile(zipname) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={f.relative_to(dst).as_posix() for f in dst.rglob('*') if f.is_file()}
 for f in dst.rglob('*'):
  if f.is_file():assert z.read(f.relative_to(dst).as_posix())==f.read_bytes()
print('FULL',json.dumps(full,ensure_ascii=False));print('CLOUD',json.dumps(index,ensure_ascii=False));print('ZIP',zipname.stat().st_size)
