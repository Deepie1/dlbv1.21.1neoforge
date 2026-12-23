#!/usr/bin/env python3
"""One RDFlow workflow for ten enchantments; colour controls + external effects.
Uses masks and metadata from prior committed files. Builds only, no inference.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import collections,copy,io,json,subprocess,uuid
P=Path('deliverables/rdflow_11_20');P.mkdir(parents=True,exist_ok=True)
git=lambda f:subprocess.check_output(['git','show','FETCH_HEAD:'+f])
base=json.loads(git('miasme_I_rdflow64_complet.json'));T={n['id']:n for n in base['nodes']}
entries=json.loads(Path('scratch/dix_livres_07_16/niveaux_source.json').read_text())[10:20]
man={e['index']:e for e in json.loads(git('scratch/dix_livres_07_16/manifest.json'))}

# Family visuals follow the order in CustomEnchantment.UPGRADE_FAMILIES and
# damage values. The same neutral generation settings are used in both files.
SHARP={1,17,18,19}
SWORD_PALETTE=['#CED4DA','#58616D','#F2F5F8']
SWORD_COLORS={1:'#F5C84E',17:'#ABB7C0',19:'#ABB1DF',18:'#E4D0BE'}
SWORD_CAPTION='One single complete upright sword pixel art icon on a fully transparent background, made for the cover of an enchanted book. The sword is exactly centered vertically and horizontally: its tip nearly touches the top and its pommel nearly touches the bottom of the square. The straight long blade, crossguard, grip and pommel are all visible and connected as a single unmistakable silhouette. Use a neutral silver and grey palette only, with deliberate dark outlines, a strong central blade facet and crisp stepped edges. It must be detailed and elegant but legible at a small size, with thick purposeful pixel clusters and a few intentional highlights. Leave only a narrow transparent margin and avoid a drop shadow, background, book, letters, symbols, frame, glow, extra weapons or floating pieces. Draw on a native 64 by 64 pixel grid with no anti-aliasing, blur or gradients. The result is a single centered complete sword, not a slash, dagger, sword in a hand, separate guard or close-up of a blade.'
AURA_CAPTIONS={1: 'A regal radiant gold-white aura, concentric broken light bands with pointed rays flaring outward and stepped glints, a brilliant halo of noble power, not a weapon.', 2: 'A deep crimson energy aura with curved sharp red tongues and a few heavy attached blood-like droplets, as flowing radiance around the subject rather than a bottle.', 6: 'A clinging pale green and muted violet miasma aura, curling smoky vapor tongues with sickly luminous edges and a few spore fragments, not a solid wart or skull.', 7: 'An olive-green toxic aura of turbulent outward spore wisps with pale sickly rims and connected uneven vapor bands, not an object.', 8: 'A deep violet shadow aura with an incomplete luminous crescent, dark stepped flame tongues and a restrained lavender rim, an eclipse-like radiance rather than a portal.', 9: 'A near-black and violet void aura with inward-pulled jagged energy streaks, bent pale outlines and small angular fractures, not a solid fissure or weapon.', 10: 'A violet and pale blue dimensional aura with offset sweeping halo bands, bent light trails and restrained outward facets, not a doorway or a framed object.', 12: 'A sandy ochre wind aura of long horizontal stepped dust ribbons and a few broad windborne grains, moving together, not a sand dune object.', 13: 'A teal wind aura of curved rising cyclone tongues, broken luminous arcs and a few upward streaks, a hollow radiating flow not a solid tornado.', 15: 'A warm amber and green holy life aura, a golden radiant broken halo with luminous sap-colored filaments and a few leaf-like glints, not a tree object.', 16: 'A gentle pale green woodland aura, low luminous haze with leaf-shaped rising facets, branching trails and sparse spores, not a solid grove.', 17: 'A cold pale cyan sharpness aura of crisp radiant edge-light, small forked rays and controlled angular glints surrounding the subject, not a sword or slash object.', 20: 'A low ochre and ivory impact aura with stepped shock bands, short outward force rays and a few blocky fragments, not a rock or armor object.'}
def pal(e):
 i=e['index']
 if i==6:return ['#4D6945','#263B2C','#D6C74A'],'#90AB79'
 if i in man:return man[i]['palette_couverture'],man[i]['bandeau']
 return [e['couverture_principale'],e['detail_1'],e['detail_2']],e['bandeau']
def fromgit(f):return Image.open(io.BytesIO(git(f)))
src=Path('deliverables/livres_miasma_progression')
ref=np.array(Image.open(src/'reference_livre.png').convert('RGBA')); opaque=ref[:,:,3]>0
cover=np.array(Image.open(src/'masque_couverture_complete.png').convert('L'))>127
band=np.array(Image.open(src/'masque_bandeau_complet.png').convert('L'))>127
clasp=np.array(Image.open(src/'masque_boucle.png').convert('L'))>127
pages=np.array(Image.open(src/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
c=cover&~band&~clasp&~pages&opaque;b=band&~clasp&~pages&opaque;k=clasp&~pages&opaque;p=pages&~clasp&opaque
aura=np.array(fromgit('deliverables/livres_miasma_progression/masque_effets_exterieurs_maskeditor.png').getchannel('A'))<128
aura &= ~opaque
atlas=np.array(fromgit('deliverables/livres_ombres_finales/atlas_guides_thematiques.png').convert('RGB'))[:64,:,2].astype(float)
oldshade=np.array(fromgit('deliverables/miasme_avec_ombres/masque_ombres_couverture.png').convert('L')).astype(float)
shade=np.clip(atlas+oldshade*c*.1,0,255).astype('uint8');shade[~opaque|pages|clasp]=0
A=np.zeros((64,64,3),np.uint8);A[:,:,0]=c*255;A[:,:,1]=b*255;A[:,:,2]=k*255
B=np.zeros((64,64,3),np.uint8);B[:,:,0]=p*255;B[:,:,1]=shade;B[:,:,2]=aura*255
Image.fromarray(A).save(P/'masques_livre_couverture_bande_boucle.png')
Image.fromarray(B).save(P/'masques_pages_ombres_aura.png')
Image.fromarray(ref).save(P/'reference_livre_64.png')
Image.open('deliverables/couverture_reference_aplatie/couverture_aplatie_approximation_complete.png').save(P/'couverture_aplatie_64_estimee.png')
assert not np.any((c|b|k)&p) and not np.any(aura&opaque) and not np.any((shade>0)&(pages|clasp))

motifs={
11:'A sequence of thick angular interlocking segments with one fractured joint and a dark collapsing center, like a broken connected relief, not a necklace.',
12:'One long broad stepped sandy dune ridge swept sideways, with a dark trough and a few attached wind-carried grains, no spiral.',
13:'A hollow open-eyed vertical cyclone funnel, with layered teal rising arcs and stepped inward intake, not a flat whirlpool.',
14:'Two heavy bark roots forming an inward-biting jaw with pale thorns pointing toward one dark opening, connected and asymmetrical.',
15:'A connected sacred-tree shoot, sturdy branching trunk, roots and an amber sap channel with small golden fruit, not an isolated leaf.',
16:'A broad ancient banyan grove with massive connected trunks, low layered canopy and dangling aerial roots, not thorn jaws.',
17:'A large diagonal steel-blue sharpened bevel intersecting a smaller angled reflective facet, showing one incoming cut and a coherent ricochet.',
18:'A single dominant broad diagonal bright slash opening a deep dark channel between thick displaced iron cover plates with restrained crimson recesses.',
19:'Multiple coherent parallel staggered violet-steel cutting planes with visible thickness and dark recessed gaps, not separate swords.',
20:'Huge heavy overlapping armored stone plates divided at one small focused pale impact seam, an ochre fracture and massive displaced faces.'}
auradesc={
12:'Horizontal tan sand-wind trails and a few coherent large stepped dust clusters all carried in the same direction, no fog or circular explosion.',
13:'A short upward teal wind current with a few attached stepped facets and an open hollow eye, no radial explosion.',
15:'A short golden sap pulse with a few attached amber rays from a living trunk, restrained and asymmetrical.',
16:'A few pale green rising spores and connected woody foliage facets, low calm awakening without an explosion.',
17:'A crisp diagonal cyan cutting light that bends at a single facet into a smaller secondary ricochet, with directional stepped branches.',
20:'A low ochre shockwave with compact stepped fracture branches spreading from one concentrated impact, subordinate to a heavy plate.'}
acol={i:[man[i]['effet_pale'],man[i]['palette_couverture'][1],man[i]['palette_couverture'][2]] if i in man else [e['detail_2'],e['couverture_principale'],e['detail_1']] for e in entries for i in [e['index']] if i in auradesc}
def text(e,cols,kind):
 if kind=='motif' and e['index'] in SHARP:return SWORD_CAPTION
 if kind=='aura':
  desc=AURA_CAPTIONS[e['index']]
  return (f'A single complete pixel art magical aura effect on a transparent background, not an object. {desc} '
   f'Use {cols[0]}, {cols[1]} and {cols[2]}. Design a wide asymmetric broken corona encircling an empty central space for an isometric closed book; the book itself is absent. '
   'The aura has a recognizable flow, readable connected stepped ribbons close to the center, layered outward tongues, directional points and a few deliberate detached particles. '
   'The energy wraps around the subject and extends outward along its outline, with uneven branches at different heights and a clear interior opening. '
   'Use bold purposeful pixel clusters with controlled contrast and several shades of the palette, not tiny random noise. '
   'Draw directly on a 64 by 64 grid with crisp square pixels and transparent gaps. '
   'No opaque background, no flat frame, no letters, no blur, no smooth gradient, no human, no floating central icon, no repeated objects and no extra book.')
 desc=motifs[e['index']]
 s=(f'One single detailed pixel art game sprite on a transparent background. {desc} '
 f'Use a restricted palette including {cols[0]}, {cols[1]} and {cols[2]}. '
 'The subject has a connected, asymmetric silhouette made from purposeful square pixel clusters, with clear overlapping parts and a deliberate direction. '
 'Its visual detail is coherent, legible and specific, with smaller stepped notches and a few one-pixel highlights that describe the structure instead of random noise. '
 'Draw directly on a crisp 64 by 64 pixel grid, without antialiasing, blur, smooth gradients, photographic texture or stray dots. '
 'Use restrained light from the upper left and clear dark recesses. Keep a modest transparent border without making the figure tiny; it must remain recognizable if reduced. '
 'The image is exactly one self-contained sprite with no background, no letters, no logo, no frame, no floor and no separate book. '
 'Do not add unrelated symbols or tiny disconnected marks. The entire visible sprite should form a meaningful, well-designed silhouette.')
 assert 120<=len(s.split())<=220;return s

# Seeded, reproducible draw: 20% of the ten enchantments have a progressive aura
# from level III. One of the four old last-only effects is advanced to level II.
progressive_long={17,20}
advanced_existing={13}
def boxes(lv,m,ix):
 t=lv/m
 # A centered full-height sword is a deliberate exception to the old 3x box cap.
 if ix in SHARP:return [(0,0,64)]
 # One dominant, theme-positioned sprite. Capped at three times the former box
 # and at the 64-pixel 2D canvas; subordinate details never obscure the main.
 anchors={11:(29,27),12:(30,31),13:(30,27),14:(30,29),15:(30,29),16:(30,28),17:(30,28),18:(30,29),19:(30,28),20:(30,29)}
 scale={11:(35,52),12:(39,55),13:(34,50),14:(38,54),15:(36,54),16:(39,56),17:(40,58),18:(45,60),19:(40,59),20:(42,58)}
 lo,hi=scale[ix];size=min(64,round(lo+(hi-lo)*t),3*round(15+15*t))
 cx,cy=anchors[ix];v=[]
 # The exact number and placement depend on theme and level; big first-class
 # subjects remain on top of the small, supporting fragments.
 if t>=0.34 and ix not in (13,18,20):
  small=round(8+5*t);v.append((5,42-small/2,small))
 if t>=0.70 and ix in (11,12,14,15,16,19):
  small=round(8+4*t);v.append((47-small/2,9,small))
 if t>=0.60 and ix in (17,20):
  small=round(9+4*t);v.append((4,6,small))
 v.append((cx-size/2,cy-size/2,size))
 return v

def active(e,lv):
 ix=e['index']
 if ix in progressive_long:return lv>=3
 if ix in advanced_existing:return lv>=2
 return e['effets']=='dernier' and lv==e['maximum_normal']

header='''#version 300 es
precision highp float;
precision highp int;
uniform sampler2D u_image0;uniform sampler2D u_image1;uniform sampler2D u_image2;uniform sampler2D u_image3;uniform sampler2D u_image4;
layout(location=0) out vec4 fragColor0;
layout(location=1) out vec4 fragColor1;
layout(location=2) out vec4 fragColor2;
vec4 top(sampler2D tex,ivec2 p){ivec2 s=textureSize(tex,0);if(p.x<0||p.y<0||p.x>=s.x||p.y>=s.y)return vec4(0.0);return texelFetch(tex,ivec2(p.x,s.y-1-p.y),0);}
vec4 sampleBox(sampler2D tex,vec2 p,vec3 box){vec2 q=(p-box.xy)/box.z;if(q.x<0.0||q.y<0.0||q.x>=1.0||q.y>=1.0)return vec4(0.0);vec4 a=top(tex,ivec2(floor(q*64.0)));a.a=step(0.5,a.a);return a;}
vec3 colorInt(int c){return vec3(float((c>>16)&255),float((c>>8)&255),float(c&255))/255.0;}
'''
# Compute the alpha bounding box in two inexpensive passes, once per sprite.
# Each pass preserves nearest-neighbour pixels and transparency; the subject is
# centred into a 64x64 square with a small margin, without changing aspect ratio.
# A stray opaque pixel can still make the crop larger than the intended subject.
row_bounds_shader=header+'''void main(){
 int y=63-int(floor(gl_FragCoord.y));
 int lo=64;int hi=-1;
 for(int x=0;x<64;x++){if(top(u_image0,ivec2(x,y)).a>0.5){lo=min(lo,x);hi=max(hi,x);}}
 fragColor0=hi<0?vec4(0.0):vec4(float(lo)/64.0,float(hi+1)/64.0,1.0,1.0);
 fragColor1=vec4(0.0);fragColor2=vec4(0.0);
}
'''
normalize_shader=header+'''void main(){
 int loX=64;int hiX=0;int loY=64;int hiY=0;
 for(int y=0;y<64;y++){
  vec4 row=top(u_image1,ivec2(0,y));
  if(row.b>0.5){loX=min(loX,int(floor(row.r*64.0+0.5)));hiX=max(hiX,int(floor(row.g*64.0+0.5)));loY=min(loY,y);hiY=max(hiY,y+1);}
 }
 if(hiX<=loX||hiY<=loY){fragColor0=vec4(0.0);}
 else{
  float side=min(64.0,max(8.0,float(max(hiX-loX,hiY-loY))+2.0));
  vec2 center=vec2(float(loX+hiX),float(loY+hiY))*0.5;
  vec2 xy=vec2(floor(gl_FragCoord.x),63.0-floor(gl_FragCoord.y));
  ivec2 source=ivec2(floor(center-vec2(side*0.5)+(xy+vec2(0.5))*side/64.0));
  fragColor0=top(u_image0,source);
 }
 fragColor1=vec4(0.0);fragColor2=vec4(0.0);
}
'''
def bookshader(e,lv):
 t=lv/e['maximum_normal']; v='\n'.join(' {vec4 v=sampleBox(u_image1,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%box for box in boxes(lv,e['maximum_normal'],e['index']))
 return header+('uniform int u_int4;\n' if e['index'] in SHARP else '')+'''uniform int u_int0;uniform int u_int1;uniform int u_int2;uniform int u_int3;
vec4 placed(vec2 p){vec4 o=vec4(0.0);
'''+v+'''\nreturn o;}
vec2 mapflat(vec2 xy){vec2 p=xy-vec2(36.0,4.0);return vec2((20.0*p.x+40.0*p.y)/1440.0,(-20.0*p.x+32.0*p.y)/1440.0)*64.0;}
void main(){
 ivec2 xy=ivec2(int(floor(gl_FragCoord.x)),63-int(floor(gl_FragCoord.y)));
 vec4 orig=top(u_image0,xy);vec4 f=top(u_image2,xy);vec4 mask=top(u_image3,xy);vec4 more=top(u_image4,xy);
 vec4 flatSprite=placed(vec2(xy)+vec2(0.5));
'''+(" if(u_int4!=16777216){float l=dot(flatSprite.rgb,vec3(0.2126,0.7152,0.0722));flatSprite.rgb=clamp(colorInt(u_int4)*(0.32+0.95*l)*%.5f,0.0,1.0);}\n" %(.65+.35*t) if e['index'] in SHARP else '')+'''
 vec3 flatColor=u_int0==16777216?f.rgb:colorInt(u_int0);
 fragColor1=vec4(mix(flatColor,flatSprite.rgb,flatSprite.a),f.a);
 vec4 motif=placed(mapflat(vec2(xy)+vec2(0.5)));
'''+(" if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(colorInt(u_int4)*(0.32+0.95*l)*%.5f,0.0,1.0);}\n" %(.65+.35*t) if e['index'] in SHARP else '')+'''
 vec4 shadow=placed(mapflat(vec2(xy)+vec2(-0.5,-0.5)));
 if(orig.a>0.5){
  if(mask.r>0.5){if(u_int0!=16777216)orig.rgb=colorInt(u_int0);orig.rgb=mix(orig.rgb,motif.rgb,motif.a);}
  if(mask.g>0.5&&u_int1!=16777216)orig.rgb=colorInt(u_int1);
  if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*max(max(orig.r,orig.g),orig.b);
  if(more.r>0.5&&u_int3!=16777216)orig.rgb=colorInt(u_int3)*max(max(orig.r,orig.g),orig.b);
 }
 float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)?%.5f:0.0;
 fragColor0=orig;fragColor2=vec4(castShadow,0.0,0.0,1.0);
}
'''%(.09+.13*t)
def aura_radius(e,lv):
 if not active(e,lv):return 0
 allowed=[n for n in range(1,e['maximum_normal']+1) if active(e,n)]
 # Every active step reveals more of the generated energy around the book.
 k=allowed.index(lv)+1
 return max(1,min(8,round(8*k/len(allowed))))

def aurashader(e,lv):
 t=lv/e['maximum_normal'];radius=aura_radius(e,lv)
 return header+'''uniform int u_int0;
bool nearBook(ivec2 p){
 for(int y=-8;y<=8;y++)for(int x=-8;x<=8;x++){
  if(max(abs(x),abs(y))<=%d && top(u_image0,p+ivec2(x,y)).a>0.5)return true;
 }
 return false;
}
void main(){
 ivec2 xy=ivec2(int(floor(gl_FragCoord.x)),63-int(floor(gl_FragCoord.y)));
 vec4 result=top(u_image0,xy);vec4 masks=top(u_image2,xy);vec4 castShadow=top(u_image3,xy);
 float bookAlpha=result.a;
 if(%d>0 && masks.b>0.5 && bookAlpha<0.5 && nearBook(xy)){
  vec4 v=top(u_image1,xy);
  if(v.a>0.5)result=vec4(u_int0==16777216?v.rgb:colorInt(u_int0),1.0);
 }
 if(bookAlpha>0.5){result.rgb*=1.0-masks.g*%.5f;result.rgb*=1.0-castShadow.r;}
 fragColor0=result;fragColor1=result;fragColor2=result;
}
'''%(radius,radius,.4+.6*t)

nodes={};links=[];groups=[]
def node(t,title,pos):
 n=copy.deepcopy(T[t]);i=len(nodes)+1;n.update(id=i,title=title,pos=list(pos),order=i-1,mode=0)
 for v in n.get('inputs',[]):v['link']=None
 for v in n.get('outputs',[]):v['links']=[]
 nodes[i]=n;return i
def connect(a,ss,b,ds):
 x=nodes[a]['outputs'][ss];y=nodes[b]['inputs'][ds];assert y.get('link') is None and x['type']==y['type'];i=len(links)+1;x['links'].append(i);y['link']=i;links.append([i,a,ss,b,ds,x['type']])
def save(src,slot,title,prefix,pos):
 i=node(9,title,pos);nodes[i]['widgets_values']=[prefix];nodes[i]['widgets_values_named']={'filename_prefix':prefix};connect(src,slot,i,0);return i
def load(t,title,name,pos):
 i=node(t,title,pos);nodes[i]['widgets_values']=[name,'image'];nodes[i]['widgets_values_named']={'image':name,'upload':'image'};return i
def integer(title,val,pos):
 i=len(nodes)+1;nodes[i]={'id':i,'type':'PrimitiveInt','title':title,'pos':list(pos),'size':[290,90],'flags':{},'order':i-1,'mode':0,'properties':{'Node name for S&R':'PrimitiveInt'},'inputs':[{'name':'value','type':'INT','widget':{'name':'value'},'link':None}],'outputs':[{'name':'INT','type':'INT','links':[]}],'widgets_values':[val,'fixed']};return i
def glsl(title,fragment,pos,images,ints):
 i=node(8,title,pos);n=nodes[i];n['size']=[480,300];n['widgets_values']=[fragment,'from_input'];n['widgets_values_named']={'fragment_shader':fragment,'size_mode':'from_input'}
 n['inputs']=[{'name':'images','type':'COMFY_AUTOGROW_V3','link':None}]+[{'name':f'images.image{j}','label':f'image{j}','type':'IMAGE','link':None,**({'shape':7} if j else {})} for j in range(5)]
 n['inputs'] += [{'name':'floats','type':'COMFY_AUTOGROW_V3','link':None},{'name':'floats.u_float0','type':'FLOAT','shape':7,'link':None},{'name':'ints','type':'COMFY_AUTOGROW_V3','link':None}]+[{'name':f'ints.u_int{j}','type':'INT','shape':7,'link':None} for j in range(len(ints)+1)]+[{'name':'bools','type':'COMFY_AUTOGROW_V3','link':None},{'name':'bools.u_bool0','type':'BOOLEAN','shape':7,'link':None},{'name':'curves','type':'COMFY_AUTOGROW_V3','link':None},{'name':'curves.u_curve0','type':'CURVE','shape':7,'link':None}]
 ports={v['name']:j for j,v in enumerate(n['inputs'])}
 for j,(src,slot) in enumerate(images):connect(src,slot,i,ports[f'images.image{j}'])
 for j,src in enumerate(ints):connect(src,0,i,ports[f'ints.u_int{j}'])
 return i
def generator(e,typ,cols,loader,y):
 i=node(7,f"{e['index']:03d} {e['enchantment']} — sprite {typ}, seed 1002",[-30,y]);cap=text(e,cols,typ);ps=', '.join(SWORD_PALETTE if typ=='motif' and e['index'] in SHARP else cols)
 nodes[i]['widgets_values']=[cap,1002,'fixed',1,'transparent',16,4.,1,ps]
 nodes[i]['widgets_values_named']={'caption':cap,'seed':1002,'control_after_generate':'fixed','batch_size':1,'background':'transparent','steps':16,'guidance':4.,'scale':1,'palette':ps};connect(loader,0,i,0);return i
note=node(1,'À LIRE — workflow unique RD Flow, coût avant lancement',[-1200,-700]);msg=('Enchantements 11–20 : 58 niveaux. 14 générations RD Flow si tout est exécuté : 8 sprites de couverture dont une épée commune et 6 sprites d’aura. Seed 1002, batch 1. Changer les couleurs par enchantement dans les nœuds INT ; 16777216 conserve l’original. Palette de chaque sprite éditable dans son générateur RD Flow. Seules les textures finales 64 × 64 sont enregistrées. Charger les 4 PNG du ZIP. Vérifier le coût, les nœuds et les masques avant lancement. Projection approximative ; aucun rendu Cloud testé.')
nodes[note]['widgets_values']=[msg];nodes[note]['widgets_values_named']={'text':msg}
refnode=load(2,'01 — Livre original','reference_livre_64.png',[-1200,-300]);flatnode=load(3,'02 — Couverture 2D réelle, parties cachées estimées','couverture_aplatie_64_estimee.png',[-1200,40]);amask=load(4,'03 — Masques couverture, bande, boucle RGB','masques_livre_couverture_bande_boucle.png',[-1200,380]);bmask=load(4,'04 — Masques pages, ombres, aura RGB','masques_pages_ombres_aura.png',[-1200,720]);r=node(5,'Rétablir transparence du livre',[-700,-200]);connect(refnode,0,r,0);connect(refnode,1,r,1);loader=node(6,'RD Flow 64 Loader commun',[-700,480])
y=1350;records=[];sharp_fixed=None
for e in entries:
 ix=e['index'];name=e['enchantment'];maximum=e['maximum_normal'];cols,bandcolor=pal(e);start=y
 if ix in SHARP and sharp_fixed is not None:
  g,fixed=sharp_fixed
 else:
  g=generator(e,'motif',cols,loader,y)
  bounds=glsl(f'{ix:03d} — détecter la zone opaque du motif',row_bounds_shader,[480,y-80],[(g,3)],[])
  fixed=glsl(f'{ix:03d} — recentrer le motif sans marge excessive',normalize_shader,[480,y+200],[(g,3),(bounds,0)],[])
  if ix in SHARP:sharp_fixed=(g,fixed)
 ga=generator(e,'aura',acol[ix],loader,y+310) if ix in auradesc else g
 # RGB integer: 0..16777215, 16777216 means leave existing color.
 settings=[]
 for j,(label,val) in enumerate([('couverture',int(cols[0][1:],16)),('bandeau',int(bandcolor[1:],16)),('boucle',16777216),('pages',16777216),('aura',16777216)]):
  settings.append(integer(f'{ix:03d} — couleur {label} (16777216 = original)',val,[860+j*320,y]))
 if ix in SHARP:settings.append(integer(f'{ix:03d} — couleur épée (16777216 = original)',int(SWORD_COLORS[ix][1:],16),[2460,y]))
 for lv in range(1,maximum+1):
  yy=y+740+(lv-1)*370;title=f'{ix:03d} {name} — niveau {lv:02d}/{maximum:02d}'
  bs=glsl(title+' — composition 2D et livre',bookshader(e,lv),[0,yy],[(r,0),(fixed,0),(flatnode,0),(amask,0),(bmask,0)],settings[:4]+([settings[5]] if ix in SHARP else []))
  out=glsl(title+' — aura et ombres finales',aurashader(e,lv),[540,yy],[(bs,0),(ga,3),(bmask,0),(bs,2)],[settings[4]])
  save(out,0,title+' — texture 64',f'rdflow_11_20/{ix:03d}_{name}/niveau_{lv:02d}_64',[1080,yy])
 height=1050+maximum*370;groups.append({'id':ix,'title':f'{ix:03d} — {name} — niveaux 1 à {maximum}','bounding':[-100,start-80,2300,height],'color':'#44606B','font_size':36,'flags':{}});y+=height+100
 records.append({'index':ix,'enchantment':name,'levels':maximum,'cover_palette':cols,'band':bandcolor,'aura_palette':acol.get(ix),'aura_levels':[l for l in range(1,maximum+1) if active(e,l)],'placements':[boxes(l,maximum,ix) for l in range(1,maximum+1)],'aura_radii':[aura_radius(e,l) for l in range(1,maximum+1)]})
for lid,origin,ss,dest,ds,t in links:assert origin<dest and nodes[origin]['outputs'][ss]['type']==t==nodes[dest]['inputs'][ds]['type'] and nodes[dest]['inputs'][ds]['link']==lid
w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rd-flow-eleven-to-twenty-progressive-aura-v1')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':list(nodes.values()),'links':links,'groups':groups,'config':{},'extra':{'ds':{'scale':.4,'offset':[1250,500]}},'version':0.4}
(P/'workflow_unique_enchantements_11_20.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n');Path('scratch/rdflow_11_20/manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
counts=collections.Counter(v['type'] for v in nodes.values());print('BUILT',len(nodes),'nodes',len(links),'links',counts);print('mask pixels',int(c.sum()),int(b.sum()),int(k.sum()),int(p.sum()),int((shade>0).sum()),int(aura.sum()))
for record in records:print(record['index'],record['enchantment'],'aura:',record['aura_levels'])
