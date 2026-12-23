"""Compare the revision to the previous lot 3 without rendering images."""
from pathlib import Path
import collections,difflib,json
old=json.loads(Path('deliverables/rdflow_lot_03_full/workflow_lot_03_30_enchantements.json').read_text())
new=json.loads(Path('deliverables/rdflow_lot_03_logos_lisibles_full/workflow_lot_03_30_enchantements.json').read_text())
a={n['id']:n for n in old['nodes']};b={n['id']:n for n in new['nodes']}
assert a.keys()==b.keys() and old['links']==new['links'] and old['groups']==new['groups']
changes=collections.Counter()
for i in a:
 x,y=a[i],b[i];assert x['type']==y['type'] and x['title']==y['title']
 if x.get('widgets_values')!=y.get('widgets_values'):
  kind=x['type'];changes[kind]+=1
  if kind=='GLSLShader':
   diff=[z for z in difflib.ndiff(x['widgets_values'][0].splitlines(),y['widgets_values'][0].splitlines()) if z[0] in '+-']
   assert diff
   if 'aura derrière et ombres finales' in x['title']:
    assert all('vec3 c=u_int0' in line for line in diff)
   else:
    assert ('tree_felling' in x['title'] or 'lumberjack' in x['title']) and 'composition couverture et livre' in x['title']
    assert all('if(u_int4!=16777216)' in line for line in diff)
  else:assert kind in ('PrimitiveInt','RDFlow64Generate','SaveImage')
assert changes['RDFlow64Generate']==64 and changes['SaveImage']==121
old_items=json.loads(Path('scratch/rdflow_lot_03/ordre_lot_03.json').read_text());new_items=json.loads(Path('scratch/rdflow_lot_03_logos_lisibles/ordre_lot_03.json').read_text())
for x,y in zip(old_items,new_items):
 for key in ('index','enchantment','levels','family','placements','aura_levels','aura_radii','aura_style','effect_description'):
  assert x[key]==y[key],(x['enchantment'],key)
for name,words in [('lone_wolf',['white wolf head','front','no body']),('blaze_sanctuary',['Minecraft Blaze','front-facing','no body'])]:
 e=next(e for e in new_items if e['enchantment']==name)
 assert all(s in e['central_prompt'] for s in words)
assert next(e for e in new_items if e['enchantment']=='lone_wolf')['palette'][-1]=='#F3F7F7'
assert next(e for e in new_items if e['enchantment']=='blaze_sanctuary')['palette'][-1]=='#FFD64D'
print('PASS: graph and levels, placements, masks, family assignments and aura progression retained; aura fallback colors, tree tint, prompts and output prefixes updated:',dict(changes))
print('PASS: prompts and palettes explicitly request front-facing white wolf and golden Minecraft Blaze heads.')
print('NOT TESTED: actual RD Flow adherence, appearance after projection, or Comfy Cloud.')
