#!/usr/bin/env python3
"""First-level pilot based on real flattened cover, no Cloud execution."""
import json,copy,collections,uuid,hashlib
from pathlib import Path
p=Path('scratch/miasme_masques_correspondants/source_666.json');orig=json.loads(p.read_text());on={x['id']:x for x in orig['nodes']};nodes={};links=[];nid=1

def add(old,title,pos):
 global nid
 x=copy.deepcopy(on[old]);x['id']=nid;nid+=1;x['title']=title;x['pos']=list(pos);x['order']=len(nodes)
 for a in x.get('inputs',[]):a['link']=None
 for a in x.get('outputs',[]):a['links']=[]
 nodes[x['id']]=x;return x['id']

def wire(s,d,name,slot=0):
 ds=next(i for i,a in enumerate(nodes[d]['inputs']) if a['name']==name);assert nodes[d]['inputs'][ds]['link'] is None
 typ=nodes[s]['outputs'][slot]['type'];assert typ==nodes[d]['inputs'][ds]['type'];j=len(links)+1;links.append([j,s,slot,d,ds,typ]);nodes[s]['outputs'][slot]['links'].append(j);nodes[d]['inputs'][ds]['link']=j

def widgets(i,values,named):nodes[i]['widgets_values']=values;nodes[i]['widgets_values_named']=named
note=add(1,'À LIRE — modèle et référence à vérifier',(-650,-500))
txt=('NE PAS LANCER AVANT VÉRIFICATION DES MODÈLES. Ce pilote I utilise les deux fichiers connus de ton JSON 666 : SDXL base et ControlNet Canny. Ils ne démontrent pas l’utilisation de modèles spécialisés pixel art. Référence aplatie issue de la vraie image ; zones cachées estimées. Charger la référence fournie, lire la notice. Un seul sampler. Pas de projection, ni de niveaux II–III. Aucun rendu testé.')
widgets(note,[txt],{'text':txt})
model=add(42,'MODÈLE du JSON 666 — SDXL base',(0,0));ctrl=add(43,'CONTROLNET du JSON 666 — Canny',(0,300))
ref=add(2,'CHARGER la couverture aplatie fournie',(0,650));widgets(ref,['couverture_aplatie_approximation_complete.png','image'],{'image':'couverture_aplatie_approximation_complete.png','upload':'image'})
scale=add(40,'Référence réelle 64 → 512 nearest',(650,650));wire(ref,scale,'image')
canny=add(41,'Contours de la référence APLATIE',(1300,650));wire(scale,canny,'image')
pos=add(1057,'Miasme I — altération subtile à plat',(650,0))
prompt=('Flat top-down view of this very same pixel art leather book cover, no book edges or perspective. '
'Preserve the recognizable original chunky 4 by 4 pixel leather structure and its coherent large clusters. '
'For the first enchantment level, subtly tint the existing brown leather toward muted olive green, '
'and add a single small but recognizable raised diseased yellow-green wart with a few connected irregular lobes, '
'a dark green crevice and a few carefully placed 1 by 1 pixel highlights. '
'One coherent hand-crafted high-detail pixel-art sprite integrated into the cover, crisp edges, readable silhouette, '
'not isolated dots, not scattered speckles, not random noise, not a letter or abstract symbol. '
'Most of the cover remains clean leather. Keep the square canvas filled edge to edge, no text, no pages, no buckle, no stripe.')
widgets(pos,[prompt],{'text':prompt});wire(model,pos,'clip',1)
neg=add(44,'NÉGATIF du JSON 666',(650,430));wire(model,neg,'clip',1)
apply=add(1058,'Canny de la référence à plat — test non optimisé',(1950,150));widgets(apply,[.35,0,.5],{'strength':.35,'start_percent':0,'end_percent':.5});wire(pos,apply,'positive');wire(neg,apply,'negative');wire(ctrl,apply,'control_net');wire(canny,apply,'image');wire(model,apply,'vae',2)
enc=add(1060,'Encoder la véritable référence aplatie',(1300,900));wire(scale,enc,'pixels');wire(model,enc,'vae',2)
samp=add(1062,'UN SAMPLER — Miasme I',(2600,150));widgets(samp,[6001,'fixed',24,7,'euler','normal',.65],{'seed':6001,'control_after_generate':'fixed','steps':24,'cfg':7,'sampler_name':'euler','scheduler':'normal','denoise':.65});wire(model,samp,'model');wire(apply,samp,'positive');wire(apply,samp,'negative',1);wire(enc,samp,'latent_image')
dec=add(1063,'Décoder IA 512',(3250,150));wire(samp,dec,'samples');wire(model,dec,'vae',2)
small=add(1064,'Réduction 64 × 64 — sans palette imposée',(3900,400));wire(dec,small,'image')
for old,title,path,src,posxy in [(3297,'Diagnostic brut IA 512','miasme_reference_aplatie/01_brut_512',dec,(3900,0)),(3298,'Diagnostic 64 avant palette','miasme_reference_aplatie/02_64_sans_palette',small,(4550,400))]:
 i=add(old,title,posxy);widgets(i,[path],{'filename_prefix':path});wire(src,i,'images')
adj=collections.defaultdict(list);deg={i:0 for i in nodes}
for j,s,ss,d,ds,t in links:
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'];adj[s].append(d);deg[d]+=1
q=collections.deque(i for i in nodes if not deg[i]);order=[]
while q:
 i=q.popleft();order.append(i)
 for d in adj[i]:
  deg[d]-=1
  if not deg[d]:q.append(d)
assert len(order)==len(nodes)
for k,i in enumerate(order):nodes[i]['order']=k
w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'real-cover-flat-pilot-v1-2026-11-28')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':[nodes[i] for i in order],'links':links,'groups':[],'config':{},'extra':{'ds':{'scale':.65,'offset':[800,400]}},'version':.4}
out=Path('deliverables/couverture_reference_aplatie/pilote_reference_aplatie_NIVEAU_I.json');out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('PASS',len(nodes),'nodes,',len(links),'links; 1 sampler; SDXL+Canny from 666; no GPU; source sha256',hashlib.sha256(p.read_bytes()).hexdigest())
