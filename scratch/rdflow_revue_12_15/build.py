#!/usr/bin/env python3
"""Recolor each book and preserve individually described aura geometry (no inference)."""
from pathlib import Path
import collections,copy,csv,json,re,shutil,uuid,zipfile
from designs import DATA,PALETTES
root=Path('deliverables');out=root/'rdflow_revue_lots_12_a_15';out.mkdir(parents=True,exist_ok=True)
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][330:449]
items={e['enchantment']:e for e in plan};ix_name={e['index']:e['enchantment'] for e in plan}
assert len(plan)==119 and set(items)==set(DATA) and len(ix_name)==119
stats=collections.Counter();index=[];old_details={};new_details={}
for lot in range(12,16):
 source=root/f'rdflow_lot_{lot:02d}';target=out/f'lot_{lot:02d}';target.mkdir(exist_ok=True)
 f=source/('DETAILS_29.json' if lot==15 else 'DETAILS_30.json')
 for e in json.loads(f.read_text()):old_details[e['enchantment']]=e
paths=[]
for lot in range(12,16):paths.extend(sorted((root/f'rdflow_lot_{lot:02d}').glob(f'lot_{lot:02d}_partie_*.json')))
assert len(paths)==8

def caption(shape):
 return ('Create one native 64 by 64 Minecraft-style pixel-art effect on a transparent canvas, intended to appear behind an isometric book. '
         +shape+' Respect the specified placement, topology, direction and count: do not substitute a circular halo, generic rays, repetitive border or another element. '
         'Keep a transparent center for the book. Place important separate shapes in the visible space around it, not on the canvas boundary. '
         'Crisp square-stepped pixels, broad legible components, natural material and effect colors from the supplied palette. '
         'Fade alpha gently to complete transparency before all four edges. No background, frame, lettering, extra book, blurred pixels or antialiasing.')

def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:
  assert key in n['widgets_values_named'],(n['title'],key)
  n['widgets_values_named'][key]=value

