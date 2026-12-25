#!/usr/bin/env python3
"""Review each semantic subject while retaining graph families and generated-level coverage."""
from pathlib import Path
import collections,csv,json,re,shutil,zipfile
from designs import ICONS,REVIEW,AURA,AURA_FR
root=Path('deliverables');src=root/'rdflow_lots_01_11_revue';out=root/'rdflow_lots_01_02_revue_symboles';out.mkdir(exist_ok=True)
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:60];byix={e['index']:e for e in plan};assert set(byix)==set(range(1,61))==set(REVIEW)
with (src/'REVUE_330.csv').open(encoding='utf8',newline='') as f:oldcsv={int(x['index']):x for x in csv.DictReader(f)}
paths=sorted(src.glob('lot_0[12]/*.json'));assert len(paths)==7
inventory={i:{'levels':set(),'aura_levels':set()} for i in byix};workflows={}
def prev(n,key,ns,ls):
 p=next((p for p in n.get('inputs',[]) if p['name']==key),None);return ns[ls[p['link']][1]] if p and p.get('link') is not None else None
for p in paths:
 w=json.loads(p.read_text());workflows[p]=w;ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 for n in w['nodes']:
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);e=inventory[ix];lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));assert lv not in e['levels'];e['levels'].add(lv)
  final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls);assert final and book
  main=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);minor=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  assert main['type']==minor['type']=='RDFlow64Generate'
  mk=(str(p),main['id']);sk=(str(p),minor['id']);assert e.setdefault('main',mk)==mk and e.setdefault('minor',sk)==sk
  cover=prev(book,'ints.u_int0',ns,ls);band=prev(book,'ints.u_int1',ns,ls);assert cover and band
  assert e.setdefault('old_cover',cover['widgets_values'][0])==cover['widgets_values'][0]
  assert e.setdefault('old_band',band['widgets_values'][0])==band['widgets_values'][0]
  code=final['widgets_values'][0];m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m
  if int(m.group(1)):
   e['aura_levels'].add(lv);g=prev(final,'images.image1',ns,ls);assert g['type']=='RDFlow64Generate'
   ak=(str(p),g['id']);assert e.setdefault('aura',ak)==ak
main_groups=collections.defaultdict(list);minor_groups=collections.defaultdict(list)
for ix,e in inventory.items():main_groups[e['main']].append(ix);minor_groups[e['minor']].append(ix)
canon={ix:min(ids) for ids in main_groups.values() for ix in ids}
assert set(ICONS)=={min(v) for v in main_groups.values()}
assert {frozenset(x) for x in main_groups.values()}=={frozenset(x) for x in minor_groups.values()}
assert set(AURA)=={i for i,e in inventory.items() if e['aura_levels']}
assert sum(len(e['levels']) for e in inventory.values())==321
expected={(18,25),(19,15),(20,20),(21,100)}
assert {(i,byix[i]['declared_max']) for i,e in inventory.items() if len(e['levels'])!=byix[i]['declared_max']}==expected

# These are prompts, not guarantees of what the RD model will render.
def icon_caption(subject):
 return ('One clear Minecraft-style 64 by 64 pixel-art icon on a transparent background. '+subject+' '
  'The principal subject is large and unmistakable, with a complete silhouette and only the elements explicitly described. '
  'Use thick square-stepped outlines, coherent broad material planes and natural subject colors. Keep important shapes separate and the full icon in frame. '
  'Do not invent unrelated objects, crosses, letters, borders, weapons or background scenery. No blur, antialiasing or scattered decorative noise.')
def minor_caption(subject):
 return ('One small readable Minecraft pixel-art symbol on a transparent 64 by 64 canvas. '+subject+' '
  'Keep this single symbol broad and complete, using thick square-stepped outlines and clear material colors. No extra object, text, frame, scene, blur or noise.')
