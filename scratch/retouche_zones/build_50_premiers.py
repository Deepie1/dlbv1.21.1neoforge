#!/usr/bin/env python3
"""Retain the complete upstream graph of the first 50 original outputs."""
from pathlib import Path
import collections,copy,json,re,uuid
src=Path('deliverables/retouche_6_zones_individualisee/workflow_livres_masques_et_matieres_individualisees.json')
out=Path('deliverables/retouche_50_premiers/workflow_50_premiers_livres_6_passes.json')
w=json.loads(src.read_text());nodes={n['id']:n for n in w['nodes']}
outputs=[9,76]+[99+(i-3)*9 for i in range(3,51)]
assert len(outputs)==50 and all(nodes[i]['type']=='SaveImage' and nodes[i].get('mode',0)==0 for i in outputs)
parents=collections.defaultdict(list)
for _,s,_,d,_,_ in w['links']:parents[d].append(s)
keep=set();todo=outputs.copy()
while todo:
 i=todo.pop()
 if i in keep:continue
 keep.add(i);todo.extend(parents[i])
# Retain both user's on-canvas notes and the unused ninth mask loader, so its
# selected Cloud asset is not lost. Only its now-unused cable is removed.
keep.update([973,5128,5112])
links=[l for l in w['links'] if l[1] in keep and l[3] in keep];linkids={l[0] for l in links}
wn=[]
for node in w['nodes']:
 if node['id'] not in keep:continue
 node=copy.deepcopy(node)
 for v in node.get('outputs',[]):
  if v.get('links') is not None:v['links']=[k for k in v['links'] if k in linkids]
 for v in node.get('inputs',[]):
  assert v.get('link') is None or v['link'] in linkids,(node['id'],v)
 wn.append(node)
w['nodes']=wn;w['links']=links;w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':first-50-physical-pruning-v1'))
w['last_node_id']=max(n['id'] for n in wn);w['last_link_id']=max(linkids)
# Remove the labels for the deleted output branches from the canvas.
groups=[]
for g in w.get('groups',[]):
 m=re.match(r'^(\d{3})\s*[—–-]',g.get('title',''))
 if not m or int(m.group(1))<=50:groups.append(g)
w['groups']=groups
ns={n['id']:n for n in wn}
text=('50 PREMIÈRES PLANCHES — 6 PASSES PAR PLANCHE\n\n'
'Ce workflow contient seulement les sorties 001 à 050 du JSON précédent : de Supreme Sharpness à Weakness Trauma. '
'Les autres branches de génération ont été supprimées, pas simplement désactivées. '
'Les mêmes prompts, palettes, explications de géométrie et de matière, masques, réglages et six passes ont été conservés.\n\n'
'50 sorties actives représentent 300 KSampler de 50 étapes : la durée et le coût peuvent rester très élevés. '
'Ce découpage n’a pas été exécuté dans Comfy Cloud et ne garantit pas la disparition du délai Fetch timeout. '
'Vérifier la file avant de relancer pour éviter un doublon.\n\n'
'Les sélections d’images Cloud sont reprises du JSON fourni, mais leur disponibilité n’est pas garantie. '
'Vérifier référence 54, masque original 78 et LoRA 974 ; voir l’autre note pour les PNG de zones. '
'Le masque 09 est conservé comme chargeur mais n’est utilisé par aucune des 50 premières sorties. '
'Pas de contrôle visuel ni de boucle automatique ; aucun découpage ni redimensionnement final.')
ns[973]['title']='À LIRE — 50 PREMIÈRES PLANCHES, 6 PASSES CHACUNE'
ns[973]['widgets_values']=[text];ns[973]['widgets_values_named']={'text':text}
text=('## IMAGES DES MASQUES — 50 PREMIÈRES PLANCHES\n\n'
'Les noms de fichiers déjà sélectionnés dans ton JSON ont été conservés ; vérifie les aperçus. '
'Si une image manque, charge le PNG correspondant dans le nœud indiqué. Le JSON ne téléverse pas les PNG. '
'Le kit de masques est disponible séparément. Ne modifie pas les câbles.\n\n'
'- **975** : `01_couverture_superieure.png`\n'
'- **978** : `02_ruban_superieur.png`\n'
'- **981** : `03_boucle_doree.png`\n'
'- **984** : `04_ruban_inferieur.png`\n'
'- **987** : `05_pages_avant.png`\n'
'- **990** : `06_pages_droite.png`\n'
'- **993** : `07_effets_final.png`\n'
'- **5109** : `08_effets_positions_3_4_5.png`\n'
'- **5112** : `09_effets_positions_2_3_4_5.png` — conservé mais non utilisé pour les sorties 001–050.\n\n'
'Vérifie aussi l’image de référence au **54** et ton masque original de séparation au **78**. '
'Pour désactiver tous les débordements utilisés ici, charge `effets_desactives.png` aux nœuds **993 et 5109**. '
'Les masques sont déjà reliés par leurs conversions de canal rouge.')
ns[5128]['title']='LISEZ-MOI — IMAGES À VÉRIFIER POUR LES 50 PLANCHES'
ns[5128]['widgets_values']=[text];ns[5128]['widgets_values_named']={'text':text}
ns[5112]['title']='CHARGER MASQUE 09 — NŒUD 5112 — NON UTILISÉ PAR 001–050'
out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('Created',out,'nodes',len(wn),'links',len(links),'bytes',out.stat().st_size)