def shader_freeshape(old):
 # Retain the actual generated alpha, level opacity, color contrast and original book shadows.
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)\{',old);assert m
 radius=int(m.group(1))
 if not radius:return old,False
 assert 'coverLight+0.26' in old and 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in old
 new,num=re.subn(r'  int dist=distanceBook\(xy\);\n  if\(dist>0 && dist<=\d+ && \(masks\.b>0\.5 \|\| dist==1\)\)\{','  if(true){',old,count=1);assert num==1
 new,num=re.subn(r'   float reach=float\(\d+\+1-dist\)/float\(\d+\+1\);\n   float reachFade=smoothstep\(0\.0,1\.0,reach\);\n','',new,count=1);assert num==1
 new,num=re.subn(r'v\.a\*edgeFade\*reachFade\*','v.a*edgeFade*',new,count=1);assert num==1
 new,num=re.subn(r'int distanceBook\(ivec2 p\)\{.*?\n\}\nvoid main\(\)\{','void main(){',new,count=1,flags=re.S);assert num==1
 assert 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in new and 'castShadow.g<0.5' not in new
 assert 'distanceBook(' not in new and 'masks.b>0.5' not in new and 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in new
 return new,True

def revise_workflow(w,allowed):
 for n in w['nodes']:
  title=n.get('title','');m=re.match(r'^(\d{3})\s',title)
  if not m:continue
  ix=int(m.group(1))
  if ix not in allowed:continue
  d=allowed[ix]
  if n['type']=='PrimitiveInt':
   if ' — couleur couverture ' in title:n['widgets_values'][0]=int(d['cover'][1:],16);stats['cover']+=1
   elif ' — couleur bandeau ' in title:n['widgets_values'][0]=int(d['ribbon'][1:],16);stats['band']+=1
   elif ' — couleur motif ' in title:n['widgets_values'][0]=int(d['ribbon'][1:],16);stats['family_tint']+=1
  elif n['type']=='RDFlow64Generate' and ' — sprite aura ' in title:
   assert d['shape'];update(n,'caption',caption(d['shape']));n['widgets_values'][-1]=', '.join(d['palette'])
   assert 'palette' in n['widgets_values_named'];n['widgets_values_named']['palette']=', '.join(d['palette']);stats['aura_prompt']+=1
  elif n['type']=='RDFlow64Generate' and ix==229 and ' — sprite motif ' in title:
   old=n['widgets_values'][0];assert 'dark green-blue outline' in old
   update(n,'caption',old.replace('dark green-blue outline','deep royal purple outline'));stats['king_motif']+=1
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   s,changed=shader_freeshape(n['widgets_values'][0])
   if changed:update(n,'fragment_shader',s);stats['aura_shader']+=1
 return w

def estimate(w):
 return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(p['name'].startswith('images.image') and p.get('link') is not None for p in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
for path in paths:
 lot=int(path.parent.name[-2:]);w=json.loads(path.read_text());names={int(n['title'][:3]) for n in w['nodes'] if n['type']=='SaveImage'}
 allowed={i:DATA[ix_name[i]] for i in names};revise_workflow(w,allowed)
 est=estimate(w);assert est<=850
 dest=out/f'lot_{lot:02d}'/path.name;dest.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 types=collections.Counter(n['type'] for n in w['nodes'])
 index.append({'lot':lot,'file':f'lot_{lot:02d}/{path.name}','enchantments':[ix_name[i] for i in sorted(names)],'levels':types['SaveImage'],'generators':types['RDFlow64Generate'],'estimated_ui':est})
for name,e in old_details.items():
 d=DATA[name];new=copy.deepcopy(e);new['palette'][0]=d['cover'];new['band']=d['ribbon']
 if name in ('utility_trench','universal_trench','big_step','giant_step'):new['motif_tint']=d['ribbon']
 if d['shape']:
  new['aura_palette']=d['palette'];new['aura_prompt']=caption(d['shape']);new['aura_extent']='forme du sprite conservée ; fondu de bord ; progression par opacité'
  new.pop('aura_radii',None)
 new['revised_reason']=d['reason'];new['revised_aura_shape']=d['shape'];new_details[name]=new
for lot in range(12,16):
 arr=[new_details[e['enchantment']] for e in plan if e['lot']==lot];(out/f'lot_{lot:02d}'/f'DETAILS_{len(arr)}.json').write_text(json.dumps(arr,ensure_ascii=False,indent=2)+'\n')
assert stats['cover']==stats['band']==119 and stats['aura_prompt']==115,stats

# King appears in lot 8; keep the full part for replacement AND a single-book closure for a cheap targeted rerun.
king={'cover':'#542278','ribbon':'#F4D05A','palette':['#B17D12','#F8D34D','#FFF1B5'],
      'shape':'A wide open gold royal banner rises only on the left, ending in three square crown points. On the right two pale healing crosses float at different heights toward a single allied silhouette; short gold rays link each cross to that ally. The bottom remains clear; do not use green or draw a full halo.'}
source=root/'rdflow_lots_01_11_revue/lot_08/lot_08_partie_01.json';kw=revise_workflow(json.loads(source.read_text()),{229:king})
kdir=out/'correctif_king_lot_08';kdir.mkdir(exist_ok=True)
(kdir/'lot_08_partie_01_king_corrige.json').write_text(json.dumps(kw,ensure_ascii=False,indent=2)+'\n')
ns={n['id']:n for n in kw['nodes']};ls={l[0]:l for l in kw['links']};saves=[n['id'] for n in kw['nodes'] if n['type']=='SaveImage' and n['title'].startswith('229 king ')]
assert len(saves)==5;keep=set(saves);stack=list(saves)
while stack:
 n=ns[stack.pop()]
 for i in n.get('inputs',[]):
  if i.get('link') is not None:
   origin=ls[i['link']][1]
   if origin not in keep:keep.add(origin);stack.append(origin)
links=[l for l in kw['links'] if l[1] in keep and l[3] in keep];lids={l[0] for l in links};nn=[]
for n in kw['nodes']:
 if n['id'] not in keep:continue
 n=copy.deepcopy(n)
 for o in n.get('outputs',[]):
  if o.get('links') is not None:o['links']=[l for l in o['links'] if l in lids]
 nn.append(n)
solo=copy.deepcopy(kw);solo.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'king-royal-revision-229')),nodes=nn,links=links,last_node_id=max(keep),last_link_id=max(lids),groups=[g for g in kw.get('groups',[]) if g.get('id')==229])
(kdir/'king_seul_05_niveaux.json').write_text(json.dumps(solo,ensure_ascii=False,indent=2)+'\n')
assert estimate(solo)<=850 and estimate(kw)<=850
assets=['reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','couverture_aplatie_64_estimee.png'];r=out/'ressources';r.mkdir(exist_ok=True)
for name in assets:
 src=root/'rdflow_lot_12'/name
 assert all((root/f'rdflow_lot_{lot:02d}'/name).read_bytes()==src.read_bytes() for lot in range(12,16))
 shutil.copyfile(src,r/name)
