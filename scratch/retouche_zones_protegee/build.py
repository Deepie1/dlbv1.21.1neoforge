#!/usr/bin/env python3
"""50 books: existing six KSamplers plus deterministic, mask-bound colour protections.
Built from the previously delivered graph; no access to or assumption about Cloud pixels.
"""
from pathlib import Path
import collections,copy,json,re,subprocess,uuid,math
branch='origin/arena/19ce4d66-dlbv1-21-1neoforge'
source='deliverables/retouche_50_premiers/workflow_50_premiers_livres_6_passes.json'
w=json.loads(subprocess.check_output(['git','show',f'{branch}:{source}']))
ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};nid=w['last_node_id'];lid=w['last_link_id'];order=max(n.get('order',0) for n in w['nodes'])
profiles=json.loads(subprocess.check_output(['git','show',f'{branch}:deliverables/retouche_6_zones_individualisee/profils_effets_100.json']))[:50]
# Choose one existing theme colour for the shared cover field, not one colour
# for every enchantment; specific reasonable choices remain editable in nodes.
baseidx=[3,2,1,1,1,0,0,1,1,2,1,1,2,3,2,2,1,1,1,1,1,1,1,1,0,0,0,1,0,0,0,1,1,1,0,1,1,1,1,0,1,1,1,0,1,1,1,0,0,1]
assert len(baseidx)==len(profiles)==50

def add(typ,title,pos,inputs,output,widgets=None,named=None,size=(280,125)):
 global nid,order
 nid+=1;order+=1
 n={'id':nid,'type':typ,'pos':list(pos),'size':list(size),'flags':{},'order':order,'mode':0,
    'properties':{'Node name for S&R':typ},'inputs':[{'name':name,'type':ty,'link':None} for name,ty in inputs],
    'outputs':[{'name':name,'type':ty,'links':[]} for name,ty in output], 'title':title}
 if widgets is not None:n['widgets_values']=widgets;n['widgets_values_named']=named
 ns[nid]=n;w['nodes'].append(n);return nid

def link(s,slot,d,name):
 global lid
 inp=next((j for j,x in enumerate(ns[d]['inputs']) if x['name']==name),None);assert inp is not None,(d,name)
 assert ns[d]['inputs'][inp].get('link') is None,(d,name)
 lid+=1;typ=ns[s]['outputs'][slot]['type'];target=ns[d]['inputs'][inp]['type'];assert typ==target or typ=='*' or target=='*',(s,d,typ,target)
 l=[lid,s,slot,d,inp,typ];links[lid]=l;w['links'].append(l);ns[d]['inputs'][inp]['link']=lid
 if ns[s]['outputs'][slot].get('links') is None:ns[s]['outputs'][slot]['links']=[]
 ns[s]['outputs'][slot]['links'].append(lid)

def unlink(d,name):
 idx=next(i for i,x in enumerate(ns[d]['inputs']) if x['name']==name);old=ns[d]['inputs'][idx]['link'];assert old is not None
 l=links.pop(old);w['links'].remove(l);ns[l[1]]['outputs'][l[2]]['links'].remove(old);ns[d]['inputs'][idx]['link']=None;return l[1],l[2]

def replace(d,name,s,slot=0):unlink(d,name);link(s,slot,d,name)
def masktitle(typ,name,pos,ins,widgets,named):return add(typ,name,pos,ins,[('MASK','MASK')],widgets,named)
def threshold(source,val,name,pos):
 x=masktitle('ThresholdMask',name,pos,[('mask','MASK')],[val],{'value':val});link(source,0,x,'mask');return x
def invert(source,name,pos):
 x=add('InvertMask',name,pos,[('mask','MASK')],[('MASK','MASK')]);link(source,0,x,'mask');return x
def combine(a,b,op,name,pos):
 x=masktitle('MaskComposite',name,pos,[('destination','MASK'),('source','MASK')],[0,0,op],{'x':0,'y':0,'operation':op});link(a,0,x,'destination');link(b,0,x,'source');return x
def grow(a,amount,name,pos):
 x=masktitle('GrowMask',name,pos,[('mask','MASK')],[amount,True],{'expand':amount,'tapered_corners':True});link(a,0,x,'mask');return x
def chan(img,c,name,pos):
 x=masktitle('ImageToMask',name,pos,[('image','IMAGE')],[c],{'channel':c});link(img,0,x,'image');return x
