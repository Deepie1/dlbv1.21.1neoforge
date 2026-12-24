#!/usr/bin/env python3
"""Semantic corrections to published Cloud jobs, preserving the rest of each graph."""
from pathlib import Path
import collections,copy,csv,hashlib,json,re,subprocess,sys,zipfile
sys.path.insert(0,'scratch/rdflow_lisibilite')
from designs import D,ALIASES,SPLIT
root=Path('deliverables');dst=root/'rdflow_lots_01_11_lisibles';dst.mkdir(exist_ok=True)
for lot in range(1,12):(dst/f'lot_{lot:02d}').mkdir(exist_ok=True)
(dst/'ressources').mkdir(exist_ok=True)
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:330]
source_commit='3cd31540eb719a0adf561030d397f93d68566302'
def source(path):return subprocess.check_output(['git','show',source_commit+':'+path],text=True)
lang=json.loads(source('src/main/resources/assets/deep_lucky_block/lang/en_us.json'));translation=source('src/main/java/deepluckyblock/client/ClientTranslationInjector.java')
translations={}
for n,text in re.findall(r'map\.put\("enchantment\.deep_lucky_block\.([a-z0-9_]+)\.desc", "([^"\\]*(?:\\.[^"\\]*)*)"\)',translation):translations.setdefault(n,text)
items=[]
for lot in range(1,12):
 d=root/('rdflow_lots_contraste_outils' if lot<=5 else f'rdflow_lot_{lot:02d}')
 es=json.loads((d/('audit_detaille_150.json' if lot<=5 else 'DETAILS_30.json')).read_text())
 items += es[(lot-1)*30:lot*30] if lot<=5 else es
assert len(items)==330 and [e['enchantment'] for e in items]==[e['enchantment'] for e in plan]
byname={e['enchantment']:e for e in items};records={e['enchantment']:e for e in plan}
assert set(D)|set(ALIASES)|set(SPLIT) <= set(byname) and not (set(D)&set(ALIASES) or set(SPLIT)&set(D))
for a,k in ALIASES.items():assert byname[a]['family']==byname[k]['family']
for k in SPLIT:assert byname[k]['family']==byname['bloodthirst']['family']
def get_subject(name):
 if name in SPLIT:return SPLIT[name]
 if name in ALIASES:return D[ALIASES[name]]
 return D.get(name)
def main_old(e):return e.get('main_prompt') or e['main']['prompt']
def minor_old(e):return e.get('minor_prompt') or (e['minor']['prompt'] if e.get('minor') else None)
def title(e,kind):
 if e.get(kind):return e[kind]['title']
 return f"{e['index']:03d} {e['enchantment']} — sprite {'motif' if kind=='main' else 'minor'} — seed 1002"
def caption(subject):
 return ('Native 64 by 64 pixel art, transparent background. '+subject+' '
  'One simple readable game icon centered on the canvas, with all major shapes large and clearly separated. Use thick stepped outlines, broad square pixel clusters and high contrast between the subject and its background. '
  'Show the complete silhouettes with a small transparent margin; use no text, labels, frames, extra symbols or background scene. Minecraft-like blocky materials and sturdy thick tools. Crisp pixels, no blur, no anti-aliasing.')
replacements={}
for name,e in byname.items():
 v=get_subject(name)
 if not v or name in SPLIT:continue
 t=title(e,'main');p=caption(v[0]);old=main_old(e)
 if t in replacements:assert replacements[t]==(old,p)
 replacements[t]=(old,p)
 if v[1]:
  t=title(e,'minor');p=caption(v[1]);old=minor_old(e)
  if t in replacements:assert replacements[t]==(old,p)
  replacements[t]=(old,p)
assert len(set(D)|set(ALIASES)|set(SPLIT))==len(D)+len(ALIASES)+len(SPLIT)

def update_widget(n,key,value):
 before=n['widgets_values'][0];n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:
  assert n['widgets_values_named'][key]==before,(n['title'],key)
  n['widgets_values_named'][key]=value

