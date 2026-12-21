#!/usr/bin/env python3
"""Collapse repeated material passes to a reusable native ComfyUI subgraph.
Keeps all 50 branches and all 264 levels. No Comfy execution performed.
"""
from pathlib import Path
from collections import defaultdict, deque
import json,copy,uuid,shutil,zipfile
S=Path('deliverables/livres_sdxl_multizones');R=Path('deliverables/livres_sdxl_compact');R.mkdir(parents=True,exist_ok=True)
for f in S.glob('*.png'):shutil.copy2(f,R/f.name)
w=json.loads((S/'deep_lucky_block_livres_enchantes.json').read_text());ns={n['id']:n for n in w['nodes']};links=w['links']
suffixes=[' — consigne',' — Canny',' — image précédente 512',' — encode',' — masque latent',' — génération',' — décoder',' — 64 nearest',' — 32 couleurs sans trame',' — collage strict']
bytitle={n['title']:n for n in w['nodes'] if 'title' in n}
groups=[]
for n in w['nodes']:
 t=n.get('title','')
 if t.endswith(' — génération') and ' — effets_exterieurs — génération' not in t:
  prefix=t[:-len(' — génération')]
  parts=[bytitle[prefix+s] for s in suffixes]
  groups.append(parts)
assert len(groups)==792
member={n['id']:(i,j) for i,g in enumerate(groups) for j,n in enumerate(g)}
assert len(member)==7920
incoming=defaultdict(list); outgoing=defaultdict(list); internal=defaultdict(list)
for l in links:
 lid,s,ss,d,ds,typ=l; sm=member.get(s); dm=member.get(d)
 if sm and dm and sm[0]==dm[0]:internal[sm[0]].append(l)
 elif dm:incoming[dm[0]].append(l)
 elif sm:outgoing[sm[0]].append(l)
# Canonicalize each input by the internal destination slots receiving one shared external value.
def input_patterns(i):
 sources=defaultdict(list)
 for _,s,ss,d,ds,t in incoming[i]:sources[(s,ss,t)].append((member[d][1],ds))
 patterns={tuple(sorted(ds)):(src,slot,t) for (src,slot,t),ds in sources.items()}
 assert len(patterns)==len(sources)
 return patterns
patterns=input_patterns(0);patterns_order=sorted(patterns)
for i in range(len(groups)):
 p=input_patterns(i);assert set(p)==set(patterns_order)
 assert all(p[x][2]==patterns[x][2] for x in p)
 assert all(member[l[1]][1]==9 and l[2]==0 for l in outgoing[i])
 assert len(internal[i])==len(internal[0])
# Local definition: internal nodes are copied from one pass; inputs and outputs are virtual -10/-20.
BASE_NODE=20000; BASE_LINK=30000
local={n['id']:j+1+BASE_NODE for j,n in enumerate(groups[0])};defs=[]
for n in groups[0]:
 a=copy.deepcopy(n);a['id']=local[n['id']];a['pos']=[a['pos'][0]-groups[0][0]['pos'][0],a['pos'][1]-groups[0][0]['pos'][1]]
 for v in a['inputs']:v['link']=None
 for v in a['outputs']:v['links']=[]
 a['title']=a['type'];defs.append(a)
dl=[]
def dlink(s,ss,d,ds,t):
 lid=BASE_LINK+len(dl)+1;dl.append({'id':lid,'origin_id':s,'origin_slot':ss,'target_id':d,'target_slot':ds,'type':t})
 if s>0:defs[s-BASE_NODE-1]['outputs'][ss]['links'].append(lid)
 if d>0:
  assert defs[d-BASE_NODE-1]['inputs'][ds]['link'] is None
  defs[d-BASE_NODE-1]['inputs'][ds]['link']=lid
 return lid
for _,s,ss,d,ds,t in internal[0]:dlink(local[s],ss,local[d],ds,t)
inputs=[]
for k,pattern in enumerate(patterns_order):
 typ=patterns[pattern][2];ids=[]
 for j,slot in pattern:ids.append(dlink(-10,k,j+1+BASE_NODE,slot,typ))
 # Stable names make the slots understandable without relying on the sample node IDs.
 labels={((0,0),):'CLIP',((1,0),):'positive',((1,1),):'negative',((1,2),):'controlnet',((1,3),):'canny',((2,0),(9,0)):'image précédente',((4,1),):'masque latent',((5,0),):'modèle',((9,2),):'masque collage'}
 name=labels.get(pattern,'VAE' if typ=='VAE' else f'entrée {k+1} {typ}')
 inputs.append({'id':str(uuid.uuid4()),'name':name,'type':typ,'linkIds':ids,'pos':[-350,50+k*30]})
