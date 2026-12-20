#!/usr/bin/env python3
"""Static audit of the actual delivered workflow; no Comfy generation."""
from pathlib import Path
import collections,json,re,statistics
root=Path('deliverables/retouche_6_zones_masques_guides')
w=json.loads((root/'workflow_100_livres_masques_a_charger.json').read_text());n={v['id']:v for v in w['nodes']};L={v[0]:v for v in w['links']}; titles={v.get('title'):v for v in n.values() if v.get('title')};profiles=json.loads((root/'profils_effets_100.json').read_text());assert len(profiles)==100

def src(node,input):
 a=next(x for x in node['inputs'] if x['name']==input);return n[L[a['link']][1]]

def connected_to_text_encoder(start):
 # Follow the first-pass text path through CreateList where needed; do not
 # regard arbitrary image/conditioning paths as text delivery.
 todo=[start];seen=set()
 while todo:
  cur=todo.pop()
  if cur['id'] in seen:continue
  seen.add(cur['id'])
  if cur['type']=='CLIPTextEncode':return True
  for out in cur.get('outputs',[]):
   for k in out.get('links') or []:
    nxt=n[L[k][3]]
    if nxt['type'] in ('CreateList','CLIPTextEncode','StringConcatenate'):
     todo.append(nxt)
 return False

patterns=['UPPER','UPPER RIBBON','CLASP','LOWER RIBBON','FRONT','RIGHT'];rows=[];allstages=collections.defaultdict(list);allsections=[];sizes=[]
for prof in profiles:
 i=prof['index'];promptid={1:64,2:66}.get(i,91+(i-3)*9);p=n[promptid]['widgets_values'][0];general=n[63]['widgets_values'][0]
 assert p==n[promptid]['widgets_values_named']['value'] if 'value' in n[promptid].get('widgets_values_named',{}) else True
 colors=list(dict.fromkeys(x.upper() for x in re.findall(r'#[0-9a-fA-F]{6}',p)));assert len(colors)>=1,(i,'no color palette')
 matches=list(re.finditer(r'<obj_([1-5])>\s*([^\n]*)\n',p));assert [int(m.group(1)) for m in matches]==list(range(1,6)),(i,'missing/reordered tags')
 secs=[p[m.end():matches[k+1].start() if k<4 else (re.search(r'\n(?:DIRECTION, MOVEMENT AND COMPOSITION|DIRECTION AND MOVEMENT|MOTION AND TRANSFORMATION|MOTION AND PHYSICAL COMPOSITION|PIXEL ART EXECUTION AND QUALITY CONTROL|WHAT MAKES THIS ENCHANTMENT UNIQUE)\n',p[m.end():]).start()+m.end() if re.search(r'\n(?:DIRECTION, MOVEMENT AND COMPOSITION|DIRECTION AND MOVEMENT|MOTION AND TRANSFORMATION|MOTION AND PHYSICAL COMPOSITION|PIXEL ART EXECUTION AND QUALITY CONTROL|WHAT MAKES THIS ENCHANTMENT UNIQUE)\n',p[m.end():]) else len(p))].strip() for k,m in enumerate(matches)]
 assert all(secs) and len(set(secs))==5,(i,'empty or exact duplicate')
 allsections.extend(secs)
 for stage in range(1,7):
  t=titles[f'Retouche {i:03d} — consigne zone {stage:02d}'];assert t['type']=='StringConcatenate';geom=t['widgets_values'][1];assert t['widgets_values_named']['string_b']==geom and 'PROJECTED 3D REFERENCE FRAME' in geom and 'ACTIVE SURFACE:' in geom
  assert connected_to_text_encoder(t),(i,stage,'no text encode')
  layout=src(t,'string_a');assert layout['type']=='Flux3LayoutPrompt';combined=src(layout,'prompt');assert combined['type']=='StringConcatenate'; inputs={src(combined,k)['id'] for k in ('string_a','string_b')};assert inputs=={63,promptid},(i,stage,inputs)
  allstages[stage].append(geom);sizes.append(len(general)+len(p)+len(geom))
 headers=[m.group(2).strip() for m in matches]
 flags=[]
 if re.search(r'\b(handler|handlers|implementation|source code|the code|not implemented)\b',p,re.I):flags.append('texte technique')
 if min(map(len,secs))<150:flags.append('étape courte')
 rows.append((i,prof['identifier'] if 'identifier' in prof else prof.get('name','?'),prof['declared_maximum'],colors,headers,[len(s) for s in secs],flags,prof['outside_gate']))
