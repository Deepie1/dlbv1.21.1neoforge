#!/usr/bin/env python3
"""Fix material contrast and enforce explicit cumulative level details.
Based on the previously delivered user-derived layered graph; no GPU run.
"""
from pathlib import Path
from collections import defaultdict,deque,Counter
import json,copy,shutil,uuid,hashlib,re
src=Path('deliverables/livres_miasma_superpose');out=Path('deliverables/livres_miasma_progression');out.mkdir(parents=True,exist_ok=True)
for f in src.glob('*.png'):shutil.copy2(f,out/f.name)
w=json.loads((src/'deep_lucky_block_livres_enchantes.json').read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};nid=max(nodes);lid=max(links)
def pin(n,name):return next(x for x in n['inputs'] if x['name']==name)
def disconnect(d,name):
 v=pin(nodes[d],name);i=v.get('link')
 if i is not None:
  l=links.pop(i);nodes[l[1]]['outputs'][l[2]]['links'].remove(i);v['link']=None
def connect(s,slot,d,name):
 global lid
 n=nodes[d];idx=next(i for i,x in enumerate(n['inputs']) if x['name']==name);v=n['inputs'][idx];o=nodes[s]['outputs'][slot];assert v.get('link') is None and v['type']==o['type']
 lid+=1;links[lid]=[lid,s,slot,d,idx,v['type']];o['links']=o.get('links') or [];o['links'].append(lid);v['link']=lid
def replace(d,name,s,slot=0):disconnect(d,name);connect(s,slot,d,name)
def add(kind,title,ins=(),outs=(),widgets=(),size=(270,120)):
 global nid
 nid+=1;n={'id':nid,'type':kind,'pos':[0,0],'size':list(size),'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':kind},'inputs':[{'name':a,'type':b,'link':None} for a,b,_,_ in ins],'outputs':[{'name':a,'type':b,'links':[]} for a,b in outs],'widgets_values':list(widgets),'title':title};nodes[nid]=n
 for k,t,s,slot in ins:connect(s,slot,nid,k)
 return nid
def p(name,typ,s,slot=0):return name,typ,s,slot
def masksolid(title,value,width,height):return add('SolidMask',title,outs=[('MASK','MASK')],widgets=[value,width,height])
def combine(title,d,s,operation='add',x=0,y=0):return add('MaskComposite',title,[p('destination','MASK',d),p('source','MASK',s)],[('MASK','MASK')],[x,y,operation])
def comp(title,d,s,m):return add('ImageCompositeMasked',title,[p('destination','IMAGE',d),p('source','IMAGE',s),p('mask','MASK',m)],[('IMAGE','IMAGE')],[0,0,False])
def clip_to_cover(title,mask):
 inside=combine(title+' ∩ couverture',mask,18,'multiply')
 return combine(title+' − bandeau',inside,22,'subtract')
# Ribbon color is disjoint from every cover palette color: red-pink, not purple.
ribbon=nodes[1179];ribbon['widgets_values']=[64,64,1,0xE6527E];ribbon['title']='Bandeau uniforme rose #E6527E — distinct des 3 couleurs couverture'
if 'widgets_values_named' in ribbon:ribbon['widgets_values_named']={'width':64,'height':64,'batch_size':1,'color':0xE6527E}
# Fixed thresholds are still heuristic: widen green middle range, not a claim
# that green will mathematically dominate for every possible model output.
for n in nodes.values():
 if n['type']=='ThresholdMask' and 'palette exacte couverture' in n.get('title',''):
  val=0.15 if 'seuil sombre' in n['title'] else 0.70
  n['widgets_values']=[val]
  if 'widgets_values_named' in n:n['widgets_values_named']={'value':val}
zero=masksolid('Masque de base vide 64 × 64',0.0,64,64)
def rect(title,x,y,width,height):
 assert all(v%4==0 for v in (x,y,width,height)) and 0<=x<=64-width and 0<=y<=64-height
 block=masksolid(title+f' — rectangle {width} × {height}',1.0,width,height)
 return combine(title+f' — position x={x}, y={y}',zero,block,'add',x,y)
