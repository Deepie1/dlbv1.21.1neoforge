#!/usr/bin/env python3
"""Lot 14 built from published lot 1–5 node templates, without RD inference."""
from pathlib import Path
import collections,colorsys,copy,hashlib,json,random,re,shutil,subprocess,sys,uuid,zipfile
sys.path.insert(0,'scratch/rdflow_lot_14')
from concepts import C, AURA_PALETTES
sys.path.insert(0,'scratch/rdflow_auras_transparentes')
from shader import change_shader
sys.path.insert(0,'scratch/rdflow_contraste_outils')
from shaders import aura_contrast
P=Path('scratch/rdflow_lot_14');P.mkdir(exist_ok=True)
out=Path('deliverables/rdflow_lot_14');out.mkdir(parents=True,exist_ok=True)
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())
items=plan['records'][390:420]
assert len(items)==30 and all(e['lot']==14 for e in items) and set(C)=={e['enchantment'] for e in items}
lang=json.loads(subprocess.check_output(['git','show','0b5fa32c859a1aadc98ab0e40714af191a411ddb:src/main/resources/assets/deep_lucky_block/lang/en_us.json']))
source=json.loads(Path('workflow_unique_enchantements_11_20999.json').read_text())
by_type={}
for n in source['nodes']:by_type.setdefault(n['type'],n)
T={1:by_type['Note'],2:by_type['LoadImage'],3:by_type['LoadImage'],4:by_type['LoadImage'],5:by_type['JoinImageWithAlpha'],6:by_type['RDFlow64Loader'],7:by_type['RDFlow64Generate'],8:by_type['GLSLShader'],9:by_type['SaveImage']}
# Each registered upgrade family shares its actual RD Flow generators.
families=[] # no registered upgrade families intersect this lot
member={name:family for family in families for name in family}
sharp=set();records={};pals={}
def ribbon(base,accent,name):
 b=[int(base[i:i+2],16)/255 for i in (1,3,5)];c=[int(accent[i:i+2],16)/255 for i in (1,3,5)]
 h,s,v=colorsys.rgb_to_hsv(*b);ha,_,_=colorsys.rgb_to_hsv(*c)
 h=(h+(((ha-h+.5)%1)-.5)*.24+(int(hashlib.sha256(name.encode()).hexdigest()[:2],16)/255-.5)*.035)%1
 s=max(.20,min(.55,s*.78+.08));v=max(.68,min(.89,v*.40+.48))
 rgb=colorsys.hsv_to_rgb(h,s,v);options=[rgb,colorsys.hsv_to_rgb(h,s*.65,.94),colorsys.hsv_to_rgb(h,s*.75,.20)]
 if sum((rgb[i]-b[i])**2 for i in range(3))**.5<.38:rgb=max(options,key=lambda v:sum((v[i]-b[i])**2 for i in range(3)))
 return '#'+''.join(f'{round(z*255):02X}' for z in rgb)
