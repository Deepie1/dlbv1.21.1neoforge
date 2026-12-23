#!/usr/bin/env python3
"""Checks only aura prompt/shader changed compared with the delivered 30-item graphs."""
import json
from pathlib import Path
changed_prompt=0;changed_shader=0; unchanged=0
for lot in (1,2):
 old=json.loads(Path(f'deliverables/rdflow_30_lot_{lot:02d}/workflow_lot_{lot:02d}_30_enchantements.json').read_text())
 new=json.loads(Path(f'deliverables/rdflow_aura_variee_full/workflow_lot_{lot:02d}_30_enchantements.json').read_text())
 a={n['id']:n for n in old['nodes']};b={n['id']:n for n in new['nodes']}
 assert a.keys()==b.keys() and old['links']==new['links'] and old['groups']==new['groups']
 for id,x in a.items():
  y=b[id];assert x['type']==y['type'] and x.get('title')==y.get('title')
  if x['type']=='GLSLShader' and 'aura derrière' in x.get('title',''):
   assert x['widgets_values'][0]!=y['widgets_values'][0]
   assert 'auraProfile' in y['widgets_values'][0] and 'fadeSteps' in y['widgets_values'][0]
   changed_shader+=1
  elif x['type']=='RDFlow64Generate' and 'sprite aura' in x.get('title',''):
   assert x['widgets_values'][0]!=y['widgets_values'][0]
   assert x['widgets_values'][1:]==y['widgets_values'][1:]
   changed_prompt+=1
  else:
   assert x.get('widgets_values')==y.get('widgets_values')
   assert x.get('widgets_values_named')==y.get('widgets_values_named')
   unchanged+=1
 assert sum(n['type']=='SaveImage' for n in new['nodes'])==[179,142][lot-1]
 oldm=json.loads(Path(f'scratch/rdflow_30/ordre_lot_{lot:02d}.json').read_text())
 newm=json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{lot:02d}.json').read_text())
 for x,y in zip(oldm,newm):
  z=dict(y);z.pop('aura_style');assert x==z
print('PASS:',changed_prompt,'aura prompts changed,',changed_shader,'aura shaders changed;',unchanged,'other nodes retain parameters; ordering, all output links and levels unchanged.')
print('NOT TESTED: RD Flow, GLSL ES 3.00 runtime, Comfy Cloud, actual aura visibility or quality.')
