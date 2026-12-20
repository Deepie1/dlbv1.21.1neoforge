#!/usr/bin/env python3
"""Add per-enchantment restrained, level-gated effects to six-pass prototype.
No generation is performed. See the packaged documentation for limitations.
"""
from pathlib import Path
import collections,copy,hashlib,json,re,shutil,subprocess,uuid
oldroot=Path('deliverables/retouche_6_zones');outroot=Path('deliverables/retouche_6_zones_effets_progressifs');mdir=outroot/'masques';mdir.mkdir(parents=True,exist_ok=True)
for f in sorted((oldroot/'masques').glob('0[1-6]_*.png')):shutil.copyfile(f,mdir/f.name)
shutil.copyfile(oldroot/'masques/07_effets_desactives.png',mdir/'effets_desactives.png')
W,H=960,160; boxes=[0,198,397,595,793];ref=Path('/tmp/arena-coding-uploads/enchanted_book5-5.jpg');sep=Path('/tmp/arena-coding-uploads/masque_zones_modifiables_livres-3.png')
def raw(path,fmt):return subprocess.check_output(['convert',str(path),'-depth','8',fmt+':-'])
rgb=raw(ref,'rgb');alpha=subprocess.check_output(['convert',str(sep),'-alpha','extract','-depth','8','gray:-']);outside=raw(oldroot/'masques/07_effets_fond_proche.png','gray')
maskfiles=sorted(mdir.glob('0[1-6]_*.png')); planes=[raw(f,'gray') for f in maskfiles]; cover=planes[0];other=[any(p[i] for p in planes[1:]) for i in range(W*H)];anchor=bytearray(W*H)
# A thin edge-of-cover anchor allows a dripping effect to meet the book border.
# It never uses other labeled regions, separator pixels, or blank background.
# This intentionally permits modification of a small portion of the contour.
for off in boxes:
 width=min(160,W-off); dist=[999]*(width*H);q=collections.deque()
 for y in range(H):
  for x in range(width):
   k=y*W+off+x
   if cover[k]:dist[y*width+x]=0;q.append((x,y))
 while q:
  x,y=q.popleft();d=dist[y*width+x]
  if d>=8:continue
  for xx,yy in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if 0<=xx<width and 0<=yy<H and dist[yy*width+xx]>d+1:dist[yy*width+xx]=d+1;q.append((xx,yy))
 for y in range(H):
  for x in range(width):
   k=y*W+off+x
   if alpha[k] or cover[k] or other[k] or dist[y*width+x]>8:continue
   r,g,b=rgb[3*k:3*k+3]
   if min(r,g,b)<240:
    # Only near actual exterior white, not dark inner construction.
    close=False
    for yy in range(max(0,y-2),min(H,y+3)):
     for xx in range(max(0,x-2),min(width,x+3)):
      r2,g2,b2=rgb[3*(yy*W+off+xx):3*(yy*W+off+xx)+3]
      if min(r2,g2,b2)>=250:close=True;break
     if close:break
    if close:anchor[k]=255
assert any(anchor) and not any(a and b for a,b in zip(anchor,alpha)) and not any(a and b for a,b in zip(anchor,cover)) and not any(a and b for a,b in zip(anchor,other))
full=bytes(255 if outside[k] or anchor[k] else 0 for k in range(W*H))
gates={'dernier':[5],'positions_3_4_5':[3,4,5],'positions_2_3_4_5':[2,3,4,5]}
for gate,allowed in gates.items():
 b=bytearray(W*H)
 for book in allowed:
  start=boxes[book-1]
  for y in range(H):
   for x in range(start,min(start+160,W)):
    k=y*W+x;b[k]=full[k]
 assert any(b) and not any(a and b for a,b in zip(b,alpha))
 fname={'dernier':'07_effets_final.png','positions_3_4_5':'08_effets_positions_3_4_5.png','positions_2_3_4_5':'09_effets_positions_2_3_4_5.png'}[gate]
 subprocess.run(['convert','-size','960x160','-depth','8','gray:-','-define','png:color-type=0',str(mdir/fname)],input=bytes(b),check=True)
# Preview: magenta = narrow anchoring strip, orange = nearby allowed white.
preview=bytearray(rgb)
for k,(o,a) in enumerate(zip(outside,anchor)):
 if o or a:
  c=(255,95,20) if o else (230,30,190)
  for t in range(3):preview[k*3+t]=(preview[k*3+t]*40+c[t]*60)//100
