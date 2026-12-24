#!/usr/bin/env python3
"""Package the latest reviewed Cloud jobs for lots 7–11 without changing them."""
from pathlib import Path
import collections,json,re,zipfile
root=Path('deliverables');source=root/'rdflow_lots_01_11_revue';archive=root/'rdflow_lots_07_a_11_json_a_jour.zip'
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][180:330]
assert len(plan)==150
byidx={e['index']:e for e in plan};assert set(byidx)==set(range(181,331))
files=[];seen=collections.Counter();perlot=collections.Counter()
for lot in range(7,12):
 paths=sorted((source/f'lot_{lot:02d}').glob(f'lot_{lot:02d}_partie_*.json'));assert len(paths)==2
 for p in paths:
  w=json.loads(p.read_text());nodes=w['nodes'];ns={n['id']:n for n in nodes};links={l[0]:l for l in w['links']};assert len(ns)==len(nodes) and len(links)==len(w['links'])
  for lid,a,ss,b,ds,typ in links.values():
   assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type']
   assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
  counts=collections.Counter(n['type'] for n in nodes);est=counts['SaveImage']+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in nodes if n['type']=='GLSLShader')
  assert est<=850;ids=set()
  for n in nodes:
   if n['type']!='SaveImage':continue
   m=re.match(r'^(\d{3}) (.+?) — niveau (\d+)/(\d+)',n['title']);assert m,n['title']
   ix,name,lv,mx=m.groups();ix=int(ix);lv=int(lv);mx=int(mx);e=byidx[ix]
   assert (e['enchantment'],e['lot'],e['declared_max'])==(name,lot,mx) and 1<=lv<=mx
   seen[(ix,lv)]+=1;ids.add(ix)
  assert len(ids)>0
  files.append({'path':p,'arcname':f'lot_{lot:02d}/{p.name}','books':len(ids),'png':counts['SaveImage'],'gens':counts['RDFlow64Generate'],'estimate':est})
  perlot[lot]+=len(ids)
assert len(files)==10 and all(perlot[i]==30 for i in range(7,12))
expected={(e['index'],lv) for e in plan for lv in range(1,e['declared_max']+1)}
assert set(seen)==expected and all(v==1 for v in seen.values()) and len(expected)==412
assert sum(x['gens'] for x in files)==371
assets=['reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','couverture_aplatie_64_estimee.png']
readme='''# Workflows RD Flow à jour — lots 7 à 11

Les 10 JSON sont les workflows de la dernière révision des lots 7 à 11, incluant notamment la correction d'Inverted Arrows. Chaque fichier est une partie distincte : **importer et exécuter séparément** dans ComfyUI ; ne pas fusionner les JSON.

Ces lots couvrent 150 enchantements et 412 textures PNG 64×64 prévues. Les générations et liens UI ci-dessous sont des estimations, pas une garantie des limites ou du coût Cloud.

| Fichier | Enchantements | PNG prévus | Générations RD possibles | Liens UI estimés |
|---|---:|---:|---:|---:|
'''
for x in files:readme+=f"| `{x['arcname']}` | {x['books']} | {x['png']} | {x['gens']} | {x['estimate']} |\n"
readme+='''
Les `LoadImage` conservent leurs noms hachés ; vérifier leur correspondance avec les fichiers de `ressources/`. La couverture aplatie est une référence indicative, pas une entrée du calcul.

Les images déjà produites ne changent pas sans réexécuter les workflows. Aucun rendu RD Flow, shader GPU, job Cloud ou test Minecraft n'a été effectué pour ce paquet ; la qualité visuelle et le coût réel restent inconnus. Vérifier les ressources et le tarif avant lancement.
'''
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 z.writestr('LISEZ-MOI.md',readme)
 for x in files:z.write(x['path'],x['arcname'])
 for f in assets:z.write(source/'ressources'/f,'ressources/'+f)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==15
 for x in files:assert z.read(x['arcname'])==x['path'].read_bytes()
 for f in assets:assert z.read('ressources/'+f)==(source/'ressources'/f).read_bytes()
 assert z.read('LISEZ-MOI.md').decode()==readme
print(f"PASS 10 unchanged latest JSONs, 150 enchantments, {len(expected)} outputs, 371 potential generators; max estimated UI {max(x['estimate'] for x in files)}; {archive.stat().st_size} bytes")
