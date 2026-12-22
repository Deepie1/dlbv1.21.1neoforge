import json,collections,subprocess
from pathlib import Path
import numpy as np
p=Path('scratch/dix_livres_07_16');w=json.loads(Path('deliverables/livres_miasme_plus_dix/deep_lucky_block_livres_enchantes.json').read_text());old=json.loads((p/'source_utilisateur.json').read_text());m=json.loads((p/'manifest.json').read_text());n={v['id']:v for v in w['nodes']};on={v['id']:v for v in old['nodes']};l={v[0]:v for v in w['links']};oldlinks={v[0]:v for v in old['links']}
assert len(n)==len(w['nodes']) and len(l)==len(w['links']) and all(l[i]==edge for i,edge in oldlinks.items())
for i in [2,3,4,5,6,7,8,1413,42,43]:
 assert n[i]['type']==on[i]['type'] and n[i]['widgets_values']==on[i]['widgets_values'] and n[i].get('widgets_values_named')==on[i].get('widgets_values_named')
 for j,output in enumerate(on[i]['outputs']):assert set(output.get('links') or [])<=set(n[i]['outputs'][j].get('links') or [])
for node in n.values():
 for slot,oport in enumerate(node.get('outputs', [])):
  for id in oport.get('links') or []:
   assert id in l and l[id][1:3]==[node['id'],slot]
 for slot,iport in enumerate(node.get('inputs', [])):
  id=iport.get('link')
  if id is not None:assert id in l and l[id][3:5]==[node['id'],slot]
for id,s,ss,d,di,t in l.values():
 assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][di]['type'] and id in n[s]['outputs'][ss]['links'] and n[d]['inputs'][di]['link']==id and n[s]['order']<n[d]['order']
counts=collections.Counter(v['type'] for v in n.values());assert counts['KSampler']==44 and counts['SaveImage']==33 and counts['LoadImage']==8
for i in (1089,1122,1175):assert n[i]['widgets_values']==on[i]['widgets_values']
def origin(id,name):return l[next(x['link'] for x in n[id]['inputs'] if x['name']==name)][1]
def color(s):return tuple(bytes.fromhex(s[1:]))
for i,e in enumerate(m,7):
 assert e['index']==i and e['maximum_normal']==3 and [x['niveau'] for x in e['outputs']]==[1,2,3]
 data=json.loads(subprocess.check_output(['git','show',f"52431acd12a7c13208ac21abf5d9a526a4657b6e:src/main/resources/data/deep_lucky_block/enchantment/{e['enchantment']}.json"]));assert data['max_level']==3
 assert len(set(e['palette_couverture']+[e['bandeau'],e['effet_pale']]))==5
 previous=2
 for lv in e['outputs']:
  k=lv['cover_sampler'];latent=origin(k,'latent_image');vae=origin(latent,'samples');up=origin(vae,'pixels');assert origin(up,'image')==previous and origin(latent,'mask')==30
  book=lv['book_node'];assert origin(book,'source')==2 and origin(book,'mask')==25
  band=origin(book,'destination');assert origin(band,'mask')==22
  shadowed=origin(band,'destination');assert 'ombres de couverture' in n[shadowed]['title']
  full=origin(shadowed,'destination');assert origin(full,'destination')==previous and origin(full,'mask')==18
  shadow_mask=origin(shadowed,'mask');assert origin(origin(shadow_mask,'destination'),'destination')==1415
  prompt=origin(origin(k,'positive'),'positive');text=n[prompt]['widgets_values'][0];assert e['enchantment'] in text and f"level {lv['niveau']} of 3" in text and all(s in text for s in e['palette_couverture'])
  saved=n[lv['save_node']];assert saved['type']=='SaveImage' and f"{e['index']:03d}_{e['enchantment']}/niveau_0{lv['niveau']}" in saved['widgets_values'][0]
  if lv['niveau']==3:
   rgba=origin(lv['save_node'],'images');effect_image=origin(rgba,'image');alpha_inverse=origin(rgba,'alpha');opacity=origin(alpha_inverse,'mask')
   assert n[effect_image]['title'].endswith('effet pâle séparé') and origin(effect_image,'destination')==book
   ext=origin(effect_image,'mask');assert origin(ext,'source')==27 and origin(opacity,'destination')==15 and origin(opacity,'source')==ext
  previous=book
 # Integer-cell synthetic collage checks: no pages changed, only three cover colors; band and buckle overwrite their portions.
 rng=np.random.default_rng(i);raw=rng.random((64,64));dark=raw<=.30;light=raw>.68
 cover=rng.random((64,64))>.4;pages=rng.random((64,64))>.82;cover &=~pages
 shadow=rng.random((64,64))>.6;band=(rng.random((64,64))>.8)&~pages;clasp=(rng.random((64,64))>.9)&~pages
 source=rng.integers(0,256,(64,64,3),dtype=np.uint8);out=source.copy();palette=np.array([color(s) for s in e['palette_couverture']],np.uint8)
 quant=np.broadcast_to(palette[0],(64,64,3)).copy();quant[dark]=palette[1];quant[light]=palette[2];out[cover]=quant[cover];out[cover&shadow&~dark&~light]=palette[1]
 assert set(map(tuple,out[cover])).issubset(set(map(tuple,palette))) and np.array_equal(out[pages],source[pages])
 out[band]=color(e['bandeau']);out[clasp]=source[clasp];assert np.array_equal(out[pages],source[pages])
print('PASS: source images/model selections, old links, 10 registry levels, 30 chained outputs, graph types/DAG, 10 simulated palettes and protected pages. No Comfy run.')
