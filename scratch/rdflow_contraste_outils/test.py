#!/usr/bin/env python3
"""Offline exact-graph comparisons and contrast calculations."""
from pathlib import Path
import collections,copy,json,re,zipfile
import numpy as np
from descriptions import MAIN,MINOR
from shaders import aura_contrast,supreme_gold
src=Path('deliverables/rdflow_lots_auras_transparentes');dst=Path('deliverables/rdflow_lots_contraste_outils')
old=json.loads((src/'audit_detaille_150.json').read_text());new=json.loads((dst/'audit_detaille_150.json').read_text());assert len(old)==len(new)==150
changes={};expected_kinds=collections.Counter()
for kind,table in [('main',MAIN),('minor',MINOR)]:
 groups=collections.defaultdict(list)
 for e in old:groups[e[kind]['title']].append(e)
 used=set()
 for title,group in groups.items():
  owners=[e['enchantment'] for e in group if e['enchantment'] in table]
  if not owners:continue
  assert len(owners)==1;owner=owners[0];used.add(owner)
  before=group[0][kind]['prompt'];marker=' The complete subject is centered';assert before.count(marker)==1
  after=before.replace(marker,' '+table[owner]+marker)
  for filler in (' Its silhouette has a thick continuous outline and a few unmistakable features.', ' The major surfaces are distinct and easy to read.', ' Several related tones clearly show the material while keeping the dominant silhouette clear.'):
   if len(after.split())>200:assert after.count(filler)==1;after=after.replace(filler,'')
  assert len(after.split())<=200;changes[title]=(before,after);expected_kinds[kind]+=1
  for e in group:assert new[e['index']-1][kind]['prompt']==after
 assert used==set(table)
assert expected_kinds=={'main':21,'minor':6}
for a,b in zip(old,new):
 expected=copy.deepcopy(a)
 for kind in ('main','minor'):
  if a[kind]['title'] in changes:expected[kind]['prompt']=changes[a[kind]['title']][1]
 assert expected==b
