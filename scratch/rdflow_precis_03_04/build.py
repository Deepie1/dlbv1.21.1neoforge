#!/usr/bin/env python3
"""Rebuild lots 3-4 with small, explicit icon layouts; no RD inference."""
from pathlib import Path
import collections,csv,json,re,shutil,zipfile
from designs import DESIGNS
src=Path('source');root=Path('deliverables');out=root/'rdflow_lots_03_04_symboles_precis';out.mkdir(parents=True,exist_ok=True)
plan={e['index']:e for e in json.load(open('plan.json'))['records'][60:120]};assert set(plan)==set(range(61,121))
old_rows={int(r['index']):r for r in csv.DictReader((src/'REVUE_60.csv').open(encoding='utf8',newline=''))}
paths=sorted(src.glob('lot_0[34]/*.json'));wf={p:json.loads(p.read_text()) for p in paths};assert len(paths)==5
inv={}
def prev(n,k,ns,ls):
 i=next(i for i in n['inputs'] if i['name']==k);return ns[ls[i['link']][1]] if i.get('link') is not None else None
for p,w in wf.items():
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 for n in w['nodes']:
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));e=inv.setdefault(ix,{'levels':set(),'aura_levels':set()});assert lv not in e['levels'];e['levels'].add(lv)
  final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls);g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);g2=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  assert e.setdefault('main',(p,g['id']))==(p,g['id']) and e.setdefault('minor',(p,g2['id']))==(p,g2['id'])
  m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);assert m
  if int(m.group(1)):e['aura_levels'].add(lv)
assert set(inv)==set(plan)
for i in plan:assert inv[i]['levels']==set(range(1,plan[i]['declared_max']+1))
families=((89,90),(91,92))
for fam in families:assert len({inv[i]['main'] for i in fam})==len({inv[i]['minor'] for i in fam})==1
canonical=lambda i:89 if i==90 else 91 if i==92 else i
assert set(DESIGNS)=={canonical(i) for i in plan} and len(DESIGNS)==58
lookup={inv[ix]['main']:ix for ix in DESIGNS};assert len(lookup)==len(DESIGNS)

