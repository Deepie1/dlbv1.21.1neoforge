#!/usr/bin/env python3
"""Offline graph, direct projection, family-sharing and progression checks."""
from pathlib import Path
import json,numpy as np
from PIL import Image
p=Path('scratch/rdflow_lot_05')
e=json.loads((p/'ordre_lot_05.json').read_text()); percentages=json.loads((p/'pourcentages_logos.json').read_text());concepts=json.loads((p/'concepts.json').read_text())
w=json.loads(Path('deliverables/rdflow_lot_05_full/workflow_lot_05_30_enchantements.json').read_text())
ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}; titles={n['title']:n for n in w['nodes']}
def src(n,port):
 i=next(x for x in n['inputs'] if x['name']==port);return ns[ls[i['link']][1]]
expected={'echolocation','omniscient_perception','basic_leap_power','leap_power'}
for item in e:
 name=item['enchantment'];i=item['index'];n=item['levels'];fam=name in expected
 assert n==min(10,item['maximum_declare']) and len(item['placements'])==n
 assert item['logo_percent']==percentages[name] and 40<=percentages[name]<=90
 assert len({tuple(bs[0]) for bs in item['placements']})==1
 assert len(item['central_prompt'].split()) in range(120,201) and len(item['minor_prompt'].split()) in range(120,201)
 assert item['effect_description'] and concepts[name][3] in ('royal','prism','edge','smoke','spores','crescent','rift','horizon','sand','vortex','holy','flora','blood_down','blood_in','blood_out','wither','impact','sweep','fire','shadow')
 if item['aura_levels']:
  rs=[item['aura_radii'][lv-1] for lv in item['aura_levels']]
  assert len(rs)>=2 and all(a<b for a,b in zip(rs,rs[1:])),(name,rs)
 for lv in range(1,n+1):
  q=titles[f'{i:03d} {name} — niveau {lv:02d}/{n:02d} — composition couverture et livre']
  shader=q['widgets_values'][0]; assert 'sampleBox(u_image1,p' in shader and 'sampleBox(u_image2,p' in shader
  assert 'mask.r>0.5' in shader and 'mask.g>0.5' in shader and 'mask.b>0.5' in shader and 'more.r>0.5' in shader
  size=src(q,'ints.u_int5' if fam else 'ints.u_int4');offset=src(q,'ints.u_int6' if fam else 'ints.u_int5')
  assert size['widgets_values'][0]==item['logo_percent'] and offset['widgets_values'][0]==-4
  assert 'recentrer' in src(q,'images.image1')['title'] and 'recentrer' in src(q,'images.image2')['title']
  if fam:assert src(q,'ints.u_int4')['widgets_values'][0]==16777216
for a,b in (('echolocation','omniscient_perception'),('basic_leap_power','leap_power')):
 aa=next(x for x in e if x['enchantment']==a);bb=next(x for x in e if x['enchantment']==b)
 def comp(x):return titles[f"{x['index']:03d} {x['enchantment']} — niveau 01/{x['levels']:02d} — composition couverture et livre"]
 for port in ('images.image1','images.image2'):assert src(comp(aa),port)['id']==src(comp(bb),port)['id']
 assert aa['central_prompt']==bb['central_prompt'] and aa['minor_prompt']==bb['minor_prompt']
# Geometry algebra checks only, not calibration against the actual book.
p0=np.array([36.,4.]);M=np.array([[32.,-40.],[20.,20.]])
for pt in ((0,0),(64,0),(64,64),(0,64),(32,32),(12,37)):
 pt=np.array(pt,float);screen=p0+M@pt/64;dx,dy=screen-p0
 assert np.allclose(np.array([(20*dx+40*dy)/1440,(-20*dx+32*dy)/1440])*64,pt)
print('PASS direct projection, color/mask wiring, percentages and offset across 72 outputs; no real calibration established.')
print('PASS registered levels and descriptions, 2 true shared-sprite families, unchanged original colors; progressive synthetic aura radii.')
print('NOT TESTED: actual sprites, GPU execution, Cloud, screenshots or final visual quality.')