def wart(level,parts):
 r=None
 for j,(x,y,wi,he) in enumerate(parts,1):
  s=rect(f'Niveau {level} — verrue segment {j}',x,y,wi,he)
  r=s if r is None else combine(f'Niveau {level} — unir segment {j}',r,s)
 return clip_to_cover(f'Niveau {level} — verrue jaune',r)
# coordinates are 64x64 top-left, deliberately aligned to source 4x4 grid.
w1=wart(1,[(40,12,8,4),(44,16,4,4)])
w2=wart(2,[(8,20,8,4),(12,24,8,4),(16,28,4,4)])
w3=wart(3,[(16,32,8,4),(20,36,12,4),(24,40,4,4)])
future=combine('Niveau 1 — emplacements à réserver pour II et III',w2,w3)
# Local incremental rectangular sub-zones; the complete cover mask is still
# used at level I, and protects via intersection in these next two stages.
z2=clip_to_cover('Niveau 2 — zone locale gauche',rect('Niveau 2 — zone locale',0,16,24,16))
z2=combine('Niveau 2 — protéger verrue I',z2,w1,'subtract');z2=combine('Niveau 2 — préserver emplacement III',z2,w3,'subtract')
z3=clip_to_cover('Niveau 3 — zone locale bas gauche',rect('Niveau 3 — zone locale',12,28,24,16))
z3=combine('Niveau 3 — préserver zone II',z3,z2,'subtract');z3=combine('Niveau 3 — préserver verrue I',z3,w1,'subtract');z3=combine('Niveau 3 — préserver verrue II',z3,w2,'subtract')
def mask512(title,m):
 a=add('MaskToImage',title+' — masque vers image',[p('mask','MASK',m)],[('IMAGE','IMAGE')]);b=add('ImageScale',title+' — nearest 512',[p('image','IMAGE',a)],[('IMAGE','IMAGE')],['nearest-exact',512,512,'disabled']);return add('ImageToMask',title+' — masque latent',[p('image','IMAGE',b)],[('MASK','MASK')],['red'])
replace(1094,'mask',mask512('Niveau 2 — zone locale',z2));replace(1099,'mask',z2)
replace(1127,'mask',mask512('Niveau 3 — zone locale',z3));replace(1132,'mask',z3)
nodes[1099]['title']='Niveau 2 — retouche locale conservant le reste du niveau I'
nodes[1132]['title']='Niveau 3 — retouche locale conservant le reste du niveau II'
# Reserve future marks as green at level 1, then paint each mark after sampling.
# This is deterministic, NOT generated by the model. Existing book/band still
# composited on top and pages excluded by the masks.
reserved=comp('Niveau 1 — réserver emplacements II et III en vert',1066,1176,future)
mark1=comp('Niveau 1 — ajouter la verrue jaune I',reserved,1178,w1);replace(1076,'destination',mark1)
mark2=comp('Niveau 2 — ajouter la verrue jaune II',1099,1178,w2);replace(1109,'destination',mark2)
mark3=comp('Niveau 3 — ajouter la verrue jaune III',1132,1178,w3);replace(1142,'destination',mark3)
# Prompts are level specific; precise patch masks enforce locality separately.
for n in nodes.values():
 if n['type']=='CLIPTextEncode' and 'couverture — consigne' in n.get('title',''):
  text=n['widgets_values'][0]
  text=text.replace('culminating in the fifth, so the human has five genuinely different options. Intermediate candidates are design options, not additional canonical game levels.', 'culminating at actual level III, with three meaningful and increasingly transformed game levels.')
  text=text.replace('The model receives the original reference and the previous level.', 'Use the previous composited level as the image, and the original reference edge map as structural guidance.')
  if 'niveau 1' in n['title']:
   text+='\n\nLEVEL I: begin the poison transformation; retain a dark sickly green leather base and an integrated yellow wart near the upper-right cover. Preserve ribbon and pages.'
  elif 'niveau 2' in n['title']:
   text+='\n\nLEVEL II: continue from the actual level I image. Intensify the swollen poison leather on the LEFT HALF of the top cover, around x=0 to 23 and y=16 to 31 in the 64-pixel image. Add an attached blocky raised yellow wart there; preserve the rest of the previous cover and the upper-right wart.'
  else:
   text+='\n\nLEVEL III: continue from the actual level II image. Grow a new attached poison wart on the LOWER-LEFT region of the top cover around x=12 to 35 and y=28 to 43. Keep level I and level II warts intact. Increase miasma and add sparse pale external dust in the separate effects pass.'
  n['widgets_values']=[text]
  if 'widgets_values_named' in n:n['widgets_values_named']={'text':text}