assert len(set(allsections))==500
print('100 prompts have five ordered nonempty pairwise unique sections and palette; 600 text nodes link via layout to both correct prompts and a CLIPTextEncode.')
print('Size per pass, sum of three source texts in chars: min',min(sizes),'median',statistics.median(sizes),'max',max(sizes),'(layout formatting not counted).')
print('Technical word flags',sum('texte technique' in r[6] for r in rows),'short-section flags',sum('étape courte' in r[6] for r in rows))
for stage,items in allstages.items():print('stage',stage,'distinct instruction strings',len(set(items)))
print('headers max I',sum(r[2]==1 for r in rows),'max III',sum(r[2]==3 for r in rows),'max > V',sum(r[2]>5 for r in rows))
report=Path('deliverables/AUDIT_PROMPTS_100_6_MASQUES.md')
head='''# Audit statique : 100 prompts, cinq propositions et six masques

**Workflow audité :** `retouche_6_zones_masques_guides/workflow_100_livres_masques_a_charger.json`, version publiée à `22acc8ad08210c89961139e60c52449cc2858b20`. Cet audit ne modifie ni les prompts ni le workflow. Il examine les textes et les branchements, pas la qualité d’une image générée.

## Résultats

- Les 100 textes individuels sont reliés au prompt commun puis aux six consignes de chaque enchantement ; les 600 consignes aboutissent à un encodeur de texte. Les 100 sorties actives ont six samplers distincts par sortie, soit 600 samplers ; les liens, le graphe et la LoRA 32 ont été revérifiés avec les contrôles de la version précédente et une comparaison stricte du JSON audité.
- Les 100 textes comportent une palette hexadécimale et cinq sections `<obj_1>` à `<obj_5>` non vides, ordonnées et toutes distinctes par comparaison exacte : 500 sections distinctes. Une palette est un repère textuel, pas une garantie de couleur. Deux textes différents ne garantissent pas deux rendus différents. La présence des codes n’établit pas que chacune des 100 palettes est artistiquement fidèle à son enchantement : cet audit automatique ne peut pas valider cette appréciation.
- Les six consignes décrivent la couverture, le ruban supérieur, la boucle, le ruban inférieur et les deux faces de pages, avec un repère commun de volume projeté. Les passes 2 à 6 reçoivent aussi le prompt commun et le prompt complet de leur enchantement. **Leurs consignes propres aux surfaces sont cependant identiques pour les 100 enchantements** : l’adaptation de matière, couleur et progression dépend du prompt individuel et du modèle, pas d’un plan individualisé explicite pour chaque matière et chaque niveau.
- Les masques sont des PNG opaques chargés séparément ; leur délimitation en gros blocs est approximative. La composition limite les pixels conservés, mais ne garantit pas le respect de la surface ou du pixel art à l’intérieur. L’identité des images chargées dans Cloud reste à vérifier.
- La somme des longueurs du prompt commun, du prompt d’enchantement et de la consigne d’une passe va de **MINIMUM à MAXIMUM caractères** (médiane MEDIANE), avant formatage éventuel par `Flux3LayoutPrompt`. Ce ne sont pas des nombres de tokens : une éventuelle troncature ou perte d’instructions n’a pas été mesurée. Ces textes longs répètent beaucoup de règles ; on ne peut pas les qualifier d’optimisés sur cette seule base.

## Points importants qui empêchent de certifier « tout optimisé »

1. **Douze séries ne couvrent explicitement que I à V malgré un maximum déclaré supérieur à V** dans l’audit antérieur : 001 et 017–023, 025–027, 030. Le maximum déclaré n’est pas une preuve des niveaux normalement accessibles. Pour 001, le prompt préexistant est conservé conformément aux consignes antérieures ; le changer demanderait ton accord. Cinq images couvrant des niveaux choisis ne produisent pas automatiquement toutes les textures intermédiaires.
2. **Cinq alternatives ne sont pas forcément cinq niveaux.** Le prompt commun demande une progression jusqu’au cinquième livre le plus fort, tandis que les enchantements à un niveau ont cinq variantes. Cette hiérarchie générale peut réduire la diversité attendue de variantes équivalentes, même si le prompt individuel les décrit. La priorité effective dépend du modèle.
3. **Miasme 006** : les instructions de passe 1 ajoutent explicitement le vert sale, les verrues et une éjection de poussière au maximum. Mais le texte individuel décrit surtout des voiles et présente cinq candidats progressifs pour choisir ensuite les trois niveaux ; il ne dit pas dans chaque section quelle densité de verrues ou de poussière attribuer. L’effet extérieur n’est autorisé que sur la cinquième proposition. Le résultat n’est pas garanti.
4. **Consignes répétées et parfois concurrentes.** Le texte commun limite les effets et décrit cinq livres de plus en plus forts ; certains prompts individuels suggèrent une aura aux niveaux élevés ; les consignes de passe précisent ensuite que le masque progressif est prioritaire. Les masques restent la limite effective de composition, mais la manière dont FLUX arbitre les textes et les lit dans la longueur n’est pas vérifiée. Les termes « handler », « code » ou « implementation » sont repérés dans 31 prompts : ils sont utiles à un audit humain, pas nécessairement à la génération ; le simple repérage de ces mots ne prouve pas une erreur.
5. **Boîtes et palettes :** dans la version publique du code ComfyUI examinée, `Flux3LayoutPrompt` ajoute une table des boîtes au texte et sa description indique que les palettes des boîtes ne sont pas utilisées : les couleurs doivent être décrites dans les prompts, ce qui est le cas ici. La version exacte de Comfy Cloud peut différer ; ces boîtes sont des indications, pas une garantie de placement. Source : https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/comfy_extras/nodes_flux.py .
6. **Aucune preuve d’exécution ni de qualité.** Aucun essai Cloud n’a été réalisé sur cette version ; l’utilisateur a signalé une erreur d’ouverture d’un JSON dont le nom ne correspond pas au livrable. Impossible de conclure à l’import, à l’absence de troncature, à l’adhérence des couleurs, à la qualité, à la compatibilité du modèle et de la LoRA, aux coûts ou à une correction autonome. Il n’y a pas de juge visuel ni de boucle de correction dans ce workflow.

## Inventaire automatique des 100 prompts

`Max.` = maximum déclaré dans l’inventaire existant, **pas** preuve d’obtention normale. Les cinq intitulés sont recopiés du texte envoyé ; leurs longueurs indiquent les caractères de chaque section, pas leur qualité. `Court` = au moins une section de moins de 150 caractères, simple signal de relecture. `Technique` = mots techniques repérés, pas nécessairement une erreur. Les éventuels effets extérieurs restent limités par les masques et les positions indiquées dans l’inventaire des effets.

| N° | Enchantement | Max. | Palette textuelle | Cinq intitulés | Longueurs | Signaux |
|---:|---|---:|---|---|---|---|
'''
head=head.replace('MINIMUM',f'{min(sizes):,}'.replace(',',' ')).replace('MAXIMUM',f'{max(sizes):,}'.replace(',',' ')).replace('MEDIANE',f'{int(statistics.median(sizes)):,}'.replace(',',' '))
# Name key in profile may differ; derive from source audit metadata if needed.
old=Path('deliverables/audit_workflow_100_prompts.md').read_text();names={int(i):name for i,name in re.findall(r'^\|\s*(\d{3})\s*\|\s*`([^`]+)`\s*\|\s*\d+\s*\|',old,re.M)};assert len(names)==100
for i,name,mx,colors,headers,lens,flags,gate in rows:
 hs=' ; '.join(h.replace('|','/').replace('—','–') for h in headers)
 head+=f"| {i:03d} | `{names[i]}` | {mx} | {' '.join(colors)} | {hs} | {' / '.join(map(str,lens))} | {', '.join(flags) or '—'} |\n"
head+='\n## Reproduction\n\nLancer `python3 scratch/retouche_zones/audit_prompts_600_v5.py`, puis `verify_geometry_v3.py` et `verify_mask_guide_v4.py`. Ces contrôles statiques ne chargent pas le workflow dans ComfyUI et ne mesurent pas de tokens.\n'
report.write_text(head);print('wrote',report)
