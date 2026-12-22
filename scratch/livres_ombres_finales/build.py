#!/usr/bin/env python3
"""Final translucent shading using Comfy built-ins; no model execution."""
import json,copy,uuid,collections,shutil
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops
import numpy as np
root=Path('deliverables/livres_guides_anti_bruit');out=Path('deliverables/livres_ombres_finales');out.mkdir(parents=True,exist_ok=True)
w=json.loads((root/'deep_lucky_block_livres_enchantes.json').read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};base=copy.deepcopy(nodes);nid=max(nodes);lid=max(links)
report=json.loads(Path('scratch/livres_guides/manifest_patches.json').read_text())
def origin(i,name):return links[next(v['link'] for v in nodes[i]['inputs'] if v['name']==name)][1]
def disconnect(d,name):
 v=next(v for v in nodes[d]['inputs'] if v['name']==name);i=v.get('link')
 if i is not None:
  l=links.pop(i);nodes[l[1]]['outputs'][l[2]]['links'].remove(i);v['link']=None
def connect(s,slot,d,name):
 global lid
 idx=next(i for i,x in enumerate(nodes[d]['inputs']) if x['name']==name);v=nodes[d]['inputs'][idx];o=nodes[s]['outputs'][slot];assert v.get('link') is None and v['type']==o['type'];lid+=1;links[lid]=[lid,s,slot,d,idx,v['type']];o['links']=o.get('links') or [];o['links'].append(lid);v['link']=lid
def replace(d,name,s,slot=0):disconnect(d,name);connect(s,slot,d,name)
def clone(template,title,inputs=(),widgets=None,pos=(11100,9000)):
 global nid
 nid+=1;n=copy.deepcopy(base[template]);n['id']=nid;n['title']=title;n['order']=0;n['pos']=list(pos)
 for v in n.get('inputs',[]):v['link']=None
 for o in n.get('outputs',[]):o['links']=[]
 if widgets is not None:
  n['widgets_values']=list(widgets)
  if 'widgets_values_named' in n:
   keys=list(n['widgets_values_named']);assert len(keys)==len(widgets);n['widgets_values_named']=dict(zip(keys,widgets))
 nodes[nid]=n
 for name,id,slot in inputs:connect(id,slot,nid,name)
 return nid