def clone_blood(w):
 """Only non-upgrade blood effects split off; the three true lifesteal upgrades still share their base."""
 ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};changed=collections.Counter()
 familygen=next(n for n in w['nodes'] if n['type']=='RDFlow64Generate' and n['title']==title(byname['bloodthirst'],'main'))
 familyminor=next(n for n in w['nodes'] if n['type']=='RDFlow64Generate' and n['title']==title(byname['bloodthirst'],'minor'))
 def prev(node,key):
  i=next(x for x in node['inputs'] if x['name']==key);link=links[i['link']];return ns[link[1]]
 def gen_triple(first,port):
  norm=prev(first,port);gen=prev(norm,'images.image0');bounds=prev(norm,'images.image1')
  assert gen['type']=='RDFlow64Generate' and bounds['type']=='GLSLShader' and norm['type']=='GLSLShader'
  assert prev(bounds,'images.image0')['id']==gen['id'];return (gen,bounds,norm)
 for name,(subject,minor,reason) in SPLIT.items():
  e=byname[name];prefix=f"{e['index']:03d} ";books=[n for n in w['nodes'] if n['type']=='GLSLShader' and n['title'].startswith(prefix+name+' ') and 'composition couverture et livre' in n['title']]
  assert len(books)==e['levels'];sample=books[0]
  cover_y=sample['pos'][1]-500
  for kind,port,subj,sourcegen,dy in [('motif','images.image1',subject,familygen,0),('minor','images.image2',minor,familyminor,450)]:
   oldtr=gen_triple(sample,port);assert oldtr[0]['id']==sourcegen['id'];mapping={};new=[]
   for j,n in enumerate(oldtr):
    w['last_node_id']+=1;c=copy.deepcopy(n);c['id']=w['last_node_id'];mapping[n['id']]=c['id']
    c['title']=(f"{e['index']:03d} {name} — sprite {kind} — seed 1002" if j==0 else f"{e['index']:03d} {name} — {'limites' if j==1 else 'recentrer'} {kind}")
    c['pos']=[-30 if j==0 else 480,cover_y+dy+(-80 if j==1 else 200 if j==2 else 0)]
    for out in c['outputs']:
     if out.get('links') is not None:out['links']=[]
    for inp in c['inputs']:inp['link']=None
    ns[c['id']]=c;new.append(c)
   update_widget(new[0],'caption',caption(subj))
   for old,c in zip(oldtr,new):
    for pos,i in enumerate(old['inputs']):
     if i.get('link') is None:continue
     ol=links[i['link']];origin=mapping.get(ol[1],ol[1]);slot=ol[2];w['last_link_id']+=1;lid=w['last_link_id']
     typ=ol[5];nl=[lid,origin,slot,c['id'],pos,typ];w['links'].append(nl);links[lid]=nl;c['inputs'][pos]['link']=lid
     ns[origin]['outputs'][slot]['links'].append(lid)
   # Reuse the existing consumer link IDs; only change their origin and reciprocal output lists.
   for book in books:
    inp=next(i for i in book['inputs'] if i['name']==port);link=links[inp['link']];oldorigin=ns[link[1]]
    assert oldorigin['id']==oldtr[2]['id'];oldorigin['outputs'][link[2]]['links'].remove(link[0]);link[1]=new[2]['id'];new[2]['outputs'][link[2]]['links'].append(link[0])
   insertion=w['nodes'].index(books[0]);w['nodes'][insertion:insertion]=new
   changed['new_generators']+=1;changed['new_shaders']+=2
  # Original shared family tint would recolor all meaningful hues (including the poison green).
  tint=next(n for n in w['nodes'] if n.get('title','').startswith(prefix+'— couleur motif '));assert tint['type']=='PrimitiveInt'
  tint['widgets_values'][0]=16777216
  if tint.get('widgets_values_named') is not None:tint['widgets_values_named']['value']=16777216
  for book in books:
   before=book['widgets_values'][0];after,n=re.subn(r'o\.rgb=clamp\(o\.rgb\*[0-9.]+,0\.0,1\.0\);','o.rgb=clamp(o.rgb*1.05000,0.0,1.0);',before)
   assert n==1;update_widget(book,'fragment_shader',after)
  changed['split_books']+=len(books)
 for order,n in enumerate(w['nodes']):n['order']=order
 return changed

