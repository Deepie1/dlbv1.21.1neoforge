#!/usr/bin/env python3
"""Simplify lots 1–2; preserve levels, families, aura settings and Blood Transfusion."""
from pathlib import Path
import collections,copy,csv,json,re,shutil,uuid,zipfile
from designs import DESIGNS
src=Path('deliverables/rdflow_lots_01_02_soin_vert');root=Path('deliverables');out=root/'rdflow_lots_01_02_symboles_precis';out.mkdir(parents=True,exist_ok=True)
plan={e['index']:e for e in json.load(open('scratch/rdflow_boucles_precieuses/plan_global_449.json'))['records'][:60]};assert set(plan)==set(range(1,61))
with (src/'REVUE_60.csv').open(encoding='utf8',newline='') as f:old_rows={int(r['index']):r for r in csv.DictReader(f)}
paths=sorted(src.glob('lot_0[12]/*.json'));assert len(paths)==7
wf={p:json.loads(p.read_text()) for p in paths};inv={}
def prev(n,k,ns,ls):
 i=next(x for x in n['inputs'] if x['name']==k);return ns[ls[i['link']][1]] if i.get('link') is not None else None
for p,w in wf.items():
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 for n in w['nodes']:
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title']).group(1));e=inv.setdefault(ix,{'levels':set(),'aura_levels':set()});assert lv not in e['levels'];e['levels'].add(lv)
  final=prev(n,'images',ns,ls);book=prev(final,'images.image0',ns,ls);g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);g2=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls)
  assert e.setdefault('main',(p,g['id']))==(p,g['id']) and e.setdefault('minor',(p,g2['id']))==(p,g2['id'])
  for label,port in [('cover','ints.u_int0'),('band','ints.u_int1')]:
   v=prev(book,port,ns,ls)['widgets_values'][0];assert e.setdefault(label,v)==v
  m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',final['widgets_values'][0]);assert m
  if int(m.group(1)):e['aura_levels'].add(lv);a=prev(final,'images.image1',ns,ls);assert e.setdefault('aura',(p,a['id']))==(p,a['id'])
assert set(inv)==set(plan)
missing={18:25,19:15,20:20,21:100}
for i,e in plan.items():assert inv[i]['levels']==set(range(1,(10 if i in missing else e['declared_max'])+1))
assert sum(len(v['levels']) for v in inv.values())==321 and sum(e['declared_max'] for e in plan.values())==441
assert inv[35]['cover']==int('C5F2C8',16) and inv[35]['band']==int('FAFFFA',16)
groups=collections.defaultdict(list)
for ix,e in inv.items():groups[e['main']].append(ix)
families=[tuple(v) for v in groups.values() if len(v)>1]
assert sorted(families)==[(15,16,17,18,19,20,21),(22,23,24),(31,32,33),(37,38),(39,40),(41,42,43),(44,45,46),(47,48),(55,56)]
for fam in families:assert len({inv[i]['minor'] for i in fam})==1
canonical={i:min(v) for v in groups.values() for i in v};assert set(DESIGNS)==set(canonical.values()) and len(DESIGNS)==42
lookup={inv[ix]['main']:ix for ix in DESIGNS};assert len(lookup)==42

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
stats=collections.Counter();parts=[];modified={}
for p,w in wf.items():
 for n in w['nodes']:
  key=(p,n['id']);t=n.get('title','')
  if key in lookup:
   ix=lookup[key];assert n['type']=='RDFlow64Generate';update(n,'caption',caption(DESIGNS[ix][0]));stats['bases_motif']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in t:
   code=n['widgets_values'][0];new,nr=sat_re.subn('',code)
   if nr:
    assert new[new.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):];update(n,'fragment_shader',new);stats['compositions_epurees']+=1;stats['petits_motifs_retires']+=nr
 d=out/p.parent.name;d.mkdir(exist_ok=True);dest=d/p.name;dest.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n');modified[str(dest.relative_to(out))]=w
 c=collections.Counter(n['type'] for n in w['nodes']);est=c['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'file':str(dest.relative_to(out)),'png':c['SaveImage'],'generateurs':c['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['bases_motif']==42
res=out/'ressources';res.mkdir(exist_ok=True)
for f in (src/'ressources').iterdir():
 if f.is_file():shutil.copyfile(f,res/f.name)
# Rebuild the optional isolated Blood Transfusion workflow from the updated full graph.
w=modified['lot_02/lot_02_partie_01.json'];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};saves=[n['id'] for n in w['nodes'] if n['type']=='SaveImage' and n['title'].startswith('035 blood_transfusion ')];assert len(saves)==10
keep=set(saves);stack=list(saves)
while stack:
 for port in ns[stack.pop()].get('inputs',[]):
  if port.get('link') is not None:
   origin=ls[port['link']][1]
   if origin not in keep:keep.add(origin);stack.append(origin)
