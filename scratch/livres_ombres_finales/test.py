from pathlib import Path
import json,collections
from PIL import Image
import numpy as np
p=Path('deliverables/livres_ombres_finales');w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text());old=json.loads(Path('deliverables/livres_guides_anti_bruit/deep_lucky_block_livres_enchantes.json').read_text());report=json.loads(Path('scratch/livres_ombres_finales/manifest.json').read_text())
n={x['id']:x for x in w['nodes']};o={x['id']:x for x in old['nodes']};l={x[0]:x for x in w['links']};ol={x[0]:x for x in old['links']}
assert len(n)==len(w['nodes']) and len(l)==len(w['links'])
def origin(i,name,nn=n,ll=l):return ll[next(v['link'] for v in nn[i]['inputs'] if v['name']==name)][1]
for id in [2,3,4,5,6,7,8,1413,42,43,2367]:assert n[id]['widgets_values']==o[id]['widgets_values'] and n[id].get('widgets_values_named')==o[id].get('widgets_values_named')
for node in n.values():
 for i,v in enumerate(node.get('inputs',[])):
  if v.get('link') is not None:assert l[v['link']][3:5]==[node['id'],i]
 for i,v in enumerate(node.get('outputs',[])):
  for link in v.get('links') or []:assert l[link][1:3]==[node['id'],i]
for j,s,ss,d,ds,t in l.values():assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and n[s]['order']<n[d]['order']
c=collections.Counter(x['type'] for x in n.values());assert c['KSampler']==44 and c['SaveImage']==33 and c['LoadImage']==9
atlas=np.array(Image.open(p/'atlas_guides_thematiques.png').convert('RGB'));a0=np.array(Image.open('deliverables/livres_guides_anti_bruit/atlas_guides_thematiques.png').convert('RGB'))
assert atlas.shape==(2112,64,3) and np.array_equal(atlas[:,:,:2],a0[:,:,:2]);geo=atlas[:64,:,2]
assert all(np.array_equal(atlas[64*k:64*k+64,:,2],geo) for k in range(33)) and set(np.unique(geo))>={0,10,22,24,34,36,46,48,58}
refdir=Path('deliverables/livres_miasma_progression');ref=np.array(Image.open(refdir/'reference_livre.png').convert('RGBA'));pages=np.array(Image.open(refdir/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128;buckle=np.array(Image.open(refdir/'masque_boucle.png').convert('L'))>127;band=np.array(Image.open(refdir/'masque_bandeau_complet.png').convert('L'))>127;cover=np.array(Image.open(refdir/'masque_couverture_complete.png').convert('L'))>127;sil=ref[:,:,3]>0
assert not np.any(geo[pages|buckle|~sil]);assert np.any(geo[band & (np.indices((64,64))[0]>=40)]);assert np.any(geo[sil&~cover&~band&~pages&~buckle])
# Explicit mask topology checks, including runtime protection even when atlas geometry is imperfect.
mask=report['mask'];geom=report['geometry'];soft=report['soft'];assert n[mask]['widgets_values']==[0,0,'add'] and origin(mask,'destination')==geom and origin(mask,'source')==soft
safe=origin(geom,'source');assert n[safe]['widgets_values'][2]=='subtract' and origin(safe,'source')==25;without_pages=origin(safe,'destination');assert n[without_pages]['widgets_values'][2]=='subtract' and origin(without_pages,'source')==12 and origin(without_pages,'destination')==15
assert origin(geom,'destination')==report['blue'];assert n[report['blue']]['widgets_values']==['blue']
assert n[origin(soft,'source')]['widgets_values']==[0.1,64,64]
user_no_buckle=origin(soft,'destination');assert origin(user_no_buckle,'source')==25;user_no_band=origin(user_no_buckle,'destination');assert origin(user_no_band,'source')==22 and origin(user_no_band,'destination')==1415
rng=np.random.default_rng(17)
for _ in range(20):
 silhouette=rng.random((64,64))>.1;page=rng.random((64,64))>.8;buck=rng.random((64,64))>.8;bn=rng.random((64,64))>.8;cv=rng.random((64,64))>.4;us=rng.random((64,64))>.5;g=rng.random((64,64));m=g*silhouette*(~page)*(~buck)+.1*us*cv*silhouette*(~page)*(~bn)*(~buck)
 assert not m[~silhouette|page|buck].any()
assert len(report['patch'])==33
for x in report['patch']:
 shade=x['shade'];rgba=x['rgba'];book=x['book'];assert origin(rgba,'image')==shade and origin(shade,'destination')==x['before'] and origin(shade,'mask')==mask and origin(shade,'source')==report['black'];assert n[report['black']]['widgets_values']==[64,64,1,0]
 assert x['oldshade'] not in n
 assert origin(x['anchor_d'],'destination')==origin(x['oldshade'],'destination',o,ol)
 assert origin(x['before'],'destination')==book if x['niveau']==3 else x['before']==book
 # Shade not fed to next levels; prevents repeated application over previous pixels.
 assert all(l[k][3]==rgba for k in n[shade]['outputs'][0]['links'])
for x in report['patch']:
 stem=f"{x['index']:03d}_";ap=p/'apercus_avant_apres';files=list(ap.glob(stem+f'*niveau_{x["niveau"]}_avant.png'));assert len(files)==1;before=np.array(Image.open(files[0]).convert('RGBA'));after=np.array(Image.open(str(files[0]).replace('_avant.png','_apres.png')).convert('RGBA'));assert np.array_equal(after[pages|buckle|~sil],before[pages|buckle|~sil]);assert np.array_equal(after[:,:,3],before[:,:,3]);assert np.any(after[:,:,:3]!=before[:,:,:3]);assert np.all(after[:,:,:3]<=before[:,:,:3])
print(f"PASS {len(n)} nodes/{len(l)} links DAG, 33 final composites after objects/effects, no accumulated shading, unchanged image selections, atlas RG, page/buckle/alpha tests, synthetic previews. No Comfy run.")
