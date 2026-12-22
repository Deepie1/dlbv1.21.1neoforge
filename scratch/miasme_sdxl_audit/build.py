#!/usr/bin/env python3
"""Miasma-only SDXL experiment; Comfy native nodes, no inference."""
import json,copy,uuid,collections
from pathlib import Path
root=Path('deliverables/livres_ombres_finales');out=Path('deliverables/miasme_sdxl_audit');out.mkdir(parents=True,exist_ok=True)
w=json.loads((root/'deep_lucky_block_livres_enchantes.json').read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};base=copy.deepcopy(nodes);nid=max(nodes);lid=max(links)
def origin(i,name):return links[next(v['link'] for v in nodes[i]['inputs'] if v['name']==name)][1]
def disconnect(d,name):
 v=next(v for v in nodes[d]['inputs'] if v['name']==name);i=v.get('link')
 if i is not None:
  l=links.pop(i);nodes[l[1]]['outputs'][l[2]]['links'].remove(i);v['link']=None
def connect(s,slot,d,name):
 global lid
 idx=next(i for i,x in enumerate(nodes[d]['inputs']) if x['name']==name);v=nodes[d]['inputs'][idx];o=nodes[s]['outputs'][slot];assert v.get('link') is None and v['type']==o['type'];lid+=1;links[lid]=[lid,s,slot,d,idx,v['type']];o['links']=o.get('links') or [];o['links'].append(lid);v['link']=lid
def replace(d,name,s,slot=0):disconnect(d,name);connect(s,slot,d,name)
def widgets(i,vals):
 n=nodes[i];n['widgets_values']=list(vals)
 if 'widgets_values_named' in n:
  keys=list(n['widgets_values_named']);assert len(keys)==len(vals),(i,keys,vals);n['widgets_values_named']=dict(zip(keys,vals))
def clone(template,title,inputs=(),values=None,pos=(11000,0)):
 global nid
 nid+=1;n=copy.deepcopy(base[template]);n['id']=nid;n['title']=title;n['order']=0;n['pos']=list(pos)
 for v in n.get('inputs',[]):v['link']=None
 for o in n.get('outputs',[]):o['links']=[]
 nodes[nid]=n
 if values is not None:widgets(nid,values)
 for name,id,slot in inputs:connect(id,slot,nid,name)
 return nid
def p(name,i):return(name,i,0)
def comb(title,d,s,op):return clone(1415,title,[p('destination',d),p('source',s)],[0,0,op])
def mix(title,d,s,m):return clone(1066,title,[p('destination',d),p('source',s),p('mask',m)],[0,0,False])
# Retain SDXL, checkpoint VAE, the existing Canny ControlNet and user files.
# Palette/strap are fixed before the first sample; no thematic drawing is forced.
seed_cover=mix('DÉPART I — couverture de fond uniforme sur référence',2,1176,18)
seed_band=mix('DÉPART I — bandeau continu couleur sauge',seed_cover,1179,22)
seed=mix('DÉPART I — boucle originale',seed_band,2,25)
prompts={
1057:'Pixel art game item, one closed enchanted book in isometric view. Diseased olive leather cover with one large swollen yellow-green wart, irregular raised lobes and a dark crevice fused into the leather. The leather around it looks stained and sickly. Crisp stepped outlines, flat color clusters, coherent Minecraft item sprite.',
1090:'Pixel art game item, one closed enchanted book in isometric view. Diseased olive leather with several connected swollen yellow-green warts and dark recessed seams embedded in the surface. Corruption spreads across the slanted cover while the earlier raised growth remains recognizable. Crisp stepped outlines, flat color clusters, coherent Minecraft item sprite.',
1123:'Pixel art game item, one closed enchanted book in isometric view. Heavily diseased olive leather covered with overlapping swollen yellow-green warts and dark deep fissures, organic folds merging into the slanted cover. The growth is denser and broader than before. Crisp stepped outlines, flat color clusters, coherent Minecraft item sprite.',
1153:'Pixel art game item, a closed enchanted book surrounded by a few pale green poison dust clumps and drooping miasma wisps close to the cover. Chunky connected clusters, stepped outlines, black background, sparse effect shapes.'}
for i,text in prompts.items():widgets(i,[text])
widgets(44,['photograph, realistic, 3d render, smooth gradients, blur, anti-aliasing, noise, text, letters, extra book, frame, scenery'])
for i in (1058,1091,1124,1154):widgets(i,[.5,0,1])
for i,d in [(1062,.65),(1095,.55),(1128,.55),(1158,.6)]:
 v=nodes[i]['widgets_values'][:];v[-1]=d;widgets(i,v)
