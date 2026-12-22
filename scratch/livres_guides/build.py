#!/usr/bin/env python3
"""Guided image-to-image repair, native Comfy nodes only. Does not run models."""
import json,copy,uuid
from pathlib import Path
from collections import defaultdict,deque,Counter
src=Path('deliverables/livres_miasme_plus_dix/deep_lucky_block_livres_enchantes.json')
w=json.loads(src.read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};nid=max(nodes);lid=max(links);created=[];base=copy.deepcopy(nodes)
manifest=json.loads(Path('scratch/dix_livres_07_16/manifest.json').read_text())
assert len(nodes)==1286 and len(links)==2391 and len(manifest)==10

def disconnect(d,name):
 v=next(v for v in nodes[d]['inputs'] if v['name']==name);i=v.get('link')
 if i is not None:
  l=links.pop(i);nodes[l[1]]['outputs'][l[2]]['links'].remove(i);v['link']=None

def connect(s,slot,d,name):
 global lid
 n=nodes[d];idx=next(i for i,x in enumerate(n['inputs']) if x['name']==name);v=n['inputs'][idx];o=nodes[s]['outputs'][slot];assert v.get('link') is None and v['type']==o['type'];lid+=1;links[lid]=[lid,s,slot,d,idx,v['type']];o['links']=o.get('links') or [];o['links'].append(lid);v['link']=lid

def replace(d,name,s,slot=0):disconnect(d,name);connect(s,slot,d,name)
def origin(i,name):return links[next(v['link'] for v in nodes[i]['inputs'] if v['name']==name)][1]
def p(name,id,slot=0):return (name,id,slot)
def cloned(template,title,inputs=(),widgets=None):
 global nid
 nid+=1;n=copy.deepcopy(base[template]);n['id']=nid;n['title']=title;n['order']=0;n['pos']=[0,0]
 for v in n.get('inputs',[]):v['link']=None
 for o in n.get('outputs',[]):o['links']=[]
 if widgets is not None:
  n['widgets_values']=list(widgets)
  if 'widgets_values_named' in n:
   k=list(n['widgets_values_named']);assert len(k)==len(widgets),(template,k,widgets);n['widgets_values_named']=dict(zip(k,widgets))
 nodes[nid]=n;created.append(nid)
 for name,id,slot in inputs:connect(id,slot,nid,name)
 return nid

def builtin(kind,title,inputs,output,widgets,named):
 global nid
 nid+=1;n={'id':nid,'type':kind,'pos':[0,0],'size':[400,160],'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':kind},'inputs':[{'name':name,'type':typ,'link':None} for name,typ,id,slot in inputs],'outputs':[{'name':output,'type':output,'links':[]}],'widgets_values':list(widgets),'widgets_values_named':named,'title':title};nodes[nid]=n;created.append(nid)
 for name,typ,id,slot in inputs:connect(id,slot,nid,name)
 return nid

def combine(title,d,s,op):return cloned(1415,title,[p('destination',d),p('source',s)],[0,0,op])
def mix(title,d,s,m):return cloned(1066,title,[p('destination',d),p('source',s),p('mask',m)],[0,0,False])
def grow(title,mask,expand):return builtin('GrowMask',title,[('mask','MASK',mask,0)],'MASK',[expand,False],{'expand':expand,'tapered_corners':False})
def opening(title,mask):return grow(title+' — restaurer les amas',grow(title+' — retirer les pixels isolés',mask,-1),1)
def clean_connected(title,mask):
 core=opening(title,mask)
 near=grow(title+' — conserver détails fins adjacents',core,1)
 return combine(title+' — détails de l’IA rattachés aux amas',mask,near,'multiply')

# A single RGB atlas holds all 33 small drawn guides; existing LoadImage nodes stay selected.
atlas=cloned(3,'09 — CHARGER atlas_guides_thematiques.png',widgets=['atlas_guides_thematiques.png','image'])
nodes[atlas]['pos']=[-600,-3300];nodes[atlas]['size']=[440,310]
mask_cover_no_band=combine('Guides — couverture sans bandeau',18,22,'subtract')
nodes[mask_cover_no_band]['pos']=[-600,-2800]

