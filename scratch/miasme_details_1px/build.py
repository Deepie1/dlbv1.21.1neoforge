#!/usr/bin/env python3
"""One-sampler pilot: isolate AI-colored details at 1 px on a flat 64px cover."""
import json,copy,collections,uuid,hashlib
from pathlib import Path
p=Path('deliverables/miasme_test_niveau1/test_miasme_niveau_1.json');w=json.loads(p.read_text());n={v['id']:v for v in w['nodes']};links={x[0]:x for x in w['links']}
next_id=max(max(n),w['last_node_id'])+1;next_link=max(max(links),w['last_link_id'])+1

def clone(src,title,pos=(11000,4500)):
 global next_id
 x=copy.deepcopy(n[src]);i=next_id;next_id+=1;x['id']=i;x['title']=title;x['pos']=list(pos)
 for v in x.get('inputs',[]):v['link']=None
 for v in x.get('outputs',[]):v['links']=[]
 n[i]=x;return i

def wire(src,dst,dslot=0,ss=0):
 global next_link
 t=n[src]['outputs'][ss]['type'];assert n[dst]['inputs'][dslot]['type']==t and n[dst]['inputs'][dslot]['link'] is None
 j=next_link;next_link+=1;links[j]=[j,src,ss,dst,dslot,t];n[src]['outputs'][ss].setdefault('links',[]).append(j);n[dst]['inputs'][dslot]['link']=j

def widget(i,vals,named):n[i]['widgets_values']=vals;n[i]['widgets_values_named']=named

def channel(name,channel):
 i=clone(3184,name);widget(i,[channel],{'channel':channel});wire(1064,i);return i

def threshold(name,source,value):
 i=clone(9,name);widget(i,[value],{'value':value});wire(source,i);return i

def inv(name,source):
 i=clone(15,name);wire(source,i);return i

def combine(name,a,b,op):
 i=clone(17,name);widget(i,[0,0,op],{'x':0,'y':0,'operation':op});wire(a,i);wire(b,i,1);return i

def fill(name,color):
 i=clone(1176,name);widget(i,[64,64,1,color],{'width':64,'height':64,'batch_size':1,'color':color});return i

def composite(name,dest,src,mask):
 i=clone(3227,name);wire(dest,i);wire(src,i,1);wire(mask,i,2);return i

def save(name,src,prefix,template=3297):
 i=clone(template,name);wire(src,i);widget(i,[prefix],{'filename_prefix':prefix});return i

prompt=('A single closed enchanted book, top-down isometric game inventory sprite. '
'The cover is flat olive-green leather, with one distinct diseased yellow-green raised wart and short deep dark-green fissures on the exposed cover. '
'The wart is made of small irregular connected color clusters with fine individual pixel accents, tiny asymmetrical lobes, dark recesses and a few pale highlights. '
'Hand-crafted detailed pixel art on a 64 by 64 pixel grid; the book silhouette remains chunky, but the wart and fissures have much finer one-pixel details inside the coarse base pixels. '
'Large, clearly recognizable organic wart, not a letter, not a symbol, not a stripe, no text, no random isolated noise. '
'Keep the leather outside the wart plain and even; keep the gold buckle, strap and pages in their original places.')
n[1057]['widgets_values']=[prompt];n[1057]['widgets_values_named']['text']=prompt
n[1]['title']='À LIRE — TEST I — MOTIFS 1×1 SUR FOND UNI'
n[1]['widgets_values']=['Test expérimental : 1 sampler seulement. Le livre reste 64×64 ; ses gros pixels 4×4 sont conservés et les motifs peuvent utiliser des pixels 1×1. Le jaune détecté dans la génération est séparé du fond, puis recollé avec des creux sombres proches. Deux diagnostics et un masque de sélection permettent de repérer les échecs. Les seuils peuvent perdre ou sélectionner de faux motifs. Vérifier le coût Cloud avant lancement. Aucun rendu GPU vérifié.']
n[1]['widgets_values_named']['text']=n[1]['widgets_values'][0]
# Protected area: exclude band and clasp even where the cover mask overlaps.
allowed1=combine('Zone motif : couverture moins bandeau',18,22,'subtract')
allowed=combine('Zone motif : sans boucle',allowed1,25,'subtract')
r=channel('Canal rouge IA réduit à 64', 'red');g=channel('Canal vert IA réduit à 64','green');b=channel('Canal bleu IA réduit à 64','blue')
r_hi=threshold('Jaune : rouge > 0.50',r,.50);g_hi=threshold('Jaune : vert > 0.47',g,.47)
b_hi=threshold('Jaune : bleu > 0.60',b,.60);b_low=inv('Jaune : bleu ≤ 0.60',b_hi)
rb=combine('Jaune : différence rouge − bleu',r,b,'subtract');rb_hi=threshold('Jaune : rouge supérieur au bleu de 0.12',rb,.12)
y1=combine('Jaune : rouge et vert',r_hi,g_hi,'multiply');y2=combine('Jaune : bleu bas',y1,b_low,'multiply');y3=combine('Jaune : contraste rouge − bleu',y2,rb_hi,'multiply');yellow=combine('Jaune : motifs dans couverture autorisée',y3,allowed,'multiply')
# Keep only dark pixels that exist near detected yellow. Grow selects a search
# neighborhood; it does NOT paint an outline or invent a shape.
grow=next_id;next_id+=1
n[grow]={'id':grow,'type':'GrowMask','pos':[13500,4500],'size':[310,120],'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':'GrowMask'},'inputs':[{'name':'mask','type':'MASK','link':None}],'outputs':[{'name':'MASK','type':'MASK','links':[]}],'title':'Voisinage des motifs : recherche 2 pixels','widgets_values':[2,True],'widgets_values_named':{'expand':2,'tapered_corners':True}};wire(yellow,grow)
g_bright=threshold('Creux : vert > 0.36',g,.36);g_dark=inv('Creux : vert ≤ 0.36',g_bright);dark1=combine('Creux : sombres proches du jaune',g_dark,grow,'multiply');dark=combine('Creux : couverture autorisée',dark1,allowed,'multiply')
r_lit=threshold('Lumière : rouge > 0.80',r,.80);g_lit=threshold('Lumière : vert > 0.78',g,.78);lit1=combine('Lumière : rouge et vert',r_lit,g_lit,'multiply');lit=combine('Lumière : à l’intérieur des motifs',lit1,yellow,'multiply')
cdark=fill('Palette détail : creux vert sombre #263B2C',0x263B2C);cyellow=fill('Palette détail : jaune #D6C74A',0xD6C74A);clight=fill('Palette détail : jaune clair #F2E998',0xF2E998)
c1=composite('Fond uniforme + creux issus IA',3227,cdark,dark);c2=composite('Ajouter les motifs jaunes issus IA',c1,cyellow,yellow);c3=composite('Ajouter les lumières issues IA',c2,clight,lit)
# Restore band, clasp and final shadows using the source graph's inputs.
last=c3
for old in [1076,1086,3194,1088]:
 i=clone(old,'TEST 1px — '+str(n[old].get('title','')))
 for k,inp in enumerate(n[old]['inputs']):
  if inp.get('link') is None:continue
  _,src,ss,_,_,_=links[inp['link']]
  if k==0:src,ss=last,0
  wire(src,i,k,ss)
 last=i