subprocess.run(['convert','-size','960x160','-depth','8','rgb:-',str(outroot/'apercu_limites_effets.png')],input=bytes(preview),check=True)
# 100 declared maxima, not proof of normal acquisition. Original texts untouched.
audit=Path('deliverables/audit_workflow_100_prompts.md').read_text(); rows=re.findall(r'^\|\s*(\d{3})\s*\|\s*`([^`]+)`\s*\|\s*(\d+)\s*\|',audit,re.M);assert len(rows)==100
meta={int(i):(name,int(maximum)) for i,name,maximum in rows}
# Outside effects are deliberately opt-in, to avoid giving all books generic auras.
# They must remain metaphors faithful to each existing prompt, not new game mechanics.
external={1,2,6,7,8,9,10,12,13,15,16,27,28,29,30,31,32,36,38,39,40,53,54,57,63,74,75,76,79,84,85}
strong_aura={1,7,8,10,13,15,16,38,84} # artistic selection, not a combat-power ranking
special={
1:'A directional silvery cutting glint follows a cover facet; in the strongest allowed book only, short sparse rays may radiate without becoming a sword.',
2:'A viscous dark-crimson channel curls inward; at stronger permitted stages, one or two heavy short droplets can cling below the cover while the central siphon stays readable.',
6:'Dirty swamp-green and muted violet cover folds develop raised olive warts and an attached, sagging miasma veil; at the maximal candidate a compact asymmetrical burst ejects a few coarse green-violet dust clumps, not a radial Plague Nova. The book, ribbon and pages remain visible.',
7:'A sparse, incomplete outward plague front uses irregular sickly olive spore clusters, distinct from the clinging miasma veil; keep the center and book clear.',
8:'A tiny dark eclipsed center is integrated in the cover; only the strongest permitted state can have an incomplete pale-gold and violet corona, not a generic star.',
9:'An inward black-violet tear pulls one or two adjacent blocky fragments toward a recessed cover seam; do not turn it into an outward fire burst.',
10:'An integrated violet framed passage has a sparse inward/outward directional trace; only its strongest permitted state may use a restrained horizon glow.',
12:'Use tan stepped grains trailing horizontally downwind; no white-gray fog or circular blast.',
13:'A compact hollow teal cyclone has stepped intake and a few upward wind facets; only its strongest permitted candidate may extend slightly upward.',
15:'Bright amber sap emerges among living green roots: a slow viscous attached bead and, only at the strongest allowed candidate, a restrained crown of golden rays.',
16:'Interlocking woody roots and a low foliage canopy suggest a banyan grove; only strongest allowed candidate gets a few pale green facets rising above the cover.',
27:'Show a crimson life-return current flowing inward with at most a heavy short attached drip, not an outward blood explosion.',
28:'Use crimson inward channels plus a short asymmetric speed trail, distinctly faster than the slower Bloodthirst siphon.',
29:'Show a small red outgoing channel feeding a different stronger strike; the exchange stays bounded, no healing aura.',
30:'A gentle rose-red outward transfer remains attached and nonviolent; use a rounded viscous bead rather than an aggressive bloody spray.',
31:'Keep crimson recovery inward and a separate olive-green venom seep outward; their directions and viscosities differ.',
32:'Dry, charcoal-gray and violet withering edges crumble into a few blocky ash fragments; no red blood or flame.',
36:'A descending dark molten edge gives a small orange ember trail and compact point of impact; do not make an uncontrolled ring.',
38:'A wide compressed steel-gray pressure arc, not flame; only the strongest permitted state can produce a short broken outward force halo.',
39:'A single open orange-gold directional flame sweep may shed a few rare chunky ember flecks outside the cover; never fill the background with fire.',
40:'A low broken warm red-orange burning band has heavier cooled trailing blocks suggesting drag; avoid ice, generic yellow sparks or a full halo.',
53:'A desaturated soul-blue exhalation has a short heavy trailing curl, not a fire plume or plague cloud.',
54:'Two flint-like facets meet at one localized orange contact: at high eligible stages only one or two sparse blocky sparks emerge.',
57:'A previously poisoned dark green seam ruptures locally, letting a thick olive toxic bead escape; no red healing current.',
63:'A compact experience-green light gathers inward. At the maximum eligible variant use only a few short stepped highlights, not an enormous sun-shaped halo.',
74:'A localized red-orange ignition with a sagging dark weakened surface can release a few rare sparks, not a surrounding ring of fire.',
75:'A cyan soul-fire arc sheds a few cold angular tongues moving in the same direction; no orange flame and no implied wither mechanic.',
76:'A localized charged fire contact can have a sparse lateral fan of orange embers rather than a whole burning backdrop.',
79:'An integrated crimson circular slash has a restrained short swept trace; do not imply bleeding or add blood droplets.',
84:'A singular steel-blue reinforced cut can emit a few sharply directional pale rays at the strongest permitted state; keep the book dominant.',
85:'A fang-like puncture forms a compact venom-green pocket and, only on allowed high-level alternatives, one small thick green bead; do not conflate it with Poison Scar.'
}
w=json.loads((oldroot/'workflow_100_livres_6_passes_lora32.json').read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':progressive-effects-v2'));nodes={x['id']:x for x in w['nodes']};links={x[0]:x for x in w['links']}; nid=max(nodes);lid=max(links)
def add(n):
 global nid
 nid+=1;n['id']=nid;n['order']=0;nodes[nid]=n;w['nodes'].append(n);return nid
