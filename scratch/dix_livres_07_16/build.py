#!/usr/bin/env python3
"""Append registry 007-016 to the user's saved Miasme graph. No inference."""
import copy,json,re,uuid,math,subprocess
from pathlib import Path
from collections import defaultdict,deque,Counter
p=Path('scratch/dix_livres_07_16');w=json.loads((p/'source_utilisateur.json').read_text());entries=json.loads((p/'niveaux_source.json').read_text())[6:16]
nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};templates=copy.deepcopy(nodes);nid=max(nodes);lid=max(links);assert len(entries)==10 and len(nodes)==356

def add(template,title,inputs=(),widgets=None):
 global nid,lid
 nid+=1;n=copy.deepcopy(templates[template]);n['id']=nid;n['title']=title;n['order']=0;n['pos']=[0,0]
 for v in n.get('inputs',[]):v['link']=None
 for o in n.get('outputs',[]):o['links']=[]
 if widgets is not None:
  n['widgets_values']=list(widgets)
  if 'widgets_values_named' in n:
   keys=list(n['widgets_values_named']);assert len(keys)==len(widgets),(template,keys,widgets)
   n['widgets_values_named']=dict(zip(keys,widgets))
 nodes[nid]=n
 for name,source,slot in inputs:
  i=next(i for i,x in enumerate(n['inputs']) if x['name']==name);v=n['inputs'][i];out=nodes[source]['outputs'][slot]
  assert v['type']==out['type'] and v.get('link') is None
  lid+=1;links[lid]=[lid,source,slot,nid,i,v['type']];out['links']=out.get('links') or [];out['links'].append(lid);v['link']=lid
 return nid

def param(name,id,slot=0):return (name,id,slot)
def color(hexstr):return int(hexstr.removeprefix('#'),16)
def rgb(s):return tuple(int(s[i:i+2],16) for i in (1,3,5))
def hex_rgb(v):return '#'+''.join(f'{max(0,min(255,round(x))):02X}' for x in v)
def brightness(v):return .2126*v[0]+.7152*v[1]+.0722*v[2]
def palette(e):
 main=rgb(e['couverture_principale']);dark=rgb(e['detail_1']);highlight=rgb(e['detail_2'])
 # The source tempest accent was darker than its base, which would invert highlights.
 if e['enchantment']=='tempest':highlight=rgb('#A2DCE0')
 if brightness(dark)>=brightness(main)*.78:
  factor=brightness(main)*.62/max(1,brightness(dark));dark=tuple(round(v*factor) for v in dark)
 # A nearby, distinct ribbon; lighter when the leather is dark, darker otherwise.
 band=tuple(round(.58*v+.42*255) for v in main) if brightness(main)<130 else tuple(round(.68*v) for v in main)
 pal=[hex_rgb(v) for v in (main,dark,highlight,band)]
 if pal[3] in pal[:3]:band=(min(255,band[0]+2),band[1],band[2]);pal[3]=hex_rgb(band)
 aura=hex_rgb(tuple(round(190+.22*v) for v in highlight))
 assert len(set(pal))==4 and aura not in pal
 return pal,aura

def best_channel(pal):
 a,b,c=map(rgb,pal[:3]);i=max(range(3),key=lambda k:c[k]-max(a[k],b[k]));return ('red','green','blue')[i]

def img(title,value):return add(1176,title,widgets=[64,64,1,color(value)])
def mix(title,d,s,m):return add(1066,title,[param('destination',d),param('source',s),param('mask',m)],[0,0,False])
def masks(title,d,s,op):return add(1415,title,[param('destination',d),param('source',s)],[0,0,op])
def positive(title,text):return add(1057,title,[param('clip',42,1)],[text])
def cond(title,positive_id):return add(1058,title,[param('positive',positive_id),param('negative',44),param('control_net',43),param('image',41),param('vae',42,2)],[.85,0,1])
def input_latent(title,previous,noise_mask):
 up=add(1059,title+' — image 512', [param('image',previous)],['nearest-exact',512,512,'disabled'])
 enc=add(1060,title+' — VAE encode',[param('pixels',up),param('vae',42,2)])
 return add(1061,title+' — masque latent',[param('samples',enc),param('mask',noise_mask)])
