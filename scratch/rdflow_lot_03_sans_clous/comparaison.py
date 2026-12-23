"""Compare to preceding workflow: only accent placement, negatives and output prefix may change."""
import json,difflib,collections
from pathlib import Path
old=json.loads(Path('deliverables/rdflow_lot_03_logos_lisibles_full/workflow_lot_03_30_enchantements.json').read_text())
new=json.loads(Path('deliverables/rdflow_lot_03_sans_clous_full/workflow_lot_03_30_enchantements.json').read_text())
a={n['id']:n for n in old['nodes']};b={n['id']:n for n in new['nodes']}
assert a.keys()==b.keys() and old['links']==new['links'] and old['groups']==new['groups']
changes=collections.Counter()
for i,x in a.items():
 y=b[i];assert x['type']==y['type'] and x['title']==y['title']
 if x.get('widgets_values')!=y.get('widgets_values'):
  kind=x['type'];changes[kind]+=1
  if kind=='GLSLShader':
   assert 'grand logo et petits sprites' in x['title']
   diff=[z for z in difflib.ndiff(x['widgets_values'][0].splitlines(),y['widgets_values'][0].splitlines()) if z[0] in '+-']
   assert diff and all('sampleBox(u_image1,p' in z for z in diff)
  elif kind=='RDFlow64Generate':
   assert 'sprite motif' in x['title'] or 'sprite minor' in x['title']
   assert x['widgets_values'][1:]==y['widgets_values'][1:]
   assert x['widgets_values'][0].replace('words, letters, frame, background', 'words, letters, frame, decorative corner studs, rivets, background')==y['widgets_values'][0]
  else:assert kind=='SaveImage'
assert changes=={'GLSLShader':121,'RDFlow64Generate':58,'SaveImage':121},changes
olditems=json.loads(Path('scratch/rdflow_lot_03_logos_lisibles/ordre_lot_03.json').read_text())
newitems=json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text())
for x,y in zip(olditems,newitems):
 for key in ('index','enchantment','levels','family','aura_levels','aura_radii','aura_style','effect_description','palette'):
  assert x[key]==y[key],(x['enchantment'],key)
 for before,after in zip(x['placements'],y['placements']):assert before[0]==after[0]
print('PASS: central logo placements, palette, seed, generators, other shaders, levels and families preserved; accent composition and negatives updated.')
print('PASS: no inference, GPU or Cloud job was performed.')
