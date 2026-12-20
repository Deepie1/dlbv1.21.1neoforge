#!/usr/bin/env python3
"""Improve six-pass material directions, using the user's exported workflow exactly.
The 100 existing enchantment prompts, all graph wiring and selected assets remain intact.
"""
from pathlib import Path
import collections,hashlib,json,re,shutil,uuid
source=Path('/tmp/arena-coding-uploads/workflow_100_livres_masques_a_charger1.json')
root=Path('deliverables/retouche_6_zones_individualisee');root.mkdir(parents=True,exist_ok=True)
old=Path('deliverables/retouche_6_zones_masques_guides');shutil.copytree(old/'masques',root/'masques',dirs_exist_ok=True)
for f in ['GUIDE_GEOMETRIE.md','INVENTAIRE_EFFETS.md','apercu_limites_effets.png','profils_effets_100.json']:
 shutil.copy2(old/f,root/f)
rows={}
for l in Path('scratch/retouche_zones/directions_matieres_100.tsv').read_text().splitlines():
 i,band,clasp,pages=l.split('\t');rows[int(i)]={'band':band,'clasp':clasp,'pages':pages}
assert len(rows)==100 and set(rows)==set(range(1,101))
w=json.loads(source.read_text());nodes={n['id']:n for n in w['nodes']};profiles=json.loads((old/'profils_effets_100.json').read_text());assert len(profiles)==100
w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':individual-surfaces-100-v1'))
# Keep a single shared positive; respect five equivalent options where the individual
# prompt explicitly specifies one level rather than forcing a fake progression.
common=nodes[63]['widgets_values'][0]
a='Create exactly five visibly distinct candidates of the same enchantment, progressing from left to right. Each candidate builds on the previous one through meaningful structural development and intensity, not merely recoloring. The first is already recognizable as enchanted; the fifth is the strongest visual candidate in this row. Follow each enchantment-specific prompt for the precise stage-by-stage composition and any special effects.'
b='Create exactly five visibly distinct candidates of the same enchantment. Follow the individual prompt for the five precise positions: where it specifies levels or progressive candidates, build meaningful structural development left to right; where it specifies five alternatives for one level, make five balanced, distinct compositions without inventing higher levels or forcing a strongest fifth. Every candidate is already visibly enchanted. Do not rely on recoloring alone.'
c='The five positions are design candidates, not automatically five game levels. When an enchantment has fewer than five canonical levels, do not invent extra in-game levels: supply five progressive visual options so the human can select the appropriate images afterward. When a specific prompt explicitly requests canonical levels I–V, use those five levels. Do not write level numbers or labels on the image.'
d='The five positions are design candidates, not automatically five game levels. Follow the individual prompt: a one-level enchantment has five alternative designs of that same level; a multi-level series uses its stated levels or visual progression. Never invent an in-game level. Do not write level numbers or labels on the image.'
assert common.count(a)==common.count(c)==1
common=common.replace(a,b).replace(c,d)
e='The progression should come from inventive changes to the book itself, not from extra objects placed around it.'
f='Differences between the candidates should come from inventive changes to the book itself, not from extra objects placed around it.'
assert common.count(e)==1;common=common.replace(e,f)
assert nodes[63]['widgets_values_named'].get('value')==nodes[63]['widgets_values'][0]
nodes[63]['widgets_values'][0]=common;nodes[63]['widgets_values_named']['value']=common
frame=('VIEW AND INVARIANTS: The source is a flat 2D pixel sprite of a closed, thick book, in one oblique view. Screen x increases right and y down. The top is a foreshortened plane whose two directions form rising-right and falling-right stepped diagonals; book thickness goes down. Light pages are below the cover, on two distinct visible front/left and right side planes. A diagonal upper strap runs down-right across the top, reaches the clasp and continues downward on the front. Keep their junctions, recognizable book silhouette, relative position, five separate cells and white protected gaps. Use actual reference contours and lighting; no rotation, smooth 3D, blur, tiny noise, text or detached icons. Opaque, regular Minecraft-style stepped pixel clusters only. The exact mask limits retained changes.')
surfaces={
1:'SURFACE: upper cover. Shape the enchantment as material on the broad slanted top plane; align folds, bevels and ridges with its two projected diagonals. The authorized near-edge and exterior region is governed by the existing level gate. Preserve page and binding readability.',
2:'SURFACE: upper ribbon. This attached strip follows the diagonal upper-left to lower-right across the slanted cover and meets the clasp. Apply the specified band treatment along the strap, with coherent chunky width and no floating second ribbon.',
3:'SURFACE: clasp. This is a small attached junction where the upper diagonal strap meets the downward front strap. Its upper facet follows the cover plane; its short front facet descends with book thickness. Keep it small, legible and attached.',
4:'SURFACE: lower ribbon. Continue the same band material from below the clasp down the near/front vertical face. Its stepped side edges follow that face, not the top diagonal. Match the upper ribbon and keep the pages visible.',
5:'SURFACE: front/left pages. Work on the broad light paper block under the cover on the screen-lower/left side. Keep closed book thickness, readable paper layers and dark lower edge; align all page marks with this face\'s stepped oblique recession.',
6:'SURFACE: right pages. Work on the narrower light paper face under the cover, screen-right of the clasp and front ribbon. Its boundary recedes up-right. It is the same paper block as the front pages but another plane; match material and preserve the corner and separate shadow.'}
common_positions=('FIVE POSITIONS: read <obj_1> through <obj_5> in the enchantment prompt above as five separate instructions, left to right. Translate each position\'s own stated shape and progression or alternative into THIS active material; do not copy one candidate onto all five. Follow the palette above with readable material contrast. Preserve completed zones and apply no new exterior effect in this pass.')
miasma=('MIASMA POSITION PLAN: 1: dirty swamp-green leather with a few small raised olive warts; 2: a wider dirty patch and several warts; 3: deeper green-violet stained folds with more attached warts; 4: heavier sagging folds with coarse clustered warts; 5: the maximum candidate has the densest warts and a few coarse asymmetric green-violet dust clumps. The exterior dust may occur only where the existing position-5 effect mask permits it; no radial explosion. These are five visual choices for a three-level enchantment, not invented game levels.')
counts=collections.Counter();manifest=[]
for profile in profiles:
 i=profile['index'];name=profile['enchantment'];mat=rows[i];pid={1:64,2:66}.get(i,91+(i-3)*9);prompt=nodes[pid]['widgets_values'][0]
 markers=list(re.finditer(r'<obj_([1-5])>[^\n]*\n',prompt));assert [m.group(1) for m in markers]==list('12345'),(i,markers)
 position_cues=[]
 for k,m in enumerate(markers):
  part=prompt[m.end():markers[k+1].start() if k<4 else len(prompt)].strip()
  cue=re.split(r'(?<=[.!?])\s+',part)[0]
  # Labels are informational only; do not print them on the generated sprite.
  cue=re.sub(r'^(?:LEVEL\s+[IVX]+(?:\s+ALTERNATIVE\s+[A-Z])?|SINGLE-LEVEL\s+VARIANT\s+[A-Z])\s*:\s*','',cue,flags=re.I)
  assert 10<len(cue)<300,(i,k,cue)
  position_cues.append(cue)
 palette=list(dict.fromkeys(c.upper() for c in re.findall(r'#[0-9a-fA-F]{6}',prompt)));assert palette
 for stage in range(1,7):
  t=next(x for x in w['nodes'] if x.get('title')==f'Retouche {i:03d} — consigne zone {stage:02d}')
  assert t['widgets_values'][1]==t['widgets_values_named']['string_b']
  prior=t['widgets_values'][1];assert prior.count('PROJECTED 3D REFERENCE FRAME')==1
  if stage==1:
   prefix=prior.split('PROJECTED 3D REFERENCE FRAME')[0].strip()
   assert profile['motion'] in prefix
   extra='FIVE POSITIONS: follow each <obj_1> through <obj_5> composition and level/alternative exactly as specified above; retain the enchantment palette. Its first candidate is already transformed. Apply the current candidate\'s changes to the slanted cover only, not as a pasted icon.'
   detail=f'ENCHANTMENT MATERIAL DIRECTION: in the upper cover and attached binding, develop {mat["band"]}; do not replace the main cover scene described above.'
  else:
   label={2:'UPPER RIBBON',3:'CLASP',4:'LOWER RIBBON',5:'FRONT PAGES',6:'RIGHT PAGES'}[stage]
   prefix=f'PASS {stage} OF 6 — {label} ONLY. The existing image is the reference; use this enchantment\'s scene, palette and five position descriptions from the prompt above. Retain the recognizable book and completed retouch.'
   extra=common_positions
   if stage==2:detail=f'ENCHANTMENT-SPECIFIC BAND MATERIAL: {mat["band"]}; integrate it into the upper strap without turning the strap into a detached object.'
   elif stage==3:detail=f'ENCHANTMENT-SPECIFIC CLASP MATERIAL: {mat["clasp"]}; keep the junction much smaller than the book and connected to both strap segments.'
   elif stage==4:detail=f'ENCHANTMENT-SPECIFIC CONTINUATION: use {mat["band"]} on the lower continuation, adjusted to the front plane; it must visibly connect to the upper strap at the clasp.'
   elif stage==5:detail=f'ENCHANTMENT-SPECIFIC PAPER: {mat["pages"]}; keep the front face predominantly legible as layered pages, not an opaque solid block.'
   else:detail=f'ENCHANTMENT-SPECIFIC PAPER: {mat["pages"]}; carry the same material around the corner onto the differently oriented right face, with an appropriate distinct shadow.'
  blocks=[prefix,frame,surfaces[stage],extra,detail]
  if stage>1:
   # These are short verbatim cover-scene cues, not instructions to draw the
   # entire cover on a small side face. The complete original sections remain
   # upstream; adapt their motif, not their geometry, to the current material.
   cue_text='FIVE POSITION REFERENCE CUES (from the original cover descriptions): adapt only a modest connected color, shape or material echo to the CURRENT masked surface; do not copy the full cover scene onto a ribbon, clasp or page. Respect the corresponding full object description and its existing level or alternative. '+ ' '.join(f'{k+1}: {cue}' for k,cue in enumerate(position_cues))
   blocks.append(cue_text)
  if i==6:blocks.append(miasma if stage==1 else 'MIASMA MATERIAL PROGRESSION: carry the same dirty green, warts and violet shadow in proportion to each of the five cover states. Keep all parts of each book joined. Exterior dust is restricted to the fifth book during the cover/effect pass, not these side-material passes.')
  updated='\n\n'.join(blocks);t['widgets_values'][1]=updated;t['widgets_values_named']['string_b']=updated;counts[stage]+=1
 manifest.append({'index':i,'enchantment':name,'prompt_node':pid,'declared_maximum':profile['declared_maximum'],'outside_gate':profile['outside_gate'],'palette':palette,'surface_directions':mat,'position_reference_cues':position_cues,'pass_nodes':[next(x['id'] for x in w['nodes'] if x.get('title')==f'Retouche {i:03d} — consigne zone {s:02d}') for s in range(1,7)]})
