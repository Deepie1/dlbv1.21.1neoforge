#!/usr/bin/env python3
"""CPU emulation of aura composition with synthetic sprites, not RD/GPU/Cloud."""
import json,numpy as np
from PIL import Image
from pathlib import Path
root=Path('deliverables/rdflow_lots_harmonises')
book=np.asarray(Image.open(root/'reference_livre_64.png').convert('RGBA'),dtype=float)/255
masks=np.asarray(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'),dtype=float)/255
items=[]
for lot in range(1,5):items+=json.loads(Path(f'scratch/rdflow_lots_harmonises/ordre_lot_{lot:02d}.json').read_text())
items+=json.loads(Path('scratch/rdflow_lots_harmonises/ordre_lot_05.json').read_text())
B=book[:,:,3]>.5;H,W=B.shape;Y,X=np.indices((H,W));dist=np.full((H,W),9);pad=np.pad(B,8)
for dy in range(-8,9):
 for dx in range(-8,9):
  d=max(abs(dx),abs(dy));dist=np.minimum(dist,np.where(pad[8+dy:72+dy,8+dx:72+dx],d,9))
def smooth(a,b,x):
 p=np.clip((x-a)/(b-a),0,1);return p*p*(3-2*p)
# Evaluate the exact trusted style expressions authored in the generated
# builder, translated to numpy. No generated model data or network involved.
import ast
mod=ast.parse(Path('scratch/rdflow_lots_harmonises/build.py').read_text())
styles=next(ast.literal_eval(n.value) for n in mod.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='AURA_PROFILES' for t in n.targets))
def profile_eval(sty,x,y,r,a,phase):
 return eval(styles[sty][0],{'__builtins__':{},'smoothstep':smooth,'sin':np.sin,'cos':np.cos},{'x':x,'y':y,'r':r,'a':a,'phase':phase})
shifts={k:v[1] for k,v in styles.items()}

def pick(a,xx,yy):
 valid=(xx>=0)&(yy>=0)&(xx<64)&(yy<64)
 return np.where(valid,a[np.clip(yy,0,63),np.clip(xx,0,63)],0)
def simulate(e,lv,source_alpha,new=True):
 radius=e['aura_radii'][lv-1];out=np.zeros((64,64))
 if not radius:return out
 stage=e['aura_levels'].index(lv)+1;shift=(stage-1)%3;sx,sy=shifts[e['aura_style']];px=X+sx*shift;py=Y+sy*shift
 x=X-32;y=Y-27;r=np.hypot(x,y);a=np.arctan2(y,x+.001);phase=e['index']*.731+stage*.83
 profile=np.clip(profile_eval(e['aura_style'],x,y,r,a,phase),0,1)
 if new:
  sample=np.zeros((64,64));unfound=np.ones((64,64),bool)
  for k in range(9):
   sx=np.floor(px*(1-k*.1)+32*k*.1+.5).astype(int);sy=np.floor(py*(1-k*.1)+27*k*.1+.5).astype(int)
   v=pick(source_alpha,sx,sy);hit=unfound&(v>.05);sample[hit]=v[hit];unfound &= ~hit
  fade=np.ceil((radius+1-dist)/(radius+1)*8)/8
  opacity=np.clip(sample*(.46+.54*profile)*(.48+.52*fade)*(.68+.32*lv/e['levels']),0,1)
  allowed=(~B)&(dist>0)&(dist<=radius)&((masks[:,:,2]>.5)|(dist==1))&(sample>.05)&(profile>.28)
 else:
  v=pick(source_alpha,px,py);fade=np.ceil((radius+1-dist)/(radius+1)*8)/8
  base=np.where(dist==1,.1,.025*profile)
  opacity=np.clip(np.maximum(v*(.12+.78*profile),base)*fade,0,1)
  allowed=(~B)&(dist>0)&(dist<=radius)&((masks[:,:,2]>.5)|(dist==1))
 out[allowed]=opacity[allowed];return out
# A simple opaque energy blob inside the book tests ray remapping where the old
# shader could not sample the sprite; the annulus checks a hollow aura.
r=np.hypot(X-32,Y-27);sources={'compact':(r<9).astype(float),'hollow':((r>=13)&(r<=19)).astype(float),'empty':np.zeros_like(r)}
total=0
for e in items:
 if not e['aura_levels']:continue
 oldcount=newcount=0
 for lv in e['aura_levels']:
  for kind in ('compact','hollow'):
   n=simulate(e,lv,sources[kind]);o=simulate(e,lv,sources[kind],False)
   assert np.all(n[B]==0) and np.count_nonzero(n>.10)>0,(e['enchantment'],lv,kind)
   assert n.max()<=1 and n.min()>=0
   oldcount+=int((o>.10).sum());newcount+=int((n>.10).sum());total+=1
  assert not simulate(e,lv,sources['empty']).any()
 print(f"{e['enchantment']}: synthetic alpha>0.10 pixels old {oldcount}, new {newcount}")
print(f'PASS {total} synthetic aura/level scenarios, no book overwrite, zero energy from an empty sprite.')
print('NOT TESTED: real RD sprite placement/color, actual GLSL runtime, Minecraft alpha handling, Cloud or perceived visibility.')
