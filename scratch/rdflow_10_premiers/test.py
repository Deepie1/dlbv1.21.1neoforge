#!/usr/bin/env python3
"""Offline structural and synthetic geometry checks only; no Comfy/AI run."""
import json,collections,re,sys,subprocess,tempfile
from pathlib import Path
from PIL import Image
import numpy as np
p=Path('deliverables/rdflow_10_premiers');w=json.loads((p/'workflow_10_enchantements_39_niveaux.json').read_text());manifest=json.loads((p/'manifest.json').read_text())
def check(w,numgen,numlev):
 n={v['id']:v for v in w['nodes']};l={v[0]:v for v in w['links']};types=collections.Counter(v['type'] for v in n.values())
 assert len(n)==len(w['nodes']) and len(l)==len(w['links'])
 for i,s,ss,d,ds,t in l.values():
  assert s in n and d in n and n[s]['order']<n[d]['order'] and n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and i in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==i
 assert types['RDFlow64Generate']==numgen and types['RDFlow64Loader']==1 and types['GLSLShader']==numlev and types['SaveImage']==numgen+3*numlev and types['ImageScale']==numlev and types['LoadImage']==4
 assert not any(types[x] for x in ('KSampler','CheckpointLoaderSimple','ControlNetLoader','LoraLoader','VAEEncode'))
 for v in n.values():
  if v['type']=='RDFlow64Generate':assert v['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1] and len(v['widgets_values'][8].split(','))==3
  if v['type']=='ImageScale':assert v['widgets_values']==['nearest-exact',256,256,'disabled']
  if v['type']=='GLSLShader':
   ins={a['name']:a for a in v['inputs']}
   assert all(ins['images.image'+str(i)]['link'] is not None for i in range(5))
   assert v['widgets_values'][0]==v['widgets_values_named']['fragment_shader'] and v['widgets_values'][1]=='from_input'
 return types
print('master',check(w,10,39),len(w['nodes']),'nodes,',len(w['links']),'links')
assert [e['maximum_normal'] for e in manifest]==[10,5,3,3,3,3,3,3,3,3]
for e in manifest:
 f=p/'workflows_par_enchantement'/f"{e['index']:03d}_{e['enchantment']}.json";check(json.loads(f.read_text()),1,e['maximum_normal'])
ref=np.array(Image.open(p/'images/reference_livre_64.png').convert('RGBA'));cover=np.array(Image.open(p/'images/masque_couverture_autorisee_64.png').convert('L'))>127;packed=np.array(Image.open(p/'images/masque_bandeau_et_ombres_64.png').convert('RGB'));band=packed[:,:,0]>127;shade=packed[:,:,1]>0
src=Path('deliverables/livres_miasma_progression');clasp=np.array(Image.open(src/'masque_boucle.png').convert('L'))>127;pages=np.array(Image.open(src/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
assert ref.shape==(64,64,4) and not np.any((cover|band|shade)&(clasp|pages)) and not np.any(cover&band) and shade.sum()>0
y,x=np.indices((64,64));dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
sx,sy=np.meshgrid(np.arange(64),np.arange(64));sprite=((sx-32)**2+(sy-31)**2<21**2)
def painted(boxes):
 result=np.zeros((64,64),bool)
 for left,top,size in boxes:
  xx=np.floor((u-left)*64/size).astype(int);yy=np.floor((v-top)*64/size).astype(int)
  inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64);result|=inside & sprite[np.clip(yy,0,63),np.clip(xx,0,63)]
 return result&cover
for e in manifest:
 seq=[painted(b) for b in e['motif_sizes_count']]
 counts=[int(s.sum()) for s in seq];changes=[int((a^b).sum()) for a,b in zip(seq,seq[1:])]
 assert all(c>0 for c in counts) and all(c>0 for c in changes), (e['enchantment'],counts,changes)
 print('synthetic',e['enchantment'],'motif pixels:',counts,'adjacent differences:',changes)
assert not np.any(cover&clasp) and not np.any(band&clasp)
print('PASS: known-mask protections, distinct adjacent synthetic levels, 10× fixed seed, palettes, alpha ports, master and individual DAGs. No actual model, shader runtime, Cloud or real motif quality tested.')
# Syntax checking with @webgpu/glslang if available (adapted ES 3.10; not a runtime test).
validator=Path('/tmp/glsl-npm/check.cjs')
if validator.exists():
 shaders=[v for v in w['nodes'] if v['type']=='GLSLShader']
 for v in shaders:
  with tempfile.NamedTemporaryFile('w',suffix='.frag') as f:
   f.write(v['widgets_values'][0]);f.flush(); subprocess.run(['node',str(validator),f.name],stdout=subprocess.DEVNULL,check=True)
 print('PASS syntax on 39 ES 3.10 adapted shaders (not ES 3.00 runtime).')