def p(name,id):return(name,id,0)
def comb(title,d,s,op):return clone(1415,title,[p('destination',d),p('source',s)],[0,0,op])
# Embed a single fixed-position geometry map in the previously unused blue channel
# of the existing atlas. RGB red/green remain exactly as before.
refdir=Path('deliverables/livres_miasma_progression');ref=Image.open(refdir/'reference_livre.png').convert('RGBA')
cover=np.array(Image.open(refdir/'masque_couverture_complete.png').convert('L'))>127
band=np.array(Image.open(refdir/'masque_bandeau_complet.png').convert('L'))>127
buckle=np.array(Image.open(refdir/'masque_boucle.png').convert('L'))>127
pages=np.array(Image.open(refdir/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
rgba=np.array(ref);sil=rgba[:,:,3]>0
# Whole 4x4 pixel-art blocks, deliberate stepped intensities, not blur.
y,x=np.indices((64,64));geometry=np.zeros((64,64),np.uint8)
# Cover lower rim: two 4-pixel bands near boundary, light to dark.
inner=np.array(Image.fromarray((cover*255).astype('uint8')).filter(ImageFilter.MinFilter(9)))>127
inner2=np.array(Image.fromarray((cover*255).astype('uint8')).filter(ImageFilter.MinFilter(17)))>127
geometry=np.maximum(geometry,np.where(cover & ~inner2 & (y>=27),16,0).astype('uint8'))
geometry=np.maximum(geometry,np.where(cover & ~inner & (y>=27),34,0).astype('uint8'))
# Original front leather edge is outside the cover selection, and must also be shaded.
front=sil & ~pages & ~cover & ~band & ~buckle & (y>=36)
geometry=np.maximum(geometry,np.where(front & (y<48),32,0).astype('uint8'))
geometry=np.maximum(geometry,np.where(front & (y>=48),46,0).astype('uint8'))
# Strap edge on top, and its small forward face, stepping darker toward the bottom.
geometry=np.maximum(geometry,np.where(band & (y<36) & ((x//4)-(y//4)>=1),10,0).astype('uint8'))
geometry=np.maximum(geometry,np.where(band & (y<36) & ((x//4)-(y//4)>=2),22,0).astype('uint8'))
for a,b,v in [(40,44,24),(44,48,36),(48,52,48),(52,56,58)]:geometry=np.maximum(geometry,np.where(band & (y>=a)&(y<b),v,0).astype('uint8'))
geometry[pages|buckle|~sil]=0
atlas=np.array(Image.open(root/'atlas_guides_thematiques.png').convert('RGB')).copy()
for k in range(33):atlas[k*64:(k+1)*64,:,2]=geometry
Image.fromarray(atlas).save(out/'atlas_guides_thematiques.png')
# The one atlas crop yields a shared map for every level; retain the original 8 selections.
crop=clone(2369,'Ombres finales — géométrie commune depuis canal bleu atlas',[p('image',2367)],[64,64,0,0])
blue=clone(2370,'Ombres finales — intensité progressive (canal bleu)',[p('image',crop)],['blue'])
sil_no_pages=comb('Ombres — silhouette sans pages',15,12,'subtract')
safe=comb('Ombres — protéger boucle',sil_no_pages,25,'subtract')
geom=comb('Ombres — géométrie limitée au livre sans pages ni boucle',blue,safe,'multiply')
cover_noband=comb('Ombres utilisateur — couverture sans bandeau',1415,22,'subtract')
cover_nobuckle=comb('Ombres utilisateur — sans boucle',cover_noband,25,'subtract')
strength=clone(1211,'Ombres utilisateur — intensité 10 %',widgets=[0.10,64,64])
soft=comb('Ombres utilisateur — atténuation légère',cover_nobuckle,strength,'multiply')
mask=comb('Ombres finales — masque utilisateur + bordure + bandeau',geom,soft,'add')
black=clone(1176,'Ombres finales — noir translucide (assombrit chaque couleur)',widgets=[64,64,1,0])
patch=[]
for r in report:
 ix,lv=r['index'],r['niveau'];bandnode=r['band'];anchor_l=origin(bandnode,'destination');anchor_d=origin(anchor_l,'destination');oldshade=origin(anchor_d,'destination')
 assert nodes[oldshade]['type']=='ImageCompositeMasked' and ('ombre' in nodes[oldshade]['title'].lower())
 # Remove previous opaque shade: anchors now start from the unshaded cover.
 replace(anchor_d,'destination',origin(oldshade,'destination'))
 # Level III's separately generated aura is composited first; shade at output.
 save=({1:1089,2:1122,3:1175}[lv] if ix==6 else next(x['save_node'] for m in json.loads(Path('scratch/dix_livres_07_16/manifest.json').read_text()) if m['index']==ix for x in m['outputs'] if x['niveau']==lv))
 rgba_node=origin(save,'images');assert nodes[rgba_node]['type']=='JoinImageWithAlpha'
 final_base=origin(rgba_node,'image');assert final_base==(r['book'] if lv<3 else final_base)
 if lv==3:assert nodes[final_base]['type']=='ImageCompositeMasked' and origin(final_base,'destination')==r['book']
 shaded=clone(1066,f"{ix:03d} {r['id']} niveau {lv} — OMBRES FINALES après objets et effets",[p('destination',final_base),p('source',black),p('mask',mask)],[0,0,False],(11800,18000+(ix-6)*6500+(lv-1)*350))
 replace(rgba_node,'image',shaded)
 patch.append({'index':ix,'niveau':lv,'before':final_base,'shade':shaded,'rgba':rgba_node,'book':r['book'],'oldshade':oldshade,'anchor_d':anchor_d})
# Retain same setup and prune unreachable old shadow composites, without touching user selections.
keep={1,2,3,4,5,6,7,8,42,43,1413};todo=[id for id,n in nodes.items() if n['type']=='SaveImage']
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for v in nodes[i].get('inputs',[]):
  if v.get('link') is not None:todo.append(links[v['link']][1])
links={i:l for i,l in links.items() if l[1] in keep and l[3] in keep};nodes={i:n for i,n in nodes.items() if i in keep}
for n in nodes.values():
 for o in n.get('outputs',[]):o['links']=[i for i in (o.get('links') or []) if i in links]
notes=('VERSION OMBRES FINALES : charge atlas_guides_thematiques.png dans 09. Les anciens huit fichiers restent sélectionnés. Les ombres sont un voile noir translucide après les objets et les éventuels effets : masque utilisateur atténué, bordure et face avant du bandeau par géométrie fixe. Pages et boucle protégées par leurs masques. Le canal bleu de l’atlas contient la géométrie d’ombre. Les teintes d’ombre créent des variantes au-delà des trois couleurs de base. Aucun rendu Comfy/GPU testé ; vérifie les aperçus et les masques avant frais.')
nodes[1]['title']='À LIRE — ombres finales progressives';nodes[1]['widgets_values']=[notes];nodes[1]['widgets_values_named']={'text':notes};nodes[1]['size']=[1120,420]
adj=collections.defaultdict(list);indeg={i:0 for i in nodes}
for j,s,ss,d,ds,t in links.values():
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'] and j in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==j
 adj[s].append(d);indeg[d]+=1
q=collections.deque(i for i in nodes if indeg[i]==0);order=[]
while q:
 i=q.popleft();order.append(i)
 for d in adj[i]:
  indeg[d]-=1
  if indeg[d]==0:q.append(d)
assert len(order)==len(nodes)
for rank,i in enumerate(order):nodes[i]['order']=rank
w['nodes']=[nodes[i] for i in order];w['links']=list(links.values());w['last_node_id']=max(nodes);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
Path('scratch/livres_ombres_finales/manifest.json').write_text(json.dumps({'patch':patch,'mask':mask,'geometry':geom,'blue':blue,'soft':soft,'black':black},ensure_ascii=False,indent=2))
# Synthetic before/after from original local masks, no model. Apply identical
# mask math to flat thematic guides; no prior dark shadow.
info=[{'index':6,'enchantment':'miasma_shroud','palette_couverture':['#4D6945','#263B2C','#D6C74A'],'bandeau':'#90AB79'}]+json.loads(Path('scratch/dix_livres_07_16/manifest.json').read_text())
oldshadow=np.array(Image.open('deliverables/miasme_avec_ombres/masque_ombres_couverture.png').convert('L'))/255
mask_val=np.clip(geometry/255+oldshadow*cover*(~band)*(~buckle)*0.10,0,1)
preview=out/'apercus_avant_apres';preview.mkdir(exist_ok=True)
lines=['<!doctype html><meta charset="utf-8"><title>Ombres — avant et après</title><style>body{background:#172127;color:white;font-family:sans-serif;padding:2em}section{border-top:1px solid #555}img{width:256px;height:256px;image-rendering:pixelated;background:#303b40;margin-right:1em}.pair{display:inline-block;text-align:center}</style><h1>Avant / après : simulations locales, sans IA</h1><p>Masques locaux uniquement ; le rendu de tes masques Cloud peut être différent. Avant : sans ancienne ombre opaque. Après : ombres finales.</p>']
for item in info:
 ix=item['index'];lines.append(f"<section><h2>{ix:03d} {item['enchantment']}</h2>")
 for lv in (1,2,3):
  before=ref.copy();before.paste(Image.new('RGBA',(64,64),item['palette_couverture'][0]),(0,0),Image.fromarray((cover*255).astype('uint8')))
  tile=atlas[((ix-6)*3+lv-1)*64:((ix-6)*3+lv)*64];drawcover=cover&~band
  for ch,color in [(0,item['palette_couverture'][1]),(1,item['palette_couverture'][2])]: before.paste(Image.new('RGBA',(64,64),color),(0,0),Image.fromarray(((tile[:,:,ch]>0)&drawcover).astype('uint8')*255))
  before.paste(Image.new('RGBA',(64,64),item['bandeau']),(0,0),Image.fromarray((band*255).astype('uint8')));before.paste(ref,(0,0),Image.fromarray((buckle*255).astype('uint8')))
  v=np.array(before);v[:,:,:3]=np.rint(v[:,:,:3]*(1-mask_val[:,:,None])).astype('uint8');after=Image.fromarray(v)
  stem=f"{ix:03d}_{item['enchantment']}_niveau_{lv}";before.save(preview/(stem+'_avant.png'));after.save(preview/(stem+'_apres.png'))
  lines.append(f"<div class='pair'>Niveau {lv} : avant<br><img src='{stem}_avant.png'></div><div class='pair'>après<br><img src='{stem}_apres.png'></div>")
 lines.append('</section>')
(preview/'index.html').write_text('\n'.join(lines))
print('BUILT',len(nodes),'nodes',len(links),'links, 33 final shades. Synthetic previews only.')
