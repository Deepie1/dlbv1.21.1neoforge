#!/usr/bin/env python3
"""Static correctness, family, alpha and semantic audit for lots 1–2; no model inference."""
from pathlib import Path
import collections,csv,json,re,zipfile
import numpy as np
from PIL import Image
from designs import ICONS,REVIEW,AURA,AURA_FR
root=Path('deliverables');src=root/'rdflow_lots_01_11_revue';out=root/'rdflow_lots_01_02_revue_symboles'
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:60];byix={e['index']:e for e in plan}
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));assert len(rows)==60 and [int(x['index']) for x in rows]==list(range(1,61))
assert len({r['raison_individuelle'] for r in rows})==60
assert all(r['raison_individuelle']==REVIEW[int(r['index'])]['reason'] for r in rows)
assert all(r['aura_revue']==AURA_FR[int(r['index'])] for r in rows if int(r['index']) in AURA_FR)
bytitle={r['enchantement']:r for r in rows}
assert 'target' in bytitle['blood_transfusion']['symbole_revu'] and 'from the hand to that target' in bytitle['blood_transfusion']['symbole_revu']
assert 'from blade to heart' in bytitle['bloodthirst']['symbole_revu'] and 'no healing cross' in bytitle['cursed_blade']['symbole_revu']
assert 'rayons divins' in bytitle['supreme_sharpness']['aura_revue'].lower()
expected_missing={18:25,19:15,20:20,21:100}
cnt=collections.Counter();shared_main={};shared_minor={};aura_counts=collections.Counter();seen_icons={};oldbook={};powers=collections.defaultdict(list)
def graph(w):
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
 assert max(ns)==w['last_node_id'] and max(ls)==w['last_link_id']
 for lid,a,ss,b,ds,typ in ls.values():assert ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'] and lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 for n in ns.values():
  for i in n.get('inputs',[]):
   if i.get('link') is not None:assert i['link'] in ls and ls[i['link']][3]==n['id']
  for o in n.get('outputs',[]):
   for lid in o.get('links') or []:assert lid in ls and ls[lid][1]==n['id']
 return ns,ls
def prev(n,key,ns,ls):
 p=next((p for p in n.get('inputs',[]) if p['name']==key),None);return ns[ls[p['link']][1]] if p and p.get('link') is not None else None
def sat_count(s):return len(re.findall(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n',s))
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
for orig_path in sorted(src.glob('lot_0[12]/*.json')):
 old=json.loads(orig_path.read_text());new=json.loads((out/orig_path.parent.name/orig_path.name).read_text());ns,ls=graph(new);oldns={n['id']:n for n in old['nodes']}
 assert new['links']==old['links'] and len(new['nodes'])==len(old['nodes']) and estimate(new)==estimate(old)<=850
 # Only the declared art fields and sprite-placement portions may change.
 for n in new['nodes']:
  before=oldns[n['id']]
  if before==n:continue
  m=re.match(r'^(\d{3})\s',n.get('title',''));assert m and int(m.group(1)) in byix,n.get('title');ix=int(m.group(1));title=n['title']
  if n['type']=='RDFlow64Generate':assert any(s in title for s in (' — sprite motif ',' — sprite minor ',' — sprite aura '))
  elif n['type']=='PrimitiveInt':assert any(s in title for s in (' — couleur couverture ',' — couleur bandeau ')) or ix==37 and ' — couleur motif ' in title
  elif n['type']=='GLSLShader':
   a=before['widgets_values'][0];b=n['widgets_values'][0]
   if 'composition couverture et livre' in title:
    assert sat_count(b)==min(sat_count(a),1) and sat_count(a)>1
    # Removing repeated miniatures must not touch the book coverage, buckle, or shadow equation.
    assert a[a.index('vec2 mapflat('):]==b[b.index('vec2 mapflat('):]
    assert 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in b
   else:
    assert 'aura derrière et ombres finales' in title and a[a.index(' if(bookAlpha>0.5)'):]==b[b.index(' if(bookAlpha>0.5)'):]
    assert 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in b and 'coverLight+0.26' in b and 'v.a*edgeFade*' in b and 'distanceBook(' not in b and 'masks.b>0.5' not in b
  else:raise AssertionError((title,n['type']))
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));cnt[(ix,lv)]+=1
  final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls);d=REVIEW[ix]
  assert prev(book,'ints.u_int0',ns,ls)['widgets_values'][0]==int(d['cover'][1:],16)
  assert prev(book,'ints.u_int1',ns,ls)['widgets_values'][0]==int(d['band'][1:],16)
  assert sat_count(book['widgets_values'][0])<=1
  g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);mg=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  mainkey=(orig_path.name,g['id']);minorkey=(orig_path.name,mg['id']);assert shared_main.setdefault(ix,mainkey)==mainkey and shared_minor.setdefault(ix,minorkey)==minorkey
  assert g['widgets_values_named']['caption']==g['widgets_values'][0] and mg['widgets_values_named']['caption']==mg['widgets_values'][0]
  assert bytitle[byix[ix]['enchantment']]['symbole_revu'] in g['widgets_values'][0]
  seen_icons[mainkey]=g['widgets_values'][0]
  code=final['widgets_values'][0];m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m
  if int(m.group(1)):
   assert ix in AURA
   ag=prev(final,'images.image1',ns,ls);palette,shape=AURA[ix]
   assert shape in ag['widgets_values'][0] and ag['widgets_values'][-1]==', '.join(palette) and ag['widgets_values_named']['palette']==ag['widgets_values'][-1]
   assert 'distanceBook(' not in code and 'masks.b>0.5' not in code and 'coverLight+0.26' in code
   power=float(re.search(r'v\.a\*edgeFade\*(\d+\.\d+)',code).group(1));powers[ix].append((lv,power));aura_counts[ix]+=1