# Fetch miasma nodes and each of the ten existing chains.
miasma={'index':6,'enchantment':'miasma_shroud','outputs':[{'niveau':1,'cover_sampler':1062,'book_node':1086,'save_node':1089}, {'niveau':2,'cover_sampler':1095,'book_node':1119,'save_node':1122},{'niveau':3,'cover_sampler':1128,'book_node':1152,'save_node':1175}]}
items=[miasma]+manifest
report=[]
for item in items:
 ix=item['index'];key=item['enchantment'];new_for_item=[]
 for lv in item['outputs']:
  level=lv['niveau'];title=f'{ix:03d} {key} niveau {level}';n0=nid;sampler=lv['cover_sampler'];book=lv['book_node'];band=origin(book,'destination');assert origin(book,'mask')==25 and origin(band,'mask')==22
  # Miasme's previous hand-made fistule pipeline is bypassed; only its shade base is reused.
  shaded={1:1422,2:1429,3:1436}[level] if ix==6 else origin(band,'destination')
  full=origin(shaded,'destination');quant=origin(full,'source');dcomp=origin(quant,'destination')
  main=origin(dcomp,'destination');darkcol=origin(dcomp,'source');lightcol=origin(quant,'source')
  dark=origin(dcomp,'mask');light=origin(quant,'mask')
  latent=origin(sampler,'latent_image');enc=origin(latent,'samples');up=origin(enc,'pixels');prev=origin(up,'image');cn=origin(sampler,'positive')
  assert nodes[cn]['type']=='ControlNetApplyAdvanced' and nodes[up]['type']=='ImageScale'
  tile_y=64*((ix-6)*3+level-1)
  crop=builtin('ImageCrop',title+' — guide 64×64 de l’atlas',[('image','IMAGE',atlas,0)],'IMAGE',[64,64,0,tile_y],{'width':64,'height':64,'x':0,'y':tile_y})
  red=cloned(1181,title+' — guide ombres',[p('image',crop)],['red']);g=cloned(1181,title+' — guide reliefs',[p('image',crop)],['green'])
  rd=cloned(1182,title+' — pixels ombre du guide',[p('mask',red)],[.5]);rg=cloned(1182,title+' — pixels relief du guide',[p('mask',g)],[.5])
  gd=combine(title+' — guide ombre limité à la couverture',rd,mask_cover_no_band,'multiply');gl=combine(title+' — guide relief limité à la couverture',rg,mask_cover_no_band,'multiply')
  # Guide the model using previous image, preserving its band and page pixels.
  seed1=mix(title+' — image de départ avec formes sombres',prev,darkcol,gd);seed2=mix(title+' — image de départ avec reliefs',seed1,lightcol,gl)
  replace(up,'image',seed2)
  canny=cloned(41,title+' — Canny de l’image guidée',[p('image',up)],nodes[41]['widgets_values']);replace(cn,'image',canny)
  # Keep AI-produced clusters near the theme, not isolated full-cover pixel noise.
  both=combine(title+' — enveloppe des formes',gd,gl,'or');zone=grow(title+' — marge autour des formes',both,2)
  dc=clean_connected(title+' — texture sombre IA',dark);lc=clean_connected(title+' — texture claire IA',light)
  df=combine(title+' — texture sombre près des formes',dc,zone,'multiply');lf=combine(title+' — texture claire près des formes',lc,zone,'multiply')
  replace(dcomp,'mask',df);replace(quant,'mask',lf)
  if ix!=6:
   sh2=origin(shaded,'mask');sh1=origin(sh2,'destination');assert nodes[sh1]['type']==nodes[sh2]['type']=='MaskComposite';replace(sh1,'source',df);replace(sh2,'source',lf)
  # Hard anchors make big shapes survive quantization, then the band and buckle retain priority.
  anchor_d=mix(title+' — ancrage géométrique sombre',shaded,darkcol,gd);anchor_l=mix(title+' — ancrage géométrique clair',anchor_d,lightcol,gl);replace(band,'destination',anchor_l)
  # Lower denoise to retain the guided features, not a speed claim.
  widgets=nodes[sampler]['widgets_values'];widgets[-1]=.45
  if 'widgets_values_named' in nodes[sampler]:nodes[sampler]['widgets_values_named']['denoise']=.45
  new_for_item.extend(range(n0+1,nid+1))
  if level==3:
   rgba=origin(lv['save_node'],'images');eff=origin(rgba,'image');inv=origin(rgba,'alpha');opaque=origin(inv,'mask');ext=origin(eff,'mask')
   assert origin(opaque,'source')==ext and nodes[eff]['type']=='ImageCompositeMasked'
   clean_ext=opening(title+' — filtre des effets extérieurs',ext);replace(eff,'mask',clean_ext);replace(opaque,'source',clean_ext)
   new_for_item.extend(range(new_for_item[-1]+1,nid+1))
  report.append({'index':ix,'id':key,'niveau':level,'atlas_y':tile_y,'sampler':sampler,'seed':seed2,'guide_dark':gd,'guide_light':gl,'effectif_sombre':df,'effectif_clair':lf,'canny':canny,'band':band,'book':book})
 # Place extra nodes in a labeled area to the right of the existing graph.
 left=8000;top=18000+(ix-6)*6500
 for j,id in enumerate(new_for_item):
  nodes[id]['pos']=[left+(j%5)*620,top+(j//5)*300]
  if nodes[id]['type']!='CLIPTextEncode':nodes[id]['size']=[min(570,max(390,nodes[id]['size'][0])),max(145,nodes[id]['size'][1])]

note=('VERSION GUIDÉE EXPÉRIMENTALE : charger une seule fois atlas_guides_thematiques.png dans le nœud 09, puis vérifier tes huit images et les modèles. 11 enchantements I–III, 44 passes IA possibles. Des guides dessinés ancrent les formes ; le modèle ne fabrique pas seul ces contours. L’IA travaille près de ces formes ; une ouverture retire les pixels isolés et conserve des détails fins adjacents aux amas, mais peut aussi supprimer de petits détails IA. Les guides conservent leurs pixels 1×1. Comparer les aperçus synthétiques avant une dépense ; aucune génération Comfy/GPU réelle n’a été testée.')
nodes[1]['title']='À LIRE — formes guidées + filtre anti-bruit';nodes[1]['widgets_values']=[note];nodes[1]['widgets_values_named']={'text':note};nodes[1]['size']=[1120,420]
# Drop unreachable remnants of the replaced old hand-drawn Miasme marks. Keep
# the user's original image/model nodes even if a setup node is unconnected.
keep={1,2,3,4,5,6,7,8,42,43,1413};todo=[id for id,n in nodes.items() if n['type']=='SaveImage']
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for v in nodes[i].get('inputs',[]):
  if v.get('link') is not None:todo.append(links[v['link']][1])
links={id:l for id,l in links.items() if l[1] in keep and l[3] in keep}
nodes={id:n for id,n in nodes.items() if id in keep}
for n in nodes.values():
 for o in n.get('outputs',[]):o['links']=[id for id in (o.get('links') or []) if id in links]
 for v in n.get('inputs',[]):assert v.get('link') is None or v['link'] in links
# Strict DAG; no extra samplers or saves.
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
assert len(order)==len(nodes),('cycle',len(order),len(nodes))
for rank,id in enumerate(order):nodes[id]['order']=rank
w['nodes']=[nodes[id] for id in order];w['links']=list(links.values());w['last_node_id']=max(nodes);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0
c=Counter(n['type'] for n in nodes.values());assert c['KSampler']==44 and c['SaveImage']==33 and c['LoadImage']==9
out=Path('deliverables/livres_guides_anti_bruit');out.mkdir(parents=True,exist_ok=True)
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
Path('scratch/livres_guides/manifest_patches.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('BUILT',len(nodes),'nodes',len(links),'links',c['KSampler'],'samplers',c['SaveImage'],'outputs;',len(report),'guided levels; extra atlas node',atlas)
