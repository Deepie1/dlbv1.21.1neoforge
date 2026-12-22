#!/usr/bin/env python3
import json,copy,collections,uuid,hashlib
from pathlib import Path
p=Path('deliverables/miasme_masques_correspondants/deep_lucky_block_livres_enchantes.json');w=json.loads(p.read_text());n={v['id']:v for v in w['nodes']};links={x[0]:x for x in w['links']}
assert n[1062]['widgets_values']==[6001,'fixed',24,7,'euler','normal',.65]
# One deliberately exploratory alternative, not an empirically established optimum.
prompt=('Pixel art inventory sprite of one closed enchanted book viewed from above in isometric perspective. '
'The olive green leather cover is infected. On the exposed upper cover there is one prominent swollen yellow-green wart, '
'raised above the leather, made of several connected irregular lobes. Dark green recessed fissures border the wart; '
'pale yellow highlights and medium green shadows make its raised shape easy to read. '
'The growth covers a noticeable portion of the cover, not tiny dots or random speckles. '
'Sharp stepped pixel clusters, solid colors, high contrast, detailed handcrafted Minecraft-style item sprite. '
'Keep the book shape, pages, strap and gold clasp recognizable.')
n[1057]['widgets_values']=[prompt];n[1057]['widgets_values_named']['text']=prompt
n[1058]['widgets_values']=[.35,0,.75];n[1058]['widgets_values_named'].update(strength=.35,start_percent=0,end_percent=.75)
n[1062]['widgets_values'][-1]=.8;n[1062]['widgets_values_named']['denoise']=.8
n[1]['title']='À LIRE — TEST MIASME I — 1 SEUL SAMPLER'
n[1]['widgets_values']=['TEST NIVEAU I UNIQUEMENT : 1 sampler SDXL, 24 étapes, 6 images enregistrées issues de la même génération. Deux sorties finales comparent la palette 3 couleurs d’origine et une quantification automatique 16 couleurs, sans deuxième génération. II et III ne sont pas inclus. Vérifier les images et modèles sélectionnés et le coût Cloud avant exécution. Expérimental : aucun rendu Comfy/GPU vérifié.']
n[1]['widgets_values_named']['text']=n[1]['widgets_values'][0]
n[1062]['title']='TEST I — 1 sampler — denoise 0.80'
n[1058]['title']='TEST I — Canny moins contraignant 0.35 / fin 0.75'
# Two post-process branches share the same decoded sample: strict 3-color palette
# from the source, and 16-color no-dither quantization of the whole 64 image.
next_id=max(max(n),w['last_node_id'])+1
next_link=max(max(links),w['last_link_id'])+1

def clone(src,title,pos):
 global next_id
 old=n[src];x=copy.deepcopy(old);i=next_id;next_id+=1;x['id']=i;x['title']=title;x['pos']=pos
 for v in x.get('inputs',[]):v['link']=None
 for v in x.get('outputs',[]):v['links']=[]
 n[i]=x;return i

def connect(src,slot,dst,dslot):
 global next_link
 typ=n[src]['outputs'][slot]['type'];assert n[dst]['inputs'][dslot]['type']==typ
 j=next_link;next_link+=1;links[j]=[j,src,slot,dst,dslot,typ];n[src]['outputs'][slot].setdefault('links',[]).append(j);assert n[dst]['inputs'][dslot]['link'] is None;n[dst]['inputs'][dslot]['link']=j

q=clone(1161,'TEST I — quantification 16 couleurs sans trame (image entière)',[0,2300]);n[q]['widgets_values']=[16,'none'];n[q]['widgets_values_named']={'colors':16,'dither':'none'};connect(1064,0,q,0)
remap={}
for step,old in enumerate([1066,1076,1086,3194,1088,1089]):
 i=clone(old,'TEST I — variante 16 couleurs — '+str(n[old].get('title','')),[850*step,2600]);remap[old]=i
 for dslot,inp in enumerate(n[old].get('inputs',[])):
  if inp.get('link') is None:continue
  _,src,ss,_,_,_=links[inp['link']]
  if old==1066 and inp['name']=='source':src,ss=q,0
  else:src=remap.get(src,src)
  connect(src,ss,i,dslot)
n[remap[1089]]['widgets_values']=['miasme_test_I/final_16_couleurs'];n[remap[1089]]['widgets_values_named']['filename_prefix']='miasme_test_I/final_16_couleurs'
n[1089]['widgets_values']=['miasme_test_I/final_palette_3_couleurs'];n[1089]['widgets_values_named']['filename_prefix']='miasme_test_I/final_palette_3_couleurs'
for i,name in [(3297,'miasme_test_I/01_brut_512'),(3298,'miasme_test_I/02_avant_palette_64'),(3299,'miasme_test_I/03_palette_3_avant_collage')]:n[i]['widgets_values']=[name];n[i]['widgets_values_named']['filename_prefix']=name
s=clone(3299,'TEST I — diagnostic palette 16 couleurs avant collage',[1000,2300]);connect(q,0,s,0);n[s]['widgets_values']=['miasme_test_I/04_palette_16_avant_collage'];n[s]['widgets_values_named']['filename_prefix']='miasme_test_I/04_palette_16_avant_collage'
# Retain only the ancestors of the six images, plus the user's nine original
# asset selectors (including the unused one) and model selection.
roots=[1089,3297,3298,3299,remap[1089],s];keep={1,2,3,4,5,6,7,8,42,43,1413,2367};todo=roots[:]
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for inp in n[i].get('inputs',[]):
  if inp.get('link') is not None:todo.append(links[inp['link']][1])
n={i:x for i,x in n.items() if i in keep};links={j:x for j,x in links.items() if x[1] in keep and x[3] in keep}
for x in n.values():
 for o in x.get('outputs',[]):o['links']=[j for j in (o.get('links') or []) if j in links]
 for inp in x.get('inputs',[]):assert inp.get('link') is None or inp['link'] in links
adj=collections.defaultdict(list);deg={i:0 for i in n}
for j,src,ss,dst,ds,t in links.values():
 assert n[src]['outputs'][ss]['type']==t==n[dst]['inputs'][ds]['type'] and j in n[src]['outputs'][ss]['links'] and n[dst]['inputs'][ds]['link']==j
 adj[src].append(dst);deg[dst]+=1
queue=collections.deque(i for i in n if not deg[i]);order=[]
while queue:
 i=queue.popleft();order.append(i)
 for d in adj[i]:
  deg[d]-=1
  if deg[d]==0:queue.append(d)
assert len(order)==len(n)
for k,i in enumerate(order):n[i]['order']=k
w['nodes']=[n[i] for i in order];w['links']=list(links.values());w['last_node_id']=next_id-1;w['last_link_id']=next_link-1;w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'deep-lucky-book-miasme-test-i-2026-11-28'))
c=collections.Counter(v['type'] for v in n.values());assert (c['KSampler'],c['SaveImage'],c['LoadImage'])==(1,6,9)
out=Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json');out.write_text(json.dumps(w,indent=2,ensure_ascii=False)+'\n')
print('PASS',len(n),'nodes',len(links),'links',c['KSampler'],'sampler',c['SaveImage'],'saves. Source',hashlib.sha256(p.read_bytes()).hexdigest())