note=('MIASME 3 NIVEAUX — 4 passes facturables possibles. Bandeau rose distinct des trois couleurs de couverture. I retouche toute la couverture ; II reprend I et modifie seulement une zone à gauche ; III reprend II et modifie une autre zone en bas à gauche. Des verrues jaunes supplémentaires sont placées mécaniquement à des coordonnées fixes : elles ne sont pas générées par l’IA. Les pages, bandeau et boucle restent protégés si masques corrects. Ouvrir et vérifier modèles/masques/coût avant exécution. Test Comfy/GPU et qualité visuelle non vérifiés.')
nodes[1]['title']='À LIRE — bandeau distinct, progression localisée, 4 passes';nodes[1]['widgets_values']=[note]
if 'widgets_values_named' in nodes[1]:nodes[1]['widgets_values_named']={'text':note}
# Recompute reachability from save nodes, retaining setup and model selections.
keep={1,2,3,4,5,6,7,8,42,43};todo=[n['id'] for n in nodes.values() if n['type']=='SaveImage']
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for x in nodes[i].get('inputs',[]):
  if x.get('link') is not None:todo.append(links[x['link']][1])
links={i:l for i,l in links.items() if l[1] in keep and l[3] in keep}
for i in keep:
 for o in nodes[i].get('outputs',[]):o['links']=[j for j in (o.get('links') or []) if j in links]
 for x in nodes[i].get('inputs',[]):assert x.get('link') is None or x['link'] in links
adj=defaultdict(list);indeg={i:0 for i in keep}
for j,s,ss,d,ds,t in links.values():
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'] and j in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==j
 indeg[d]+=1;adj[s].append(d)
q=deque(i for i in keep if indeg[i]==0);order=[]
while q:
 x=q.popleft();order.append(x)
 for d in adj[x]:
  indeg[d]-=1
  if indeg[d]==0:q.append(d)
assert len(order)==len(keep)
for rank,i in enumerate(order):nodes[i]['order']=rank
shared=[];stages=defaultdict(list)
for i in order:
 n=nodes[i];t=n.get('title','');m=re.search(r'niveau\s+([123])\b',t,re.IGNORECASE)
 if m:stages[int(m[1])].append(n)
 elif 'Effets III' in t:stages[3].append(n)
 else:shared.append(n)
for i,n in enumerate(shared):n['pos']=[(i%8)*850,-3300+(i//8)*400]
for level in (1,2,3):
 for i,n in enumerate(stages[level]):n['pos']=[(i%8)*850,(level-1)*4700+(i//8)*500]
w['nodes']=[nodes[i] for i in order];w['links']=list(links.values());w['last_node_id']=max(keep);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0;w['groups']=[];w.setdefault('extra',{})['ds']={'scale':0.7,'offset':[40,3350]}
(out/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
c=Counter(n['type'] for n in w['nodes']);assert c['KSampler']==4 and c['SaveImage']==3
print('OK',len(keep),'nodes',len(links),'links',c['KSampler'],'samplers',c['SaveImage'],'outputs. Not run in Comfy.')
