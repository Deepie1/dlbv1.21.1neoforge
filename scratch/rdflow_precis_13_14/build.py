#!/usr/bin/env python3
"""Review lots 13-14, preserving shared families, without running RD or GPU."""
from pathlib import Path
import contextlib,io,runpy,json,csv,re,collections,shutil,zipfile
from designs import DESIGNS,COLORS,AURAS,OLD_MOTIFS,OLD_AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source');root=Path('deliverables');out=root/'rdflow_lots_13_14_revue_complete';out.mkdir(parents=True,exist_ok=True)
files=sorted([*src.glob('lot_13/lot_13_partie_*.json'),*src.glob('lot_14/lot_14_partie_*.json')]);wfs={str(p):json.loads(p.read_text()) for p in files}
families=()
canon=lambda i:i
assert len(files)==4 and set(inv)==set(range(361,421)) and set(DESIGNS)=={canon(i) for i in inv}
assert set(AURAS)=={i for i,e in inv.items() if e['aura']}
for f in families:assert len({inv[i]['main'] for i in f})==1 and len({inv[i]['minor'] for i in f})==1
FAMILY_CHOICES={}

lang=json.loads(Path('src/main/resources/assets/deep_lucky_block/lang/fr_fr.json').read_text())
# Static source observations supplement the language text and are not runtime tests.
CODE_NOTES={
362:'Le handler réduit toutes les 20 ticks les durées de Nausée, Cécité et Ténèbres ; le cerveau avec ses rayons est dans le motif, et ce workflow ne comporte pas d’aura active.',
363:'Le handler vérifie 200 ticks depuis le dernier coup et applique une réduction selon le niveau ; le motif montre la prévision et le temps, pas un bouclier ni un blocage total.',
371:'La conversion des soins excédentaires vers l’Absorption ne peut pas être déduite du seul dessin des deux cœurs.',
387:'Le handler programme le second coup après 10 ticks avec 15 % + 10 % par niveau ; le délai et les coefficients sont omis de l’icône.',
391:'Le handler mémorise l’agresseur pendant 100 ticks et ne donne le bonus qu’une fois contre cet agresseur.',
392:'Le handler cumule au plus cinq marques par attaquant et cible pendant 100 ticks ; le motif réduit les marques à un seul signe lisible.',
393:'Le handler exige une attaque de mêlée chargée au sol et affecte les monstres voisins ; le symbole ne montre ni charge ni rayon.',
394:'Le handler plafonne les dégâts à la vie de la cible moins 1 ; d’autres effets du jeu restent à vérifier en situation.',
395:'Le handler parcourt les blocs du même type et désactive cette excavation en étant accroupi ; l’état exact du bloc n’est pas comparé dans cette branche.',
398:'Le handler ajoute le bloc de minerai après un seuil de blocs sans minerai, sans tirage aléatoire dans cette branche ; le motif montre la recherche mais pas le gain.',
399:'Le handler consomme une graine compatible, programme la replantation au tick suivant et ne replante que si la case est encore libre.',
405:'La description indique quatre effets selon le milieu ; le petit motif n’en montre que deux pour rester lisible, l’aura les distingue séparément.',
410:'Le symbole indique le sens cible vers pêcheur ; les combinaisons avec d’autres enchantements sont à tester en jeu.',
411:'Le code applique une traction prolongée vers l’hameçon, pas une téléportation ; le motif utilise une ligne continue.',
414:'Le code ajoute des points d’expérience calculés à partir du nombre d’objets des prises, pas directement un multiplicateur du total vanilla.',
418:'Le texte français dit également la version cuite, mais le handler remplace la morue ou le saumon cru par sa version cuite dans la liste des prises ; il ne donne pas ici les deux piles.',
419:'Le handler double une prise alimentaire selon une probabilité, puis nourrit et accorde Chance si le bonus s’est déclenché.',
420:'Le handler téléporte vers la position de l’hameçon si les deux cases vérifiées sont libres, augmente l’épuisement et applique une recharge ; l’icône utilise des particules discontinues plutôt qu’un câble de traction.',
}

def clean(s):return re.sub(r'§.', '', s).replace('• ','',1)
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
def caption(layout):
 return ('Single flat Minecraft inventory pixel-art icon on a transparent 64 by 64 canvas. '+layout+' '
 'Design as if on a 16 by 16 grid with chunky square-stepped 4 by 4 pixel blocks; important strokes and tool shafts are at least two grid cells thick. '
 'The listed shapes occupy most of the canvas, with a clear margin and no cropped tips. Use clear simple material colors, a thick dark outline and at most one simple highlight per object. '
 'Keep objects distinct even when they touch. Draw only the listed shapes. No scene, extra object, decorative dots, frame, labels, tiny textures, smooth gradients, blur or antialiasing.')
