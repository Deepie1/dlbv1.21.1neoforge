#!/usr/bin/env python3
"""Correct aura compositing and captions, preserving restored shadows and other graph behavior."""
from pathlib import Path
import collections,copy,json,re,shutil,zipfile
from directions import DIRECTIONS

SRC=Path('deliverables/rdflow_lots_prompts_approfondis')
DST=Path('deliverables/rdflow_lots_auras_transparentes')
MARKER=' The complete subject is centered'

from shader import change_shader

def prompt(direction):
 return ('Create one distinctive 64 by 64 pixel-art magical energy effect on a transparent canvas, designed to surround the silhouette of an isometric closed book; do not draw the book. '
 +direction+' '
 'Preserve that specific direction, asymmetric silhouette and distinct motion; do not replace it with a generic halo or repeating rays. '
 'Place coherent connected pixel clusters around the empty central book area, with deliberate open spaces and uneven branch lengths. '
 'Use only the supplied palette: brighter inner planes and darker supporting planes, crisp stepped edges and purposeful sparse facets. '
 'The energy gradually thins and loses opacity toward its outer extremities, leaving a generous completely transparent margin inside every canvas edge. '
 'Keep the energy readable when layered behind a book; do not fill the center with an object. '
 'No letters, frame, background, blur, noise, uniform circle, weapon, character or extra book. The sprite is energy rather than a standalone emblem.')

DST.mkdir(parents=True,exist_ok=True)
for f in SRC.iterdir():
 if f.is_file():shutil.copyfile(f,DST/f.name)
