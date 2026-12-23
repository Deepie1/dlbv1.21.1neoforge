#!/usr/bin/env python3
"""Validate the six shards against the exact two input graphs; no ComfyUI execution."""
from pathlib import Path
import collections,json,copy
root=Path('deliverables/rdflow_30_partitions');index=json.loads(Path('scratch/rdflow_30_partition/index.json').read_text())
assert len(index)==6 and sum(i['levels'] for i in index)==321 and sum(i['generators'] for i in index)==66
for lot in (1,2):
 source=json.loads(Path(f'deliverables/rdflow_30_lot_{lot:02d}/workflow_lot_{lot:02d}_30_enchantements.json').read_text())
 original={n['id']:n for n in source['nodes']};orig_links={l[0]:l for l in source['links']}
 parts=[x for x in index if x['lot']==lot];assert len(parts)==3
 original_saved={n['id'] for n in source['nodes'] if n['type']=='SaveImage'}
 actual_saved=[];actual_generators=[];family_parts=collections.defaultdict(set)
 for info in parts:
  w=json.loads((root/info['file']).read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
  assert len(nodes)==len(w['nodes'])==info['nodes'] and len(links)==len(w['links'])==info['links']
  assert len(info['names'])==len(info['indexes'])
  for family in set(info['families']):family_parts[family].add(info['part'])
  for lid,s,ss,d,ds,kind in links.values():
   assert orig_links[lid]==[lid,s,ss,d,ds,kind]
   assert nodes[s]['order']<nodes[d]['order']
   assert nodes[s]['outputs'][ss]['type']==kind==nodes[d]['inputs'][ds]['type']
   assert lid in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==lid
  for n in nodes.values():
   old=original[n['id']];assert n['type']==old['type']
   if n['type']!='Note':
    assert n.get('widgets_values')==old.get('widgets_values')
    assert n.get('widgets_values_named')==old.get('widgets_values_named')
    assert n.get('mode')==old.get('mode')
   for inp in n.get('inputs',[]):
    if inp.get('link') is not None:assert inp['link'] in links
   for out in n.get('outputs',[]):
    for lid in out.get('links') or []:assert lid in links
   if n['type']=='RDFlow64Generate':assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
  saved=[n['id'] for n in nodes.values() if n['type']=='SaveImage'];gens=[n['id'] for n in nodes.values() if n['type']=='RDFlow64Generate']
  actual_saved.extend(saved);actual_generators.extend(gens)
  assert len(saved)==info['levels'] and len(gens)==info['generators']
  shaders=[n for n in nodes.values() if n['type']=='GLSLShader']
  estimate=len(saved)+sum(1+sum(1 for x in n['inputs'] if x['name'].startswith('images.image') and x.get('link') is not None) for n in shaders)
  assert estimate==info['estimated_ui_links']<=850<1000
  for n in shaders:
   count=sum(1 for x in n['inputs'] if x['name'].startswith('images.image') and x.get('link') is not None)
   assert count in (1,2,4,5)
  print(f"PASS lot {lot} part {info['part']}: {len(info['names'])} enchantments, {len(saved)} saves, {len(gens)} generators, {estimate} estimated UI links")
 assert set(actual_saved)==original_saved and len(actual_saved)==len(original_saved)
 assert len(actual_generators)==len(set(actual_generators)), 'A shared family was split across jobs'
 assert set(actual_generators)=={n['id'] for n in source['nodes'] if n['type']=='RDFlow64Generate'}
 assert all(len(v)==1 for v in family_parts.values())
print('PASS: six graphs preserve every original shader, RD Flow prompt, seed, palettes, final output and family assignment.')
print('NOT TESTED: actual Comfy Cloud job-link accounting, inference, GPU performance, or rendered visual quality.')
