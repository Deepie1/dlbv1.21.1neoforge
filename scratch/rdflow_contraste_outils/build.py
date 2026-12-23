#!/usr/bin/env python3
"""Give active auras live cover-relative contrast and refine weapon/tool prompts."""
from pathlib import Path
import collections,copy,json,re,shutil,zipfile
from descriptions import MAIN,MINOR
from shaders import aura_contrast,supreme_gold
SRC=Path('deliverables/rdflow_lots_auras_transparentes');DST=Path('deliverables/rdflow_lots_contraste_outils')
DST.mkdir(parents=True,exist_ok=True)
for f in SRC.iterdir():
 if f.is_file():shutil.copyfile(f,DST/f.name)
old=json.loads((SRC/'audit_detaille_150.json').read_text());records=copy.deepcopy(old)
changes={};selected={}
for kind,table in [('main',MAIN),('minor',MINOR)]:
 groups=collections.defaultdict(list)
 for e in records:groups[e[kind]['title']].append(e)
 used=set()
 for title,group in groups.items():
  keys=[x['enchantment'] for x in group if x['enchantment'] in table]
  if not keys:continue
  assert len(keys)==1,(title,keys)
  key=keys[0];used.add(key);before=group[0][kind]['prompt'];marker=' The complete subject is centered'
  assert before.count(marker)==1 and all(x[kind]['prompt']==before for x in group)
  after=before.replace(marker,' '+table[key]+marker)
  # Trim generic filler only when necessary; retain subject-specific details.
  for filler in (' Its silhouette has a thick continuous outline and a few unmistakable features.', ' The major surfaces are distinct and easy to read.', ' Several related tones clearly show the material while keeping the dominant silhouette clear.'):
   if len(after.split())>200:
    assert after.count(filler)==1;after=after.replace(filler,'')
  assert len(after.split())<=200
  changes[title]=(before,after);selected[(kind,title)]=[x['enchantment'] for x in group]
  for e in group:e[kind]['prompt']=after
 assert used==set(table),(kind,set(table)-used)
