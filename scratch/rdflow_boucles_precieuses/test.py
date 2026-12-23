#!/usr/bin/env python3
"""Compare every revised workflow to its immediate predecessor, no inference."""
from pathlib import Path
from collections import Counter
import json,re,copy,zipfile
import numpy as np
from PIL import Image
root=Path('deliverables/rdflow_boucles_precieuses');plan=json.loads((root/'plan_global_449.json').read_text());items=plan['records'];byix={e['index']:e for e in items}
assert len(items)==449 and len({e['enchantment'] for e in items})==449
assert sum(e['material']!='or_original' for e in items)==67
assert sum(e['material']!='or_original' for e in items[:150])==22
assert sum(e['material']!='or_original' for e in items[150:])==45
sources={1:Path('deliverables/rdflow_aura_variee'),2:Path('deliverables/rdflow_aura_variee'),3:Path('deliverables/rdflow_lot_03_sans_clous'),4:Path('deliverables/rdflow_lot_04_projection_corrigee'),5:Path('deliverables/rdflow_lot_05_auras_vision')}
old='if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*max(max(orig.r,orig.g),orig.b);'
new='if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*clamp(2.0*dot(orig.rgb,vec3(0.2126,0.7152,0.0722))-0.4,0.3,1.0);'
count=Counter();found=set();changed=set()
for lot,srcdir in sources.items():
 for f in sorted(srcdir.glob(f'lot_{lot:02d}_partie_*.json')):
  a=json.loads(f.read_text());b=json.loads((root/f'lot_{lot:02d}'/f.name).read_text());assert a['id']!=b['id']
  assert a['links']==b['links'] and a['groups']==b['groups'] and len(a['nodes'])==len(b['nodes'])
  oldnodes={n['id']:n for n in a['nodes']};nodes={n['id']:n for n in b['nodes']};links={l[0]:l for l in b['links']}
  assert oldnodes.keys()==nodes.keys()
  for ix,n in nodes.items():
   ref=copy.deepcopy(oldnodes[ix]);title=n.get('title','');typ=n['type'];count[typ]+=1
   if typ=='PrimitiveInt' and re.match(r'^\d{3} — couleur boucle ',title):
    e=byix[int(title[:3])];found.add(e['index']);assert e['lot']==lot
    value=int(e['rgb'][1:],16) if e['rgb'] else 16777216
    assert n['widgets_values'][0]==value and n['widgets_values'][1]=='fixed'
    ref['widgets_values'][0]=value
    if ref.get('widgets_values_named') is not None:ref['widgets_values_named']['value']=value
    if e['rgb']:changed.add(e['index'])
   if typ=='GLSLShader' and 'composition couverture et livre' in title:
    assert ref['widgets_values'][0].count(old)==1
    ref['widgets_values'][0]=ref['widgets_values'][0].replace(old,new)
    if ref.get('widgets_values_named') is not None:ref['widgets_values_named']['fragment_shader']=ref['widgets_values'][0]
    port=next(x for x in n['inputs'] if x['name']=='ints.u_int2');up=nodes[links[port['link']][1]]
    e=byix[int(title[:3])];assert int(up['title'][:3])==e['index'] and 'couleur boucle' in up['title']
    assert up['widgets_values'][0]==(int(e['rgb'][1:],16) if e['rgb'] else 16777216)
   assert ref==n,(f.name,title,typ)
assert found==set(range(1,151)) and changed=={e['index'] for e in items[:150] if e['rgb']}
assert count['SaveImage']==598 and count['RDFlow64Generate']==257,(count['SaveImage'],count['RDFlow64Generate'])
# Faithful arithmetic over the actual local reference, limited to buckle mask.
A=np.asarray(Image.open(root/'masques_livre_couverture_bande_boucle.png').convert('RGB'))>127
B=np.asarray(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'))>127
raw=np.asarray(Image.open(root/'reference_livre_64.png').convert('RGBA'),dtype=np.float64)/255
mask=A[:,:,2];assert mask.sum()==64 and not np.any(mask&(A[:,:,0]|A[:,:,1]|B[:,:,0]))
luma=raw[:,:,:3]@np.array([.2126,.7152,.0722]);brightness=np.clip(2*luma-.4,.3,1)
assert len(np.unique(brightness[mask]))==2
for material,color in plan['materials'].items():
 rgb=np.array([int(color[i:i+2],16)/255 for i in (1,3,5)])
 result=raw.copy();result[mask,:3]=(rgb[None,:]*brightness[mask,None]);assert np.array_equal(result[~mask],raw[~mask])
 assert np.array_equal(result[:,:,3],raw[:,:,3]);assert len(np.unique(np.round(result[mask,:3],5),axis=0))==2
 assert np.linalg.norm(np.mean(result[mask,:3]-raw[mask,:3],axis=0))>.2,(material,color)
print('PASS 449 IDs / 67 selected: 22 applied, 45 future planned; 382 retain original.')
print(f'PASS 13 graphs; {count["SaveImage"]} outputs and {count["RDFlow64Generate"]} generators unchanged; links, prompts, settings, auras, levels and mask wiring unchanged.')
print('PASS local synthetic buckle: changes only its 64 pixels, preserves alpha, two brightnesses; all seven palette colors differ from original.')
print('NOT TESTED: actual Cloud images, GLSL GPU runtime, real output aesthetics, Minecraft rendering or Cloud links/cost.')
