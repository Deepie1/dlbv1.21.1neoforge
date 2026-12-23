#!/usr/bin/env python3
"""CPU emulation of aura composition with synthetic sprites, not RD/GPU/Cloud."""
import json,numpy as np
from PIL import Image
from pathlib import Path
root=Path('deliverables/rdflow_lot_05_auras_vision_full')
book=np.asarray(Image.open(root/'reference_livre_64.png').convert('RGBA'),dtype=float)/255
masks=np.asarray(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'),dtype=float)/255
items=json.loads(Path('scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json').read_text())
B=book[:,:,3]>.5;H,W=B.shape;Y,X=np.indices((H,W));dist=np.full((H,W),9);pad=np.pad(B,8)
for dy in range(-8,9):
 for dx in range(-8,9):
  d=max(abs(dx),abs(dy));dist=np.minimum(dist,np.where(pad[8+dy:72+dy,8+dx:72+dx],d,9))
def smooth(a,b,x):
 p=np.clip((x-a)/(b-a),0,1);return p*p*(3-2*p)
profiles={
 'fire':lambda x,y,r,a,p:smooth(-.35,.55,np.sin(x*.32+np.sin(y*.18-p)*1.7+p))*(1-smooth(1,32,y)*.30),
 'smoke':lambda x,y,r,a,p:smooth(-.40,.55,np.sin(x*.27+y*.17+p))*(1-smooth(2,32,y)*.60),
 'impact':lambda x,y,r,a,p:smooth(-.25,.65,np.cos(a*5+r*.08+p)),
 'blood_down':lambda x,y,r,a,p:smooth(-.25,.65,np.sin(x*.40+p+y*.08))*(.50+.50*smooth(-20,20,y)),
 'sweep':lambda x,y,r,a,p:smooth(-.30,.60,np.sin(y*.28+x*.14+r*.07-p)),
 'vortex':lambda x,y,r,a,p:smooth(-.35,.55,np.sin(a*3+r*.20-p))*(1-smooth(0,32,y)*.45),
}
shifts={'fire':(0,1),'smoke':(1,1),'impact':(0,-1),'blood_down':(0,-1),'sweep':(-1,0),'vortex':(0,1)}
def pick(a,xx,yy):
 valid=(xx>=0)&(yy>=0)&(xx<64)&(yy<64)
 return np.where(valid,a[np.clip(yy,0,63),np.clip(xx,0,63)],0)
def simulate(e,lv,source_alpha,new=True):
 radius=e['aura_radii'][lv-1];out=np.zeros((64,64))
 if not radius:return out
 stage=e['aura_levels'].index(lv)+1;shift=(stage-1)%3;sx,sy=shifts[e['aura_style']];px=X+sx*shift;py=Y+sy*shift
 x=X-32;y=Y-27;r=np.hypot(x,y);a=np.arctan2(y,x+.001);phase=e['index']*.731+stage*.83
 profile=np.clip(profiles[e['aura_style']](x,y,r,a,phase),0,1)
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
