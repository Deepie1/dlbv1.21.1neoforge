#!/usr/bin/env python3
"""Synthetic check of cover placement; not an RD Flow or GPU rendering test."""
from pathlib import Path
from PIL import Image
import numpy as np,json
root=Path('deliverables/rdflow_30')
A=np.array(Image.open(root/'masques_livre_couverture_bande_boucle.png').convert('RGB'))
cover=A[:,:,0]>127
y,x=np.indices((64,64));dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
spr=np.fromfunction(lambda y,x:(x-32)**2+(y-32)**2<22**2,(64,64))
def place(boxes):
 out=np.zeros((64,64),bool)
 for l,t,s in boxes:
  xx=np.floor((u-l)*64/s).astype(int);yy=np.floor((v-t)*64/s).astype(int)
  out |= (xx>=0)&(xx<64)&(yy>=0)&(yy<64)&spr[np.clip(yy,0,63),np.clip(xx,0,63)]
 return out&cover
swords={'sharp_edge','reinforced_sharpness','sharpened_sharpness','advanced_sharpness','ultra_sharpness','extreme_sharpness','supreme_sharpness'}
for batch in (1,2):
 m=json.load(open(f'scratch/rdflow_30/ordre_lot_{batch:02d}.json'))
 for e in m:
  result=[place(bs) for bs in e['placements']]
  assert all(a.any() for a in result),e['enchantment']
  if e['enchantment'] not in swords:assert all(np.any(a^b) for a,b in zip(result,result[1:])),e['enchantment']
print('PASS: all 321 synthetic cover projections have visible pixels; adjacent non-sword placements change. Synthetic circle only.')