def empty(rgb,name,pos):
 return add('EmptyImage',name,pos,[],[('IMAGE','IMAGE')],[960,160,1,rgb],{'width':960,'height':160,'batch_size':1,'color':rgb})
def comp(dest,src,mask,name,pos):
 x=add('ImageCompositeMasked',name,pos,[('destination','IMAGE'),('source','IMAGE'),('mask','MASK')],[('IMAGE','IMAGE')],[0,0,False],{'x':0,'y':0,'resize_source':False});link(dest,0,x,'destination');link(src,0,x,'source');link(mask,0,x,'mask');return x
def difference(a,b,name,pos):
 x=add('ImageBlend',name,pos,[('image1','IMAGE'),('image2','IMAGE')],[('IMAGE','IMAGE')],[1.0,'difference'],{'blend_factor':1.0,'blend_mode':'difference'});link(a,0,x,'image1');link(b,0,x,'image2');return x
def delta_mask(image,name,pos):
 # Signed positive RGB difference; sum of RGB changes > .35. Morphological
 # opening discards tiny isolated clusters but cannot certify visual meaning.
 chans=[chan(image,c,f'{name} — canal {c}',pos) for c in ['red','green','blue']]
 u=combine(chans[0],chans[1],'add',f'{name} — R+V',pos);u=combine(u,chans[2],'add',f'{name} — +B',pos)
 u=threshold(u,.35,f'{name} — changement marqué',pos);u=grow(u,-2,f'{name} — enlever points fins',pos);return grow(u,2,f'{name} — conserver formes',pos)
def src(id,name):
 v=next(x for x in ns[id]['inputs'] if x['name']==name);return links[v['link']][1]
def fmt(c):return '#%06X'%c
def lum(c):return (0.2126*((c>>16)&255)+.7152*((c>>8)&255)+.0722*(c&255))/255

def choose(p,i):
 pal=list(dict.fromkeys(int(v[1:],16) for v in re.findall(r'#[0-9A-Fa-f]{6}',p)))
 assert len(pal)>=3 and baseidx[i-1]<len(pal),(i,pal)
 base=pal[baseidx[i-1]]
 pool=[c for c in pal if c!=base and lum(c)<.74]
 if len(pool)<2:pool=[c for c in pal if c!=base]
 dark=min(pool,key=lum)
 other=[c for c in pool if c!=dark]
 def score(c):
  r,g,b=(c>>16)&255,(c>>8)&255,c&255
  br,bg,bb=(base>>16)&255,(base>>8)&255,base&255
  return (abs(lum(c)-lum(base))*1.6+(max(r,g,b)-min(r,g,b))/255*.2+math.sqrt((r-br)**2+(g-bg)**2+(b-bb)**2)/441*.5)
 accent=max(other,key=score)
 # Theme-specific corrections: keep steel/cyan for cutting, crimson for blood,
 # green and purple for poison, rather than choosing generic leather accents.
 overrides={1:(2,5),2:(1,4),3:(3,4),4:(4,5),9:(0,3),17:(0,3),22:(0,3),29:(1,2),30:(1,2),31:(1,3)}
 if i in overrides:
  d,a=overrides[i];dark,accent=pal[d],pal[a]
 assert len({base,dark,accent})==3,(i,base,dark,accent)
 # One solid ribbon colour from the enchantment palette, consistently for all
 # five candidates and distinct from the cover field.
 band=min((c for c in pal if c!=base),key=lum)
 gold=0xC6A365
 max_theme=max(lum(x) for x in [base,dark,accent,band,gold]);target=max(.82,max_theme+.12)
 # Extremely pale themed books may have no visible strictly lighter hue on a
 # white backdrop; those simply get no aura. Never reuse a book colour.
 aura=None
 if target<=.92:
  t=max(0.,min(1.,(target-lum(base))/(1-lum(base)))) if lum(base)<1 else 1
  def mix(c):return max(0,min(255,round(c+(255-c)*t)))
  aura=(mix((base>>16)&255)<<16)|(mix((base>>8)&255)<<8)|mix(base&255)
  if lum(aura)<max_theme+.10 or aura in (base,dark,accent,band,gold,0xFFFFFF):aura=None
 return base,dark,accent,band,gold,aura

