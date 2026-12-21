#!/usr/bin/env python3
"""Construct a single experimental SDXL / Canny / masked img2img graph.
No network calls, model inference, or edits to the source images.
"""
from pathlib import Path
import json, re, shutil, uuid, zipfile
from PIL import Image

root=Path('deliverables/livres_sdxl_canny64'); root.mkdir(parents=True,exist_ok=True)
asset=Path('deliverables/livres_progressifs_pixellab/custom_node')
shutil.copy2(asset/'reference.png',root/'reference_livre.png')
shutil.copy2(asset/'masques'/'cuir.png',root/'masque_couverture.png')
# MaskEditor works with transparency, while the source mask is white=editable.
# Create a separate helper: retain original mask untouched, alpha=0 in editable area.
with Image.open(asset/'reference.png') as original, Image.open(asset/'masques'/'cuir.png') as cover:
 editable=cover.convert('L').point(lambda v: 255-v)
 helper=original.convert('RGB').convert('RGBA');helper.putalpha(editable)
 helper.save(root/'masque_couverture_maskeditor.png')
entries=json.loads(Path('deliverables/livres_progressifs_pixellab/niveaux_et_prompts.json').read_text())
assert len(entries)==50 and sum(e['maximum_normal'] for e in entries)==264
nodes=[];links=[]

def node(kind,title,x,y,inputs,outputs,widgets=(),size=(260,110)):
 n={'id':len(nodes)+1,'type':kind,'pos':[x,y],'size':list(size),'flags':{},'order':len(nodes),'mode':0,
    'inputs':[{'name':name,'type':typ,'link':None} for name,typ in inputs],
    'outputs':[{'name':name,'type':typ,'links':[]} for name,typ in outputs],
    'properties':{'Node name for S&R':kind},'widgets_values':list(widgets),'title':title}
 nodes.append(n);return n

def connect(a,slot,b,name):
 pos=next(i for i,v in enumerate(b['inputs']) if v['name']==name)
 assert b['inputs'][pos]['link'] is None
 o=a['outputs'][slot];inp=b['inputs'][pos]; assert o['type']==inp['type'],(a['type'],b['type'],name)
 lid=len(links)+1;links.append([lid,a['id'],slot,b['id'],pos,o['type']]);o['links'].append(lid);inp['link']=lid

def make(kind,title,x,y,inp,out,values=(),size=(260,110)):
 n=node(kind,title,x,y,[(k,t) for k,t,_,_ in inp],out,values,size)
 for name,typ,src,slot in inp:connect(src,slot,n,name)
 return n

def port(name,typ,src,slot=0):return name,typ,src,slot

