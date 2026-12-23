#!/usr/bin/env python3
"""Full offline integrity checks; no RD Flow inference, GL runtime or Cloud."""
import json,re,collections,math
import numpy as np
from pathlib import Path
from PIL import Image
root=Path('deliverables/rdflow_lots_harmonises');idx=json.loads(Path('scratch/rdflow_lots_harmonises/index.json').read_text())
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text());byname={x['enchantment']:x for x in plan['records']}
legacy=[]
for lot in (1,2):legacy+=json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{lot:02d}.json').read_text())
legacy+=json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text())
legacy+=json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/ordre_lot_04.json').read_text())
legacy+=json.loads(Path('scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json').read_text())
items=[]
for lot in range(1,5):items+=json.loads(Path(f'scratch/rdflow_lots_harmonises/ordre_lot_{lot:02d}.json').read_text())
items+=json.loads(Path('scratch/rdflow_lots_harmonises/ordre_lot_05.json').read_text())
assert len(items)==len(legacy)==150 and sum(not x['show_minors'] for x in items)==40
assert [e['index'] for e in items]==list(range(1,151))
for a,b in zip(items,legacy):
 assert (a['index'],a['enchantment'],a['levels'],a['aura_levels'])==(b['index'],b['enchantment'],b['levels'],b['aura_levels'])
 assert a['logo_percent'] in range(40,91) and len({tuple(x[0]) for x in a['placements']})==1
 assert len(a['central_prompt'].split()) in range(120,201) and len(a['minor_prompt'].split()) in range(120,201)
 assert a['effect_description']
 assert '64 by 64 pixel art' in a['central_prompt'] and '64 by 64 pixel art' in a['minor_prompt']