# Shared binary masks: their scope is only the pixels covered by the supplied PNGs.
# They do not make the coarse prototype a ground-truth segmentation.
pos=(-3000,-2200)
raw={k:threshold(k,.5,f'BINAIRE — masque {name}',pos) for k,name in [(977,'couverture'),(980,'ruban haut'),(983,'boucle'),(986,'ruban bas'),(989,'pages avant'),(992,'pages droite')]}
pages=combine(raw[989],raw[992],'add','PROTECTION — union des deux pages',pos)
protect=pages
for k in [980,983,986]:protect=combine(protect,raw[k],'add','PROTECTION — zones non couverture',pos)
safecover=combine(raw[977],protect,'subtract','COUVERTURE — sans pages rubans boucle',pos)
upper=combine(raw[980],pages,'subtract','RUBAN HAUT — sans pages',pos);upper=combine(upper,raw[983],'subtract','RUBAN HAUT — sans boucle',pos)
lower=combine(raw[986],pages,'subtract','RUBAN BAS — sans pages',pos);lower=combine(lower,raw[983],'subtract','RUBAN BAS — sans boucle',pos)
buckle=combine(raw[983],pages,'subtract','BOUCLE — sans pages',pos)
# Exterior composition requires reference to be near-white in all channels.
white=None
for c in ['red','green','blue']:
 z=threshold(chan(54,c,'Fond source — canal '+c,pos),.98,'Fond source proche blanc — '+c,pos)
 white=z if white is None else combine(white,z,'multiply','Fond source blanc — trois canaux',pos)
# Master switch defaults OFF: unjudged generated effects were explicitly rejected.
enable=masktitle('SolidMask','AURAS — 0 désactivées (recommandé), 1 autorisées',pos,[],[0.0,960,160],{'value':0.0,'width':960,'height':160})
ns[enable]['color']='#533';ns[enable]['bgcolor']='#744'
goldimg=empty(0xC6A365,'BOUCLE — OR COMMUN #C6A365',pos)
# Update the one shared positive without changing the individual prompt nodes.
common=('Edit the reference row of exactly five closed Minecraft books, in the original positions and oblique 2D pixel-art view. Preserve the book outline, closed paper pages, connected ribbon and clasp. Treat the five <obj_1> to <obj_5> positions according to their own enchantment descriptions; one-level alternatives are not new game levels. Render intentional enchantment-specific details directly on the cover in large opaque stepped pixel clusters, not pasted icons, tiny isolated noise, blur, smooth gradients or detached unrelated objects. Preserve clean white gaps and the reference scale. Use the same primary cover colour across all five candidates, plus only two detail colours specified at the end of this prompt. The two ribbon segments use one matching uniform colour, the clasp stays gold and the pages remain identical to the reference. Any permitted aura is light, sparse, theme-specific and never obscures the book. Do not draw text, numbers, frames or separator bars.')
ns[63]['widgets_values'][0]=common;ns[63]['widgets_values_named']['value']=common
# Experimental reduction in edit strength, not a guarantee of image quality.
for node in w['nodes']:
 if node['type']=='KSampler':
  assert node['widgets_values'][2:6]==[50,1.5,'euler','simple']
  node['widgets_values'][6]=0.55
  if 'widgets_values_named' in node:node['widgets_values_named']['denoise']=0.55
