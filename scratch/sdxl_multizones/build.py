#!/usr/bin/env python3
"""Prototype ComfyUI SDXL : masques séparés, sans inférence."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops
import json, shutil, uuid, zipfile
R=Path('deliverables/livres_sdxl_multizones'); R.mkdir(parents=True,exist_ok=True)
A=Path('deliverables/livres_progressifs_pixellab/custom_node')
ref=Image.open(A/'reference.png').convert('RGBA'); ref.save(R/'reference_livre.png')
# These are copies. White is editable. Original prototypes remain untouched.
masks={n:Image.open(A/'masques'/f'{n}.png').convert('L') for n in ('cuir','bandeau','boucle','pages','contour')}
opaque=ref.getchannel('A'); transparent=ImageChops.invert(opaque)
# Restrict effects to transparent pixels within 12 pixels of book; naturally clips at the canvas.
masks['effets']=ImageChops.multiply(opaque.filter(ImageFilter.MaxFilter(25)),transparent)
labels={'cuir':'couverture','bandeau':'bandeau','boucle':'boucle','pages':'pages_protegees','contour':'contour_protege','effets':'effets_exterieurs'}
for key,mask in masks.items():
 name=labels[key];mask.save(R/f'masque_{name}.png')
 helper=ref.convert('RGB').convert('RGBA');helper.putalpha(ImageChops.invert(mask));helper.save(R/f'masque_{name}_maskeditor.png')
entries=json.loads(Path('deliverables/livres_progressifs_pixellab/niveaux_et_prompts.json').read_text())
N=[];L=[]
def node(kind,title,x,y,ins=(),outs=(),widgets=(),size=(270,110)):
 n={'id':len(N)+1,'type':kind,'pos':[x,y],'size':list(size),'flags':{},'order':len(N),'mode':0,'inputs':[{'name':a,'type':b,'link':None} for a,b in ins],'outputs':[{'name':a,'type':b,'links':[]} for a,b in outs],'properties':{'Node name for S&R':kind},'widgets_values':list(widgets),'title':title};N.append(n);return n
def make(kind,title,x,y,inputs,outputs,widgets=(),size=(270,110)):
 n=node(kind,title,x,y,[(a,b) for a,b,_,_ in inputs],outputs,widgets,size)
 for i,(_,typ,src,slot) in enumerate(inputs):
  out=src['outputs'][slot];assert out['type']==typ
  lid=len(L)+1;L.append([lid,src['id'],slot,n['id'],i,typ]);out['links'].append(lid);n['inputs'][i]['link']=lid
 return n
def p(name,typ,n,slot=0):return name,typ,n,slot
def comb(title,a,b,operation,x,y):return make('MaskComposite',title,x,y,[p('destination','MASK',a),p('source','MASK',b)],[('MASK','MASK')],[0,0,operation])
text='''PROTOTYPE NON TESTÉ : ne pas exécuter le graphe complet. 50 enchantements / 264 niveaux ; trois générations par niveau et une passe extérieure supplémentaire pour certains niveaux. Importer les sept images dans les nœuds 01 à 07 et contrôler tous les masques avec MaskEditor. Les masques sont approximatifs. Pages et contour sont protégés. Les effets ne peuvent apparaître que dans la zone extérieure et peuvent être coupés par le bord 64 × 64. La transparence des effets est estimée par seuil : résultat non garanti, retouches possibles. Vérifier modèles et coût avant toute exécution.'''
node('Note','À LIRE — PAS DE LANCEMENT GLOBAL',-1800,-650,[],[],[text],(850,320))
Rnode=node('LoadImage','01 — CHARGER reference_livre.png',-1800,-250,[],[('IMAGE','IMAGE'),('MASK','MASK')],['reference_livre.png','image'],(300,310))
loaded={}
for i,key in enumerate(('cuir','bandeau','boucle','pages','contour','effets'),2):
 name=labels[key];loaded[key]=node('LoadImage',f'{i:02d} — CHARGER masque_{name}_maskeditor.png',-1450,-500+(i-2)*340,[],[('IMAGE','IMAGE'),('MASK','MASK')],[f'masque_{name}_maskeditor.png','image'],(310,310))
# Extract LoadImage MASK to a normal MASK output, then guard against overlap/protected regions.
ms={}
for i,key in enumerate(loaded):
 ms[key]=make('ThresholdMask',f'Masque binaire : {labels[key]}',-1050,-500+i*170,[p('mask','MASK',loaded[key],1)],[('MASK','MASK')],[0.5])
book=make('InvertMask','Silhouette opaque de référence',-1050,700,[p('mask','MASK',Rnode,1)],[('MASK','MASK')])
protect=comb('Protection pages + contour',ms['pages'],ms['contour'],'add',-720,-300)
valid={}
for i,key in enumerate(('cuir','bandeau','boucle')):
 a=comb(f'{key} ∩ silhouette',ms[key],book,'multiply',-720,i*220)
 b=comb(f'{key} moins pages et contour',a,protect,'subtract',-400,i*220)
 if key=='cuir':
  b=comb('Couverture moins bandeau',b,ms['bandeau'],'subtract',-100,i*220)
  b=comb('Couverture moins boucle',b,ms['boucle'],'subtract',200,i*220)
 if key=='bandeau':b=comb('Bandeau moins boucle',b,ms['boucle'],'subtract',-100,i*220)
 valid[key]=b
# No effects can alter any original book pixel, even with an incorrectly drawn aura mask.
valid['effets']=comb('Effets ∩ fond transparent d’origine',ms['effets'],make('InvertMask','Fond transparent de référence',-720,800,[p('mask','MASK',book)],[('MASK','MASK')]),'multiply',-400,800)
upmask={}
for i,key in enumerate(valid):
 a=make('MaskToImage',f'{key} masque vers image',500,i*200,[p('mask','MASK',valid[key])],[('IMAGE','IMAGE')])
 b=make('ImageScale',f'{key} masque vers 512',800,i*200,[p('image','IMAGE',a)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
 upmask[key]=make('ImageToMask',f'{key} masque latent 512',1100,i*200,[p('image','IMAGE',b)],[('MASK','MASK')],['red'])
ref512=make('ImageScale','Référence 512 nearest',-720,-600,[p('image','IMAGE',Rnode)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
canny=make('Canny','Canny référence',-400,-600,[p('image','IMAGE',ref512)],[('IMAGE','IMAGE')],[0.3,0.6])
base=node('CheckpointLoaderSimple','SDXL base 1.0',-100,-600,[],[('MODEL','MODEL'),('CLIP','CLIP'),('VAE','VAE')],['sd_xl_base_1.0.safetensors'])
control=node('ControlNetLoader','ControlNet Canny SDXL',200,-600,[],[('CONTROL_NET','CONTROL_NET')],['diffusers_xl_canny_full.safetensors'])
neg=make('CLIPTextEncode','NÉGATIF COMMUN',500,-600,[p('clip','CLIP',base,1)],[('CONDITIONING','CONDITIONING')],['blurry, smooth, 3d render, gradient, soft edges, realistic, deformed book, text, letters, extra book, anti-aliased, noisy pixels, background scenery'],(400,180))
directions={
 'cuir':'EDIT ONLY THE COVER. The broad leather top is a closed slanted rhombus viewed isometrically. Preserve its stepped outline and its junction with the page block and ribbon. Develop coarse integrated material textures, not a pasted icon. Main cover color {cover}; details {d1} and {d2}.',
 'bandeau':'EDIT ONLY THE RIBBON. It is one continuous solid diagonal band crossing the top cover, passing under the clasp, and continuing down the front. Keep both segments aligned and attached, uniformly colored {ribbon}. No break or floating strip.',
 'boucle':'EDIT ONLY THE CLASP. Preserve its existing tiny position and blocky outline at the ribbon junction. Keep the clasp gold by default, rather than adding a symbol or extra object.',
 'effets':'EDIT ONLY THE EXTERIOR BACKGROUND. Black background must remain black except for sparse discrete bright chunky effect shapes attached to the book. Effects follow this movement and subject: {motion}. Make effects much lighter than and distinct from the book colors. Avoid fog filling the background, halos of solid color, text, or detached objects.'}
counts={'levels':0,'effects':0,'samplers':0}
for row,e in enumerate(entries):
 prev=Rnode; visible=book
 for it in e['niveaux']:
  level=it['niveau'];counts['levels']+=1
  # Exterior effects are enabled only from level III, where previous material inventory marked them.
  effect=level>=3 and (e['effets']=='positions_3_4_5' or (e['effets']=='dernier' and level==e['maximum_normal']))
  stages=['cuir','bandeau','boucle']+(['effets'] if effect else [])
  if effect:counts['effects']+=1
  for stage,key in enumerate(stages):
   x=(level-1)*11200+stage*2700;y=1800+row*3000;tag=f"{e['index']:03d} {e['enchantment']} niveau {level} — {labels[key]}"
   d=directions[key].format(cover=e['couverture_principale'],d1=e['detail_1'],d2=e['detail_2'],ribbon=e['bandeau'],motion=e['motion'])
   if e['enchantment']=='miasma_shroud' and key=='cuir':d+=' Show dirty swamp green and distinct yellow warts.'
   prompt=it['description']+'\n\nSPECIFIC MASKED PASS: '+d+' Preserve already edited areas and original pages. Crisp Minecraft pixel art, strong flat colors, large blocks.'
   enc=make('CLIPTextEncode',tag+' — consigne',x,y,[p('clip','CLIP',base,1)],[('CONDITIONING','CONDITIONING')],[prompt],(420,330))
   c=make('ControlNetApplyAdvanced',tag+' — Canny',x+450,y,[p('positive','CONDITIONING',enc),p('negative','CONDITIONING',neg),p('control_net','CONTROL_NET',control),p('image','IMAGE',canny),p('vae','VAE',base,2)],[('positive','CONDITIONING'),('negative','CONDITIONING')],[0.85,0.0,1.0],(270,180))
   up=make('ImageScale',tag+' — image précédente 512',x,y+400,[p('image','IMAGE',prev)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled'])
   va=make('VAEEncode',tag+' — encode',x+300,y+400,[p('pixels','IMAGE',up),p('vae','VAE',base,2)],[('LATENT','LATENT')])
   lm=make('SetLatentNoiseMask',tag+' — masque latent',x+600,y+400,[p('samples','LATENT',va),p('mask','MASK',upmask[key])],[('LATENT','LATENT')])
   ks=make('KSampler',tag+' — génération',x+750,y,[p('model','MODEL',base),p('positive','CONDITIONING',c),p('negative','CONDITIONING',c,1),p('latent_image','LATENT',lm)],[('LATENT','LATENT')],[it['seed']+stage*1000003,'fixed',24,7.0,'euler','normal',0.6],(280,300));counts['samplers']+=1
   dec=make('VAEDecode',tag+' — décoder',x+1050,y,[p('samples','LATENT',ks),p('vae','VAE',base,2)],[('IMAGE','IMAGE')])
   down=make('ImageScale',tag+' — 64 nearest',x+1350,y,[p('image','IMAGE',dec)],[('IMAGE','IMAGE')],['nearest-exact',64,64,'disabled'])
   q=make('ImageQuantize',tag+' — 32 couleurs sans trame',x+1650,y,[p('image','IMAGE',down)],[('IMAGE','IMAGE')],[32,'none'])
   if key=='effets':
    # Brightness threshold on maximum RGB component, intersected with editable exterior.
    channels=[]
    for z,ch in enumerate(('red','green','blue')):
     cm=make('ImageToMask',tag+' — canal '+ch,x+1650,y+300+z*150,[p('image','IMAGE',q)],[('MASK','MASK')],[ch])
     channels.append(make('ThresholdMask',tag+' — seuil '+ch,x+1950,y+300+z*150,[p('mask','MASK',cm)],[('MASK','MASK')],[0.35]))
    bright=comb(tag+' — luminosité RV',channels[0],channels[1],'or',x+2250,y+350)
    bright=comb(tag+' — luminosité RVB',bright,channels[2],'or',x+2550,y+350)
    selected=comb(tag+' — effets uniquement à l’extérieur',bright,valid[key],'multiply',x+2850,y+350)
    # Preserve visible particles from previous levels even when this level generates none.
    visible=comb(tag+' — alpha livre + effets précédents + nouveaux',visible,selected,'or',x+3150,y+350)
    mask=selected
   else:mask=valid[key]
   prev=make('ImageCompositeMasked',tag+' — collage strict',x+2000,y,[p('destination','IMAGE',prev),p('source','IMAGE',q),p('mask','MASK',mask)],[('IMAGE','IMAGE')],[0,0,False])
  alpha=make('InvertMask',tag+' — alpha final',x+2300,y+300,[p('mask','MASK',visible)],[('MASK','MASK')])
  rgba=make('JoinImageWithAlpha',tag+' — image avec transparence',x+2300,y,[p('image','IMAGE',prev),p('alpha','MASK',alpha)],[('IMAGE','IMAGE')])
  make('SaveImage',f"{e['index']:03d} {e['enchantment']} niveau {level} — SORTIE PNG",x+2600,y,[p('images','IMAGE',rgba)],[],[f"livres_multizones/{e['index']:03d}_{e['enchantment']}/niveau_{level:02d}"])
w={'id':str(uuid.uuid4()),'revision':0,'last_node_id':len(N),'last_link_id':len(L),'nodes':N,'links':L,'groups':[],'config':{},'extra':{},'version':0.4}
(R/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print(counts, len(N),'nodes',len(L),'links')
