#!/usr/bin/env python3
"""Synthetic pupil-placement check against local masks; not a generated eye."""
import json,numpy as np
from PIL import Image
A=np.asarray(Image.open('deliverables/rdflow_lot_05_auras_vision_full/masques_livre_couverture_bande_boucle.png').convert('RGB'))
cover=A[:,:,0]>127;items=json.load(open('scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json'))
Y,X=np.indices((64,64));dx=X+.5-36;dy=Y+.5-4;u=(20*dx+40*dy)*64/1440;v=(-20*dx+32*dy)*64/1440
for name in ('echolocation','omniscient_perception'):
 e=next(x for x in items if x['enchantment']==name);x,y,w=e['placements'][0][0]
 def frac(shift):
  y=np.clip((64-w)/2+shift,0,64-w);qx=(u-x)*64/w;qy=(v-y)*64/w
  pupil=(qx>=25)&(qx<39)&(qy>=25)&(qy<39)
  return (pupil&cover).sum()/pupil.sum()
 old=frac(-4);new=frac(-8);assert new>old and new>=.8,(name,old,new)
 print(f'{name}: synthetic central test patch visible {old:.0%} -> {new:.0%}')
print('PASS synthetic placement only; real pupils are not necessarily centered or visible.')