def caption(layout):
 return ('Single flat Minecraft inventory pixel-art icon, transparent 64 by 64 canvas. '+layout+' '
  'Design as if on a 16 by 16 grid, with chunky square-stepped 4 by 4 pixel blocks; important strokes and tool shafts are at least two grid cells thick. '
  'The described shapes must occupy most of the canvas, with a clear margin and no cropped tip. '
  'Use clear simple material colors, a dark outline and at most one simple highlight per object. '
  'Keep the objects distinct even when they touch. Draw only the listed objects and marks. '
  'No scene, extra objects, duplicate icons, ornamental dots, border, labels, letters, tiny textures, smooth gradients, blur or antialiasing.')
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
stats=collections.Counter();parts=[]
for p,w in wf.items():
 for n in w['nodes']:
  key=(p,n['id']);t=n.get('title','')
  if key in lookup:
   ix=lookup[key];assert n['type']=='RDFlow64Generate';update(n,'caption',caption(DESIGNS[ix][0]));stats['bases_motif']=stats['bases_motif']+1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in t:
   code=n['widgets_values'][0];code2,nr=sat_re.subn('',code)
   if nr:
    assert code2[code2.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):];update(n,'fragment_shader',code2);stats['compositions_epurees']+=1;stats['petits_motifs_retires']+=nr
 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 counts=collections.Counter(n['type'] for n in w['nodes']);est=counts['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'file':str((d/p.name).relative_to(out)),'png':counts['SaveImage'],'generateurs':counts['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['bases_motif']==58
res=out/'ressources';res.mkdir(exist_ok=True)
for f in (src/'ressources').iterdir():
 if f.is_file():shutil.copyfile(f,res/f.name)
example=out/'etude_synthetique_food_power_strike';example.mkdir(exist_ok=True)
example_files=sorted(Path('examples').glob('*.png'));assert {f.name for f in example_files}=={'food_power_strike_etude_16px.png','food_power_strike_projection_dessin_cpu_-4.png'}
for f in example_files:shutil.copyfile(f,example/f.name)
rows=[]
for ix,e in plan.items():
 k=canonical(ix);layout,minor,choice,lim=DESIGNS[k];old=old_rows[ix]
 if ix==90:choice='La même hache et le même arbre que Tree Felling sont conservés avec les tailles et couleurs propres à Lumberjack.'
 if ix==92:choice='La même pioche et le même minerai que Vein Miner sont conservés avec les tailles et couleurs propres à Extracting.'
 rows.append({'index':ix,'lot':e['lot'],'enchantement':e['enchantment'],'choix':choice,'limite':lim,'ancien_sujet':old['symbole_revu'],'nouveau_sujet':layout,'aura_existante':old['aura'],'niveaux_aura':old['niveaux_aura'],'niveaux':len(inv[ix]['levels']),'base_commune':plan[k]['enchantment']})
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
lines=['# 60 symboles précisés — lots 3 et 4','','Chaque ligne indique le symbole retenu et ce qui ne peut pas être dit sans le surcharger. Les phrases sont des consignes, pas la description d’un rendu RD observé.','']
for lot in (3,4):
 lines += [f'## Lot {lot}','']
 for r in rows:
  if r['lot']==lot:lines.append(f"- **{r['enchantement']}** : {r['choix'].rstrip('.')} ; limite : {r['limite'][0].lower()+r['limite'][1:]}")
 lines.append('')
lines+=['## Exemples de compromis','','- Food Power Strike : pilon à gauche et épée à droite ne montrent pas le seuil de faim ; des jauges ou flèches supplémentaires risquent de devenir illisibles.','- Agony Breaker : le cœur d’absorption brisé ne montre pas aussi la suppression de régénération.','- Radiant Bolt : une flèche de retour pointée vers la croix verte suggère un soin qui revient, mais ne représente pas à elle seule le projectile offensif ni le tireur.','- Tree Felling / Lumberjack et Vein Miner / Extracting gardent chacun leur générateur de grand motif ; leurs couleurs et tailles les différencient, mais pas toute leur mécanique.','', 'Les auras et leurs niveaux d’activation sont ceux de la revue précédente, sans modification ici. Les descriptions des mécaniques et les écarts statiques relevés se trouvent dans `MECANIQUES_ET_AURAS.md`.','']
(out/'REVUE_60.md').write_text('\n'.join(lines))
prior=(src/'REVUE_60.md').read_text();i=prior.index('## Points de mécanique à ne pas confondre');(out/'MECANIQUES_ET_AURAS.md').write_text('# Mécaniques et auras — informations conservées\n\nLes douze auras ne sont pas modifiées dans cette révision ; `REVUE_60.csv` reprend leur description et les niveaux concernés.\n\n'+prior[i:])
index={'parts':parts,'stats':dict(stats),'levels':sum(len(v['levels']) for v in inv.values()),'aura_levels':sum(len(v['aura_levels']) for v in inv.values()),'coverage':'205/205 niveaux présents'};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 3 et 4 — symboles précis et simplifiés

Cinq workflows à importer séparément, en remplacement de la revue précédente. Les 60 enchantements et 205 niveaux sont conservés ; `REVUE_60.md` et `.csv` décrivent chaque nouveau motif et ce qu’il ne montre pas. Le prompt est en anglais dans le nœud de génération RD. Les instructions demandent une composition simple, des formes épaisses et un style équivalent à une grille 16 × 16 agrandie à 64 × 64 ; le modèle peut ne pas suivre ces instructions.

Le petit motif satellite a été retiré de la **composition visible** de chaque niveau pour éviter d’ajouter une troisième forme ; ses anciens nœuds restent connectés par compatibilité, et peuvent donc encore entraîner une génération RD et son coût. Aucune aura, couleur, taille de logo, famille, niveau, raccordement ou équation d’ombre n’a été changé ; les auras transparentes de la révision précédente restent en place.

## Images à associer aux trois LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds : les anciens noms hachés ne correspondent pas nécessairement à votre session. `couverture_aplatie_64_estimee.png` est une référence non requise.

## Étude Food Power Strike

`etude_synthetique_food_power_strike/food_power_strike_etude_16px.png` est un **dessin manuel synthétique**, non produit par RD, qui illustre pilon à gauche et épée à droite. Le fichier `...projection_dessin_cpu_-4.png` est une **approximation CPU** de sa projection sans petit satellite ; elle ne simule ni les choix de RD ni tous les détails de ComfyUI et ne prouve pas la lisibilité du résultat réel. On constate notamment que l’os peut se perdre près du ruban. Aucun autre enchantement n’a d’image testée ici.

## Parties

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
'''
for p in parts:readme+=f"| `{p['file']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='''
**Aucun rendu RD Flow, shader GPU, job Cloud ou test Minecraft n’a été exécuté.** Des éléments peuvent disparaître, le ruban ou la boucle masquer une partie du motif, et l’aura générée être opaque ou mal formée malgré le prompt. Les couleurs d’une famille peuvent aussi teinter les motifs. L’exemple CPU n’est pas une validation esthétique de tous les livres ; tester quelques familles et niveaux réellement avant de lancer tout le lot.
'''
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/'rdflow_lots_03_04_symboles_precis.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False));print('ZIP',archive.stat().st_size)
