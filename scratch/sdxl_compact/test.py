from pathlib import Path
from collections import Counter,defaultdict
import json
A=Path('deliverables/livres_sdxl_multizones');B=Path('deliverables/livres_sdxl_compact')
a=json.loads((A/'deep_lucky_block_livres_enchantes.json').read_text());b=json.loads((B/'deep_lucky_block_livres_enchantes.json').read_text())
na={n['id']:n for n in a['nodes']};nb={n['id']:n for n in b['nodes']};la={l[0]:l for l in a['links']};lb={l[0]:l for l in b['links']};sg=b['definitions']['subgraphs'][0]; sid=sg['id'];c=Counter(n['type'] for n in b['nodes'])
assert len(nb)==len(b['nodes'])==2828 and len(lb)==len(b['links']);assert c[sid]==792 and c['KSampler']==60 and c['SaveImage']==264
for lid,s,ss,d,ds,t in b['links']:
 assert nb[s]['outputs'][ss]['type']==t==nb[d]['inputs'][ds]['type']
 assert lid in nb[s]['outputs'][ss]['links'] and nb[d]['inputs'][ds]['link']==lid
 assert nb[s]['order']<nb[d]['order']
inner={n['id']:n for n in sg['nodes']};il={l['id']:l for l in sg['links']}
assert len(inner)==10 and len(il)==len(sg['links']) and sum(n['type']=='KSampler' for n in inner.values())==1
for l in il.values():
 s,d=l['origin_id'],l['target_id'];ss,ds=l['origin_slot'],l['target_slot'];t=l['type'];lid=l['id']
 if s>0:assert inner[s]['outputs'][ss]['type']==t and lid in inner[s]['outputs'][ss]['links']
 if d>0:assert inner[d]['inputs'][ds]['type']==t and inner[d]['inputs'][ds]['link']==lid
 if s==-10:assert sg['inputs'][ss]['type']==t and lid in sg['inputs'][ss]['linkIds']
 if d==-20:assert sg['outputs'][ds]['type']==t and lid in sg['outputs'][ds]['linkIds']
assert len(sg['outputs'])==1 and sg['outputs'][0]['type']=='IMAGE'
original={n.get('title'):n for n in a['nodes'] if n.get('title')};collapsed={n['title'].removesuffix(' — RETOUCHE MATIÈRE'):n for n in b['nodes'] if n['type']==sid}
assert len(collapsed)==792
suffix=[' — consigne',' — Canny',' — image précédente 512',' — encode',' — masque latent',' — génération',' — décoder',' — 64 nearest',' — 32 couleurs sans trame',' — collage strict']
member={}
for title,n in collapsed.items():
 old=[original[title+s] for s in suffix]
 assert n['widgets_values']==[old[0]['widgets_values'][0],old[5]['widgets_values'][0],old[5]['widgets_values'][1]]
 assert n['properties']['proxyWidgets']==[['20001','text'],['20006','seed'],['20006','control_after_generate']]
 for i,x in enumerate(old):member[x['id']]=(n['id'],i+1)
assert len(member)==7920
# Compare every external source/destination edge, translating original grouped nodes.
patterns={}
for i,inp in enumerate(sg['inputs']):
 for lid in inp['linkIds']:
  link=il[lid];patterns[(link['target_id'],link['target_slot'])]=i
def translated(l):
 _,s,ss,d,ds,t=l;sm=member.get(s);dm=member.get(d)
 if sm and dm and sm[0]==dm[0]:return None
 if sm:
  assert sm[1]==10 and ss==0;s=sm[0];ss=0
 if dm:d=dm[0];ds=patterns[(dm[1]+20000,ds)]
 return (s,ss,d,ds,t)
expected={x for l in a['links'] if (x:=translated(l)) is not None}
actual={tuple(l[1:]) for l in b['links']}
assert expected==actual,(len(expected-actual),len(actual-expected))
assert all((A/f.name).read_bytes()==f.read_bytes() for f in B.glob('*.png'))
print('OK : 792 groupes, 264 sorties, 60 effets ; prompts, graines, câblage et masques conservés.')
print('NON TESTÉ : import ou exécution des sous-graphes dans ComfyUI/Cloud.')
