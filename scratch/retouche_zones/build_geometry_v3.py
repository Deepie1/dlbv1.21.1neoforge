#!/usr/bin/env python3
"""Add a view-consistent reference-space explanation to each real editing pass.
Uses the previously delivered progressive-effects workflow; no Comfy run.
"""
from pathlib import Path
import collections,copy,json,re,shutil,uuid
old=Path('deliverables/retouche_6_zones_effets_progressifs')
out=Path('deliverables/retouche_6_zones_geometrie'); out.mkdir(parents=True,exist_ok=True)
(out/'masques').mkdir(exist_ok=True)
for f in (old/'masques').iterdir():
 if f.is_file():shutil.copyfile(f,out/'masques'/f.name)
for f in ['apercu_limites_effets.png','profils_effets_100.json','INVENTAIRE_EFFETS.md']:
 shutil.copyfile(old/f,out/f)
w=json.loads((old/'workflow_100_livres_6_passes_effets_progressifs.json').read_text());w['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,w['id']+':projected-book-geometry-v1'))
nodes={n['id']:n for n in w['nodes']}
common=("PROJECTED 3D REFERENCE FRAME — APPLY TO THE FIVE BOOKS INDEPENDENTLY. "
"This image is a flat 2D pixel sprite depicting a closed thick book resting in one consistent oblique/isometric-like view; it is not a 3D render. "
"Screen coordinates only: x increases to the right, y increases downward. The top cover is the broad foreshortened upper plane; "
"its two in-plane directions project as a rising-right diagonal and a falling-right diagonal. Visible vertical thickness goes screen-down. "
"The light page block sits BELOW the upper cover, with a front/left-facing visible plane and a separate right-facing visible plane; "
"both meet at a corner, are bounded by the darker book structure, and must keep a clearly readable thickness. "
"A continuous ribbon crosses the cover diagonally from upper-left toward lower-right in screen space, meets a small clasp near the right/front area, "
"and continues downward across the front as a second visible ribbon segment. These are parts of one wrapped binding, not floating ribbons. "
"Use the actual reference in the current image for exact contours, relative shading and light direction; do not infer a real-world compass direction. "
"Do not rotate, mirror, flatten, open or replace the book. Treat all five sprites in the same view and scale. "
"Construct every bevel, fold, mark, drip or ray as stepped opaque pixel clusters consistent with the plane it touches. "
"Preserve connected cover, page volume, clasp and ribbon, clear front/right plane separation and the original protected gaps. "
"Use the specified surface and its local orientation for this masked edit; the compositing mask limits which changed pixels are retained. ")
parts={
1:("ACTIVE SURFACE: TOP COVER, with only the already-authorized narrow outer edge and nearby effect region. "
"This is the broad upper slanted plane above the pages, viewed obliquely from above: it follows BOTH projected cover diagonals, not the vertical side-page plane. "
"Paint grain, plates, cuts, warts, veins and enchantment-specific marks directly on that upper surface; their near and far edges must align with the projected plane. "
"A raised feature must grow from the cover material with a readable base and block-stepped sides, not a detached pasted icon. "
"Where this particular enchantment AND candidate already allow an exterior effect, a rare drop, particle or flame may emerge from the permitted edge; "
"a heavy liquid droops screen-down under gravity, flames and fumes tend screen-up, and directional arcs follow this enchantment's own motion. "
"Leave the pages, both ribbon segments and clasp visibly connected; do not obscure them or fill the background. "
"Do not create exterior marks on positions whose existing level-gated effect mask disallows them."),
2:("ACTIVE SURFACE: UPPER RIBBON. It is the red or enchantment-tinted strap lying ON the top cover plane, "
"running diagonally across the image from the upper-left of the book toward the clasp at the lower-right/front of the top surface. "
"Its apparent shape is foreshortened with that plane: keep a consistent blocky width and bend it around the book, not vertically across the pages. "
"Retouch its fabric or leather as one continuous attached strip; align seams, highlights and corruption with the ribbon's diagonal, not with the page edges. "
"It must join the clasp and visually continue into the front-hanging lower segment. Do not paint a second independent ribbon, change the book viewpoint or cover the pages."),
3:("ACTIVE SURFACE: CLASP OR BUCKLE. This small gold or enchantment-tinted block sits on the ribbon near the top-to-front transition at the image-right side of the book, "
"approximately where the diagonal upper strap meets the front-hanging segment. It is attached to the strap and belongs to the book. "
"Its visible small upper facet follows the top-cover perspective; any tiny downward-facing edge follows the vertical front. "
"Use a few solid pixel clusters for its faceted material and keep the junction legible. It must not become a floating coin, giant ornament, separate icon or text. "
"Match the enchantment palette and reference light direction while preserving the readable clasp and the continuity of both ribbon segments."),
4:("ACTIVE SURFACE: LOWER RIBBON. This is the front-hanging continuation of the upper strap: it starts below the clasp near image-right, "
"drops screen-down across the near/front vertical face and ends near the lower edge of the book. It is not a second diagonal on the top plane. "
"Keep its apparent width and position consistent with the clasp and upper segment; shape its edges as stepped pixel blocks against the page thickness. "
"Details and color changes should read as attached ribbon material following the front face, not as a floating tendril or painted symbol. "
"Preserve the adjacent visible page block and the book outline; do not disconnect the binding at the clasp."),
5:("ACTIVE SURFACE: FRONT/LEFT-FACING PAGE BLOCK. This is the broad light paper surface BELOW the top cover on the screen-lower/left side. "
"It extends from the left side downward toward the lower central corner, with a stepped oblique upper boundary and a dark lower binding edge. "
"It is a vertical side face of a thick closed book, not a horizontal top cover and not the right-facing page plane. "
"Retouch paper grain, age, color and markings as blocky layers that follow this face's diagonal recession; maintain enough light/dark separation for pages to remain readable. "
"Keep its page thickness, isometric corner and adjacency to the front ribbon; no letters, tiny line texture, floating paper or flat painting across both faces."),
6:("ACTIVE SURFACE: RIGHT-FACING PAGE BLOCK. This is the narrower light page area to the image-right of the clasp/front ribbon, "
"under the upper cover and above the dark lower edge. Its visible upper/lower boundaries recede screen-up/right from the shared near corner, "
"unlike the screen-lower/left page face. It is a DIFFERENT vertical face of the same thick closed page block, meeting the front face at a corner. "
"Continue the same paper material, page depth and enchantment palette across the corner but change the plane direction and retain the reference's separate light/shadow value. "
"Align stepped page layers with this face, not with the upper ribbon or the front face; keep the book closed and the right-side thickness readable.")}
assert set(parts)==set(range(1,7)); guides={str(k):common+'\n\n'+v for k,v in parts.items()}
count=collections.Counter()
for n in w['nodes']:
 m=re.fullmatch(r'Retouche (\d{3}) — consigne zone (\d{2})',n.get('title',''))
 if not m:continue
 i,stage=map(int,m.groups());assert 1<=i<=100 and 1<=stage<=6
 v=n['widgets_values'];named=n['widgets_values_named'];assert v[1]==named['string_b'];new=v[1]+'\n\n'+guides[str(stage)]
 v[1]=new;named['string_b']=new;count[stage]+=1
assert count==collections.Counter({i:100 for i in range(1,7)}),count
note=nodes[973];note['title']='À LIRE — 6 passes, orientation des faces et effets contrôlés'
extra=('\n\nORIENTATION 3D SUR SPRITE 2D : chaque consigne de passe décrit maintenant le repère projeté de la référence et la face réellement visée : couverture supérieure, ruban supérieur, boucle, ruban inférieur, pages avant/gauche et pages droite. Les cinq livres gardent la même vue. Les indications sont textuelles : la compréhension par FLUX et la qualité visuelle restent non testées. Le repère a été observé sur la référence locale ; vérifier l’image chargée en 54.')
note['widgets_values'][0]+=extra;note['widgets_values_named']['text']+=extra
outjson=out/'workflow_100_livres_6_passes_geometrie.json';outjson.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
(out/'instructions_geometrie_en.json').write_text(json.dumps(guides,ensure_ascii=False,indent=2)+'\n')
print('Built',outjson,'bytes',outjson.stat().st_size,'updated',dict(count),'LoRA',nodes[974]['widgets_values'])
