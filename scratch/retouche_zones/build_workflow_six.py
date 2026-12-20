#!/usr/bin/env python3
"""Build six genuine serial masked editing passes, from user-supplied workflow 888.
No Comfy execution; import the seven masks and verify images before use.
"""
import copy,json,subprocess,zipfile,collections,hashlib,uuid
from pathlib import Path
P=Path('deliverables/retouche_6_zones');P.mkdir(parents=True,exist_ok=True); masksdir=P/'masques';masksdir.mkdir(exist_ok=True)
inputfile=Path('/tmp/arena-coding-uploads/image_flux3_klein_image_edit 888.json')
ref=Path('/tmp/arena-coding-uploads/enchanted_book5-5.jpg');sep=Path('/tmp/arena-coding-uploads/masque_zones_modifiables_livres-3.png')
proto=Path('deliverables/masques_semantiques_livres_prototype.zip')
w=json.loads(inputfile.read_text()); w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL, w['id'] + ':six-zone-retouch-v1')); nodes={n['id']:n for n in w['nodes']}; links={l[0]:l for l in w['links']}
assert len(nodes)==931 and nodes[974]['widgets_values']==['klein_pixel_32.safetensors',1]
orig_prompts={i:copy.deepcopy(nodes[i]) for i in [63,64,66]+[91+(n-3)*9 for n in range(3,101)]}
with zipfile.ZipFile(proto) as z:
 for n in z.namelist():
  if n.startswith('communs_5_livres/') and n.endswith('.png'):
   (masksdir/Path(n).name).write_bytes(z.read(n))
# Background effects are an additional protected region, sampled during pass 1,
# not a seventh sampler.  Restrict to locally white original pixels within 16px
# of the book and original separator mask; never write over the source book.
W,H=960,160
rgb=subprocess.check_output(['convert',str(ref),'-depth','8','rgb:-']); alpha=subprocess.check_output(['convert',str(sep),'-alpha','extract','-depth','8','gray:-']);assert len(rgb)==W*H*3 and len(alpha)==W*H
effect=bytearray(W*H);origins=[0,198,397,595,793]
for off in origins:
 width=min(160,W-off); dist=[999]*(width*H);q=collections.deque()
 for y in range(H):
  for x in range(width):
   k=y*W+off+x;r,g,b=rgb[3*k:3*k+3]
   if min(r,g,b)<240:dist[y*width+x]=0;q.append((x,y))
 while q:
  x,y=q.popleft();d=dist[y*width+x]
  if d>=16:continue
  for xx,yy in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if 0<=xx<width and 0<=yy<H and dist[yy*width+xx]>d+1:
    dist[yy*width+xx]=d+1;q.append((xx,yy))
 for y in range(H):
  for x in range(width):
   k=y*W+off+x;r,g,b=rgb[3*k:3*k+3]
   if alpha[k]==0 and min(r,g,b)>=250 and 1<=dist[y*width+x]<=16:effect[k]=255
assert any(effect) and not any(v and a for v,a in zip(effect,alpha))
subprocess.run(['convert','-size','960x160','-depth','8','gray:-','-define','png:color-type=0',str(masksdir/'07_effets_fond_proche.png')],input=bytes(effect),check=True)
maskfiles=['01_couverture_superieure.png','02_ruban_superieur.png','03_boucle_doree.png','04_ruban_inferieur.png','05_pages_avant.png','06_pages_droite.png','07_effets_fond_proche.png']
assert all((masksdir/f).exists() for f in maskfiles)
baseid=max(nodes); nextlink=max(links)
def add(n):
 global baseid
 baseid+=1;n['id']=baseid;n['order']=0;nodes[baseid]=n;w['nodes'].append(n);return baseid
def clone(src,title,pos):
 n=copy.deepcopy(nodes[src]);n['title']=title;n['pos']=pos;n['mode']=0;n['flags']={}
 for x in n.get('inputs',[]):x['link']=None
 for x in n.get('outputs',[]):x['links']=[]
 return add(n)
def addlink(src,slot,dst,name):
 global nextlink
 target=nodes[dst];idx=next(i for i,x in enumerate(target['inputs']) if x['name']==name)
 assert target['inputs'][idx].get('link') is None,(dst,name)
 nextlink+=1;ty=nodes[src]['outputs'][slot]['type']; ty=target['inputs'][idx]['type'] if ty=='*' and target['inputs'][idx]['type']!='*' else ty; l=[nextlink,src,slot,dst,idx,ty];links[nextlink]=l;target['inputs'][idx]['link']=nextlink
 if nodes[src]['outputs'][slot].get('links') is None:nodes[src]['outputs'][slot]['links']=[]
 nodes[src]['outputs'][slot]['links'].append(nextlink)
 return nextlink