links=[l for l in w['links'] if l[1] in keep and l[3] in keep];lids={l[0] for l in links};nn=[]
for n in w['nodes']:
 if n['id'] not in keep:continue
 n=copy.deepcopy(n)
 for o in n.get('outputs',[]):
  if o.get('links') is not None:o['links']=[lid for lid in o['links'] if lid in lids]
 nn.append(n)
solo=copy.deepcopy(w);solo.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'blood-transfusion-precis-01-02-v1')),nodes=nn,links=links,last_node_id=max(keep),last_link_id=max(lids),groups=[g for g in w.get('groups',[]) if g.get('id')==35])
sp=out/'correctif_blood_transfusion';sp.mkdir(exist_ok=True);(sp/'blood_transfusion_seul_10_niveaux.json').write_text(json.dumps(solo,ensure_ascii=False,indent=2)+'\n')
# Unique decisions for related books while preserving their common motif.
family_notes={
15:'Une épée argentée épaisse représente le tranchant de base et le surcroît de dégâts.',
16:'La même épée épaisse représente le tranchant renforcé, avec sa couleur propre.',
17:'La même épée épaisse conserve le langage visuel du tranchant affûté dans ce workflow.',
18:'La même épée épaisse représente le tranchant avancé avec sa couleur propre.',
19:'La même épée épaisse représente le tranchant ultra et conserve son aura violette.',
20:'La même épée épaisse représente le tranchant extrême avec sa couleur propre.',
21:'La même épée épaisse représente le tranchant suprême et conserve son aura dorée.',
22:'Une épée vise une grande tête pour évoquer le combat contre une créature résistante.',
23:'La même épée face à une grande tête représente le palier Giant Slayer.',
24:'La même épée face à une grande tête représente le palier Titan Slayer et conserve son aura.',
31:'Un cœur rouge reçoit une grosse flèche de retour pour évoquer le vol de vie.',
32:'Le même cœur et la même flèche de retour représentent le palier Bloodthirsty.',
33:'Le même cœur et la même flèche de retour représentent Blood-Drinker’s Edge.',
37:'Une épée sombre et un crâne de Wither évoquent l’application du dépérissement.',
38:'La même épée et le même crâne évoquent les dégâts contre une cible déjà atteinte de Wither.',
39:'Une épée et une grosse étincelle dorée évoquent le petit bonus de chance critique.',
40:'La même épée et la même étincelle représentent le palier supérieur de chance critique.',
41:'Une épée vers le bas et un impact orange montrent la petite frappe en chute.',
42:'La même épée descendante et le même impact représentent Dive Strike.',
43:'La même épée descendante et le même impact représentent la frappe météorique avec son aura.',
44:'Une épée et un croissant clair représentent le balayage de base.',
45:'La même épée et le même croissant représentent le balayage renforcé.',
46:'La même épée et le même croissant représentent le balayage annihilant et conservent son aura.',
47:'Une épée et un croissant orange représentent le balayage de feu.',
48:'La même épée et le même croissant orange représentent le palier Fiery Sweep.',
55:'Un casque et une bannière représentent la patrouille alliée invoquée.',
56:'Le même casque et la même bannière représentent la légion alliée renforcée.',
}
rows=[]
for ix,e in sorted(plan.items()):
 k=canonical[ix];layout,reason,limit=DESIGNS[k];o=old_rows[ix];v=inv[ix];reason=family_notes.get(ix,reason)
 if ix==32:limit='La vitesse supplémentaire du porteur n’est pas représentée séparément.'
 if ix==33:limit='La conversion du soin excédentaire en absorption dorée n’est pas dessinée.'
 if ix==38:limit='Le bonus contre une cible déjà atteinte de Wither ne se distingue pas du motif de Wither Edge.'
 rows.append({'index':ix,'lot':e['lot'],'enchantement':e['enchantment'],'choix':reason,'limite':limit,'ancien_sujet':o['symbole_revu'],'nouveau_sujet':layout,'effet_source':o['effet_source'],'aura_conservee':o['aura_revue'],'niveaux_aura':','.join(map(str,sorted(v['aura_levels']))) or 'aucun','couverture':f"#{v['cover']:06X}",'ruban':f"#{v['band']:06X}",'niveaux_presents':len(v['levels']),'maximum_declare':e['declared_max'],'base_partagee':plan[k]['enchantment']})
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
lines=['# 60 symboles précisés — lots 1 et 2','','Chaque ligne indique l’idée retenue et ce que le petit motif ne peut pas montrer sans surcharge ; il s’agit de prompts, pas de rendus RD observés.','']
for lot in (1,2):
 lines += [f'## Lot {lot}','']
 for r in rows:
  if r['lot']==lot:lines.append(f"- **{r['enchantement']}** : {r['choix'].rstrip('.')} ; limite : {r['limite'][0].lower()+r['limite'][1:]}")
 lines.append('')
