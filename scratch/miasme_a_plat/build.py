#!/usr/bin/env python3
"""Build a low-cost flat-surface pilot from the user's existing SDXL settings."""
import json,copy,collections,uuid,hashlib
from pathlib import Path
src=Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json');orig=json.loads(src.read_text());on={x['id']:x for x in orig['nodes']};nodes={};links=[];nextid=1

def add(old,title,pos):
 global nextid
 x=copy.deepcopy(on[old]);x['id']=nextid;nextid+=1;x['title']=title;x['pos']=list(pos);x['order']=len(nodes)
 for v in x.get('inputs',[]):v['link']=None
 for v in x.get('outputs',[]):v['links']=[]
 nodes[x['id']]=x;return x['id']

def wire(a,b,inp,ss=0):
 d=next(i for i,v in enumerate(nodes[b].get('inputs',[])) if v['name']==inp);assert nodes[b]['inputs'][d]['link'] is None
 typ=nodes[a]['outputs'][ss]['type'];assert nodes[b]['inputs'][d]['type']==typ
 j=len(links)+1;links.append([j,a,ss,b,d,typ]);nodes[a]['outputs'][ss]['links'].append(j);nodes[b]['inputs'][d]['link']=j

def widgets(i,values,named):nodes[i]['widgets_values']=values;nodes[i]['widgets_values_named']=named

note=add(1,'À LIRE — pilote à plat uniquement',(-750,-300))
text=('PILOTE À PLAT : un seul sampler SDXL, aucun Canny ni LoRA. Génère une texture vue de face sur fond vert. '
'Ce fichier ne projette pas la couverture et ne produit pas de sprite final. '
'Vérifier le modèle sélectionné et le coût Cloud avant lancement. Aucun rendu GPU vérifié.')
widgets(note,[text],{'text':text})
model=add(42,'SDXL existant — sélection du fichier 666',(0,0))
pos=add(1057,'Consigne : texture à plat, motif détaillé',(650,0))
prompt=('Orthographic flat top-down view of a single patch of plain olive green leather, square and filling the entire image edge to edge. '
'On the leather there is ONE recognizable organic diseased wart: several connected swollen irregular yellow-green lobes with distinct curved silhouettes, '
'dark green recessed cracks around and between lobes, small light yellow highlights, and clear depth. '
'Handcrafted detailed pixel art texture for a game item: deliberate connected clusters, clean stair-step contours and small 1-pixel accents on a 64 by 64 pixel canvas. '
'Make the lesion compact and recognizable with a coherent outline, not scattered dots, not random noise, not a letter or icon. '
'Keep most of the background a single solid olive green. Limited palette, crisp edges, no gradients, no dithering. '
'No book, no pages, no frame, no buckle, no strap, no perspective, no isometric view, no writing.')
widgets(pos,[prompt],{'text':prompt});wire(model,pos,'clip',1)
neg=add(44,'Négatif existant',(650,430));wire(model,neg,'clip',1)
base=add(1176,'Départ uniforme 512 × 512 #4D6945',(0,500));widgets(base,[512,512,1,0x4D6945],{'width':512,'height':512,'batch_size':1,'color':0x4D6945})
enc=add(1060,'Encodage du fond à plat',(650,700));wire(base,enc,'pixels');wire(model,enc,'vae',2)
sampler=add(1062,'UN SEUL SAMPLER — texture à plat',(1300,100));widgets(sampler,[6001,'fixed',24,7,'euler','normal',0.85],{'seed':6001,'control_after_generate':'fixed','steps':24,'cfg':7,'sampler_name':'euler','scheduler':'normal','denoise':.85})
wire(model,sampler,'model');wire(pos,sampler,'positive');wire(neg,sampler,'negative');wire(enc,sampler,'latent_image')
dec=add(1063,'Décodage IA 512',(1950,100));wire(sampler,dec,'samples');wire(model,dec,'vae',2)
scale=add(1064,'512 → 64 nearest-exact : avant palette',(2600,300));wire(dec,scale,'image')
quant=add(3421,'16 couleurs maximum, sans trame',(3250,500));widgets(quant,[16,'none'],{'colors':16,'dither':'none'});wire(scale,quant,'image')
for old,title,path,sid,posxy in [(3297,'DIAGNOSTIC — brut à plat 512','miasme_a_plat/01_brut_512',dec,(2600,-100)),(3298,'DIAGNOSTIC — à plat 64 avant palette','miasme_a_plat/02_64_avant_palette',scale,(3250,250)),(3428,'DIAGNOSTIC — à plat 64 palette 16','miasme_a_plat/03_64_palette16',quant,(3900,500))]:
 i=add(old,title,posxy);widgets(i,[path],{'filename_prefix':path});wire(sid,i,'images')
assert len(nodes)==13 and len(links)==15
adj=collections.defaultdict(list);deg={i:0 for i in nodes}
for j,s,ss,d,ds,t in links:
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'];adj[s].append(d);deg[d]+=1
q=collections.deque(i for i in nodes if not deg[i]);o=[]
while q:
 i=q.popleft();o.append(i)
 for d in adj[i]:
  deg[d]-=1
  if deg[d]==0:q.append(d)
assert len(o)==len(nodes)
for k,i in enumerate(o):nodes[i]['order']=k
w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'miasme-pilot-flat-2026-11-28')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':[nodes[i] for i in o],'links':links,'groups':[],'config':{},'extra':{'ds':{'scale':0.65,'offset':[800,400]}},'version':0.4}
out=Path('deliverables/miasme_a_plat/pilote_miasme_a_plat.json');out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('PASS',len(nodes),'nodes',len(links),'links, 1 sampler / 3 outputs; src SHA256',hashlib.sha256(src.read_bytes()).hexdigest())