# Feed original structural Canny map, rather than a map containing forced motif anchors.
for i in (1058,1091,1124):replace(i,'image',41)
for up,src in [(1059,seed),(1092,1086),(1125,1119)]:replace(up,'image',src)
# No forced thematic motif or local legacy rectangles: generated texture covers the
# whole leather mask; bands and buckle are still composited above it.
for band,cover in [(1076,1066),(1109,1099),(1142,1132)]:replace(band,'destination',cover)
for cover in (1099,1132):replace(cover,'mask',18)
# Exact nearest RGB palette, computed using core mask nodes: squared Euclidean
# distances to the three chosen RGB colors, not thresholding one color channel.
# Channels are scaled by .5, so sum of squares <= .75 and MaskComposite never clips.
scale=clone(1211,'Palette RVB — échelle 0,5',values=[.5,64,64])
pal=[(77,105,69),(38,59,44),(214,199,74)]
constants=[]
for pi,color in enumerate(pal):
 row=[]
 for j,c in enumerate(color):row.append(clone(1211,f'Palette {pi} — {"RVB"[j]} {c}/255 × 0,5',values=[c/510,64,64]))
 constants.append(row)
report=[]
for level,decode,small,cover,band in [(1,1063,1064,1066,1076),(2,1096,1097,1099,1109),(3,1129,1130,1132,1142)]:
 widgets(small,['nearest-exact',64,64,'disabled']);nodes[small]['title']=f'Niveau {level} — IA 512 → 64 direct, avant palette'
 channels=[]
 for name in ('red','green','blue'):
  v=clone(1181,f'Niveau {level} — canal {name} IA',[p('image',small)],[name]);channels.append(comb(f'Niveau {level} — canal {name} × 0,5',v,scale,'multiply'))
 distances=[]
 for pi in range(3):
  sq=[]
  for j in range(3):
   a=comb(f'Niveau {level} palette {pi} {j} — différence +',channels[j],constants[pi][j],'subtract')
   b=comb(f'Niveau {level} palette {pi} {j} — différence −',constants[pi][j],channels[j],'subtract')
   ab=comb(f'Niveau {level} palette {pi} {j} — différence absolue',a,b,'add')
   sq.append(comb(f'Niveau {level} palette {pi} {j} — carré',ab,ab,'multiply'))
  rg=comb(f'Niveau {level} palette {pi} — distance R+V',sq[0],sq[1],'add')
  distances.append(comb(f'Niveau {level} palette {pi} — distance RVB',rg,sq[2],'add'))
 # Base on exact ties; dark if strictly closer than base; light replaces dark
 # only when strictly closer than both. This preserves one of exactly 3 colors.
 db=comb(f'Niveau {level} — distance base moins sombre',distances[0],distances[1],'subtract')
 dark=clone(1182,f'Niveau {level} — sombre plus proche que base',[p('mask',db)],[0])
 lb=comb(f'Niveau {level} — distance base moins clair',distances[0],distances[2],'subtract')
 ld=comb(f'Niveau {level} — distance sombre moins clair',distances[1],distances[2],'subtract')
 lbt=clone(1182,f'Niveau {level} — clair plus proche que base',[p('mask',lb)],[0]);ldt=clone(1182,f'Niveau {level} — clair plus proche que sombre',[p('mask',ld)],[0]);light=comb(f'Niveau {level} — clair plus proche des deux',lbt,ldt,'multiply')
 d=mix(f'Niveau {level} — appliquer couleur sombre choisie en RVB',1176,1177,dark);final=mix(f'Niveau {level} — appliquer couleur claire choisie en RVB',d,1178,light);replace(cover,'source',final)
 report.append({'level':level,'decode':decode,'small':small,'cover':cover,'band':band,'seed_up':{1:1059,2:1092,3:1125}[level],'distance':distances,'dark':dark,'light':light,'palette':final,'first_mix':d})
 # Diagnostic outputs reuse the same KSampler, no extra generation.
 clone(1089,f'DIAGNOSTIC niveau {level} — brut IA 512 (pas texture jeu)',[p('images',decode)],[f'miasme_sdxl_diagnostic/niveau_{level:02d}_01_brut_512'])
 clone(1089,f'DIAGNOSTIC niveau {level} — 64 avant palette (pas texture jeu)',[p('images',small)],[f'miasme_sdxl_diagnostic/niveau_{level:02d}_02_avant_palette_64'])
 clone(1089,f'DIAGNOSTIC niveau {level} — 3 couleurs avant collage (pas texture jeu)',[p('images',final)],[f'miasme_sdxl_diagnostic/niveau_{level:02d}_03_palette_64'])
