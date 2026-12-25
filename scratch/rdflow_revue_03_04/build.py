#!/usr/bin/env python3
"""Review RDFlow lots 3–4; prompts are intentions, not observed renders."""
from pathlib import Path
import collections,csv,json,re,shutil,zipfile
from designs import ICONS,AURAS
src=Path('source');out=Path('deliverables/rdflow_revue_lots_03_04');out.mkdir(parents=True,exist_ok=True)
plan={e['index']:e for e in json.load(open('plan.json'))['records'][60:120]};assert set(plan)==set(range(61,121))
oldcsv={int(r['index']):r for r in csv.DictReader((src/'REVUE_330.csv').open(encoding='utf8',newline=''))}
paths=sorted(src.glob('lot_0[34]/*.json'));assert len(paths)==5
wf={p:json.loads(p.read_text()) for p in paths};inventory={}
def prev(n,key,ns,ls):
 i=next(x for x in n['inputs'] if x['name']==key);return ns[ls[i['link']][1]] if i.get('link') is not None else None
for p,w in wf.items():
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 for n in w['nodes']:
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));e=inventory.setdefault(ix,{'levels':set(),'aura_levels':set()});assert lv not in e['levels'];e['levels'].add(lv)
  final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls)
  for role,port in [('main','images.image1'),('minor','images.image2')]:
   gen=prev(prev(book,port,ns,ls),'images.image0',ns,ls);key=(p,gen['id']);assert e.setdefault(role,key)==key
  for role,port in [('cover','ints.u_int0'),('band','ints.u_int1')]:
   v=prev(book,port,ns,ls)['widgets_values'][0];assert e.setdefault(role,v)==v
  m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);assert m
  if int(m.group(1)):
   e['aura_levels'].add(lv);gen=prev(final,'images.image1',ns,ls);assert e.setdefault('aura',(p,gen['id']))==(p,gen['id'])
assert set(inventory)==set(plan)
for ix,e in inventory.items():assert e['levels']==set(range(1,plan[ix]['declared_max']+1)),(ix,e['levels'],plan[ix]['declared_max'])
groups=collections.defaultdict(list)
for ix,e in inventory.items():groups[e['main']].append(ix)
assert sorted(v for v in groups.values() if len(v)>1)==[[89,90],[91,92]]
assert inventory[89]['minor']==inventory[90]['minor'] and inventory[91]['minor']==inventory[92]['minor']
assert set(AURAS)=={ix for ix,e in inventory.items() if e['aura_levels']}
# The shared family prompt is changed once for both members.
icon_lookup={inventory[ix]['main']:ix for ix in ICONS};minor_lookup={inventory[ix]['minor']:ix for ix in ICONS};assert len(icon_lookup)==len(minor_lookup)==len(ICONS)
aura_lookup={inventory[ix]['aura']:ix for ix in AURAS}
cover_changes={82:('#79343A','#F2B8B8'),86:('#394F70','#F3D577'),104:('#544C68','#F3CF80'),112:('#644632','#B7D18B')}
def caption(subject,minor=False):
 return ('One '+('small, clear' if minor else 'large, readable')+' 64 by 64 Minecraft pixel-art icon on a transparent background. '+subject+' '
 'Use broad square-stepped pixel clusters, a thick outline, distinct silhouettes, and simple material colors. Keep the full subject visible with margins; weapons and tools are sturdy and a little thick. '
 'Only show the objects described; no added letters, unrelated object, frame, scenery, blurry gradients, antialiasing or decorative clutter.')
