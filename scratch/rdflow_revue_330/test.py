#!/usr/bin/env python3
"""Check every exported graph against the previous revision. No inference or GPU execution."""
from pathlib import Path
import collections,copy,csv,json,re,zipfile
from designs import D
root=Path('deliverables');src=root/'rdflow_lots_01_11_lisibles';dst=root/'rdflow_lots_01_11_revue'
c=collections.Counter();seen=collections.Counter();prompts={};groups=collections.defaultdict(set)
for p in sorted(dst.glob('lot_*/*.json')):
 old=json.loads((src/p.parent.name/p.name).read_text());new=json.loads(p.read_text())
 assert old['links']==new['links'] and old['groups']==new['groups'] and old['last_node_id']==new['last_node_id'] and old['last_link_id']==new['last_link_id']
 before={n['id']:n for n in old['nodes']};ns={n['id']:n for n in new['nodes']};ls={l[0]:l for l in new['links']}
 assert before.keys()==ns.keys()
 def prev(n,k):
  inp=next((x for x in n.get('inputs',[]) if x['name']==k),None)
  return ns[ls[inp['link']][1]] if inp and inp.get('link') is not None else None
 for n in new['nodes']:
  b=before[n['id']];assert n['type']==b['type'] and n.get('title')==b.get('title')
  if n['type']=='RDFlow64Generate':
   assert n['widgets_values'][1:]==b['widgets_values'][1:]
   assert n.get('widgets_values_named',{}).get('caption',n['widgets_values'][0])==n['widgets_values'][0]
   if n['widgets_values'][0]!=b['widgets_values'][0]:
    ix=int(n['title'][:3]);assert ix in D and D[ix][0] in n['widgets_values'][0];c['new_prompts']+=1
  elif n['type']=='GLSLShader' and 'composition couverture et livre' in n.get('title',''):
   code=n['widgets_values'][0];original=b['widgets_values'][0]
   if code!=original:
    assert '0.75)*' in original and '0.20),0.0,1.0);' in code
    assert 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in code
    normalized=re.sub(r'if\(u_int4!=16777216\)\{float l=dot\(motif\.rgb,vec3\(0\.2126,0\.7152,0\.0722\)\);motif\.rgb=clamp\(mix\(motif\.rgb,colorInt\(u_int4\)\*\(0\.32\+0\.95\*l\),0\.75\)\*[0-9.]+,0\.0,1\.0\);\}', 'TINT',original)
    normalized=re.sub(r'o\.rgb=clamp\(o\.rgb\*[0-9.]+,0\.0,1\.0\);','BRIGHTNESS',normalized)
    normalized2=code.replace('if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.20),0.0,1.0);}', 'TINT').replace('o.rgb=clamp(o.rgb*1.00000,0.0,1.0);','BRIGHTNESS')
    assert normalized==normalized2;c['tint_shaders']+=1
   if n.get('widgets_values_named') is not None:assert n['widgets_values_named']['fragment_shader']==code
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in n.get('title',''):
   assert n['widgets_values'][0]==b['widgets_values'][0];assert 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in n['widgets_values'][0];c['auras_unchanged']+=1
  else:assert n.get('widgets_values')==b.get('widgets_values'),n.get('title')
  if n['type']=='SaveImage':
   ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));seen[(ix,lv)]+=1;c['saves']+=1
   final=prev(n,'images');book=prev(final,'images.image0');norm=prev(book,'images.image1');gen=prev(norm,'images.image0');assert gen['type']=='RDFlow64Generate'
   groups[gen['title']].add(ix);prompts[ix]=gen['widgets_values'][0]
 for lid,a,ss,b,ds,typ in ls.values():
  assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type']
  assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 c['parts']+=1
assert c=={'new_prompts':97,'tint_shaders':174,'auras_unchanged':1105,'saves':1105,'parts':26},c
assert len(prompts)==330 and all(v==1 for v in seen.values())
for g in groups.values():
 if len(g)>1:assert len({prompts[i] for i in g})==1
assert D[1][0] in prompts[1] and D[12][0] in prompts[12] and D[55][0] in prompts[55] and D[220][0] in prompts[220] and D[328][0] in prompts[328]
assert 'red-orange U-turn' in prompts[202] and 'LEFT' in prompts[202]
with (dst/'REVUE_330.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==330 and sum(r['decision']=='redessiné' for r in rows)==105 and all(r['effet_source'] and r['symbole_avant'] and r['symbole_apres'] for r in rows)
with zipfile.ZipFile(root/'rdflow_lots_01_11_revue.zip') as z:
 assert z.testzip() is None
 assert set(z.namelist())=={f.relative_to(dst).as_posix() for f in dst.rglob('*') if f.is_file()}
 for f in dst.rglob('*'):
  if f.is_file():assert z.read(f.relative_to(dst).as_posix())==f.read_bytes()
print('PASS',dict(c),'330 entries, family generator identity, all graph links and archive content.')
print('NOT TESTED: actual RD Flow output, GPU rendering, Cloud execution, resource mapping, visual quality or cost.')
