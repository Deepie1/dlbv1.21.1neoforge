#!/usr/bin/env python3
from pathlib import Path
import copy,hashlib,json
old=Path('deliverables/retouche_6_zones_geometrie');new=Path('deliverables/retouche_6_zones_masques_guides')
a=json.loads((old/'workflow_100_livres_6_passes_geometrie.json').read_text());b=json.loads((new/'workflow_100_livres_masques_a_charger.json').read_text())
assert a['id']!=b['id'] and b['last_node_id']==a['last_node_id']+1
note=next(n for n in b['nodes'] if n['id']==b['last_node_id']);assert note['type']=='MarkdownNote' and not note['inputs'] and not note['outputs'];text=note['widgets_values'][0];assert note['widgets_values_named']['text']==text
x={n['id']:n for n in a['nodes']};y={n['id']:copy.deepcopy(n) for n in b['nodes'] if n['id']!=note['id']};assert set(x)==set(y)
ids=[975,978,981,984,987,990,993,5109,5112]
for i in ids:
 filename=x[i]['widgets_values'][0];assert (new/'masques'/filename).exists() and f'Nœud {i}' in text and f'`{filename}`' in text and str(i) in y[i]['title'] and filename in y[i]['title']
for i in [54,78]:assert str(i) in y[i]['title']
for i in ids+[54,78]:
 if 'title' in x[i]:y[i]['title']=x[i]['title']
 else:y[i].pop('title',None)
for i in [5109,5110,5112,5113]:y[i]['pos']=x[i]['pos']
assert x==y,'Unexpected change in computational nodes'
for k in a:
 if k not in ['id','last_node_id','nodes']:assert a[k]==b[k],k
for p in (old/'masques').iterdir():assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((new/'masques'/p.name).read_bytes()).digest()
print('OK: note lists all nine exact load nodes and matching existing mask PNGs; reference and original mask separately identified.')
print('OK: all links, node parameters, prompts, 600 samplers and mask bytes unchanged; only note, titles and four positions differ.')