counts=collections.Counter(); aura_records={e['index']:e for e in new if 'aura' in e}
for f in sorted(src.glob('lot_*_partie_*.json')):
 a=json.loads(f.read_text());b=json.loads((dst/f.name).read_text());expected=copy.deepcopy(a)
 ns={n['id']:n for n in expected['nodes']};links={l[0]:l for l in expected['links']}
 assert expected['last_link_id']==max(links)
 for n in expected['nodes']:
  title=n.get('title','');counts[n['type']]+=1
  if n['type']=='RDFlow64Generate':
   assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
   if title in changes:
    before,after=changes[title];assert n['widgets_values'][0]==before;n['widgets_values'][0]=after
    if n.get('widgets_values_named') is not None:
     assert n['widgets_values_named']['caption']==before;n['widgets_values_named']['caption']=after
    counts['prompts']+=1
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   before=n['widgets_values'][0];after,changed=aura_contrast(before)
   assert before[before.index(' if(bookAlpha>0.5)'):]==after[after.index(' if(bookAlpha>0.5)'):]
   if changed:
    for needle in ['edgeFade=smoothstep(2.0,9.0,edgeDistance)','opacity=clamp(v.a*edgeFade*reachFade*','vec4 v=top(u_image1,xy);']:
     assert needle in before and needle in after
    book=ns[links[next(i for i in n['inputs'] if i['name']=='images.image0')['link']][1]]
    link=links[next(i for i in book['inputs'] if i['name']=='ints.u_int0')['link']];source=ns[link[1]]
    assert source['type']=='PrimitiveInt' and 'couleur couverture' in source['title']
    ix=int(title[:3]);assert source['widgets_values'][0]==aura_records[ix]['cover']
    dest=next(i for i,x in enumerate(n['inputs']) if x['name']=='ints.u_int1');assert n['inputs'][dest]['link'] is None
    expected['last_link_id']+=1;lid=expected['last_link_id'];assert lid not in links
    l=[lid,source['id'],link[2],n['id'],dest,'INT'];expected['links'].append(l);links[lid]=l
    n['inputs'][dest]['link']=lid;source['outputs'][link[2]]['links'].append(lid)
    n['widgets_values'][0]=after
    if n.get('widgets_values_named') is not None:
     assert n['widgets_values_named']['fragment_shader']==before;n['widgets_values_named']['fragment_shader']=after
    counts['auras']+=1
  if n['type']=='GLSLShader' and title.startswith('021 supreme_sharpness — niveau ') and 'composition couverture et livre' in title:
   before=n['widgets_values'][0];assert 'sampleBox(u_image2,p' not in before
   after=supreme_gold(before);n['widgets_values'][0]=after
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['fragment_shader']==before;n['widgets_values_named']['fragment_shader']=after
   counts['gold']+=1
 assert expected==b,f.name
 assert len({l[0] for l in b['links']})==len(b['links']) and b['last_link_id']==max(l[0] for l in b['links'])
 info=next(p for p in json.loads((dst/'INDEX_PARTIES.json').read_text()) if p['file']==f.name)
 estimate=sum(n['type']=='SaveImage' for n in b['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in b['nodes'] if n['type']=='GLSLShader')
 assert estimate==info['ui_estimate'] and estimate<=850
assert counts['prompts']==27 and counts['auras']==139 and counts['gold']==10
assert counts['SaveImage']==598 and counts['RDFlow64Generate']==296
assert len({e['main']['prompt'] for e in new})==125 and len({e['minor']['prompt'] for e in new})==125
assert all(e['aura']==a['aura'] for a,e in zip(old,new) if 'aura' in a)
for f in src.glob('*.png'):assert f.read_bytes()==(dst/f.name).read_bytes()
for f in ['INDEX_PARTIES.json','CHOIX_DES_LOGOS_ET_AURAS.md','PLAN_BOUCLES_449.md','plan_boucles_449.json','PROMPTS_AURAS.md']:
 assert (src/f).read_bytes()==(dst/f).read_bytes()
t=(dst/'PROMPTS_ET_EFFETS.md').read_text()
for e in new:
 header=f"## {e['index']:03d} — {e['enchantment']}\n";start=t.index(header);end=t.find('\n## ',start+len(header));section=t[start:] if end<0 else t[start:end]
 for k in ('main','minor'):assert section.count(e[k]['prompt'])==1
# Same weighted sRGB calculation as shader, tested over actual and extreme covers.
W=np.array([.2126,.7152,.0722]);rng=np.random.default_rng(1002);colors=rng.random((1000,3));colors=np.vstack((colors,np.eye(3),np.zeros((1,3)),np.ones((1,3))))
def adjust(cover,arr):
 light=float(cover@W);L=arr@W;c=arr.copy()
 if light<=.70:
  target=min(1.,light+.26);factor=np.clip((target-L)/np.maximum(1-L,.0001),0,1);c=c+(1-c)*factor[:,None]
 else:
  target=max(0.,light-.26);factor=np.where(L>target,np.clip(target/np.maximum(L,.0001),0,1),1.);c*=factor[:,None]
 return c,light
covers=[]
for e in aura_records.values():
 v=e['cover'];covers.append(np.array([(v>>s&255)/255 for s in (16,8,0)]))
covers += [np.array([v,v,v]) for v in [0.,.35,.70,.7001,.90,1.]]
for cover in covers:
 adjusted,base=adjust(cover,colors);out=adjusted@W
 assert adjusted.min()>=-1e-12 and adjusted.max()<=1+1e-12
 if base<=.70:assert np.all(out>=base+.26-1e-9)
 else:assert np.all(out<=base-.26+1e-9)
 assert np.allclose(adjusted@W,out)
assert all(c@W<=.70 for c in covers[:46])
# Gold retains a nonzero warm red > green > blue for all input colors and levels.
for factor in np.linspace(.7,1,11):
 gold=np.array([1,.70,.12])[None,:]*(.25+.75*(colors@W))[:,None]*factor
 assert np.all(gold[:,0]>gold[:,1]) and np.all(gold[:,1]>gold[:,2])
parts=json.loads((dst/'INDEX_PARTIES.json').read_text());common={f.name for f in dst.iterdir() if f.is_file() and not f.name.startswith('lot_')}
for lot in range(6):
 p=Path('deliverables/rdflow_lots_01_05_contraste_outils.zip' if lot==0 else f'deliverables/rdflow_lot_{lot:02d}_contraste_outils.zip')
 files=common|{e['file'] for e in parts if lot==0 or e['lot']==lot}
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None and set(z.namelist())==files
  for f in files:assert z.read(f)==(dst/f).read_bytes()
print('PASS exact graph diff: 27 shared tool prompts, 139 aura contrast shaders + live cover links, 10 Supreme gold-only changes; all other data unchanged.')
print('PASS synthetic contrast 52 cover colors x 1005 aura colors, >=0.26 weighted sRGB difference before alpha; gold tonal mapping; masks/seed/families/598 outputs.')
print('PASS 6 archives and 150 per-book prompt documentation records.')
print('NOT TESTED: real RD results, GPU runtime, Cloud, gameplay or alpha-composited visual contrast.')
