#!/usr/bin/env python3
"""Apply the requested green-and-white healing direction to Blood Transfusion only."""
from pathlib import Path
import copy,csv,json,shutil,uuid,zipfile
root=Path('deliverables');source=root/'rdflow_lots_01_02_revue_symboles';out=root/'rdflow_lots_01_02_soin_vert'
shutil.copytree(source,out,dirs_exist_ok=True)
cover='#C5F2C8';ribbon='#FAFFFA'
main_subject='One large, unmistakable vivid green healing plus sign, with a thick dark-green outline, broad equal arms, and a restrained white highlight. The cross occupies most of the icon and is the only central symbol.'
minor_subject='One small, clearly recognizable green healing plus sign with a dark-green outline and a small white highlight.'
main=('One clear 64 by 64 Minecraft-style pixel-art icon on a transparent background. '+main_subject+' '
      'The cross represents healing another living target, never harm or self-drain. Keep the complete cross centered and legible with crisp, chunky square pixels and no antialiasing. '
      'Use only healing greens and white. Do not add a red heart, blood, sword, shield, hand, monster, letters, frame, or unrelated symbols.')
minor=('One small Minecraft-style pixel-art healing symbol on a transparent 64 by 64 canvas. '+minor_subject+' '
       'The complete plus sign must be readable. Use healing greens and white, with crisp stepped pixels. No red, heart, shield, sword, text, border, or extra object.')
aura=('Create one soft green healing energy aura in native 64 by 64 pixel art on a transparent canvas behind an invisible isometric book. '
      'Two thin, translucent emerald-green healing currents gently move outward to the right, with two small, distinct green healing plus signs as particles near the currents. '
      'Keep the plus signs recognizable, not a frame or a solid shape; use layered green and white light with a darker green core and gently fading transparency. '
      'Leave the center open, keep three fully transparent pixels at every canvas edge, and fade the energy before the edges. '
      'No red blood, red hearts, damage flashes, shield, opaque squares, dripping liquid, scene, text, blur, or generic circular ring.')
icon_palette='#11753B, #3DCB6F, #E9FFEE';aura_palette='#146B39, #38AF64, #8DE5A5'
p=out/'lot_02/lot_02_partie_01.json';w=json.loads(p.read_text());touched=[]
for n in w['nodes']:
 title=n.get('title','')
 if not title.startswith('035 '):continue
 if n['type']=='PrimitiveInt':
  if ' — couleur couverture ' in title:n['widgets_values'][0]=int(cover[1:],16);touched.append('cover')
  elif ' — couleur bandeau ' in title:n['widgets_values'][0]=int(ribbon[1:],16);touched.append('ribbon')
 if n['type']=='RDFlow64Generate':
  if ' — sprite motif ' in title:caption,palette,key=main,icon_palette,'main'
  elif ' — sprite minor ' in title:caption,palette,key=minor,icon_palette,'minor'
  elif ' — sprite aura ' in title:caption,palette,key=aura,aura_palette,'aura'
  else:continue
  n['widgets_values'][0]=caption;n['widgets_values'][-1]=palette
  n['widgets_values_named']['caption']=caption;n['widgets_values_named']['palette']=palette;touched.append(key)
assert sorted(touched)==['aura','cover','main','minor','ribbon'],touched
p.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
# Extract the ten outputs and their real dependency closure. No other book is included.
ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};saves=[n['id'] for n in w['nodes'] if n['type']=='SaveImage' and n['title'].startswith('035 blood_transfusion ')]
assert len(saves)==10;keep=set(saves);stack=list(saves)
while stack:
 for port in ns[stack.pop()].get('inputs',[]):
  if port.get('link') is not None:
   origin=ls[port['link']][1]
   if origin not in keep:keep.add(origin);stack.append(origin)
links=[l for l in w['links'] if l[1] in keep and l[3] in keep];lids={l[0] for l in links};nn=[]
for n in w['nodes']:
 if n['id'] not in keep:continue
 n=copy.deepcopy(n)
 for output in n.get('outputs',[]):
  if output.get('links') is not None:output['links']=[lid for lid in output['links'] if lid in lids]
 nn.append(n)
