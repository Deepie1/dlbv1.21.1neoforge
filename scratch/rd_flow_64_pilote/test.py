#!/usr/bin/env python3
"""Static checks only; not a ComfyUI or inference test."""
import ast,json,collections,base64,subprocess
from pathlib import Path
p=Path('deliverables/rd_flow_64_pilote/pilote_rd_flow_64_seed_1002.json');w=json.loads(p.read_text());n={x['id']:x for x in w['nodes']};l={x[0]:x for x in w['links']}
assert len(n)==len(w['nodes'])==6 and len(l)==len(w['links'])==4
for j,s,ss,d,ds,t in l.values():
 assert n[s]['outputs'][ss]['type']==n[d]['inputs'][ds]['type']==t and n[s]['order']<n[d]['order'] and j in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==j
c=collections.Counter(x['type'] for x in n.values());assert (c['RDFlow64Loader'],c['RDFlow64Generate'],c['SaveImage'],c['ImageScale'])==(1,1,2,1)
assert not any(t in c for t in ('KSampler','CheckpointLoaderSimple','ControlNetLoader','LoraLoader','VAEEncode'))
assert n[3]['widgets_values'][1:]==[1002,'fixed',1,'transparent',16,4.,1,'']
assert 120<=len(n[3]['widgets_values'][0].split())<=200
assert l[n[4]['inputs'][0]['link']][1:3]==[3,3] and l[n[5]['inputs'][0]['link']][1:3]==[3,3] and l[n[6]['inputs'][0]['link']][1:3]==[5,0]
assert n[5]['widgets_values']==['nearest-exact',256,256,'disabled']
# Validate against the pinned official class contract without importing its
# dependencies or executing external code.
code = subprocess.check_output(['gh','api','repos/Retro-Diffusion/rd-flow-64/contents/comfy_nodes.py?ref=5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b','--jq','.content'])
tree=ast.parse(base64.b64decode(code).decode())
classes={x.name:x for x in tree.body if isinstance(x,ast.ClassDef)}
assert 'RDFlow64Loader' in classes and 'RDFlow64Generate' in classes
cl=classes['RDFlow64Generate'];assigns={x.targets[0].id:ast.literal_eval(x.value) for x in cl.body if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id in ('RETURN_TYPES','RETURN_NAMES')}
assert assigns['RETURN_TYPES']==('IMAGE','MASK','STRING','IMAGE') and assigns['RETURN_NAMES']==('image','mask','palette','rgba')
fn=next(x for x in cl.body if isinstance(x,ast.FunctionDef) and x.name=='generate')
assert [a.arg for a in fn.args.args]==['self','rd_flow_64','caption','seed','batch_size','background','steps','guidance','scale','palette']
print('PASS pinned official node class, widget seed/batch/scale, RGBA wiring, DAG; reference is NOT an input. No ComfyUI/GPU run.')
