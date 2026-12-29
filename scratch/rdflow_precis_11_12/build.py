#!/usr/bin/env python3
"""Review lots 11-12, preserving shared families, without running RD or GPU."""
from pathlib import Path
import contextlib,io,runpy,json,csv,re,collections,shutil,zipfile
from designs import DESIGNS,COLORS,AURAS,OLD_MOTIFS,OLD_AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source');root=Path('deliverables');out=root/'rdflow_lots_11_12_revue_complete';out.mkdir(parents=True,exist_ok=True)
files=sorted([*src.glob('lot_11/lot_11_partie_*.json'),*src.glob('lot_12/lot_12_partie_*.json')]);wfs={str(p):json.loads(p.read_text()) for p in files}
families=((325,326,327),(337,338),(357,358))
canon=lambda i:{326:325,327:325,338:337,358:357}.get(i,i)
assert len(files)==4 and set(inv)==set(range(301,361)) and set(DESIGNS)=={canon(i) for i in inv}
assert set(AURAS)=={i for i,e in inv.items() if e['aura']}
for f in families:assert len({inv[i]['main'] for i in f})==1 and len({inv[i]['minor'] for i in f})==1
FAMILY_CHOICES={
326:('Même épée et impact que le critique mineur : couleurs, taille et aura distinguent ce palier.', 'Le pourcentage propre n’est pas visible sur la base commune.'),
327:('Même épée et impact que les deux amplificateurs critiques : taille accrue et aura électrique différencient le palier surcadencé.', 'L’intensité exacte et son coût éventuel ne sont pas dessinés.'),
338:('Même pelle et bloc de terre que la tranchée utilitaire ; couleurs, taille et aura différencient la version universelle.', 'Les dimensions 3×3×3 ne sont pas dessinées sur la base commune.'),
358:('Même botte et marches que Grand Pas ; taille, couleurs et courant d’ascension différencient Pas de Géant.', 'La hauteur selon le niveau et l’immunité aux chutes ne sont pas chiffrées.')}

lang=json.loads(Path('src/main/resources/assets/deep_lucky_block/lang/fr_fr.json').read_text())
# Static source observations supplement the language text and are not runtime tests.
CODE_NOTES={
302:'Le code applique un bonus de déplacement sous une luminosité d’au moins 10 et protège les cultures du piétinement ; les deux effets ne sont pas simultanément dessinés.',
316:'Le handler applique une baisse des dégâts aussi aux autres cibles, moins forte que contre les morts-vivants.',
317:'Le handler réduit les dégâts partout, plus fortement dans l’Overworld : le motif ne chiffre pas ce comportement.',
318:'Le handler réduit les dégâts partout, plus fortement dans le Nether : le motif ne chiffre pas ce comportement.',
319:'Le handler réduit les dégâts partout, plus fortement dans l’End : le motif ne chiffre pas ce comportement.',
320:'Le code réduit les dégâts selon la durabilité perdue et use aussi l’arme au coup.',
322:'Le code teste une faim à 6 ou moins OU un souffle inférieur à 300 ; seul le pilon est dessiné.',
323:'Le modificateur applique -0,45 bloc de portée aux entités et aux blocs et retire aussi 1 dégât par niveau, non signalé dans la description.',
324:'Le critique concentré nécessite accroupissement et attaque suffisamment chargée ; ce dernier état est omis du motif.',
325:'Le handler ajoute 12 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.',
326:'Le handler ajoute 25 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.',
327:'Le handler ajoute 75 % par niveau au multiplicateur de critique applicable ; pas de taux critique automatique.',
329:'Le handler multiplie les dégâts du coup ; le dessin ne prouve pas une attaque de zone.',
332:'Le handler ne récolte que les cultures mûres et replante ; le motif ne montre pas la replantation.',
333:'Le code épargne explicitement les blocs de gazon ; le motif ne peut pas montrer toutes les plantes concernées.',
334:'Le handler ne donne un œuf que pour les zombies, squelettes et creepers, malgré la formulation générale ; il vérifie la houe et limite la probabilité à 10 %.',
335:'Le handler retire 40 % des PV maximaux du porteur si sa vie dépasse ce seuil ; les dégâts ajoutés dépendent des PV maximaux de la cible.',
336:'Le seuil est 10 % + 5 % par niveau ; les cibles ayant au moins 100 PV maximaux reçoivent des dégâts supplémentaires au lieu de la branche d’exécution directe.',
337:'Le code parcourt une nappe 3×1×3 pour l’utilitaire et un volume 3×3×3 pour l’universelle, malgré un commentaire ancien différent ; les deux gardent volontairement leur même motif de base.',
338:'Le code parcourt une nappe 3×1×3 pour l’utilitaire et un volume 3×3×3 pour l’universelle, malgré un commentaire ancien différent ; les deux gardent volontairement leur même motif de base.',
341:'Le code compte les minerais même sans Étoile du Nether ; la tenir permet en plus d’afficher le minerai le plus proche. Le motif ne montre ni le clic ni le délai.',
343:'Le handler annule les dégâts pendant l’utilisation d’un aliment ou d’une potion ; le motif ne montre que l’aliment.',
344:'Le handler ne transfère ici que poison, Wither et faiblesse, selon une probabilité ; la portée du symbole générique est donc limitée.',
348:'Le coup consomme l’invisibilité et bénéficie aussi d’un bonus séparé contre une cible lumineuse ; cette seconde condition n’est pas dessinée.',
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
main_nodes={e['main']:canon(i) for i,e in inv.items()};assert len(main_nodes)==56
aura_nodes={e['auranode']:i for i,e in inv.items() if e['aura']};assert len(aura_nodes)==56
band_nodes={};oldprompt={};oldaura={}
for i,e in inv.items():
 f,g=e['main'];w=wfs[f];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};oldprompt[i]=ns[g]['widgets_values'][0]
 if i in AURAS:oldaura[i]=ns[e['auranode'][1]]['widgets_values'][0]
 if i in COLORS:
  sv=next(n for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3])==i);b=prev(prev(sv,'images',ns,ls),'images.image0',ns,ls);bn=prev(b,'ints.u_int1',ns,ls);band_nodes[(f,bn['id'])]=i
