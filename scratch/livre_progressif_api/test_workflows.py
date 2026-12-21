import sys,json,base64,io,importlib.util
from pathlib import Path
from PIL import Image
ROOT=Path('deliverables/livres_progressifs_pixellab')
spec=importlib.util.spec_from_file_location('engine',ROOT/'custom_node/engine.py'); eng=importlib.util.module_from_spec(spec);spec.loader.exec_module(eng)
ref=Image.open(eng.REFERENCE).convert('RGBA'); m=eng.masks()
assert ref.size==(64,64)
# Each source pixel is accounted for and outside / interior agree with transparency.
for y in range(64):
 for x in range(64): assert (m['fond'].getpixel((x,y))==255)==(ref.getpixel((x,y))[3]==0)
mask,enabled=eng.mask_for_level(m,3,3,'dernier'); assert enabled
assert not eng.mask_for_level(m,2,3,'dernier')[1]
assert eng.mask_for_level(m,3,10,'positions_3_4_5')[1]
assert not eng.mask_for_level(m,3,3,'aucun')[1]
prev=ref.copy(); prev.putpixel((28,28),(1,2,3,255))
# Mock the transport: prove the original is init_image and previous is the edited image.
def decode_payload(obj): return Image.open(io.BytesIO(base64.b64decode(obj['base64']))).convert('RGBA')
class R:
 def __init__(self,payload): self.payload=payload
 def __enter__(self): return self
 def __exit__(self,*args): pass
 def read(self,*a): return json.dumps({'image':eng.image_payload(ref)}).encode()
 def readline(self,*a): return self.read()
 def close(self): pass
def fake_open(req,timeout):
 p=json.loads(req.data)
 assert req.full_url=='https://api.pixellab.ai/v2/inpaint'
 assert decode_payload(p['init_image']).tobytes()==ref.tobytes()
 assert decode_payload(p['inpainting_image']).tobytes()==prev.tobytes()
 assert p['image_size']=={'width':64,'height':64} and p['seed']==42
 assert decode_payload(p['mask_image']).convert('L').tobytes()==mask.tobytes()
 assert (202,203,204) in list(decode_payload(p['color_image']).convert('RGB').getdata())
 return R(p)
result=eng.request(ref,prev,mask,'test',42,[(11,12,13),(21,22,23),(31,32,33)],(10,20,30),(211,162,22),(202,203,204),key='not-a-real-key',opener=fake_open)
assert result.tobytes()==ref.tobytes()
# Simulated opaque noisy model result: exact protected material, outline and
# alpha inside original, 4×4 grid, palette and same band and gold.
gen=Image.new('RGBA',(64,64),(101,22,80,255)); pal=[(10,20,30),(80,90,100),(150,160,170)]; band=(7,8,9);gold=(211,162,22); aura=(220,221,222)
out=eng.compose(ref,prev,gen,m,mask,pal,band,gold,aura,True)
for y in range(64):
 for x in range(64):
  typ=next(k for k in eng.KINDS if m[k].getpixel((x,y))==255); pix=out.getpixel((x,y))
  if typ in ('pages','contour'): assert pix==ref.getpixel((x,y))
  if typ=='cuir': assert pix[:3] in pal and pix[3]==255
  if typ=='bandeau': assert pix==(*band,255)
  if typ=='boucle': assert pix==(*gold,255)
  if typ=='fond' and mask.getpixel((x,y))==0: assert pix[3]==0
for y in range(0,64,4):
 for x in range(0,64,4): assert len(set(out.crop((x,y,x+4,y+4)).getdata()))==1
