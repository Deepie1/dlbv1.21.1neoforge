import json,collections
from pathlib import Path
w=json.loads(Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json').read_text());base=json.loads(Path('deliverables/miasme_masques_correspondants/deep_lucky_block_livres_enchantes.json').read_text());n={x['id']:x for x in w['nodes']};b={x['id']:x for x in base['nodes']};l={x[0]:x for x in w['links']}
def origin(i,inp):return l[next(v['link'] for v in n[i]['inputs'] if v['name']==inp)][1]
def ancestors(i):
 seen=set();todo=[i]
 while todo:
  v=todo.pop()
  if v in seen:continue
  seen.add(v)
  todo.extend(l[x['link']][1] for x in n[v].get('inputs',[]) if x.get('link') in l)
 return seen
assert len(n)==len(w['nodes']) and len(l)==len(w['links'])
for j,s,ss,d,ds,t in l.values():
 assert n[s]['outputs'][ss]['type']==n[d]['inputs'][ds]['type']==t and j in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==j and n[s]['order']<n[d]['order']
for v in n.values():
 for x in v.get('inputs',[]):assert x.get('link') is None or x['link'] in l
 for x in v.get('outputs',[]):assert all(j in l for j in (x.get('links') or []))
 assert v['id']<=w['last_node_id']
assert max(l)<=w['last_link_id']
c=collections.Counter(x['type'] for x in n.values());assert (c['KSampler'],c['SaveImage'],c['LoadImage'])==(1,6,9)
for i in [2,3,4,5,6,7,8,42,43,1413,2367,44]:assert n[i].get('widgets_values')==b[i].get('widgets_values')
assert n[1062]['widgets_values']==[6001,'fixed',24,7,'euler','normal',.8] and n[1058]['widgets_values']==[.35,0,.75]
assert origin(1061,'mask')==30 and origin(30,'image')==29 and origin(29,'image')==28 and origin(28,'mask')==18
assert origin(1066,'source')==3296 and origin(1066,'mask')==18
assert n[3421]['type']=='ImageQuantize' and n[3421]['widgets_values']==[16,'none'] and origin(3421,'image')==1064
assert origin(3422,'source')==3421 and origin(3422,'mask')==18
assert origin(3423,'destination')==3422 and origin(3423,'mask')==22
assert origin(3424,'destination')==3423 and origin(3424,'mask')==25
assert origin(3425,'destination')==3424 and origin(3425,'mask')==3192
assert origin(3426,'image')==3425 and origin(3427,'images')==3426
assert origin(1089,'images')==1088 and origin(1088,'image')==3194
for i in (1089,3427,3297,3298,3299,3428):assert 1062 in ancestors(i)
assert 3421 not in ancestors(1089) and 3296 not in ancestors(3427)
print('PASS: DAG, one sampler shared across 6 outputs, original models and selected assets unchanged; two final composites preserve mask, band, clasp, shadows and alpha. No execution tested.')
