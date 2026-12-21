#!/usr/bin/env python3
"""Transform the actual user-exported ComfyUI workflow; no Comfy execution."""
from pathlib import Path
from collections import defaultdict,deque,Counter
import copy,json,shutil,uuid,hashlib
S=Path('2deep_lucky_block_livres_enchantes.json');R=Path('deliverables/livres_miasma_superpose');R.mkdir(parents=True,exist_ok=True)
raw=S.read_bytes();w=json.loads(raw);nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
assert hashlib.sha256(raw).hexdigest()=='e4d409661d07900c8e06473c0d18f8187f920db7f994444015e827ba9cff3e80'
for name in ('reference_livre.png','masque_pages_protegees_maskeditor.png','masque_contour_protege_maskeditor.png','masque_effets_exterieurs_maskeditor.png'):
 shutil.copy2(Path('deliverables/livres_sdxl_miasma')/name,R/name)
nid=max(nodes);lid=max(links)
def inp(n,name):return next(x for x in n['inputs'] if x['name']==name)
def disconnect(dest,name):
 target=nodes[dest];v=inp(target,name);id=v.get('link')
 if id is not None:
  l=links.pop(id);out=nodes[l[1]]['outputs'][l[2]];out['links'].remove(id);v['link']=None

def connect(source,slot,dest,name):
 global lid
 o=nodes[source]['outputs'][slot];target=nodes[dest];idx=next(i for i,x in enumerate(target['inputs']) if x['name']==name);v=target['inputs'][idx];assert v.get('link') is None and o['type']==v['type'],(source,dest,name,o['type'],v['type'])
 lid+=1;links[lid]=[lid,source,slot,dest,idx,o['type']];o['links']=o.get('links') or [];o['links'].append(lid);v['link']=lid

def replace(dest,name,source,slot=0):disconnect(dest,name);connect(source,slot,dest,name)
def new(kind,title,x,y,ins,outs,widgets=(),size=(270,120)):
 global nid
 nid+=1;n={'id':nid,'type':kind,'pos':[x,y],'size':list(size),'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':kind},'inputs':[{'name':k,'type':t,'link':None} for k,t,_,_ in ins],'outputs':[{'name':k,'type':t,'links':[]} for k,t in outs],'widgets_values':list(widgets),'title':title};nodes[nid]=n
 for name,typ,s,slot in ins:connect(s,slot,nid,name)
 return nid
def p(k,t,s,slot=0):return (k,t,s,slot)
def solid(title,color,x,y):return new('EmptyImage',title,x,y,[],[('IMAGE','IMAGE')],[64,64,1,int(color.lstrip('#'),16)])
def comp(title,d,s,m,x,y):return new('ImageCompositeMasked',title,x,y,[p('destination','IMAGE',d),p('source','IMAGE',s),p('mask','MASK',m)],[('IMAGE','IMAGE')],[0,0,False])
def palette(title,image,base,dark,light,x,y):
 green=new('ImageToMask',title+' — canal vert',x,y,[p('image','IMAGE',image)],[('MASK','MASK')],['green'])
 abovelow=new('ThresholdMask',title+' — seuil sombre',x+300,y,[p('mask','MASK',green)],[('MASK','MASK')],[0.32])
 below=new('InvertMask',title+' — zones sombres',x+600,y,[p('mask','MASK',abovelow)],[('MASK','MASK')])
 above=new('ThresholdMask',title+' — zones claires',x+300,y+140,[p('mask','MASK',green)],[('MASK','MASK')],[0.67])
 d=comp(title+' — détail sombre',base,dark,below,x+900,y)
 return comp(title+' — détail clair',d,light,above,x+1200,y)
# The supplied user selections for reference, pages, models, aura and contour remain unchanged.
# Three new prototype masks must be loaded explicitly; original saved assets are not overwritten.
for id,name,title in [(3,'masque_couverture_complete_maskeditor.png','02 — CHARGER masque_couverture_complete_maskeditor.png'),(4,'masque_bandeau_complet_maskeditor.png','03 — CHARGER masque_bandeau_complet_maskeditor.png'),(5,'masque_boucle_maskeditor.png','04 — CHARGER masque_boucle_maskeditor.png')]:
 n=nodes[id];n['title']=title;n['widgets_values']=[name,'image'];n['widgets_values_named']={'image':name,'upload':'image'}
