#!/usr/bin/env python3
from pathlib import Path
import collections,copy,json,re
src=Path('deliverables/retouche_6_zones_individualisee/workflow_livres_masques_et_matieres_individualisees.json');dst=Path('deliverables/retouche_50_premiers/workflow_50_premiers_livres_6_passes.json');a=json.loads(src.read_text());b=json.loads(dst.read_text());an={n['id']:n for n in a['nodes']};bn={n['id']:n for n in b['nodes']};al={l[0]:l for l in a['links']};bl={l[0]:l for l in b['links']}
assert len(an)==5085 and len(bn)==2560 and len(bl)==6115 and len(set(bn))==len(b['nodes']);assert a['id']!=b['id'];assert b['version']==a['version'];assert all(al[k]==v for k,v in bl.items())
outputs=[9,76]+[99+(i-3)*9 for i in range(3,51)]
assert set(outputs)=={id for id,n in bn.items() if n['type']=='SaveImage' and n.get('mode',0)==0}
assert not any(re.match(r'^(?:05[1-9]|0[6-9]\d|100)\s*[—–-]',g.get('title','')) for g in b.get('groups',[]))
def graph(w):
 rev=collections.defaultdict(list)
 for _,s,_,d,_,_ in w['links']:rev[d].append(s)
 return rev
def ancestors(root,rev):
 result=set();stack=[root]
 while stack:
  u=stack.pop()
  if u in result:continue
  result.add(u);stack.extend(rev[u])
 return result
ar=graph(a);br=graph(b);alls=set()
for i,id in enumerate(outputs,1):
 old=ancestors(id,ar);now=ancestors(id,br);assert old==now,(i,'ancestry changed')
 samplers={x for x in now if bn[x]['type']=='KSampler'};assert len(samplers)==6,(i,len(samplers));assert not (samplers&alls);alls|=samplers
 assert {54,63,78,974}.issubset(now)
 for j in range(1,7):
  matches=[n for n in bn.values() if n.get('title')==f'Retouche {i:03d} — consigne zone {j:02d}'];assert len(matches)==1 and matches[0]['id'] in now
assert len(alls)==300
for i in range(51,101):
 assert not any(n.get('title','').startswith(f'Retouche {i:03d} — consigne zone ') for n in bn.values())
for id in bn:
 if id in (973,5128):continue
 x=copy.deepcopy(an[id]);y=copy.deepcopy(bn[id])
 for v in x.get('outputs',[]):
  if v.get('links') is not None:v['links']=[l for l in v['links'] if l in bl]
 if id==5112:x['title']=y['title']
 assert x==y,('retained node unexpectedly changed',id)
for id in [54,78,974,975,978,981,984,987,990,993,5109,5112]:assert an[id]['widgets_values']==bn[id]['widgets_values']
assert bn[974]['widgets_values']==['klein_pixel_32.safetensors',1]
assert bn[5112]['outputs'][0]['links']==[]
indeg={i:0 for i in bn};adj=collections.defaultdict(list)
for lid,s,so,d,di,t in b['links']:
 assert lid in bn[s]['outputs'][so]['links'] and bn[d]['inputs'][di]['link']==lid,(lid,s,d)
 indeg[d]+=1;adj[s].append(d)
q=collections.deque(i for i in indeg if indeg[i]==0);v=0
while q:
 i=q.popleft();v+=1
 for j in adj[i]:
  indeg[j]-=1
  if indeg[j]==0:q.append(j)
assert v==len(bn)
print('OK: 50 outputs 001–050, each with exactly the same ancestor nodes as the 100-output workflow; 300 distinct samplers and all individual text preserved.')
print('OK: removed branches 051–100; 6,115 links reciprocal; acyclic. User-selected images and LoRA unchanged; unused mask 09 kept unconnected.')
print('Nodes',len(bn),'file bytes',dst.stat().st_size,'compact bytes',len(json.dumps(b,ensure_ascii=False,separators=(',',':')).encode()))
print('No Comfy Cloud import, execution, cost or timeout-resolution test was performed.')
