from pathlib import Path
from collections import Counter
import json,numpy as np
from PIL import Image,ImageDraw
p=Path('deliverables/livres_miasma_progression');w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};c=Counter(n['type'] for n in ns.values());titles={n['title']:n for n in ns.values()}
assert len(ns)==len(w['nodes']) and len(ls)==len(w['links']) and c['KSampler']==4 and c['SaveImage']==3
for lid,s,si,d,di,t in w['links']:
 assert ns[s]['outputs'][si]['type']==t==ns[d]['inputs'][di]['type'] and lid in ns[s]['outputs'][si]['links'] and ns[d]['inputs'][di]['link']==lid and ns[s]['order']<ns[d]['order']
def source(n,name):
 i=next(v for v in n['inputs'] if v['name']==name);l=ls[i['link']];return ns[l[1]]
def sn(id,name):return source(ns[id],name)
assert sn(1092,'image')['id']==1086 and sn(1125,'image')['id']==1119
assert sn(1109,'destination')['title']=='Niveau 2 — ajouter la verrue jaune II'
assert sn(1142,'destination')['title']=='Niveau 3 — ajouter la verrue jaune III'
assert sn(1076,'destination')['title']=='Niveau 1 — ajouter la verrue jaune I'
assert ns[1179]['widgets_values']==[64,64,1,0xE6527E]
assert all(ns[1179]['widgets_values'][3]!=ns[i]['widgets_values'][3] for i in (1176,1177,1178))
assert [ns[i]['widgets_values'][0] for i in (1062,1095,1128,1158)]==[6001,6002,6003,3006012]
assert ns[43]['widgets_values']==['lllyasviel__sd_control_collection__diffusers_xl_canny_full.safetensors']
assert ns[1099]['title'].startswith('Niveau 2 — retouche locale') and ns[1132]['title'].startswith('Niveau 3 — retouche locale')
# Execute only binary-mask math over the known reference assets; no inference.
ref=np.array(Image.open(p/'reference_livre.png').convert('RGBA')); alpha=ref[:,:,3]
P=np.array(Image.open(p/'masque_pages_protegees_maskeditor.png').convert('RGBA'))[:,:,3];C=np.array(Image.open(p/'masque_couverture_complete.png').convert('L'))>0;B=np.array(Image.open(p/'masque_bandeau_complet.png').convert('L'))>0;K=np.array(Image.open(p/'masque_boucle.png').convert('L'))>0
masks={2:(255-alpha)/255.0,3:C.astype(float),4:B.astype(float),5:K.astype(float),6:(255-P)/255.0}
def em(n):
 if n['id'] in masks:return masks[n['id']]
 t=n['type'];v=n.get('widgets_values',[])
 if t=='ThresholdMask':r=(em(source(n,'mask'))>v[0]).astype(float)
 elif t=='InvertMask':r=1-em(source(n,'mask'))
 elif t=='SolidMask':r=np.full((v[2],v[1]),v[0],float)
 elif t=='MaskComposite':
  a=em(source(n,'destination')).copy();b=em(source(n,'source'));x,y,op=v;h=min(a.shape[0]-y,b.shape[0]);ww=min(a.shape[1]-x,b.shape[1]);d=a[y:y+h,x:x+ww];b=b[:h,:ww]
  if op=='multiply':d*=b
  elif op=='add':d+=b
  elif op=='subtract':d-=b
  elif op=='or':d[:]=np.logical_or(d.round(),b.round())
  else:raise AssertionError(op)
  r=np.clip(a,0,1)
 else:raise AssertionError((n['id'],t,n['title']))
 masks[n['id']]=r;return r
