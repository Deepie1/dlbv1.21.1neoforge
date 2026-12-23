"""Compare lot 4 revisions and measure synthetic projected center visibility."""
import json,difflib,collections
from pathlib import Path
import numpy as np
from PIL import Image
old=json.loads(Path('deliverables/rdflow_lot_04_full/workflow_lot_04_30_enchantements.json').read_text())
new=json.loads(Path('deliverables/rdflow_lot_04_logo_90_full/workflow_lot_04_30_enchantements.json').read_text())
a={n['id']:n for n in old['nodes']};b={n['id']:n for n in new['nodes']}
assert a.keys()==b.keys() and old['links']==new['links'] and old['groups']==new['groups']
c=collections.Counter()
for i,x in a.items():
 y=b[i];assert x['type']==y['type'] and x['title']==y['title']
 if x.get('widgets_values')!=y.get('widgets_values'):
  c[x['type']]+=1
  if x['type']=='GLSLShader':
   assert 'grand logo et petits sprites' in x['title']
   diff=[z for z in difflib.ndiff(x['widgets_values'][0].splitlines(),y['widgets_values'][0].splitlines()) if z[0] in '+-']
   assert diff and all('sampleBox(u_image0,p' in z for z in diff)
  else:assert x['type']=='SaveImage'
assert c=={'GLSLShader':84,'SaveImage':84},c
A=json.loads(Path('scratch/rdflow_lot_04/ordre_lot_04.json').read_text());B=json.loads(Path('scratch/rdflow_lot_04_logo_90/ordre_lot_04.json').read_text())
for old_e,new_e in zip(A,B):
 for k in ('index','enchantment','levels','family','aura_levels','aura_radii','aura_style','effect_description','palette','central_prompt','minor_prompt'):
  assert old_e[k]==new_e[k],(old_e['enchantment'],k)
 for before,after in zip(old_e['placements'],new_e['placements']):
  assert before[1:]==after[1:]
  x,y,size=after[0];assert 0<=x and 0<=y and x+size<=64 and y+size<=64 and size<=.9*64 and size>before[0][2]
 assert new_e['placements'][-1][0][2]==57
print('PASS: 84 logos enlarged, maximum 57/64 per side, no box clips the flat canvas; accents and RD Flow settings unchanged.')
base=Path('deliverables/rdflow_lot_04')
mask=np.asarray(Image.open(base/'masques_livre_couverture_bande_boucle.png').convert('RGB'))[:,:,0]>127
alpha=np.asarray(Image.open(base/'reference_livre_64.png').convert('RGBA'))[:,:,3]>127
Y,X=np.indices((64,64));dx=X+.5-36;dy=Y+.5-4
u=np.floor((20*dx+40*dy)/1440*64)+.5;v=np.floor((-20*dx+32*dy)/1440*64)+.5
circle=np.fromfunction(lambda y,x:((x-31.5)/27)**2+((y-31.5)/27)**2<1,(64,64))
def stats(box):
 l,t,s=box;xx=np.floor((u-l)*64/s).astype(int);yy=np.floor((v-t)*64/s).astype(int)
 inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64)&circle[np.clip(yy,0,63),np.clip(xx,0,63)]
 center=inside&(xx>24)&(xx<40)&(yy>24)&(yy<40)
 return (inside&mask&alpha).sum(),(center&mask&alpha).sum()/max(1,center.sum())
prev=[];curr=[]
for x,y in zip(A,B):
 for p,q in zip(x['placements'],y['placements']):prev.append(stats(p[0]));curr.append(stats(q[0]))
prev=np.asarray(prev);curr=np.asarray(curr)
assert curr[:,0].mean()>prev[:,0].mean() and curr[:,1].mean()<prev[:,1].mean()
print(f'PASS synthetic projection: mean footprint {prev[:,0].mean():.1f} to {curr[:,0].mean():.1f} pixels; central-region samples visible {prev[:,1].mean()*100:.1f}% to {curr[:,1].mean()*100:.1f}%.')
print('NOT TESTED: real RD Flow sprite, runtime, appearance or Cloud; enlargement increases occlusion risk under strap.')