note='''LIVRES SDXL + CANNY + MASQUE — 50 enchantements / 264 niveaux. ATTENTION : une exécution complète peut lancer 264 générations facturées ; ne pas lancer sans vérifier les réglages. Charger reference_livre.png et masque_couverture_maskeditor.png dans les deux nœuds CHARGER. Modifier le second avec MaskEditor si nécessaire. Le masque blanc = couverture éditable ; vérifiez-le et corrigez-le si nécessaire. Le modèle SDXL et un ControlNet Canny compatible SDXL doivent être disponibles ; le ControlNet indiqué n’est pas garanti préinstallé dans Cloud. Canny 0,85 est un guidage, pas un verrou. Le collage final 64 × 64 protège les pixels hors masque et reprend la transparence d’origine. Cette version modifie uniquement la couverture : pas d’aura extérieure. Quantification 32 couleurs sur la génération avant collage : pas une limite de 32 couleurs sur le résultat final ni de trois couleurs par matière. Non testé sur Cloud ; vérifier la fidélité visuelle et les coûts avant de produire les niveaux.'''
node('Note','LISEZ-MOI — NE PAS LANCER AVANT VÉRIFICATION',-1200,-600,[],[],[note],(760,320))
ref=node('LoadImage','01 — CHARGER reference_livre.png',-1200,-170,[],[('IMAGE','IMAGE'),('MASK','MASK')],['reference_livre.png','image'],(300,310))
maskimage=node('LoadImage','02 — CHARGER masque_couverture_maskeditor.png',-1200,230,[],[('IMAGE','IMAGE'),('MASK','MASK')],['masque_couverture_maskeditor.png','image'],(300,310))
mask=maskimage  # output MASK: Comfy LoadImage inverts alpha (transparent = editable)
mask512a=make('MaskToImage','04 — Masque vers image',-480,230,[port('mask','MASK',mask,1)],[('IMAGE','IMAGE')])
mask512b=make('ImageScale','05 — Masque vers 512 nearest',-180,230,[port('image','IMAGE',mask512a)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
mask512=make('ImageToMask','06 — Masque 512 pour inpainting',120,230,[port('image','IMAGE',mask512b)],[('MASK','MASK')],['red'])
ref512=make('ImageScale','07 — Référence 512 nearest',-800,-170,[port('image','IMAGE',ref)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
canny=make('Canny','08 — Canny de la référence',-480,-170,[port('image','IMAGE',ref512)],[('IMAGE','IMAGE')],[0.3,0.6])
base=node('CheckpointLoaderSimple','09 — SDXL base 1.0',-480,-550,[],[('MODEL','MODEL'),('CLIP','CLIP'),('VAE','VAE')],['sd_xl_base_1.0.safetensors'],(320,100))
control=node('ControlNetLoader','10 — ControlNet Canny compatible SDXL',-120,-550,[],[('CONTROL_NET','CONTROL_NET')],['diffusers_xl_canny_full.safetensors'],(330,100))
neg=make('CLIPTextEncode','11 — NÉGATIF COMMUN',260,-500,[port('clip','CLIP',base,1)],[('CONDITIONING','CONDITIONING')],['blurry, smooth, 3d render, gradient, soft edges, realistic, deformed book, text, letters, extra book, anti-aliased, noisy pixels'],(400,180))
for row,e in enumerate(entries):
 prev=ref; y=700+row*1650
 for item in e['niveaux']:
  level=item['niveau']; x=(level-1)*3200
  prefix=f"{e['index']:03d} {e['enchantment']} niv {level}/{e['maximum_normal']}"
  prompt=item['description']
  # Remove provider-specific or exterior-effect promises; this graph edits only the cover.
  prompt=prompt.replace('Any exterior effect must follow this theme:', 'Suggested thematic motion on the cover:')
  prompt=prompt.replace('Only change masked areas. The model receives the original reference and the previous level.', 'Keep edits within the cover. A mask protects the rest of the book.')
  prompt += ('\n\nCover palette guide: main '+e['couverture_principale']+', details '+e['detail_1']+' and '+e['detail_2']+
             '. Flat crisp Minecraft-style pixel art. Keep all effects within the cover; no marks outside it.')
  enc=make('CLIPTextEncode',prefix+' — prompt positif',x,y,[port('clip','CLIP',base,1)],[('CONDITIONING','CONDITIONING')],[prompt],(430,310))
  c=make('ControlNetApplyAdvanced',prefix+' — Canny 0,85',x+480,y,[port('positive','CONDITIONING',enc),port('negative','CONDITIONING',neg),port('control_net','CONTROL_NET',control),port('image','IMAGE',canny),port('vae','VAE',base,2)],[('positive','CONDITIONING'),('negative','CONDITIONING')],[0.85,0.0,1.0],(270,200))
  up=make('ImageScale',prefix+' — image précédente 512',x,y+410,[port('image','IMAGE',prev)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
  vae=make('VAEEncode',prefix+' — encode image précédente',x+310,y+410,[port('pixels','IMAGE',up),port('vae','VAE',base,2)],[('LATENT','LATENT')])
  lat=make('SetLatentNoiseMask',prefix+' — masque inpainting',x+620,y+410,[port('samples','LATENT',vae),port('mask','MASK',mask512)],[('LATENT','LATENT')])
  sample=make('KSampler',prefix+' — img2img',x+950,y+100,[port('model','MODEL',base),port('positive','CONDITIONING',c),port('negative','CONDITIONING',c,1),port('latent_image','LATENT',lat)],[('LATENT','LATENT')],[item['seed'],'fixed',24,7.0,'euler','normal',0.6],(280,300))
  dec=make('VAEDecode',prefix+' — décoder',x+1260,y+100,[port('samples','LATENT',sample),port('vae','VAE',base,2)],[('IMAGE','IMAGE')])
  down=make('ImageScale',prefix+' — 64 × 64 nearest',x+1570,y+100,[port('image','IMAGE',dec)],[('IMAGE','IMAGE')],['nearest-exact',64,64,'disabled'])
  quant=make('ImageQuantize',prefix+' — 32 couleurs sans trame',x+1880,y+100,[port('image','IMAGE',down)],[('IMAGE','IMAGE')],[32,'none'])
  composite=make('ImageCompositeMasked',prefix+' — collage strict couverture',x+2190,y+100,[port('destination','IMAGE',prev),port('source','IMAGE',quant),port('mask','MASK',mask,1)],[('IMAGE','IMAGE')],[0,0,False])
  rgba=make('JoinImageWithAlpha',prefix+' — transparence originale',x+2500,y+100,[port('image','IMAGE',composite),port('alpha','MASK',ref,1)],[('IMAGE','IMAGE')])
  make('SaveImage',prefix+' — SORTIE PNG',x+2790,y+100,[port('images','IMAGE',rgba)],[],[f"livres_sdxl/{e['index']:03d}_{e['enchantment']}/niveau_{level:02d}"],(270,120))
  prev=composite
workflow={'id':str(uuid.uuid4()),'revision':0,'last_node_id':len(nodes),'last_link_id':len(links),'nodes':nodes,'links':links,'groups':[],'config':{},'extra':{},'version':0.4}
(root/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+'\n')
print(f'{len(nodes)} nodes / {len(links)} links / {len(entries)} enchantments / 264 levels')
# Strict static wiring checks. No ComfyUI or model is run here.
ns={n['id']:n for n in nodes}; ls={l[0]:l for l in links}
assert len(ns)==len(nodes) and len(ls)==len(links)
for lid,s,si,d,di,typ in links:
 assert ns[s]['outputs'][si]['type']==typ==ns[d]['inputs'][di]['type']
 assert lid in ns[s]['outputs'][si]['links'] and ns[d]['inputs'][di]['link']==lid
assert sum(n['type']=='KSampler' for n in nodes)==264
assert sum(n['type']=='SaveImage' for n in nodes)==264
for n in nodes:
 if n['type']=='KSampler': assert n['widgets_values'][-1]==0.6
print('Static graph and 264 samplers checked; no real ComfyUI run performed.')
