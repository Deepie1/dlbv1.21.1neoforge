#!/usr/bin/env python3
"""Checks graph and prompt structure only; no model inference or GPU execution."""
from pathlib import Path
import collections,csv,json,re,zipfile
from designs import DESIGNS
src=Path('deliverables/rdflow_lots_01_02_soin_vert');root=Path('deliverables');out=root/'rdflow_lots_01_02_symboles_precis'
plan={e['index']:e for e in json.load(open('scratch/rdflow_boucles_precieuses/plan_global_449.json'))['records'][:60]}
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));assert len(rows)==60 and [int(r['index']) for r in rows]==list(range(1,61)) and len({r['choix'] for r in rows})==60
assert all(r['limite'] and r['nouveau_sujet'] for r in rows) and len(DESIGNS)==42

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
 i=next(x for x in n['inputs'] if x['name']==key);return ns[ls[i['link']][1]] if i.get('link') is not None else None
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
levels=collections.Counter();auras=collections.defaultdict(set);main={};minor={};changed=collections.Counter();blood_full=None;blood_nodes=None
for p in sorted(src.glob('lot_0[12]/*.json')):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ons,ols=graph(old);ns,ls=graph(new)
 assert old['links']==new['links'] and len(ns)==len(ons) and estimate(old)==estimate(new)<=850
 for n in ns.values():
  oldn=ons[n['id']]
  if n==oldn:continue
  title=n.get('title','');m=re.match(r'^(\d{3})\s',title);assert m;ix=int(m[1]);assert ix in plan
  if n['type']=='RDFlow64Generate':
   assert ' — sprite motif ' in title and ix in DESIGNS and DESIGNS[ix][0] in n['widgets_values'][0]
   assert n['widgets_values_named']['caption']==n['widgets_values'][0] and '16 by 16 grid' in n['widgets_values'][0] and n['widgets_values'][1:]==oldn['widgets_values'][1:]
   a=dict(n['widgets_values_named']);b=dict(oldn['widgets_values_named']);del a['caption'];del b['caption'];assert a==b;changed['generators']+=1
  elif n['type']=='GLSLShader':
   assert 'composition couverture et livre' in title;a=oldn['widgets_values'][0];b=n['widgets_values'][0];expected,num=sat_re.subn('',a)
   assert num>=1 and b==expected and n['widgets_values_named']['fragment_shader']==b and a[a.index('vec2 mapflat('):]==b[b.index('vec2 mapflat('):]
   assert 'float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)' in b
   changed['compositions']+=1;changed['removed']+=num
  else:raise AssertionError((title,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);levels[(ix,lv)]+=1
  final=prev(n,'images',ns,ls);oldf=prev(ons[n['id']],'images',ons,ols);assert final==oldf
  book=prev(final,'images.image0',ns,ls);g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);sm=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  assert sat_re.search(book['widgets_values'][0]) is None
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id']) and minor.setdefault(ix,(p.name,sm['id']))==(p.name,sm['id'])
  assert rows[ix-1]['nouveau_sujet'] in g['widgets_values'][0]
  cover=prev(book,'ints.u_int0',ns,ls)['widgets_values'][0];band=prev(book,'ints.u_int1',ns,ls)['widgets_values'][0]
  assert cover==int(rows[ix-1]['couverture'][1:],16) and band==int(rows[ix-1]['ruban'][1:],16)
  m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);assert m
  if int(m[1]):auras[ix].add(lv)
  if ix==35:
   assert cover==int('C5F2C8',16) and band==int('FAFFFA',16)
   assert 'bright-green healing plus sign' in g['widgets_values'][0] and 'No other symbol' in g['widgets_values'][0]
   assert g['widgets_values'][-1]=='#11753B, #3DCB6F, #E9FFEE'
   if int(m[1]):assert 'healing plus signs' in prev(final,'images.image1',ns,ls)['widgets_values'][0].lower()
 if p.name=='lot_02_partie_01.json':blood_full=new;blood_nodes=ns
assert changed=={'generators':42,'compositions':229,'removed':229},changed
assert len(levels)==321 and all(v==1 for v in levels.values()) and sum(e['declared_max'] for e in plan.values())==441
missing={18:25,19:15,20:20,21:100}
for ix,e in plan.items():assert sorted(lv for i,lv in levels if i==ix)==list(range(1,(10 if ix in missing else e['declared_max'])+1))
assert len(auras)==27 and sum(map(len,auras.values()))==89 and auras[35]==set(range(5,11))
for fam in ((15,16,17,18,19,20,21),(22,23,24),(31,32,33),(37,38),(39,40),(41,42,43),(44,45,46),(47,48),(55,56)):
 assert len({main[i] for i in fam})==len({minor[i] for i in fam})==1
# Standalone must be the actual transitive upstream closure of the updated full workflow.
solo=json.loads((out/'correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json').read_text());sn,sl=graph(solo);fn,fl=graph(blood_full)
saves=[n['id'] for n in fn.values() if n['type']=='SaveImage' and n['title'].startswith('035 blood_transfusion ')];assert len(saves)==10;keep=set(saves);stack=list(saves)
while stack:
 for port in fn[stack.pop()].get('inputs',[]):
  if port.get('link') is not None:
   origin=fl[port['link']][1]
   if origin not in keep:keep.add(origin);stack.append(origin)
assert set(sn)==keep and {tuple(l) for l in solo['links']}=={tuple(l) for l in blood_full['links'] if l[1] in keep and l[3] in keep}
for i,n in sn.items():
 b=fn[i];assert n.get('widgets_values')==b.get('widgets_values') and n.get('widgets_values_named')==b.get('widgets_values_named') and n.get('inputs')==b.get('inputs')
assert estimate(solo)<=850 and sum(n['type']=='SaveImage' for n in sn.values())==10
for f in (src/'ressources').iterdir():assert f.read_bytes()==(out/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(root/'rdflow_lots_01_02_symboles_precis.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS 60 decisions; 42 shared generators; 321/441 levels; 27 unchanged auras / 89 active levels.')
print('PASS graph links, green/white Blood Transfusion and isolated dependency closure, shared bases, unchanged shadows, and ZIP.')
print('NOT TESTED: RD inference, GPU, Cloud, Minecraft, icon legibility or perceptual contrast.')
