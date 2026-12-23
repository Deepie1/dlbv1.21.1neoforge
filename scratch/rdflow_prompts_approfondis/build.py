#!/usr/bin/env python3
"""Enrich only captions of existing minor generators; retain every other graph field."""
from pathlib import Path
import collections, copy, json, shutil, zipfile
from details import MINOR

src=Path('deliverables/rdflow_lots_audites_ombres')
dst=Path('deliverables/rdflow_lots_prompts_approfondis')
dst.mkdir(parents=True,exist_ok=True)
for f in src.iterdir():
 if f.is_file(): shutil.copyfile(f,dst/f.name)
records=json.loads((src/'audit_detaille_150.json').read_text())
groups=collections.defaultdict(list)
for e in records: groups[e['minor']['title']].append(e)
assert len(records)==150 and len(groups)==len(MINOR)==125
by_title={};used=set()
for title,group in groups.items():
 ids=[e['enchantment'] for e in group]
 matches=[i for i in ids if i in MINOR]
 assert len(matches)==1,(title,ids,matches)
 key=matches[0];used.add(key);old=group[0]['minor']['prompt']
 assert all(e['minor']['prompt']==old for e in group)
 marker=' The complete subject is centered'
 assert old.count(marker)==1
 new=old.replace(marker,' '+MINOR[key]+marker)
 by_title[title]=(old,new)
 for e in group:e['minor']['prompt']=new
assert used==set(MINOR)
counts=collections.Counter()
for source in sorted(src.glob('lot_*_partie_*.json')):
 w=json.loads(source.read_text())
 for n in w['nodes']:
  if n['type']=='RDFlow64Generate' and n.get('title') in by_title:
   old,new=by_title[n['title']];assert n['widgets_values'][0]==old
   n['widgets_values'][0]=new
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['caption']==old
    n['widgets_values_named']['caption']=new
   counts['captions']+=1
 (dst/source.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
assert counts['captions']==125
(dst/'audit_detaille_150.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
# The human-readable document contains one minor caption in each record's section.
text=(src/'PROMPTS_ET_EFFETS.md').read_text()
for e in records:
 old,new=by_title[e['minor']['title']]
 header=f"## {e['index']:03d} — {e['enchantment']}\n"
 start=text.index(header);end=text.find('\n## ',start+len(header));end=len(text) if end<0 else end
 section=text[start:end]
 assert section.count(old)==1,(e['enchantment'],section.count(old))
 text=text[:start]+section.replace(old,new)+text[end:]
(dst/'PROMPTS_ET_EFFETS.md').write_text(text)

subject=lambda p:p.split(' The complete subject is centered')[0]
minor_words=[len(subject(e['minor']['prompt']).split()) for e in records]
full_words=[len(e['minor']['prompt'].split()) for e in records]
report=(src/'AUDIT_PROMPTS_COULEURS_AURAS.md').read_text()
old='Ceci était destiné à conserver la même forme dans une famille, notamment l\'épée des Sharpness ; il faut choisir si cette contrainte doit céder la place à un générateur et prompt uniques pour chaque enchantement.'
new="Ce partage est conservé selon le choix explicite de l'utilisateur, notamment pour l'épée des Sharpness ; les prompts ne sont donc pas uniques par enchantement."
assert old in report;report=report.replace(old,new)
start=report.index('Les prompts de logo complets font ');end=report.index('\n\nLes palettes RD Flow',start)
report=report[:start]+f"""Les 125 prompts de petits sprites ont chacun reçu une phrase propre à leur sujet : forme, arêtes, facettes, couleurs ou traits distinctifs. Les bases partagées sont inchangées et les 125 générateurs existants sont conservés ; seules leurs descriptions changent. Sur les 150 entrées, la section avant les consignes communes fait désormais {min(minor_words)} à {max(minor_words)} mots, et le prompt complet {min(full_words)} à {max(full_words)} mots. Cette mesure inclut le préambule technique ; la longueur ne démontre ni la qualité ni la lisibilité du résultat.

Quarante enchantements ne montrent pas de petits sprites. Leurs générateurs restent présents et peuvent être exécutés et facturés ; enrichir leurs prompts ne les active pas dans la composition. Les prompts des logos et des auras, y compris les deux corrections précédentes, n'ont pas été modifiés."""+report[end:]
(dst/'AUDIT_PROMPTS_COULEURS_AURAS.md').write_text(report)
readme=(src/'LISEZ-MOI.md').read_text()
readme=readme.replace('Consulter `AUDIT_PROMPTS_COULEURS_AURAS.md` avant utilisation : tous les prompts ne sont pas uniques par enchantement, car certaines familles partagent la même base.', "Les 125 descriptions de petits sprites ont été enrichies par sujet. Les familles partagent toujours leurs générateurs et prompts de base, conformément au choix demandé : ils ne sont pas uniques par enchantement. Consulter `AUDIT_PROMPTS_COULEURS_AURAS.md` avant utilisation.")
(dst/'LISEZ-MOI.md').write_text(readme)
parts=json.loads((dst/'INDEX_PARTIES.json').read_text())
common=sorted(f.name for f in dst.iterdir() if f.is_file() and not f.name.startswith('lot_'))
def archive(out,files):
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:z.write(dst/f,arcname=f)
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None and set(z.namelist())==set(files)
for lot in range(1,6):
 archive(Path(f'deliverables/rdflow_lot_{lot:02d}_prompts_approfondis.zip'),common+[p['file'] for p in parts if p['lot']==lot])
archive(Path('deliverables/rdflow_lots_01_05_prompts_approfondis.zip'),common+[p['file'] for p in parts])
print('PASS',counts,'minor subject with prefix',min(minor_words),max(minor_words),'full',min(full_words),max(full_words))
