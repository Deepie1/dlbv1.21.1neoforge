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
assert counts==collections.Counter({'SaveImage':39,'GLSLShader':98,'PrimitiveInt':51,'RDFlow64Generate':17,'LoadImage':4,'Note':1,'JoinImageWithAlpha':1,'RDFlow64Loader':1})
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
  ins={x['name']:x for x in v['inputs']};title=v['title']
  if 'composition 2D' in title:ni,nc=5,(5 if int(title[:3]) in (1,17,18,19) else 4)
  elif 'aura et ombres' in title:ni,nc=4,1
  elif 'détecter la zone opaque' in title:ni,nc=1,0
  elif 'recentrer le motif' in title:ni,nc=2,0
  else:raise AssertionError(title)
  assert all(ins[f'images.image{i}']['link'] is not None for i in range(ni))
  assert all(ins[f'ints.u_int{i}']['link'] is not None for i in range(nc))
  assert all(n[links[ins[f'ints.u_int{i}']['link']][1]]['type']=='PrimitiveInt' for i in range(nc))
  assert v['widgets_values'][0]==v['widgets_values_named']['fragment_shader'] and v['widgets_values'][1]=='from_input'
  if 'aura et ombres' in v['title']:
   match=re.match(r'^(\d{3}).*niveau (\d{2})/',v['title']);assert match
   ix,lv=map(int,match.groups());radius=m[ix-1]['aura_radii'][lv-1]
   assert bool(radius)==(lv in m[ix-1]['aura_levels'])
   assert f'max(abs(x),abs(y))<={radius}' in v['widgets_values'][0]
   assert 'vec4 v=top(u_image1,xy);' in v['widgets_values'][0]
ref=np.array(Image.open(p/'reference_livre_64.png').convert('RGBA'));A=np.array(Image.open(p/'masques_livre_couverture_bande_boucle.png').convert('RGB'))>127;B=np.array(Image.open(p/'masques_pages_ombres_aura.png').convert('RGB'));pages=B[:,:,0]>127;shade=B[:,:,1]>0;aura=B[:,:,2]>127
cover,band,clasp=A[:,:,0],A[:,:,1],A[:,:,2];opaque=ref[:,:,3]>0
assert ref.shape==(64,64,4) and all(np.count_nonzero(x)>0 for x in (cover,band,clasp,pages,shade,aura))
assert not np.any(cover&band) and not np.any((cover|band|clasp)&pages) and not np.any((cover|band)&clasp)
assert not np.any((shade&pages)|(shade&clasp)) and not np.any(aura&opaque)
# Synthetic sampling exercises geometry and masks, not generated art.
y,x=np.indices((64,64));spr=np.fromfunction(lambda y,x:(x-32)**2+(y-32)**2<22**2,(64,64))
dx=x+.5-36;dy=y+.5-4;u=(20*dx+40*dy)/1440*64;v=(-20*dx+32*dy)/1440*64
def placed(boxes,u,v,clip):
 out=np.zeros((64,64),bool)
 for left,top,size in boxes:
  xx=np.floor((u-left)*64/size).astype(int);yy=np.floor((v-top)*64/size).astype(int)
  inside=(xx>=0)&(xx<64)&(yy>=0)&(yy<64)
  out|=inside&spr[np.clip(yy,0,63),np.clip(xx,0,63)]
 return out&clip
def ring(radius):
 padded=np.pad(opaque,8);near=np.zeros_like(opaque)
 for dy in range(-radius,radius+1):
  for dx in range(-radius,radius+1):near|=padded[8+dy:72+dy,8+dx:72+dx]
 return near&aura&~opaque
for e in m:
 covers=[]
 for i,(bs,r) in enumerate(zip(e['placements'],e['aura_radii'])):
  lv=i+1;main=bs[-1][2];old=round(15+15*lv/e['levels'])
  if e['index']==1:assert bs==[[0,0,64]]
  else:assert main>old and main<=64 and main<=3*old
  covers.append(placed(bs,u,v,cover))
  assert covers[-1].any() and bool(r)==(lv in e['aura_levels'])
  if r:assert ring(r).any() and not (ring(r)&opaque).any()
 if e['index']!=1:assert all(np.any(a^b) for a,b in zip(covers,covers[1:]))
 if e['index'] in (1,2):
  rs=[e['aura_radii'][k-1] for k in e['aura_levels']]
  assert all(a<b and np.all(~ring(a)|ring(b)) for a,b in zip(rs,rs[1:]))
print('PASS graph',len(n),'nodes',len(links),'links; 17 fixed-seed generators; correct aura activation; 51 colour controls; masks protected; synthetic adjacent levels and active auras differ.')
validator=Path('scratch/rdflow_10_corrige/check_glsl.cjs')
if Path('/tmp/glsl-npm/node_modules/@webgpu/glslang').exists():
 for v in n.values():
  if v['type']=='GLSLShader':
   with tempfile.NamedTemporaryFile('w',suffix='.frag') as f:
    f.write(v['widgets_values'][0]);f.flush();subprocess.run(['node',str(validator),f.name],stdout=subprocess.DEVNULL,check=True)
 print('PASS adapted GLSL ES 3.10 syntax: 98 shaders. No ES 3.00 runtime, ComfyUI, Cloud or RD Flow inference test.')
