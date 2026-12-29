#!/usr/bin/env python3
"""Rebuild lots 5-6, no inference or GPU execution."""
from pathlib import Path
import contextlib,io,runpy,json,csv,re,collections,shutil,zipfile
from designs import DESIGNS,COLORS,HEARTS,AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source'); root=Path('deliverables');out=root/'rdflow_lots_05_06_symboles_precis';out.mkdir(parents=True,exist_ok=True)
files=sorted(src.glob('lot_0[56]/*.json'));wfs={str(p):json.loads(p.read_text()) for p in files};assert len(files)==4 and len(inv)==60
families=((136,137),(149,150),(160,161))
for f in families:assert len({inv[i]['main'] for i in f})==1
canon=lambda i:136 if i==137 else 149 if i==150 else 160 if i==161 else 171 if i in HEARTS else i
assert set(DESIGNS)=={canon(i) for i in inv}
assert set(AURAS)=={i for i in inv if inv[i]['aura']}
assert len(COLORS)==55
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
def caption(layout):
 return ('Single flat Minecraft inventory pixel-art icon, transparent 64 by 64 canvas. '+layout+' '
 'Design as if on a 16 by 16 grid, with chunky square-stepped 4 by 4 pixel blocks; important strokes and tool shafts are at least two grid cells thick. '
 'The described shapes must occupy most of the canvas, with a clear margin and no cropped tip. Use clear simple material colors, a dark outline and at most one simple highlight per object. '
 'Keep the objects distinct even when they touch. Draw only the listed objects and marks. No scene, extra objects, duplicate icons, ornamental dots, border, labels, letters, tiny textures, smooth gradients, blur or antialiasing.')
def aura_caption(i):
 colors,shape,_=AURAS[i]
 return ('Create one 64 by 64 Minecraft-like pixel-art magical energy effect on a transparent canvas, around the empty silhouette of an isometric closed book; do not draw the book. '
 +shape+' Palette: '+colors+'. Place the effect outside the empty central book area. Use square-stepped pixels and natural uneven forms with transparent holes; let thin energy, particles and their alpha fade outward, with a fully transparent margin before every edge. '
 'No opaque background, hard square frame, solid ring, blur, letters, extra emblem, creature, weapon or extra book. The output is energy, not a symbol.')
def heart_insert(code,i):
 heart,symbol,rows,_=HEARTS[i];assert len(rows)==8 and all(len(x)==8 for x in rows)
 # Overlay is limited to the generated heart alpha; the renderer can still fail to
 # generate the expected silhouette and the cover projection can make it tiny.
 clauses=[]
 for y,row in enumerate(rows):
  for x,c in enumerate(row):
   if c=='#':clauses.append(f'(cell.x=={x}&&cell.y=={y})')
 assert clauses
 codeword=' || '.join(clauses)
 old='{vec4 v=sampleBox(u_image1,p,vec3(logoX,logoY,logoSize));if(v.a>0.5)o=v;}'
 rgb=lambda h:','.join(f'{int(h[k:k+2],16)/255:.6f}' for k in (1,3,5))
 new=('''{vec4 v=sampleBox(u_image1,p,vec3(logoX,logoY,logoSize));
  if(v.a>0.5){
   float shade=clamp(dot(v.rgb,vec3(0.2126,0.7152,0.0722)),0.30,1.0);
   v.rgb=vec3('''+rgb(heart)+''')*shade;
   vec2 q=(p-vec2(logoX,logoY))/logoSize;
   ivec2 cell=ivec2(floor((q-vec2(0.26,0.26))*8.0/0.48));
   bool inside=q.x>=0.26&&q.y>=0.26&&q.x<0.74&&q.y<0.74;
   if(inside && ('''+codeword+'''))v.rgb=vec3('''+rgb(symbol)+''');
   o=v;
  }}''')
 assert code.count(old)==1
 return code.replace(old,new)