solo=copy.deepcopy(w);solo.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'blood-transfusion-green-healing-v1')),nodes=nn,links=links,last_node_id=max(keep),last_link_id=max(lids),groups=[g for g in w.get('groups',[]) if g.get('id')==35])
sp=out/'correctif_blood_transfusion';sp.mkdir(exist_ok=True);(sp/'blood_transfusion_seul_10_niveaux.json').write_text(json.dumps(solo,ensure_ascii=False,indent=2)+'\n')
def estimate(w):return sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader')
assert estimate(solo)<=850
# Keep the one-by-one decision log consistent with the new actual nodes.
csvpath=out/'REVUE_60.csv'
with csvpath.open(encoding='utf8',newline='') as f:rd=csv.DictReader(f);fields=rd.fieldnames;rows=list(rd)
r=next(r for r in rows if int(r['index'])==35)
r['ancien_symbole']=r['symbole_revu'];r['symbole_revu']=main_subject
r['raison_individuelle']='La cible touchée est soignée sans subir les dégâts de ce coup : croix vertes explicites sur livre vert clair et blanc, comme demandé.'
r['couverture_avant']=r['couverture_revue'];r['couverture_revue']=cover;r['ruban_revu']=ribbon
r['aura_revue']='Flux de soin vert sortant, avec deux petites croix vertes ; pas de rouge ni de gouttes de sang.'
with csvpath.open('w',encoding='utf8',newline='') as f:wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader();wr.writerows(rows)
mdpath=out/'REVUE_60.md';lines=mdpath.read_text().splitlines();found=0
for i,l in enumerate(lines):
 if l.startswith('| 035 |'):
  lines[i]='| 035 | `blood_transfusion` | Le coup soigne la cible sans lui infliger ses dégâts : couverture vert clair et blanche, grandes croix de soin vertes. | Lueur de soin verte sortante avec petites croix vertes. |';found+=1
assert found==1;mdpath.write_text('\n'.join(lines)+'\n')
indexpath=out/'INDEX_PARTIES.json';idx=json.loads(indexpath.read_text());idx['correctif_blood_transfusion']={'enchantment':'blood_transfusion','cover':cover,'ribbon':ribbon,'standalone':str((sp/'blood_transfusion_seul_10_niveaux.json').relative_to(out)),'levels':10,'generators':sum(n['type']=='RDFlow64Generate' for n in nn),'ui_estimate':estimate(solo)};indexpath.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+'\n')
readmepath=out/'LISEZ-MOI.md';readme=readmepath.read_text();needle='## Niveaux manquants'
addition='''## Correctif Blood Transfusion

Le coup annule ses dégâts et soigne la créature touchée. Selon la demande, la couverture est vert clair `#C5F2C8`, le ruban blanc `#FAFFFA` et l’emblème est une croix de soin verte. Les petits motifs et l’aura portent aussi des croix vertes ; la lueur est verte et blanche, sans sang rouge. L’aura reste active aux niveaux 5 à 10 comme avant.

Pour régénérer uniquement ces 10 textures, importer `correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json` et utiliser les ressources fournies. La partie complète `lot_02/lot_02_partie_01.json` contient elle aussi le correctif : choisir la partie complète **ou** le JSON isolé, inutile de lancer les deux pour Blood Transfusion. Le générateur peut ne pas respecter les prompts ; aucun rendu n’a été vérifié.

'''
assert needle in readme;readme=readme.replace(needle,addition+needle,1);readmepath.write_text(readme)
zfile=root/'rdflow_lots_01_02_soin_vert.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
with zipfile.ZipFile(zfile) as z:assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
print('PASS Blood Transfusion: 10 outputs; isolated job',estimate(solo),'estimated UI links;',sum(n['type']=='RDFlow64Generate' for n in nn),'RD generators; ZIP',zfile.stat().st_size)