def aura_caption(spec):
 return ('One 64 by 64 transparent pixel-art magical effect behind an invisible isometric book; do not draw the book. '+spec+' '
 'Keep the effect open, airy, and asymmetrical with thin tapered pixel-stepped paths and generous transparent gaps. '
 'Preserve the described direction and distinctive motion. Use the supplied palette with partially transparent pixels and fade at the tips. '
 'Leave the center open and three completely transparent pixels at every edge; fade gradually before the edges. '
 'No background, tile, square frame, continuous border, opaque blob, goo, drip, generic ring, unnecessary objects, text, blur or antialiasing.')
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
def free_aura(old):
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)\{',old);assert m
 if not int(m.group(1)):return old,False
 assert 'coverLight+0.26' in old and 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in old
 new,k=re.subn(r'  int dist=distanceBook\(xy\);\n  if\(dist>0 && dist<=\d+ && \(masks\.b>0\.5 \|\| dist==1\)\)\{','  if(true){',old,count=1);assert k==1
 new,k=re.subn(r'   float reach=float\(\d+\+1-dist\)/float\(\d+\+1\);\n   float reachFade=smoothstep\(0\.0,1\.0,reach\);\n','',new,count=1);assert k==1
 new,k=re.subn(r'v\.a\*edgeFade\*reachFade\*','v.a*edgeFade*',new,count=1);assert k==1
 new,k=re.subn(r'int distanceBook\(ivec2 p\)\{.*?\n\}\nvoid main\(\)\{','void main(){',new,count=1,flags=re.S);assert k==1
 assert new[new.index(' if(bookAlpha>0.5)'):]==old[old.index(' if(bookAlpha>0.5)'):]
 return new,True
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
def simplify(code,limit):
 ms=list(sat_re.finditer(code))
 for m in reversed(ms[limit:]):code=code[:m.start()]+code[m.end():]
 return code,max(0,len(ms)-limit)
stats=collections.Counter();parts=[]
for p,w in wf.items():
 for n in w['nodes']:
  key=(p,n['id']);title=n.get('title','')
  if key in icon_lookup:
   ix=icon_lookup[key];update(n,'caption',caption(ICONS[ix][0]));stats['bases_icones']+=1
  elif key in minor_lookup:
   ix=minor_lookup[key];update(n,'caption',caption(ICONS[ix][1],True));stats['petits_motifs']+=1
  elif key in aura_lookup:
   ix=aura_lookup[key];pal,shape,_=AURAS[ix];update(n,'caption',aura_caption(shape));n['widgets_values'][-1]=pal;n['widgets_values_named']['palette']=pal;stats['auras']+=1
  m=re.match(r'^(\d{3})\s',title)
  if not m:continue
  ix=int(m.group(1))
  if ix not in plan:continue
  if n['type']=='PrimitiveInt' and ix in cover_changes:
   if ' — couleur couverture ' in title:n['widgets_values'][0]=int(cover_changes[ix][0][1:],16);stats['couvertures']+=1
   if ' — couleur bandeau ' in title:n['widgets_values'][0]=int(cover_changes[ix][1][1:],16);stats['rubans']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   # A second small shared leaf / crystal differentiates the stronger family member.
   code,removed=simplify(n['widgets_values'][0],2 if ix in (90,92) else 1)
   if removed:update(n,'fragment_shader',code);stats['compositions_epurees']+=1;stats['miniatures_retirees']+=removed
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   code,changed=free_aura(n['widgets_values'][0])
   if changed:update(n,'fragment_shader',code);stats['niveaux_aura']+=1
 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in w['nodes']);est=cnt['SaveImage']+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'file':str((d/p.name).relative_to(out)),'png':cnt['SaveImage'],'generators':cnt['RDFlow64Generate'],'ui_estimate':est})
assert stats['bases_icones']==stats['petits_motifs']==len(ICONS) and stats['auras']==len(AURAS)
res=out/'ressources';res.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():
 if p.is_file():shutil.copyfile(p,res/p.name)