manifest=json.loads((ROOT/'niveaux_et_prompts.json').read_text());assert len(manifest)==50
expected=sum(e['maximum_normal'] for e in manifest);assert expected==264
for path in [ROOT/'workflow_50_enchantements.json',*(ROOT/'workflows').glob('*.json')]:
 w=json.loads(path.read_text());n={node['id']:node for node in w['nodes']};links={v[0]:v for v in w['links']}
 assert len(n)==len(w['nodes']) and len(links)==len(w['links'])
 for l in links.values():
  _,s,si,d,di,t=l
  assert n[s]['outputs'][si]['type']==t==n[d]['inputs'][di]['type']
  assert l[0] in n[s]['outputs'][si]['links'] and n[d]['inputs'][di]['link']==l[0]
 levels=[x for x in n.values() if x['type']=='DLBLivreNiveauPixelLab']; saves=[x for x in n.values() if x['type']=='SaveImage']
 assert len(levels)==len(saves)==(expected if path.name.startswith('workflow_50_') else next(e['maximum_normal'] for e in manifest if path.name==f"{e['index']:03d}_{e['enchantment']}.json"))
 consent=[x for x in n.values() if x['type']=='DLBLivreAutorisation']; assert len(consent)==1 and consent[0]['widgets_values']==[False]
 for node in levels:
  ins=node['inputs']; level=node['widgets_values'][1]
  source=n[links[ins[1]['link']][1]]
  if level==1: assert source['type']=='DLBLivreBase'
  else: assert source['type']=='DLBLivreNiveauPixelLab' and source['widgets_values'][1]==level-1 and source['widgets_values'][0]==node['widgets_values'][0]
  assert n[links[ins[0]['link']][1]]['type']=='DLBLivreBase'
print('OK: référence et six masques, API simulée sans réseau, protections synthétiques, 51 graphes, 264 niveaux, chaînes et garde payante.')
print('NON TESTÉ : nœud ComfyUI, import, compte PixelLab, réponse réelle, secrets/réseau et exécution Cloud, images générées.')
# Run the real node classes with a minimal CPU tensor stub and a fake provider;
# this exercises conversions and authorization without installing PyTorch.
import types,numpy as np
class T:
 def __init__(self,a):self.a=np.asarray(a)
 def unsqueeze(self,dim):return T(np.expand_dims(self.a,dim))
 def detach(self):return self
 def cpu(self):return self
 def numpy(self):return self.a
sys.modules['torch']=types.SimpleNamespace(from_numpy=lambda a:T(a))
spec2=importlib.util.spec_from_file_location('dlb_test_package',ROOT/'custom_node/__init__.py',submodule_search_locations=[str(ROOT/'custom_node')]);mod=importlib.util.module_from_spec(spec2);sys.modules[spec2.name]=mod;spec2.loader.exec_module(mod)
original=mod.LivreBase().run()[0]
assert mod.to_image(original).tobytes()==ref.tobytes()
maskt=[T(np.asarray(m[k],dtype=np.float32)[None,:,:]/255) for k in eng.KINDS]
first=manifest[2];lvl=first['niveaux'][0]
args=[original,original,False,*maskt,first['enchantment'],1,first['maximum_normal'],lvl['description'],first['couverture_principale'],first['detail_1'],first['detail_2'],first['bandeau'],'#DEE3E5',first['effets'],lvl['seed']]
try: mod.LivreNiveauPixelLab().run(*args);raise AssertionError('paid guard failed')
except RuntimeError as e: assert 'désactivés' in str(e)
seen=[]
def fake_request(reference, previous, selected, description, seed, palette, band, gold, aura_color):
 seen.append((reference.copy(),previous.copy()));return Image.new('RGBA',(64,64),(90,90,90,255))
mod.engine.request=fake_request;args[2]=True
out1=mod.LivreNiveauPixelLab().run(*args)[0]
args[1]=out1;args[10]=2;args[-1]+=1
out2=mod.LivreNiveauPixelLab().run(*args)[0]
assert len(seen)==2 and seen[0][0].tobytes()==ref.tobytes() and seen[1][1].tobytes()==mod.to_image(out1).tobytes()
print('OK: classes de nœuds exécutées avec tenseurs et fournisseur simulés ; garde, conversions et enchaînement vérifiés.')