# Preserve more of the effect output: 512 -> 64 instead of 16 -> 64, and remove
# the erosion that erased small isolated effect pixels; extraction still approximate.
widgets(1160,['nearest-exact',64,64,'disabled']);nodes[1160]['title']='Effets III — IA 512 → 64 direct'
replace(1172,'mask',1170);replace(1171,'source',1170)
clone(1089,'DIAGNOSTIC niveau 3 — effet brut IA 512 (pas texture jeu)',[p('images',1159)],['miasme_sdxl_diagnostic/niveau_03_effet_brut_512'])
# Delete unrelated saves before the reachability pass: 4 samplers, 3 final sprites,
# 10 diagnostic images, no hidden 30 other-book runs.
for i in list(nodes):
 if nodes[i]['type']=='SaveImage' and i in base and i not in {1089,1122,1175}:
  for v in list(nodes[i].get('inputs',[])):
   if v.get('link') is not None:disconnect(i,v['name'])
  del nodes[i]
for i in (1089,1122,1175):
 v=nodes[i]['widgets_values'][:];v[0]=f'miasme_sdxl_final/niveau_{ {1089:1,1122:2,1175:3}[i]:02d}';widgets(i,v)
# The atlas is still required, but only for final shadows.
nodes[2367]['title']='09 — CHARGER atlas_guides_thematiques.png — canal bleu = ombres finales'
note=('MIASME SEUL — expérimental, pas de rendu vérifié. SDXL base + Canny inchangés ; I–III, 4 samplers au total. Charger le nouvel atlas 09 pour les ombres. Les prompts sont courts. Les guides thématiques dessinés et leur filtre ont été retirés ; la palette exacte est calculée à partir des 3 canaux RVB. 3 sprites finaux et 10 diagnostics réutilisent les mêmes échantillons. Cela peut encore générer du bruit ou perdre des détails. Aucun GPU/Comfy testé. Vérifier coût et masques avant exécution.')
widgets(1,[note]);nodes[1]['title']='À LIRE — Miasme expérimental : préserver dessin IA';nodes[1]['size']=[1120,420]
keep={1,2,3,4,5,6,7,8,42,43,1413,2367};todo=[i for i,n in nodes.items() if n['type']=='SaveImage']
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for v in nodes[i].get('inputs',[]):
  if v.get('link') is not None:todo.append(links[v['link']][1])
links={i:l for i,l in links.items() if l[1] in keep and l[3] in keep};nodes={i:n for i,n in nodes.items() if i in keep}
for n in nodes.values():
 for o in n.get('outputs',[]):o['links']=[i for i in (o.get('links') or []) if i in links]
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
# Arrange added arithmetic/diagnostic nodes in a separate labeled area; never
# stack hundreds of new nodes at the same canvas coordinates.
added=sorted(i for i in nodes if i>max(base))
for j,i in enumerate(added):
 nodes[i]['pos']=[17000+(j%6)*480,1500+(j//6)*210]
 nodes[i]['size']=[max(320,min(float(nodes[i]['size'][0]),440)),max(115,min(float(nodes[i]['size'][1]),170))]
# Only Miasme nodes survive pruning: remove the ten empty frames inherited
# from the earlier 11-enchantment workflow. This is a layout fix only.
w['groups']=[]
w['nodes']=[nodes[i] for i in order];w['links']=list(links.values());w['last_node_id']=max(nodes);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0
count=collections.Counter(n['type'] for n in nodes.values());assert count['KSampler']==4 and count['SaveImage']==13 and count['LoadImage']==9
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
(out/'atlas_guides_thematiques.png').write_bytes((root/'atlas_guides_thematiques.png').read_bytes())
Path('scratch/miasme_sdxl_audit/manifest.json').write_text(json.dumps({'levels':report,'palette':pal,'seed':seed,'scale':scale,'constants':constants},ensure_ascii=False,indent=2)+'\n')
print('BUILT',len(nodes),'nodes',len(links),'links',count['KSampler'],'samplers',count['SaveImage'],'images')
