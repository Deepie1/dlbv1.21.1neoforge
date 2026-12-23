#!/usr/bin/env python3
"""Check graph, parameter wiring and the inverse/forward mapping synthetically; no GPU/RD."""
from pathlib import Path
import collections,json
import numpy as np
from PIL import Image
root=Path('scratch/rdflow_lot_04_projection_corrigee')
items=json.loads((root/'ordre_lot_04.json').read_text());perc=json.loads((root/'pourcentages_logos.json').read_text())
old=json.loads(Path('deliverables/rdflow_lot_04_tailles_individuelles_full/workflow_lot_04_30_enchantements.json').read_text())
new=json.loads(Path('deliverables/rdflow_lot_04_projection_corrigee_full/workflow_lot_04_30_enchantements.json').read_text())
a={(n['type'],n.get('title')):n for n in old['nodes']};b={(n['type'],n.get('title')):n for n in new['nodes']}
assert len(a)==len(old['nodes']) and len(b)==len(new['nodes'])
for k,x in a.items():
 if k[0]=='RDFlow64Generate':assert x['widgets_values']==b[k]['widgets_values']
 if k[0]=='GLSLShader' and ('recentrer' in k[1] or 'zone opaque' in k[1] or 'aura derrière' in k[1]):assert x['widgets_values']==b[k]['widgets_values']
removed=set(a)-set(b);added=set(b)-set(a)
assert len(removed)==84 and all(k[0]=='GLSLShader' and 'grand logo et petits sprites' in k[1] for k in removed)
assert len(added)==30 and all(k[0]=='PrimitiveInt' and 'décalage vertical du logo' in k[1] for k in added)
nodes={n['id']:n for n in new['nodes']};links={l[0]:l for l in new['links']}
def origin(n,name):
 inp=next(x for x in n['inputs'] if x['name']==name);return nodes[links[inp['link']][1]]
for e in items:
 n=e['enchantment'];size=e['logo_size'];p=perc[n]
 assert p==e['logo_percent'] and len({tuple(bs[0]) for bs in e['placements']})==1
 x,y,w=e['placements'][0][0];assert 26<=size==w<=57 and .4<=p/100<=.9 and abs((y+w/2)-max(w/2,28))<1e-6
 family=e['family']=='vein_miner'
 for lv in range(1,e['levels']+1):
  t=f"{e['index']:03d} {n} — niveau {lv:02d}/{e['levels']:02d} — composition couverture et livre";sh=b[('GLSLShader',t)]
  code=sh['widgets_values'][0];assert 'sampleBox(u_image1,p' in code and 'sampleBox(u_image2,p' in code
  si=5 if family else 4;vi=si+1
  size_node=origin(sh,f'ints.u_int{si}');y_node=origin(sh,f'ints.u_int{vi}')
  assert 'taille du logo' in size_node['title'] and size_node['widgets_values'][0]==p
  assert 'décalage vertical du logo' in y_node['title'] and y_node['widgets_values'][0]==-4
  assert 'clamp(float(u_int%d),-12.0,12.0)'%vi in code
  assert 'recentrer' in origin(sh,'images.image1')['title'] and 'recentrer' in origin(sh,'images.image2')['title']
print('PASS: all 84 compositions sample logo and decoration directly; 30 percentage and 30 vertical controls are correctly connected.')
print('PASS: same 64 RD Flow generations, prompts/seed, palette and crop shaders; approximate affine geometry intentionally unchanged.')
# An independent forward/inverse check of the same declared calibration: it
# checks algebra, not whether the calibration matches the real book.
p=np.array([36.,4.]);M=np.array([[32.,-40.],[20.,20.]])
for xy in ((0,0),(64,0),(64,64),(0,64),(32,32),(12,37)):
 xy=np.array(xy,float);screen=p+M@xy/64;dx,dy=screen-p
 inv=np.array([(20*dx+40*dy)/1440,(-20*dx+32*dy)/1440])*64
 assert np.allclose(inv,xy)
print('PASS: current affine forward/inverse round-trip and axis orientation, not physical alignment.')
# Compare 2-stage nearest sampling with one-stage sampling for the same box and
# screen geometry. Direct coordinates are the mathematical reference here.
mask=np.asarray(Image.open('deliverables/rdflow_lot_04_projection_corrigee_full/masques_livre_couverture_bande_boucle.png').convert('RGB'))[:,:,0]>127
Y,X=np.indices((64,64));dx=X+.5-36;dy=Y+.5-4;u=(20*dx+40*dy)*64/1440;v=(-20*dx+32*dy)*64/1440
changed=0;total=0
previous=json.loads(Path('scratch/rdflow_lot_04_tailles_individuelles/ordre_lot_04.json').read_text())
for e in previous:
 for boxes in e['placements']:
  x,y,s=boxes[0];inside=mask&(u>=x)&(v>=y)&(u<x+s)&(v<y+s)
  old_x=np.floor((np.floor(u)+.5-x)*64/s).astype(int);old_y=np.floor((np.floor(v)+.5-y)*64/s).astype(int)
  direct_x=np.floor((u-x)*64/s).astype(int);direct_y=np.floor((v-y)*64/s).astype(int)
  changed+=int((inside&((old_x!=direct_x)|(old_y!=direct_y))).sum());total+=int(inside.sum())
assert 0<changed<total
print(f'PASS synthetic sample geometry: {changed}/{total} cover samples choose a different normalized-source coordinate without the intermediary quantization.')
print('NOT TESTED: actual RD Flow quality, visual improvement, correct physical corner calibration, GPU or Cloud.')
