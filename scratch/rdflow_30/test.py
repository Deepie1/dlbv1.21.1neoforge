#!/usr/bin/env python3
"""Offline structural and synthetic alpha tests; never an actual Cloud render."""
from pathlib import Path
from PIL import Image
from io import BytesIO
import json,collections,hashlib,subprocess,re
import numpy as np
root=Path('deliverables/rdflow_30');allnames=[];allfamilies={};user=json.loads(subprocess.check_output(['git','show','FETCH_HEAD:workflow_unique_enchantements_11_20999.json']))
expected_load={n['title']:n['widgets_values'][0] for n in user['nodes'] if n['type']=='LoadImage'}
assert hashlib.sha256(subprocess.check_output(['git','show','FETCH_HEAD:workflow_unique_enchantements_11_20999.json'])).hexdigest() in (root/'SOURCE.txt').read_text()
for batch in (1,2):
 w=json.loads((root/f'workflow_lot_{batch:02d}_30_enchantements.json').read_text())
 m=json.loads(Path(f'scratch/rdflow_30/ordre_lot_{batch:02d}.json').read_text())
 n={v['id']:v for v in w['nodes']};links={v[0]:v for v in w['links']};cnt=collections.Counter(v['type'] for v in n.values())
 assert len(m)==30 and len(n)==len(w['nodes']) and len(links)==len(w['links'])
 assert [e['index'] for e in m]==list(range(1+30*(batch-1),31+30*(batch-1)))
 assert cnt['SaveImage']==sum(e['levels'] for e in m) and cnt['RDFlow64Generate']==[35,31][batch-1]
 assert cnt['LoadImage']==4 and not cnt['ImageScale']
 for lid,s,ss,d,ds,t in links.values():
  assert n[s]['order']<n[d]['order'] and n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and lid in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==lid
 def parent(node,name):return n[links[next(i['link'] for i in node['inputs'] if i['name']==name)][1]]
 for v in n.values():
  if v['type']=='LoadImage':assert expected_load[v['title']]==v['widgets_values'][0]
  if v['type']=='RDFlow64Generate':
   assert v['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
   assert len(v['widgets_values'][8].split(','))==3
   if 'sprite aura' in v['title']:
    assert 'hollow open center' in v['widgets_values'][0].lower() and 'transparent' in v['widgets_values'][0].lower()
  if v['type']=='SaveImage':
   origin=parent(v,'images');assert origin['type']=='GLSLShader' and 'aura derrière' in origin['title']
   comp=parent(origin,'images.image0');joined=parent(comp,'images.image0');image=parent(joined,'image')
   assert comp['widgets_values'][1]==origin['widgets_values'][1]=='from_input'
   assert joined['type']=='JoinImageWithAlpha' and image['type']=='LoadImage' and image['title']=='01 — Livre original'
   assert re.search(r'/niveau_\d{2}_64$',v['widgets_values'][0])
  if v['type']=='GLSLShader':
   assert v['widgets_values'][1]=='from_input' and v['widgets_values'][0]==v['widgets_values_named']['fragment_shader']
   if 'aura derrière' in v['title']:
    assert 'float fade=' in v['widgets_values'][0] and 'result=vec4(c,opacity)' in v['widgets_values'][0]
    assert 'bookAlpha<0.5' in v['widgets_values'][0] and '(masks.b>0.5 || dist==1)' in v['widgets_values'][0]
 for e in m:
  name=e['enchantment'];allnames.append(name);allfamilies.setdefault(e['family'],set()).add(batch)
  shader=[v for v in n.values() if v['type']=='GLSLShader' and v['title'].startswith(f"{e['index']:03d} ") and 'composition couverture' in v['title']]
  assert len(shader)==e['levels']
  assert all(a<=b for a,b in zip(e['aura_radii'],e['aura_radii'][1:]))
  assert all(bool(r)==(i+1 in e['aura_levels']) for i,r in enumerate(e['aura_radii']))
  assert all(parent(v,'images.image1')['id']==parent(shader[0],'images.image1')['id'] for v in shader)
  if name in ('sharp_edge','reinforced_sharpness','sharpened_sharpness','advanced_sharpness','ultra_sharpness','extreme_sharpness','supreme_sharpness'):
   assert all(x==[[0,0,64]] for x in e['placements'])
   assert all('épée' in parent(v,'ints.u_int4')['title'] for v in shader)
  if name=='supreme_sharpness':assert e['palette'][0]=='#C69B36' and e['motif_tint']=='#F5C84E'
 for family in set(e['family'] for e in m):
  members=[e for e in m if e['family']==family]
  if len(members)>1:
   fixed=[]
   for e in members:
    v=next(v for v in n.values() if v['type']=='GLSLShader' and v['title'].startswith(f"{e['index']:03d} ") and 'composition couverture' in v['title'])
    fixed.append(parent(v,'images.image1')['id'])
   assert len(set(fixed))==1,(family,fixed)
 print(f'PASS lot {batch}: {len(m)} enchantments, {cnt["SaveImage"]} final saves, {cnt["RDFlow64Generate"]} fixed-seed generators, graph {len(n)}/{len(links)}.')
assert len(allnames)==len(set(allnames))==60 and all(len(v)==1 for v in allfamilies.values())
# CPU simulation of the aura alpha envelope, not the actual model output.
ref=np.array(Image.open(root/'reference_livre_64.png').convert('RGBA'));assert ref.shape==(64,64,4)
opaque=ref[:,:,3]>127;mask=np.array(Image.open(root/'masques_pages_ombres_aura.png').convert('RGB'))[:,:,2]>127
p=np.pad(opaque,8);dist=np.full((64,64),9,np.int32)
for dy in range(-8,9):
 for dx in range(-8,9):
  d=max(abs(dx),abs(dy));hit=p[8+dy:72+dy,8+dx:72+dx];dist[hit]=np.minimum(dist[hit],d)
for radius in range(1,9):
 valid=(~opaque)&(dist>0)&(dist<=radius)&(mask|(dist==1))
 fade=np.ceil(((radius+1-dist)/(radius+1))*8)/8
 alpha=np.where(valid,np.where(dist==1,.30,.12)*fade,0)
 assert np.all(alpha[(~opaque)&(dist==1)]>0) and not alpha[opaque].any()
 assert alpha.min()>=0 and alpha.max()<1
 if radius>1:
  vals=[float(np.max(alpha[valid&(dist==d)])) for d in range(1,radius+1) if np.any(valid&(dist==d))]
  assert all(a>=b for a,b in zip(vals,vals[1:])),vals
 img=np.zeros((64,64,4),np.uint8);img[:,:,3]=np.rint(alpha*255).astype('uint8');buf=BytesIO();Image.fromarray(img).save(buf,format='PNG');buf.seek(0)
 assert np.array_equal(np.array(Image.open(buf))[:,:,3],img[:,:,3])
print('PASS: 60 unique enchantments; family groups not split across lots; synthetic external alpha fade and continuous one-pixel halo.')
print('NOT TESTED: actual ComfyUI/Cloud runtime, GPU load, model inference, generated aura geometry, actual PNG output or visual quality.')
