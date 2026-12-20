#!/usr/bin/env python3
"""Add an on-canvas manual image loading guide without altering computation."""
from pathlib import Path
import copy,json,shutil,uuid
src=Path('deliverables/retouche_6_zones_geometrie');dst=Path('deliverables/retouche_6_zones_masques_guides');dst.mkdir(parents=True,exist_ok=True)
for item in src.iterdir():
 if item.is_dir():shutil.copytree(item,dst/item.name,dirs_exist_ok=True)
 elif item.suffix!='.json' or item.name!='workflow_100_livres_6_passes_geometrie.json':shutil.copy2(item,dst/item.name)
w=json.loads((src/'workflow_100_livres_6_passes_geometrie.json').read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':explicit-mask-loading-guide-v1'))
n={i['id']:i for i in w['nodes']}
files=[(975,'01_couverture_superieure.png','couverture supérieure'),(978,'02_ruban_superieur.png','ruban supérieur'),(981,'03_boucle_doree.png','boucle'),(984,'04_ruban_inferieur.png','ruban inférieur'),(987,'05_pages_avant.png','pages avant/gauche'),(990,'06_pages_droite.png','pages droite'),(993,'07_effets_final.png','effets position 5'),(5109,'08_effets_positions_3_4_5.png','effets positions 3 à 5'),(5112,'09_effets_positions_2_3_4_5.png','effets positions 2 à 5')]
for j,(i,f,label) in enumerate(files,1):
 assert n[i]['widgets_values'][0]==f
 n[i]['title']=f'CHARGER MASQUE {j:02d} — NŒUD {i} — {f}'
n[54]['title']='IMAGE RÉFÉRENCE DU LIVRE — NŒUD 54 — vérifier / charger ton image originale'
n[78]['title']='MASQUE ORIGINAL DE SÉPARATION — NŒUD 78 — vérifier / charger ton masque original'
# Put the last two loaders and their conversion nodes immediately below the first seven.
for i,y in [(5109,-120),(5110,-120),(5112,120),(5113,120)]:n[i]['pos'][1]=y
lines=['# OÙ METTRE CHAQUE IMAGE — CHARGEMENT MANUEL','','Décompresse le ZIP. Les PNG sont dans le dossier `masques`. Le JSON ne les téléverse pas.','', 'Pour chaque ligne : repère le nœud vert indiqué juste à droite de cette note, ouvre-le puis téléverse/sélectionne le PNG exact. Ne modifie pas ses câbles.','']
lines += [f'- **Nœud {i} — masque {j:02}** : `{f}` — {label}.' for j,(i,f,label) in enumerate(files,1)]
lines += ['', '**À vérifier aussi :** nœud 54 = image de référence originale ; nœud 78 = ton masque original de séparation, pas un des neuf PNG ci-dessus. Leurs anciens noms Cloud ne garantissent pas que les bonnes images sont présentes.', '', 'Option : pour désactiver tous les débordements, charge `effets_desactives.png` à la place des fichiers 07, 08 et 09 dans les nœuds 993, 5109 et 5112.', '', 'Les nœuds sont déjà reliés : ne pas brancher directement la sortie MASK des PNG, les conversions nécessaires sont déjà prévues. Les consignes 3D et les six passes restent inchangées. Aucun essai Comfy Cloud réalisé.']
text='\n'.join(lines)
new=copy.deepcopy(n[973]);new.update(id=w['last_node_id']+1,pos=[-2600,-1800],size=[750,1160],order=max(x.get('order',0) for x in w['nodes'])+1,title='LISEZ-MOI — CHARGER LES IMAGES DANS LES NŒUDS',widgets_values=[text],widgets_values_named={'text':text});w['nodes'].append(new);w['last_node_id']=new['id']
out=dst/'workflow_100_livres_masques_a_charger.json';out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
readme=dst/'LISEZ-MOI.md';s=readme.read_text();s=s.replace('3. Charger dans chaque nœud l’image correspondante du dossier `masques` :','3. Charger dans chaque nœud l’image correspondante du dossier `masques` : cette même liste est désormais inscrite directement dans la note « LISEZ-MOI — CHARGER LES IMAGES DANS LES NŒUDS » du workflow, à gauche des neuf chargeurs verts. Les noms sont aussi inscrits dans leurs titres.');readme.write_text(s)
print('wrote',out,'new guide note id',new['id'])