name=lambda title: titles[title]
w1=em(name('Niveau 1 — verrue jaune − bandeau'))>0;w2=em(name('Niveau 2 — verrue jaune − bandeau'))>0;w3=em(name('Niveau 3 — verrue jaune − bandeau'))>0
z2=em(source(ns[1099],'mask'))>0;z3=em(source(ns[1132],'mask'))>0
assert [int(x.sum()) for x in (w1,w2,w3)]==[48,80,96]
assert np.all(~w2|z2) and np.all(~w3|z3) and not np.any(z2&z3)
assert not np.any((w1|w2|w3)&B) and not np.any(w1&w2) and not np.any(w1&w3) and not np.any(w2&w3)
assert not np.any((z2|z3)&(B|(P<255)))
assert sn(1094,'mask')['title']=='Niveau 2 — zone locale — masque latent' and sn(1127,'mask')['title']=='Niveau 3 — zone locale — masque latent'
# Simulate many arbitrary AI outcomes. Every completed 4x4 block has exact
# palette and later edits cannot overwrite older output outside its zone.
base=np.array([0x4d,0x69,0x45],np.uint8);dark=np.array([0x46,0x34,0x51],np.uint8);yellow=np.array([0xd6,0xc7,0x4a],np.uint8);pink=np.array([0xe6,0x52,0x7e],np.uint8)
original=ref[:,:,:3];rng=np.random.default_rng(321);last=None
for _ in range(50):
 rnd=lambda:np.repeat(np.repeat(rng.integers(0,3,(16,16)),4,axis=0),4,axis=1)
 rgb=np.stack([base,dark,yellow]);im=original.copy();im=np.where(C[...,None],rgb[rnd()],im);im=np.where((w2|w3)[...,None],base,im);im=np.where(w1[...,None],yellow,im);im=np.where(B[...,None],pink,im);im=np.where(K[...,None],original,im);i1=im.copy()
 im=np.where(z2[...,None],rgb[rnd()],im);im=np.where(w2[...,None],yellow,im);im=np.where(B[...,None],pink,im);im=np.where(K[...,None],original,im);i2=im.copy()
 im=np.where(z3[...,None],rgb[rnd()],im);im=np.where(w3[...,None],yellow,im);im=np.where(B[...,None],pink,im);im=np.where(K[...,None],original,im);i3=im.copy()
 assert np.all(i1[w2]==base) and np.all(i1[w3]==base) and np.all(i2[w2]==yellow) and np.all(i2[w3]==base) and np.all(i3[w2|w3]==yellow)
 assert np.array_equal(i2[~z2],i1[~z2]) and np.array_equal(i3[~z3],i2[~z3])
 assert np.all(np.any(i1[w2]!=i2[w2],axis=1)) and np.all(np.any(i2[w3]!=i3[w3],axis=1))
 for t in (i1,i2,i3):
  assert np.all(t[B&~K]==pink) and np.array_equal(t[K],original[K]);assert np.array_equal(t[P<255],original[P<255])
  assert set(map(tuple,t[C&~B]))<=set(map(tuple,[base,dark,yellow]))
  for y in range(0,64,4):
   for x in range(0,64,4):assert len(np.unique(t[y:y+4,x:x+4].reshape(-1,3),axis=0))==1
 last=i3
# Geometric coordinate preview: not AI results; future marks are preview colors.
img=Image.new('RGBA',(64,64),(40,45,52,255));img.alpha_composite(Image.open(p/'reference_livre.png').convert('RGBA'))
for mask,color in [(w1,(255,228,82,255)),(w2,(47,219,226,255)),(w3,(99,157,255,255))]:
 a=Image.fromarray((mask*255).astype('uint8'),'L');layer=Image.new('RGBA',(64,64),color);layer.putalpha(a);img.alpha_composite(layer)
img.resize((512,512),Image.Resampling.NEAREST).save(p/'apercu_emplacements_progressifs.png')
print('OK: original model and prior-level wiring, distinct ribbon, 3 disjoint deterministic markers (3, 5, 6 grid cells), locked zones, 50 random simulations.')
print('NOT TESTED: ComfyUI/Cloud, real image model, visual quality, selected user masks or luminosity contrast in situ.')