assert counts=={i:100 for i in range(1,7)}
note=nodes[973];s=note['widgets_values'][0]+'\n\nMISE À JOUR : 100 directions de matière individualisées sont intégrées dans les six passes et la progression de Miasme est précisée. Les 100 prompts d’enchantement et tous les masques, branchements, réglages et noms de fichiers sélectionnés dans le JSON fourni sont conservés. Les références Cloud ne garantissent pas que les images sont accessibles. Exécution et rendu non testés.';note['widgets_values'][0]=s;note['widgets_values_named']['text']=s
note=nodes[5128];s=note['widgets_values'][0];s=s.replace('Décompresse le ZIP. Les PNG sont dans le dossier `masques`. Le JSON ne les téléverse pas.', 'Le JSON conserve les neuf fichiers déjà sélectionnés dans ton export Cloud. Vérifie leurs aperçus : si un fichier manque ou est incorrect, décompresse le ZIP et recharge le PNG correspondant dans le dossier `masques`. Le JSON ne téléverse pas les images.');s=s.replace('Pour chaque ligne : repère le nœud vert indiqué juste à droite de cette note, ouvre-le puis téléverse/sélectionne le PNG exact. Ne modifie pas ses câbles.','Pour chaque ligne : repère le nœud vert indiqué à droite. Si nécessaire, ouvre-le puis téléverse/sélectionne le PNG exact. Ne modifie pas ses câbles.');note['widgets_values'][0]=s;note['widgets_values_named']['text']=s
out=root/'workflow_livres_masques_et_matieres_individualisees.json';out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n');(root/'inventaire_directions_100.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('source SHA256:',hashlib.sha256(source.read_bytes()).hexdigest());print('built',out,'size',out.stat().st_size,'per-stage modifications',dict(counts))
