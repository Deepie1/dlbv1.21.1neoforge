#!/usr/bin/env python3
"""Independent static comparison and graph checks for the user's actual upload."""
from pathlib import Path
import collections,copy,hashlib,json,re,statistics
p=Path('/tmp/arena-coding-uploads/workflow_100_livres_masques_a_charger1.json');root=Path('deliverables/retouche_6_zones_individualisee')
a=json.loads(p.read_text());b=json.loads((root/'workflow_livres_masques_et_matieres_individualisees.json').read_text());old={n['id']:n for n in a['nodes']};new={n['id']:n for n in b['nodes']};links={l[0]:l for l in b['links']}
assert set(old)==set(new) and a['id']!=b['id'];assert all(a[k]==b[k] for k in a if k not in ('id','nodes'))
profiles=json.loads((root/'profils_effets_100.json').read_text());manifest=json.loads((root/'inventaire_directions_100.json').read_text());assert len(profiles)==len(manifest)==100
stageids=set();lengths=[];by_stage=collections.defaultdict(set)
for v in manifest:
 i=v['index'];pid=v['prompt_node'];assert old[pid]==new[pid]
 for j,id in enumerate(v['pass_nodes'],1):
  assert id not in stageids;stageids.add(id);o=old[id];n=new[id]
  assert n['title']==f'Retouche {i:03d} — consigne zone {j:02d}' and n['type']=='StringConcatenate'
  changed=copy.deepcopy(n);changed['widgets_values']=o['widgets_values'];changed['widgets_values_named']=o['widgets_values_named'];assert changed==o
  t=n['widgets_values'][1];assert n['widgets_values_named']['string_b']==t and 'VIEW AND INVARIANTS' in t and 'SURFACE:' in t
  assert all(s in t for s in ['<obj_1>','<obj_5>'])
  direction=v['surface_directions']['band' if j in (1,2,4) else 'clasp' if j==3 else 'pages'];assert direction in t
  if j>1: assert len(v['position_reference_cues'])==5 and all(cue in t for cue in v['position_reference_cues'])
  by_stage[j].add(t);lengths.append(len(new[63]['widgets_values'][0])+len(new[pid]['widgets_values'][0])+len(t))
  if i==6:assert 'MIASMA' in t
assert len(stageids)==600
for id,o in old.items():
 if id not in stageids|{63,973,5128}:assert o==new[id],('unexpected change',id)
for id in [63,973,5128]:
 x=copy.deepcopy(new[id]);x['widgets_values']=old[id]['widgets_values'];x['widgets_values_named']=old[id]['widgets_values_named'];assert x==old[id]
assert len(links)==len(b['links'])==12196
# Link integrity and topological ordering. Explicit frontend IDs and slots must agree.
adj=collections.defaultdict(list);deg={i:0 for i in new}
for lid,s,so,d,di,ty in b['links']:
 assert lid in (new[s]['outputs'][so].get('links') or [])
 assert new[d]['inputs'][di]['link']==lid
 adj[s].append(d);deg[d]+=1
q=collections.deque(i for i in deg if deg[i]==0);visited=0
while q:
 u=q.popleft();visited+=1
 for v in adj[u]:
  deg[v]-=1
  if deg[v]==0:q.append(v)
assert visited==len(new),'cycle in graph'
for id in [54,78,974,975,978,981,984,987,990,993,5109,5112]:assert new[id]['widgets_values']==old[id]['widgets_values']
assert new[974]['widgets_values']==['klein_pixel_32.safetensors',1]
# Do not silently claim the hash-looking cloud identifiers identify local file bytes.
for f in (Path('deliverables/retouche_6_zones_masques_guides')/'masques').iterdir():
 assert hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256((root/'masques'/f.name).read_bytes()).digest()
# Reuse the independently written six-chain and exact-mask/gate checks. Their
# reference workflow already predates the user's Cloud image selection.
s=Path('scratch/retouche_zones/verify_effects_v2.py').read_text().replace("R=Path('deliverables/retouche_6_zones_effets_progressifs')", "R=Path('deliverables/retouche_6_zones_individualisee')").replace("'workflow_100_livres_6_passes_effets_progressifs.json'", "'workflow_livres_masques_et_matieres_individualisees.json'").replace('orig_prompt_ids=[63,64,66]', 'orig_prompt_ids=[64,66]').replace('==5084','==5085')
exec(compile(s,'verify_effects_v2.py','exec'),{})
print('OK: compared against actual uploaded file: 100 original enchantment prompts, all 12,196 links, source and mask selection, nodes, seeds and settings preserved.')
print('OK: only 600 pass texts, common positive, two information notes and workflow id changed; 100 material directions and a five-position Miasma plan present.')
print('Per-stage distinct text counts:',{i:len(v) for i,v in by_stage.items()});assert all(len(s)==100 for s in by_stage.values())
print('Combined prompt source chars: min',min(lengths),'median',statistics.median(lengths),'max',max(lengths),'before layout formatting; not a token measurement.')
print('No ComfyUI import, runtime, token truncation, quality, selected cloud-asset contents or automated visual correction was tested.')