nodes[7]['title']='06 — ANCIEN contour protégé — conservé, non utilisé par les couches'
# Subtract pages only: no subtraction of band/clasp from the cover, no subtraction
# of the clasp from the band. All three masks are independently clipped to book.
for id in (18,22,25):replace(id,'source',12)
nodes[18]['title']='Couverture ∩ livre — sans pages, chevauche bandeau et boucle'
nodes[22]['title']='Bandeau ∩ livre — sans pages, passe aussi sous la boucle'
nodes[25]['title']='Boucle ∩ livre — sans pages'
replace(28,'mask',18)
for id in (1066,1099,1132):replace(id,'mask',18)
for id in (1076,1109,1142):replace(id,'mask',22)
for id in (1086,1119,1152):replace(id,'mask',25)
# Fixed 4x4 grid on the editable material: 512 -> 16 -> 64 nearest. Palette
# projection uses model-produced green-channel masks and exactly 3 given colors.
base=solid('Palette couverture — base vert #4D6945','#4D6945',-1000,-4600)
dark=solid('Palette couverture — creux violet #463451','#463451',-700,-4600)
light=solid('Palette couverture — verrues jaunes #D6C74A','#D6C74A',-400,-4600)
ribbon=solid('Bandeau — violet uniforme #463451','#463451',-100,-4600)
for level,down,quant,finish,band,clasp in [(1,1064,1065,1066,1076,1086),(2,1097,1098,1099,1109,1119),(3,1130,1131,1132,1142,1152)]:
 n=nodes[down];n['title']=f'Niveau {level} — vers 16 × 16, grille 4 × 4';n['widgets_values']=['nearest-exact',16,16,'disabled'];n['widgets_values_named']={'upscale_method':'nearest-exact','width':16,'height':16,'crop':'disabled'}
 up=new('ImageScale',f'Niveau {level} — agrandir grille à 64 × 64',0,(level-1)*2600,[p('image','IMAGE',down)],[('IMAGE','IMAGE')],['nearest-exact',64,64,'disabled'])
 painted=palette(f'Niveau {level} — palette exacte couverture',up,base,dark,light,300,(level-1)*2600)
 replace(finish,'source',painted);nodes[finish]['title']=f'Niveau {level} — collage couverture pleine'
 replace(band,'source',ribbon);nodes[band]['title']=f'Niveau {level} — bandeau plein uniforme par-dessus couverture'
 replace(clasp,'source',2);nodes[clasp]['title']=f'Niveau {level} — boucle originale dorée par-dessus bandeau'
 # Keep existing level-specific textual directions and seeds intact.
