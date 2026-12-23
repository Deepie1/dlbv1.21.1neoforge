#!/usr/bin/env python3
"""Carry the latest lot 5 forward and protect its ribbon/page shadows."""
from pathlib import Path
import json,uuid
src=Path('deliverables/rdflow_boucles_precieuses/lot_05');dest=Path('deliverables/rdflow_lots_harmonises')
oldc='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,0.0,0.0,1.0);'
newc='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);'
for f in sorted(src.glob('lot_05_partie_*.json')):
 w=json.loads(f.read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-harmonise-lot5-shadow-v1-'+w['id']))
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='RDFlow64Generate' and ('sprite motif' in title or 'sprite minor' in title):
   prefix='Native 64 by 64 pixel art with crisp square stepped pixels. '
   n['widgets_values'][0]=prefix+n['widgets_values'][0]
   if n.get('widgets_values_named') is not None:n['widgets_values_named']['caption']=n['widgets_values'][0]
  if n['type']!='GLSLShader':continue
  code=n['widgets_values'][0]
  if 'composition couverture et livre' in title:
   assert code.count(oldc)==1;code=code.replace(oldc,newc)
  elif 'aura derrière et ombres finales' in title:
   a='if(bookAlpha>0.5){result.rgb*=1.0-masks.g*';b='if(bookAlpha>0.5){if(castShadow.g<0.5 && masks.r<0.5)result.rgb*=1.0-masks.g*'
   assert code.count(a)==1;code=code.replace(a,b)
  else:continue
  n['widgets_values'][0]=code
  if n.get('widgets_values_named') is not None:n['widgets_values_named']['fragment_shader']=code
 (dest/f.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 print('updated',f.name)

# Keep human-readable manifest and semantic tests synchronized with changed prompts.
items=json.loads(Path('scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json').read_text())
for e in items:
 for key in ('central_prompt','minor_prompt'):
  e[key]='Native 64 by 64 pixel art with crisp square stepped pixels. '+e[key]
Path('scratch/rdflow_lots_harmonises/ordre_lot_05.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