assert len(band_nodes)==len(COLORS)==44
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
assert stats['generateurs_motif']==56 and stats['generateurs_aura']==56 and stats['fils_recolores']==44,stats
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
lines=['# Revue complète — lots 11 et 12','','Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.','', 'Les trois familles de la source gardent leur générateur de base commun ; leurs variations restent individuelles. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.','']
for r in rows:
 lines += [f"## {r['index']} — {r['enchantement']}",'',f"- **Mécanique déclarée :** {r['mecanique_source']}",f"- **Contrôle du code :** {r['note_code']}",f"- **Motif précédemment demandé :** {r['motif_avant_resume']}",f"- **Motif demandé maintenant :** {r['choix']} *Consigne exacte :* {DESIGNS[canon(int(r['index']))][0]}",f"- **Limite :** {r['limite']}",f"- **Fil :** {r['fil_avant']} → {r['fil_apres']} ({r['choix_fil']}) ; couverture {r['couverture']}, contraste nominal {r['contraste_avant']} → {r['contraste_apres']}."]
 if r['niveaux_aura']:
  lines += [f"- **Aura précédemment demandée :** {r['aura_avant_resume']}",f"- **Aura demandée maintenant :** {r['aura_choix']} Niveaux actifs : {r['niveaux_aura']}."]
 else:lines += ['- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.']
 lines+=['']
(out/'REVUE_60.md').write_text('\n'.join(lines))
index={'parties':parts,'stats':dict(stats),'niveaux':sum(len(e['levels']) for e in inv.values()),'enchantements_aura':len(AURAS),'niveaux_aura':sum(len(e['aura']) for e in inv.values())};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 11 et 12 — revue complète

Quatre workflows, 60 enchantements, 163 niveaux. `REVUE_60.md` compare les consignes précédentes aux nouveaux motifs et auras, les changements de fil et les limites ; le CSV contient les prompts complets. Les motifs décrivent le sujet dans l’icône elle-même, indépendamment de l’aura autour du livre. Ce sont des consignes, pas des images observées.

Trois familles conservent leur générateur commun : les trois amplificateurs critiques, les deux tranchées et les deux pas. Variantes de taille, couleur, niveaux et effets restent séparées. 56 motifs et 56 auras ont été réécrits ; 44 fils ont été recolorés. Les contrastes sRGB du fil sont nominaux avant ombres et projection.

Les niveaux d’aura actifs du lot 11 ont une portée minimale portée à 5 pixels si elle était inférieure, sans changer l’activation. La portée reste bornée à 5–8 pixels et le masque bleu peut encore couper les formes ; le recalcul du fondu radial peut changer l’opacité finale. Les auras actives du lot 12 étaient déjà sans limite de distance : leur shader n’a pas été rétréci ni élargi. Les ombres, y compris sur le ruban, sont conservées. Le fondu vers les bords et l’ajustement de contraste sur RGB avant alpha sont conservés, sans garantie perceptive après transparence. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent entraîner un coût RD. Les modèles peuvent ignorer les prompts ou fournir un alpha opaque.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
''' 
for p in parts:readme+=f"| `{p['fichier']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='\n**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité les trois familles et les auras à bas et haut niveaux avant un lancement complet.\n'
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/(out.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False),'ZIP',archive.stat().st_size)
