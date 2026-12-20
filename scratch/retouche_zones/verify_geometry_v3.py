#!/usr/bin/env python3
from pathlib import Path
import copy,hashlib,json,re
oldroot=Path('deliverables/retouche_6_zones_effets_progressifs');root=Path('deliverables/retouche_6_zones_geometrie')
a=json.loads((oldroot/'workflow_100_livres_6_passes_effets_progressifs.json').read_text());b=json.loads((root/'workflow_100_livres_6_passes_geometrie.json').read_text());old={x['id']:x for x in a['nodes']};new={x['id']:x for x in b['nodes']};guides=json.loads((root/'instructions_geometrie_en.json').read_text())
assert len(old)==len(new)==5084 and set(old)==set(new)
for k in a:
 if k not in ('id','nodes'):assert a[k]==b[k],k
assert a['id']!=b['id'] and len(guides)==6
count={i:0 for i in range(1,7)}
for i in old:
 x=copy.deepcopy(old[i]);y=copy.deepcopy(new[i]);m=re.fullmatch(r'Retouche (\d{3}) — consigne zone (\d{2})',x.get('title',''))
 if m:
  stage=int(m.group(2));suffix='\n\n'+guides[str(stage)]
  assert y['widgets_values'][1]==x['widgets_values'][1]+suffix and y['widgets_values_named']['string_b']==x['widgets_values_named']['string_b']+suffix
  y['widgets_values'][1]=x['widgets_values'][1];y['widgets_values_named']['string_b']=x['widgets_values_named']['string_b'];count[stage]+=1
 elif i==973:
  assert y['widgets_values'][0].startswith(x['widgets_values'][0])
  y['widgets_values']=x['widgets_values'];y['widgets_values_named']=x['widgets_values_named'];y['title']=x['title']
 assert x==y,('unexpected change',i)
assert count=={i:100 for i in range(1,7)}
for p in (oldroot/'masques').iterdir():
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((root/'masques'/p.name).read_bytes()).digest()
assert (root/'profils_effets_100.json').read_bytes()==(oldroot/'profils_effets_100.json').read_bytes()
# Reuse independent six-pass, source-reference, masking, and effect-gate tests.
s=Path('scratch/retouche_zones/verify_effects_v2.py').read_text().replace("R=Path('deliverables/retouche_6_zones_effets_progressifs')","R=Path('deliverables/retouche_6_zones_geometrie')").replace("'workflow_100_livres_6_passes_effets_progressifs.json'","'workflow_100_livres_6_passes_geometrie.json'")
exec(compile(s,'verify_effects_v2.py','exec'),{})
print('OK: geometrical descriptions are appended to all 600 zone-specific instructions; existing content, masks, settings, links and 100 original prompts unchanged.')
print('NOTE: text describes a projected reference, not an actual 3D model; no runtime or visual result was tested.')
