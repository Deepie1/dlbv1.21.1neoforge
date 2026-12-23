#!/usr/bin/env python3
"""Offline structural and synthetic-mask tests; not model/GPU inference."""
from pathlib import Path
from collections import Counter,defaultdict
import json,re
import numpy as np
from PIL import Image
src=json.loads(Path('deliverables/rdflow_lot_05_auras_vision_full/workflow_lot_05_30_enchantements.json').read_text())
items=json.loads(Path('scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json').read_text());idx=json.loads(Path('scratch/rdflow_lot_05_auras_vision/index.json').read_text())
concept=json.loads(Path('scratch/rdflow_lot_05_auras_vision/concepts.json').read_text())
assert len(items)==len(concept)==30 and [e['index'] for e in items]==list(range(121,151))
old={e['enchantment'] for k in (1,2) for e in json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{k:02}.json').read_text())}
old |= {e['enchantment'] for e in json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text())}
old |= {e['enchantment'] for e in json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/ordre_lot_04.json').read_text())}
assert not old.intersection(concept) and sum(e['levels'] for e in items)==72
assert len({e['central_prompt'] for e in items})==28 and len({e['minor_prompt'] for e in items})==28
assert all(e['effect_description'] and e['central_prompt']!=e['minor_prompt'] for e in items)
byid={n['id']:n for n in src['nodes']};links={l[0]:l for l in src['links']};gens=[n for n in byid.values() if n['type']=='RDFlow64Generate']
assert len(gens)==63 and len([n for n in gens if 'sprite motif' in n['title']])==28 and len([n for n in gens if 'sprite minor' in n['title']])==28 and len([n for n in gens if 'sprite aura' in n['title']])==7
for n in gens:
 assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
 ix=int(n['title'][:3]);e=items[ix-121]; typ='motif' if 'sprite motif' in n['title'] else 'minor' if 'sprite minor' in n['title'] else 'aura'
 if typ in ('motif','minor'):
  assert n['widgets_values'][0]==e['central_prompt' if typ=='motif' else 'minor_prompt']
  assert n['widgets_values'][-1]=='' and 120<=len(n['widgets_values'][0].split())<=200
  assert 'The background is transparent.' in n['widgets_values'][0]
assert items[15]['family']==items[16]['family']=='echolocation' and items[15]['central_prompt']==items[16]['central_prompt'] and items[15]['minor_prompt']==items[16]['minor_prompt']
assert items[28]['family']==items[29]['family']=='basic_leap_power' and items[28]['central_prompt']==items[29]['central_prompt'] and items[28]['minor_prompt']==items[29]['minor_prompt']
assert sum(n['type']=='SaveImage' for n in byid.values())==72
assert sum('composition couverture et livre' in n['title'] for n in byid.values())==72
def upstream(node,port):
 inp=next(x for x in node['inputs'] if x['name']==port);lk=links[inp['link']]
 return byid[lk[1]],lk[2]
for emblem in [n for n in byid.values() if 'composition couverture et livre' in n['title']]:
 sources=[]
 for port in ('images.image1','images.image2'):
  normalized,_=upstream(emblem,port)
  assert 'recentrer' in normalized['title']
  gen,slot=upstream(normalized,'images.image0')
  assert gen['type']=='RDFlow64Generate' and slot==3
  sources.append(gen)
 assert sources[0]['id']!=sources[1]['id'] and 'sprite motif' in sources[0]['title'] and 'sprite minor' in sources[1]['title']

originals={n['id'] for n in byid.values() if n['type']=='SaveImage'};seen=[];seen_gen=[];families=defaultdict(set)
assert len(idx)==2
for info in idx:
 w=json.loads((Path('deliverables/rdflow_lot_05_auras_vision')/info['file']).read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
 for lid,s,ss,d,ds,kind in ls.values():
  assert links[lid]==[lid,s,ss,d,ds,kind] and ns[s]['order']<ns[d]['order']
  assert ns[s]['outputs'][ss]['type']==kind==ns[d]['inputs'][ds]['type']
  assert lid in ns[s]['outputs'][ss]['links'] and ns[d]['inputs'][ds]['link']==lid
 for n in ns.values():
  if n['type']!='Note':
   oldn=byid[n['id']]
   assert n.get('widgets_values')==oldn.get('widgets_values') and n.get('widgets_values_named')==oldn.get('widgets_values_named')
  for inp in n.get('inputs',[]):
   if inp.get('link') is not None: assert inp['link'] in ls
  for out in n.get('outputs',[]):
   for lid in out.get('links') or []: assert lid in ls
 saved=[n['id'] for n in ns.values() if n['type']=='SaveImage'];seen+=saved
 gen=[n['id'] for n in ns.values() if n['type']=='RDFlow64Generate'];seen_gen+=gen
 shaders=[n for n in ns.values() if n['type']=='GLSLShader']
 estimate=len(saved)+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in shaders)
 assert estimate==info['estimated_ui_links']<=850 and len(saved)==info['levels'] and len(gen)==info['generators']
 for f in info['families']:families[f].add(info['part'])
 print('PASS',info['file'],'saves',len(saved),'generators',len(gen),'estimated links',estimate)
assert len(seen)==len(set(seen))==len(originals) and set(seen)==originals
assert len(seen_gen)==len(set(seen_gen))==len(gens) and all(len(p)==1 for p in families.values())
A=np.asarray(Image.open('deliverables/rdflow_lot_05_auras_vision_full/masques_livre_couverture_bande_boucle.png').convert('RGB'))>127
B=np.asarray(Image.open('deliverables/rdflow_lot_05_auras_vision_full/masques_pages_ombres_aura.png').convert('RGB'))>127
cover=A[:,:,0];protected=A[:,:,1]|A[:,:,2]|B[:,:,0]
assert not np.any(cover&protected) and not np.any(B[:,:,1]&protected)
y,x=np.indices((64,64));dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
sprite=np.fromfunction(lambda y,x:(x-32)**2+(y-32)**2<25**2,(64,64))
def project(box):
 l,t,s=box;xx=np.floor((u-l)*64/s).astype(int);yy=np.floor((v-t)*64/s).astype(int)
 return (xx>=0)&(xx<64)&(yy>=0)&(yy<64)&sprite[np.clip(yy,0,63),np.clip(xx,0,63)]&cover
min_main=10000;min_minor=10000
for e in items:
 oldshape=None
 for i,boxes in enumerate(e['placements']):
  assert (2<=len(boxes[1:])<=3) if e['show_minors'] else (len(boxes)==1)
  centers=[(x+z/2,y+z/2) for x,y,z in boxes[1:]]
  assert len(set(centers))==len(centers)
  assert all(not ((x<16 or x>48) and (y<16 or y>48)) for x,y in centers),(e['enchantment'],centers)
  main=project(boxes[0]);little=[project(box)&~main for box in boxes[1:]]
  min_main=min(min_main,int(main.sum()))
  if e['show_minors']:min_minor=min(min_minor,sum(int(z.any()) for z in little))
  assert main.sum()>0 and all(z.sum()>=4 for z in little),(e['enchantment'],i,[int(z.sum()) for z in little])
  shape=main.copy()
  for z in little:shape|=z
  if e['show_minors'] and oldshape is not None:assert np.any(shape!=oldshape),(e['enchantment'],i)
  oldshape=shape
print(f'PASS synthetic projection: 72 central logos; minimum {min_minor} satellites visible where enabled; minimum {min_main} central pixels.')
print('PASS: optional satellites; when enabled, 2–3 asymmetrical accents and none in the four corners.')
print('PASS disjoint masks: synthetic projections cannot overwrite ribbon, buckle or pages.')
print('NOT TESTED: actual RD Flow sprites, visual quality, GPU shader runtime, Cloud cost, speed or link accounting.')