def aura_caption(i):
 colors,shape,_=AURAS[i]
 return ('Create one 64 by 64 Minecraft-like pixel-art magical energy effect on a transparent canvas around the empty silhouette of an isometric closed book; do not draw the book. '
 +shape+' Palette: '+colors+'. Place energy outside the empty central book area. Use square-stepped pixels and irregular natural silhouettes with transparent gaps; let wisps and particles fade by alpha toward the outside, leaving a fully transparent margin before every canvas edge. '
 'No opaque background, hard square frame, solid ring, blur, labels, extra emblem, creature, weapon or book. The output is energy, not an icon.')
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
# Widen only existing active radius-limited shaders at low tiers. Their source alpha,
# monotonic level activation, shadow code, blue masks, contrast and edge fade remain.
def enlarge(code):
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m
 r=int(m[1]);
 if not r:return code,0
 if 'int distanceBook(' not in code:return code,0 # preserve any already-unbounded shader
 nr=max(5,r)
 if nr==r:return code,0
 changes=[(f'if(d<={r} && d<best',f'if(d<={nr} && d<best'),(f'if(dist>0 && dist<={r} &&',f'if(dist>0 && dist<={nr} &&'),(f'float reach=float({r}+1-dist)/float({r}+1);',f'float reach=float({nr}+1-dist)/float({nr}+1);')]
 for a,b in changes:
  assert code.count(a)==1,(r,a);code=code.replace(a,b)
 return code,1
main_nodes={e['main']:canon(i) for i,e in inv.items()};assert len(main_nodes)==60
aura_nodes={e['auranode']:i for i,e in inv.items() if e['aura']};assert len(aura_nodes)==58
band_nodes={};oldprompt={};oldaura={}
for i,e in inv.items():
 f,g=e['main'];w=wfs[f];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};oldprompt[i]=ns[g]['widgets_values'][0]
 if i in AURAS:oldaura[i]=ns[e['auranode'][1]]['widgets_values'][0]
 if i in COLORS:
  sv=next(n for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3])==i);b=prev(prev(sv,'images',ns,ls),'images.image0',ns,ls);bn=prev(b,'ints.u_int1',ns,ls);band_nodes[(f,bn['id'])]=i