# Every record is a one-by-one decision; no assertion that unchanged designs were rendered.
kept={
61:'L’épée qui repousse une cible demeure cohérente avec le coup puissant et le recul.',
64:'La lame et la flamme au contact restent adaptées à une frappe qui embrase.',
65:'La plaie verte reste un symbole cohérent du poison appliqué à la cible.',
67:'L’œil et la cible éclairée correspondent au marquage lumineux de la créature frappée.',
72:'Le bouclier qui arrête une flamme convient ici à une réduction des dégâts de feu.',
73:'Le poing de gantelet correspond à l’attaque à main vide renforcée.',
78:'Les deux épées croisées figurent correctement l’affrontement en un contre un.',
84:'L’épée contre un cœur plein traduit la condition de cible intacte.',
87:'L’épée imposante et dorée évoque une forte puissance de mêlée sans inventer d’effet élémentaire.',
88:'Le croc et la goutte verte identifient directement le poison au contact.',
105:'La flèche, la distance et la cible correspondent au bonus lié à l’éloignement.',
106:'Les trois flèches séparées en éventail représentent bien les projectiles supplémentaires.',
112:'La cible liée par des racines traduit le ralentissement végétal ; sa couverture passe au brun de bois.',
}
rows=[]
for ix in sorted(plan):
 e=inventory[ix];a=oldcsv[ix];familykey=89 if ix in (89,90) else 91 if ix in (91,92) else ix;choice=90 if familykey==89 else familykey
 if choice in ICONS:
  decision=ICONS[choice][2];newicon=ICONS[choice][0];status='corrigé'
  if ix==89:decision='La hache et l’arbre ont été redessinés comme base commune à Lumberjack ; un seul petit feuillage distingue visuellement le premier palier.'
  if ix==92:decision='La pioche et le minerai restent communs à Vein Miner ; deux petits cristaux évoquent le butin supplémentaire sans créer un autre sprite de base.'
 else:decision=kept[ix];newicon=a['symbole_apres'];status='conservé'
 aura=AURAS[ix][2] if ix in AURAS else 'Aucune aura dans la source ; aucune ajoutée.'
 if ix in AURAS:status='corrigé';decision=decision.rstrip('.')+' ; aura : '+aura.rstrip('.')+'.'
 if ix in cover_changes:
  status='corrigé'
  if ix!=112:decision=decision.rstrip('.')+' ; couleurs réorientées vers cet effet.'
 rows.append({'index':ix,'lot':plan[ix]['lot'],'enchantement':plan[ix]['enchantment'],'decision':status,'raison_et_correction':decision,'effet_description_ancienne':a['effet_source'],'symbole_avant':a['symbole_apres'],'symbole_revu':newicon,'couverture_avant':f"#{e['cover']:06X}",'couverture_apres':cover_changes.get(ix,(f"#{e['cover']:06X}",''))[0],'ruban_apres':cover_changes.get(ix,('',f"#{e['band']:06X}"))[1],'aura':aura,'niveaux_aura':','.join(map(str,sorted(e['aura_levels']))) or 'aucun','niveaux':len(e['levels']),'maximum':plan[ix]['declared_max']})
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
lines=['# Revue individuelle — lots 3 et 4','','Les problèmes mentionnés portent sur les **prompts et graphes antérieurs**, pas sur des images vues : aucun rendu RD n’a été effectué. Les lignes « conservé » concernent le sujet du motif ; des copies de petits motifs ont été retirées quand nécessaire, et aucune lisibilité réelle n’est certifiée.','']
for lot in (3,4):
 lines += [f'## Lot {lot}','']
 for r in rows:
  if r['lot']==lot:lines.append(f"- **{r['enchantement']}** ({r['decision']}) : {r['raison_et_correction']}")
 lines.append('')
