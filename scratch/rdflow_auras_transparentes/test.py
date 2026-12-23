#!/usr/bin/env python3
"""Offline structure and mathematical tests; no model, Cloud or GPU runtime."""
from pathlib import Path
import collections,copy,json,re,zipfile
import numpy as np
from PIL import Image
from directions import DIRECTIONS
from shader import change_shader

src=Path('deliverables/rdflow_lots_prompts_approfondis');dst=Path('deliverables/rdflow_lots_auras_transparentes')
old=json.loads((src/'audit_detaille_150.json').read_text());new=json.loads((dst/'audit_detaille_150.json').read_text());assert len(old)==len(new)==150
changes={};extras={}
for a,b in zip(old,new):
 expected=copy.deepcopy(a)
 if 'aura' in a:
  assert a['enchantment'] in DIRECTIONS
  assert DIRECTIONS[a['enchantment']] in b['aura']['prompt']
  assert a['aura']['prompt']!=b['aura']['prompt']
  expected['aura']['prompt']=b['aura']['prompt']
  changes[a['aura']['title']]=(a['aura']['prompt'],b['aura']['prompt'])
 assert expected==b
assert len(changes)==46 and len(set(y for x,y in changes.values()))==46
count=collections.Counter();radii={};active_counts=collections.Counter()
shadow='if(bookAlpha>0.5){result.rgb*=1.0-masks.g*'
for f in sorted(src.glob('lot_*_partie_*.json')):
 a=json.loads(f.read_text());b=json.loads((dst/f.name).read_text());expected=copy.deepcopy(a)
 for n in expected['nodes']:
  count[n['type']]+=1;title=n.get('title','')
  if n['type']=='RDFlow64Generate' and title in changes:
   before,after=changes[title];assert n['widgets_values'][0]==before
   n['widgets_values'][0]=after
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['caption']==before;n['widgets_values_named']['caption']=after
   count['prompt_changes']+=1
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   before=n['widgets_values'][0];after,changed=change_shader(before)
   assert shadow in before and shadow in after
   # Shadow and all subsequent output code are exactly identical.
   assert before[before.index(shadow):]==after[after.index(shadow):]
   if changed:
    assert 'auraProfile' not in after and 'sampleEnergy' not in after
    assert 'top(u_image1,xy)' in after and 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in after
    n['widgets_values'][0]=after
    if n.get('widgets_values_named') is not None:
     assert n['widgets_values_named']['fragment_shader']==before;n['widgets_values_named']['fragment_shader']=after
    count['shader_changes']+=1
    ix=int(title[:3]);level=int(re.search(r'niveau (\d+)/',title).group(1));radius=int(re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',after).group(1))
    strength=float(re.search(r'v\.a\*edgeFade\*reachFade\*(\d+\.\d+)',after).group(1))
    radii[(ix,level)]=(radius,strength);active_counts[ix]+=1
 assert expected==b,f.name
assert count['prompt_changes']==46 and count['shader_changes']==139 and count['SaveImage']==598 and count['RDFlow64Generate']==296
for e in new:
 if 'aura' in e:assert active_counts[e['index']]==len(e['aura_levels']) and all((e['index'],lv) in radii for lv in e['aura_levels'])
 else:assert not active_counts[e['index']]
for f in src.glob('*.png'):assert f.read_bytes()==(dst/f.name).read_bytes()
for f in ['INDEX_PARTIES.json','CHOIX_DES_LOGOS_ET_AURAS.md','PLAN_BOUCLES_449.md','plan_boucles_449.json','PROMPTS_ET_EFFETS.md']:
 assert (src/f).read_bytes()==(dst/f).read_bytes()
text=(dst/'PROMPTS_AURAS.md').read_text()
for e in new:
 if 'aura' in e:assert text.count(e['aura']['prompt'])==1
# CPU recreation of shader's aura-only alpha, using actual local silhouette/mask.
book=np.asarray(Image.open(dst/'reference_livre_64.png').convert('RGBA'))[:,:,3]>127
mask=np.asarray(Image.open(dst/'masques_pages_ombres_aura.png').convert('RGB'))[:,:,2]>127
y,x=np.indices((64,64));d=np.full((64,64),9);pad=np.pad(book,8)
for dy in range(-8,9):
 for dx in range(-8,9):d=np.minimum(d,np.where(pad[8+dy:72+dy,8+dx:72+dx],max(abs(dx),abs(dy)),9))
def smooth(t):
 q=np.clip(t,0,1);return q*q*(3-2*q)
edge=np.minimum(np.minimum(x,63-x),np.minimum(y,63-y));edgefade=smooth((edge-2)/7)
r=np.hypot(x-32,y-27)
sources={'ring':((r>16)&(r<30)).astype(float),'diagonal':((abs((x-32)-(y-27))<4)&(r>12)).astype(float),'half':((x<25)&(r>15)&(r<29)).astype(float),'compact':(r<9).astype(float),'full':np.ones((64,64)),'empty':np.zeros((64,64))}
def alpha(source,radius,strength):
 reach=smooth((radius+1-d)/(radius+1));eligible=(~book)&(d>0)&(d<=radius)&(mask|(d==1))
 return source*edgefade*reach*strength*eligible
for (index,lv),(radius,strength) in radii.items():
 for name,s in sources.items():
  out=alpha(s,radius,strength)
  assert np.all(out[book]==0) and np.all(out[edge<=2]==0) and out.min()>=0 and out.max()<=1
  assert np.all(out[s==0]==0), 'No pattern created where source is transparent'
  if name in ('ring','diagonal','half','full'):assert (out>.01).any(),(index,lv,name)
  if name in ('empty','compact'):assert not out.any()
  if name=='full':assert np.any((out>0)&(out<.5))
for e in new:
 if 'aura' not in e:continue
 prev=np.zeros((64,64))
 for lv in e['aura_levels']:
  radius,strength=radii[(e['index'],lv)];a=alpha(sources['ring'],radius,strength)
  assert np.all(a>=prev-1e-9),(e['enchantment'],lv)
  prev=a
assert edgefade[0,0]==0 and edgefade[2,32]==0 and 0<edgefade[3,32]<edgefade[6,32]<edgefade[8,32]<edgefade[9,32]==1
parts=json.loads((dst/'INDEX_PARTIES.json').read_text());common={f.name for f in dst.iterdir() if f.is_file() and not f.name.startswith('lot_')}
for lot in range(6):
 p=Path('deliverables/rdflow_lots_01_05_auras_transparentes.zip' if lot==0 else f'deliverables/rdflow_lot_{lot:02d}_auras_transparentes.zip')
 files=common|{e['file'] for e in parts if lot==0 or e['lot']==lot}
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None and set(z.namelist())==files
  for f in files:assert z.read(f)==(dst/f).read_bytes()
print('PASS strict equality: 46 aura prompts and 139 active aura shader blocks only; shadows and all other nodes/links/parameters unchanged.')
print('PASS 834 synthetic aura cases: 3-pixel aura-free edge, partial alpha, no change on book, no invented pixels, empty/hidden source stays invisible.')
print('PASS progression of synthetic ring across all active levels, 598 PNG nodes, 296 generators, 6 complete archives.')
print('NOT TESTED: real RD sprites, GPU execution, Cloud, true Minecraft alpha behavior, aesthetics or actual cost.')