assert len(cnt)==321 and sum(cnt.values())==321 and all(v==1 for v in cnt.values())
assert {i for i,k in cnt}==set(range(1,61))
for i,e in byix.items():
 levels=sorted(k for ix,k in cnt if ix==i);assert levels==list(range(1,(10 if i in expected_missing else e['declared_max'])+1))
assert {i:byix[i]['declared_max'] for i in expected_missing}==expected_missing
for family in ((15,16,17,18,19,20,21),(22,23,24),(31,32,33),(37,38),(39,40),(41,42,43),(44,45,46),(47,48),(55,56)):
 assert len({shared_main[i] for i in family})==len({shared_minor[i] for i in family})==1
assert len(seen_icons)==len(ICONS)==42 and set(aura_counts)==set(AURA) and sum(aura_counts.values())==89
for ix,seq in powers.items():assert [v for _,v in sorted(seq)]==sorted(v for _,v in seq)
# Contrast is numerical relative to base cover BEFORE compositing, not a visual guarantee.
weights=np.array([.2126,.7152,.0722]);rng=np.random.default_rng(1002);colors=np.vstack([rng.random((500,3)),np.eye(3),np.ones((1,3)),np.zeros((1,3))]);C=colors@weights
for ix in AURA:
 h=REVIEW[ix]['cover'];cover=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]);L=cover@weights
 if L<=.70:
  target=min(1,L+.26);fac=np.clip((target-C)/np.maximum(1-C,.0001),0,1);adj=colors+(1-colors)*fac[:,None];assert np.all(adj@weights>=L+.26-1e-9)
 else:
  target=max(0,L-.26);fac=np.where(C>target,np.clip(target/np.maximum(C,.0001),0,1),1);adj=colors*fac[:,None];assert np.all(adj@weights<=L-.26+1e-9)
# Three synthetic alpha shapes remain different, no new pixels, no aura on book and a three-pixel margin.
book=np.asarray(Image.open(out/'ressources/reference_livre_64.png').convert('RGBA'))[:,:,3]>127
y,x=np.indices((64,64));edge=np.minimum.reduce([x,63-x,y,63-y]);q=np.clip((edge-2)/7,0,1);fade=q*q*(3-2*q)
sources=[((x>=6)&(x<=13)&(y>=10)&(y<=29)),((y>=48)&(y<=53)&(x>=30)&(x<=50)),((x-y>=15)&(x-y<=19)&(y>7)&(y<40))];outlines=[]
for s in sources:
 a=s.astype(float)*fade*(~book);assert np.all(a[book]==0) and np.all(a[edge<=2]==0) and np.all(a[~s]==0) and np.any(a>.01);outlines.append(a)
assert all(not np.array_equal(outlines[i],outlines[j]) for i in range(3) for j in range(i))
with zipfile.ZipFile(root/'rdflow_lots_01_02_revue_symboles.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS: 60 individual documented decisions, 42 shared base emblems, 27 aura directions, 321 existing output levels.')
print('PASS: shared family links, at most one small satellite, unchanged ribbon shadows, no halo-band clipping, links and ZIP.')
print('PASS: three synthetic alpha shapes, transparent margins and numeric pre-alpha contrast. Missing 120 Sharpness levels remain explicit.')
print('NOT TESTED: real RD, GPU, Cloud, in-game visuals, generated icon semantics or perceptual contrast.')