# A factual, one-row-per-entry audit: actual new graph values, paired with previous settings and specific rationale.
with (out/'REVUE_119.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.writer(f);wr.writerow(['index','lot','enchantement','effet','couverture_avant','couverture_revue','ruban_avant','ruban_revu','raison_couleur','palette_aura','forme_direction','niveaux_aura'])
 for e in plan:
  name=e['enchantment'];old=old_details[name];new=new_details[name];d=DATA[name]
  wr.writerow([e['index'],e['lot'],name,old['effect_description'],old['palette'][0],d['cover'],old['band'],d['ribbon'],d['reason'],', '.join(d['palette']) if d['shape'] else 'aucune','aucune aura : désactivée dans la version source' if not d['shape'] else d['shape'],','.join(map(str,new['aura_levels'])) or 'aucun'])
(out/'INDEX_PARTIES.json').write_text(json.dumps({'parts':index,'king_complete_estimate':estimate(kw),'king_only_estimate':estimate(solo),'stats':dict(stats)},ensure_ascii=False,indent=2)+'\n')
readme='''# Révision des lots 12 à 15 et correction King

Les 8 JSON des lots 12–15 remplacent leurs anciennes versions : les importer séparément. La révision couvre **119 enchantements et 339 niveaux prévus**. `REVUE_119.csv` présente pour chacun l’effet, les couleurs avant/après, la justification et la forme/direction d’aura retenue. 115 auras possèdent une direction et une palette spécifiques ; les quatre qui n’avaient pas d’aura restent sans aura, elles ne sont pas ajoutées arbitrairement. Les niveaux d’activation restent identiques.

## Pourquoi le rendu pouvait se répéter

Les anciens shaders coupaient les auras dans une bande commune de rayon maximal 8 pixels au voisinage du livre ; les motifs distincts dessinés par RD Flow pouvaient ainsi être effacés ou réduits à des fragments similaires. Les shaders revus conservent la forme et l’alpha du sprite source sur la zone transparente hors du livre, sans imposer cette bande ni injecter de motif. Le fondu conserve trois pixels entièrement transparents au bord. L’intensité suit toujours les niveaux ; contrairement à l’ancien shader, le rayon ne progresse plus : c’est surtout l’opacité qui progresse. La forme finale dépend encore de RD Flow, du masquage par le livre et de son emplacement : elle peut être invisible ou différente du prompt.

Le contraste avec la couverture de base continue d’être calculé **avant** l’alpha : il peut éclaircir les couleurs, et ne garantit pas la visibilité après composition ni contre tous les éléments du livre. Les ombres d’origine restent appliquées, notamment sur le ruban. Les familles Utility/Universal Trench et Big/Giant Step conservent leurs générateurs de motifs et sprites partagés ; leur teinte douce, taille et aura restent propres à chaque membre. Les boucles et leurs couleurs initiales dans chaque lot sont inchangées.

## King, lot 8

La couverture kaki de King a été remplacée par un violet royal `#542278` et un ruban or `#F4D05A`. La couronne et le soin restent le sujet ; l’aura est dorée, avec des croix de soin et une bannière asymétrique. `correctif_king_lot_08/king_seul_05_niveaux.json` ne régénère que King ; `lot_08_partie_01_king_corrige.json` contient toute la partie 1 du lot 8 avec cette même correction. **Choisir l’un ou l’autre**, pas les deux si seul King est nécessaire. Les autres livres du lot 8 et ceux du lot 9 n’ont pas été revus ici.

## Import, ressources et limites

Les `LoadImage` conservent leurs noms hachés ; vérifier leur correspondance avec les PNG de `ressources/` avant lancement. L’image de couverture aplatie est indicative. Les liens UI ci-dessous sont estimés et ne garantissent pas la limite ni le coût Cloud.

| Partie | Livres | PNG prévus | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for p in index:readme+=f"| `{p['file']}` | {len(p['enchantments'])} | {p['levels']} | {p['generators']} | {p['estimated_ui']} |\n"
readme+=f"\nKing seul : 5 PNG, {sum(n['type']=='RDFlow64Generate' for n in solo['nodes'])} générations RD possibles, {estimate(solo)} liens UI estimés.\n"
readme+='''
**Pas de rendu RD Flow, de shader GPU, de job Cloud ni de test en jeu effectué.** Les descriptions sont des intentions, pas une validation visuelle. Commencer par quelques livres représentatifs : la teinte finale, les formes d’auras, l’alpha Minecraft, la correspondance des ressources et le coût réel restent à vérifier. Les images déjà générées ne changent pas sans réexécution.
'''
(out/'LISEZ-MOI.md').write_text(readme)
zipname=root/'rdflow_revue_lots_12_a_15_et_king.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,f.relative_to(out))
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
print('PASS',dict(stats));print('parts',[(p['lot'],p['levels'],p['estimated_ui']) for p in index]);print('King full/solo',estimate(kw),estimate(solo),'zip',zipname.stat().st_size)