outid=dlink(BASE_NODE+10,0,-20,0,'IMAGE')
sgid=str(uuid.uuid4());definition={'id':sgid,'version':1,'state':{'lastGroupId':0,'lastNodeId':BASE_NODE+10,'lastLinkId':BASE_LINK+len(dl),'lastRerouteId':0},'revision':0,'config':{},'name':'Retouche SDXL masquée — une matière','inputNode':{'id':-10,'bounding':[-550,0,200,50+len(inputs)*30]},'outputNode':{'id':-20,'bounding':[3000,0,150,60]},'inputs':inputs,'outputs':[{'id':str(uuid.uuid4()),'name':'IMAGE','type':'IMAGE','linkIds':[outid],'pos':[3000,30]}],'widgets':[],'nodes':defs,'links':dl,'groups':[],'extra':{}}
# Rebuild outer graph and wiring, preserving all remaining and all material prompts and seeds.
outer=[copy.deepcopy(n) for n in w['nodes'] if n['id'] not in member]
for n in outer:
 for p in n.get('inputs',[]):p['link']=None
 for p in n.get('outputs',[]):p['links']=[]
nextid=max(ns);newgroups=[]
for i,g in enumerate(groups):
 nextid+=1
 a={'id':nextid,'type':sgid,'pos':g[0]['pos'],'size':[430,450],'flags':{},'order':0,'mode':0,'inputs':[{'name':x['name'],'type':x['type'],'link':None} for x in inputs],'outputs':[{'name':'IMAGE','type':'IMAGE','links':[]}], 'title':g[0]['title'].removesuffix(' — consigne')+' — RETOUCHE MATIÈRE', 'properties':{'proxyWidgets':[[str(BASE_NODE+1),'text'],[str(BASE_NODE+6),'seed'],[str(BASE_NODE+6),'control_after_generate']]},'widgets_values':[g[0]['widgets_values'][0],g[5]['widgets_values'][0],g[5]['widgets_values'][1]]}
 outer.append(a);newgroups.append(a)
byid={n['id']:n for n in outer}; ol=[]; seen=set(); pattern_index={p:i for i,p in enumerate(patterns_order)}
for l in links:
 _,s,ss,d,ds,t=l;sm=member.get(s);dm=member.get(d)
 if sm and dm and sm[0]==dm[0]:continue
 if sm:s=newgroups[sm[0]]['id'];ss=0
 if dm:
  gi=dm[0];src=(l[1],l[2],t);p=input_patterns(gi);pattern=next(k for k,v in p.items() if v==src);d=newgroups[gi]['id'];ds=pattern_index[pattern]
 key=(s,ss,d,ds,t)
 if key in seen:continue
 seen.add(key);lid=len(ol)+1
 assert byid[d]['inputs'][ds]['link'] is None,(key,byid[d]['inputs'][ds])
 byid[d]['inputs'][ds]['link']=lid;byid[s]['outputs'][ss]['links'].append(lid);ol.append([lid,s,ss,d,ds,t])
indeg={i:0 for i in byid};adj=defaultdict(list)
for _,s,_,d,_,_ in ol:indeg[d]+=1;adj[s].append(d)
q=deque(i for i in byid if indeg[i]==0);order=[]
while q:
 i=q.popleft();order.append(i)
 for j in adj[i]:
  indeg[j]-=1
  if indeg[j]==0:q.append(j)
assert len(order)==len(byid)
for i,n in enumerate(order):byid[n]['order']=i
w['nodes']=outer;w['links']=ol;w['last_node_id']=nextid;w['last_link_id']=len(ol);w['id']=str(uuid.uuid4());w['definitions']={'subgraphs':[definition]}
# Correct the old note: the cost is unchanged by compacting the display.
for n in outer:
 if n['type']=='Note' and 'PAS DE LANCEMENT' in n.get('title',''):
  n['widgets_values']=['VERSION COMPACTE EXPÉRIMENTALE — Les 792 passes matière sont regroupées dans un sous-graphe ComfyUI réutilisé. Les 60 passes effets restent visibles séparément. Le travail total reste 852 passes, 264 sorties. Ne lancez pas le workflow complet sans autorisation et contrôle du coût. Importez la référence et les 6 masques. Les sous-graphes, le chargement Cloud et les modèles ne sont pas testés en conditions réelles.']
(R/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('outer',len(outer),'links',len(ol),'shared inner',len(defs),'subgraph instances',len(newgroups),'size',(R/'deep_lucky_block_livres_enchantes.json').stat().st_size)
