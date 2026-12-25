#!/usr/bin/env python3
"""Checks file structure and shader edits, not model or GPU output."""
from pathlib import Path
import collections,csv,json,re,zipfile
from designs import DESIGNS
src=Path('source');root=Path('deliverables');out=root/'rdflow_lots_03_04_symboles_precis';plan={e['index']:e for e in json.load(open('plan.json'))['records'][60:120]}
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));assert len(rows)==60 and [int(r['index']) for r in rows]==list(range(61,121)) and len({r['choix'] for r in rows})==60
assert all(r['limite'] and r['nouveau_sujet'] for r in rows)
assert len(DESIGNS)==58
for k,(subject,minor,choice,lim) in DESIGNS.items():
 assert len(subject)>45 and len(minor)>15 and choice and lim

def graph(w):
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(ls)==len(w['links']);assert max(ns)==w['last_node_id'] and max(ls)==w['last_link_id']
 for lid,a,ss,b,ds,typ in ls.values():assert ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'] and lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 for n in ns.values():
  for i in n.get('inputs',[]):
   if i.get('link') is not None:assert i['link'] in ls and ls[i['link']][3]==n['id']
  for o in n.get('outputs',[]):
   for lid in o.get('links') or []:assert lid in ls and ls[lid][1]==n['id']
 return ns,ls
def prev(n,key,ns,ls):
 i=next(i for i in n['inputs'] if i['name']==key);return ns[ls[i['link']][1]] if i.get('link') is not None else None
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
levels=collections.Counter();aura=collections.Counter();main={};minor={};changed=collections.Counter()
for p in sorted(src.glob('lot_0[34]/*.json')):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ons,ols=graph(old);ns,ls=graph(new)
 assert old['links']==new['links'] and len(ns)==len(ons) and estimate(old)==estimate(new)<=850
 for n in ns.values():
  oldn=ons[n['id']]
  if n==oldn:continue
  t=n.get('title','');m=re.match(r'^(\d{3})\s',t);assert m;ix=int(m[1]);assert ix in plan
  if n['type']=='RDFlow64Generate':
   assert ' — sprite motif ' in t
   k=89 if ix in (89,90) else 91 if ix in (91,92) else ix
   assert DESIGNS[k][0] in n['widgets_values'][0] and n['widgets_values_named']['caption']==n['widgets_values'][0]
   assert '16 by 16 grid' in n['widgets_values'][0] and n['widgets_values'][1:]==oldn['widgets_values'][1:]
   nd=dict(n['widgets_values_named']);od=dict(oldn['widgets_values_named']);del nd['caption'];del od['caption'];assert nd==od
   changed['generators']+=1
  elif n['type']=='GLSLShader':
   assert 'composition couverture et livre' in t
   a=oldn['widgets_values'][0];b=n['widgets_values'][0];expected,num=sat_re.subn('',a);assert num>=1 and b==expected and n['widgets_values_named']['fragment_shader']==b
   assert a[a.index('vec2 mapflat('):]==b[b.index('vec2 mapflat('):]
   assert 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b
   changed['compositions']+=1;changed['removed']+=num
  else:raise AssertionError((t,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);levels[(ix,lv)]+=1
  f=prev(n,'images',ns,ls);oldf=prev(ons[n['id']],'images',ons,ols);assert f==oldf
  b=prev(f,'images.image0',ns,ls);g=prev(prev(b,'images.image1',ns,ls),'images.image0',ns,ls);sm=prev(prev(b,'images.image2',ns,ls),'images.image0',ns,ls)
  assert sat_re.search(b['widgets_values'][0]) is None
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id']) and minor.setdefault(ix,(p.name,sm['id']))==(p.name,sm['id'])
  k=89 if ix in (89,90) else 91 if ix in (91,92) else ix
  assert DESIGNS[k][0] in g['widgets_values'][0] and DESIGNS[k][0]==rows[ix-61]['nouveau_sujet']
  flag=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',f['widgets_values'][0]);assert flag
  if int(flag[1]):aura[ix]+=1
assert changed=={'generators':58,'compositions':177,'removed':183},changed
assert len(levels)==sum(e['declared_max'] for e in plan.values())==205 and all(v==1 for v in levels.values())
for ix,e in plan.items():assert sorted(lv for i,lv in levels if i==ix)==list(range(1,e['declared_max']+1))
assert len(aura)==12 and sum(aura.values())==28
for fam in ((89,90),(91,92)):assert len({main[i] for i in fam})==len({minor[i] for i in fam})==1
for f in (src/'ressources').iterdir():assert f.read_bytes()==(out/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(root/'rdflow_lots_03_04_symboles_precis.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS 60 individual layouts, 58 shared generators, 205/205 outputs, 12 unchanged auras on 28 levels.')
print('PASS unchanged links, colors, sizes, RGBA resources, shadows, family topology, and ZIP; 183 secondary marks removed.')
print('NO RD FLOW, GPU, CLOUD OR GAME VISUAL TEST WAS PERFORMED.')