manifest=[]
for item in profiles:
 i=item['index'];assert 1<=i<=50
 pid={1:64,2:66}.get(i,91+(i-3)*9);p=ns[pid]['widgets_values'][0];base,dark,accent,band,gold,aura=choose(p,i)
 sam={1:7,2:74}.get(i,96+(i-3)*9);out={1:9,2:76}.get(i,99+(i-3)*9);oldfinal=src(out,'images')
 # Identify the original first cover composite by walking the five later
 # compositions back from the original final image.
 first=oldfinal
 for _ in range(5):assert ns[first]['type']=='ImageCompositeMasked';first=src(first,'destination')
 assert ns[first]['type']=='ImageCompositeMasked';oldmask=src(first,'mask')
 x,y=ns[out]['pos'];at=(x+400,y+500)
 stage=next(v for v in ns.values() if v.get('title')==f'Retouche {i:03d} — consigne zone 01')
 current=stage['widgets_values'][1]
 # End of the actual prompt, after all five object descriptions. Preserves the
 # prior enchantment-specific motion and geometry but overrides colour rules.
 final=('FINAL MATERIAL AND COLOUR PRIORITY FOR ALL FIVE BOOKS: the broad cover field is '+fmt(base)+' in every position; cover details use only '+fmt(dark)+' and '+fmt(accent)+'. '
        'Never change the paper pages. Both ribbon segments are one uniform '+fmt(band)+', and the small clasp is solid gold '+fmt(gold)+'. '
        'Details must be purposeful, attached large stepped pixel shapes matching each object description, not generic noise. '
        'The downstream exact-palette compositor makes the final colour choices; keep the background white and respect the original fixed book outline. '
        'Any exterior effect must be meaningful, restrained and limited to its permitted book position; never place random scattered pixels.')
 stage['widgets_values'][1]=current+'\n\n'+final;stage['widgets_values_named']['string_b']=stage['widgets_values'][1]
 for z in range(2,7):
  itemnode=next(v for v in ns.values() if v.get('title')==f'Retouche {i:03d} — consigne zone {z:02d}')
  suffix=('FINAL MATERIAL PRIORITY: keep both ribbon segments flat uniform '+fmt(band)+', the clasp flat gold '+fmt(gold)+', and restore the source page colours unchanged. '
          'Keep the cover base '+fmt(base)+' and only '+fmt(dark)+' and '+fmt(accent)+' as cover accents. No smooth gradients, detached icons or random isolated pixels.')
  itemnode['widgets_values'][1]+='\n\n'+suffix;itemnode['widgets_values_named']['string_b']=itemnode['widgets_values'][1]
 baseimg=empty(base,f'{i:03d} — COUVERTURE PRINCIPALE {fmt(base)}',at);darkimg=empty(dark,f'{i:03d} — DÉTAIL 1 {fmt(dark)}',at);accentimg=empty(accent,f'{i:03d} — DÉTAIL 2 {fmt(accent)}',at);bandimg=empty(band,f'{i:03d} — BANDEAU UNI {fmt(band)}',at)
 book=comp(54,baseimg,safecover,f'{i:03d} — fond couverture uniforme',at)
 for label,aa,bb,col in [('DÉTAIL SOMBRE',54,oldfinal,darkimg),('DÉTAIL CLAIR',oldfinal,54,accentimg)]:
  d=difference(aa,bb,f'{i:03d} — {label} — différence IA/référence',at);m=delta_mask(d,f'{i:03d} — {label}',at);m=combine(m,safecover,'multiply',f'{i:03d} — {label} limité couverture',at);book=comp(book,col,m,f'{i:03d} — {label} palette fixe',at)
 book=comp(book,bandimg,upper,f'{i:03d} — bandeau haut uni',at);book=comp(book,bandimg,lower,f'{i:03d} — bandeau bas même couleur',at)
 book=comp(book,goldimg,buckle,f'{i:03d} — boucle dorée unie',at)
 book=comp(book,54,pages,f'{i:03d} — pages originales restaurées',at)
 aura_info=None
 if item['outside_gate']!='aucun' and aura is not None:
  gate=threshold(oldmask,.5,f'{i:03d} — zone initiale + effets binaires',at);gate=combine(gate,raw[977],'subtract',f'{i:03d} — effets sans couverture',at)
  gate=combine(gate,protect,'subtract',f'{i:03d} — effets sans autres matières',at);gate=combine(gate,white,'multiply',f'{i:03d} — effets sur fond blanc original',at)
  # Read a non-white AI mark; opening removes tiny speckles but does not claim
  # any understanding of motif or prevent larger meaningless shapes.
  m=invert(threshold(chan(oldfinal,'red',f'{i:03d} — image effet canal rouge',at),.90,f'{i:03d} — effet non blanc',at),f'{i:03d} — inverser effet',at)
  m=combine(m,gate,'multiply',f'{i:03d} — effet dans zone permise',at);m=grow(m,-2,f'{i:03d} — filtrer poussière fine',at);m=grow(m,2,f'{i:03d} — regrouper',at);m=combine(m,gate,'multiply',f'{i:03d} — effet reborné',at);m=combine(m,enable,'multiply',f'{i:03d} — commande générale aura',at)
  # Detect the chosen aura RGB anywhere in the actual protected book/reference.
  # Reduce the colour-key mask to a 1x1 mean then binary; if any match, invert
  # to zero and reject aura. ImageScale is INTERNAL to the 1x1 test only.
  key=masktitle('ImageColorToMask',f'{i:03d} — collision couleur aura {fmt(aura)}',at,[('image','IMAGE')],[aura],{'color':aura});link(book,0,key,'image')
  def mtim(a,name):
   x=add('MaskToImage',name,at,[('mask','MASK')],[('IMAGE','IMAGE')]);link(a,0,x,'mask');return x
  def scale(a,method,width,height,name):
   x=add('ImageScale',name,at,[('image','IMAGE')],[('IMAGE','IMAGE')],[method,width,height,'disabled'],{'upscale_method':method,'width':width,'height':height,'crop':'disabled'});link(a,0,x,'image');return x
  x=mtim(key,f'{i:03d} — collision image');x=scale(x,'area',1,1,f'{i:03d} — collision moyenne 1×1 interne');x=chan(x,'red',f'{i:03d} — collision scalaire',at);x=threshold(x,0.,f'{i:03d} — collision présente',at);x=invert(x,f'{i:03d} — aura permise si pas de collision',at);x=mtim(x,f'{i:03d} — autorisation image');x=scale(x,'nearest-exact',960,160,f'{i:03d} — autorisation au format du masque');x=chan(x,'red',f'{i:03d} — autorisation masque',at);m=combine(m,x,'multiply',f'{i:03d} — aura sans collision',at)
  auraimg=empty(aura,f'{i:03d} — AURA PLUS CLAIRE {fmt(aura)}',at);book=comp(book,auraimg,m,f'{i:03d} — aura facultative bornée',at);aura_info={'color':fmt(aura),'collision_node':key,'allowed_gate':item['outside_gate']}
 replace(out,'images',book)
 manifest.append({'index':i,'enchantment':item['enchantment'],'palette_originale':[x.upper() for x in re.findall(r'#[0-9A-Fa-f]{6}',p)],'couverture_principale':fmt(base),'detail_1':fmt(dark),'detail_2':fmt(accent),'bandeau':fmt(band),'boucle':fmt(gold),'aura':aura_info,'save_node':out,'final_node':book,'source_ai':oldfinal,'first_composite':first,'model_sampler':sam})