def clone(src,title,pos):
 n=copy.deepcopy(nodes[src]);n['title']=title;n['pos']=pos;n['flags']={};n['mode']=0
 for v in n.get('inputs',[]):v['link']=None
 for v in n.get('outputs',[]):v['links']=[]
 return add(n)
def connect(s,slot,d,name):
 global lid
 di=next(i for i,v in enumerate(nodes[d]['inputs']) if v['name']==name);assert nodes[d]['inputs'][di].get('link') is None
 lid+=1;typ=nodes[s]['outputs'][slot]['type'];target=nodes[d]['inputs'][di]['type'];typ=target if typ=='*' and target!='*' else typ
 links[lid]=[lid,s,slot,d,di,typ];nodes[d]['inputs'][di]['link']=lid
 if nodes[s]['outputs'][slot].get('links') is None:nodes[s]['outputs'][slot]['links']=[]
 nodes[s]['outputs'][slot]['links'].append(lid)
def unlink(d,name):
 di=next(i for i,v in enumerate(nodes[d]['inputs']) if v['name']==name);old=nodes[d]['inputs'][di]['link'];assert old is not None
 l=links.pop(old);nodes[l[1]]['outputs'][l[2]]['links'].remove(old);nodes[d]['inputs'][di]['link']=None
 return l[1],l[2]
def replace(d,name,s,slot=0):unlink(d,name);connect(s,slot,d,name)
def mask_node(op,title,pos):
 n={'type':'MaskComposite','pos':pos,'size':[260,110],'flags':{},'order':0,'mode':0,'properties':{'Node name for S&R':'MaskComposite'},'inputs':[{'name':'destination','type':'MASK','link':None},{'name':'source','type':'MASK','link':None}],'outputs':[{'name':'MASK','type':'MASK','links':[]}],'title':title,'widgets_values':[0,0,op],'widgets_values_named':{'x':0,'y':0,'operation':op}}
 return add(n)
# Existing 993/994/995 represent effects in last candidate only.
nodes[993]['title']='MASQUE 07 — IMPORTER 07_effets_final.png';nodes[993]['widgets_values']=['07_effets_final.png','image'];nodes[993]['widgets_values_named']={'image':'07_effets_final.png','upload':'image'}
fx={'dernier':995}; ids={'dernier':993}
for i,(kind,fname) in enumerate([('positions_3_4_5','08_effets_positions_3_4_5.png'),('positions_2_3_4_5','09_effets_positions_2_3_4_5.png')]):
 loader=clone(993,f'MASQUE {8+i:02d} — IMPORTER {fname}',[-1800,1000+i*240]);nodes[loader]['widgets_values']=[fname,'image'];nodes[loader]['widgets_values_named']={'image':fname,'upload':'image'}
 conv=clone(994,f'Canal rouge — {fname}',[-1500,1000+i*240]);connect(loader,0,conv,'image')
 guarded=mask_node('multiply',f'Protection originale × {fname}',[-1200,1000+i*240]);connect(conv,0,guarded,'destination');connect(78,1,guarded,'source');fx[kind]=guarded;ids[kind]=loader
# Exact cover mask: off, last only (existing 996), and two progressive ranges.
coverm={'aucun':977,'dernier':996}
for j,kind in enumerate(['positions_3_4_5','positions_2_3_4_5']):
 k=mask_node('add',f'Couverture + effets {kind}',[-850,1000+j*240]);connect(977,0,k,'destination');connect(fx[kind],0,k,'source');coverm[kind]=k