main_nodes={};aura_nodes={};band_nodes={};
for ix,e in inv.items():
 f,gn=e['main'];main_nodes[(f,gn)]=canon(ix)
 if ix in AURAS:
  ak=e['auranode'];assert ak not in aura_nodes;aura_nodes[ak]=ix
 if ix in COLORS:
  w=wfs[f];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};sv=next(n for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3])==ix)
  b=prev(prev(sv,'images',ns,ls),'images.image0',ns,ls);bn=prev(b,'ints.u_int1',ns,ls);assert (f,bn['id']) not in band_nodes;band_nodes[(f,bn['id'])]=ix
stats=collections.Counter();parts=[]
for f,w in wfs.items():
 p=Path(f)
 for n in w['nodes']:
  key=(f,n['id']);title=n.get('title','');match=re.match(r'^(\d{3})\s',title);ix=int(match[1]) if match else None
  if key in main_nodes:
   update(n,'caption',caption(DESIGNS[main_nodes[key]][0]));stats['generateurs_motif']+=1
  if key in aura_nodes:
   update(n,'caption',aura_caption(aura_nodes[key]));stats['generateurs_aura']+=1
  if key in band_nodes:
   assert n['type']=='PrimitiveInt';n['widgets_values'][0]=int(COLORS[band_nodes[key]][0][1:],16);stats['fils_recolores']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   old=n['widgets_values'][0];code,num=sat_re.subn('',old)
   if num:stats['compositions_epurees']+=1;stats['satellites_retires']+=num
   if ix in HEARTS:code=heart_insert(code,ix);stats['compositions_coeurs']+=1
   if code!=old:update(n,'fragment_shader',code)
   assert old[old.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):]
 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in w['nodes']);est=cnt['SaveImage']+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'file':str((d/p.name).relative_to(out)),'png':cnt['SaveImage'],'generateurs':cnt['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['generateurs_motif']==57 and stats['generateurs_aura']==23 and stats['fils_recolores']==55 and stats['compositions_coeurs']==21,stats
res=out/'ressources';res.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():shutil.copyfile(p,res/p.name)
rows=[]
heartchoices={172:'Un cœur commun bleu porte une goutte claire pour l’eau.',173:'Un cœur commun brun porte une feuille verte pour la terre.',174:'Un cœur commun turquoise porte un filet blanc pour le vent.',175:'Un cœur commun bleu porte un éclair jaune pour la foudre.',176:'Un cœur commun violet porte un croissant clair pour l’ombre.',177:'Un cœur commun doré porte une étoile claire pour la lumière.'}
for i,e in sorted(plan.items()):
 k=canon(i);layout,choice,lim=DESIGNS[k];name=e['enchantment']
 if i==137:choice='Le même œil et le même arc sonar qu’Echolocation figurent la perception, avec ses couleurs et tailles propres.';lim='La portée de 24 blocs et la détection de jour comme de nuit ne sont pas dessinées.'
 if i==150:choice='La même botte et la même flèche que Basic Leap Power figurent le saut, avec ses couleurs, tailles et son aura propres.';lim='La poussée avant spécifique reste implicite sur la base partagée.'
 if i==161:choice='Le même sablier et la même flèche que Basic Chrono Mending figurent la réparation dans le temps, avec son aura propre.';lim='La fréquence et la quantité de réparation ne sont pas dessinées.'
 if i in heartchoices:choice=heartchoices[i];lim='Le bonus de cœur et sa condition élémentaire ne sont pas explicités par ce petit signe.'
 old=inv[i]['band'];new=int(COLORS[i][0][1:],16) if i in COLORS else old
 rows.append(dict(index=i,lot=e['lot'],enchantement=name,choix=choice,limite=lim,base_commune=plan[k]['enchantment'],motif_prompt=layout,coeur_symbole=HEARTS[i][3] if i in HEARTS else '',couverture=f"#{inv[i]['cover']:06X}",fil_avant=f'#{old:06X}',fil_apres=f'#{new:06X}',contraste_avant=f"{cr(inv[i]['cover'],old):.2f}",contraste_apres=f"{cr(inv[i]['cover'],new):.2f}",choix_fil=COLORS[i][1] if i in COLORS else 'fil conservé',aura=AURAS[i][2] if i in AURAS else 'aucune aura active dans les niveaux fournis',niveaux_aura=','.join(map(str,sorted(inv[i]['aura']))),niveaux=len(inv[i]['levels'])))
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
lines=['# Revue individuelle — lots 5 et 6','','Chaque phrase indique le motif demandé et une limite. Il s’agit de consignes et d’analyses statiques, pas de rendus observés. Les palettes du fil et les auras sont détaillées dans le CSV.','']
for lot in (5,6):
 lines += [f'## Lot {lot}','']
 for r in rows:
  if r['lot']==lot:lines.append(f"- **{r['enchantement']}** : {r['choix'].rstrip('.')} ; limite : {r['limite'][0].lower()+r['limite'][1:]}")
 lines.append('')
lines+=['## Auras','','Chaque description ci-dessous est une intention de génération : la découpe et les masques conservés peuvent n’en laisser que des fragments.','']
for r in rows:
 if r['niveaux_aura']:lines.append(f"- **{r['enchantement']}** : {r['aura']} Niveaux : {r['niveaux_aura']}.")
(out/'REVUE_60.md').write_text('\n'.join(lines)+'\n')
index={'parties':parts,'stats':dict(stats),'niveaux':sum(len(e['levels']) for e in inv.values()),'enchantements_aura':len(AURAS),'niveaux_aura':sum(len(e['aura']) for e in inv.values())};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 5 et 6 — motifs et couleurs revus

Quatre workflows à importer séparément. Les 60 enchantements et les 167 niveaux fournis sont conservés. `REVUE_60.md` décrit les 60 motifs et leurs limites ; le CSV donne aussi chaque fil, contraste nominal, aura et niveaux actifs.

Les 57 générateurs de motifs sont réécrits avec une composition simple et épaisse. Les 3 familles d’amélioration gardent chacune leur générateur partagé. Les sept cœurs élémentaires, auparavant séparés, reçoivent un **même prompt de cœur** et leurs générateurs individuels gardent les mêmes réglages et graine ; ce n’est pas un unique sprite connecté en commun et le résultat effectif peut varier. Un masque GLSL ajoute ensuite leur petit signe coloré dans le cœur généré ; il ne s’affiche que là où ce cœur possède de l’alpha et peut être masqué par le ruban. Ces signes ont une résolution finale potentiellement insuffisante.

Les satellites secondaires sont retirés de la composition visible, mais leurs nœuds restent raccordés et peuvent coûter une génération. Les 23 prompts d’aura actifs sont individualisés ; seules les instructions de génération changent : masques, portée, opacité, seuils et niveaux d’activation restent identiques. **Les shaders existants limitent la plupart des auras à quelques pixels autour du livre et selon le masque bleu : les rayons et formes demandés peuvent donc être coupés, imperceptibles ou différents.** La progression préexistante est en opacité, pas nécessairement en étendue. Les ombres, y compris sur le ruban, sont conservées.

55 fils ont été recolorés selon le thème ; 5 restent inchangés. Les rapports du CSV utilisent les couleurs sRGB nominales avant ombres, masques, transparence et projection ; ce ne sont pas des mesures de contraste à l’écran et ils ne garantissent pas la lisibilité ni le respect d’une norme WCAG pour un rendu d’icône.

## Images à associer aux LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds : les anciens noms hachés peuvent ne pas correspondre à votre session. `couverture_aplatie_64_estimee.png` est une référence non requise.

## Parties

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
'''
for p in parts:readme+=f"| `{p['file']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='''
**Aucun rendu RD Flow, shader GPU, job Cloud ni test en jeu n’a été exécuté.** La qualité réelle, le bon suivi des prompts, la lisibilité des signes, le contraste sur fond réel et l’apparence des auras restent à vérifier. Tester quelques familles et niveaux avant un lancement complet ; si les auras restent illisibles, leur découpe devra être revue après observation de vrais rendus.
'''
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/'rdflow_lots_05_06_symboles_precis.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False));print('ZIP',archive.stat().st_size)
