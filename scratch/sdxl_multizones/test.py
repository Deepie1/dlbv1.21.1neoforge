"""Validation statique et simulations des masques uniquement, sans ComfyUI."""
from pathlib import Path
from collections import Counter
import json, numpy as np
from PIL import Image
p=Path('deliverables/livres_sdxl_multizones')
w=json.loads((p/'deep_lucky_block_livres_enchantes.json').read_text()); ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}; c=Counter(n['type'] for n in ns.values())
assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
for lid,s,si,d,di,t in w['links']:
 assert ns[s]['outputs'][si]['type']==t==ns[d]['inputs'][di]['type']
 assert lid in ns[s]['outputs'][si]['links'] and ns[d]['inputs'][di]['link']==lid
 assert ns[s]['order']<ns[d]['order'],(s,d)
assert c['KSampler']==852 and c['SaveImage']==264 and c['ImageCompositeMasked']==852 and c['Canny']==1
assert c['JoinImageWithAlpha']==264 and c['SetLatentNoiseMask']==852 and c['ImageQuantize']==852 and c['ControlNetApplyAdvanced']==852
assert all(n['widgets_values'][-1]==0.6 for n in ns.values() if n['type']=='KSampler')
assert all(n['widgets_values']==[0.85,0.0,1.0] for n in ns.values() if n['type']=='ControlNetApplyAdvanced')
ref=np.array(Image.open(p/'reference_livre.png').convert('RGBA')); book=ref[:,:,3]>0
M={}
for key in ('couverture','bandeau','boucle','pages_protegees','contour_protege','effets_exterieurs'):
 m=np.array(Image.open(p/f'masque_{key}.png').convert('L'));a=np.array(Image.open(p/f'masque_{key}_maskeditor.png').convert('RGBA'))[:,:,3]
 assert set(np.unique(m))<=set((0,255)) and np.array_equal(m,255-a); M[key]=m>0
protect=M['pages_protegees']|M['contour_protege']
valid=[M['couverture']&book&~protect&~M['bandeau']&~M['boucle'],M['bandeau']&book&~protect&~M['boucle'],M['boucle']&book&~protect, M['effets_exterieurs']&~book]
assert all(x.any() for x in valid)
assert all(not np.any(x&protect) for x in valid) and not np.any(valid[3]&book)
assert all(not np.any(valid[a]&valid[b]) for a in range(4) for b in range(a+1,4))
rng=np.random.default_rng(2026); out=ref[:,:,:3].copy();visible=book.copy()
for i,m in enumerate(valid):
 generated=rng.integers(0,256,(64,64,3),dtype=np.uint8)
 selection=m if i<3 else m & np.any(generated>89,axis=2)
 out=np.where(selection[:,:,None],generated,out);visible|=selection
assert np.array_equal(out[protect],ref[:,:,:3][protect])
assert np.array_equal(out[~np.logical_or.reduce(valid)],ref[:,:,:3][~np.logical_or.reduce(valid)])
assert np.all(visible[book]) and np.all(~visible[(~book)&(~valid[3])])
print('OK : 264 sorties, 852 passes, graphe ordonné ; protections, alpha effets et composition simulés.')
print('NON TESTÉ : ComfyUI, chargement, exécution, GPU, modèles, prix et qualité visuelle.')
