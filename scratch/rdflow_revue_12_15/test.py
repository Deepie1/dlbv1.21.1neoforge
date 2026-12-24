#!/usr/bin/env python3
"""Graph, family, alpha, documented choices and archive validation. No RD/GPU execution."""
from pathlib import Path
import collections,csv,json,re,zipfile
import numpy as np
from PIL import Image
from designs import DATA
root=Path('deliverables');out=root/'rdflow_revue_lots_12_a_15'
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][330:449];byix={e['index']:e for e in plan}
rows=list(csv.DictReader((out/'REVUE_119.csv').open(encoding='utf8',newline='')))
assert len(rows)==len(plan)==119 and [int(r['index']) for r in rows]==[e['index'] for e in plan]
assert all(r['couverture_revue']==DATA[r['enchantement']]['cover'] and r['raison_couleur']==DATA[r['enchantement']]['reason'] for r in rows)
assert len({d['shape'] for d in DATA.values() if d['shape']})==115
cnt=collections.Counter();styles=set();names=set();used_main={};used_minor={};aura_powers=collections.defaultdict(list)
def test_links(w):
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
 assert max(ns)==w['last_node_id'] and max(ls)==w['last_link_id']
 for lid,a,ss,b,ds,typ in ls.values():
  assert ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'] and lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 for n in ns.values():
  for i in n.get('inputs',[]):
   if i.get('link') is not None:assert i['link'] in ls and ls[i['link']][3]==n['id']
  for o in n.get('outputs',[]):
   for lid in o.get('links') or []:assert lid in ls and ls[lid][1]==n['id']
 return ns,ls
def prev(n,k,ns,ls):
 p=next(i for i in n['inputs'] if i['name']==k);return ns[ls[p['link']][1]]
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')

def validate_changes(old,new,allowed,king=False):
 assert len(old['nodes'])==len(new['nodes']) and old['links']==new['links']
 orig={n['id']:n for n in old['nodes']}
 for n in new['nodes']:
  before=orig[n['id']]
  if n==before:continue
  title=n.get('title','');m=re.match(r'^(\d{3})\s',title);assert m and int(m.group(1)) in allowed,title
  ix=int(m.group(1));typ=n['type']
  if typ=='PrimitiveInt':assert any(x in title for x in (' — couleur couverture ',' — couleur bandeau ',' — couleur motif ')),title
  elif typ=='RDFlow64Generate':assert ' — sprite aura ' in title or king and ix==229 and ' — sprite motif ' in title
  elif typ=='GLSLShader':
   assert 'aura derrière et ombres finales' in title
   a,b=before['widgets_values'][0],n['widgets_values'][0]
   assert a[a.index(' if(bookAlpha>0.5)'):]==b[b.index(' if(bookAlpha>0.5)'):],title
   assert 'distanceBook(' not in b and 'masks.b>0.5' not in b and 'v.a*edgeFade*' in b
   assert 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in b and 'coverLight+0.26' in b
  else:raise AssertionError((title,typ))
for lot in range(12,16):
 source=root/f'rdflow_lot_{lot:02d}';dest=out/f'lot_{lot:02d}'
 details=json.loads((dest/('DETAILS_29.json' if lot==15 else 'DETAILS_30.json')).read_text());assert len(details)==(29 if lot==15 else 30)
 for e in details:
  name=e['enchantment'];d=DATA[name];assert e['palette'][0]==d['cover'] and e['band']==d['ribbon']
  assert e['levels']==byix[e['index']]['declared_max']
  if d['shape']:assert d['shape'] in e['aura_prompt'] and e['aura_palette']==d['palette'] and 'aura_radii' not in e
 for path in sorted(source.glob(f'lot_{lot:02d}_partie_*.json')):
  old=json.loads(path.read_text());w=json.loads((dest/path.name).read_text());ns,ls=test_links(w)
  assert estimate(w)<=850;validate_changes(old,w,set(byix))
  for n in ns.values():
   if n['type']!='SaveImage':continue
   ix=int(n['title'][:3]);e=byix[ix];name=e['enchantment'];d=DATA[name];names.add(ix);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));cnt[(ix,lv)]+=1
   final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls)
   cover=prev(book,'ints.u_int0',ns,ls);band=prev(book,'ints.u_int1',ns,ls)
   assert cover['widgets_values'][0]==int(d['cover'][1:],16) and band['widgets_values'][0]==int(d['ribbon'][1:],16)
   motif=prev(book,'images.image1',ns,ls);g=prev(motif,'images.image0',ns,ls);assert g['type']=='RDFlow64Generate'
   minor=prev(book,'images.image2',ns,ls);mg=prev(minor,'images.image0',ns,ls);assert mg['type']=='RDFlow64Generate'
   key=(lot,path.name,g['id']);mkey=(lot,path.name,mg['id'])
   assert used_main.setdefault(ix,key)==key and used_minor.setdefault(ix,mkey)==mkey
   shader=final['widgets_values'][0];active=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',shader);assert active
   if int(active.group(1))>0:
    assert d['shape'];ag=prev(final,'images.image1',ns,ls);assert ag['type']=='RDFlow64Generate' and d['shape'] in ag['widgets_values'][0]
    assert ag['widgets_values'][-1]==', '.join(d['palette']) and ag['widgets_values_named']['palette']==ag['widgets_values'][-1]
    assert prev(final,'ints.u_int1',ns,ls)['id']==cover['id']
    power=float(re.search(r'v\.a\*edgeFade\*(\d+\.\d+)',shader).group(1));aura_powers[ix].append((lv,power));styles.add(name)
   else:assert 'v.a*edgeFade*reachFade' not in shader
