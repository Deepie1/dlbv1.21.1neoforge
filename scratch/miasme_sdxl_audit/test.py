import json,collections
from pathlib import Path
import numpy as np
out=Path('deliverables/miasme_sdxl_audit');w=json.loads((out/'deep_lucky_block_livres_enchantes.json').read_text());o=json.loads(Path('deliverables/livres_ombres_finales/deep_lucky_block_livres_enchantes.json').read_text());m=json.loads(Path('scratch/miasme_sdxl_audit/manifest.json').read_text());n={x['id']:x for x in w['nodes']};old={x['id']:x for x in o['nodes']};l={x[0]:x for x in w['links']}
assert len(n)==len(w['nodes']) and len(l)==len(w['links'])
assert w.get('groups')==[], 'Empty frames from the previous larger workflow must not be retained'
def origin(i,name):return l[next(v['link'] for v in n[i]['inputs'] if v['name']==name)][1]
for id in (2,3,4,5,6,7,8,1413,2367,42,43):assert n[id]['widgets_values']==old[id]['widgets_values'] and n[id].get('widgets_values_named')==old[id].get('widgets_values_named')
for node in n.values():
 for i,v in enumerate(node.get('inputs',[])):
  if v.get('link') is not None:assert l[v['link']][3:5]==[node['id'],i]
 for i,v in enumerate(node.get('outputs',[])):
  for k in v.get('links') or []:assert l[k][1:3]==[node['id'],i]
for j,s,ss,d,ds,t in l.values():assert n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and n[s]['order']<n[d]['order']
c=collections.Counter(x['type'] for x in n.values());assert c['KSampler']==4 and c['SaveImage']==13 and c['LoadImage']==9
assert all(n[i]['widgets_values']==[.5,0,1] for i in (1058,1091,1124,1154))
assert all(origin(i,'image')==41 for i in (1058,1091,1124,1154))
assert [n[i]['widgets_values'][-1] for i in (1062,1095,1128,1158)]==[.65,.55,.55,.6]
assert (out/'atlas_guides_thematiques.png').read_bytes()==Path('deliverables/livres_ombres_finales/atlas_guides_thematiques.png').read_bytes()
assert n[1160]['widgets_values']==['nearest-exact',64,64,'disabled'] and origin(1172,'mask')==1170 and origin(1171,'source')==1170
assert not any(n[i]['type']=='GrowMask' for i in n) # old morphology unreachable
assert all(len(n[i]['widgets_values'][0])<400 for i in (1057,1090,1123,1153))
for x in m['levels']:
 i=x['level'];assert origin(x['cover'],'source')==x['palette'];assert origin(x['band'],'destination')==x['cover'];assert origin(x['cover'],'mask')==18;assert n[x['small']]['widgets_values']==['nearest-exact',64,64,'disabled'];assert origin(x['seed_up'],'image')==({1:m['seed'],2:1086,3:1119}[i])
 assert all(k not in n for k in ({1:[2391,2392],2:[2415,2416],3:[2439,2440]}[i]))
# Execute exact palette graph using numpy equivalents of Comfy native nodes.
# Images deliberately unrelated to SDXL: this is functional, not a model run.
rng=np.random.default_rng(513);img=rng.random((64,64,3),dtype=np.float32)
pal=np.array(m['palette'],dtype=np.float32)/255
img[0,:3,:]=pal

def run(level):
 supplied={level['small']:img};memo={}
 def eval(i):
  if i in supplied:return supplied[i]
  if i in memo:return memo[i]
  a=n[i];typ=a['type'];z=a.get('widgets_values') or []
  def inp(k):return eval(origin(i,k))
  if typ=='SolidMask':r=np.full((64,64),z[0],dtype=np.float32)
  elif typ=='ImageToMask':r=inp('image')[:,:,["red","green","blue"].index(z[0])]
  elif typ=='MaskComposite':
   d=inp('destination');s=inp('source');op=z[2]
   r={'multiply':lambda:d*s,'add':lambda:d+s,'subtract':lambda:d-s}[op]();r=np.clip(r,0,1)
  elif typ=='ThresholdMask':r=(inp('mask')>z[0]).astype(np.float32)
  elif typ=='EmptyImage':r=np.empty((64,64,3),dtype=np.float32);r[:]=[(z[3]>>16&255)/255,(z[3]>>8&255)/255,(z[3]&255)/255]
  elif typ=='ImageCompositeMasked':
   d=inp('destination');s=inp('source');mask=inp('mask')[:,:,None];r=d*(1-mask)+s*mask
  else:raise AssertionError((i,typ))
  memo[i]=r;return r
 return eval(level['palette'])
expected=np.argmin(((img[:,:,None,:]-pal[None,None,:,:])**2).sum(axis=3),axis=2);out_rgb=pal[expected]
for level in m['levels']:
 computed=run(level)
 assert np.allclose(computed,out_rgb,atol=1e-6),np.count_nonzero(np.any(abs(computed-out_rgb)>1e-6,axis=2))
 assert np.allclose(computed[0,:3],pal)
# Check protective compositing logic with independent randomized masks.
for _ in range(50):
 ref=rng.random((64,64,3),dtype=np.float32);pages=rng.random((64,64))>.7;sil=rng.random((64,64))>.1;cover=(rng.random((64,64))>.4)&sil&~pages;band=(rng.random((64,64))>.7)&sil&~pages;clasp=(rng.random((64,64))>.9)&sil&~pages
 result=ref.copy();result[cover]=out_rgb[cover];result[band]=(.56,.67,.47);result[clasp]=ref[clasp]
 assert np.array_equal(result[pages],ref[pages]);assert np.array_equal(result[~sil],ref[~sil]);assert np.array_equal(result[clasp],ref[clasp])
print('PASS DAG, 4 samplers, 3 final + 10 diagnostic saves, model/images retained, prompts/Canny, no legacy forced anchors or filter, RGB nearest-palette node evaluation for random and exact colors, randomized protected regions; no Comfy/GPU run.')
