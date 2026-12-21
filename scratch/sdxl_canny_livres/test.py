"""Offline checks; Pillow and NumPy required. Does not run ComfyUI."""
from pathlib import Path
from collections import Counter
import json, numpy as np
from PIL import Image
p=Path('deliverables/livres_sdxl_canny64')
w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text())
n={x['id']:x for x in w['nodes']}; l={x[0]:x for x in w['links']}; c=Counter(x['type'] for x in n.values())
assert len(n)==len(w['nodes']) and len(l)==len(w['links'])
for lid,s,si,d,di,typ in w['links']:
 assert n[s]['outputs'][si]['type']==typ==n[d]['inputs'][di]['type']
 assert lid in n[s]['outputs'][si]['links'] and n[d]['inputs'][di]['link']==lid
assert all(c[k]==264 for k in ('KSampler','SaveImage','ImageCompositeMasked','JoinImageWithAlpha','SetLatentNoiseMask','ControlNetApplyAdvanced','ImageQuantize'))
assert c['Canny']==1
refnode=next(x for x in n.values() if x['type']=='LoadImage' and x['title'].startswith('01'))
masknode=next(x for x in n.values() if x['type']=='LoadImage' and x['title'].startswith('02'))
def source(x,name):
 inp=next(i for i in x['inputs'] if i['name']==name); link=l[inp['link']];return n[link[1]],link[2]
for x in n.values():
 if x['type']=='ImageCompositeMasked':
  assert source(x,'mask')==(masknode,1)
  dst,_=source(x,'destination'); assert dst['type'] in ('ImageCompositeMasked','LoadImage')
  if dst['type']=='LoadImage':assert dst==refnode
 if x['type']=='JoinImageWithAlpha':assert source(x,'alpha')==(refnode,1)
 if x['type']=='KSampler':assert x['widgets_values'][-1]==0.6
 if x['type']=='ControlNetApplyAdvanced':assert x['widgets_values']==[0.85,0.0,1.0]
ref=np.array(Image.open(p/'reference_livre.png').convert('RGBA')); orig=np.array(Image.open(p/'masque_couverture.png').convert('L')); helper=np.array(Image.open(p/'masque_couverture_maskeditor.png').convert('RGBA'));mask=255-helper[:,:,3]
assert ref.shape==(64,64,4) and mask.shape==(64,64) and np.array_equal(orig,mask)
assert set(np.unique(mask)).issubset({0,255}) and np.all(ref[mask>0,3]==255)
random=np.random.default_rng(3).integers(0,256,(64,64,3),dtype=np.uint8)
out=ref.copy();out[:,:,:3]=np.where((mask>0)[...,None],random,ref[:,:,:3])
assert np.array_equal(out[mask==0],ref[mask==0]);assert np.array_equal(out[:,:,3],ref[:,:,3])
print('OK: graphe statique, 264 niveaux, chaînage, masque et alpha ; composition simulée.')
print('NON TESTÉ: ComfyUI, modèles, Cloud, rendu, génération.')