assert [sum(e['levels'] for e in items if (e['index']-1)//30==lot) for lot in range(5)]==[179,142,121,84,72]
assert sum(e['levels'] for e in items)==598 and sum(bool(e['aura_levels']) for e in items)==46
A=np.asarray(Image.open(root/'masques_livre_couverture_bande_boucle.png').convert('RGB'))>127
B=np.asarray(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'))>127
book=np.asarray(Image.open(root/'reference_livre_64.png').convert('RGBA'))[:,:,3]>0
cover=A[:,:,0];assert not np.any(cover&(A[:,:,1]|A[:,:,2]|B[:,:,0]|~book))
assert not np.any((A[:,:,1]|A[:,:,2])&(~book|B[:,:,0]))
y,x=np.indices((64,64));dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)*64/1440;v=(-20*dx+32*dy)*64/1440
sprite=np.fromfunction(lambda y,x:(x-32)**2+(y-32)**2<25**2,(64,64))
def project(box):
 l,t,s=box;xx=np.floor((u-l)*64/s).astype(int);yy=np.floor((v-t)*64/s).astype(int)
 return (xx>=0)&(xx<64)&(yy>=0)&(yy<64)&sprite[np.clip(yy,0,63),np.clip(xx,0,63)]&cover
for e in items:
 for boxes in e['placements']:
  assert (2<=len(boxes[1:])<=3) if e['show_minors'] else (len(boxes)==1)
  main=project(boxes[0]);assert main.sum()>0
  for box in boxes[1:]:
   l,t,s=box;cx=l+s/2;cy=t+s/2
   assert not ((cx<16 or cx>48) and (cy<16 or cy>48))
   assert (project(box)&~main).sum()>=4,(e['enchantment'],box)
counts=collections.Counter();all_outputs=[];all_names=[];all_buckles=set();families=collections.defaultdict(set);gens_byfam={}
for lot in range(1,6):
 files=sorted(root.glob(f'lot_{lot:02d}_partie_*.json'))
 assert len(files)=={1:4,2:3,3:3,4:2,5:2}[lot]
 for f in files:
  w=json.loads(f.read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
  assert len(nodes)==len(w['nodes']) and len(links)==len(w['links'])
  for lid,src,ss,dst,ds,typ in links.values():
   assert src in nodes and dst in nodes and nodes[src]['order']<nodes[dst]['order']
   assert nodes[src]['outputs'][ss]['type']==typ==nodes[dst]['inputs'][ds]['type']
   assert lid in nodes[src]['outputs'][ss]['links'] and nodes[dst]['inputs'][ds]['link']==lid
  for n in nodes.values():
   for x in n.get('inputs',[]):
    if x.get('link') is not None:assert x['link'] in links
   for x in n.get('outputs',[]):
    assert all(lid in links for lid in (x.get('links') or []))
  def src(node,port):
   x=next(x for x in node['inputs'] if x['name']==port);assert x['link'] in links
   l=links[x['link']];return nodes[l[1]],l[2]
  c=collections.Counter(n['type'] for n in nodes.values());counts.update(c)
  shader=[n for n in nodes.values() if n['type']=='GLSLShader']
  cost=c['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in shader)
  assert cost<=850,(f.name,cost)
  all_outputs += [(lot,n['title']) for n in nodes.values() if n['type']=='SaveImage']
  for n in nodes.values():
   if n['type']=='RDFlow64Generate':assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
   if n['type']=='PrimitiveInt' and re.match(r'^\d{3} — couleur boucle ',n.get('title','')):
    ix=int(n['title'][:3]);e=items[ix-1];p=byname[e['enchantment']];all_names.append(ix)
    want=int(p['rgb'][1:],16) if p['rgb'] else 16777216
    assert n['widgets_values'][0]==want
    if want!=16777216:all_buckles.add(ix)
   if n['type']=='GLSLShader' and 'composition couverture et livre' in n.get('title',''):
    ix=int(n['title'][:3]);e=items[ix-1];family=e['family'];families[(lot,family)].add(f.name)
    code=n['widgets_values'][0];assert 'sampleBox(u_image1,p' in code
    assert ('sampleBox(u_image2,p' in code)==e['show_minors']
    assert 'mask.r>0.5' in code and 'mask.g>0.5' in code and 'mask.b>0.5' in code and 'more.r>0.5' in code
    assert 'vec4(castShadow,max(mask.g,mask.b),0.0,1.0)' in code
    assert '2.0*dot(orig.rgb,vec3(0.2126,0.7152,0.0722))-0.4' in code
    for port,kind in [('images.image1','motif'),('images.image2','minor')]:
     normalize,_=src(n,port);gen,slot=src(normalize,'images.image0')
     assert gen['type']=='RDFlow64Generate' and slot==3 and f'sprite {kind}' in gen['title']
     assert gen['widgets_values'][0]==e['central_prompt' if kind=='motif' else 'minor_prompt']
     key=(lot,family,port);cur=(f.name,gen['id'])
     assert gens_byfam.setdefault(key,cur)==cur,(e['enchantment'],key)
    bu,_=src(n,'ints.u_int2');p=byname[e['enchantment']];assert bu['widgets_values'][0]==(int(p['rgb'][1:],16) if p['rgb'] else 16777216)
    band,_=src(n,'ints.u_int1');assert band['widgets_values'][0]==int(e['band'][1:],16)
    ports={x['name'] for x in n['inputs'] if x.get('link') is not None}
    shared='ints.u_int6' in ports
    size,_=src(n,'ints.u_int5' if shared else 'ints.u_int4');assert size['widgets_values'][0]==e['logo_percent']
   if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in n.get('title',''):
    ix=int(n['title'][:3]);e=items[ix-1];lv=int(re.search(r'niveau (\d+)',n['title']).group(1));code=n['widgets_values'][0]
    assert 'sampleEnergy' in code and 'bookAlpha<0.5' in code
    assert 'castShadow.g<0.5 && masks.r<0.5' in code
    aura,_=src(n,'images.image1')
    assert ('sprite aura' in aura['title'])==bool(e['aura_levels'])
    assert f"if({e['aura_radii'][lv-1]}>0 && bookAlpha<0.5)" in code
  print('PASS',f.name,'outputs',c['SaveImage'],'RD',c['RDFlow64Generate'],'UI estimate',cost)
assert len(all_names)==len(set(all_names))==150 and sorted(all_names)==list(range(1,151))
assert all_buckles=={x['index'] for x in plan['records'][:150] if x['rgb']} and len(all_buckles)==22
assert len(all_outputs)==len(set(all_outputs))==598 and all(len(x)==1 for x in families.values())
assert counts['SaveImage']==598 and counts['RDFlow64Generate']==296,(counts['SaveImage'],counts['RDFlow64Generate'])
for lot in range(1,6):
 grouped=collections.defaultdict(list)
 for e in items[(lot-1)*30:lot*30]:grouped[e['family']].append(e)
 for family,group in grouped.items():
  visual_keys=[(e['palette'][0],e['motif_tint'],e['logo_percent']) for e in group]
  assert len(set(visual_keys))==len(group),(family,visual_keys)
sharp=[x for x in items if x['family']=='supreme_sharpness'];assert len(sharp)==7
assert len({tuple(x['placements'][0][0]) for x in sharp})==1 and {x['logo_percent'] for x in sharp}=={86}
supreme=next(x for x in sharp if x['enchantment']=='supreme_sharpness');assert supreme['palette'][0]=='#C69B36' and supreme['motif_tint']=='#F5C84E'
for name in ('sense','burrowing','echolocation','omniscient_perception'):
 e=next(x for x in items if x['enchantment']==name);assert 'eye' in e['central_prompt'].lower()
for name,word in [('lone_wolf','wolf'),('blaze_sanctuary','blaze')]:assert word in next(x for x in items if x['enchantment']==name)['central_prompt'].lower()
print('PASS 150 enchantments, 598 final 64px saves, 296 generators, 22 selected buckle colors; all existing aura levels preserved.')
print('PASS every composition carries protection mask through the final shade pass; ribbon, buckle and pages excluded.')
print('PASS 40 sparse-icon books, 150 fixed sizes, protected masks, shared family bases and full-height gold Supreme Sharpness.')
print('NOT TESTED: real sprites, GPU runtime, visual quality, Cloud cost/link accounting, in-game alpha or exact reference matching.')
