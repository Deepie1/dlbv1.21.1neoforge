#!/usr/bin/env python3
"""Reposition-only variant: preserve all workflow logic, then verify the diff."""
from pathlib import Path
from collections import defaultdict
import copy,json,re,shutil,statistics,uuid,zipfile
S=Path('deliverables/livres_sdxl_compact');R=Path('deliverables/livres_sdxl_placement');R.mkdir(parents=True,exist_ok=True)
for f in S.glob('*.png'):shutil.copy2(f,R/f.name)
a=json.loads((S/'deep_lucky_block_livres_enchantes.json').read_text());w=copy.deepcopy(a)
levelnodes=defaultdict(list);common=[]
for n in w['nodes']:
 m=re.match(r'^(\d{3}) (.*?) niveau (\d+)\b',n.get('title',''))
 if m:levelnodes[(int(m[1]),int(m[3]))].append(n)
 else:common.append(n)
assert len(levelnodes)==264 and len(common)==44
# At 0.7x the initial camera sees setup only, rather than all 2,828 nodes.
# Neighbouring enchantment books occupy six columns; each has two columns
# of up to five levels. Layout changes no size, flags, wires or data.
for j,n in enumerate(sorted(common,key=lambda n:n['order'])):n['pos']=[(j%8)*980,-3000+(j//8)*410]
for (book,level),nodes in levelnodes.items():
 bx=((book-1)%6)*6200;by=((book-1)//6)*10300
 tx=bx+((level-1)%2)*3050;ty=by+((level-1)//2)*2020
 stages=sorted((n for n in nodes if n['title'].endswith(' — RETOUCHE MATIÈRE')),key=lambda n:n['order'])
 rest=sorted((n for n in nodes if n not in stages),key=lambda n:n['order'])
 assert len(stages)==3 and len(rest) in (3,23)
 for j,n in enumerate(stages):n['pos']=[tx+j*480,ty]
 for j,n in enumerate(rest):n['pos']=[tx+(j%6)*470,ty+510+(j//6)*360]
w['id']=str(uuid.uuid4());w.setdefault('extra',{})['ds']={'scale':0.7,'offset':[35,3040]}
# Exact equality apart from the recorded camera, root id and node positions.
def strip(w):
 z=copy.deepcopy(w);z.pop('id');z.get('extra',{}).pop('ds',None)
 for n in z['nodes']:n.pop('pos')
 return z
assert strip(a)==strip(w)
# Check no bounding rectangles intersect; this doesn't model Comfy's actual text
# widget heights, so it is not a visual or performance benchmark.
rects=[(n['pos'][0],n['pos'][1],n['pos'][0]+n['size'][0],n['pos'][1]+n['size'][1],n['id']) for n in w['nodes']]
rects.sort();active=[]
for x,y,right,bottom,nid in rects:
 active=[r for r in active if r[2]>x]
 for z in active:assert not (y<z[3] and z[1]<bottom),(nid,z[4])
 active.append((x,y,right,bottom,nid))
def stats(g):
 ns={n['id']:n for n in g['nodes']};dist=[]
 for _,s,_,d,_,_ in g['links']:
  a,b=ns[s]['pos'],ns[d]['pos'];dist.append(abs(a[0]-b[0])+abs(a[1]-b[1]))
 return {'bounds':(min(n['pos'][0] for n in g['nodes']),min(n['pos'][1] for n in g['nodes']),max(n['pos'][0]+n['size'][0] for n in g['nodes']),max(n['pos'][1]+n['size'][1] for n in g['nodes'])),'links_mean_manhattan':round(statistics.mean(dist))}
print('before',stats(a));print('after ',stats(w));assert stats(w)['links_mean_manhattan']<stats(a)['links_mean_manhattan']
(R/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('OK placement only, 2828 nodes, 10389 links, 264 sorties, no ComfyUI rendering test')