# Notes: explain precisely which protections are deterministic and limits.
ns[973]['title']='À LIRE — 50 LIVRES, PALETTES ET PAGES PROTÉGÉES'
note=('50 SORTIES — 6 KSampler PAR PLANCHE — COÛT POTENTIELLEMENT TRÈS ÉLEVÉ\n\n'
'La couverture reçoit une couleur de fond par enchantement et deux couleurs de détail au maximum, imposées par composition sur le masque binaire de couverture. '
'Les motifs sont extraits par différences de couleurs du rendu IA : ils ne sont pas sémantiquement garantis et peuvent disparaître ou être peu lisibles.\n\n'
'Les deux bandes sont repeintes dans une seule couleur identique ; la boucle est unie or. Les pages sont recopiées de la référence 54 sur les masques binaires de pages après les six passes. '
'Ces protections sont exactes POUR LES PIXELS DES MASQUES CHARGÉS : les masques grossiers ne garantissent pas que toutes les pages ou contours réels sont inclus. Vérifier leurs aperçus et la référence.\n\n'
'Les auras sont désactivées par défaut (nœud AURAS, valeur 0). Si réglé à 1, elles restent facultatives, limitées aux zones et positions autorisées, repeintes dans une couleur plus claire et annulées en cas de collision avec une couleur présente dans l’image protégée. '
'Un filtre retire les très petits points, mais ne juge pas si la forme a un sens. Les poussières extérieures de Miasme sont donc absentes tant que les effets sont désactivés.\n\n'
'Aucun résultat ni import Cloud testé ; aucun juge ou boucle de correction. Les 50 étapes sont conservées ; le denoise est abaissé expérimentalement de 1 à 0,55 sur les six passes. Vérifie la file avant toute relance.')
ns[973]['widgets_values']=[note];ns[973]['widgets_values_named']={'text':note}
ns[5128]['title']='LISEZ-MOI — IMAGES DES MASQUES À VÉRIFIER'
w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':binary-fixed-palette-pages-v1'))
# Keep all six-sampler chains plus new deterministic nodes. Delete nothing from
# the previous graph, retaining selected mask assets, links and notes.
w['last_node_id']=nid;w['last_link_id']=lid
root=Path('deliverables/50_livres_couleurs_protegees');root.mkdir(parents=True,exist_ok=True)
out=root/'workflow_50_livres_couleurs_protegees.json';out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
(root/'palettes_50.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Built',out,'bytes',out.stat().st_size,'nodes',len(w['nodes']),'links',len(w['links']),'aura possible',sum(m['aura'] is not None for m in manifest),'master',enable)
print('Sample',manifest[5])
