#!/usr/bin/env python3
"""Static consistency checks. Not RD, GPU, Cloud, or game execution."""
from pathlib import Path
import collections,csv,json,re,zipfile,runpy,contextlib,io
from designs import DESIGNS,COLORS,AURAS,HEARTS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source');out=Path('deliverables/rdflow_lots_05_06_symboles_precis')
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')))
assert len(rows)==60 and [int(r['index']) for r in rows]==list(range(121,181))
assert all(r['choix'] and r['limite'] and r['motif_prompt'] and r['aura'] for r in rows)
assert len({r['choix'] for r in rows})==60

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
canon=lambda i:136 if i==137 else 149 if i==150 else 160 if i==161 else 171 if i in HEARTS else i
levels=collections.Counter();aura=collections.Counter();main={};gen={};stats=collections.Counter();heart_settings=[]
for p in sorted(src.glob('lot_0[56]/*.json')):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ons,ols=graph(old);ns,ls=graph(new);assert old['links']==new['links'] and len(ns)==len(ons)
 for n in ns.values():
  oldn=ons[n['id']];t=n.get('title','');m=re.match(r'^(\d{3})\s',t);ix=int(m[1]) if m else None
  if n==oldn:continue
  assert ix in plan,(n['id'],t)
  if n['type']=='RDFlow64Generate':
   assert n['widgets_values'][1:]==oldn['widgets_values'][1:] and n['widgets_values_named']['caption']==n['widgets_values'][0]
   if ' — sprite motif ' in t:
    assert DESIGNS[canon(ix)][0] in n['widgets_values'][0];stats['motif']+=1
    if ix in HEARTS:heart_settings.append(n['widgets_values'][1:])
   elif (str(p),n['id']) in [e.get('auranode') for e in inv.values()]:
    assert AURAS[ix][1] in n['widgets_values'][0] and AURAS[ix][0] in n['widgets_values'][0];stats['aura']+=1
   else:raise AssertionError((ix,t))
  elif n['type']=='PrimitiveInt':
   assert ix in COLORS and 'couleur bandeau' in t and n['widgets_values'][0]==int(COLORS[ix][0][1:],16) and n['widgets_values'][1:]==oldn['widgets_values'][1:];stats['fil']+=1
   assert cr(inv[ix]['cover'],n['widgets_values'][0])>=cr(inv[ix]['cover'],inv[ix]['band']) and cr(inv[ix]['cover'],n['widgets_values'][0])>=3.5
  elif n['type']=='GLSLShader':
   assert 'composition couverture et livre' in t
   a=oldn['widgets_values'][0];b=n['widgets_values'][0];expected,num=sat_re.subn('',a);assert n['widgets_values_named']['fragment_shader']==b
   if ix in HEARTS:
    assert 'ivec2 cell=ivec2' in b and 'if(v.a>0.5)' in b and num>=0;stats['coeurs']+=1
   else:assert b==expected and num>=1
   assert a[a.index('vec2 mapflat('):]==b[b.index('vec2 mapflat('):] and 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b
   stats['compositions']+=bool(num);stats['satellites']+=num
  else:raise AssertionError((t,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);levels[(ix,lv)]+=1
  final=prev(n,'images',ns,ls);assert final==prev(ons[n['id']],'images',ons,ols) # all aura, fade and shadow code unchanged
  book=prev(final,'images.image0',ns,ls);g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls)
  assert sat_re.search(book['widgets_values'][0]) is None and DESIGNS[canon(ix)][0] in g['widgets_values'][0]
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id'])
  flag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);assert flag
  if int(flag[1]):aura[ix]+=1
assert stats=={'motif':57,'aura':23,'fil':55,'coeurs':21,'compositions':109,'satellites':287},stats
assert len(levels)==sum(e['declared_max'] for e in plan.values())==167 and all(v==1 for v in levels.values())
for ix,e in plan.items():assert sorted(lv for i,lv in levels if i==ix)==list(range(1,e['declared_max']+1))
assert set(aura)==set(AURAS) and sum(aura.values())==61
assert all(aura[i]==len(inv[i]['aura']) for i in aura)
for fam in ((136,137),(149,150),(160,161)):assert len({main[i] for i in fam})==1
assert len(heart_settings)==7 and all(x==heart_settings[0] for x in heart_settings)
for f in (src/'ressources').iterdir():assert f.read_bytes()==(out/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(out.parent/(out.name+'.zip')) as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS',dict(stats),'167 outputs, 23 auras (61 levels), unchanged graph, sizes, aura shaders, shadows, family topology and resources; ZIP verified.')
print('PASS seven heart generators share parameters and captions, remain separate; no visual guarantee.')
print('NO RD FLOW, GPU, CLOUD OR GAME VISUAL TEST WAS PERFORMED.')
