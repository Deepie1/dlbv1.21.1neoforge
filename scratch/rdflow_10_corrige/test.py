#!/usr/bin/env python3
"""Offline graph/GLSL syntax/geometry checks; not a ComfyUI or model test."""
from pathlib import Path
from PIL import Image
import numpy as np,collections,json,re,subprocess,tempfile
p=Path('deliverables/rdflow_10_corrige');w=json.loads((p/'workflow_unique_10_enchantements_corrige.json').read_text());m=json.loads(Path('scratch/rdflow_10_corrige/manifest.json').read_text())
n={v['id']:v for v in w['nodes']};links={v[0]:v for v in w['links']};counts=collections.Counter(v['type'] for v in n.values())
assert len(n)==len(w['nodes']) and len(links)==len(w['links'])
for lid,s,ss,d,ds,t in links.values():
 assert n[s]['order']<n[d]['order'] and n[s]['outputs'][ss]['type']==t==n[d]['inputs'][ds]['type'] and lid in n[s]['outputs'][ss]['links'] and n[d]['inputs'][ds]['link']==lid
assert counts==collections.Counter({'SaveImage':39,'GLSLShader':78,'PrimitiveInt':50,'RDFlow64Generate':17,'LoadImage':4,'Note':1,'JoinImageWithAlpha':1,'RDFlow64Loader':1})
assert [v['levels'] for v in m]==[10,5,3,3,3,3,3,3,3,3]
assert [v['aura_levels'] for v in m]==[[5,6,7,8,9,10],[3,4,5],[],[],[],[3],[3],[3],[3],[3]]
for v in n.values():
 if v['type']=='RDFlow64Generate':assert v['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1] and len(v['widgets_values'][8].split(','))==3
 if v['type']=='PrimitiveInt':
  assert v['widgets_values'][1]=='fixed' and v['inputs'][0]['name']=='value'
  if any(x in v['title'] for x in ('couleur boucle','couleur pages','couleur aura')):assert v['widgets_values'][0]==16777216
 if v['type']=='SaveImage':
  link=links[v['inputs'][0]['link']];origin=n[link[1]]
  assert origin['type']=='GLSLShader' and 'aura et ombres' in origin['title'] and link[2]==0
  # Both shaders infer their output size from their first input: final shader
  # -> composition -> JoinImageWithAlpha -> 64x64 reference image.
  def source(node, port):
   input_=next(i for i in node['inputs'] if i['name']==port)
   return n[links[input_['link']][1]]
  comp=source(origin,'images.image0');joined=source(comp,'images.image0')
  assert comp['type']=='GLSLShader' and comp['widgets_values'][1]=='from_input'
  assert origin['widgets_values'][1]=='from_input' and joined['type']=='JoinImageWithAlpha'
  image=source(joined,'image');assert image['type']=='LoadImage'
  assert image['widgets_values'][0]=='reference_livre_64.png'
  assert re.search(r'/niveau_\d{2}_64$',v['widgets_values'][0])
 if v['type']=='GLSLShader':
  ins={x['name']:x for x in v['inputs']};compo='composition 2D' in v['title'];ni=5 if compo else 4;nc=4 if compo else 1
  assert all(ins[f'images.image{i}']['link'] is not None for i in range(ni))
  assert all(ins[f'ints.u_int{i}']['link'] is not None for i in range(nc))
  assert all(n[links[ins[f'ints.u_int{i}']['link']][1]]['type']=='PrimitiveInt' for i in range(nc))
  assert v['widgets_values'][0]==v['widgets_values_named']['fragment_shader'] and v['widgets_values'][1]=='from_input'
  if 'aura et ombres' in v['title']:
   match=re.match(r'^(\d{3}).*niveau (\d{2})/',v['title']);assert match
   ix,lv=map(int,match.groups());enabled=lv in m[ix-1]['aura_levels']
   assert ('if(1==1' in v['widgets_values'][0]) == enabled
ref=np.array(Image.open(p/'reference_livre_64.png').convert('RGBA'));A=np.array(Image.open(p/'masques_livre_couverture_bande_boucle.png').convert('RGB'))>127;B=np.array(Image.open(p/'masques_pages_ombres_aura.png').convert('RGB'));pages=B[:,:,0]>127;shade=B[:,:,1]>0;aura=B[:,:,2]>127
cover,band,clasp=A[:,:,0],A[:,:,1],A[:,:,2];opaque=ref[:,:,3]>0
assert ref.shape==(64,64,4) and all(np.count_nonzero(x)>0 for x in (cover,band,clasp,pages,shade,aura))
assert not np.any(cover&band) and not np.any((cover|band|clasp)&pages) and not np.any((cover|band)&clasp)
assert not np.any((shade&pages)|(shade&clasp)) and not np.any(aura&opaque)
# Offline synthetic aura sprite sampling, clipped exactly to background + aura mask.
y,x=np.indices((64,64));spr=np.fromfunction(lambda y,x:(x-32)**2+(y-32)**2<22**2,(64,64))
placed=np.zeros((64,64),bool)
for left,top,size in [(2,-2,25),(37,-2,25),(-3,26,25),(41,26,25)]:
 xx=np.floor((x+.5-left)*64/size).astype(int);yy=np.floor((y+.5-top)*64/size).astype(int);inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64);placed|=inside&spr[np.clip(yy,0,63),np.clip(xx,0,63)]
visible=placed&aura&~opaque;assert visible.sum()>0 and not np.any(visible&opaque)
# Same synthetic cover sprite geometry, distinct neighbouring levels.
dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
for e in m:
 out=[]
 for boxes in e['placements']:
  paint=np.zeros((64,64),bool)
  for left,top,size in boxes:
   xx=np.floor((u-left)*64/size).astype(int);yy=np.floor((v-top)*64/size).astype(int);inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64);paint|=inside&spr[np.clip(yy,0,63),np.clip(xx,0,63)]
  out.append(paint&cover)
 assert all(z.sum()>0 for z in out) and all(np.any(a^b) for a,b in zip(out,out[1:]))
print('PASS graph',len(n),'nodes',len(links),'links; 17 fixed-seed generators; correct old aura activation; 50 colour controls; masks protected; synthetic aura pixels',int(visible.sum()),'; synthetic adjacent levels differ.')
validator=Path('scratch/rdflow_10_corrige/check_glsl.cjs')
if Path('/tmp/glsl-npm/node_modules/@webgpu/glslang').exists():
 for v in n.values():
  if v['type']=='GLSLShader':
   with tempfile.NamedTemporaryFile('w',suffix='.frag') as f:
    f.write(v['widgets_values'][0]);f.flush();subprocess.run(['node',str(validator),f.name],stdout=subprocess.DEVNULL,check=True)
 print('PASS adapted GLSL ES 3.10 syntax: 78 shaders. No ES 3.00 runtime, ComfyUI, Cloud or RD Flow inference test.')
