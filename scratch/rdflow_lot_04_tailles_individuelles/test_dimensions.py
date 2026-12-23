#!/usr/bin/env python3
"""Check per-enchantment size control and compare previous graph; no model or GPU execution."""
from pathlib import Path
import collections,json
root=Path('scratch/rdflow_lot_04_tailles_individuelles')
items=json.loads((root/'ordre_lot_04.json').read_text());percents=json.loads((root/'pourcentages_logos.json').read_text())
old=json.loads(Path('deliverables/rdflow_lot_04_logo_90_full/workflow_lot_04_30_enchantements.json').read_text())
new=json.loads(Path('deliverables/rdflow_lot_04_tailles_individuelles_full/workflow_lot_04_30_enchantements.json').read_text())
a={(n['type'],n.get('title')):n for n in old['nodes']};b={(n['type'],n.get('title')):n for n in new['nodes']}
assert len(a)==len(old['nodes']) and len(b)==len(new['nodes']) and not(set(a)-set(b))
added=set(b)-set(a);assert len(added)==30 and all(k[0]=='PrimitiveInt' and 'taille du logo' in k[1] for k in added)
c=collections.Counter()
for key,x in a.items():
 y=b[key]
 if x.get('widgets_values')!=y.get('widgets_values'):
  c[x['type']]+=1
  assert x['type']=='SaveImage' or (x['type']=='GLSLShader' and 'grand logo et petits sprites' in x['title'])
assert c=={'GLSLShader':84,'SaveImage':84},c
nodes={n['id']:n for n in new['nodes']};links={l[0]:l for l in new['links']}
for e in items:
 n=e['enchantment'];pct=percents[n];size=max(26,min(57,(pct*64+50)//100));assert pct==e['logo_percent'] and size==e['logo_size'] and 40<=pct<=90 and 26<=size<=57
 assert len({tuple(boxes[0]) for boxes in e['placements']})==1
 x,y,w=e['placements'][0][0];assert w==size and 0<=x and 0<=y and x+w<=64 and y+w<=64
 for level in range(1,e['levels']+1):
  title=f"{e['index']:03d} {n} — niveau {level:02d}/{e['levels']:02d} — grand logo et petits sprites"
  shader=b[('GLSLShader',title)];i=next(i for i in shader['inputs'] if i['name']=='ints.u_int0')
  origin=nodes[links[i['link']][1]];assert origin['type']=='PrimitiveInt' and origin['title'].startswith(f"{e['index']:03d} — taille du logo")
  assert origin['widgets_values'][0]==pct and 'clamp(float(u_int0),40.0,90.0)'  in shader['widgets_values'][0]
# Exhaustively check rounding and bounds for each UI value and each horizontal offset.
for pct in range(40,91):
 w=max(26,min(57,(pct*64+50)//100))
 for off in (-1.5,-0.5,0.0,0.5,1.5):
  x=(64.0-w)*0.5+off;y=max(0,(48-w)//2)
  assert 26<=w<=57 and 0<=x and 0<=y and x+w<=64 and y+w<=64
print('PASS: 30 editable 40–90 percent per-enchantment inputs; each size is fixed across levels, with quantized bounds from 26/64 to 57/64.')
print('PASS: RD Flow prompts, palettes, seed, generators, recropping, other shaders and input images unchanged.')
print('NOT TESTED: actual rendered logo size, perception or Cloud runtime.')