def unlink(dst,name):
 target=nodes[dst];idx=next(i for i,x in enumerate(target['inputs']) if x['name']==name);lid=target['inputs'][idx].get('link');assert lid is not None,(dst,name)
 l=links.pop(lid);src,slot=l[1:3];nodes[src]['outputs'][slot]['links'].remove(lid);target['inputs'][idx]['link']=None
 return (src,slot)
def replace(dst,name,src,slot=0):unlink(dst,name);addlink(src,slot,dst,name)
def scalar_node(typ,title,pos,ins,outs,widgets,named):
 return add({'type':typ,'pos':pos,'size':[260,110],'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':typ},'inputs':[{'name':n,'type':t,'link':None} for n,t in ins],'outputs':[{'name':n,'type':t,'links':[]} for n,t in outs],'title':title,'widgets_values':widgets,'widgets_values_named':named})
# LoadImage -> red ImageToMask -> intersect with original alpha-derived mask 78.
exact=[]
for i,name in enumerate(maskfiles):
 a=clone(78,f'MASQUE {i+1:02d} — IMPORTER {name}',[-1800,-1800+i*240]);nodes[a]['widgets_values']=[name,'image'];nodes[a]['widgets_values_named']={'image':name,'upload':'image'}
 b=clone(79,f'Canal rouge — {name}',[-1500,-1800+i*240]);addlink(a,0,b,'image')
 c=scalar_node('MaskComposite',f'Protection bandes × {name}',[-1200,-1800+i*240],[('destination','MASK'),('source','MASK')],[('MASK','MASK')],[0,0,'multiply'],{'x':0,'y':0,'operation':'multiply'})
 addlink(b,0,c,'destination');addlink(78,1,c,'source');exact.append(c)
# Combine cover with background effects in pass 1 (no extra KSampler). If no
# effects are desired upload a black 960x160 image as mask 07.
coverandfx=scalar_node('MaskComposite','Passe 1 : couverture + effets proches',[-850,-1800],[('destination','MASK'),('source','MASK')],[('MASK','MASK')],[0,0,'add'],{'x':0,'y':0,'operation':'add'})
addlink(exact[0],0,coverandfx,'destination');addlink(exact[6],0,coverandfx,'source')
composite_masks=[coverandfx]+exact[1:6]
# Larger noise masks aid context/latent sampling; they are re-clipped by the
# original separator. Final image composition always uses exact masks above.
noise_masks=[]
for i,e in enumerate(composite_masks):
 g=scalar_node('GrowMask',f'Contexte latent passe {i+1:02d} — 12 px',[-600,-1800+i*240],[('mask','MASK')],[('MASK','MASK')],[12,True],{'expand':12,'tapered_corners':True});addlink(e,0,g,'mask')
 c=scalar_node('MaskComposite',f'Contexte passe {i+1:02d} × masque original',[-300,-1800+i*240],[('destination','MASK'),('source','MASK')],[('MASK','MASK')],[0,0,'multiply'],{'x':0,'y':0,'operation':'multiply'});addlink(g,0,c,'destination');addlink(78,1,c,'source');noise_masks.append(c)
# First pass reuses original 100 samplers and original selected seed/config.
replace(85,'mask',noise_masks[0]);replace(88,'destination',54);replace(88,'mask',composite_masks[0])
for i in range(3,101):
 comp=98+(i-3)*9;replace(comp,'destination',54);replace(comp,'mask',composite_masks[0])
