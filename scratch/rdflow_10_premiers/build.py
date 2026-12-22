#!/usr/bin/env python3
"""10 first enchantments: one RD Flow sprite per theme, all normal levels.
Builds master + ten smaller Cloud workflows from user's saved pilot on FETCH_HEAD.
Requires pillow/numpy and input artifacts already in repo; no AI is executed.
"""
import json,copy,uuid,subprocess,re,zipfile,collections,io
from pathlib import Path
from PIL import Image
import numpy as np

root=Path('deliverables/rdflow_10_premiers');root.mkdir(parents=True,exist_ok=True)
assets=root/'images';assets.mkdir(exist_ok=True)
readgit=lambda path:subprocess.check_output(['git','show',f'FETCH_HEAD:{path}'])
pilot=json.loads(readgit('miasme_I_rdflow64_complet.json'));template={n['id']:n for n in pilot['nodes']}
entries=json.loads(Path('scratch/dix_livres_07_16/niveaux_source.json').read_text())[:10]
newpal={v['index']:v for v in json.loads(readgit('scratch/dix_livres_07_16/manifest.json'))}
colors={}
for e in entries:
 i=e['index']
 if i==6: colors[i]=(['#4D6945','#263B2C','#D6C74A'],'#90AB79') # user JSON 666
 elif i in newpal:colors[i]=(newpal[i]['palette_couverture'],newpal[i]['bandeau'])
 else: colors[i]=([e['couverture_principale'],e['detail_1'],e['detail_2']],e['bandeau'])
