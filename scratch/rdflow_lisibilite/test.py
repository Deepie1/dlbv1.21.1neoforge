#!/usr/bin/env python3
"""Graph integrity, semantics of targeted changes and archive identity (no rendering)."""
from pathlib import Path
import collections,csv,json,re,zipfile
import designs
root=Path('deliverables');dst=root/'rdflow_lots_01_11_lisibles'
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())['records'][:330]
records={e['index']:e for e in plan};seen=collections.Counter();stats=collections.Counter();modified_books=[]
for lot in range(1,12):
 src=root/('rdflow_lots_contraste_outils' if lot<=5 else f'rdflow_lot_{lot:02d}')
 for p in sorted((dst/f'lot_{lot:02d}').glob('lot_*_partie_*.json')):
  old=json.loads((src/p.name).read_text());new=json.loads(p.read_text());ns={n['id']:n for n in new['nodes']};ls={l[0]:l for l in new['links']};prev={n['id']:n for n in old['nodes']}
  assert len(ns)==len(new['nodes']) and len(ls)==len(new['links'])
  assert new['last_node_id']==max(ns) and new['last_link_id']==max(ls)
  before_saves={(n['title'],tuple(n['widgets_values'])) for n in old['nodes'] if n['type']=='SaveImage'}
  after_saves={(n['title'],tuple(n['widgets_values'])) for n in new['nodes'] if n['type']=='SaveImage'}
  assert before_saves==after_saves
  # Every aura and shadow shader is byte-identical to its published predecessor.
  for n in old['nodes']:
   if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in n.get('title',''):
    m=ns[n['id']];assert n['widgets_values'][0]==m['widgets_values'][0]
    assert 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in m['widgets_values'][0]
    stats['unchanged_aura_shaders']+=1
  for lid,a,ss,b,ds,typ in ls.values():
   assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type']
   assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
  # No cyclic dependencies; Comfy graph execution is dependency based, not node-number based.
  incoming=collections.Counter();out=collections.defaultdict(list)
  for lid,a,ss,b,ds,typ in ls.values():incoming[b]+=1;out[a].append(b)
  todo=collections.deque(x for x in ns if not incoming[x]);processed=0
  while todo:
   a=todo.popleft();processed+=1
   for b in out[a]:
    incoming[b]-=1
    if incoming[b]==0:todo.append(b)
  assert processed==len(ns),(p,'cycle')
  for n in ns.values():
   for pos,i in enumerate(n['inputs']):
    if i.get('link') is not None:assert ls[i['link']][3:5]==[n['id'],pos]
   for slot,o in enumerate(n['outputs']):
    for lid in o.get('links') or []:assert ls[lid][1:3]==[n['id'],slot]
   if n['type']=='RDFlow64Generate':
    assert n['widgets_values'][1:8]==[1002,'fixed',1,'transparent',16,4.,1]
    if n.get('widgets_values_named') is not None:assert n['widgets_values_named']['caption']==n['widgets_values'][0]
    stats['generators']+=1
   if n['type']=='GLSLShader' and n.get('widgets_values_named') is not None:assert n['widgets_values_named']['fragment_shader']==n['widgets_values'][0]
   if n['type']=='SaveImage':
    m=re.match(r'^(\d{3}) (.+?) — niveau (\d+)/(\d+)',n['title']);assert m
    ix,name,lv,mx=m.groups();ix=int(ix);lv=int(lv);mx=int(mx);e=records[ix]
    assert e['lot']==lot and e['enchantment']==name and mx==(10 if ix in (18,19,20,21) else e['declared_max'])
    seen[(ix,lv)]+=1;stats['saves']+=1
  estimate=sum(n['type']=='SaveImage' for n in ns.values())+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in ns.values() if n['type']=='GLSLShader')
  assert estimate<=850;stats['jobs']+=1
  if p.name=='lot_02_partie_01.json':
   assert estimate==792
   notes=[n for n in ns.values() if n['type']=='Note'];assert len(notes)==1 and '792/1000' in notes[0]['widgets_values'][0] and '20 générations' in notes[0]['widgets_values'][0]
   for ix,name in [(34,'blood_pact'),(35,'blood_transfusion'),(36,'blood_edge')]:
    motif=next(n for n in ns.values() if n['type']=='RDFlow64Generate' and n['title'].startswith(f'{ix:03d} {name} — sprite motif'))
    minor=next(n for n in ns.values() if n['type']=='RDFlow64Generate' and n['title'].startswith(f'{ix:03d} {name} — sprite minor'))
    assert designs.SPLIT[name][0] in motif['widgets_values'][0] and designs.SPLIT[name][1] in minor['widgets_values'][0]
    tint=next(n for n in ns.values() if n['title'].startswith(f'{ix:03d} — couleur motif '));assert tint['widgets_values'][0]==16777216
    for book in ns.values():
     if book['type']!='GLSLShader' or not book.get('title','').startswith(f'{ix:03d} {name} — niveau ') or 'composition couverture et livre' not in book['title']:continue
     for inp,gen in [('images.image1',motif),('images.image2',minor)]:
      link=ls[next(i['link'] for i in book['inputs'] if i['name']==inp)];norm=ns[link[1]]
      link=ls[next(i['link'] for i in norm['inputs'] if i['name']=='images.image0')];assert link[1]==gen['id']
     code=book['widgets_values'][0];assert 'o.rgb=clamp(o.rgb*1.05000' in code and 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in code
     modified_books.append(book)
  if lot==7:
   gen=[n for n in ns.values() if n['type']=='RDFlow64Generate' and n['title'].startswith('202 inverted_arrows — sprite motif')]
   if gen:
    assert len(gen)==1 and designs.D['inverted_arrows'][0] in gen[0]['widgets_values'][0]
    def ctl(key):return next(n['widgets_values'][0] for n in ns.values() if n.get('title','').startswith('202 — '+key))
    assert ctl('couleur couverture')==int('384A52',16) and ctl('couleur bandeau')==int('DFCAAA',16) and ctl('taille du logo')==86
    book=next(n for n in ns.values() if n['type']=='GLSLShader' and n['title'].startswith('202 inverted_arrows — niveau ') and 'composition couverture et livre' in n['title'])
    assert 'sampleBox(u_image2,p' not in book['widgets_values'][0] and 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in book['widgets_values'][0]
    stats['inverted']+=1
assert stats['jobs']==26 and stats['saves']==1105 and stats['generators']==732 and stats['inverted']==1 and len(modified_books)==20
expected={(e['index'],lv) for e in plan for lv in range(1,(10 if e['index'] in (18,19,20,21) else e['declared_max'])+1)}
assert set(seen)==expected and all(v==1 for v in seen.values())
with (dst/'AUDIT_330.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==330 and all(r['effet_source'] for r in rows)
changed=[r for r in rows if r['decision']=='corrigé'];assert len(changed)==len(designs.D)+len(designs.ALIASES)+len(designs.SPLIT)==41
with zipfile.ZipFile(root/'rdflow_lots_01_11_lisibles.zip') as z:
 assert z.testzip() is None
 assert set(z.namelist())=={f.relative_to(dst).as_posix() for f in dst.rglob('*') if f.is_file()}
 for f in dst.rglob('*'):
  if f.is_file():assert z.read(f.relative_to(dst).as_posix())==f.read_bytes()
print('PASS',dict(stats),'41 corrected concept entries, 20 split-family books, intact graph saves, graph DAGs, aura shaders and ZIP.')
print('NOT TESTED: actual RD Flow output, GPU rendering, Cloud execution, resource mapping, visual quality or cost.')
