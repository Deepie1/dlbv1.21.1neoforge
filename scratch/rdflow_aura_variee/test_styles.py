#!/usr/bin/env python3
"""CPU simulation of the theme masks using one synthetic opaque aura sprite."""
import ast,json
from pathlib import Path
import numpy as np
from PIL import Image
src=Path('scratch/rdflow_aura_variee/build.py').read_text();tree=ast.parse(src)
def const(name):
 n=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
 return ast.literal_eval(n.value)
profiles=const('AURA_PROFILES');styles=const('AURA_STYLE')
ref=np.asarray(Image.open('deliverables/rdflow_aura_variee_full/reference_livre_64.png').convert('RGBA'))
book=ref[:,:,3]>127;allowed=np.asarray(Image.open('deliverables/rdflow_aura_variee_full/masques_pages_ombres_aura.png').convert('RGB'))[:,:,2]>127
pad=np.pad(book,8);dist=np.full((64,64),9,dtype=int)
for dy in range(-8,9):
 for dx in range(-8,9):
  d=max(abs(dx),abs(dy));hit=pad[8+dy:72+dy,8+dx:72+dx];dist[hit]=np.minimum(dist[hit],d)
y,x=np.indices((64,64));x=x-32.0;y=y-27.0;r=np.hypot(x,y);a=np.arctan2(y,x+.001)
def smoothstep(lo,hi,v):
 t=np.clip((v-lo)/(hi-lo),0,1);return t*t*(3-2*t)
def image(e,stage,radius):
 style=styles[e['enchantment']];expr=profiles[style][0];phase=e['index']*.731+stage*.83
 f=eval(expr,{'__builtins__':{}},{'sin':np.sin,'cos':np.cos,'smoothstep':smoothstep,'x':x,'y':y,'r':r,'a':a,'phase':phase})
 f=np.clip(f,0,1);fade=np.ceil(((radius+1-dist)/(radius+1))*8)/8
 # Assume alpha=1 everywhere to isolate the theme modulation itself.
 visible=(~book)&(dist>0)&(dist<=radius)&(allowed|(dist==1))
 base=np.where(dist==1,.10,.025*f);return np.where(visible,np.maximum(.12+.78*f,base)*fade,0)
examples=['miasma_shroud','plague_nova','eclipse_veil','null_rift','horizon_gate','sandstorm_dune','tempest','verdant_sap_bloom','wildwood_awakening','supreme_sharpness']
records=[]
for lot in (1,2):records+=json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{lot:02d}.json').read_text())
active=[e for e in records if e['aura_levels']];assert len(active)==27 and len({e['aura_style'] for e in active})>=15
for e in active:
 assert styles[e['enchantment']]==e['aura_style']
 for stage,lv in enumerate(e['aura_levels'],1):
  alpha=image(e,stage,e['aura_radii'][lv-1])
  assert np.all(alpha[book]==0) and np.all((alpha>=0)&(alpha<=1))
  assert np.all(alpha[(~book)&(dist==1)]>0),e['enchantment']
 for stage in range(1,len(e['aura_levels'])):
  lv1=e['aura_levels'][stage-1];lv2=e['aura_levels'][stage]
  assert np.any(np.abs(image(e,stage,e['aura_radii'][lv1-1])-image(e,stage+1,e['aura_radii'][lv2-1]))>1e-4),e['enchantment']
sel={e['enchantment']:image(e,len(e['aura_levels']),8) for e in active if e['enchantment'] in examples}
assert len(sel)==len(examples)
mins=[]
for i,(ka,va) in enumerate(sel.items()):
 for kb,vb in list(sel.items())[i+1:]:
  delta=np.mean(np.abs(va-vb));mins.append(delta)
  assert delta>0.005,(ka,kb,delta)
print('PASS: 27 aura concepts,',len({e['aura_style'] for e in active}),'profiles; all active neighbouring levels change in a synthetic full-sprite simulation.')
print('PASS: ten distinct thematic examples differ in the same synthetic sprite, min mean alpha delta',round(min(mins),4))
print('PASS: silhouette and one-pixel join preserved in simulation, output alpha stays in [0,1].')
print('NOT TESTED: RD Flow, real sprites, GPU/GLSL runtime, Comfy Cloud, perceptual or visual quality.')