def sampler(title,condition,latent,seed):
 return add(1062,title+' — KSampler',[param('model',42),param('positive',condition),param('negative',condition,1),param('latent_image',latent)],[seed,'fixed',24,7,'euler','normal',.6])
def decoded64(title,s):
 dec=add(1063,title+' — VAE decode',[param('samples',s),param('vae',42,2)])
 return add(1064,title+' — sortie directe 64 × 64, nearest',[param('image',dec)],['nearest-exact',64,64,'disabled'])
def save(title,img_id,alpha_mask,filename):
 inv=add(1087,title+' — alpha final',[param('mask',alpha_mask)])
 rgba=add(1088,title+' — image transparente',[param('image',img_id),param('alpha',inv)])
 return add(1089,title+' — ENREGISTRER PNG',[param('images',rgba)],[filename])

def clean_segment(d):
 s=d.split('Material direction:',1)[-1]
 if 'Visual progression guidance:' in s:s=s.split('Visual progression guidance:',1)[1]
 s=re.split(r'\n\n(?:DIRECTION|WHAT MAKES|PIXEL ART|Use coarse|SPECIFIC)',s,flags=re.I)[0]
 for old,new in [('candidateI','level I'),('fifth candidate','level III'),('first candidate','level I'),('middle candidate','level II'),('strongest visual candidate','strongest normal level'),('first image','level I'),('five stages','three levels'),('slate-blue','muted violet'),('ivory teeth','yellow-green teeth'),('pale sand','pale ochre')]:s=s.replace(old,new)
 return ' '.join(s.split())

def base_prompt(e,lv,pal):
 state=clean_segment(lv['description']); idx=e['index'];key=e['enchantment'];level=lv['niveau']
 return (f"Minecraft inventory pixel art. One single closed enchanted book, {key}, actual level {level} of 3. The reference has a stepped isometric slanted rhombus leather top, a pale page block below, and a diagonal continuous band crossing the cover and folding over the front under a gold clasp. Keep exactly this perspective and book silhouette.\n"
 f"MATERIAL AND STRUCTURAL DETAIL: {state}\n"
 f"Transform the leather itself into this enchantment's material, relief and characteristic forms; do not paste a symbol or make only a recolor. Integrate jagged silhouette-preserving raised shapes and recessed seams, aligned with the oblique top face and its junction to the binding. Readable bold clusters may coexist with smaller 1-pixel details; no blurry gradients, photographic grain or random isolated noise.\n"
 f"Use the previous level as the starting image for levels II and III; add and develop its defining forms rather than replacing them. The original Canny map guides the structure. Cover palette references: main {pal[0]}, dark {pal[1]}, highlight {pal[2]}. Preserve blank page block, continuous ribbon and gold clasp. Edit only the masked cover; separate external effects, if any, come later. No labels, letters, extra books, pasted icon or extra frame.")

def effect_prompt(e,aura):
 return (f"Minecraft pixel art external effect only for the closed isometric book of {e['enchantment']} at actual level III. {e['motion']} "
 f"{e['effet_style']} Place a few distinct coherent stepped clusters directly adjacent to the book, never a background, no rectangular frame or filled fog. Direction and attachment must express this enchantment, not a generic halo. "
 f"Bright pale thematic accent around {aura}, much lighter than the cover; no page or ribbon alteration, no random speckle. Black empty transparent background is intended; only the external mask can be changed. Effects can be clipped at the 64-pixel canvas edge.")

