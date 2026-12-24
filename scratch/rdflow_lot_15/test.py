#!/usr/bin/env python3
"""Static graph checks and synthetic alpha/contrast checks; no GPU or RD execution."""
from pathlib import Path
from PIL import Image
import numpy as np,collections,json,re,zipfile
D=Path('deliverables/rdflow_lot_15');items=json.loads((D/'DETAILS_29.json').read_text());parts=json.loads((D/'INDEX_PARTIES.json').read_text())
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][420:449]
assert len(items)==len(plan)==29 and [e['enchantment'] for e in items]==[e['enchantment'] for e in plan]
assert sum(e['levels'] for e in items)==83 and len(parts)==2
byidx={e['index']:e for e in items};counts=collections.Counter();seen=collections.Counter();used_main={};used_minor={};aura_prompts=set();actives={}
for info in parts:
 w=json.loads((D/info['file']).read_text());ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
 assert len(ns)==len(w['nodes']) and len(links)==len(w['links'])
 assert max(ns)==w['last_node_id'] and max(links)==w['last_link_id']
 for lid,a,ss,b,ds,typ in links.values():
  assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type']
  assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 def prev(n,name):
  l=links[next(p['link'] for p in n['inputs'] if p['name']==name)];return ns[l[1]],l[2]
 c=collections.Counter(n['type'] for n in ns.values());counts.update(c)
 assert c['SaveImage']==info['levels'] and c['RDFlow64Generate']==info['generators']
 estimate=c['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in ns.values() if n['type']=='GLSLShader')
 assert estimate==info['ui_estimate']<=850
 for n in ns.values():
  if n['type']=='RDFlow64Generate':
   assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
   assert n['widgets_values_named']['caption']==n['widgets_values'][0]
  if n['type']=='SaveImage':
   ix=int(n['title'][:3]);e=byidx[ix];lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));assert 1<=lv<=e['levels'];seen[(ix,lv)]+=1
   final,_=prev(n,'images');assert 'aura derrière et ombres finales' in final['title']
   code=final['widgets_values'][0];assert 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in code
   assert 'castShadow.g<0.5' not in code and 'masks.r<0.5)result.rgb' not in code
   book,_=prev(final,'images.image0');assert 'composition couverture et livre' in book['title']
   bcode=book['widgets_values'][0];assert 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in bcode
   cover,_=prev(book,'ints.u_int0');band,_=prev(book,'ints.u_int1');buckle,_=prev(book,'ints.u_int2')
   assert cover['widgets_values'][0]==int(e['palette'][0][1:],16) and band['widgets_values'][0]==int(e['band'][1:],16) and buckle['widgets_values'][0]==e['buckle_int']
   sizeport='ints.u_int5' if False else 'ints.u_int4'
   size,_=prev(book,sizeport);assert size['widgets_values'][0]==e['logo_percent'] and 40<=e['logo_percent']<=90
   if False:
    tint,_=prev(book,'ints.u_int4');assert tint['widgets_values'][0]==int(e['motif_tint'][1:],16)
    assert 'motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)' in bcode and '0.20),0.0,1.0)' in bcode and 'o.rgb=clamp(o.rgb*1.00000' in bcode
   motif,_=prev(book,'images.image1');gen,_=prev(motif,'images.image0');assert gen['type']=='RDFlow64Generate' and gen['widgets_values'][0]==e['main_prompt']
   assert used_main.setdefault(ix,(info['file'],gen['id']))==(info['file'],gen['id'])
   minor,_=prev(book,'images.image2')
   if e['show_minors']:
    mg,_=prev(minor,'images.image0');assert mg['type']=='RDFlow64Generate' and mg['widgets_values'][0]==e['minor_prompt'] and mg['id']!=gen['id']
    assert used_minor.setdefault(ix,(info['file'],mg['id']))==(info['file'],mg['id'])
    assert 'sampleBox(u_image2,p' in bcode
   else:assert minor['id']==motif['id'] and 'sampleBox(u_image2,p' not in bcode
   if lv in e['aura_levels']:
    ag,_=prev(final,'images.image1');assert ag['type']=='RDFlow64Generate' and ag['widgets_values'][0]==e['aura_prompt'] and ag['widgets_values'][-1]==', '.join(e['aura_palette'])
    color,_=prev(final,'ints.u_int1');assert color['id']==cover['id']
    assert 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in code and 'top(u_image1,xy)' in code and 'coverLight+0.26' in code
    assert 'sampleEnergy' not in code and 'auraProfile' not in code
    radius=int(re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code).group(1));strength=float(re.search(r'v\.a\*edgeFade\*reachFade\*(\d+\.\d+)',code).group(1))
    assert radius==e['aura_radii'][lv-1] and abs(strength-(.82+.18*lv/e['levels']))<.00001;actives[(ix,lv)]=(radius,strength);aura_prompts.add(e['aura_prompt'])
   else:assert re.search(r' if\(0>0 && bookAlpha<0\.5\)',code)
for e in items:
 for lv in range(1,e['levels']+1):assert seen[(e['index'],lv)]==1