assert names==set(byix) and all(cnt[(i,k)]==1 for i,e in byix.items() for k in range(1,e['declared_max']+1))
assert sum(cnt.values())==339 and len(styles)==115
for a,b in ((337,338),(357,358)):assert used_main[a]==used_main[b] and used_minor[a]==used_minor[b]
for ix,lst in aura_powers.items():assert [p for _,p in sorted(lst)]==sorted(p for _,p in lst)
# Numerically test contrast against every selected base cover, before alpha (not perceptual contrast).
weights=np.array([.2126,.7152,.0722]);rng=np.random.default_rng(1002);colors=np.vstack([rng.random((500,3)),np.eye(3),np.ones((1,3)),np.zeros((1,3))]);C=colors@weights
for d in DATA.values():
 if not d['shape']:continue
 h=d['cover'];cover=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]);L=cover@weights
 if L<=.70:
  target=min(1,L+.26);fac=np.clip((target-C)/np.maximum(1-C,.0001),0,1);adj=colors+(1-colors)*fac[:,None];assert np.all(adj@weights>=L+.26-1e-9)
 else:
  target=max(0,L-.26);fac=np.where(C>target,np.clip(target/np.maximum(C,.0001),0,1),1);adj=colors*fac[:,None];assert np.all(adj@weights<=L-.26+1e-9)
# Synthetic shapes survive with their topology: no painted source-independent ring, no aura on book, and transparent three-pixel margins.
book=np.asarray(Image.open(out/'ressources/reference_livre_64.png').convert('RGBA'))[:,:,3]>127
y,x=np.indices((64,64));edge=np.minimum.reduce([x,63-x,y,63-y]);q=np.clip((edge-2)/7,0,1);fade=q*q*(3-2*q)
sources=[((x>=6)&(x<=13)&(y>=10)&(y<=29)),((y>=48)&(y<=53)&(x>=30)&(x<=50)),((x-y>=15)&(x-y<=19)&(y>7)&(y<40))]
outputs=[]
for s in sources:
 alpha=s.astype(float)*fade*(~book);assert np.all(alpha[book]==0) and np.all(alpha[edge<=2]==0) and np.all(alpha[~s]==0) and np.any(alpha>.01)
 outputs.append(alpha)
assert all(not np.array_equal(outputs[i],outputs[j]) for i in range(3) for j in range(i))
# King: full part alters only 229; solo is dependency closure and has exactly five saves.
source=json.loads((root/'rdflow_lots_01_11_revue/lot_08/lot_08_partie_01.json').read_text());kdir=out/'correctif_king_lot_08';full=json.loads((kdir/'lot_08_partie_01_king_corrige.json').read_text());solo=json.loads((kdir/'king_seul_05_niveaux.json').read_text());validate_changes(source,full,{229},True);test_links(full);sns,sls=test_links(solo)
assert len([n for n in sns.values() if n['type']=='SaveImage'])==5 and all(n['title'].startswith('229 king') for n in sns.values() if n['type']=='SaveImage')
assert next(n for n in sns.values() if '229 — couleur couverture ' in n.get('title',''))['widgets_values'][0]==int('542278',16)
assert next(n for n in sns.values() if '229 — couleur bandeau ' in n.get('title',''))['widgets_values'][0]==int('F4D05A',16)
assert estimate(full)<=850 and estimate(solo)<=850
with zipfile.ZipFile(root/'rdflow_revue_lots_12_a_15_et_king.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS: 119 individual colors/reasons, 115 distinct aura descriptions, 339 output levels, family generator links, original shadows.')
print('PASS: contrasts before alpha and 3 distinct synthetic shapes with 3-pixel transparent margins; King full and standalone.')
print('PASS: link integrity, Cloud estimates <=850, source-only modifications and archive byte identity.')
print('NOT TESTED: real RD Flow, GPU, Cloud, Minecraft, visual contrast or generated-image quality.')
