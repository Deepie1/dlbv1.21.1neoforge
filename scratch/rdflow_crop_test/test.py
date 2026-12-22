#!/usr/bin/env python3
"""CPU mirror of the 2-pass GLSL crop, for geometry and wiring; not GPU inference."""
import json,re
from pathlib import Path
from PIL import Image
import numpy as np

def normalize(a):
 h,w=a.shape;assert (h,w)==(64,64)
 yy,xx=np.where(a)
 if len(xx)==0:return np.zeros_like(a)
 lx,hx,ly,hy=xx.min(),xx.max()+1,yy.min(),yy.max()+1
 side=min(64,max(8,max(hx-lx,hy-ly)+2));cx=(lx+hx)*.5;cy=(ly+hy)*.5
 y,x=np.indices((64,64));x=np.floor(cx-side*.5+(x+.5)*side/64).astype(int);y=np.floor(cy-side*.5+(y+.5)*side/64).astype(int)
 valid=(x>=0)&(y>=0)&(x<64)&(y<64)
 return valid&a[np.clip(y,0,63),np.clip(x,0,63)]

def sample(boxes,u,v,clip,spr):
 out=np.zeros((64,64),bool)
 for left,top,size in boxes:
  xx=np.floor((u-left)*64/size).astype(int);yy=np.floor((v-top)*64/size).astype(int)
  inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64)
  out |= inside & spr[np.clip(yy,0,63),np.clip(xx,0,63)]
 return out&clip
z=np.zeros((64,64),bool)
assert not normalize(z).any()
tiny=z.copy();tiny[24:40,28:36]=True
out=normalize(tiny);yy,xx=np.where(out)
assert out.sum()>tiny.sum()*5 and 1.8<(yy.max()-yy.min()+1)/(xx.max()-xx.min()+1)<2.2
for x,y in [(0,0),(63,63),(32,32)]:
 single=z.copy();single[y,x]=True;assert normalize(single).any()
assert normalize(np.ones((64,64),bool)).all()
y,x=np.indices((64,64));dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
cover=np.array(Image.open('deliverables/rdflow_10_corrige/masques_livre_couverture_bande_boucle.png'))[:,:,0]>127
# Typical centrally-padded round sprite; compare Miasma I against the old layout.
sprite=(x-32)**2+(y-32)**2<9**2
m=json.load(open('scratch/rdflow_10_corrige/manifest.json'))
old=sample([(20,6,20),(15.5,43.5,11)],u,v,cover,sprite)
new=sample(m[5]['placements'][0],u,v,cover,normalize(sprite))
assert new.sum()>old.sum()*2,(int(old.sum()),int(new.sum()))
print('PASS synthetic padded motif Miasma I: projected cover pixels old/new',int(old.sum()),int(new.sum()))
for lot,file in [('10_corrige','workflow_unique_10_enchantements_corrige.json'),('11_20','workflow_unique_enchantements_11_20.json')]:
 w=json.load(open(Path(f'deliverables/rdflow_{lot}')/file));nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
 def parent(node,name):return nodes[links[next(i['link'] for i in node['inputs'] if i['name']==name)][1]]
 motifs=[n for n in nodes.values() if n['type']=='GLSLShader' and 'composition 2D' in n['title']]
 for node in motifs:
  norm=parent(node,'images.image1');assert 'recentrer le motif' in norm['title']
  rows=parent(norm,'images.image1');sprite=parent(norm,'images.image0')
  assert 'détecter la zone opaque' in rows['title'] and parent(rows,'images.image0')['id']==sprite['id']
  assert sprite['type']=='RDFlow64Generate' and 'sprite motif' in sprite['title']
  assert all(n['widgets_values'][1]=='from_input' for n in (rows,norm,node))
 print('PASS',lot,len(motifs),'levels wired to 10 normalized cover sprites, not to aura sprites')
print('CPU mirror only; no ComfyUI, GPU, RD Flow, or Cloud execution.')
