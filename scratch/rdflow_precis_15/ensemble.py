#!/usr/bin/env python3
"""Bundle the latest reviewed workflow versions, without changing their contents."""
from pathlib import Path
import csv,hashlib,json,re,collections,zipfile,shutil
src=Path('ensemble_sources');out=Path('deliverables');out.mkdir(exist_ok=True)
groups=['rdflow_lots_01_02_symboles_precis','rdflow_lots_03_04_symboles_precis','rdflow_lots_05_06_symboles_precis','rdflow_lots_07_08_revue_complete','rdflow_lots_09_10_revue_complete','rdflow_lots_11_12_revue_complete','rdflow_lots_13_14_revue_complete','rdflow_lot_15_revue_complete']
files={};levels=collections.defaultdict(set);count=collections.Counter();dups=[];resources={}
for group in groups:
 p=src/group
 for f in sorted(p.glob('lot_*/lot_*_partie_*.json')):
  target=f'{f.parent.name}/{f.name}';assert target not in files;raw=f.read_bytes();w=json.loads(raw);files[target]=raw;count[f.parent.name]+=1
  for n in w['nodes']:
   if n['type']!='SaveImage':continue
   title=n.get('title','');i=int(title[:3]);lv=int(re.search(r'niveau (\d+)/',title)[1]);key=(i,lv)
   if lv in levels[i]:dups.append(key)
   levels[i].add(lv)
 for f in (p/'ressources').glob('*.png'):
  if f.name in resources:assert resources[f.name]==f.read_bytes(),(group,f)
  else:resources[f.name]=f.read_bytes()
 for name in ('REVUE_60.md','REVUE_60.csv','REVUE_29.md','REVUE_29.csv','AVANT_APRES_60.md','AVANT_APRES_60.csv'):
  f=p/name
  if f.exists():files[f'revues/{group}/{name}']=f.read_bytes()
assert not dups,dups
assert set(levels)==set(range(1,450)) and all(count[f'lot_{i:02}'] for i in range(1,16))
for name,data in resources.items():files['ressources/'+name]=data
miss={i:len(v) for i,v in levels.items() if i<=60}
README=f'''# Workflows RD — lots 1 à 15, versions revues

Cette archive regroupe les derniers workflows revus des 15 lots : {sum(count.values())} JSON, {len(levels)} enchantements et {sum(map(len,levels.values()))} sorties. Les ressources PNG sont communes et vérifiées identiques entre les versions. Les revues individuelles sont dans `revues/`. Les JSON ne sont pas fusionnés entre eux et n’ont pas été modifiés pour cette archive.

**Limite des lots 1–2 : 321 niveaux disponibles sur 441 déclarés.** Advanced Sharpness : 10/25 ; Ultra : 10/15 ; Extreme : 10/20 ; Supreme : 10/100. Les 120 niveaux manquants ne sont pas inventés. Les autres lots suivent leurs livraisons respectives. Certaines auras des anciens lots gardent une portée limitée par masque/rayon. Les générateurs satellites peuvent rester connectés même lorsque leurs compositions visibles ont été retirées.

Dans chaque workflow, recharger dans les nœuds LoadImage :
- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Les modèles peuvent ne pas respecter les prompts. Contrôles statiques seulement : aucun rendu RD, Cloud, GPU ou test en jeu n’a été réalisé. `MANIFEST_SHA256.csv` permet de vérifier chaque fichier. Sources 1–14 : commit `a246147685cfec012a6ac14394f5764f79d665c2` ; lot 15 : la livraison voisine de cette archive.
'''
files['LISEZ-MOI.md']=README.encode();import io
buf=io.StringIO(newline='');w=csv.writer(buf);w.writerow(['sha256','octets','fichier'])
for k,v in sorted(files.items()):w.writerow([hashlib.sha256(v).hexdigest(),len(v),k])
files['MANIFEST_SHA256.csv']=buf.getvalue().encode()
archive=out/'rdflow_lots_01_a_15_revues.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for k,v in sorted(files.items()):z.writestr(k,v)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
 for k,v in files.items():assert z.read(k)==v
print('PASS',len(levels),'enchants,',sum(map(len,levels.values())),'niveaux,',sum(count.values()),'workflows,',len(files),'fichiers,',archive.stat().st_size,'octets; par lot',dict(sorted(count.items())))