# Produce shared padded-noise and original-reference latent per exact mask.
noise={'dernier':998}; latents={'dernier':85}
for j,kind in enumerate(['aucun','positions_3_4_5','positions_2_3_4_5']):
 grow=clone(997,f'Contexte latent couverture — {kind}',[-600,1000+j*220]);connect(coverm[kind],0,grow,'mask')
 clip=mask_node('multiply',f'Contexte couverture × séparateurs — {kind}',[-300,1000+j*220]);connect(grow,0,clip,'destination');connect(78,1,clip,'source');noise[kind]=clip
 lt=clone(85,f'Latent référence couverture — {kind}',[0,1000+j*220]);connect(83,0,lt,'samples');connect(clip,0,lt,'mask');latents[kind]=lt
# Make all 100 profiles distinct using each enchantment's own existing motion
# passage or (when absent) its visual core. Specific user examples are curated.
def getintent(i):
 if i in special:return special[i]
 p={1:64,2:66}.get(i,91+(i-3)*9);txt=nodes[p]['widgets_values'][0]
 for pattern in [r'(?:DIRECTION, MOVEMENT AND COMPOSITION|MOTION AND PHYSICAL COMPOSITION|DIRECTION AND MOVEMENT|MOTION AND TRANSFORMATION)\s*\n+([^\n]+)',r'CORE (?:ENCHANTMENT SCENE|VISUAL STORY|VISION)\s*\n+([^\n]+)']:
  m=re.search(pattern,txt,re.I)
  if m:
   text=re.split(r'(?<=[.!?])\s+',m.group(1).strip());return ' '.join(text[:2])[:490]
 raise AssertionError(('missing visual identity',i))
def gate_for(i):
 maximum=meta[i][1]
 if i not in external or maximum<3:return 'aucun'
 # Five candidates for early max-III entries are alternatives, only #5 is
 # unambiguously the fully developed level-III selection in their text.
 if maximum==3 and i<=52:return 'dernier'
 # These explicit level headings sample I/III/V/VII/X.
 if i in {71,72,73,84}:return 'positions_2_3_4_5'
 # Some X-level prompt sets only say five abstract proposals; be conservative.
 if maximum>=10 and 33<=i<=52:return 'dernier'
 return 'positions_3_4_5'
# Two original list-based first-pass composites shared a single mask, so split
# those output composites; the text encoding list is retained unchanged.
for i,decode,oldlist in [(1,8,89),(2,75,90)]:
 g=gate_for(i);co=clone(98,f'{i:03d} — couverture et effets autorisés uniquement',[14000+i*330,27500]);connect(54,0,co,'destination');connect(decode,0,co,'source');connect(coverm[g],0,co,'mask')
 # Redirect every consumer of the former list extraction to this exact image.
 for oldid in list(nodes[oldlist]['outputs'][0].get('links') or []):
  l=links[oldid];dest=nodes[l[3]];name=dest['inputs'][l[4]]['name'];replace(l[3],name,co)
profiles=[]
for i in range(1,101):
 g=gate_for(i);name,maximum=meta[i];sam={1:7,2:74}.get(i,96+(i-3)*9);replace(sam,'latent_image',latents[g])
 if i>=3:
  comp=98+(i-3)*9;replace(comp,'mask',coverm[g])
 st=next(x for x in w['nodes'] if x.get('title')==f'Retouche {i:03d} — consigne zone 01')
 if g=='aucun':
  ext='No visible mark may extend outside this book silhouette. Keep this enchantment distinctive through its own cover design; no aura, exterior droplets, rays or particles.'
 else:
  slots={'dernier':'only the fifth position (the maximal or unambiguously level-III-or-higher proposal)', 'positions_3_4_5':'only positions three, four and five (level III or higher)', 'positions_2_3_4_5':'only positions two through five (level III, V, VII and X respectively)'}[g]
  ext=f'Outside marks are physically available in {slots}. Their presence is optional and rare; never use them on earlier levels. Start with at most one small, attached mark, and only later allowed states may add a few more. Keep all marks inside the editable area of their own cell and leave protected gaps white.'
  ext+=(' Only this strong identity may have a small, sparse, highly specific aura in its latest eligible state; never conceal the book or fill its background.' if i in strong_aura else ' No surrounding halo or starburst: keep any protrusion local and sparse.')
 intent=getintent(i)
 restriction=('This is an in-game single-level enchantment; all five are alternate designs of that same level, not levels II–V.' if maximum==1 else f'The declared maximum is {maximum}; visual alternatives do not invent extra game levels.')
 txt=('PASS 1 OF 6 — EDIT UPPER COVER, APPROVED BORDER ANCHORS AND ANY ALLOWED NEARBY EFFECTS. '
      'The book itself must remain immediately recognizable: show coherent cover, page block and connected binding. '
      'Use the exact colors and five visual concepts specified by this enchantment, not generic shared auras. '
      'If earlier wording conflicts about which levels may extend outward or about the maximum-stage effect, follow this final stage-specific instruction; do not change game mechanics. '
      'Build flat opaque clusters with consistent stepped pixel scale. No glow gradients, thin strokes, smooth 3D, or scattered micro-noise. '
      +restriction+' '+ext+'\n\nENCHANTMENT-SPECIFIC VISUAL MOTION: '+intent+
      '\n\nThis is one still sprite row, not an animation. Respect the original five boxes and untouched separator bands. The exact mask determines which changed pixels are retained.')
 st['widgets_values'][1]=txt;st['widgets_values_named']['string_b']=txt
 profiles.append({'index':i,'enchantment':name,'declared_maximum':maximum,'outside_gate':g,'strong_aura_art_direction':i in strong_aura and g!='aucun','motion':intent})