# Tailor the effect as shapes rather than a generic luminous halo.
effect_style={
 'plague_nova':'An incomplete outward radial front of pale sickly spore segments; do not draw a clinging veil.',
 'eclipse_veil':'A broken crescent corona near the eclipsed rim, not a star field.',
 'null_rift':'Two or three pale angular slivers displaced inward toward the rift, not an explosion.',
 'horizon_gate':'A short pale trace bends into the passage and emerges offset.',
 'chain_collapse':'A few separated pale fragments follow the collapsing linked sequence toward its center.',
 'sandstorm_dune':'Sparse stepped sand grains trail horizontally in one wind direction.',
 'tempest':'Short curved updraft facets rise around an open hollow funnel.',
 'thorn_maw':'One pale thorned root tip extends from the binding and bends inward, never an explosion.',
 'verdant_sap_bloom':'A tiny attached amber sap bead and a restrained crown of golden facets.',
 'wildwood_awakening':'A few pale spores rise above a low banyan canopy; no jaw and no radial blast.'}
manifest=[];groups=w.get('groups') or []
for bi,e0 in enumerate(entries):
 e=copy.deepcopy(e0);key=e['enchantment'];ix=e['index'];assert ix==7+bi and e['maximum_normal']==3 and [lv['niveau'] for lv in e['niveaux']]==[1,2,3]
 data=json.loads(subprocess.check_output(['git','show',f'52431acd12a7c13208ac21abf5d9a526a4657b6e:src/main/resources/data/deep_lucky_block/enchantment/{key}.json']));assert data['max_level']==3
 e['effet_style']=effect_style[key]; pal,aura=palette(e);channel=best_channel(pal);n0=nid;prefix=f'{ix:03d} {key}'; labels=('fond','ombre','relief','bandeau'); c=[img(f'{prefix} — couleur {labels[i]} {value}',value) for i,value in enumerate(pal)];effect=img(f'{prefix} — effet pâle {aura}',aura)
 previous=2;outputs=[]
 for lv in e['niveaux']:
  level=lv['niveau'];title=f'{prefix} niveau {level}'
  text=base_prompt(e,lv,pal);cp=positive(title+' — consigne couverture',text);cn=cond(title+' — ControlNet Canny',cp);lat=input_latent(title+' — couverture',previous,30);s=sampler(title+' — couverture',cn,lat,ix*1000+level);render=decoded64(title+' — couverture',s)
  # Three exact cover colors; preserve high/low generated details and apply the user shadow mask to base only.
  green=add(1181,title+f' — analyse canal {channel} adapté à la palette',[param('image',render)],[channel])
  low=add(1182,title+' — seuil détail sombre 0,30',[param('mask',green)],[.30]);dark=add(1183,title+' — masque détail sombre',[param('mask',low)])
  hi=add(1184,title+' — seuil détail clair 0,68',[param('mask',green)],[.68])
  a=mix(title+' — poser détail sombre',c[0],c[1],dark);b=mix(title+' — poser détail clair',a,c[2],hi)
  full=mix(title+' — couverture entière sur image précédente',previous,b,18)
  # Shadow only on the unmapped background pixels, so it cannot erase highlights.
  sh1=masks(title+' — ombres sans détails sombres',1415,dark,'subtract');sh2=masks(title+' — ombres sans détails clairs',sh1,hi,'subtract')
  shaded=mix(title+' — ombres de couverture',full,c[1],sh2)
  band=mix(title+' — bandeau uniforme',shaded,c[3],22)
  book=mix(title+' — boucle originale au-dessus',band,2,25)
  previous=book
  if level<3:
   output=save(title,book,15,f'livres_007_016/{ix:03d}_{key}/niveau_0{level}')
  else:
   # Separate, brighter pale effects, restricted to user-specified exterior mask.
   ep=positive(title+' — consigne effets extérieurs',effect_prompt(e,aura));ec=cond(title+' — effets Canny',ep);el=input_latent(title+' — effets',book,39);es=sampler(title+' — effets',ec,el,3000000+ix*1000+level);er=decoded64(title+' — effets',es)
   ch=[]
   for effect_channel in ('red','green','blue'):
    cm=add(1162,title+f' — effets canal {effect_channel}',[param('image',er)],[effect_channel]);ch.append(add(1163,title+f' — effets seuil {effect_channel}',[param('mask',cm)],[.78]))
   a1=masks(title+' — effets luminosité RG',ch[0],ch[1],'or');a2=masks(title+' — effets luminosité RGB',a1,ch[2],'or');ext=masks(title+' — effets limités au masque extérieur',a2,27,'multiply')
   merged=mix(title+' — effet pâle séparé',book,effect,ext);opaque=masks(title+' — silhouette + effet',15,ext,'or');output=save(title,merged,opaque,f'livres_007_016/{ix:03d}_{key}/niveau_03')
  outputs.append({'niveau':level,'save_node':output,'book_node':book,'cover_sampler':s})
 # Stable readable section under original Miasme; 8 columns of new nodes.
 ids=list(range(n0+1,nid+1));left=0;top=18000+bi*6500
 for j,id in enumerate(ids):
  n=nodes[id];n['pos']=[left+(j%8)*800,top+(j//8)*400]
  n['size']=[max(400,n['size'][0]),max(145,n['size'][1])]
 height=((len(ids)+7)//8)*400+150;groups.append({'id':ix,'title':f'{ix:03d} — {key} — niveaux I, II, III','bounding':[left-100,top-110,8*800,height],'color':'#44606B','font_size':45,'flags':{}})
 manifest.append({'index':ix,'enchantment':key,'maximum_normal':3,'palette_couverture':pal[:3],'bandeau':pal[3],'effet_pale':aura,'canal_palette':channel,'outputs':outputs,'effet':effect_style[key]})
# Original notes, image selections and branches remain; add an honest user-facing note.
oldnote=nodes[1];note=('MIASME + 10 ENCHANTEMENTS 007–016 : 33 PNG, 44 passes IA si toutes les sorties sont lancées. Chaque nouveau livre : I→II→III, une passe de couverture par niveau et une passe d’effets extérieurs au III. Tes 8 nœuds d’images et les modèles sélectionnés sont conservés. Les détails des 10 nouveaux livres sont demandés à l’IA, puis la couverture est limitée à 3 couleurs ; le résultat, les auras et le coût restent à vérifier. Aucun test Cloud/GPU. Voir le guide avant Queue.')
oldnote['title']='À LIRE — 10 nouveaux enchantements, 44 passes possibles';oldnote['widgets_values']=[note];oldnote['widgets_values_named']={'text':note};oldnote['size']=[1100,390]
adj=defaultdict(list);indeg={i:0 for i in nodes}
for j,s,ss,d,ds,t in links.values():
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'] and j in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==j
 adj[s].append(d);indeg[d]+=1
q=deque(i for i in nodes if indeg[i]==0);order=[]
while q:
 i=q.popleft();order.append(i)
 for d in adj[i]:
  indeg[d]-=1
  if indeg[d]==0:q.append(d)
assert len(order)==len(nodes)
for rank,i in enumerate(order):nodes[i]['order']=rank
w['nodes']=[nodes[i] for i in order];w['links']=list(links.values());w['last_node_id']=max(nodes);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0;w['groups']=groups
c=Counter(n['type'] for n in nodes.values());assert c['SaveImage']==33 and c['KSampler']==44 and c['LoadImage']==8
out=Path('deliverables/livres_miasme_plus_dix');out.mkdir(parents=True,exist_ok=True)
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
(p/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('BUILT',len(nodes),'nodes',len(links),'links',c['KSampler'],'samplers',c['SaveImage'],'saves')
for item in manifest:print(item['index'],item['enchantment'],item['palette_couverture'],'band',item['bandeau'],'aura',item['effet_pale'])
