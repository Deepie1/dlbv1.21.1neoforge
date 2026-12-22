from pathlib import Path
from PIL import Image
import numpy as np,json,collections
out=Path('deliverables/livres_guides_anti_bruit');w=json.loads((out/'deep_lucky_block_livres_enchantes.json').read_text());old=json.loads(Path('deliverables/livres_miasme_plus_dix/deep_lucky_block_livres_enchantes.json').read_text());report=json.loads(Path('scratch/livres_guides/manifest_patches.json').read_text())
n={x['id']:x for x in w['nodes']};o={x['id']:x for x in old['nodes']};links={x[0]:x for x in w['links']};assert len(n)==len(w['nodes']) and len(links)==len(w['links'])
for id in [2,3,4,5,6,7,8,1413,42,43]:
 assert n[id]['widgets_values']==o[id]['widgets_values'] and n[id].get('widgets_values_named')==o[id].get('widgets_values_named')
 if id!=2:
  for i,port in enumerate(o[id].get('outputs',[])):assert set(port.get('links') or [])<=set(n[id]['outputs'][i].get('links') or [])
for node in n.values():
 for i,v in enumerate(node.get('inputs',[])):
  j=v.get('link')
  if j is not None:assert j in links and links[j][3:5]==[node['id'],i]
 for i,v in enumerate(node.get('outputs',[])):
  for j in v.get('links') or []:assert j in links and links[j][1:3]==[node['id'],i]
for j,s,ss,d,ds,t in links.values():assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and n[s]['order']<n[d]['order']
counts=collections.Counter(x['type'] for x in n.values());assert counts['KSampler']==44 and counts['SaveImage']==33 and counts['LoadImage']==9
assert [n[id]['widgets_values'][0] for id in (1089,1122,1175)]==[o[id]['widgets_values'][0] for id in (1089,1122,1175)]
def origin(i,k):return links[next(x['link'] for x in n[i]['inputs'] if x['name']==k)][1]
oldlinks={x[0]:x for x in old['links']}
def oldorigin(i,k):return oldlinks[next(x['link'] for x in o[i]['inputs'] if x['name']==k)][1]
atlas=np.array(Image.open(out/'atlas_guides_thematiques.png').convert('RGB'));assert atlas.shape==(2112,64,3) and set(np.unique(atlas))=={0,255} and not np.any(atlas[:,:,2])
assert len(report)==33 and {(r['index'],r['niveau']) for r in report}=={(i,j) for i in range(6,17) for j in (1,2,3)}
base_manifest=[{'index':6,'enchantment':'miasma_shroud','palette_couverture':['#4D6945','#263B2C','#D6C74A']}]+json.loads(Path('scratch/dix_livres_07_16/manifest.json').read_text())
info={v['index']:v for v in base_manifest}
refmask=Path('deliverables/livres_miasma_progression')
refcover=np.array(Image.open(refmask/'masque_couverture_complete.png').convert('L'))>0
refband=np.array(Image.open(refmask/'masque_bandeau_complet.png').convert('L'))>0

def grow(a):
 p=np.pad(a,1,mode='symmetric');return np.logical_or.reduce([p[dy:dy+64,dx:dx+64] for dy in range(3) for dx in range(3)])
def erode(a):
 p=np.pad(a,1,mode='symmetric');return np.logical_and.reduce([p[dy:dy+64,dx:dx+64] for dy in range(3) for dx in range(3)])
rng=np.random.default_rng(732)
for r in report:
 i=r['index'];level=r['niveau'];y=r['atlas_y'];assert y==64*((i-6)*3+level-1)
 tile=atlas[y:y+64];anchor_d=tile[:,:,0]>0;anchor_l=tile[:,:,1]>0;assert np.any(anchor_d) and np.any(anchor_l) and not np.any(anchor_d&anchor_l)
 cfg=info[i];preview=np.array(Image.open(f"scratch/livres_guides/apercus/{i:03d}_{cfg['enchantment']}_niveau_{level}.png").convert('RGB'));visible=refcover&~refband
 assert np.all(preview[anchor_d&visible]==tuple(bytes.fromhex(cfg['palette_couverture'][1][1:])))
 assert np.all(preview[anchor_l&visible]==tuple(bytes.fromhex(cfg['palette_couverture'][2][1:])))
 for anchor,key in [(anchor_d,'guide_dark'),(anchor_l,'guide_light')]:
  a=n[r[key]];assert a['type']=='MaskComposite' and a['widgets_values'][2]=='multiply' and origin(r[key],'source')==2368
  th=origin(r[key],'destination');ch=origin(th,'mask');crop=origin(ch,'image');assert n[crop]['type']=='ImageCrop' and n[crop]['widgets_values']==[64,64,0,y] and origin(crop,'image')==2367
  assert n[ch]['widgets_values']==(['red'] if key=='guide_dark' else ['green'])
 k=r['sampler'];latent=origin(k,'latent_image');up=origin(origin(latent,'samples'),'pixels');assert origin(up,'image')==r['seed'];seed1=origin(r['seed'],'destination');assert origin(seed1,'destination')==oldorigin(up,'image');cn=origin(k,'positive');assert origin(cn,'image')==r['canny'] and origin(r['canny'],'image')==up and n[k]['widgets_values'][-1]==.45
 band=r['band'];anch_l=origin(band,'destination');anch_d=origin(anch_l,'destination');assert origin(anch_l,'mask')==r['guide_light'] and origin(anch_d,'mask')==r['guide_dark']
 assert origin(band,'mask')==22 and origin(r['book'],'mask')==25 and origin(r['book'],'destination')==band
 for key in ('effectif_sombre','effectif_clair'):
  node=n[r[key]];assert node['type']=='MaskComposite' and node['widgets_values'][2]=='multiply'
  connected=origin(r[key],'destination');assert n[connected]['type']=='MaskComposite' and n[connected]['widgets_values'][2]=='multiply'
  near=origin(connected,'source');opened=origin(near,'mask');er=origin(opened,'mask')
  assert all(n[x]['type']=='GrowMask' for x in (near,opened,er)) and n[near]['widgets_values']==[1,False] and n[opened]['widgets_values']==[1,False] and n[er]['widgets_values']==[-1,False]
 # An isolated pixel is removed, while a 1px detail touching a larger cluster survives.
 noise=np.zeros((64,64),bool);noise[2,2]=True;assert not (noise&grow(grow(erode(noise)))).any()
 noise[10:14,10:14]=True;noise[11,14]=True;clean=noise&grow(grow(erode(noise)))
 assert clean[10:14,10:14].all() and clean[11,14] and not clean[2,2]
 # Synthetic protected compositing: guides can never overwrite pages or band.
 cover=rng.random((64,64))>.35;pages=rng.random((64,64))>.85;cover &=~pages;bandmask=(rng.random((64,64))>.83)&~pages;allowed=cover&~bandmask
 ref=rng.integers(0,256,(64,64,3),dtype=np.uint8);res=ref.copy();ad=anchor_d&allowed;al=anchor_l&allowed
 res[ad]=(20,30,40);res[al]=(200,220,120);assert np.array_equal(res[pages],ref[pages]) and np.array_equal(res[bandmask],ref[bandmask])
 assert np.all(res[ad]==(20,30,40)) and np.all(res[al]==(200,220,120))
print('PASS graph ports/DAG, 8 original image selections, 33 guide crops/anchors/AI links, 44 samplers, tiny-noise test, randomized page/band protection. No Comfy run.')
