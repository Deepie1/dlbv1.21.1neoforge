#!/usr/bin/env python3
"""Fix only latent masks II/III in the user's current Cloud-exported workflow."""
from pathlib import Path
import json,collections,hashlib
source=Path('scratch/miasme_masques_correspondants/source_666.json')
w=json.loads(source.read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
assert len(nodes)==368 and len(links)==613
for target,old_source in [(1094,1255),(1127,1258)]:
 idx=next(i for i,x in enumerate(nodes[target]['inputs']) if x['name']=='mask');lid=nodes[target]['inputs'][idx]['link'];link=links[lid]
 assert link[1:]==[old_source,0,target,idx,'MASK']
 nodes[old_source]['outputs'][0]['links'].remove(lid)
 nodes[30]['outputs'][0]['links'].append(lid)
 link[1]=30
# Prune only nodes that no saved output needs. Preserve all original loaders,
# including the intentionally unused 06 image, and the user's setup note.
keep={1,2,3,4,5,6,7,8,42,43,1413,2367}
todo=[i for i,n in nodes.items() if n['type']=='SaveImage']
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for inp in nodes[i].get('inputs',[]):
  if inp.get('link') is not None:todo.append(links[inp['link']][1])
links={i:l for i,l in links.items() if l[1] in keep and l[3] in keep};nodes={i:n for i,n in nodes.items() if i in keep}
for node in nodes.values():
 for output in node.get('outputs',[]):output['links']=[j for j in (output.get('links') or []) if j in links]
 for inp in node.get('inputs',[]):assert inp.get('link') is None or inp['link'] in links
# Recompute an execution order, while retaining layout, node IDs, workflow ID,
# user widget values, prompts, seeds, titles, selections and metadata.
adj=collections.defaultdict(list);indeg={i:0 for i in nodes}
for k,s,ss,d,ds,t in links.values():
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'] and k in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==k
 adj[s].append(d);indeg[d]+=1
q=collections.deque(i for i in nodes if indeg[i]==0);order=[]
while q:
 i=q.popleft();order.append(i)
 for d in adj[i]:
  indeg[d]-=1
  if indeg[d]==0:q.append(d)
assert len(order)==len(nodes),'cycle'
for rank,i in enumerate(order):nodes[i]['order']=rank
w['nodes']=[nodes[i] for i in order];w['links']=list(links.values())
# Keep last assigned IDs (rather than renumbering user graph).
counts=collections.Counter(n['type'] for n in nodes.values());assert counts['KSampler']==4 and counts['SaveImage']==13 and counts['LoadImage']==9
out=Path('deliverables/miasme_masques_correspondants');out.mkdir(parents=True,exist_ok=True)
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('SOURCE SHA256',hashlib.sha256(source.read_bytes()).hexdigest(),'WORKFLOW ID',w.get('id'))
print('BUILT',len(nodes),'nodes',len(links),'links',counts['KSampler'],'samplers',counts['SaveImage'],'saves; kept original selections')
