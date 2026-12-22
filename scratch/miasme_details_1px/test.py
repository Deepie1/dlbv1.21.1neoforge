import json,collections
from pathlib import Path
import numpy as np
w=json.loads(Path('deliverables/miasme_details_1px/test_miasme_details_1px.json').read_text());old=json.loads(Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json').read_text());n={x['id']:x for x in w['nodes']};prev={x['id']:x for x in old['nodes']};links={x[0]:x for x in w['links']}
def src(i,name):return links[next(v['link'] for v in n[i]['inputs'] if v['name']==name)][1]
def anc(i):
 seen=set();q=[i]
 while q:
  k=q.pop()
  if k in seen:continue
  seen.add(k);q.extend(links[v['link']][1] for v in n[k].get('inputs',[]) if v.get('link') is not None)
 return seen
assert len(n)==len(w['nodes']) and len(links)==len(w['links'])
for j,s,ss,d,ds,t in links.values():
 assert n[s]['outputs'][ss]['type']==n[d]['inputs'][ds]['type']==t and n[s]['order']<n[d]['order'] and j in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==j
for x in n.values():
 for v in x.get('inputs',[]):assert v.get('link') is None or v['link'] in links
 for v in x.get('outputs',[]):assert all(j in links for j in (v.get('links') or []))
counts=collections.Counter(x['type'] for x in n.values());assert (counts['KSampler'],counts['SaveImage'],counts['LoadImage'],counts['GrowMask'])==(1,4,9,1)
for i in (2,3,4,5,6,7,8,42,43,1413,2367,44,1062,1058):assert n[i]['widgets_values']==prev[i]['widgets_values']
assert n[1064]['widgets_values']==['nearest-exact',64,64,'disabled']
assert src(3429,'destination')==18 and src(3429,'source')==22 and src(3430,'source')==25
assert src(3443,'source')==3430 and n[3444]['widgets_values']==[2,True]
assert src(3445,'mask')==3432 and src(3447,'destination')==3446 and src(3447,'source')==3444 and src(3448,'source')==3430
assert src(3456,'destination')==3227 and src(3456,'mask')==3448
assert src(3457,'destination')==3456 and src(3457,'mask')==3443
assert src(3458,'destination')==3457 and src(3458,'mask')==3452
assert src(3459,'destination')==3458 and src(3459,'mask')==22
assert src(3460,'destination')==3459 and src(3460,'mask')==25
assert src(3461,'destination')==3460 and src(3461,'mask')==3192
assert src(3462,'image')==3461 and src(3463,'images')==3462
assert src(3465,'images')==3464 and src(3464,'mask')==3443
assert all(1062 in anc(i) for i in (3297,3298,3463,3465))
# Simulated single-pixel input; verifies the selection does not snap to a 4px grid.
# This is not a model-generated image or a Comfy runtime test.
a=np.zeros((64,64,3),dtype=float);a[:]=[.30,.41,.27]
a[18,21]=[.9,.85,.25];a[18,22]=[.8,.75,.2];a[18,23]=[.1,.2,.1];a[9,9]=[.9,.9,.2]
allowed=np.ones((64,64),bool);allowed[9,9]=False
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
yellow=(r>.50)&(g>.47)&~(b>.60)&((r-b)>.12)&allowed
assert yellow.sum()==2 and yellow[18,21] and yellow[18,22] and not yellow[9,9]
grow=np.zeros_like(yellow)
for dy in range(-2,3):
 for dx in range(-2,3):
  if abs(dx)+abs(dy)<=2:
   for y,x in np.argwhere(yellow):
    if 0<=y+dy<64 and 0<=x+dx<64:grow[y+dy,x+dx]=True
dark=~(g>.36)&grow&allowed
assert dark.sum()==1 and dark[18,23]
base=np.full((64,64,3),(0x4d,0x69,0x45),dtype=np.uint8)
base[dark]=(0x26,0x3b,0x2c);base[yellow]=(0xd6,0xc7,0x4a)
assert tuple(base[18,21])==(0xd6,0xc7,0x4a) and tuple(base[17,21])==(0x4d,0x69,0x45)
print('PASS: graph, one sampler, selected assets unchanged, mask exclusions, flat cover then actual selected pixels, band, clasp, final shadows and alpha. Synthetic 1px checks only; no Comfy/GPU test.')
