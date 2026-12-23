#!/usr/bin/env python3
"""Quantify a synthetic circle under the previous and new placements, not actual generated artwork."""
import json,numpy as np
from pathlib import Path
from PIL import Image
base=Path('deliverables/rdflow_lot_03_sans_clous')
A=np.asarray(Image.open(base/'masques_livre_couverture_bande_boucle.png').convert('RGB'))>127
alpha=np.asarray(Image.open(base/'reference_livre_64.png').convert('RGBA'))[:,:,3]>127
Y,X=np.indices((64,64));dx=X+.5-36;dy=Y+.5-4
u=np.floor((20*dx+40*dy)/1440*64)+.5;v=np.floor((-20*dx+32*dy)/1440*64)+.5
circle=np.fromfunction(lambda y,x:((x-31.5)/27)**2+((y-31.5)/27)**2<1,(64,64))
def stats(box):
 l,t,s=box;xx=np.floor((u-l)*64/s).astype(int);yy=np.floor((v-t)*64/s).astype(int)
 inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64)&circle[np.clip(yy,0,63),np.clip(xx,0,63)]
 center=inside&(xx>24)&(xx<40)&(yy>24)&(yy<40)
 return np.array([(inside&A[:,:,0]&alpha).sum(),inside.sum(),(center&A[:,:,0]&alpha).sum(),center.sum()],float)
items=json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text());old=[];new=[]
for e in items:
 for i,boxes in enumerate(e['placements']):
  t=(i+1)/e['levels'];w=round(42+8*t);x,y=[(4,0),(7,0),(10,0),(5,1),(8,1)][e['index']%5]
  old.append(stats(boxes[0]));new.append(stats((x,y,w)))
old=np.stack(old);new=np.stack(new);o=(old[:,2]/old[:,3]).mean();n=(new[:,2]/new[:,3]).mean()
assert n>o+.3 and 0<o<1 and n<1
print(f'PASS synthetic 121 placements: mean visible central-region samples {100*o:.1f}% before, {100*n:.1f}% proposed; not a real generated image.')
print(f'Mean total visible synthetic samples: {old[:,0].mean():.1f} before, {new[:,0].mean():.1f} proposed; improved center trades some size.')
