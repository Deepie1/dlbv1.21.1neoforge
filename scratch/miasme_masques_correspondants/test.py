import json,collections
from pathlib import Path
import numpy as np
from PIL import Image
old=json.loads(Path('scratch/miasme_masques_correspondants/source_666.json').read_text())
w=json.loads(Path('deliverables/miasme_masques_correspondants/deep_lucky_block_livres_enchantes.json').read_text())
a={x['id']:x for x in old['nodes']};n={x['id']:x for x in w['nodes']};ol={x[0]:x for x in old['links']};l={x[0]:x for x in w['links']}
assert w['id']==old['id'] and w.get('groups')==old.get('groups') and w.get('extra')==old.get('extra')
def origin(i,name):return l[next(v['link'] for v in n[i]['inputs'] if v['name']==name)][1]
assert [origin(i,'mask') for i in (1061,1094,1127)]==[30,30,30]
assert origin(30,'image')==29 and origin(29,'image')==28 and origin(28,'mask')==18
assert n[18]['widgets_values'][2]=='subtract' and origin(18,'source')==12
for i in (2,3,4,5,6,7,8,1413,2367,42,43):
 for k in ('id','type','title','widgets_values','widgets_values_named','properties','pos','mode'):
  assert n[i].get(k)==a[i].get(k),(i,k)
for i in (44,1057,1090,1123,1153,1058,1091,1124,1154,1062,1095,1128,1158,1066,1099,1132,1076,1109,1142,1086,1119,1152,1172,3194,3195,3196):
 for k in ('id','type','title','widgets_values','widgets_values_named','properties','pos','mode'):
  assert n[i].get(k)==a[i].get(k),(i,k)
for k in l:
 if k in (2501,2506):
  assert l[k][1]==30 and ol[k][1] in (1255,1258) and l[k][2:]==ol[k][2:]
 else:assert l[k]==ol[k]
for x in n.values():
 for ix,v in enumerate(x.get('inputs',[])):
  if v.get('link') is not None:assert l[v['link']][3:5]==[x['id'],ix]
 for ix,v in enumerate(x.get('outputs',[])):
  for j in v.get('links') or []:assert l[j][1:3]==[x['id'],ix]
for j,s,ss,d,ds,t in l.values():assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and n[s]['order']<n[d]['order']
assert all(x not in n for x in (1255,1258))
c=collections.Counter(x['type'] for x in n.values());assert (c['KSampler'],c['SaveImage'],c['LoadImage'])==(4,13,9)
assert origin(1066,'mask')==origin(1099,'mask')==origin(1132,'mask')==18
assert all(origin(i,'mask')==22 for i in (1076,1109,1142)) and all(origin(i,'mask')==25 for i in (1086,1119,1152))
assert [n[i]['widgets_values'][-1] for i in (1062,1095,1128,1158)]==[.65,.55,.55,.6]
# Actual masks supplied in the original local kit; Cloud contents not available here.
p=Path('deliverables/livres_miasma_progression')
sil=np.array(Image.open(p/'reference_livre.png').convert('RGBA'))[:,:,3]>0;pages=np.array(Image.open(p/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128;cover=(np.array(Image.open(p/'masque_couverture_complete.png').convert('L'))>127)&sil&~pages;band=(np.array(Image.open(p/'masque_bandeau_complet.png').convert('L'))>127)&sil&~pages
assert cover.sum()==1568 and not cover[pages].any() and not cover[~sil].any()
def rect(x,y,ww,hh):
 m=np.zeros((64,64),bool);m[y:y+hh,x:x+ww]=True;return m
w1=(rect(40,12,8,4)|rect(44,16,4,4))&cover&~band
w2=(rect(8,20,8,4)|rect(12,24,8,4)|rect(16,28,4,4))&cover&~band
w3=(rect(16,32,8,4)|rect(20,36,12,4)|rect(24,40,4,4))&cover&~band
m2=rect(0,16,24,16)&cover&~band&~w1&~w3
m3=rect(12,28,24,16)&cover&~band&~m2&~w1&~w2
assert (m2.sum(),m3.sum())==(304,224)
print(f'PASS original selections and execution params preserved; latent masks I/II/III -> 30; output masks match; protected pages/silhouette, no cycle; local mask coverage old I {cover.sum()}, II {m2.sum()}, III {m3.sum()}, new each {cover.sum()}. No Comfy/GPU run.')