assert counts['SaveImage']==83 and counts['RDFlow64Generate']==87 and len(aura_prompts)==29
assert len(set(used_main.values()))==29
assert len(set(used_minor.values()))==29
assert sum(e['show_minors'] for e in items)==29 and sum(bool(e['aura_levels']) for e in items)==29
# All 28 visual directions really reach the actual RD captions, not just a notice.
import sys
sys.path.insert(0,'scratch/rdflow_lot_15')
from concepts import C, AURA_PALETTES
active_dirs=[C[e['enchantment']][4] for e in items if e['aura_levels']]
assert len(active_dirs)==len(set(active_dirs))==29
assert len({d.split(':',1)[0] for d in active_dirs})==29
for e in items:
 if e['aura_levels']:
  assert C[e['enchantment']][4] in e['aura_prompt']
  assert e['aura_palette']==AURA_PALETTES[e['enchantment']] and len(e['aura_palette'])==3
  assert C[e['enchantment']][4] in (D/'DIRECTIONS_AURAS.md').read_text()
assert sum(e['rgb'] is not None for e in items)==4
assert all(e['aura_levels']==[1] for e in items if e['levels']==1 and e['aura_prompt'])
assert all(e['show_minors'] or e['aura_levels'] for e in items if e['levels']>1), 'multi-level progression needs decorations or aura'
assert 'toward the thrower' in C['harpoon'][0] and 'toward the impact' in C['abyssal_undertow'][0]
assert 'empty' in C['sincere_loyalty'][0] and 'manual recall' in C['sincere_loyalty'][0]
assert 'not the enemy' in C['curse_of_the_lightning_rod'][0] and 'not aimed at an enemy' in C['curse_of_the_sky_conductor'][0]
assert 'normal-looking' in C['curse_of_false_bite'][0] and 'Drowned' in C['curse_of_the_abyss'][0]
assert all(e['aura_levels']==list(range(1,e['levels']+1)) for e in items)
assert all(e['aura_radii'][0]>=5 and e['aura_radii'][-1]==8 for e in items)

for e in items:
 assert e['levels']==e['declared_max'] and len(e['placements'])==e['levels']
 assert all(e['placements'][i][0][2]==e['logo_size'] for i in range(e['levels']))
 for k in ('main_prompt','minor_prompt','aura_prompt'):
  if e[k]:assert 120<=len(e[k].split())<=200
# CPU synthetic alpha: preserve book, 3 transparent edge rows/cols, and progressive reach.
book=np.asarray(Image.open(D/'reference_livre_64.png').convert('RGBA'))[:,:,3]>127
mask=np.asarray(Image.open(D/'masques_pages_ombres_aura.png').convert('RGB'))[:,:,2]>127
assert book.shape==(64,64)
y,x=np.indices((64,64));dist=np.full((64,64),9);pad=np.pad(book,8)
for dy in range(-8,9):
 for dx in range(-8,9):dist=np.minimum(dist,np.where(pad[8+dy:72+dy,8+dx:72+dx],max(abs(dx),abs(dy)),9))
def smooth(a):q=np.clip(a,0,1);return q*q*(3-2*q)
edge=np.minimum(np.minimum(x,63-x),np.minimum(y,63-y));ef=smooth((edge-2)/7);r=np.hypot(x-32,y-27)
sources=[((r>16)&(r<30)).astype(float),((abs((x-32)-(y-27))<4)&(r>12)).astype(float),np.ones((64,64)),np.zeros((64,64))]
def alpha(src,rad,power):return src*ef*smooth((rad+1-dist)/(rad+1))*power*((~book)&(dist>0)&(dist<=rad)&(mask|(dist==1)))
for (ix,lv),(rad,power) in actives.items():
 for si,s in enumerate(sources):
  a=alpha(s,rad,power);assert np.all(a[book]==0) and np.all(a[edge<=2]==0) and np.all(a[s==0]==0)
  if si<3:assert np.any(a>.01),(ix,lv,si)
  else:assert not a.any()
for e in items:
 last=np.zeros((64,64))
 for lv in e['aura_levels']:
  rad,power=actives[(e['index'],lv)];a=alpha(sources[0],rad,power);assert np.all(a>=last-1e-9);last=a
# Encoded weighted RGB separation from the live base cover, before alpha compositing.
w=np.array([.2126,.7152,.0722]);rng=np.random.default_rng(1002);colors=np.vstack([rng.random((500,3)),np.eye(3),np.zeros((1,3)),np.ones((1,3))])
for e in items:
 if not e['aura_levels']:continue
 v=int(e['palette'][0][1:],16);cover=np.array([(v>>s&255)/255 for s in (16,8,0)]);L=cover@w;C=colors@w
 if L<=.70:target=min(1,L+.26);fac=np.clip((target-C)/np.maximum(1-C,.0001),0,1);a=colors+(1-colors)*fac[:,None];assert np.all(a@w>=L+.26-1e-9)
 else:target=max(0,L-.26);fac=np.where(C>target,np.clip(target/np.maximum(C,.0001),0,1),1);a=colors*fac[:,None];assert np.all(a@w<=L-.26+1e-9)
for f in ('reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png'):
 assert Image.open(D/f).size==(64,64)
with zipfile.ZipFile('deliverables/rdflow_lot_15.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={f.name for f in D.iterdir() if f.is_file()}
 for f in D.iterdir():
  if f.is_file():assert z.read(f.name)==f.read_bytes()
print('PASS 29 ordered enchantments / 83 declared levels / 87 RD generators / 2 jobs: 806 and 480 estimated UI links.')
print('PASS 29 independent logos and stronger individual auras, 4 recolored buckles, restored shadows.')
print(f'PASS {len(actives)*4} synthetic aura/level cases: transparent margins, empty-source behavior, alpha progression and pre-alpha contrast.')
print('PASS complete ZIP, matching docs and assets. NOT TESTED: actual RD, GPU, Cloud, in-game appearance or cost.')
