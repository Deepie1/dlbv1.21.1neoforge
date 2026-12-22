#!/usr/bin/env python3
"""Offline graph and CPU geometry tests, not Comfy or an AI render."""
from pathlib import Path
from PIL import Image
import numpy as np,json,collections,re
p=Path('deliverables/rdflow_livre_pilote');w=json.loads((p/'miasme_I_rdflow64_complet.json').read_text());n={x['id']:x for x in w['nodes']}; ls={x[0]:x for x in w['links']}
assert len(n)==13 and len(ls)==12 and set(n)==set(range(1,14))
for i,s,ss,d,ds,t in ls.values():
 assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and i in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==i and n[s]['order']<n[d]['order']
types=collections.Counter(x['type'] for x in n.values())
assert types['RDFlow64Generate']==1 and types['RDFlow64Loader']==1 and types['GLSLShader']==1 and types['LoadImage']==3 and types['SaveImage']==4
assert not any(types[x] for x in ('KSampler','CheckpointLoaderSimple','LoraLoader','VAEEncode','ControlNetLoader'))
assert n[7]['widgets_values'][1:]==[1002,'fixed',1,'transparent',16,4.,1,'']
assert n[8]['widgets_values'][0]==Path('scratch/rdflow_livre_pilote/projection.frag').read_text()
assert n[8]['widgets_values'][1]=='from_input'
for k,src,slot in [(0,5,0),(1,7,3),(2,3,0),(3,4,0)]:
 assert n[8]['inputs'][k]['name']==f'images.image{k}' and ls[n[8]['inputs'][k]['link']][1:3]==[src,slot]
assert n[12]['widgets_values']==['nearest-exact',256,256,'disabled']
orig=np.array(Image.open(p/'reference_livre_64.png').convert('RGBA'));allowed=np.array(Image.open(p/'masque_autorise_livre_64.png').convert('L'))>127
flat=np.array(Image.open(p/'couverture_aplatie_64_estimee.png').convert('RGB')); root=Path('deliverables/livres_miasma_progression')
cover=np.array(Image.open(root/'masque_couverture_complete.png').convert('L'))>127
band=np.array(Image.open(root/'masque_bandeau_complet.png').convert('L'))>127
clasp=np.array(Image.open(root/'masque_boucle.png').convert('L'))>127
pages=np.array(Image.open(root/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
assert orig.shape==(64,64,4) and flat.shape==(64,64,3) and allowed.shape==(64,64)
assert np.array_equal(allowed,cover&~band&~clasp&~pages&(orig[:,:,3]>0))
assert not np.any(allowed&(band|clasp|pages))
# Contrived opaque diagnostic pixels. They are NOT an AI sprite.
y,x=np.indices((64,64)); sprite=np.zeros((64,64,4),np.uint8)
q=((x-32)**2+(y-30)**2<20**2);sprite[q]=[244,15,240,255]
# Match shader nearest lookup and two locations.
def placed(u,v):
 out=np.zeros((64,64,4),np.uint8)
 for left,top,size in ((20,6,20),(21,44,12)):
  xx=np.floor((u-left)/size*64).astype(int);yy=np.floor((v-top)/size*64).astype(int)
  valid=(xx>=0)&(yy>=0)&(xx<64)&(yy<64)
  yy=np.clip(yy,0,63);xx=np.clip(xx,0,63); pix=sprite[yy,xx].copy();pix[~valid]=0
  m=pix[:,:,3]>=128;out[m]=pix[m]
 return out
def mapping(px,py):
 dx=px-36.;dy=py-4.
 return (20*dx+40*dy)/1440*64,(-20*dx+32*dy)/1440*64
u,v=mapping(x+.5,y+.5);marks=placed(u,v);us,vs=mapping(x-.5,y-.5);shadow=placed(us,vs)
opaque=marks[:,:,3]>=128;sh=(shadow[:,:,3]>=128)&~opaque&allowed
res=orig.copy();res[sh,:3]=(res[sh,:3].astype(float)*.82).astype('uint8'); painted=allowed&opaque;res[painted,:3]=marks[painted,:3]
changed=np.any(res!=orig,axis=2)
assert painted.sum()>5 and sh.sum()>0 and np.array_equal(res[~allowed],orig[~allowed])
assert not np.any(changed&(band|clasp|pages)) and np.array_equal(orig[:,:,3],res[:,:,3])
flatmarks=placed(x+.5,y+.5);assert (flatmarks[:,:,3]>0).sum()>0
Image.fromarray(res,'RGBA').save('scratch/rdflow_livre_pilote/diagnostic_synthetique_NON_IA.png')
print(f'PASS graph 13 nodes/12 links; 1 generator; 3 inputs; fixed seed; protection {allowed.sum()}px; CPU synthetic mapping {painted.sum()} sprite pixels + {sh.sum()} shadow pixels; preserved all protected pixels. No Comfy or RD Flow inference.')