entries=[];counts=collections.Counter();color_hits=collections.Counter()
for lot in range(1,12):
 d=root/('rdflow_lots_contraste_outils' if lot<=5 else f'rdflow_lot_{lot:02d}')
 ix=json.loads((d/'INDEX_PARTIES.json').read_text());ix=[e for e in ix if e.get('lot',lot)==lot]
 for info in ix:
  w=json.loads((d/info['file']).read_text())
  for n in w['nodes']:
   title0=n.get('title','')
   if n['type']=='RDFlow64Generate' and title0 in replacements:
    old,new=replacements[title0];assert n['widgets_values'][0]==old;update_widget(n,'caption',new);counts['replaced_generators']+=1
   if n['type']=='PrimitiveInt' and title0.startswith('202 — '):
    val=None
    if 'couleur couverture' in title0:val=int('384A52',16);color_hits['cover']+=1
    if 'couleur bandeau' in title0:val=int('DFCAAA',16);color_hits['band']+=1
    if 'taille du logo' in title0:val=86;color_hits['size']+=1
    if val is not None:
     n['widgets_values'][0]=val
     if n.get('widgets_values_named') is not None:n['widgets_values_named']['value']=val
  if lot==2 and info['file']=='lot_02_partie_01.json':counts.update(clone_blood(w))
  # Keep the example readable: hide small satellite sprites without changing its node/link structure.
  if lot==7:
   books=[n for n in w['nodes'] if n['type']=='GLSLShader' and n['title'].startswith('202 inverted_arrows — niveau ') and 'composition couverture et livre' in n['title']]
   for book in books:
    old=book['widgets_values'][0];new,num=re.subn(r' *\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]+\);if\(v\.a>0\.5\)o=v;\}\n','',old)
    assert num==3;update_widget(book,'fragment_shader',new);counts['inverted_clean_book']+=1
  ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
  for lid,a,ss,b,ds,typ in ls.values():
   assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'],(info['file'],lid)
   assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
  est=sum(n['type']=='SaveImage' for n in ns.values())+sum(1+sum(p['name'].startswith('images.image') and p.get('link') is not None for p in n['inputs']) for n in ns.values() if n['type']=='GLSLShader')
  assert est<=850,(info['file'],est)
  gens=sum(n['type']=='RDFlow64Generate' for n in ns.values());saves=sum(n['type']=='SaveImage' for n in ns.values())
  assert saves==info['levels'] and gens==info['generators']+(6 if info['file']=='lot_02_partie_01.json' else 0)
  if info['file']=='lot_02_partie_01.json':
   notes=[n for n in w['nodes'] if n['type']=='Note'];assert len(notes)==1
   text=notes[0]['widgets_values'][0];text=text.replace('jusqu’à 14 générations RD Flow 64',f'jusqu’à {gens} générations RD Flow 64').replace('762/1000',f'{est}/1000')
   update_widget(notes[0],'text',text)
  out=dst/f'lot_{lot:02d}'/info['file'];out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
  entries.append({'lot':lot,'file':info['file'],'saves':saves,'generators':gens,'ui_estimate':est,'source':str(d/info['file'])})
assert len(entries)==26 and counts['new_generators']==6 and counts['new_shaders']==12 and counts['split_books']==20
assert color_hits=={'cover':1,'band':1,'size':1} and counts['inverted_clean_book']==1,(color_hits,counts)
assert counts['replaced_generators']>=len(replacements)
assets=['reference_livre_64.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','couverture_aplatie_64_estimee.png']
for a in assets:(dst/'ressources'/a).write_bytes((root/'rdflow_lot_11'/a).read_bytes())
with (dst/'AUDIT_330.csv').open('w',newline='',encoding='utf-8') as f:
 writer=csv.writer(f);writer.writerow(['index','enchantement','effet_source','decision','raison','ancien_prompt_principal','nouveau_prompt_principal'])
 for e in items:
  name=e['enchantment'];v=get_subject(name);effect=lang.get('enchantment.deep_lucky_block.'+name+'.desc') or translations.get(name,'')
  assert effect,(name,'missing description');effect=re.sub(r'§.', '',effect)
  old=main_old(e);new=caption(v[0]) if v else old
  writer.writerow([e['index'],name,effect,'corrigé' if v else 'conservé',v[2] if v else 'Concept existant conservé après comparaison avec le texte de l’effet ; rendu non vérifié.',old,new])
lines=['# Corrections ciblées','',"Les corrections sont des prompts et réglages de workflow ; elles ne sont pas des images rendues. Les familles d’évolution conservent leur générateur commun.",'']
for name,e in byname.items():
 v=get_subject(name)
 if v:lines += [f"## {e['index']:03d} — {name}",'',v[2],'',f'**Nouveau sujet :** {v[0]}','']