records=json.loads((SRC/'audit_detaille_150.json').read_text());before=copy.deepcopy(records)
auras={e['aura']['title']:e for e in records if 'aura' in e}
assert len(auras)==len(DIRECTIONS)==46 and {e['enchantment'] for e in auras.values()}==set(DIRECTIONS)
for e in auras.values():e['aura']['prompt']=prompt(DIRECTIONS[e['enchantment']])
counts=collections.Counter()
for f in sorted(SRC.glob('lot_*_partie_*.json')):
 w=json.loads(f.read_text())
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='RDFlow64Generate' and title in auras:
   old=n['widgets_values'][0];new=auras[title]['aura']['prompt'];assert old!=new
   n['widgets_values'][0]=new
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['caption']==old;n['widgets_values_named']['caption']=new
   counts['prompts']+=1
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title:
   old=n['widgets_values'][0];new,changed=change_shader(old)
   if changed:
    n['widgets_values'][0]=new
    if n.get('widgets_values_named') is not None:
     assert n['widgets_values_named']['fragment_shader']==old;n['widgets_values_named']['fragment_shader']=new
    counts['shaders']+=1
 (DST/f.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
assert counts=={'prompts':46,'shaders':139},counts
(DST/'audit_detaille_150.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
readme=(SRC/'LISEZ-MOI.md').read_text()
a="Le shader d'aura recherche les pixels d'énergie générés près de la silhouette et les place derrière le livre avec atténuation et directions variées. Un sprite RD vide ne crée aucune aura ; sa visibilité et son rendu en jeu restent à vérifier."
b="Les 46 prompts d'aura décrivent chacun une silhouette et une direction propres. Le shader utilise les pixels du sprite sans y superposer de motif périodique ; derrière le livre, leur alpha s'atténue vers l'extérieur et vers les bords du canevas, avec une marge de 3 pixels sans aura. Le livre lui-même peut toucher le bord. Un sprite vide ou caché sous le livre peut ne produire aucune aura visible ; sa visibilité et sa transparence en jeu restent à vérifier."
assert a in readme;readme=readme.replace(a,b)
readme += '\nLes 14 fichiers ont été modifiés pour les auras ; remplacer les versions précédentes plutôt que les mélanger. Voir `AUDIT_AURAS_TRANSPARENCE.md` pour les limites de ce correctif.\n'
(DST/'LISEZ-MOI.md').write_text(readme)
report=(SRC/'AUDIT_PROMPTS_COULEURS_AURAS.md').read_text()
a="Les 46 utilisent seed 1002 et une palette, et leurs 46 prompts sont maintenant distincts : ceux de `blood_pact` et `blood_transfusion` ont été précisés pour ne plus reproduire respectivement ceux de `bloodthirst` et `bloodthirsty`. Les autres paramètres de génération sont inchangés. Le shader ne peut pas créer une aura si le sprite est vide, et aucune visibilité réelle n'a été vérifiée."
b="Les 46 utilisent seed 1002 et une palette, et leurs prompts ont été réécrits avec une direction propre à chaque enchantement, y compris `blood_pact` et `blood_transfusion`. Les autres paramètres RD sont inchangés. Le shader ne rajoute plus les motifs sinusoïdaux ni la recherche radiale ; le sprite et la variation de distance pilotent la forme. Son alpha est atténué vers l'extérieur et les bords, avant 3 pixels totalement sans aura au bord. Un sprite vide ou caché sous le livre peut rester invisible. Aucune visibilité réelle n'a été vérifiée ; voir `AUDIT_AURAS_TRANSPARENCE.md`."
assert a in report;report=report.replace(a,b)
a="Les prompts des logos et des auras, y compris les deux corrections précédentes, n'ont pas été modifiés."
b="Les prompts des logos n'ont pas été modifiés. Les auras ont ensuite été réécrites individuellement, en conservant leurs directions distinctes."
assert a in report;report=report.replace(a,b)
(DST/'AUDIT_PROMPTS_COULEURS_AURAS.md').write_text(report)
(DST/'AUDIT_AURAS_TRANSPARENCE.md').write_text('''# Auras : transparence, bords et diversité

## Modifications

- Les 46 générateurs d'aura gardent leur seed 1002 et leur palette ; leurs prompts ont chacun une direction décrite spécifiquement (silhouette, sens et caractère), détaillée dans `PROMPTS_AURAS.md`.
- Les 139 compositions aux niveaux avec aura utilisent directement le sprite RD aux coordonnées du pixel. L'ancien profil sinusoïdal récurrent et la recherche radiale du premier pixel ont été supprimés : ils pouvaient imposer des motifs répétés et déformer le dessin. Les niveaux sans aura ne changent pas.
- L'alpha du sprite est multiplié par un fondu progressif selon la distance au livre et par un fondu vers les limites du 64×64. Les trois rangées/colonnes les plus proches de chaque bord ne contiennent pas d'aura. Cette marge ne s'applique pas au livre lui-même, qui touche parfois les bords. Les contours des motifs restent en pixels ; le fondu est une vraie variation d'alpha, pas un flou RGB.
- Les niveaux, rayons, teintes et masques d'origine sont conservés, comme les autres nœuds, le partage familial et les ombres d'origine, y compris sur le ruban. Aucun générateur ou nœud de sortie n'a été ajouté.

## Limites importantes

La lecture directe respecte mieux la forme générée mais peut rendre l'aura invisible si RD dessine toute l'énergie sous le livre, ou si son sprite est vide. La consigne de transparence du prompt reste une intention ; c'est surtout le shader qui calcule l'alpha. Les couleurs et les formes générées ne sont pas garanties. Le dégradé peut être modifié ou seuillé par le moteur de rendu Minecraft selon la couche utilisée : une vérification en jeu est indispensable.

Tests statiques et simulations de sprites artificiels seulement ; pas de rendu RD Flow, d'exécution GLSL GPU, de job Cloud ni de validation en jeu. Le coût Cloud réel reste inconnu ; demander confirmation avant toute dépense. La limite de liens reste estimative et dépend de la version des nœuds.
''')
lines=['# Prompts des 46 auras','',"Chaque prompt est une intention, pas un rendu. Palette et seed restent celles du graphe.",'']
for e in records:
 if 'aura' in e:lines += [f"## {e['index']:03d} — {e['enchantment']}",'',f"**Niveaux :** {', '.join(map(str,e['aura_levels']))}",'',f"**Palette :** `{e['aura']['palette']}`",'',e['aura']['prompt'],'']
(DST/'PROMPTS_AURAS.md').write_text('\n'.join(lines))
parts=json.loads((DST/'INDEX_PARTIES.json').read_text())
common=sorted(f.name for f in DST.iterdir() if f.is_file() and not f.name.startswith('lot_'))
def archive(out,files):
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:z.write(DST/f,arcname=f)
 with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==set(files)
for lot in range(1,6):archive(Path(f'deliverables/rdflow_lot_{lot:02d}_auras_transparentes.zip'),common+[p['file'] for p in parts if p['lot']==lot])
archive(Path('deliverables/rdflow_lots_01_05_auras_transparentes.zip'),common+[p['file'] for p in parts])
print('PASS',counts)