assert len({p['motion'] for p in profiles})==100
assert all(p['outside_gate']=='aucun' for p in profiles if p['declared_maximum']<3)
assert sum(p['outside_gate']!='aucun' for p in profiles)<40
nodes[973]['title']='À LIRE — 6 passes, 9 masques et effets progressifs contrôlés'
note=('6 PASSES PAR PLANCHE — EFFETS EXTÉRIEURS LIMITÉS SELON L’ENCHANTEMENT ET SES PROPOSITIONS\n\n'
'100 sorties actives, 600 KSampler de 50 étapes : coût et durée potentiellement très élevés. Aucun essai Comfy Cloud n’a été exécuté.\n\n'
'Importez les neuf PNG listés dans LISEZ-MOI.md, aux neuf nœuds MASQUE 01 à 09, et vérifiez la référence 54, le masque original 78 et la LoRA 32 en 974. Les effets sont permis dans des zones de bord et de blanc proches uniquement sur les positions autorisées ; une petite partie du contour peut donc changer. Le masque de séparation d’origine est toujours croisé pour protéger les bandes.\n\n'
'Les effets extérieurs sont réservés à certains enchantements et aux propositions correspondant au niveau III ou plus : pour certains maxima III en cinq alternatives, seule la cinquième est autorisée, sans inventer de niveau IV ou V. Les effets et auras ne sont pas garantis : consignes et masques ne constituent pas un contrôle visuel. Les autres enchantements restent dans la couverture.\n\n'
'Les 100 prompts et leurs palettes restent inchangés ; un complément de retouche individualisé est ajouté en passe 1. Pas de découpe ni redimensionnement final.\n\n'
'IMPORTANT : le canevas fait seulement 960 × 160 et l’image de référence occupe presque toute la hauteur ; les débordements hauts ou bas sont donc très limités et peuvent être coupés à la bordure. Les masques ont été tracés sur une référence locale non vérifiée dans le Cloud. Le résultat visuel et l’exécution restent à vérifier.')
nodes[973]['widgets_values']=[note];nodes[973]['widgets_values_named']={'text':note}
w['links']=list(links.values());w['last_node_id']=nid;w['last_link_id']=lid
indeg={i:0 for i in nodes};adj=collections.defaultdict(list)
for x,s,so,d,di,typ in w['links']:
 assert nodes[d]['inputs'][di]['link']==x and x in nodes[s]['outputs'][so]['links']
 indeg[d]+=1;adj[s].append(d)
q=collections.deque(i for i in nodes if indeg[i]==0);ordered=[]
while q:
 i=q.popleft();ordered.append(i)
 for t in adj[i]:
  indeg[t]-=1
  if indeg[t]==0:q.append(t)
assert len(ordered)==len(nodes)
for ix,i in enumerate(ordered):nodes[i]['order']=ix
assert len([n for n in nodes.values() if n['type']=='KSampler' and n['mode']==0])==600
assert len([n for n in nodes.values() if n['type']=='SaveImage' and n['mode']==0])==100
(outroot/'workflow_100_livres_6_passes_effets_progressifs.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
(outroot/'profils_effets_100.json').write_text(json.dumps(profiles,ensure_ascii=False,indent=2)+'\n')
print('Nodes',len(nodes),'links',len(links),'gates',collections.Counter(p['outside_gate'] for p in profiles),'auras',sum(p['strong_aura_art_direction'] for p in profiles),'anchors',sum(bool(x) for x in anchor),'loader ids',ids)