def aura_caption(spec):
 return ('One transparent 64 by 64 Minecraft-style magical energy aura, designed behind an isometric book, without drawing the book. '+spec+' '
  'The energy must remain organic, open and specific to this effect, not a frame, solid rectangle, medical cross, physical object or generic circular halo. '
  'Use fine pixel-stepped wisps or tapered rays, layered transparent pixels and translucent transitions while keeping crisp pixel art. '
  'Leave the center open and keep all four canvas edges fully transparent; fade out gently before reaching the edges. '
  'No opaque background, writing, square tile border, unrequested particles, antialiasing, blur or unrelated element.')
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:
  assert key in n['widgets_values_named'];n['widgets_values_named'][key]=value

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
def simplify_satellites(code):
 matches=list(sat_re.finditer(code))
 if len(matches)<=1:return code,0
 # Keep the first purposeful small motif; main logo and its shadow stay intact.
 for m in reversed(matches[1:]):code=code[:m.start()]+code[m.end():]
 return code,len(matches)-1
main_lookup={key:min(ids) for key,ids in main_groups.items()};minor_lookup={key:min(ids) for key,ids in minor_groups.items()}
aura_lookup={e['aura']:ix for ix,e in inventory.items() if e.get('aura')};assert len(aura_lookup)==27
stats=collections.Counter();index=[]
for p,w in workflows.items():
 for n in w['nodes']:
  title=n.get('title','');key=(str(p),n['id'])
  if key in main_lookup:
   ix=main_lookup[key];assert n['type']=='RDFlow64Generate';update(n,'caption',icon_caption(ICONS[ix][0]));stats['logos']+=1
  elif key in minor_lookup:
   ix=minor_lookup[key];assert n['type']=='RDFlow64Generate';update(n,'caption',minor_caption(ICONS[ix][1]));stats['petits_sprites']+=1
  elif key in aura_lookup:
   ix=aura_lookup[key];palette,shape=AURA[ix];assert n['type']=='RDFlow64Generate';update(n,'caption',aura_caption(shape));n['widgets_values'][-1]=', '.join(palette);n['widgets_values_named']['palette']=', '.join(palette);stats['auras']+=1
  m=re.match(r'^(\d{3})\s',title)
  if not m or int(m.group(1)) not in REVIEW:continue
  ix=int(m.group(1));d=REVIEW[ix]
  if n['type']=='PrimitiveInt':
   if ' — couleur couverture ' in title:n['widgets_values'][0]=int(d['cover'][1:],16);stats['couvertures']+=1
   elif ' — couleur bandeau ' in title:n['widgets_values'][0]=int(d['band'][1:],16);stats['rubans']+=1
   elif ix==37 and ' — couleur motif ' in title:n['widgets_values'][0]=int('B9A9C7',16);stats['corrections_teinte']+=1
  elif n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   code,count=simplify_satellites(n['widgets_values'][0])
   if count:update(n,'fragment_shader',code);stats['compositions_simplifiees']+=1;stats['copies_supprimees']+=count
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   code,changed=free_aura(n['widgets_values'][0])
   if changed:update(n,'fragment_shader',code);stats['compositions_aura']+=1
 lot=int(p.parent.name[-2:]);d=out/f'lot_{lot:02d}';d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 c=collections.Counter(n['type'] for n in w['nodes']);est=c['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 index.append({'lot':lot,'file':f'lot_{lot:02d}/{p.name}','png':c['SaveImage'],'generators':c['RDFlow64Generate'],'ui_estimate':est})
assert stats['logos']==stats['petits_sprites']==42 and stats['auras']==27 and stats['couvertures']==stats['rubans']==60 and stats['compositions_aura']==89,stats
resources=out/'ressources';resources.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():
 if p.is_file():shutil.copyfile(p,resources/p.name)

with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.writer(f);wr.writerow(['index','lot','enchantement','effet_source','ancien_symbole','symbole_revu','raison_individuelle','base_partagee','couverture_avant','couverture_revue','ruban_revu','aura_revue','niveaux_aura','niveaux_livres','maximum_declare'])
 for ix in sorted(byix):
  e=byix[ix];v=inventory[ix];d=REVIEW[ix];a=oldcsv[ix]
  wr.writerow([ix,e['lot'],e['enchantment'],a['effet_source'],a['symbole_apres'],ICONS[canon[ix]][0],d['reason'],byix[canon[ix]]['enchantment'],f"#{v['old_cover']:06X}",d['cover'],d['band'],AURA_FR.get(ix,'Aucune aura existante ; non ajoutée.'),','.join(map(str,sorted(v['aura_levels']))) or 'aucun',len(v['levels']),e['declared_max']])
lines=['# Revue des 60 enchantements — lots 1 et 2','','L’effet vient des descriptions de langue ou de ClientTranslationInjector ; les descriptions d’icônes sont des intentions de génération, pas des images vérifiées. Les familles réutilisent exactement le même générateur et le même prompt de base.','', '| # | Enchantement | Choix et raison | Aura existante revue |', '|---:|---|---|---|']
for ix in sorted(byix):lines.append(f"| {ix:03d} | `{byix[ix]['enchantment']}` | {REVIEW[ix]['reason']} | {AURA_FR.get(ix,'Aucune aura dans le workflow source.')} |")
lines+=['','**Beheading :** la position de la tête est un symbole du nom ; le code ne demande pas de viser la tête. **Blood Transfusion :** le cœur va vers la cible soignée, contrairement aux trois paliers de vol de vie où il revient au porteur.','', '**Limite :** quatre Sharpness restent incomplets dans la source : Advanced 10/25, Ultra 10/15, Extreme 10/20 et Supreme 10/100. Cette revue n’ajoute pas les 120 niveaux manquants.','']
(out/'REVUE_60.md').write_text('\n'.join(lines))
(out/'INDEX_PARTIES.json').write_text(json.dumps({'parts':index,'stats':dict(stats),'covered':321,'declared':441,'missing':120},ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 1 et 2 — revue des emblèmes et auras

Les 7 JSON sont à importer **séparément** dans ComfyUI, à la place des anciennes parties. `REVUE_60.md` et `REVUE_60.csv` documentent l’effet et la décision pour chacun des 60 enchantements, avec les couleurs avant/après et les niveaux réellement présents.

## Ce qui change

- Les 42 bases d’emblèmes et leurs 42 petits motifs ont été réexaminés selon les mécaniques ; les membres de chaque famille conservent le même générateur et le même prompt de base. Par exemple, Blood Transfusion donne la vie à la cible ; Bloodthirst la récupère vers le porteur.
- Les 27 auras existantes ont chacune une direction d’énergie propre : filaments de vent, brume toxique, rayons sacrés, lumière coupante, sève, etc. Les enchantements sans aura restent sans aura ; les niveaux d’activation existants ne changent pas.
- Les copies répétées des petits motifs ont été limitées à une par niveau pour limiter l’encombrement. Les ombres originales restent actives, y compris sur le ruban. Les couleurs ont été revues en fonction des effets ; les boucles existantes ne changent pas.
- L’ancien shader découpait les auras dans une bande proche du livre. La révision conserve plutôt la forme et l’alpha de l’image générée hors du livre, avec trois pixels transparents aux bords. L’opacité progresse selon les niveaux mais l’ancien rayon de croissance n’est plus appliqué. Le contraste avec la couleur de base de la couverture est calculé avant alpha ; il ne garantit pas le contraste sur tous les fonds et peut éclaircir les teintes.

## Niveaux manquants

Ces fichiers contiennent **les mêmes 321 niveaux que la source**, pas les 441 niveaux déclarés : Advanced Sharpness 10/25, Ultra 10/15, Extreme 10/20 et Supreme 10/100. Les 120 niveaux manquants ne sont pas créés dans cette revue.

## Parties

| Partie | PNG prévus | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|
'''
for e in index:readme+=f"| `{e['file']}` | {e['png']} | {e['generators']} | {e['ui_estimate']} |\n"
readme+='''
Les `LoadImage` gardent les noms hachés : vérifier leur correspondance avec les images de `ressources/`. Les estimations UI ne garantissent ni le coût ni la réussite Cloud.

**Aucun rendu RD Flow, shader GPU, job Cloud ou test Minecraft réel n’a été effectué.** Les prompts et les formes d’énergie sont des intentions : le modèle peut dessiner un autre objet, perdre des détails à la projection ou donner une aura peu visible. Le contraste après alpha et l’apparence sur les fonds Minecraft restent à vérifier. Il est conseillé de tester d’abord quelques enchantements, sans lancer la totalité à l’aveugle ; les images existantes ne changent pas sans réexécution.
'''
(out/'LISEZ-MOI.md').write_text(readme)
zfile=root/'rdflow_lots_01_02_revue_symboles.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
with zipfile.ZipFile(zfile) as z:assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
print('PASS',dict(stats));print('parts',[(e['file'],e['png'],e['ui_estimate']) for e in index]);print('ZIP',zfile.stat().st_size)
