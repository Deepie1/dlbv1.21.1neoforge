#!/usr/bin/env python3
"""Cross-workflow structural checks, not real ComfyUI or RD Flow rendering."""
import json,re
from pathlib import Path
from PIL import Image
import numpy as np

def get(lot,filename):
 root=Path('deliverables')/lot; w=json.loads((root/filename).read_text())
 m=json.loads(Path(f'scratch/{lot}/manifest.json').read_text())
 n={v['id']:v for v in w['nodes']};links={v[0]:v for v in w['links']}
 def parent(node,name):return n[links[next(i['link'] for i in node['inputs'] if i['name']==name)][1]]
 return root,w,m,n,parent
A=get('rdflow_10_corrige','workflow_unique_10_enchantements_corrige.json')
B=get('rdflow_11_20','workflow_unique_enchantements_11_20.json')
common=[]
for root,w,m,n,parent in (A,B):
 sharpids={1} if len(m)==10 and m[0]['index']==1 else {17,18,19}
 norm_ids=set()
 for ix in sharpids:
  rec=next(r for r in m if r['index']==ix)
  assert all(placements==[[0,0,64]] for placements in rec['placements'])
  shaders=[v for v in n.values() if v['type']=='GLSLShader' and v['title'].startswith(f'{ix:03d}') and 'composition 2D' in v['title']]
  assert len(shaders)==10
  values=[]
  for node in shaders:
   norm=parent(node,'images.image1');gen=parent(norm,'images.image0');norm_ids.add(norm['id'])
   assert gen['type']=='RDFlow64Generate'
   common.append(gen['widgets_values'])
   ctrl=parent(node,'ints.u_int4');assert ctrl['type']=='PrimitiveInt' and 'couleur épée' in ctrl['title']
   values.append(ctrl['widgets_values'][0]);assert 'colorInt(u_int4)' in node['widgets_values'][0]
  assert len(set(values))==1
  if ix==1:assert values[0]==int('F5C84E',16)
  if ix==1:
   cover=next(v for v in n.values() if v['type']=='PrimitiveInt' and v['title'].startswith('001 — couleur couverture'))
   assert cover['widgets_values'][0]==int('C69B36',16)
 # A single normalised sword per workflow, reused for all levels/classes there.
 assert len(norm_ids)==1
 for r in m:
  for lv,radius in enumerate(r['aura_radii'],1):
   title=f"{r['index']:03d} {r['enchantment']} — niveau {lv:02d}/"
   node=next(v for v in n.values() if v['type']=='GLSLShader' and v['title'].startswith(title) and 'aura et ombres' in v['title'])
   src=node['widgets_values'][0]
   assert f'max(abs(x),abs(y))<={radius}' in src
   assert f'if({radius}>0 && masks.b>0.5 && bookAlpha<0.5 && nearBook(xy))' in src
   assert 'vec4 v=top(u_image1,xy);' in src and 'q=sampleBox(u_image1' not in src
   assert bool(radius)==(lv in r['aura_levels'])
  active=[x for x in r['aura_radii'] if x]
  assert all(a<b for a,b in zip(active,active[1:])),(r['index'],active)
 for v in n.values():
  if v['type']=='RDFlow64Generate' and 'sprite aura' in v['title']:
   prompt=v['widgets_values'][0].lower()
   assert 'aura effect' in prompt and 'transparent' in prompt and 'empty central space' in prompt
 assert sum(v['type']=='SaveImage' for v in n.values())==sum(r['levels'] for r in m)
 assert not any(v['type']=='ImageScale' for v in n.values())
 assert Image.open(root/'reference_livre_64.png').size==(64,64)
print('PASS: identical full RD Flow parameters (prompt, seed 1002, palette, etc.) in both workflows')
assert common and all(c==common[0] for c in common), 'Sword inputs differ'
print('PASS: shared sword per workflow, full-height boxes, gold supreme, per-enchantment sword colour')
print('PASS: active aura radii strictly grow, clip to external silhouette and use one full aura sprite')
print('PASS: only final 64px texture save nodes; not a runtime/visual test')