assert len(changes)==len(MAIN)+len(MINOR)
counts=collections.Counter()
for f in sorted(SRC.glob('lot_*_partie_*.json')):
 w=json.loads(f.read_text());nodes={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='RDFlow64Generate' and title in changes:
   before,after=changes[title];assert n['widgets_values'][0]==before
   n['widgets_values'][0]=after
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['caption']==before;n['widgets_values_named']['caption']=after
   counts['tool_prompts']+=1
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   before=n['widgets_values'][0];after,changed=aura_contrast(before)
   if changed:
    # Connect the existing cover control to the previously unused aura input.
    image0=next(i for i in n['inputs'] if i['name']=='images.image0')
    link=links[image0['link']];book=nodes[link[1]]
    assert 'composition couverture et livre' in book['title']
    cover=next(i for i in book['inputs'] if i['name']=='ints.u_int0');oldlink=links[cover['link']]
    source=nodes[oldlink[1]];assert source['type']=='PrimitiveInt' and 'couleur couverture' in source['title']
    destindex=next(i for i,x in enumerate(n['inputs']) if x['name']=='ints.u_int1');inp=n['inputs'][destindex]
    assert inp['link'] is None
    w['last_link_id']+=1;lid=w['last_link_id'];assert lid not in links
    newlink=[lid,source['id'],oldlink[2],n['id'],destindex,'INT'];w['links'].append(newlink);links[lid]=newlink
    inp['link']=lid;source['outputs'][oldlink[2]]['links'].append(lid)
    n['widgets_values'][0]=after
    if n.get('widgets_values_named') is not None:
     assert n['widgets_values_named']['fragment_shader']==before;n['widgets_values_named']['fragment_shader']=after
    counts['aura_shaders']+=1;counts['cover_links']+=1
  if n['type']=='GLSLShader' and title.startswith('021 supreme_sharpness — niveau ') and 'composition couverture et livre' in title:
   before=n['widgets_values'][0];assert 'sampleBox(u_image2,p' not in before # no small motifs
   after=supreme_gold(before);n['widgets_values'][0]=after
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['fragment_shader']==before;n['widgets_values_named']['fragment_shader']=after
   counts['supreme_gold']+=1
 (DST/f.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
assert counts=={'tool_prompts':27,'aura_shaders':139,'cover_links':139,'supreme_gold':10},counts
(DST/'audit_detaille_150.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
# Keep per-enchantment descriptions synchronized, including all shared-family members.
text=(SRC/'PROMPTS_ET_EFFETS.md').read_text()
for a,b in zip(old,records):
 header=f"## {a['index']:03d} — {a['enchantment']}\n";start=text.index(header);end=text.find('\n## ',start+len(header));end=len(text) if end<0 else end
 section=text[start:end]
 for kind in ('main','minor'):
  p=a[kind]['prompt'];q=b[kind]['prompt']
  if p!=q:assert section.count(p)==1;section=section.replace(p,q)
 text=text[:start]+section+text[end:]
(DST/'PROMPTS_ET_EFFETS.md').write_text(text)
readme=(SRC/'LISEZ-MOI.md').read_text()
readme=readme.replace('Les 14 fichiers ont été modifiés pour les auras ; remplacer les versions précédentes plutôt que les mélanger. Voir `AUDIT_AURAS_TRANSPARENCE.md` pour les limites de ce correctif.',
'''Cette version ajoute un contraste calculé entre l'aura et le réglage de couverture, épaissit légèrement dans les prompts les épées et outils concernés, et rétablit la recoloration dorée de l'épée Supreme sans changer sa forme de base partagée. Remplacer les versions précédentes plutôt que les mélanger. Voir `AUDIT_CONTRASTE_OUTILS.md` et `AUDIT_AURAS_TRANSPARENCE.md` pour les limites.''')
(DST/'LISEZ-MOI.md').write_text(readme)
report=(SRC/'AUDIT_PROMPTS_COULEURS_AURAS.md').read_text()
minor_subject=[len(e['minor']['prompt'].split(' The complete subject is centered')[0].split()) for e in records]
minor_full=[len(e['minor']['prompt'].split()) for e in records]
report=report.replace('35 à 59 mots, et le prompt complet 152 à 176 mots', f'{min(minor_subject)} à {max(minor_subject)} mots, et le prompt complet {min(minor_full)} à {max(minor_full)} mots')
report=report.replace('Les bases partagées sont inchangées et les 125 générateurs existants sont conservés', 'Le partage des bases et les 125 générateurs existants sont conservés')
report=report.replace('Les prompts des logos n\'ont pas été modifiés. Les auras ont ensuite été réécrites individuellement, en conservant leurs directions distinctes.',
"Les prompts des logos représentant des épées ou outils et certains petits objets correspondants ont ensuite été précisés pour demander un style Minecraft légèrement plus épais, en conservant les générateurs communs aux familles. Les auras conservent leurs directions individuelles.")
report=report.replace('**pages originales et couleurs issues du sprite d\'aura**, pas des couleurs personnalisées définies pour chaque livre.',
"**pages originales et couleur de départ issue du sprite d'aura**, pas des couleurs personnalisées définies pour chaque livre. La couleur d'aura est ensuite éclaircie ou assombrie en fonction de la couverture, comme décrit dans `AUDIT_CONTRASTE_OUTILS.md`.")
(DST/'AUDIT_PROMPTS_COULEURS_AURAS.md').write_text(report)
audit=(SRC/'AUDIT_AURAS_TRANSPARENCE.md').read_text()
audit=audit.replace('Les niveaux, rayons, teintes et masques d\'origine sont conservés, comme les autres nœuds, le partage familial et les ombres d\'origine, y compris sur le ruban. Aucun générateur ou nœud de sortie n\'a été ajouté.',
"Les niveaux, rayons et masques d'origine sont conservés, de même que le partage familial et les ombres d'origine, y compris sur le ruban. La couleur de l'aura est maintenant ajustée d'après le réglage de couverture ; voir `AUDIT_CONTRASTE_OUTILS.md`. Aucun générateur ni nœud de sortie n'a été ajouté.")
(DST/'AUDIT_AURAS_TRANSPARENCE.md').write_text(audit)
lines=['# Contraste des auras et style des outils','','## Auras','',
"Pour les 139 niveaux actifs, le shader lit le réglage de couleur de couverture réel, au moyen de 139 nouvelles connexions INT depuis le nœud de couverture existant. Aucun nœud de génération ou de sortie d'image n'a été ajouté ; les palettes et prompts d'aura restent inchangés.",'',
"La clarté calculée est une moyenne pondérée de RVB encodé (0,2126 R + 0,7152 V + 0,0722 B), pas un ratio WCAG. Si elle est au plus 0,70, chaque couleur d'aura est éclaircie seulement si nécessaire pour dépasser celle de la couverture d'au moins 0,26 ; sinon, elle est assombrie d'au moins 0,26. Les 46 couleurs de couverture livrées sont en dessous du seuil : ces auras sont donc éclaircies. Quand la couverture est réglée sur l'original (16777216), l'estimation vient du pixel central du livre, qui peut contenir un motif.",'',
"Cette garantie porte sur la couleur RVB du pixel d'aura avant composition, par rapport à la couleur de base de la couverture, pas sur chaque partie ombrée, le ruban, les pages, ni sur sa couleur apparente après transparence et arrière-plan. Le fondu et la marge de 3 pixels sans aura sont conservés. Un sprite vide ou caché reste invisible ; Minecraft peut seuiller l'alpha. Les tons peuvent être éclaircis de façon sensible pour atteindre le contraste.",'',
'## Épées et outils','',
"Les 21 bases de logos et 6 bases de petits motifs ci-dessous ont reçu une consigne ciblée pour un dessin un peu plus épais, carré et lisible, dans un style pixel art Minecraft. Les membres d'une famille continuent à partager le même prompt, sprite et seed ; ce sont des intentions, pas des géométries garanties.",'']
for kind,label in [('main','Logos'),('minor','Petits motifs')]:
 lines += ['### '+label,'']
 for (k,title),names in selected.items():
  if k==kind:lines.append('- '+', '.join('`'+x+'`' for x in names))
 lines.append('')
lines += ['', '## Correction Supreme Sharpness','',
"Contrôle supplémentaire : malgré la notice précédente, l'épée Supreme partageait le sprite argenté et ne recevait qu'un assombrissement, sans recoloration dorée. Les 10 compositions Supreme recolorent désormais ce même sprite en or, en conservant son alpha, ses détails de clarté et sa forme partagée. Cette correction ne modifie ni masque, ombre, placement ou niveau.",'',
'## Validation et limites','',
"Comparaison des graphes, calculs de contraste et simulations sur masques locaux uniquement ; compilation syntaxique séparée après adaptation GLSL ES 3.10. Aucun rendu RD Flow ou GPU, job Cloud, test en jeu ou validation visuelle. La qualité réelle, la transparence affichée, le coût et le comptage Cloud restent inconnus.",'']
(DST/'AUDIT_CONTRASTE_OUTILS.md').write_text('\n'.join(lines))
parts=json.loads((DST/'INDEX_PARTIES.json').read_text());common=sorted(f.name for f in DST.iterdir() if f.is_file() and not f.name.startswith('lot_'))
def archive(p,files):
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:z.write(DST/f,arcname=f)
 with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(files)
for lot in range(1,6):archive(Path(f'deliverables/rdflow_lot_{lot:02d}_contraste_outils.zip'),common+[p['file'] for p in parts if p['lot']==lot])
archive(Path('deliverables/rdflow_lots_01_05_contraste_outils.zip'),common+[p['file'] for p in parts])
print('PASS',counts)
