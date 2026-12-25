#!/usr/bin/env python3
"""Static checks only: no RD inference, GPU, Cloud or Minecraft execution."""
import collections,csv,json,re,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from designs import ICONS,AURAS
root=Path('deliverables');out=root/'rdflow_revue_lots_03_04';src=Path('source')
plan={e['index']:e for e in json.load(open('plan.json'))['records'][60:120]}
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));assert len(rows)==60 and [int(r['index']) for r in rows]==list(range(61,121))
assert sum(r['decision']=='corrigé' for r in rows)==50 and len({r['raison_et_correction'] for r in rows})==60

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
 p=next(i for i in n['inputs'] if i['name']==key);return ns[ls[p['link']][1]] if p.get('link') is not None else None
def sat(s):return len(re.findall(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\(',s))
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
counts=collections.Counter();aura_counts=collections.Counter();powers=collections.defaultdict(list);main={};minor={};bookcolors={};old_aura_levels=collections.defaultdict(set);new_aura_levels=collections.defaultdict(set);actual_changes=collections.Counter()
for p in sorted(src.glob('lot_0[34]/*.json')):
 old=json.loads(p.read_text());new=json.loads((out/p.parent.name/p.name).read_text());ns,ls=graph(new);ons,ols=graph(old);assert old['links']==new['links'] and len(ns)==len(ons) and estimate(old)==estimate(new)<=850
 for n in new['nodes']:
  b=ons[n['id']]
  if n==b:continue
  t=n.get('title','');m=re.match(r'^(\d{3})\s',t);assert m;ix=int(m.group(1));assert ix in plan
  if n['type']=='RDFlow64Generate':
   assert ' — sprite ' in t;assert n['widgets_values_named']['caption']==n['widgets_values'][0] and n['widgets_values_named']['palette']==n['widgets_values'][-1];actual_changes['RD']+=1
  elif n['type']=='PrimitiveInt':assert ix in (82,86,104,112) and (' — couleur couverture ' in t or ' — couleur bandeau ' in t);actual_changes['colors']+=1
  elif n['type']=='GLSLShader':
   a=b['widgets_values'][0];c=n['widgets_values'][0];assert n['widgets_values_named']['fragment_shader']==c
   if 'composition couverture et livre' in t:
    assert sat(c)==min(sat(a),2 if ix in (90,92) else 1) and sat(a)>sat(c)
    assert a[a.index('vec2 mapflat('):]==c[c.index('vec2 mapflat('):] and 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in c;actual_changes['book']+=1
   else:
    assert 'aura derrière et ombres finales' in t and a[a.index(' if(bookAlpha>0.5)'):]==c[c.index(' if(bookAlpha>0.5)'):]
    assert 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in c and 'coverLight+0.26' in c and 'v.a*edgeFade*' in c and 'distanceBook(' not in c and 'masks.b>0.5' not in c
    assert re.search(r'v\.a\*edgeFade\*reachFade\*(\d+\.\d+)',a).group(1)==re.search(r'v\.a\*edgeFade\*(\d+\.\d+)',c).group(1);actual_changes['aura']+=1
  else:raise AssertionError((t,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));counts[(ix,lv)]+=1
  f=prev(n,'images',ns,ls);book=prev(f,'images.image0',ns,ls);bfinal=prev(ons[n['id']],'images',ons,ols)
  flag=lambda c:int(re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',c).group(1))>0
  if flag(bfinal['widgets_values'][0]):old_aura_levels[ix].add(lv)
  if flag(f['widgets_values'][0]):new_aura_levels[ix].add(lv)
  assert sat(book['widgets_values'][0])<= (2 if ix in (90,92) else 1)
  g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);small=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  assert main.setdefault(ix,(p.name,g['id']))==(p.name,g['id']) and minor.setdefault(ix,(p.name,small['id']))==(p.name,small['id'])
  key=90 if ix in (89,90) else 91 if ix in (91,92) else ix
  if key in ICONS:assert ICONS[key][0] in g['widgets_values'][0] and ICONS[key][1] in small['widgets_values'][0]
  cover=prev(book,'ints.u_int0',ns,ls)['widgets_values'][0];band=prev(book,'ints.u_int1',ns,ls)['widgets_values'][0];r=rows[ix-61];assert cover==int(r['couverture_apres'][1:],16) and band==int(r['ruban_apres'][1:],16);bookcolors[ix]=cover
  if flag(f['widgets_values'][0]):
   aura_counts[ix]+=1;ag=prev(f,'images.image1',ns,ls);pal,shape,_=AURAS[ix];assert shape in ag['widgets_values'][0] and ag['widgets_values'][-1]==pal and ag['widgets_values_named']['palette']==pal
   assert prev(f,'ints.u_int0',ns,ls)['widgets_values'][0]==16777216
   assert prev(f,'ints.u_int1',ns,ls)['id']==prev(book,'ints.u_int0',ns,ls)['id']
   powers[ix].append((lv,float(re.search(r'v\.a\*edgeFade\*(\d+\.\d+)',f['widgets_values'][0]).group(1))))
assert len(counts)==sum(e['declared_max'] for e in plan.values())==205 and all(x==1 for x in counts.values())
for i,e in plan.items():assert sorted(lv for ix,lv in counts if ix==i)==list(range(1,e['declared_max']+1))
assert old_aura_levels==new_aura_levels and set(aura_counts)==set(AURAS) and sum(aura_counts.values())==28
for fam in ((89,90),(91,92)):assert len({main[i] for i in fam})==len({minor[i] for i in fam})==1
for ix,seq in powers.items():assert [v for _,v in sorted(seq)]==sorted(v for _,v in seq)
assert actual_changes=={'RD':102,'colors':8,'book':175,'aura':28},actual_changes
# Synthetic math samples only. They do not prove model alpha or perception.
w=np.array([.2126,.7152,.0722]);rng=np.random.default_rng(1002);colors=np.vstack([rng.random((500,3)),np.eye(3),np.zeros((1,3)),np.ones((1,3))]);C=colors@w
for ix in AURAS:
 h=bookcolors[ix];cover=np.array([(h>>16)&255,(h>>8)&255,h&255])/255;L=cover@w
 if L<=.70:
  target=L+.26;fac=np.clip((target-C)/np.maximum(1-C,.0001),0,1);adj=colors+(1-colors)*fac[:,None];assert np.all(adj@w>=target-1e-9)
 else:
  target=L-.26;fac=np.where(C>target,np.clip(target/np.maximum(C,.0001),0,1),1);adj=colors*fac[:,None];assert np.all(adj@w<=target+1e-9)
book=np.asarray(Image.open(out/'ressources/reference_livre_64.png').convert('RGBA'))[:,:,3]>127
y,x=np.indices((64,64));edge=np.minimum.reduce([x,63-x,y,63-y]);q=np.clip((edge-2)/7,0,1);fade=q*q*(3-2*q)
shapes=[((x>=6)&(x<=13)&(y>=10)&(y<=29)),((y>=48)&(y<=53)&(x>=30)&(x<=50)),((x-y>=15)&(x-y<=19)&(y>7)&(y<40))];outputs=[]
for shape in shapes:
 a=shape.astype(float)*fade*(~book);assert np.all(a[book]==0) and np.all(a[edge<=2]==0) and np.all(a[~shape]==0) and np.any(a>.01);outputs.append(a)
assert all(not np.array_equal(outputs[i],outputs[j]) for i in range(3) for j in range(i))
with zipfile.ZipFile(root/'rdflow_revue_lots_03_04.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS 60 reviewed decisions; 205/205 levels; 45 shared or individual motif briefs; 12 aura briefs, 28 active aura levels.')
print('PASS graph links, unchanged family generators, tiered miniatures, ribbon shadows, alpha boundary, contrast math and archive.')
print('NOT TESTED: RD, GPU, Cloud, Minecraft, generated visual content and perceptual contrast.')