# External effects: snap to the same grid, preserve existing selection heuristic,
# then map the selected RGB to a three-color bright palette distinct from book.
n=nodes[1160];n['title']='Effets III — vers 16 × 16, grille 4 × 4';n['widgets_values']=['nearest-exact',16,16,'disabled'];n['widgets_values_named']={'upscale_method':'nearest-exact','width':16,'height':16,'crop':'disabled'}
aura_up=new('ImageScale','Effets III — agrandir grille à 64 × 64',6450,6000,[p('image','IMAGE',1160)],[('IMAGE','IMAGE')],['nearest-exact',64,64,'disabled']);replace(1161,'image',aura_up)
ab=solid('Effets — vert pâle #B7E978','#B7E978',1000,-4600);ad=solid('Effets — mauve clair #CAB5E8','#CAB5E8',1300,-4600);al=solid('Effets — jaune très clair #F1F4B8','#F1F4B8',1600,-4600)
aura=palette('Effets III — palette claire',1161,ab,ad,al,7000,7000);replace(1172,'source',aura)
# Record the input hash and explicit cost in Note (both values formats for UI restore).
note=('MIASME UNIQUEMENT — 3 niveaux, 4 KSampler actifs (3 couverture + 1 effet), 3 PNG. Départ du JSON utilisateur SHA-256 e4d409661d07900c8e06473c0d18f8187f920db7f994444015e827ba9cff3e80. Charger les 3 nouveaux masques aux nœuds 02–04, vérifier référence, pages et effets. Les couches se recouvrent dans l’ordre couverture, bandeau, boucle ; pages protégées. Couverture et effets sur grille 4×4 si masques alignés. Palette fixe 3 couleurs ; les détails IA, les auras et leur qualité ne sont pas garantis. Valider les masques puis le coût avant de lancer. Aucun test ComfyUI ou GPU effectué.')
nodes[1]['widgets_values']=[note];nodes[1]['widgets_values_named']={'text':note};nodes[1]['title']='À LIRE — masques superposés, 3 niveaux, 4 passes'
# Remove only now-unreachable old band/clasp generation chains and unused masks;
# retain the user's original reference, masks and model selections in their nodes.
keep={1,2,3,4,5,6,7,8,42,43};stack=[n['id'] for n in nodes.values() if n['type']=='SaveImage']
while stack:
 a=stack.pop()
 if a in keep:continue
 keep.add(a)
 for v in nodes[a].get('inputs',[]):
  id=v.get('link')
  if id is not None:stack.append(links[id][1])
# Some explicitly retained nodes may have incoming edges; LoadImage and loaders don't.
links={id:l for id,l in links.items() if l[1] in keep and l[3] in keep}
for id in keep:
 n=nodes[id]
 for o in n.get('outputs',[]):o['links']=[v for v in (o.get('links') or []) if v in links]
 for i in n.get('inputs',[]):assert i.get('link') is None or i['link'] in links
# Topological order after edits, with strict port checking.
adj=defaultdict(list);indeg={id:0 for id in keep}
for id,s,ss,d,ds,t in links.values():
 assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type']
 assert id in nodes[s]['outputs'][ss]['links'] and nodes[d]['inputs'][ds]['link']==id
 indeg[d]+=1;adj[s].append(d)
q=deque(k for k in keep if indeg[k]==0);order=[]
while q:
 k=q.popleft();order.append(k)
 for v in adj[k]:
  indeg[v]-=1
  if indeg[v]==0:q.append(v)
assert len(order)==len(keep)
for i,k in enumerate(order):nodes[k]['order']=i
# Compactly arrange controls and three rows, avoiding huge original offsets.
shared=[];perlevel=defaultdict(list)
for k in order:
 n=nodes[k];t=n.get('title','');matched=None
 for lvl in (1,2,3):
  if f'niveau {lvl}' in t.lower() or f'niveau {lvl} ' in t.lower() or ('Effets III' in t and lvl==3):matched=lvl;break
 if matched:perlevel[matched].append(n)
 else:shared.append(n)
for i,n in enumerate(shared):n['pos']=[(i%8)*850,-2800+(i//8)*400]
for lvl in (1,2,3):
 for i,n in enumerate(perlevel[lvl]):n['pos']=[(i%8)*850,(lvl-1)*3300+(i//8)*500]
w['nodes']=[nodes[k] for k in order];w['links']=list(links.values());w['last_node_id']=max(keep);w['last_link_id']=max(links);w['id']=str(uuid.uuid4());w['revision']=0;w['groups']=[];w.setdefault('extra',{})['ds']={'scale':0.7,'offset':[40,2850]}
out=R/'deep_lucky_block_livres_enchantes.json';out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
c=Counter(n['type'] for n in w['nodes']);assert c['KSampler']==4 and c['SaveImage']==3
for i in (2,6,7,8,42,43):
 original=next(n for n in json.loads(raw)['nodes'] if n['id']==i)
 assert nodes[i]['widgets_values']==original['widgets_values'] and nodes[i].get('widgets_values_named')==original.get('widgets_values_named')
print('Original SHA-256',hashlib.sha256(raw).hexdigest());print('Output',len(w['nodes']),'nodes',len(w['links']),'links',c['KSampler'],'samplers',c['SaveImage'],'saves; no Comfy execution')
