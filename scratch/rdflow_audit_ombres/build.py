#!/usr/bin/env python3
"""Restore user-calculated shadow behavior and audit actual delivered graphs."""
from pathlib import Path
import json,collections,re,uuid,shutil,zipfile
src=Path('deliverables/rdflow_lots_harmonises');root=Path('deliverables/rdflow_lots_audites_ombres');root.mkdir(parents=True,exist_ok=True)
item=[]
for lot in range(1,6):item+=json.loads(Path(f'scratch/rdflow_lots_harmonises/ordre_lot_{lot:02d}.json').read_text())
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text());byname={e['enchantment']:e for e in plan['records']}
assert len(item)==150
base='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,0.0,0.0,1.0);'
blocked='fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);'
shblocked='if(bookAlpha>0.5){if(castShadow.g<0.5 && masks.r<0.5)result.rgb*=1.0-masks.g*'
shbase='if(bookAlpha>0.5){result.rgb*=1.0-masks.g*'
# Two auras previously used identical captions despite being distinct effects.
# Preserve seed, palette and generator count, but give each an actual direction.
aura_extra={
 '034 blood_pact — sprite aura — seed 1002':' A long hooked crimson filament curls inward from the upper left, while a shorter warm pulse rises from the lower right.',
 '035 blood_transfusion — sprite aura — seed 1002':' Two pale rose currents flow outward to the right in distinct stepped bands, with a few connected luminous droplets.',
}
all_nodes=[];all_data={};counts=collections.Counter()
for source in sorted(src.glob('lot_*_partie_*.json')):
 w=json.loads(source.read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-restauration-ombre-v1-'+w['id']))
 ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
 def previous(node,port):
  inp=next(i for i in node['inputs'] if i['name']==port);l=links[inp['link']];return ns[l[1]]
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='RDFlow64Generate' and title in aura_extra:
   n['widgets_values'][0]+=aura_extra[title]
   if n.get('widgets_values_named') is not None:n['widgets_values_named']['caption']=n['widgets_values'][0]
   counts['aura_prompts_improved']+=1
  if n['type']=='GLSLShader':
   code=n['widgets_values'][0]
   if 'composition couverture et livre' in title:
    assert code.count(blocked)==1;code=code.replace(blocked,base);counts['book_shaders']+=1
   elif 'aura derrière et ombres finales' in title:
    assert code.count(shblocked)==1;code=code.replace(shblocked,shbase);counts['final_shaders']+=1
   else:continue
   n['widgets_values'][0]=code
   if n.get('widgets_values_named') is not None:n['widgets_values_named']['fragment_shader']=code
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   ix=int(title[:3]);e=item[ix-1];d=all_data.setdefault(ix,{'index':ix,'enchantment':e['enchantment'],'family':e['family'],'levels':e['levels'],'aura_levels':e['aura_levels'],'logo_percent':e['logo_percent'],'small_sprites_visible':e['show_minors']})
   for port,key in (('images.image1','main'),('images.image2','minor')):
    normal=previous(n,port);gen=previous(normal,'images.image0');assert gen['type']=='RDFlow64Generate'
    v={'title':gen['title'],'prompt':gen['widgets_values'][0],'seed':gen['widgets_values'][1],'palette':gen['widgets_values'][-1]}
    assert d.setdefault(key,v)==v
   for port,key in (('ints.u_int0','cover'),('ints.u_int1','ribbon'),('ints.u_int2','buckle'),('ints.u_int3','pages')):
    val=previous(n,port)['widgets_values'][0];assert d.setdefault(key,val)==val
   counts['composition_records']+=1
  elif n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   ix=int(title[:3]);e=item[ix-1]
   if e['aura_levels']:
    gen=previous(n,'images.image1');assert 'sprite aura' in gen['title']
    val={'title':gen['title'],'prompt':gen['widgets_values'][0],'seed':gen['widgets_values'][1],'palette':gen['widgets_values'][-1]}
    d=all_data.setdefault(ix,{'index':ix,'enchantment':e['enchantment'],'family':e['family'],'levels':e['levels'],'aura_levels':e['aura_levels'],'logo_percent':e['logo_percent'],'small_sprites_visible':e['show_minors']})
    assert d.setdefault('aura',val)==val
 all_nodes.extend(w['nodes'])
 (root/source.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
assert counts=={'aura_prompts_improved':2,'book_shaders':598,'final_shaders':598,'composition_records':598}
assert len(all_data)==150
copyfiles=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png','PLAN_BOUCLES_449.md','plan_boucles_449.json','INDEX_PARTIES.json','CHOIX_DES_LOGOS_ET_AURAS.md','PROMPTS_ET_EFFETS.md']
for f in copyfiles:shutil.copyfile(src/f,root/f)
plan_doc=root/'PLAN_BOUCLES_449.md';text=plan_doc.read_text()
a='Les faiblesses d’aura des lots 1 à 4 n’ont **pas** été corrigées par cette modification ; le lot 5 conserve la version auras/vision.'
b='Les cinq lots emploient le shader d’aura remanié ; son résultat et sa visibilité réelle restent à vérifier.'
assert a in text;plan_doc.write_text(text.replace(a,b))
readme=(src/'LISEZ-MOI.md').read_text()
old="La silhouette, le bandeau, la boucle et les pages restent protégés ; l'ombre finale exclut les zones protégées pour garder la teinte du ruban constante d'un niveau à l'autre."
new="La silhouette et la composition du bandeau, de la boucle et des pages restent inchangées par le motif. **L’ombre calculée dans le masque d’origine s’applique aussi au ruban et aux autres zones concernées**, comme demandé ; sa teinte apparente peut donc varier avec le niveau."
assert old in readme;readme=readme.replace(old,new)
readme=readme.replace('Les rubans ont une couleur par enchantement, fixe entre ses niveaux et réglable par `couleur bandeau`.', 'Les rubans ont une couleur de base par enchantement, fixe entre ses niveaux et réglable par `couleur bandeau` ; l’ombre prévue par le masque peut ensuite en modifier la teinte visible.')
readme=readme.replace('Consulter `CHOIX_DES_LOGOS_ET_AURAS.md`, `PROMPTS_ET_EFFETS.md` et `PLAN_BOUCLES_449.md` pour les détails.', 'Consulter `AUDIT_PROMPTS_COULEURS_AURAS.md` avant utilisation : tous les prompts ne sont pas uniques par enchantement, car certaines familles partagent la même base. Consulter aussi `CHOIX_DES_LOGOS_ET_AURAS.md`, `PROMPTS_ET_EFFETS.md` et `PLAN_BOUCLES_449.md`.')
(root/'LISEZ-MOI.md').write_text(readme)
allrec=[all_data[i] for i in range(1,151)]
for key in ('main','minor'):
 d=collections.defaultdict(list)
 for e in allrec:d[e[key]['prompt']].append(e['enchantment'])
 assert len(d)==125
 grouped=[x for x in d.values() if len(x)>1];assert len(grouped)==13
allgen=[n for n in all_nodes if n['type']=='RDFlow64Generate'];main=[n for n in allgen if 'sprite motif' in n['title']];minor=[n for n in allgen if 'sprite minor' in n['title']];aura=[n for n in allgen if 'sprite aura' in n['title']]
assert [len(main),len(minor),len(aura)]==[125,125,46] and len({n['widgets_values'][0] for n in aura})==46
for n in allgen:assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
assert all(not n['widgets_values'][-1] for n in main+minor) and all(n['widgets_values'][-1] for n in aura)
def subject(p):
 p=p.split(' The complete subject is centered')[0]
 for prefix in ('A native 64 by 64 pixel art icon with crisp square pixels and hard stepped outlines. ','Native 64 by 64 pixel art with crisp square stepped pixels. '):p=p.removeprefix(prefix)
 return p
main_subject=[len(subject(e['main']['prompt']).split()) for e in allrec];minor_subject=[len(subject(e['minor']['prompt']).split()) for e in allrec]
assert min(main_subject)==17 and max(main_subject)==73 and sum(n<=12 for n in minor_subject)==105
report='''# Audit des prompts, couleurs, auras et ombres

## Ombre restaurée

Sur les 598 compositions, le shader d'origine applique de nouveau l'ombre finale selon la valeur du masque d'ombres, y compris sur le ruban et toute autre zone que ce masque couvre. Le coefficient progressif et les données des masques ne sont pas changés. La couleur de base du ruban est fixe, mais son apparence ombrée peut changer selon le niveau. Aucun rendu réel ou GPU n'a été effectué.

## Résultat de la vérification des prompts

**Les 150 enchantements n'ont pas chacun un prompt de logo différent.** Les 13 familles ci-dessous partagent intentionnellement leurs vrais générateurs et prompts de base : il y a 125 prompts/générateurs de logo distincts pour 150 enchantements, et aussi 125 pour les sprites complémentaires. Les couleurs et/ou dimensions sont réglées séparément. Ceci était destiné à conserver la même forme dans une famille, notamment l'épée des Sharpness ; il faut choisir si cette contrainte doit céder la place à un générateur et prompt uniques pour chaque enchantement.

'''
for key,label in [('main','Emblèmes'),('minor','Petits sprites')]:
 d=collections.defaultdict(list)
 for e in allrec:d[e[key]['prompt']].append(e['enchantment'])
 if key=='main':
  for group in d.values():
   if len(group)>1:report+='- '+', '.join('`'+x+'`' for x in group)+'\n'
report+='''
Les prompts de logo complets font 150 à 200 mots et ceux des petits sprites 136 à 160 mots. **La longueur ne prouve pas un niveau de détail satisfaisant** : beaucoup de phrases sont communes. La partie décrivant spécifiquement le sujet principal fait 17 à 73 mots ; celle du petit sprite est de 12 mots ou moins pour 105 enchantements. Les petits objets méritent donc un travail de description plus précis. Quarante enchantements ne les affichent pas, mais les calculs restent dans les graphes.

Les palettes RD Flow des logos et petits sprites sont vides : leurs prompts peuvent décrire certaines couleurs, mais le modèle n'est pas verrouillé à une palette. On ne peut donc pas garantir les couleurs ni la reconnaissance de ses dessins sans rendu réel.

## Colorimétrie des parties

Chaque enchantement a un réglage RVB de couverture et de bandeau (150 de chaque), fixe comme valeur d'entrée entre ses niveaux. Le bandeau reçoit ensuite l'ombre du masque. Les 150 boucles ont aussi un réglage : 22 recolorées, 128 à l'original. Les 150 réglages de pages et d'aura sont actuellement sur `16777216` : **pages originales et couleurs issues du sprite d'aura**, pas des couleurs personnalisées définies pour chaque livre. Les couleurs d'aura sont guidées par la palette envoyée au générateur, sans garantie visuelle. Les masques locaux ne sont pas prouvés identiques aux ressources Cloud hachées.

## Auras

46 enchantements ont un générateur d'aura, avec les niveaux listés dans `CHOIX_DES_LOGOS_ET_AURAS.md` ; tous n'en ont pas à chaque niveau. Les 46 utilisent seed 1002 et une palette, et leurs 46 prompts sont maintenant distincts : ceux de `blood_pact` et `blood_transfusion` ont été précisés pour ne plus reproduire respectivement ceux de `bloodthirst` et `bloodthirsty`. Les autres paramètres de génération sont inchangés. Le shader ne peut pas créer une aura si le sprite est vide, et aucune visibilité réelle n'a été vérifiée.

## Limites

Tests structurels, arithmétiques sur masques locaux et syntaxe uniquement : aucun sprite RD Flow, shader GPU, rendu Minecraft ou job Cloud n'a été exécuté. **Coût réel inconnu**. La projection reste approximative.
'''
(root/'AUDIT_PROMPTS_COULEURS_AURAS.md').write_text(report)
(root/'audit_detaille_150.json').write_text(json.dumps(allrec,ensure_ascii=False,indent=2)+'\n')
parts=json.loads((root/'INDEX_PARTIES.json').read_text());common=['LISEZ-MOI.md','AUDIT_PROMPTS_COULEURS_AURAS.md','audit_detaille_150.json']+copyfiles
for lot in range(1,6):
 files=common+[p['file'] for p in parts if p['lot']==lot];out=Path(f'deliverables/rdflow_lot_{lot:02d}_ombres_retablies.zip')
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:z.write(root/f,arcname=f)
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 print('archive',out,out.stat().st_size)
files=common+[p['file'] for p in parts];out=Path('deliverables/rdflow_lots_01_05_ombres_retablies.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(root/f,arcname=f)
with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==set(files)
print('PASS restored shadow',counts,'total archive',out.stat().st_size)