lines+=['## Familles et effets à ne pas confondre','','- Blood Transfusion garde son livre vert clair `#C5F2C8`, son ruban blanc `#FAFFFA` et sa grande croix verte : le code annule les dégâts du coup et soigne la cible ; la croix seule ne montre pas le destinataire.','- Bloodthirst et ses paliers utilisent un cœur rouge avec une flèche de retour vers le cœur : l’intention est le soin du porteur et non celui de la cible.','- Les générateurs partagés préexistants sont conservés. `sharpened_sharpness` est regroupé dans le workflow avec les Sharpness, mais ne figure pas dans cette famille déclarée par `CustomEnchantment` ; `wither_edge` et `wither_blade` partagent également un générateur sans être déclarés ensemble dans cette liste.','- Beheading montre un cœur blessé, pas un crâne de butin ; Decapitation représente un crâne comme objet obtenu.','', '**Niveaux manquants :** les quatre Sharpness déjà incomplets restent à 10 niveaux chacun (Advanced 10/25, Ultra 10/15, Extreme 10/20, Supreme 10/100), soit 120 niveaux absents ; cette revue ne les crée pas.','']
(out/'REVUE_60.md').write_text('\n'.join(lines))
index={'parts':parts,'stats':dict(stats),'levels_present':321,'levels_declared':441,'levels_missing':120,'aura_generators':sum(bool(v['aura_levels']) for v in inv.values()),'aura_levels':sum(len(v['aura_levels']) for v in inv.values()),'blood_transfusion_seul':'correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json'}
(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 1 et 2 — symboles précis et simplifiés

Importer séparément les sept JSON `lot_01` et `lot_02`, en remplacement de la revue précédente. `REVUE_60.md` et `.csv` présentent pour chaque enchantement le motif prévu et ce qu’il ne montre pas ; les prompts des générateurs sont en anglais. Les formes demandées sont épaisses et limitées, avec un style équivalent à une grille 16 × 16 agrandie à 64 × 64 : le modèle reste libre de ne pas respecter ces consignes.

Les générateurs principaux déjà partagés restent communs. Les petits motifs satellites ont été retirés de la **composition visible** pour éviter des objets supplémentaires ; leurs nœuds restent connectés par compatibilité et peuvent encore entraîner un coût de génération. Les 27 auras, leurs niveaux, les couleurs, tailles, raccordements et équations d’ombres — y compris sur le ruban — sont conservés.

## Blood Transfusion

La couverture reste vert clair `#C5F2C8`, le ruban blanc `#FAFFFA`, et le grand motif est une croix verte ; le code annule les dégâts et soigne la cible touchée. Pour ne générer que ses dix niveaux, importer `correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json` **ou** la partie complète `lot_02/lot_02_partie_01.json`, pas les deux pour la même sortie. L’aura conserve ses croix vertes aux niveaux 5–10.

## Niveaux manquants

Les fichiers ont **321 niveaux sur 441 déclarés** : Advanced Sharpness 10/25, Ultra 10/15, Extreme 10/20 et Supreme 10/100. Les **120 niveaux absents** ne sont pas créés par cette revue.

## Images à associer aux LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds ; les noms hachés peuvent provenir d’une ancienne session. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
'''
for x in parts:readme+=f"| `{x['file']}` | {x['png']} | {x['generateurs']} | {x['liens_ui_estimes']} |\n"
readme+='''
Aucun rendu RD Flow, exécution GPU, job Cloud ou test Minecraft n’a été effectué : la lisibilité des motifs, la forme des auras et leur contraste réel ne sont pas validés. Le ruban et la boucle peuvent masquer une partie d’un motif ; le modèle peut produire d’autres détails ou un fond opaque. Les estimations UI ne garantissent ni le coût ni l’exécution. Tester quelques livres et niveaux avant un lancement complet.
'''
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/'rdflow_lots_01_02_symboles_precis.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False));print('ZIP',archive.stat().st_size)
