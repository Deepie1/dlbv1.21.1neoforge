#!/usr/bin/env python3
import collections,json,subprocess
from pathlib import Path
p=Path('deliverables/retouche_6_zones');a=json.loads(Path('/tmp/arena-coding-uploads/image_flux3_klein_image_edit 888.json').read_text());w=json.loads((p/'workflow_100_livres_6_passes_lora32.json').read_text()); n={v['id']:v for v in w['nodes']};old={v['id']:v for v in a['nodes']};links={l[0]:l for l in w['links']}; incoming=collections.defaultdict(list)
assert len(n)==len(w['nodes'])==5065 and len(links)==len(w['links'])==12165
for lid,s,so,d,di,ty in w['links']:
 assert lid in n[s]['outputs'][so]['links'] and n[d]['inputs'][di]['link']==lid
 assert n[s]['outputs'][so]['type']==ty or '*' in (n[s]['outputs'][so]['type'],ty)
 incoming[d].append(s)
def source(i,name):
 inp=next(p for p in n[i]['inputs'] if p['name']==name); l=links[inp['link']];return l[1],l[2]
def expect(i,name,up,slot=0):assert source(i,name)==(up,slot),(i,name,source(i,name),(up,slot))
def ancestors(root):
 S={root};q=[root]
 while q:
  for x in incoming[q.pop()]:
   if x not in S:S.add(x);q.append(x)
 return S
prompts=[63,64,66]+[91+(i-3)*9 for i in range(3,101)]
for i in prompts:assert n[i]['widgets_values']==old[i]['widgets_values'] and n[i]['widgets_values_named']==old[i]['widgets_values_named']
assert n[974]['widgets_values']==['klein_pixel_32.safetensors',1]
loaders=[(975,976,977),(978,979,980),(981,982,983),(984,985,986),(987,988,989),(990,991,992),(993,994,995)]
for i,(ld,conv,mul) in enumerate(loaders,1):
 assert n[ld]['type']=='LoadImage' and n[conv]['type']=='ImageToMask' and n[conv]['widgets_values']==['red'] and n[mul]['type']=='MaskComposite' and n[mul]['widgets_values']==[0,0,'multiply']
 expect(conv,'image',ld);expect(mul,'destination',conv);expect(mul,'source',78,1)
comb=996;expect(comb,'destination',977);expect(comb,'source',995);assert n[comb]['widgets_values']==[0,0,'add']
compm=[996,980,983,986,989,992]
for k,m in enumerate(compm):
 grow=997+2*k;protect=grow+1
 assert n[grow]['type']=='GrowMask' and n[grow]['widgets_values']==[12,True]
 expect(grow,'mask',m);expect(protect,'destination',grow);expect(protect,'source',78,1)
expect(85,'mask',998);expect(88,'mask',996);expect(88,'destination',54)
all_used=set()
for i in range(1,101):
 out={1:9,2:76}.get(i,99+(i-3)*9);layout={1:49,2:68}.get(i,93+(i-3)*9);sam={1:7,2:74}.get(i,96+(i-3)*9)
 S=ancestors(out);samplers=[x for x in S if n[x]['type']=='KSampler'];assert len(samplers)==(7 if i<=2 else 6),(i,len(samplers));all_used.update(samplers)
 assert {54,78,974,2,3,63,layout,sam,975,978,981,984,987,990,993}.issubset(S),(i,'missing ancestor')
 assert n[out]['widgets_values']==old[out]['widgets_values'] and n[out]['mode']==0
 assert n[sam]['widgets_values']==old[sam]['widgets_values']
 prev,slot=source(out,'images')
 for stage in range(6,1,-1):
  co=prev;assert n[co]['type']=='ImageCompositeMasked';expect(co,'mask',compm[stage-1]);vd,_=source(co,'source');ks,_=source(vd,'samples');assert n[ks]['type']=='KSampler';expect(ks,'model',974)
  assert n[ks]['widgets_values'][2:]==[50,1.5,'euler','simple',1]
  r,_=source(ks,'positive');expect(ks,'negative',r,1)
  va,_=source(ks,'latent_image');assert n[va]['type']=='SetLatentNoiseMask';expect(va,'mask',998+2*(stage-1))
  latent,_=source(va,'samples');assert n[latent]['type']=='VAEEncode'
  prev,_=source(co,'destination');expect(latent,'pixels',prev);expect(r,'images.image0',prev)
  enc,_=source(r,'positive');st,_=source(enc,'text');expect(st,'string_a',layout)
 if i in (1,2):assert prev in (89,90)
 else:
  assert prev==98+(i-3)*9;expect(prev,'mask',996);expect(prev,'destination',54)
assert len(all_used)==600
# Check all imported masks and mock binary compositing on the actual reference.
maskfiles=['01_couverture_superieure.png','02_ruban_superieur.png','03_boucle_doree.png','04_ruban_inferieur.png','05_pages_avant.png','06_pages_droite.png','07_effets_fond_proche.png']
planes=[]
for f in maskfiles:
 d=subprocess.check_output(['convert',str(p/'masques'/f),'-depth','8','gray:-']);assert len(d)==960*160 and set(d)<={0,255} and 255 in d;planes.append(d)
sep=subprocess.check_output(['convert','/tmp/arena-coding-uploads/masque_zones_modifiables_livres-3.png','-alpha','extract','-depth','8','gray:-'])
for plane in planes:assert not any(x and y for x,y in zip(plane,sep))
assert not any(x and y for x,y in zip(planes[0],planes[6]))
orig=subprocess.check_output(['convert','/tmp/arena-coding-uploads/enchanted_book5-5.jpg','-depth','8','rgb:-']);result=bytearray(orig)
for stage in range(6):
 m=[max(x,y) for x,y in zip(planes[0],planes[6])] if stage==0 else planes[stage]
 before=result[:]
 for k,sel in enumerate(m):
  if sel and not sep[k]:result[3*k:3*k+3]=bytes((stage*30,150,200))
  else:assert result[3*k:3*k+3]==before[3*k:3*k+3]
assert all(result[3*k:3*k+3]==orig[3*k:3*k+3] for k,v in enumerate(sep) if v)
print('OK: 100 output paths, 600 distinct used samplers; 6 serial passes each; current/preceding images, CLIP, sampler, mask and composition checked.')
print('OK: six zone masks and effect mask binary 960x160; checked synthetic composition preserves original red bands and all pixels outside each mask.')
print('NOTE: synthetic logic only; Comfy execution, masks in Cloud, pixel-art quality and runtime remain untested.')
