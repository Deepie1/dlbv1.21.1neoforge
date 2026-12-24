#!/usr/bin/env python3
"""Combine the published Cloud jobs for lots 1–10 with the newly built lot 11."""
from pathlib import Path
import collections, hashlib, json, re, zipfile
root=Path('deliverables')
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:330]
assert len(plan)==330
byidx={e['index']:e for e in plan};assert len(byidx)==330
# These already-published lot 1 workflows stop at ten, below the registry maxima.
caps={'advanced_sharpness':10,'ultra_sharpness':10,'extreme_sharpness':10,'supreme_sharpness':10}
assert {e['enchantment']:e['declared_max'] for e in plan if e['enchantment'] in caps}=={'advanced_sharpness':25,'ultra_sharpness':15,'extreme_sharpness':20,'supreme_sharpness':100}
def delivered_max(e):return caps.get(e['enchantment'],e['declared_max'])
entries=[]
for lot in range(1,12):
 directory=root/('rdflow_lots_contraste_outils' if lot<=5 else f'rdflow_lot_{lot:02d}')
 index=json.loads((directory/'INDEX_PARTIES.json').read_text())
 index=[e for e in index if e.get('lot',lot)==lot]
 assert index
 for e in index:
  name=e['file'];assert re.fullmatch(fr'lot_{lot:02d}_partie_\d\d\.json',name)
  source=directory/name;assert source.is_file()
  entries.append((lot,e,source))
assert len(entries)==26 and len({e['file'] for _,e,_ in entries})==26
seen=collections.Counter();summary=collections.defaultdict(lambda:collections.Counter())
for lot,e,source in entries:
 w=json.loads(source.read_bytes());assert w['version']==0.4 and isinstance(w['nodes'],list) and isinstance(w['links'],list)
 saves=[n for n in w['nodes'] if n['type']=='SaveImage'];gens=[n for n in w['nodes'] if n['type']=='RDFlow64Generate']
 assert len(saves)==e['levels'] and len(gens)==e['generators'] and e['ui_estimate']<=850
 for n in saves:
  m=re.match(r'^(\d{3}) (.+?) — niveau (\d+)/(\d+)',n['title']);assert m,n['title']
  i,name,level,maxlevel=m.groups();i=int(i);level=int(level);maxlevel=int(maxlevel);record=byidx[i]
  assert (record['enchantment'],delivered_max(record),record['lot'])==(name,maxlevel,lot)
  assert 1<=level<=maxlevel;seen[(i,level)]+=1
 summary[lot]['jobs']+=1;summary[lot]['levels']+=len(saves);summary[lot]['generators']+=len(gens)
expected={(e['index'],lv) for e in plan for lv in range(1,delivered_max(e)+1)}
assert set(seen)==expected and all(v==1 for v in seen.values())
assets=['reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','couverture_aplatie_64_estimee.png']
for lot in range(1,12):
 directory=root/('rdflow_lots_contraste_outils' if lot<=5 else f'rdflow_lot_{lot:02d}')
 for a in assets:assert (directory/a).read_bytes()==(root/'rdflow_lot_11'/a).read_bytes()
readme=f'''# Workflows RD Flow — lots 1 à 11

Cette archive contient les 26 JSON de workflow Cloud publiés pour les 330 enchantements 001 à 330, soit {len(expected)} textures finales 64×64 prévues. Les lots 1 à 5 utilisent leurs versions corrigées « contraste/outils ». Les 4 PNG fournis dans `ressources/` sont communs aux onze lots.

**Limite des JSON déjà publiés du lot 1 :** `advanced_sharpness` (maximum déclaré 25), `ultra_sharpness` (15), `extreme_sharpness` (20) et `supreme_sharpness` (100) ne prévoient chacun que les niveaux 1 à 10. Cette archive reproduit les workflows publiés, sans ajouter les 120 niveaux manquants ; tous les autres enchantements 1 à 330 couvrent leurs maxima déclarés.

Importez **chaque JSON séparément** dans ComfyUI. Ne fusionnez pas les parties en un seul job. Les estimations de liens ci-dessous ne garantissent pas la comptabilisation Cloud réelle. Vérifiez le coût avant chaque lancement.

| Lot | Parties | PNG prévus | Générations RD Flow possibles |
|---|---:|---:|---:|
'''
for lot in range(1,12):
 s=summary[lot];readme+=f"| {lot:02d} | {s['jobs']} | {s['levels']} | {s['generators']} |\n"
readme+='''
Les `LoadImage` conservent des noms hachés du workflow source : vérifier la correspondance des ressources Cloud et sélectionner si nécessaire les images de `ressources/`. `couverture_aplatie_64_estimee.png` est une référence indicative et non une entrée du calcul.

Aucun rendu RD Flow, test GPU, Cloud ou Minecraft n'a été effectué pour valider ces workflows. Les formes, le contraste effectif après transparence et la visibilité des auras restent à contrôler. La syntaxe des shaders du lot 11 a été compilée après adaptation ES 3.10 uniquement. Les informations et prompts détaillés de chaque lot restent disponibles dans les dossiers de livrables sur GitHub.

## Fichiers et budgets estimés

'''
for lot,e,source in entries:readme+=f"- `lot_{lot:02d}/{e['file']}` : {e['levels']} PNG, {e['generators']} générations, {e['ui_estimate']} liens UI estimés.\n"
zip_path=root/'rdflow_lots_01_a_11_json.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 z.writestr('LISEZ-MOI.md',readme)
 for lot,e,source in entries:z.write(source,f"lot_{lot:02d}/{e['file']}")
 for a in assets:z.write(root/'rdflow_lot_11'/a,'ressources/'+a)
with zipfile.ZipFile(zip_path) as z:
 assert z.testzip() is None and len(z.namelist())==1+len(entries)+len(assets)
 assert z.read('LISEZ-MOI.md').decode()==readme
 for lot,e,source in entries:assert z.read(f"lot_{lot:02d}/{e['file']}")==source.read_bytes()
 for a in assets:assert z.read('ressources/'+a)==(root/'rdflow_lot_11'/a).read_bytes()
print(f'PASS {len(entries)} workflow JSONs, {len(byidx)} enchantments, {len(expected)} outputs, {sum(s["generators"] for s in summary.values())} possible RD generators, four common PNGs; archive {zip_path.stat().st_size} bytes')
for lot in range(1,12):print(lot,dict(summary[lot]))