for e in items:
 name=e['enchantment'];logo,minor,palette,size,aura=C[name];levels=e['declared_max'];assert 1<=levels<=10
 family=member[name][0] if name in member else name
 # One-level special armor may carry an aura; basics otherwise stay plain.
 aura_levels=list(range(1,levels+1)) if aura else [] # more expressive identity at every level
 record={**e,'levels':levels,'family':family,'palette':palette,'band':ribbon(palette[0],palette[2],name),'motif_tint':palette[2],
         'logo_percent':size,'logo_size':max(26,min(57,(size*64+50)//100)),'aura_levels':aura_levels,'show_minors':bool(minor),
         'buckle_int':int(e['rgb'][1:],16) if e['rgb'] else 16777216,
         'effect_description':lang.get('enchantment.deep_lucky_block.'+name+'.desc',''), 'aura_palette':AURA_PALETTES.get(name)}
 assert record['effect_description'] and 40<=size<=90
 records[name]=record
assert all(C[family[0]][:2]==C[name][:2] for family in families for name in family)
def boxes(e,lv):
 t=lv/e['levels'];w=e['logo_size'];offset=[-1.5,-.5,0,.5,1.5][e['index']%5]
 central=((64.0-w)*.5+offset,max(0,(64-w)*.5-4),w)
 layouts=[[(5,40),(26,49),(51,25)],[(50,15),(30,50),(6,35)],[(6,39),(12,48),(38,48)],[(51,25),(34,49),(8,41)],[(7,42),(38,48),(50,15)]]
 sat=[(x,y,round(9+3*t)) for x,y in layouts[e['index']%5][:2+(t>=.6)]]
 x,y,z=sat[0];sat[0]=(x+(2*((lv-1)%3) if x<32 else -2*((lv-1)%3)),y,z)
 return [central]+(sat if e['show_minors'] else [])
def active(e,lv):return lv in e['aura_levels']
def aura_radius(e,lv):return (8 if len(e['aura_levels'])==1 else 5+round(3*e['aura_levels'].index(lv)/(len(e['aura_levels'])-1))) if active(e,lv) else 0 # 5–8px, still 3px transparent edge
def aura_style(e):return 'vortex'  # removed from active shader before use
AURA_PROFILES={'vortex':('1.0',(0,0),'')}
# Reuse the already delivered node factories, sprite normalizers and projection,
# then explicitly restore the original shadows on ribbon and other masked parts.
source_builder=Path('scratch/rdflow_lots_harmonises/build.py').read_text()
block=source_builder[source_builder.index("header='''#version 300 es"):source_builder.index('\ndef generator(e,kind,loader,y):')]
assert block.count('fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);')==1
block=block.replace('fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);','fragColor2=vec4(castShadow,0.0,0.0,1.0);')
oldshadow='if(bookAlpha>0.5){if(castShadow.g<0.5 && masks.r<0.5)result.rgb*=1.0-masks.g*'
newshadow='if(bookAlpha>0.5){result.rgb*=1.0-masks.g*'
assert block.count(oldshadow)==1;block=block.replace(oldshadow,newshadow)
exec(compile(block,'trusted_lots_01_05_shader_templates','exec'),globals())

def caption(e,kind):
 logo,minor,palette,size,aura=C[e['enchantment']]
 if kind=='aura':
  assert aura
  return ('Create a 64 by 64 pixel-art magical effect on a transparent canvas, surrounding but not depicting an isometric book. '+aura+' '
          'Preserve the exact element, spatial arrangement and motion above; never replace them with a generic halo. Use the supplied palette with coherent square pixel clusters and distinct light and dark planes. '
          'Keep the center open and place visible energy beyond the book silhouette. Fade alpha towards all four edges, leaving a fully transparent margin. '
          'Include particles only when specified. Crisp stepped pixels; no blur, frame, lettering, opaque background, person or extra book.')
 subject=logo if kind=='motif' else minor;assert subject
 return ('A native 64 by 64 pixel art icon with crisp square pixels and hard stepped outlines. '+subject+' '
         'The complete subject is centered and fills most of the frame with the main forms broad and unmistakable. Use an explicit thick continuous outline and distinct large surfaces; keep the whole subject visible with a clear margin, nothing cut off. '
         'The background is transparent. Large square pixel clusters describe coherent material planes and recognizable shapes; preserve clear separation between overlapping parts. '
         'Place the brightest purposeful highlights on important facets and deeper shading on the lower right. Use only a few tiny intentional pixels where they add meaning, never noisy texture. '
         'Keep a Minecraft-like blocky game-icon silhouette; no blur, anti-aliasing, letters, frame, background, unrelated objects or extra book.')

def generator(e,kind,loader,y):
 palette=[] if kind in ('motif','minor') else e['aura_palette'];p=', '.join(palette);cap=caption(e,kind)
 n=node(7,f"{e['index']:03d} {e['enchantment']} — sprite {kind} — seed 1002",[-30,y])
 nodes[n]['widgets_values']=[cap,1002,'fixed',1,'transparent',16,4.,1,p]
 nodes[n]['widgets_values_named']={'caption':cap,'seed':1002,'control_after_generate':'fixed','batch_size':1,'background':'transparent','steps':16,'guidance':4.,'scale':1,'palette':p}
 connect(loader,0,n,0);return n

def normalized(gen,title,y):
 bounds=glsl(title+' — détecter les limites opaques',row_bounds_shader,[480,y-80],[(gen,3)],[])
 return glsl(title+' — recentrer le sprite',normalize_shader,[480,y+200],[(gen,3),(bounds,0)],[])

nodes={};links=[];groups=[];y=1200;cache={};batch_records=[]
note=node(1,'À LIRE — lot 14, coût avant lancement',[-1200,-700]);msg='Lot 14 : 30 enchantements, seed 1002, PNG finaux 64×64. Exécuter les parties séparément, vérifier ressources et coût avant Cloud. Aucun rendu réel testé.'
nodes[note]['widgets_values']=[msg];nodes[note]['widgets_values_named']={'text':msg}
titles=('01 — Livre original','02 — Couverture 2D réelle, parties cachées estimées','03 — Masques couverture, bande, boucle RGB','04 — Masques pages, ombres, aura RGB')
loadids=[]
for k,title in enumerate(titles):
 entry=next(n for n in source['nodes'] if n['type']=='LoadImage' and n.get('title')==title)
 loadids.append(load(2,title,entry['widgets_values'][0],[-1200,-300+k*330]))
refnode,flatnode,amask,bmask=loadids
ref=node(5,'Rétablir transparence du livre',[-700,-200]);connect(refnode,0,ref,0);connect(refnode,1,ref,1)
loader=node(6,'RD Flow 64 Loader commun',[-700,480])
for item in items:
 e=records[item['enchantment']];name=e['enchantment'];ix=e['index'];family=e['family'];shared=name in member and len(member[name])>1;start=y
 if family in cache:g,fixed,minor_g,minor_fixed=cache[family]
 else:
  g=generator(e,'motif',loader,y);fixed=normalized(g,f'{ix:03d} — motif',y)
  if e['show_minors']:
   minor_g=generator(e,'minor',loader,y+450);minor_fixed=normalized(minor_g,f'{ix:03d} — petit sprite',y+450)
  else:minor_g=None;minor_fixed=fixed # no separate generation when hidden
  if shared:cache[family]=(g,fixed,minor_g,minor_fixed)
 ga=generator(e,'aura',loader,y+310) if e['aura_levels'] else g
 settings=[]
 for j,(label,val) in enumerate([('couverture',int(e['palette'][0][1:],16)),('bandeau',int(e['band'][1:],16)),('boucle',e['buckle_int']),('pages',16777216),('aura',16777216)]):
  settings.append(integer(f'{ix:03d} — couleur {label} (16777216 = original)',val,[860+j*320,y]))
 if shared:settings.append(integer(f'{ix:03d} — couleur motif (16777216 = original)',int(e['motif_tint'][1:],16),[2460,y]))
 logo_setting=integer(f'{ix:03d} — taille du logo (% de chaque côté, 40 à 90)',e['logo_percent'],[2780,y])
 logo_y=integer(f'{ix:03d} — décalage vertical du logo (-12 à +12 cases)',-4,[3100,y])
 for lv in range(1,e['levels']+1):
  yy=y+740+(lv-1)*370;title=f"{ix:03d} {name} — niveau {lv:02d}/{e['levels']:02d}"
  bookcode=bookshader(e,lv)
  if shared:
   # Keep family geometry and tint but preserve most of the actual generated colors.
   bookcode,n=re.subn(r'if\(u_int4!=16777216\)\{float l=dot\(motif\.rgb,vec3\(0\.2126,0\.7152,0\.0722\)\);motif\.rgb=clamp\(mix\(motif\.rgb,colorInt\(u_int4\)\*\(0\.32\+0\.95\*l\),0\.75\)\*[0-9.]+,0\.0,1\.0\);\}', 'if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.20),0.0,1.0);}',bookcode);assert n==1
   bookcode,n=re.subn(r'o\.rgb=clamp\(o\.rgb\*[0-9.]+,0\.0,1\.0\);','o.rgb=clamp(o.rgb*1.00000,0.0,1.0);',bookcode);assert n==1
  bs=glsl(title+' — composition couverture et livre',bookcode,[0,yy],[(ref,0),(fixed,0),(minor_fixed,0),(amask,0),(bmask,0)],settings[:4]+([settings[5]] if shared else [])+[logo_setting,logo_y])
  aura=aurashader(e,lv);aura,changed=change_shader(aura);assert changed==active(e,lv)
  if changed:
   # Start stronger than the preceding lot, keep full transparent margins and progressive alpha.
   aura,n=re.subn(r'v\.a\*edgeFade\*reachFade\*[0-9.]+',f"v.a*edgeFade*reachFade*{.82+.18*lv/e['levels']:.5f}",aura);assert n==1
   aura,changed2=aura_contrast(aura);assert changed2
  final=glsl(title+' — aura derrière et ombres finales',aura,[540,yy],[(bs,0),(ga,3),(bmask,0),(bs,2)],[settings[4]]+([settings[0]] if changed else []))
  save(final,0,title+' — texture 64',f'rdflow_lot_14/{ix:03d}_{name}/niveau_{lv:02d}_64',[1080,yy])
 height=1050+e['levels']*370;groups.append({'id':ix,'title':f'{ix:03d} — {name} — niveaux 1 à {e["levels"]}','bounding':[-100,start-80,2900,height],'color':'#44606B','font_size':36,'flags':{}});y+=height+100
 batch_records.append({**e,'placements':[boxes(e,lv) for lv in range(1,e['levels']+1)],'aura_radii':[aura_radius(e,lv) for lv in range(1,e['levels']+1)],'main_prompt':caption(e,'motif'),'minor_prompt':caption(e,'minor') if e['show_minors'] else None,'aura_prompt':caption(e,'aura') if e['aura_levels'] else None})
for lid,origin,ss,dest,ds,typ in links:
 assert origin<dest and nodes[origin]['outputs'][ss]['type']==typ==nodes[dest]['inputs'][ds]['type'] and nodes[dest]['inputs'][ds]['link']==lid
workflow={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-lot-14-v1')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':list(nodes.values()),'links':links,'groups':groups,'config':{},'extra':{'ds':{'scale':.25,'offset':[1250,500]}},'version':0.4}
(P/'workflow_complet_non_cloud.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+'\n')
(P/'ordre_lot_14.json').write_text(json.dumps(batch_records,ensure_ascii=False,indent=2)+'\n')
# Partition by true shared-family dependency closure; UI image previews are counted.
ns={n['id']:n for n in workflow['nodes']};linkmap={l[0]:l for l in links};save_by={e['index']:[] for e in batch_records}
for n in nodes.values():
 if n['type']=='SaveImage':save_by[int(n['title'][:3])].append(n['id'])
for e in batch_records:assert len(save_by[e['index']])==e['levels']
def closure(ids):
 seen=set(ids);stack=list(ids)
 while stack:
  n=ns[stack.pop()]
  for p in n.get('inputs',[]):
   if p.get('link') is not None:
    origin=linkmap[p['link']][1]
    if origin not in seen:seen.add(origin);stack.append(origin)
 return seen
def saves(es):return [i for e in es for i in save_by[e['index']]]
def cost(es):
 sub=closure(saves(es));return len(saves(es))+sum(1+sum(p['name'].startswith('images.image') and p.get('link') is not None for p in ns[i].get('inputs',[])) for i in sub if ns[i]['type']=='GLSLShader')
fg=[]
for e in batch_records:
 if fg and fg[-1][0]['family']==e['family']:fg[-1].append(e)
 else:fg.append([e])
assert len({g[0]['family'] for g in fg})==len(fg)
parts=[];part=[]
for group in fg:
 assert cost(group)<=850
 if part and cost(part+group)>850:parts.append(part);part=[]
 part.extend(group)
if part:parts.append(part)
index=[]
for no,part in enumerate(parts,1):
 keep=closure(saves(part));keep.add(note);chosen=[l for l in links if l[1] in keep and l[3] in keep];lids={l[0] for l in chosen};nn=[]
 for n in workflow['nodes']:
  if n['id'] not in keep:continue
  n=copy.deepcopy(n)
  for output in n.get('outputs',[]):
   if output.get('links') is not None:output['links']=[lid for lid in output['links'] if lid in lids]
  if n['id']==note:
   msg=f"Lot 14 partie {no}/{len(parts)} : {len(part)} enchantements, {len(saves(part))} PNG, {cost(part)}/1000 liens estimés. Importer chaque JSON séparément. Seed 1002 ; coût Cloud inconnu."
   n['widgets_values']=[msg];n['widgets_values_named']={'text':msg}
  nn.append(n)
 ids={e['index'] for e in part};w=copy.deepcopy(workflow);w.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,f'rdflow-lot-14-v1-part-{no}')),nodes=nn,links=chosen,last_node_id=max(keep),last_link_id=max(lids),groups=[g for g in groups if g['id'] in ids])
 name=f'lot_14_partie_{no:02d}.json';(out/name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in nn);index.append({'file':name,'enchantments':[e['enchantment'] for e in part],'levels':len(saves(part)),'generators':cnt['RDFlow64Generate'],'ui_estimate':cost(part)})
for fn in ['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']:
 shutil.copyfile(Path('deliverables/rdflow_lot_13')/fn,out/fn)
(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
(out/'DETAILS_30.json').write_text(json.dumps(batch_records,ensure_ascii=False,indent=2)+'\n')
print('parts',json.dumps(index,ensure_ascii=False));print('levels',sum(e['levels'] for e in batch_records),'auras',sum(bool(e['aura_levels']) for e in batch_records),'minor visible',sum(e['show_minors'] for e in batch_records))
