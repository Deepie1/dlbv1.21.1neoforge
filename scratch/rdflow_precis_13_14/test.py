#!/usr/bin/env python3
"""Static verification only: no RD, WebGL/GPU, game, or Cloud execution."""
from pathlib import Path
import collections,csv,json,re,zipfile,runpy,contextlib,io
from designs import DESIGNS,COLORS,AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
canon=lambda i:{}.get(i,i)
families=()
src=Path('source');out=Path('deliverables/rdflow_lots_13_14_revue_complete')
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));assert len(rows)==60 and [int(r['index']) for r in rows]==list(range(361,421));assert all(r['mecanique_source'] and r['motif_avant_prompt'] and r['motif_apres_prompt'] and r['choix'] and r['limite'] and r['aura_avant_prompt'] and r['aura_apres_prompt'] for r in rows)
assert len({r['choix'] for r in rows})==60 and len(AURAS)==58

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
def widen(code):
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m;r=int(m[1]);nr=max(5,r)
 if r==0 or 'int distanceBook(' not in code or nr==r:return code,0
 for a,b in [(f'if(d<={r} && d<best',f'if(d<={nr} && d<best'),(f'if(dist>0 && dist<={r} &&',f'if(dist>0 && dist<={nr} &&'),(f'float reach=float({r}+1-dist)/float({r}+1);',f'float reach=float({nr}+1-dist)/float({nr}+1);')]:
  assert code.count(a)==1;code=code.replace(a,b)
 return code,1
levels=collections.Counter();aura=collections.Counter();stats=collections.Counter();main={};minor={};norm={}
for p in sorted([*src.glob('lot_13/lot_13_partie_*.json'),*src.glob('lot_14/lot_14_partie_*.json')]):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ons,ols=graph(old);ns,ls=graph(new);assert old['links']==new['links'] and len(ns)==len(ons)
 for n in ns.values():
  oldn=ons[n['id']];t=n.get('title','');m=re.match(r'^(\d{3})\s',t);ix=int(m[1]) if m else None
  if n==oldn:continue
  assert ix in plan,(n['id'],t)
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
   else:
    assert 'aura derrière et ombres finales' in t;expected,count=widen(a);assert count==1 and b==expected;stats['elargies']+=1
    assert 'smoothstep(2.0,9.0,edgeDistance)' in b and 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in b and 'result.rgb*=1.0-castShadow.r;' in b and 'float target=min(1.0,coverLight+0.26);' in b
  else:raise AssertionError((t,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);levels[(ix,lv)]+=1
  final=prev(n,'images',ns,ls);oldfinal=prev(ons[n['id']],'images',ons,ols);b=prev(final,'images.image0',ns,ls);g=prev(prev(b,'images.image1',ns,ls),'images.image0',ns,ls)
  assert sat_re.search(b['widgets_values'][0]) is None and 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b['widgets_values'][0] and DESIGNS[canon(ix)][0] in g['widgets_values'][0] and rows[ix-361]['motif_avant_prompt']==ons[g['id']]['widgets_values'][0] and rows[ix-361]['motif_apres_prompt']==g['widgets_values'][0]
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id'])
  small=prev(prev(b,'images.image2',ns,ls),'images.image0',ns,ls);assert minor.setdefault(ix,(p.name,small['id']))==(p.name,small['id'])
  flag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);oflag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',oldfinal['widgets_values'][0]);assert flag and oflag and flag[1]==oflag[1]
  if int(flag[1]):
   if ix>=361: assert final['widgets_values'][0]==oldfinal['widgets_values'][0] and 'if(true)' in final['widgets_values'][0] and 'int distanceBook(' not in final['widgets_values'][0]
   assert 'smoothstep(2.0,9.0,edgeDistance)' in final['widgets_values'][0] and 'coverLight+0.26' in final['widgets_values'][0] and 'coverLight-0.26' in final['widgets_values'][0] and 'v.a*edgeFade' in final['widgets_values'][0]
   aura[ix]+=1;agen=prev(final,'images.image1',ns,ls);oldagen=prev(oldfinal,'images.image1',ons,ols);assert agen['widgets_values'][0]==rows[ix-361]['aura_apres_prompt'] and oldagen['widgets_values'][0]==rows[ix-361]['aura_avant_prompt']



assert 'brain' in DESIGNS[362][0].lower() and 'light rays' in DESIGNS[362][0].lower() and 'BRAIN ITSELF' in DESIGNS[362][0]
assert not inv[362]['aura'] and not inv[375]['aura']
assert 'eye' in DESIGNS[363][0].lower() and 'No shield, cross or liquid' in DESIGNS[363][0]
assert 'No shield, cross, droplet or liquid' in AURAS[363][1]
assert stats=={'motif':60,'aura':58,'fil':54,'compositions':171,'satellites':455},stats
assert len(levels)==sum(e['declared_max'] for e in plan.values())==171 and all(v==1 for v in levels.values())
for ix,e in plan.items():assert sorted(lv for i,lv in levels if i==ix)==list(range(1,e['declared_max']+1))
assert set(aura)==set(AURAS) and sum(aura.values())==141 and all(aura[i]==len(inv[i]['aura']) for i in aura)
assert len(set(main.values()))==60
for fam in families:assert len({main[i] for i in fam})==1 and len({minor[i] for i in fam})==1
for f in (src/'ressources').iterdir():assert f.read_bytes()==(out/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(out.parent/(out.name+'.zip')) as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS',dict(stats),'171 outputs, 58 auras (141 levels), 60 distinct base generators, exact graph, unchanged aura activation, contrasts, shadows and ZIP.')
print('NO RD FLOW, GPU, CLOUD OR GAME VISUAL TEST WAS PERFORMED.')