suffixes=[
'PASS 1 OF 6 — UPPER COVER AND NEARBY EFFECTS ONLY. Edit the upper cover surface according to the enchantment above, respecting its palette and five stages. Add short blocky particles in the nearby white background only when the enchantment calls for them; otherwise keep it white. Do not replace the book silhouette, pages, ribbon, or buckle. Keep recognizable book geometry.',
'PASS 2 OF 6 — UPPER RIBBON ONLY. Edit the upper diagonal ribbon according to the above enchantment, while retaining a clearly readable ribbon attached to the book. Adapt its color only if consistent with the enchantment. No text, tiny noise, smooth shading, or disconnection.',
'PASS 3 OF 6 — BUCKLE ONLY. Retouch the small buckle or clasp according to the enchantment, preserving its position, blocky form and readability. It must remain a clasp, not a detached floating object. Use the enchantment palette and pixel clusters.',
'PASS 4 OF 6 — LOWER RIBBON ONLY. Retouch the lower ribbon or binding according to the enchantment. Keep its relationship with the upper ribbon and clasp, preserve a solid book shape, and use the enchantment palette with clean pixel clusters.',
'PASS 5 OF 6 — FRONT PAGE BLOCK ONLY. Retouch the front-facing pages in the enchantment palette without removing or obscuring the book pages. Preserve a coherent light-and-shadow plane, blocky paper layers, and unmistakable book construction.',
'PASS 6 OF 6 — RIGHT PAGE BLOCK ONLY. Retouch the right-facing pages consistently with the front pages, perspective and enchantment palette. Maintain visible pages, the isometric book geometry and coherent stepped pixel-art shading.'
]
common=' For this masked edit, output exactly five recognizable isometric Minecraft books, one in each original position, separated by white gaps. Treat the existing image as the reference; preserve already completed parts. Large regular pixel clusters, sharp stepped edges, no photorealistic or smooth 3D rendering. The mask controls what is ultimately retained.'
def stage_text_node(layout,stage,i,pos):
 n=clone(92,f'Retouche {i:03d} — consigne zone {stage+1:02d}',pos)
 nodes[n]['widgets_values']=['',suffixes[stage]+common,'\n\n'];nodes[n]['widgets_values_named']={'string_a':'','string_b':suffixes[stage]+common,'delimiter':'\n\n'}
 addlink(layout,0,n,'string_a');return n
# Stage 1 adds a zone-specific instruction without altering original prompts.
for i in range(1,101):
 layout={1:49,2:68}.get(i,93+(i-3)*9); x,y=nodes[layout]['pos'];s=stage_text_node(layout,0,i,[x,y-220])
 if i<=2:replace(69,f'inputs.input{i-1}',s)
 else:replace(94+(i-3)*9,'text',s)
# Stages 2–6. Each stage genuinely samples its own masked image and composites
# exactly that semantic region onto the previous result.
per_stage=[]
for i in range(1,101):
 layout={1:49,2:68}.get(i,93+(i-3)*9);out={1:9,2:76}.get(i,99+(i-3)*9);previous={1:89,2:90}.get(i,98+(i-3)*9);orig_sampler={1:7,2:74}.get(i,96+(i-3)*9)
 label=nodes[out].get('title',f'{i:03d}'); seed=nodes[orig_sampler]['widgets_values'][0]
 unlink(out,'images')
 ids=[]
 # New work area deliberately kept separate from the original canvas.
 by=30000+(i-1)*520
 for stage in range(1,6):
  x=stage*2400
  st=stage_text_node(layout,stage,i,[x,by]);enc=clone(94,f'{i:03d} — encodage zone {stage+1}',[x+260,by]);addlink(st,0,enc,'text');addlink(2,0,enc,'clip')
  r=clone(95,f'{i:03d} — référence étape {stage+1}',[x+520,by]);addlink(enc,0,r,'positive');addlink(58,0,r,'negative');addlink(3,0,r,'vae');addlink(previous,0,r,'images.image0')
  va=clone(83,f'{i:03d} — encoder image précédente {stage+1}',[x+520,by+150]);addlink(previous,0,va,'pixels');addlink(3,0,va,'vae')
  lm=clone(85,f'{i:03d} — masque latent zone {stage+1}',[x+780,by+150]);addlink(va,0,lm,'samples');addlink(noise_masks[stage],0,lm,'mask')
  ks=clone(orig_sampler,f'{i:03d} — passe {stage+1}/6',[x+1040,by]);newseed=(seed+stage*1_000_003)%(2**50);nodes[ks]['widgets_values'][0]=newseed;nodes[ks]['widgets_values_named']['seed']=newseed
  addlink(974,0,ks,'model');addlink(r,0,ks,'positive');addlink(r,1,ks,'negative');addlink(lm,0,ks,'latent_image')
  vd=clone(97,f'{i:03d} — décoder zone {stage+1}',[x+1280,by]);addlink(ks,0,vd,'samples');addlink(3,0,vd,'vae')
  co=clone(98,f'{i:03d} — conserver uniquement zone {stage+1}',[x+1540,by]);addlink(previous,0,co,'destination');addlink(vd,0,co,'source');addlink(composite_masks[stage],0,co,'mask')
  previous=co;ids.append((st,enc,r,va,lm,ks,vd,co))
 addlink(previous,0,out,'images');per_stage.append(ids)