source=Path('deliverables/livres_miasma_progression'); ref=np.asarray(Image.open(source/'reference_livre.png').convert('RGBA'))
cover=np.asarray(Image.open(source/'masque_couverture_complete.png').convert('L'))>127
band=np.asarray(Image.open(source/'masque_bandeau_complet.png').convert('L'))>127
clasp=np.asarray(Image.open(source/'masque_boucle.png').convert('L'))>127
pages=np.asarray(Image.open(source/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
allow=cover & ~band & ~clasp & ~pages & (ref[:,:,3]>0)
bandallow=band & ~clasp & ~pages & (ref[:,:,3]>0)
Image.fromarray((allow*255).astype('uint8')).save(assets/'masque_couverture_autorisee_64.png')
# Reuse the earlier fixed shadow atlas (blue channel) and earlier user shadow
# mask at 10%; pack alongside band mask to stay within GLSL's five images.
atlas=np.asarray(Image.open(io.BytesIO(readgit('deliverables/livres_ombres_finales/atlas_guides_thematiques.png'))).convert('RGB'))[:64,:,2].astype(float)
oldshadow=np.asarray(Image.open(io.BytesIO(readgit('deliverables/miasme_avec_ombres/masque_ombres_couverture.png'))).convert('L')).astype(float)
safe=(ref[:,:,3]>0)&~pages&~clasp
shadow=np.clip(atlas+oldshadow*allow*.10,0,255).astype('uint8')*safe.astype('uint8')
packed=np.zeros((64,64,3),dtype='uint8');packed[:,:,0]=bandallow.astype('uint8')*255;packed[:,:,1]=shadow
Image.fromarray(packed,'RGB').save(assets/'masque_bandeau_et_ombres_64.png')
Image.open(source/'reference_livre.png').save(assets/'reference_livre_64.png')
Image.open('deliverables/couverture_reference_aplatie/couverture_aplatie_approximation_complete.png').save(assets/'couverture_aplatie_64_estimee.png')

shape={
1:'A long tapered diagonal cutting facet, with a precisely stepped metallic edge, a dark cleft and one directional pale glint. It is a fragment of sharpened leather, not a sword or weapon.',
2:'A dark crimson fluid channel with a hooked inward curl, broad viscous folds, a few dark recessed grooves and restrained red glints. No vampire face or bottle.',
3:'One branching path that splits successively into two and then four connected smaller branches. Angular teal and violet blocks make a clear, mathematically ordered bifurcation without text.',
4:'An uneven stack of stepped slabs with an unstable crest and a connected downward diagonal cascade of dislodged angular blocks. It reads as a physical avalanche, not scattered speckle.',
5:'A fragment of a massive stone grasp: thick jointed rocky fingers with dark joints curve inward around a small open center. Show a connected stony relief, not a loose glove.',
6:'An organic swollen diseased wart with several unequal rounded lobes, dark creases and restrained yellow-green accents. Make an irregular clinging fold, not an explosion, skull, or potion.',
7:'An irregular swollen eruption with a partially broken outward arc of thick olive spore plates and dark cracks. Its motion points outward, distinct from a clinging veil.',
8:'A dark, partly occluded circular depression edged by a broken violet crescent, with two broad folded shadow-like facets attached to its edge. It must read as an eclipse, not a portal or star.',
9:'A short irregular violet-edged tear whose separated jagged lips reveal a near-black gap, with offset thick stepped plates on either side. It must read as a fissure, not a round gate.',
10:'A folded violet arch around a deep dark passage, with a short bent strip entering one side and emerging offset on the other. It reads as a framed gateway, not an eclipse.'}

def caption(e,pal):
 s=(f"One single intricate pixel art game sprite isolated on a transparent background. {shape[e['index']]} "
 f"Use only these three colors: {pal[0]} as the material midtone, {pal[1]} for deep structural recesses, and {pal[2]} for controlled highlights. "
 "The subject is an asymmetrical connected relief designed to be placed on the flat cover of an enchanted book. "
 "The shape has an immediately recognizable silhouette made of intentional square pixel clusters, with clear thickness, tiny stepped notches, meaningful internal features and coherent overlapping pieces. "
 "Use a crisp native pixel grid and deliberate lighting from the upper left; do not antialias or blur. Leave a moderate transparent margin while keeping the form large enough to remain readable when reduced. "
 "Interior detail follows the structure instead of random freckling: place a small number of isolated one-pixel accents only as highlights on important edges. "
 "There is no separate book, background, writing, frame, logo, floor, cast shadow outside the sprite, detached dots, realistic texture or soft gradient. "
 "The image contains exactly one detailed, coherent, usable transparent sprite.")
 assert 120 <= len(s.split()) <= 220
 return s

def rgb(h):return ', '.join(f'{int(h[i:i+2],16)}.0 / 255.0' for i in (1,3,5))
def boxes(lv,maxlv):
 t=lv/maxlv; s=round(15+15*t); v=[(30-s/2,16-s/2,s)]
 if t>=.3:v.append((21-(8+5*t)/2,49-(8+5*t)/2,round(8+5*t)))
 if t>=.55:v.append((48-(8+5*t)/2,18-(8+5*t)/2,round(8+5*t)))
 if t>=.8:v.append((11-(7+5*t)/2,40-(7+5*t)/2,round(7+5*t)))
 return v

def shader(e,lv):
 pal,bandcolor=colors[e['index']]; box=boxes(lv,e['maximum_normal']);t=lv/e['maximum_normal'];placed='\n'.join('    { vec4 b = spriteAt(p, vec3(%.2f, %.2f, %.2f)); if (b.a > 0.5) result = b; }'%b for b in box)
 return '''#version 300 es
precision highp float;
precision highp int;
uniform sampler2D u_image0; // original RGBA
uniform sampler2D u_image1; // RD Flow sprite RGBA
uniform sampler2D u_image2; // approximate flat cover, size and alpha
uniform sampler2D u_image3; // editable cover
uniform sampler2D u_image4; // red: band, green: earlier shadow masks
layout(location=0) out vec4 fragColor0;
layout(location=1) out vec4 fragColor1;
const vec3 COVER = vec3(%s);
const vec3 BAND = vec3(%s);
vec4 fetchTop(sampler2D tex, ivec2 p) {
    ivec2 s=textureSize(tex,0);
    if(p.x<0||p.y<0||p.x>=s.x||p.y>=s.y) return vec4(0.0);
    return texelFetch(tex,ivec2(p.x,s.y-1-p.y),0);
}
vec4 spriteAt(vec2 p, vec3 box) {
    vec2 q=(p-box.xy)/box.z;
    if(q.x<0.0||q.y<0.0||q.x>=1.0||q.y>=1.0) return vec4(0.0);
    vec4 a=fetchTop(u_image1,ivec2(floor(q*64.0)));a.a=step(0.5,a.a);return a;
}
vec4 placed(vec2 p) {
    vec4 result=vec4(0.0);
%s
    return result;
}
vec2 projectToFlat(vec2 xy) {
    vec2 p=xy-vec2(36.0,4.0);
    return vec2((20.0*p.x+40.0*p.y)/1440.0,(-20.0*p.x+32.0*p.y)/1440.0)*64.0;
}
void main() {
    ivec2 xy=ivec2(int(floor(gl_FragCoord.x)),63-int(floor(gl_FragCoord.y)));
    vec4 base=fetchTop(u_image0,xy);
    vec4 fbase=fetchTop(u_image2,xy);
    vec4 fm=placed(vec2(xy)+vec2(0.5));
    fragColor1=vec4(mix(COVER,fm.rgb,fm.a),fbase.a);
    bool cover=fetchTop(u_image3,xy).r>0.5 && base.a>0.5;
    bool band=fetchTop(u_image4,xy).r>0.5 && base.a>0.5;
    vec4 motif=placed(projectToFlat(vec2(xy)+vec2(0.5)));
    vec4 shadow=placed(projectToFlat(vec2(xy)+vec2(-0.5,-0.5)));
    if(cover) { base.rgb=COVER; base.rgb=mix(base.rgb,motif.rgb,motif.a); }
    if(band) { base.rgb=BAND; }
    // Old geometric/user shadow masks apply after the motifs and band.
    // They exclude pages and clasp in the precomputed PNG.
    float existingShade=fetchTop(u_image4,xy).g;
    if(base.a>0.5) base.rgb *= 1.0 - existingShade * %.5f;
    if(cover && motif.a<0.5 && shadow.a>0.5) base.rgb *= %.5f;
    fragColor0=base;
}
'''%(rgb(pal[0]),rgb(bandcolor),placed,.40+.60*t,1-(.09+.13*t))


def make_workflow(es):
 nodes={};links=[];groups=[]
 def node(t,title,pos):
  n=copy.deepcopy(template[t]);i=len(nodes)+1;n.update(id=i,title=title,pos=list(pos),order=i-1,mode=0)
  for x in n.get('inputs',[]):x['link']=None
  for x in n.get('outputs',[]):x['links']=[]
  nodes[i]=n;return i
 def link(a,ss,b,ds):
  x=nodes[a]['outputs'][ss];y=nodes[b]['inputs'][ds];assert y['link'] is None and x['type']==y['type'];k=len(links)+1;x['links'].append(k);y['link']=k;links.append([k,a,ss,b,ds,x['type']])
 def save(source,slot,title,prefix,pos):
  i=node(9,title,pos);nodes[i]['widgets_values']=[prefix];nodes[i]['widgets_values_named']={'filename_prefix':prefix};link(source,slot,i,0);return i
 note=node(1,'LIRE AVANT DE LANCER — coût et protections',[-1100,-640]);msg=('RD FLOW 64 • seed 1002 • '+str(len(es))+' enchantement(s) et '+str(sum(e['maximum_normal'] for e in es))+' niveaux. '
  +str(len(es))+' générations RD Flow si tout est exécuté. UNE génération par enchantement, réutilisée sur ses niveaux : taille/quantité/ombres progressives, pas un nouveau motif à chaque niveau. '
 'Charge les quatre PNG du ZIP. Couverture et bandeau recolorés selon palettes, boucle et pages protégées ; projection approximative. Aucune aura extérieure. Vérifier le coût Cloud, les fichiers et le nœud GLSL avant exécution. Aucun rendu IA/GPU testé.')
 nodes[note]['widgets_values']=[msg];nodes[note]['widgets_values_named']={'text':msg}
 a=node(2,'01 — Livre original 64 × 64',[-1100,-300]);b=node(3,'02 — Couverture aplatie estimée',[-1100,80]);c=node(4,'03 — Masque couverture autorisée',[-1100,460]);bandnode=node(4,'04 — Masque bandeau et ombres précédentes (ZIP)',[-1100,840])
 nodes[bandnode]['widgets_values']=['masque_bandeau_et_ombres_64.png','image'];nodes[bandnode]['widgets_values_named']={'image':'masque_bandeau_et_ombres_64.png','upload':'image'}
 rgba=node(5,'Transparence d’origine du livre',[-620,-200]);link(a,0,rgba,0);link(a,1,rgba,1)
 loader=node(6,'RD Flow 64 Loader — commun',[-620,500])
 y0=1200; manifests=[]
 for e in es:
  ix=e['index'];name=e['enchantment'];maxlv=e['maximum_normal'];pal,bandcol=colors[ix];basey=y0
  gen=node(7,f'{ix:03d} {name} — sprite unique, seed 1002',[0,basey]);cap=caption(e,pal);palstr=', '.join(pal)
  nodes[gen]['widgets_values']=[cap,1002,'fixed',1,'transparent',16,4.0,1,palstr]
  nodes[gen]['widgets_values_named']={'caption':cap,'seed':1002,'control_after_generate':'fixed','batch_size':1,'background':'transparent','steps':16,'guidance':4.0,'scale':1,'palette':palstr};link(loader,0,gen,0)
  save(gen,3,f'{ix:03d} — sprite 64 natif',f'rdflow_10/{ix:03d}_{name}/00_sprite_64',[470,basey])
  for lv in range(1,maxlv+1):
   yy=basey+lv*410;title=f'{ix:03d} {name} — niveau {lv:02d}/{maxlv:02d}'
   s=node(8,title+' — composition',[0,yy]);nodes[s]['size']=[470,300];frag=shader(e,lv)
   nodes[s]['widgets_values']=[frag,'from_input'];nodes[s]['widgets_values_named']={'fragment_shader':frag,'size_mode':'from_input'}
   ins=nodes[s]['inputs'];port={x['name']:j for j,x in enumerate(ins)}
   for src,ss,p in [(rgba,0,'images.image0'),(gen,3,'images.image1'),(b,0,'images.image2'),(c,0,'images.image3'),(bandnode,0,'images.image4')]:link(src,ss,s,port[p])
   save(s,0,title+' — texture 64',f'rdflow_10/{ix:03d}_{name}/niveau_{lv:02d}_64',[520,yy])
   save(s,1,title+' — couverture à plat 64',f'rdflow_10/{ix:03d}_{name}/niveau_{lv:02d}_a_plat_64',[520,yy+145])
   scale=node(12,title+' — aperçu ×4',[840,yy]);link(s,0,scale,0)
   save(scale,0,title+' — aperçu 256',f'rdflow_10/{ix:03d}_{name}/niveau_{lv:02d}_x4',[1190,yy])
  height=(maxlv+1)*410+250;groups.append({'id':ix,'title':f'{ix:03d} — {name} — niveaux 1 à {maxlv}','bounding':[-80,basey-100,1680,height],'color':'#44606B','font_size':36,'flags':{}});y0+=height+100
  manifests.append({'index':ix,'enchantment':name,'maximum_normal':maxlv,'cover_palette':pal,'band':bandcol,'generator_seed':1002,'motif_sizes_count':[boxes(l,maxlv) for l in range(1,maxlv+1)]})
 for lid,a,ss,b,ds,t in links:
  assert a<b and nodes[a]['outputs'][ss]['type']==t==nodes[b]['inputs'][ds]['type'] and nodes[b]['inputs'][ds]['link']==lid
 w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rd-flow-ten-first-v1-'+','.join(str(e['index']) for e in es))),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':list(nodes.values()),'links':links,'groups':groups,'config':{},'extra':{'ds':{'scale':.45,'offset':[1200,400]}},'version':0.4}
 return w,manifests

master,manifest=make_workflow(entries)
(root/'workflow_10_enchantements_39_niveaux.json').write_text(json.dumps(master,ensure_ascii=False,indent=2)+'\n')
(root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
for e in entries:
 w,_=make_workflow([e]);p=root/'workflows_par_enchantement';p.mkdir(exist_ok=True);(p/f"{e['index']:03d}_{e['enchantment']}.json").write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('built master',len(master['nodes']),'nodes',len(master['links']),'links,',len(entries),'generators,',sum(e['maximum_normal'] for e in entries),'levels')
for e in manifest: print(e['index'],e['enchantment'],e['maximum_normal'],e['cover_palette'],e['band'])
