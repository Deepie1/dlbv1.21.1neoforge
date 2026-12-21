from pathlib import Path
from collections import Counter
import json,re,numpy as np
from PIL import Image
p=Path('deliverables/livres_sdxl_miasma');w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};c=Counter(n['type'] for n in ns.values())
assert len(ns)==len(w['nodes']) and len(ls)==len(w['links']);assert c['KSampler']==10 and c['SaveImage']==3 and c['LoadImage']==7 and c['Canny']==1
for lid,s,si,d,di,t in w['links']:
 assert ns[s]['outputs'][si]['type']==t==ns[d]['inputs'][di]['type']
 assert lid in ns[s]['outputs'][si]['links'] and ns[d]['inputs'][di]['link']==lid
 assert ns[s]['order']<ns[d]['order']
assert Counter(re.search(r'niveau (\d+)',n['title']).group(1) for n in ns.values() if n['type']=='KSampler')=={'1':3,'2':3,'3':4}
for n in ns.values():
 if n['type']=='KSampler':
  assert 'miasma_shroud' in n['title'] and n['widgets_values'][-1]==0.6
  if 'effets_exterieurs' in n['title']:assert 'niveau 3' in n['title']
 if n['type']=='ControlNetApplyAdvanced':assert n['widgets_values']==[0.85,0.0,1.0]
 if n['type']=='CLIPTextEncode' and '— couverture — consigne' in n['title']:assert '#D6C74A' in n['widgets_values'][0] and 'yellow warts' in n['widgets_values'][0]
def src(n,port):
 i=next(x for x in n['inputs'] if x['name']==port);return ns[ls[i['link']][1]]
bytitle={n.get('title'):n for n in ns.values()}
prev=next(n for n in ns.values() if n['type']=='LoadImage' and 'reference_livre' in n['title'])
for lev in range(1,4):
 for part in ['couverture','bandeau','boucle']+(['effets_exterieurs'] if lev==3 else []):
  composite=bytitle[f'006 miasma_shroud niveau {lev} — {part} — collage strict']
  assert src(composite,'destination')==prev
  assert src(composite,'source')['type']=='ImageQuantize'
  prev=composite
 save=bytitle[f'006 miasma_shroud niveau {lev} — SORTIE PNG'];rgba=src(save,'images');assert rgba['type']=='JoinImageWithAlpha' and src(rgba,'image')==prev
ref=np.array(Image.open(p/'reference_livre.png').convert('RGBA')); book=ref[:,:,3]>0
M={}
for name in ('couverture','bandeau','boucle','pages_protegees','contour_protege','effets_exterieurs'):
 mask=np.array(Image.open(p/f'masque_{name}.png').convert('L'));alpha=np.array(Image.open(p/f'masque_{name}_maskeditor.png').convert('RGBA'))[:,:,3]
 assert set(np.unique(mask))<={0,255} and np.array_equal(mask,255-alpha);M[name]=mask>0
protect=M['pages_protegees']|M['contour_protege']
valid=[M['couverture']&book&~protect&~M['bandeau']&~M['boucle'],M['bandeau']&book&~protect&~M['boucle'],M['boucle']&book&~protect,M['effets_exterieurs']&~book]
assert all(m.any() for m in valid) and all(not np.any(m&protect) for m in valid)
assert all(not np.any(valid[i]&valid[j]) for i in range(4) for j in range(i+1,4))
print('OK : 3 niveaux enchaînés, 10 passes, masques et protections simulés. Pas de test Comfy ou GPU.')
