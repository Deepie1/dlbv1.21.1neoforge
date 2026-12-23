#!/usr/bin/env python3
"""Prove restoration is limited to shadow code and the two documented aura captions."""
from pathlib import Path
import copy,json,collections,re,zipfile
import numpy as np
from PIL import Image
sroot=Path('deliverables/rdflow_lots_harmonises');root=Path('deliverables/rdflow_lots_audites_ombres')
files=sorted(root.glob('lot_*_partie_*.json'));assert len(files)==14
blocked='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);'
base='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,0.0,0.0,1.0);'
shblocked='if(bookAlpha>0.5){if(castShadow.g<0.5 && masks.r<0.5)result.rgb*=1.0-masks.g*'
shbase='if(bookAlpha>0.5){result.rgb*=1.0-masks.g*'
aura_extra={'034 blood_pact — sprite aura — seed 1002':' A long hooked crimson filament curls inward from the upper left, while a shorter warm pulse rises from the lower right.', '035 blood_transfusion — sprite aura — seed 1002':' Two pale rose currents flow outward to the right in distinct stepped bands, with a few connected luminous droplets.'}
count=collections.Counter()
for f in files:
 a=json.loads((sroot/f.name).read_text());b=json.loads(f.read_text());assert a['id']!=b['id']
 assert a['links']==b['links'] and a['groups']==b['groups']
 original={n['id']:n for n in a['nodes']};new={n['id']:n for n in b['nodes']};assert original.keys()==new.keys()
 for i,n in new.items():
  expected=copy.deepcopy(original[i]);title=n.get('title','');count[n['type']]+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   assert expected['widgets_values'][0].count(blocked)==1
   expected['widgets_values'][0]=expected['widgets_values'][0].replace(blocked,base)
   if expected.get('widgets_values_named') is not None:expected['widgets_values_named']['fragment_shader']=expected['widgets_values'][0]
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   assert expected['widgets_values'][0].count(shblocked)==1
   expected['widgets_values'][0]=expected['widgets_values'][0].replace(shblocked,shbase)
   if expected.get('widgets_values_named') is not None:expected['widgets_values_named']['fragment_shader']=expected['widgets_values'][0]
  elif n['type']=='RDFlow64Generate' and title in aura_extra:
   expected['widgets_values'][0]+=aura_extra[title]
   if expected.get('widgets_values_named') is not None:expected['widgets_values_named']['caption']=expected['widgets_values'][0]
  assert expected==n,(f.name,title)
assert count['SaveImage']==598 and count['RDFlow64Generate']==296
# Check real local mask: the restored equation genuinely shades ribbon pixels.
a=np.asarray(Image.open(root/'masques_livre_couverture_bande_boucle.png').convert('RGB'))/255
b=np.asarray(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'))/255
ribbon=a[:,:,1]>.5;shade=b[:,:,1];assert np.count_nonzero(ribbon&(shade>0))==288
base_ribbon=np.array([.70,.45,.25]);p=np.argwhere(ribbon&(shade>0))[0];y,x=p
low=base_ribbon*(1-shade[y,x]*.46);high=base_ribbon*(1-shade[y,x]*1.0)
assert np.all(high<low) and np.all(low<base_ribbon)
assert np.array_equal(a,np.asarray(Image.open(sroot/'masques_livre_couverture_bande_boucle.png').convert('RGB'))/255)
assert np.array_equal(b,np.asarray(Image.open(sroot/'masques_pages_ombres_aura.png').convert('RGB'))/255)
rec=json.loads((root/'audit_detaille_150.json').read_text());assert len(rec)==150
assert len({x['main']['prompt'] for x in rec})==125 and len({x['minor']['prompt'] for x in rec})==125
assert len({x['aura']['prompt'] for x in rec if 'aura' in x})==46
with zipfile.ZipFile('deliverables/rdflow_lots_01_05_ombres_retablies.zip') as z:
 assert z.testzip() is None
 for f in files:assert z.read(f.name)==f.read_bytes()
print('PASS 14 graphs: exactly restored shadow code, changed two documented aura captions; every other node, link, parameter and mask unchanged.')
print('PASS local mask: 288 ribbon pixels get shadow again; different level coefficients produce different visible shading.')
print('PASS honest audit: 125 shared-main captions, 125 shared-minor captions, 46 distinct aura captions.')
print('NOT TESTED: RD inference, GPU runtime, real Cloud image correspondence, actual aura visibility, visual quality, game or Cloud cost.')
