#!/usr/bin/env python3
"""Static verification only: no RD, WebGL/GPU, game, or Cloud execution."""
from pathlib import Path
import collections,csv,json,re,zipfile,runpy,contextlib,io,copy
from designs import DESIGNS,COLORS,AURAS,FISH,TRIDENT,WINGS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
canon=lambda i:{}.get(i,i)
families=()
src=Path('source');out=Path('deliverables/rdflow_lot_15_revue_complete')
rows=list(csv.DictReader((out/'REVUE_29.csv').open(encoding='utf8',newline='')));assert len(rows)==29 and [int(r['index']) for r in rows]==list(range(421,450));assert all(r['mecanique_source'] and r['motif_avant_prompt'] and r['motif_apres_prompt'] and r['choix'] and r['limite'] and r['aura_avant_prompt'] and r['aura_apres_prompt'] for r in rows)
assert len({r['choix'] for r in rows})==29 and len(AURAS)==29

def graph(w):
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(ls)==len(w['links']);assert max(ns)==w['last_node_id'] and max(ls)==w['last_link_id']
 for lid,a,ss,b,ds,typ in ls.values():assert ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'] and lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 for n in ns.values():
  for x in n.get('inputs',[]):
   if x.get('link') is not None:assert x['link'] in ls and ls[x['link']][3]==n['id']
  for x in n.get('outputs',[]):
   for lid in x.get('links') or []:assert lid in ls and ls[lid][1]==n['id']
 return ns,ls
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
levels=collections.Counter();aura=collections.Counter();stats=collections.Counter();main={};minor={};norm={}
for p in sorted(src.glob('lot_15/lot_15_partie_*.json')):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ons,ols=graph(old);ns,ls=graph(new);assert old['links']==new['links'] and len(ns)==len(ons)
 for n in ns.values():
  oldn=ons[n['id']];t=n.get('title','');m=re.match(r'^(\d{3})\s',t);ix=int(m[1]) if m else None
  if n==oldn:continue
  assert ix in plan,(n['id'],t)
  # Every node field other than the explicitly edited widget must be identical.
  check=copy.deepcopy(n);assert check['widgets_values'][1:]==oldn['widgets_values'][1:]
  check['widgets_values'][0]=oldn['widgets_values'][0]
  if n['type'] in ('RDFlow64Generate','GLSLShader') and check.get('widgets_values_named') is not None:
   key='caption' if n['type']=='RDFlow64Generate' else 'fragment_shader'
   check['widgets_values_named'][key]=oldn['widgets_values_named'][key]
  assert check==oldn,(n['id'],t,'unexpected node mutation')
  if n['type']=='RDFlow64Generate':
   assert n['widgets_values'][1:]==oldn['widgets_values'][1:] and n['widgets_values_named']['caption']==n['widgets_values'][0]
   if ' — sprite motif ' in t:assert DESIGNS[canon(ix)][0] in n['widgets_values'][0];stats['motif']+=1
   elif (str(p),n['id']) in [e.get('auranode') for e in inv.values()]:assert AURAS[ix][1] in n['widgets_values'][0] and AURAS[ix][0] in n['widgets_values'][0];stats['aura']+=1
   else:raise AssertionError((ix,t))
  elif n['type']=='PrimitiveInt':
   assert ix in COLORS and 'couleur bandeau' in t and n['widgets_values'][0]==int(COLORS[ix][0][1:],16) and n['widgets_values'][1:]==oldn['widgets_values'][1:];stats['fil']+=1
   assert cr(inv[ix]['cover'],n['widgets_values'][0])>=cr(inv[ix]['cover'],inv[ix]['band']) and cr(inv[ix]['cover'],n['widgets_values'][0])>=3.5
  elif n['type']=='GLSLShader':
   a=oldn['widgets_values'][0];b=n['widgets_values'][0];assert n['widgets_values_named']['fragment_shader']==b
   if 'composition couverture et livre' in t:
    expected,num=sat_re.subn('',a);assert b==expected and num>=1;assert a[a.index('vec2 mapflat('):]==b[b.index('vec2 mapflat('):]
    assert 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b;stats['compositions']+=1;stats['satellites']+=num
   else:raise AssertionError(('aura shader unexpectedly changed',t))
  else:raise AssertionError((t,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);levels[(ix,lv)]+=1
  final=prev(n,'images',ns,ls);oldfinal=prev(ons[n['id']],'images',ons,ols);b=prev(final,'images.image0',ns,ls);g=prev(prev(b,'images.image1',ns,ls),'images.image0',ns,ls)
  assert sat_re.search(b['widgets_values'][0]) is None and 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b['widgets_values'][0] and DESIGNS[canon(ix)][0] in g['widgets_values'][0] and rows[ix-421]['motif_avant_prompt']==ons[g['id']]['widgets_values'][0] and rows[ix-421]['motif_apres_prompt']==g['widgets_values'][0]
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id'])
  small=prev(prev(b,'images.image2',ns,ls),'images.image0',ns,ls);assert minor.setdefault(ix,(p.name,small['id']))==(p.name,small['id'])
  flag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);oflag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',oldfinal['widgets_values'][0]);assert flag and oflag and flag[1]==oflag[1]
  if int(flag[1]):
   if ix>=421: assert final['widgets_values'][0]==oldfinal['widgets_values'][0] and 'if(true)' in final['widgets_values'][0] and 'int distanceBook(' not in final['widgets_values'][0]
   assert 'smoothstep(2.0,9.0,edgeDistance)' in final['widgets_values'][0] and 'coverLight+0.26' in final['widgets_values'][0] and 'coverLight-0.26' in final['widgets_values'][0] and 'v.a*edgeFade' in final['widgets_values'][0]
   aura[ix]+=1;agen=prev(final,'images.image1',ns,ls);oldagen=prev(oldfinal,'images.image1',ons,ols);assert agen['widgets_values'][0]==rows[ix-421]['aura_apres_prompt'] and oldagen['widgets_values'][0]==rows[ix-421]['aura_avant_prompt']



# Verify the common textual base but do not claim that separate generators yield identical pixels.
assert all(DESIGNS[i][0].startswith(FISH) for i in range(421,425))
assert all(DESIGNS[i][0].startswith(TRIDENT) for i in range(425,440))
assert all(DESIGNS[i][0].startswith(WINGS) for i in range(440,450))
assert len({x[0] for x in COLORS.values()})>=10
assert 'LEFT' in DESIGNS[430][0] and 'INWARD' in DESIGNS[431][0]
assert stats=={'motif':29,'aura':29,'fil':29,'compositions':83,'satellites':221},stats
assert len(levels)==sum(e['declared_max'] for e in plan.values())==83 and all(v==1 for v in levels.values())
for ix,e in plan.items():assert sorted(lv for i,lv in levels if i==ix)==list(range(1,e['declared_max']+1))
assert set(aura)==set(AURAS) and sum(aura.values())==83 and all(aura[i]==len(inv[i]['aura']) for i in aura)
assert len(set(main.values()))==29
for fam in families:assert len({main[i] for i in fam})==1 and len({minor[i] for i in fam})==1
for f in (src/'ressources').iterdir():assert f.read_bytes()==(out/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(out.parent/(out.name+'.zip')) as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS',dict(stats),'83 outputs, 29 auras (83 levels), 29 distinct base generators, exact graph, unchanged aura activation, contrasts, shadows and ZIP.')
print('NO RD FLOW, GPU, CLOUD OR GAME VISUAL TEST WAS PERFORMED.')
