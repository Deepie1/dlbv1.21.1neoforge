import json,collections
from pathlib import Path
w=json.loads(Path('deliverables/miasme_a_plat/pilote_miasme_a_plat.json').read_text());prev=json.loads(Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json').read_text());n={x['id']:x for x in w['nodes']};p={x['id']:x for x in prev['nodes']};l={x[0]:x for x in w['links']}
def src(i,name):return l[next(v['link'] for v in n[i]['inputs'] if v['name']==name)][1]
def ancestors(i):
 seen=set();q=[i]
 while q:
  a=q.pop()
  if a in seen:continue
  seen.add(a);q.extend(l[v['link']][1] for v in n[a].get('inputs',[]) if v.get('link') is not None)
 return seen
c=collections.Counter(x['type'] for x in n.values());assert (c['KSampler'],c['SaveImage'],c['CheckpointLoaderSimple'],c['ControlNetLoader'],c['ControlNetApplyAdvanced'],c['LoraLoader'])==(1,3,1,0,0,0)
assert n[2]['widgets_values']==p[42]['widgets_values'] and n[4]['widgets_values']==p[44]['widgets_values']
assert n[5]['widgets_values']==[512,512,1,0x4d6945] and n[7]['widgets_values']==[6001,'fixed',24,7,'euler','normal',.85]
assert src(3,'clip')==2 and src(4,'clip')==2 and src(6,'pixels')==5 and src(6,'vae')==2
assert src(7,'model')==2 and src(7,'positive')==3 and src(7,'negative')==4 and src(7,'latent_image')==6
assert src(8,'samples')==7 and src(8,'vae')==2 and src(9,'image')==8 and src(10,'image')==9
assert n[9]['widgets_values']==['nearest-exact',64,64,'disabled'] and n[10]['widgets_values']==[16,'none']
assert (src(11,'images'),src(12,'images'),src(13,'images'))==(8,9,10)
for x in (11,12,13):assert 7 in ancestors(x)
assert len(l)==len(w['links']) and len(n)==len(w['nodes'])
for j,s,ss,d,ds,t in l.values():
 assert n[s]['outputs'][ss]['type']==n[d]['inputs'][ds]['type']==t and n[s]['order']<n[d]['order'] and j in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==j
assert w['last_node_id']==max(n) and w['last_link_id']==max(l)
print('PASS flat-only DAG; checkpoint and negative retained; one sampler, three saves, no Canny or LoRA; no projection; no GPU test')
