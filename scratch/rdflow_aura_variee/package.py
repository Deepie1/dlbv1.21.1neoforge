from pathlib import Path
import json,shutil,zipfile
root=Path('deliverables/rdflow_aura_variee'); src=Path('deliverables/rdflow_aura_variee_full')
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
for f in assets:shutil.copyfile(src/f,root/f)
index=json.loads(Path('scratch/rdflow_aura_variee/index.json').read_text())
for lot in (1,2):
 old=Path(f'deliverables/rdflow_30_partitions/LISEZ_LOT_{lot:02d}.md').read_text()
 old=old.replace(f'# Lot {lot:02d} — trois workflows pour rester sous la limite Cloud',f'# Lot {lot:02d} — auras variées, trois workflows')
 old=old.replace('## Qualité et coût\n\nAucun shader de composition, aucun prompt RD Flow, aucun masque, paramètre de couleur ou de génération n’a été modifié : ces fichiers sont des sous-graphes des deux workflows précédents. Les sprites de famille restent ensemble. Seed **1002 fixe**, RD Flow 64, batch 1, 16 étapes, sorties PNG **64 × 64** uniquement. Les auras en transparence et leur progression restent celles de la version précédente.', '''## Auras et qualité

Les prompts et les shaders de composition des auras ont été modifiés pour proposer des silhouettes et des directions distinctes : fumée, croissant, rayons, bandes de vent, flammes, vrilles, impacts, etc. Le profil et le placement varient aussi au fil des niveaux où l’aura est active. Certains enchantements gardent volontairement une aura tardive ou aucune aura. Ce sont des **images fixes** : le mouvement est suggéré, pas animé.

Les autres paramètres, le nombre de générations, les familles, les niveaux, les masques et les sorties sont conservés par rapport à la version partitionnée précédente. Seed **1002 fixe**, RD Flow 64, batch 1, 16 étapes, uniquement des textures finales PNG **64 × 64**. Des aperçus techniques internes peuvent néanmoins être produits par les nœuds GLSL. L’échantillonnage nearest peut faire perdre de petits détails.

La variation a été vérifiée sur des données synthétiques, pas sur les sprites RD Flow réels. Une aura peut rester discrète ou disparaître si son sprite généré ne recouvre pas la zone extérieure du livre ; les silhouettes, les couleurs et la progression ne sont pas garanties sans rendu. La référence de couverture redressée est approximative (195 cases sur 256 observées, 61 estimées).

## Coût''')
 old=old.replace('Les graphes ont été contrôlés hors ligne : liaisons, noms des sorties, seed, paramètres des générateurs, shaders identiques aux originaux, couverture des 30 enchantements et familles regroupées. La syntaxe des shaders a été vérifiée après adaptation GLSL ES 3.10.', 'Les graphes ont été contrôlés hors ligne : liaisons, sorties, seed, paramètres, familles et 30 enchantements. Les modifications par rapport aux anciens graphes se limitent aux prompts et shaders d’aura. Les partitions préservent tous les calculs des nouveaux graphes complets. Les profils ont été comparés sur un sprite synthétique ; la syntaxe des shaders a été vérifiée après adaptation GLSL ES 3.10, pas sur le GPU Cloud.')
 notice=root/f'LISEZ_LOT_{lot:02d}.md';notice.write_text(old)
 zpath=Path(f'deliverables/rdflow_auras_variees_lot_{lot:02d}.zip')
 with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.write(notice,f'lot_{lot:02d}/LISEZ-MOI.md')
  for p in [x for x in index if x['lot']==lot]:z.write(root/p['file'],f'lot_{lot:02d}/{p["file"]}')
  for a in assets:z.write(root/a,f'lot_{lot:02d}/{a}')
 with zipfile.ZipFile(zpath) as z:
  assert z.testzip() is None and len(z.namelist())==8
 print(zpath,zpath.stat().st_size,'bytes',len(z.namelist()),'files')
