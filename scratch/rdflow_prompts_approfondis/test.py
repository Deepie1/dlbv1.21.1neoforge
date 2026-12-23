#!/usr/bin/env python3
"""Compare the released graphs and documentation against the shadow-restored base."""
from pathlib import Path
import collections,copy,json,zipfile
from details import MINOR
src=Path('deliverables/rdflow_lots_audites_ombres');dst=Path('deliverables/rdflow_lots_prompts_approfondis')
before=json.loads((src/'audit_detaille_150.json').read_text());after=json.loads((dst/'audit_detaille_150.json').read_text())
assert len(before)==len(after)==150
families=collections.defaultdict(list)
for a,b in zip(before,after):
 expected=copy.deepcopy(a);title=a['minor']['title'];families[title].append(a)
 expected['minor']['prompt']=b['minor']['prompt'];assert expected==b
 assert a['minor']['prompt']!=b['minor']['prompt']
assert len(families)==len(MINOR)==125
changes={}
for title,es in families.items():
 keys=[e['enchantment'] for e in es if e['enchantment'] in MINOR];assert len(keys)==1
 e=es[0];current=after[e['index']-1]
 old=e['minor']['prompt'];new=current['minor']['prompt'];marker=' The complete subject is centered'
 assert new==old.replace(marker,' '+MINOR[keys[0]]+marker) and old.count(marker)==1
 assert all(after[x['index']-1]['minor']['prompt']==new for x in es)
 changes[title]=(old,new)
assert len(set(v[0] for v in changes.values()))==len(set(v[1] for v in changes.values()))==125
stats=collections.Counter()
for f in sorted(src.glob('lot_*_partie_*.json')):
 a=json.loads(f.read_text());b=json.loads((dst/f.name).read_text());expected=copy.deepcopy(a)
 for n in expected['nodes']:
  stats[n['type']]+=1
  if n['type']=='RDFlow64Generate' and n.get('title') in changes:
   old,new=changes[n['title']];assert n['widgets_values'][0]==old;n['widgets_values'][0]=new
   if n.get('widgets_values_named') is not None:
    assert n['widgets_values_named']['caption']==old;n['widgets_values_named']['caption']=new
   stats['minor_changed']+=1
 assert expected==b, f.name
assert stats['minor_changed']==125 and stats['RDFlow64Generate']==296 and stats['SaveImage']==598
assert sum(not e['small_sprites_visible'] for e in after)==40
assert len({e['main']['prompt'] for e in after})==125
assert len({e['aura']['prompt'] for e in after if 'aura' in e})==46
for f in src.glob('*.png'):assert f.read_bytes()==(dst/f.name).read_bytes()
for f in ['INDEX_PARTIES.json','CHOIX_DES_LOGOS_ET_AURAS.md','PLAN_BOUCLES_449.md','plan_boucles_449.json']:
 assert (src/f).read_bytes()==(dst/f).read_bytes()
t=(dst/'PROMPTS_ET_EFFETS.md').read_text()
for e in after:
 header=f"## {e['index']:03d} — {e['enchantment']}\n";start=t.index(header);end=t.find('\n## ',start+len(header));s=t[start:] if end<0 else t[start:end]
 assert s.count(e['minor']['prompt'])==1 and s.count(e['main']['prompt'])==1
parts=json.loads((dst/'INDEX_PARTIES.json').read_text());common={f.name for f in dst.iterdir() if f.is_file() and not f.name.startswith('lot_')}
for lot in range(0,6):
 archive=Path('deliverables/rdflow_lots_01_05_prompts_approfondis.zip' if lot==0 else f'deliverables/rdflow_lot_{lot:02d}_prompts_approfondis.zip')
 files=common|{p['file'] for p in parts if lot==0 or p['lot']==lot}
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and set(z.namelist())==files
  for f in files:assert z.read(f)==(dst/f).read_bytes(),(archive,f)
print('PASS strict equality: only 125 minor-generator captions change across 14 complete graphs; all shader code, links, masks, seeds, settings, save nodes and 2 aura prompts untouched.')
print('PASS 150 records; 125 family-shared minor captions and generators, 125 logo captions, 46 aura captions, 40 masked; 296 RD generators and 598 final PNG nodes.')
print('PASS complete per-enchantment prompt documentation and 6 archives.')
print('NOT TESTED: RD inference, GPU runtime, Cloud cost, actual image quality, aura visibility or game.')