final=save('TEST 1px — SPRITE FINAL',last,'miasme_1px/final',1089)
mask_image=clone(28,'TEST 1px — masque des motifs jaunes');wire(yellow,mask_image)
mask_save=save('TEST 1px — sélection jaune (diagnostic)',mask_image,'miasme_1px/03_selection_jaune')
for i,path in [(3297,'miasme_1px/01_brut_512'),(3298,'miasme_1px/02_avant_selection_64')]:widget(i,[path],{'filename_prefix':path})
# Retain source assets/loaders and only required ancestors of these four outputs.
roots=[3297,3298,mask_save,final];keep={1,2,3,4,5,6,7,8,42,43,1413,2367};todo=roots[:]
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i)
 for v in n[i].get('inputs',[]):
  if v.get('link') is not None:todo.append(links[v['link']][1])
n={i:x for i,x in n.items() if i in keep};links={j:x for j,x in links.items() if x[1] in keep and x[3] in keep}
for x in n.values():
 for o in x.get('outputs',[]):o['links']=[j for j in (o.get('links') or []) if j in links]
 for v in x.get('inputs',[]):assert v.get('link') is None or v['link'] in links
adj=collections.defaultdict(list);deg={i:0 for i in n}
for j,src,ss,dst,ds,t in links.values():
 assert n[src]['outputs'][ss]['type']==t==n[dst]['inputs'][ds]['type'] and j in n[src]['outputs'][ss]['links'] and n[dst]['inputs'][ds]['link']==j
 adj[src].append(dst);deg[dst]+=1
queue=collections.deque(i for i in n if not deg[i]);order=[]
while queue:
 i=queue.popleft();order.append(i)
 for d in adj[i]:
  deg[d]-=1
  if deg[d]==0:queue.append(d)
assert len(order)==len(n)
levels={}
rows=collections.Counter()
for k,i in enumerate(order):
 node=n[i];node['order']=k
 parents=[links[v['link']][1] for v in node.get('inputs',[]) if v.get('link') is not None]
 level=1+max((levels[x] for x in parents),default=-1);levels[i]=level
 node['pos']=[level*670,rows[level]*400];rows[level]+=1
n[1]['pos']=[-700,-500]
w['nodes']=[n[i] for i in order];w['links']=list(links.values());w['last_node_id']=next_id-1;w['last_link_id']=next_link-1;w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'miasme-details-1px-level-1-pilot-2026-11-28'))
c=collections.Counter(v['type'] for v in n.values());assert (c['KSampler'],c['SaveImage'],c['LoadImage'])==(1,4,9)
out=Path('deliverables/miasme_details_1px/test_miasme_details_1px.json');out.write_text(json.dumps(w,indent=2,ensure_ascii=False)+'\n')
print('PASS',len(n),'nodes',len(links),'links',c['KSampler'],'sampler',c['SaveImage'],'saves. Source SHA-256:',hashlib.sha256(p.read_bytes()).hexdigest())
print('IDs',{'allowed':allowed,'yellow':yellow,'dark':dark,'lit':lit,'final':final,'mask_save':mask_save})
