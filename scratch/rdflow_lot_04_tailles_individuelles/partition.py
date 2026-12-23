#!/usr/bin/env python3
"""Partition the two original 30-item workflows, without changing shader or generation inputs.
The conservative link budget counts every GLSL UI input image and preview plus every final SaveImage.
"""
import json,collections,copy,subprocess
from pathlib import Path
MAX_LINKS=850
root=Path('deliverables/rdflow_lot_04_tailles_individuelles');root.mkdir(parents=True,exist_ok=True)
index=[]
for lot in (4,):
 src=Path(f'deliverables/rdflow_lot_04_tailles_individuelles_full/workflow_lot_{lot:02d}_30_enchantements.json')
 source=json.loads(src.read_text());items=json.loads(Path(f'scratch/rdflow_lot_04_tailles_individuelles/ordre_lot_{lot:02d}.json').read_text())
 nodes={n['id']:n for n in source['nodes']};links={l[0]:l for l in source['links']}
 save_by={e['index']:[] for e in items}
 for n in nodes.values():
  if n['type']=='SaveImage':
   ix=int(n['title'][:3]);save_by[ix].append(n['id'])
 for e in items:assert len(save_by[e['index']])==e['levels']
 def closure(save_ids):
  seen=set(save_ids);stack=list(save_ids)
  while stack:
   n=nodes[stack.pop()]
   for i in n.get('inputs',[]):
    lid=i.get('link')
    if lid is None:continue
    srcid=links[lid][1]
    if srcid not in seen:seen.add(srcid);stack.append(srcid)
  return seen
 def saves(es):return [s for e in es for s in save_by[e['index']]]
 def cost(es):
  sub=closure(saves(es))
  glsl=[nodes[i] for i in sub if nodes[i]['type']=='GLSLShader']
  # ComfyUI GLSLShader._build_ui_output reports each input image and one
  # preview image for each shader invocation; batch size is always one.
  return len(saves(es))+sum(1+sum(1 for p in n['inputs'] if p['name'].startswith('images.image') and p.get('link') is not None) for n in glsl)
 # Preserve the stored order and keep each visual family in one job.
 groups=[]
 for e in items:
  if groups and groups[-1][0]['family']==e['family']:groups[-1].append(e)
  else:groups.append([e])
 assert len({g[0]['family'] for g in groups})==len(groups),'A family is non-contiguous'
 parts=[];part=[]
 for group in groups:
  assert cost(group)<=MAX_LINKS,(group[0]['family'],cost(group))
  if part and cost(part+group)>MAX_LINKS:
   parts.append(part);part=[]
  part.extend(group)
 if part:parts.append(part)
 assert [e['index'] for part in parts for e in part]==[e['index'] for e in items]
 for partnum,part in enumerate(parts,1):
  keep=closure(saves(part));note=next(n for n in source['nodes'] if n['type']=='Note');keep.add(note['id'])
  selected_links=[l for l in source['links'] if l[1] in keep and l[3] in keep];linkids={l[0] for l in selected_links}
  outnodes=[]
  for n in source['nodes']:
   if n['id'] not in keep:continue
   q=copy.deepcopy(n)
   for o in q.get('outputs',[]):
    if o.get('links') is not None:o['links']=[i for i in o['links'] if i in linkids]
   if q['type']=='Note':
    c=collections.Counter(nodes[i]['type'] for i in keep);est=cost(part)
    msg=(f'Lot {lot:02d}, partie {partnum}/{len(parts)} : {len(part)} enchantements, '
      f'{c["SaveImage"]} textures PNG 64×64, jusqu’à {c["RDFlow64Generate"]} générations RD Flow 64. '
      f'Estimation prudente des liens de sortie, aperçus internes inclus : {est}/1000. '
      'Seed fixe 1002, batch 1. Familles gardées ensemble. Grand emblème central et petits sprites séparés. '
      'Vérifier les quatre images et le coût Cloud ; test réel Cloud non effectué.')
    q['widgets_values']=[msg];q['widgets_values_named']={'text':msg}
   outnodes.append(q)
  w=copy.deepcopy(source);w['nodes']=outnodes;w['links']=selected_links
  w['last_node_id']=max(n['id'] for n in outnodes);w['last_link_id']=max(linkids) if linkids else 0
  selected_ix={e['index'] for e in part};w['groups']=[g for g in source.get('groups',[]) if g.get('id') in selected_ix]
  w['id']=f"{source['id']}-part-{partnum}"  # replaced below with a well-formed, deterministic UUID
  import uuid
  w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,f'rdflow-lot-04-tailles-individuelles-v3-{lot}-part-{partnum}-ui-budget-v1'))
  path=root/f'lot_{lot:02d}_partie_{partnum:02d}.json'
  path.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
  c=collections.Counter(n['type'] for n in outnodes)
  info={'lot':lot,'part':partnum,'parts_in_lot':len(parts),'file':path.name,'names':[e['enchantment'] for e in part],
        'indexes':[e['index'] for e in part],'families':[e['family'] for e in part],'levels':c['SaveImage'],
        'generators':c['RDFlow64Generate'],'estimated_ui_links':cost(part),'nodes':len(outnodes),'links':len(selected_links)}
  index.append(info)
  print('lot',lot,'partie',partnum,'enchantements',len(part),'niveaux',info['levels'],'RDFlow',info['generators'],'liens UI estimés',info['estimated_ui_links'])
(Path('scratch/rdflow_lot_04_tailles_individuelles')/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