# Fix stale labels; do not modify stored LoRA value or user prompts.
nodes[974]['title']='LoRA commune — Black Magik 32 (toutes les branches)'
note=('SIX RETOUCHES MASQUÉES PAR PLANCHE — 100 SORTIES ACTIVES\n\n'
'IMPORTANT : 600 passes KSampler au total, 50 étapes chacune, sans relance automatique. Coût et durée potentiellement très élevés ; l’exécution peut dépasser la limite Cloud. Ne lancez pas sans vérifier votre forfait et vos crédits.\n\n'
'Importer les sept PNG du dossier masques dans les sept nœuds MASQUE 01 à 07 : la référence ID54 et le masque de séparation original ID78 doivent aussi être disponibles. Les masques sont en 960 × 160, blanc=retouche ; ImageToMask lit le canal rouge. Les masques sont croisés avec la sortie MASK d’ID78 ; ne pas remplacer ni modifier ID78.\n\n'
'Ordre : couverture + effets proches facultatifs, ruban supérieur, boucle, ruban inférieur, pages avant, pages droite. Chaque passe ré-encode l’image précédente, échantillonne sa zone puis recompose seulement le masque exact sur l’image précédente. Une marge de 12 pixels concerne uniquement le bruit latent, jamais la composition finale.\n\n'
'Le masque 07 autorise des effets à proximité sur le fond blanc sans passe supplémentaire ; remplacer son entrée par une image noire 960 × 160 pour désactiver les effets. Ce masque et les six autres sont des prototypes à vérifier par rapport à la référence réellement chargée.\n\n'
'La LoRA utilisée est klein_pixel_32.safetensors force 1. Les 100 prompts et préfixes sont conservés. Aucun contrôle visuel automatique, aucune garantie de pixel art ni d’exécution ; pas de découpe ou redimensionnement final. Ce workflow n’a pas été testé dans Comfy Cloud.')
nodes[973]['title']='À LIRE — six passes, 100 planches, sept masques à importer';nodes[973]['widgets_values']=[note];nodes[973]['widgets_values_named']={'text':note}
# Update graph and assign a valid UI topological order.
w['links']=list(links.values());w['last_node_id']=baseid;w['last_link_id']=nextlink
indeg={i:0 for i in nodes};adj=collections.defaultdict(list)
for lid,s,so,d,di,ty in w['links']:
 assert nodes[d]['inputs'][di]['link']==lid and lid in nodes[s]['outputs'][so]['links']
 indeg[d]+=1;adj[s].append(d)
q=collections.deque(i for i in nodes if indeg[i]==0);order=[]
while q:
 i=q.popleft();order.append(i)
 for t in adj[i]:
  indeg[t]-=1
  if not indeg[t]:q.append(t)
assert len(order)==len(nodes),'cycle in graph'
for ix,i in enumerate(order):nodes[i]['order']=ix
for i,n in orig_prompts.items():
 # Only link lists/order change, the prompt content is never modified.
 assert nodes[i]['widgets_values']==n['widgets_values'] and nodes[i].get('widgets_values_named')==n.get('widgets_values_named')
assert nodes[974]['widgets_values']==['klein_pixel_32.safetensors',1]
assert len([n for n in nodes.values() if n['type']=='KSampler' and n['mode']==0])==600
assert len([n for n in nodes.values() if n['type']=='SaveImage' and n['mode']==0])==100
for i in range(1,101):
 out={1:9,2:76}.get(i,99+(i-3)*9)
 assert links[nodes[out]['inputs'][0]['link']][1]==per_stage[i-1][-1][-1]
 for st,enc,r,va,lm,ks,vd,co in per_stage[i-1]:
  assert nodes[ks]['widgets_values'][2:]==[50,1.5,'euler','simple',1]
  assert links[next(x['link'] for x in nodes[co]['inputs'] if x['name']=='source')][1]==vd
  assert links[next(x['link'] for x in nodes[co]['inputs'] if x['name']=='mask')][1] in composite_masks
out=P/'workflow_100_livres_6_passes_lora32.json';out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('OK',len(nodes),'nodes',len(links),'links, 600 samplers, 100 saves, 7 semantic masks. Effects selected pixels',sum(bool(v) for v in effect))
print('Input sha256',hashlib.sha256(inputfile.read_bytes()).hexdigest(),'json bytes',out.stat().st_size)