assert len(band_nodes)==len(COLORS)==54
stats=collections.Counter();parts=[]
for f,w in wfs.items():
 p=Path(f)
 for n in w['nodes']:
  key=(f,n['id']);title=n.get('title','');m=re.match(r'^(\d{3})\s',title);ix=int(m[1]) if m else None
  if key in main_nodes:update(n,'caption',caption(DESIGNS[main_nodes[key]][0]));stats['generateurs_motif']+=1
  if key in aura_nodes:update(n,'caption',aura_caption(aura_nodes[key]));stats['generateurs_aura']+=1
  if key in band_nodes:n['widgets_values'][0]=int(COLORS[band_nodes[key]][0][1:],16);stats['fils_recolores']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   old=n['widgets_values'][0];code,num=sat_re.subn('',old)
   if num:
    stats['compositions_epurees']+=1;stats['satellites_retires']+=num;update(n,'fragment_shader',code)
    assert old[old.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):]
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title and ix in AURAS:
   code,count=enlarge(n['widgets_values'][0]);
   if count:update(n,'fragment_shader',code);stats['auras_elargies_niveaux']+=1
 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in w['nodes']);est=cnt['SaveImage']+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'fichier':str((d/p.name).relative_to(out)),'png':cnt['SaveImage'],'generateurs':cnt['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['generateurs_motif']==60 and stats['generateurs_aura']==58 and stats['fils_recolores']==54,stats
res=out/'ressources';res.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():shutil.copyfile(p,res/p.name)
rows=[]
for i,e in sorted(plan.items()):
 name=e['enchantment'];d=DESIGNS[canon(i)];choice,limit=FAMILY_CHOICES.get(i,(d[1],d[2]));old=inv[i]['band'];new=int(COLORS[i][0][1:],16) if i in COLORS else old
 mech=clean(lang.get(f'enchantment.deep_lucky_block.{name}.desc','DESCRIPTION ABSENTE'));assert mech!='DESCRIPTION ABSENTE',name
 rows.append(dict(index=i,lot=e['lot'],enchantement=name,mecanique_source=mech,note_code=CODE_NOTES.get(i,'Description de langue utilisée ; aucun écart particulier affirmé ici.'),motif_avant_resume=OLD_MOTIFS[i],motif_avant_prompt=oldprompt[i],motif_apres_prompt=caption(d[0]),choix=choice,limite=limit,base_commune=plan[canon(i)]['enchantment'],couverture=f"#{inv[i]['cover']:06X}",fil_avant=f'#{old:06X}',fil_apres=f'#{new:06X}',contraste_avant=f"{cr(inv[i]['cover'],old):.2f}",contraste_apres=f"{cr(inv[i]['cover'],new):.2f}",choix_fil=COLORS[i][1] if i in COLORS else 'fil conservé',aura_avant_resume=OLD_AURAS.get(i,'aucune aura active'),aura_avant_prompt=oldaura.get(i,'aucune aura active'),aura_apres_prompt=aura_caption(i) if i in AURAS else 'aucune aura active',aura_choix=AURAS[i][2] if i in AURAS else 'aucune aura active dans les niveaux fournis',niveaux_aura=','.join(map(str,sorted(inv[i]['aura']))),niveaux=len(inv[i]['levels'])))
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def shortprompt(s):
 # Preserve exact source prompt rather than claiming anything about rendered pixels.
 return s
lines=['# Revue complète — lots 13 et 14','','Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.','', 'Les 60 enchantements ont chacun leur générateur de motif propre dans la source. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.','']
for r in rows:
 lines += [f"## {r['index']} — {r['enchantement']}",'',f"- **Mécanique déclarée :** {r['mecanique_source']}",f"- **Contrôle du code :** {r['note_code']}",f"- **Motif précédemment demandé :** {r['motif_avant_resume']}",f"- **Motif demandé maintenant :** {r['choix']} *Consigne exacte :* {DESIGNS[canon(int(r['index']))][0]}",f"- **Limite :** {r['limite']}",f"- **Fil :** {r['fil_avant']} → {r['fil_apres']} ({r['choix_fil']}) ; couverture {r['couverture']}, contraste nominal {r['contraste_avant']} → {r['contraste_apres']}."]
 if r['niveaux_aura']:
  lines += [f"- **Aura précédemment demandée :** {r['aura_avant_resume']}",f"- **Aura demandée maintenant :** {r['aura_choix']} Niveaux actifs : {r['niveaux_aura']}."]
 else:lines += ['- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.']
 lines+=['']
(out/'REVUE_60.md').write_text('\n'.join(lines))
index={'parties':parts,'stats':dict(stats),'niveaux':sum(len(e['levels']) for e in inv.values()),'enchantements_aura':len(AURAS),'niveaux_aura':sum(len(e['aura']) for e in inv.values())};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 13 et 14 — revue complète

Quatre workflows, 60 enchantements et 171 niveaux. `REVUE_60.md` compare les consignes précédentes aux nouveaux motifs et auras, les fils et les limites ; le CSV contient les prompts exacts avant/après. Les motifs décrivent le sujet dans l’icône, indépendamment de l’aura autour du livre. Ce sont des consignes, pas des images observées.

Mental Clarity demande un cerveau rose avec quatre rayons directement dans l’icône et conserve l’absence d’aura active. Foresight demande un œil et une horloge, sans bouclier, croix ou coulure. Les 60 générateurs de motifs restent individuels comme dans la source ; 58 auras et 54 fils sont retravaillés. Les niveaux d’activation sont inchangés.

Les auras actives de ces lots étaient déjà sans limite de distance : leurs shaders sont conservés intégralement, pas rétrécis ni élargis. Les ombres y compris sur le ruban, le fondu avant les bords et l’ajustement du contraste RGB avant alpha sont conservés, sans garantie perceptive après transparence. Les rapports de contraste des fils sont nominaux avant ombres et projection. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent entraîner un coût RD. Les modèles peuvent ignorer les prompts ou fournir un alpha opaque ; les palettes effectives peuvent être modifiées par les paramètres de teinte des niveaux.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
''' 
for p in parts:readme+=f"| `{p['fichier']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='\n**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité Mental Clarity, Foresight, les motifs de pêche et les auras à bas et haut niveaux avant un lancement complet.\n'
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/(out.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False),'ZIP',archive.stat().st_size)