(dst/'CORRECTIONS.md').write_text('\n'.join(lines))
idxsum=collections.defaultdict(lambda:collections.Counter())
for e in entries:
 s=idxsum[e['lot']];s['parts']+=1;s['saves']+=e['saves'];s['generators']+=e['generators']
readme='''# Lots 1 à 11 — concepts revus pour leur lisibilité

Ces 26 JSON remplacent les anciennes parties : **importer chaque JSON séparément**, sans fusionner ni exécuter les anciennes versions en parallèle. `AUDIT_330.csv` réunit les effets source, les concepts conservés ou corrigés et les prompts avant/après. `CORRECTIONS.md` explique les corrections ciblées.

Pour Inverted Arrows : flèche Minecraft gris/bois/blanc devant un grand symbole rouge-orange de demi-tour vers la gauche ; couverture bleu-gris et bandeau beige au lieu du violet arbitraire. Les petits motifs satellites sont masqués pour dégager la couverture ; leur générateur reste connecté et peut donc toujours être facturé. Ce sont des consignes, pas une image déjà produite.

Les trois améliorations de vol de vie Bloodthirst / Bloodthirsty / Blood-Drinker's Edge conservent leur base commune. Blood Pact (dépense de vie), Blood Transfusion (soigne la cible) et Blood Edge (vol de vie + poison) ont leurs propres générateurs : ce ne sont pas les mêmes effets ni les trois paliers enregistrés de la famille. Cela ajoute six générations RD possibles au lot 2. Leurs couleurs de sprite ne sont plus écrasées par l'ancienne teinte commune.

Les auras existantes, leurs masques, le fondu, la marge transparente et les ombres, y compris sur le ruban, sont conservés. Leur contraste est calculé avant transparence, pas garanti sur tous les fonds. Les prompts ne garantissent pas que RD Flow dessine correctement les symboles ni qu'ils soient visibles après projection sur le livre.

**Ancienne limite du lot 1 inchangée :** Advanced Sharpness, Ultra Sharpness, Extreme Sharpness et Supreme Sharpness s'arrêtent à 10 niveaux dans les JSON, contre 25, 15, 20 et 100 déclarés. Les 120 niveaux manquants ne sont pas ajoutés ici.

Les `LoadImage` gardent leurs noms hachés ; vérifier les ressources et, au besoin, sélectionner les fichiers dans `ressources/`. `couverture_aplatie_64_estimee.png` est indicative, pas une entrée du calcul. Vérifier le coût et la compatibilité Cloud avant lancement. Aucun rendu RD Flow, GPU, Cloud ou Minecraft n'a été effectué pour cette révision.

| Lot | Parties | PNG prévus | Générations RD possibles |
|---|---:|---:|---:|
'''
for lot in range(1,12):
 s=idxsum[lot];readme+=f"| {lot:02d} | {s['parts']} | {s['saves']} | {s['generators']} |\n"
readme+='\n## Parties et liens UI estimés\n\n'
for e in entries:readme+=f"- `lot_{e['lot']:02d}/{e['file']}` : {e['saves']} PNG, {e['generators']} générations, {e['ui_estimate']} liens UI estimés.\n"
(dst/'LISEZ-MOI.md').write_text(readme)
(dst/'INDEX.md').write_text('\n'.join(f"- [Lot {e['lot']:02d} — {e['file']}](lot_{e['lot']:02d}/{e['file']}) : {e['saves']} PNG, {e['generators']} générations, {e['ui_estimate']} liens UI estimés." for e in entries)+'\n')
zipname=root/'rdflow_lots_01_11_lisibles.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(dst.rglob('*')):
  if f.is_file():z.write(f,arcname=f.relative_to(dst).as_posix())
with zipfile.ZipFile(zipname) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={f.relative_to(dst).as_posix() for f in dst.rglob('*') if f.is_file()}
 for f in dst.rglob('*'):
  if f.is_file():assert z.read(f.relative_to(dst).as_posix())==f.read_bytes()
print('PASS',dict(counts),'changed enchantments',len(D)+len(ALIASES)+len(SPLIT),'parts',len(entries),'generators',sum(e['generators'] for e in entries),'PNGs',sum(e['saves'] for e in entries),'max links',max(e['ui_estimate'] for e in entries),'zip bytes',zipname.stat().st_size)
