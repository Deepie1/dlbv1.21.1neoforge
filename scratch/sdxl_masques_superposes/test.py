from pathlib import Path
from collections import Counter,deque
import json,numpy as np,hashlib
from PIL import Image
p=Path('deliverables/livres_miasma_superpose');orig=json.loads(Path('2deep_lucky_block_livres_enchantes.json').read_text());w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}; c=Counter(n['type'] for n in ns.values());assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
assert c['KSampler']==4 and c['SaveImage']==3 and c['Canny']==1
for id,s,si,d,di,t in w['links']:
 assert ns[s]['outputs'][si]['type']==t==ns[d]['inputs'][di]['type']
 assert id in ns[s]['outputs'][si]['links'] and ns[d]['inputs'][di]['link']==id and ns[s]['order']<ns[d]['order']
def src(n,name):
 v=next(i for i in n['inputs'] if i['name']==name); l=ls[v['link']];return ns[l[1]]
def color(n):
 assert n['type']=='EmptyImage' and n['widgets_values'][:3]==[64,64,1]
 return n['widgets_values'][3]
old={n['id']:n for n in orig['nodes']}
for id in (2,6,7,8,42,43):assert ns[id]['widgets_values']==old[id]['widgets_values'] and ns[id].get('widgets_values_named')==old[id].get('widgets_values_named')
assert ns[43]['widgets_values']==['lllyasviel__sd_control_collection__diffusers_xl_canny_full.safetensors']
assert src(ns[18],'source')['id']==12 and src(ns[22],'source')['id']==12 and src(ns[25],'source')['id']==12
assert src(ns[28],'mask')['id']==18
expected_seeds=[6001,6002,6003,3006012];assert sorted(n['widgets_values'][0] for n in ns.values() if n['type']=='KSampler')==sorted(expected_seeds)
prev=ns[2]
for level,up,down,cover,band,clasp,save in [(1,1059,1064,1066,1076,1086,1089),(2,1092,1097,1099,1109,1119,1122),(3,1125,1130,1132,1142,1152,1175)]:
 assert src(ns[up],'image')==prev
 assert ns[down]['widgets_values']==['nearest-exact',16,16,'disabled']
 assert src(ns[cover],'destination')==prev and src(ns[cover],'mask')['id']==18
 hi=src(ns[cover],'source');lo=src(hi,'destination')
 assert hi['type']==lo['type']=='ImageCompositeMasked'
 assert [color(src(lo,'destination')),color(src(lo,'source')),color(src(hi,'source'))]==[0x4D6945,0x463451,0xD6C74A]
 assert src(ns[band],'destination')==ns[cover] and src(ns[band],'mask')['id']==22 and color(src(ns[band],'source'))==0x463451
 assert src(ns[clasp],'destination')==ns[band] and src(ns[clasp],'source')['id']==2 and src(ns[clasp],'mask')['id']==25
 prev=ns[clasp]
 if level<3:assert src(src(ns[save],'images'),'image')==prev
 else:assert src(ns[1172],'destination')==prev and src(src(ns[save],'images'),'image')['id']==1172
assert ns[1160]['widgets_values']==['nearest-exact',16,16,'disabled']
ref=np.array(Image.open(p/'reference_livre.png').convert('RGBA'));A=ref[:,:,3]>0
m={}
for key in ('couverture_complete','bandeau_complet','boucle'):
 grey=np.array(Image.open(p/f'masque_{key}.png').convert('L'));alpha=np.array(Image.open(p/f'masque_{key}_maskeditor.png').convert('RGBA'))[:,:,3]
 assert set(np.unique(grey))<={0,255} and np.array_equal(grey,255-alpha);m[key]=grey>0
 for y in range(0,64,4):
  for x in range(0,64,4):assert len(np.unique(grey[y:y+4,x:x+4]))==1
pages=np.array(Image.open('deliverables/livres_sdxl_miasma/masque_pages_protegees.png').convert('L'))>0
assert np.all(~m['couverture_complete']|A) and not np.any(m['couverture_complete']&pages)
assert np.all(~m['boucle']|m['bandeau_complet']) and np.all(~m['boucle']|m['couverture_complete'])
assert np.any(m['couverture_complete']&m['bandeau_complet'])
# Simulate worst/random model outputs on the intended 4x4 grid. Guarantee applies
# only to supplied reference and mask pixels, not semantics of the masks or model.
rng=np.random.default_rng(7);prev=ref[:,:,:3].copy();base=np.array([0x4d,0x69,0x45],np.uint8);dark=np.array([0x46,0x34,0x51],np.uint8);yellow=np.array([0xd6,0xc7,0x4a],np.uint8)
for _ in range(3):
 g=np.repeat(np.repeat(rng.random((16,16)),4,0),4,1);material=np.broadcast_to(base,(64,64,3)).copy();material[g<=0.32]=dark;material[g>0.67]=yellow
 prev=np.where(m['couverture_complete'][...,None],material,prev)
 prev=np.where(m['bandeau_complet'][...,None],dark,prev)
 prev=np.where(m['boucle'][...,None],ref[:,:,:3],prev)
 vis=m['couverture_complete']&~m['bandeau_complet']&~pages
 assert set(map(tuple,prev[vis]))<=set(map(tuple,(base,dark,yellow)))
 assert np.all(prev[m['bandeau_complet']&~m['boucle']]==dark)
 assert np.array_equal(prev[m['boucle']],ref[:,:,:3][m['boucle']])
 assert np.array_equal(prev[pages],ref[:,:,:3][pages])
 for y in range(0,64,4):
  for x in range(0,64,4):assert len(np.unique(prev[y:y+4,x:x+4].reshape(-1,3),axis=0))==1
print('OK: original settings, graph ordering, 3 progressive levels, 4 passes, overlaps, RGB palette, grid, strap and clasp; simulated.')
print('NOT TESTED: loaded Comfy/Cloud assets, ComfyUI/GPU execution or visual effect quality.')
