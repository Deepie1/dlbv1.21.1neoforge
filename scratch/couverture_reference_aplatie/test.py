import json
from pathlib import Path
from PIL import Image
import numpy as np
folder=Path('deliverables/couverture_reference_aplatie');w=json.loads((folder/'pilote_reference_aplatie_NIVEAU_I.json').read_text());n={x['id']:x for x in w['nodes']};l={v[0]:v for v in w['links']};src=json.loads(Path('scratch/miasme_masques_correspondants/source_666.json').read_text());s={x['id']:x for x in src['nodes']}
def origin(i,name):return l[next(v['link'] for v in n[i]['inputs'] if v['name']==name)][1]
for j,a,sl,b,dl,t in l.values():
 assert n[a]['outputs'][sl]['type']==t==n[b]['inputs'][dl]['type'] and n[a]['order']<n[b]['order'] and j in n[a]['outputs'][sl]['links'] and n[b]['inputs'][dl]['link']==j
assert n[2]['widgets_values']==s[42]['widgets_values'] and n[3]['widgets_values']==s[43]['widgets_values'] and n[8]['widgets_values']==s[44]['widgets_values']
assert sum(x['type']=='KSampler' for x in n.values())==1 and sum(x['type']=='SaveImage' for x in n.values())==2
assert n[4]['widgets_values'][0]=='couverture_aplatie_approximation_complete.png'
assert origin(5,'image')==4 and origin(6,'image')==5 and origin(10,'pixels')==5
assert [origin(9,x) for x in ('positive','negative','control_net','image','vae')]==[7,8,3,6,2]
assert [origin(11,x) for x in ('model','positive','negative','latent_image')]==[2,9,9,10]
assert origin(12,'samples')==11 and origin(13,'image')==12 and origin(14,'images')==12 and origin(15,'images')==13
flat=np.array(Image.open(folder/'couverture_aplatie_approximation_complete.png').convert('RGB'));visible=np.array(Image.open(folder/'couverture_aplatie_zones_visibles.png').convert('RGBA'));mask=np.array(Image.open(folder/'masque_zones_reellement_visibles.png').convert('L'))
assert flat.shape==(64,64,3) and visible.shape==(64,64,4) and np.array_equal(visible[:,:,3],mask)
assert all((flat[y:y+4,x:x+4]==flat[y,x]).all() and (mask[y:y+4,x:x+4]==mask[y,x]).all() for y in range(0,64,4) for x in range(0,64,4))
assert (mask==255).sum()==195*16 and (mask==0).sum()==61*16
assert np.array_equal(flat[mask>0],visible[mask>0,:3])
reference=np.array(Image.open('deliverables/livres_miasma_progression/reference_livre.png').convert('RGBA'))
assert set(map(tuple,flat.reshape(-1,3)))<=set(map(tuple,reference[:,:,:3].reshape(-1,3)))
print('PASS graph and selections; flat reference colors sampled from original and 4×4 blocks; 195 observed, 61 inferred; no Comfy/GPU execution.')