lines += ['## Points de mécanique à ne pas confondre','','- `sluggish_weakness` : le code actuellement publié empile lenteur et fatigue de minage ; il ne montre pas l’écrasement au troisième coup annoncé par l’ancienne description.','- `desperate_kill` : dans la portion de gestion des coups inspectée, le bonus se déclenche à 35 % de vie ou moins ; l’ancienne description donne un autre barème.','- `food_power_strike` : dans cette portion du code, le seuil est 18 points de faim et non une augmentation continûment proportionnelle.','- `devour` : le code comporte également un soin au coup, en plus du volet à l’élimination ; le motif montre le retour de vie.','- `sweeping_slash` : un dégât retardé de saignement est programmé pour les cibles voisines ; `sweeping_strike` leur applique une lenteur.','- `lumberjack` et `tree_felling`, ainsi que `vein_miner` et `extracting`, sont des familles déclarées dans `CustomEnchantment` : le générateur et le prompt du grand motif restent communs à chaque paire ; tailles, couleurs et nombre de petits motifs varient. Les détails d’effet restent difficiles à distinguer sur le seul emblème partagé.','- Les enchantements élémentaires 112–120 sont traités dans `ElementalEnchantEffects.onElementalHit` avec des chances de déclenchement : le dessin illustre l’effet possible, pas une activation garantie. Le code de `bloodletting_bolt` applique Wither et soigne légèrement le joueur : la goutte est une représentation du nom et non une preuve d’un système de saignement distinct.','','Ces constats sont des lectures statiques des blocs inspectés, pas des tests en jeu ; le code du mod n’a pas été modifié.','']
(out/'REVUE_60.md').write_text('\n'.join(lines))
index={'parts':parts,'stats':dict(stats),'levels_present':sum(len(e['levels']) for e in inventory.values()),'levels_declared':sum(e['declared_max'] for e in plan.values()),'updated_or_shared':sum(r['decision']=='corrigé' for r in rows)}
(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 3 et 4 — revue des symboles et auras

Importer séparément les cinq JSON des dossiers `lot_03` et `lot_04`. Dans chaque workflow, réassocier les trois LoadImage aux fichiers du dossier `ressources` :

- `01 — Livre original` → `reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `masques_pages_ombres_aura.png`.

Les noms hachés visibles dans les JSON viennent de l’ancienne session : recharger les images et sélectionner les fichiers ci-dessus dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence indicative, pas une entrée. `REVUE_60.md` décrit chaque enchantement, `REVUE_60.csv` les anciens et nouveaux briefs.

Les deux familles déclarées conservent le même générateur et prompt de base : Tree Felling / Lumberjack et Vein Miner / Extracting. Les petits motifs répétés ont été réduits à un par niveau, sauf au maximum deux pour les paliers supérieurs de ces deux familles. Les couleurs de quatre livres ont été adaptées à l’effet. Tous les niveaux déjà présents sont conservés.

Les douze auras existantes ont des directions individualisées, avec alpha et transparence aux bords ; leurs niveaux d’activation ne changent pas. Le shader ne les découpe plus en bande étroite près du livre : il conserve leur alpha hors du livre et applique un fondu sur les bords. **La distance de croissance précédente disparaît : l’opacité reste progressive selon les niveaux, pas l’étendue.** Le contraste est calculé par rapport à la couleur de couverture avant alpha et ne garantit pas un contraste perceptif après composition. Les ombres restent actives, y compris sur le ruban.

| Partie | PNG | Générateurs RD | Liens UI estimés |
|---|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {x['png']} | {x['generators']} | {x['ui_estimate']} |\n"
readme+='''
Les estimations UI ne garantissent ni le coût ni le fonctionnement Cloud. Le générateur est libre d’ignorer une partie des consignes ou de produire un fond opaque. La projection sur le livre peut cacher les petits détails. Aucune image RD, exécution GPU, Cloud ou test Minecraft n’a été réalisée ; ni la lisibilité ni l’esthétique ni le contraste réel ne sont certifiés. Essayer d’abord quelques niveaux (une aura, un symbole et une famille), puis ajuster selon les vrais rendus.
'''
(out/'LISEZ-MOI.md').write_text(readme)
zfile=out.parent/'rdflow_revue_lots_03_04.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False));print('ZIP',zfile.stat().st_size)
