#!/usr/bin/env python3
"""Check exact selection and graph dependency equivalence to latest published source."""
from pathlib import Path
import collections,csv,hashlib,json,re,zipfile
root=Path('deliverables');src=root/'rdflow_lots_01_11_revue';dst=root/'rdflow_modifies_lots_01_07'
records=json.loads((dst/'LISTE_95.json').read_text());selected={e['index'] for e in records};assert len(records)==len(selected)==95
with (src/'REVUE_330.csv').open(encoding='utf8',newline='') as f:a=list(csv.DictReader(f))
subject={int(r['index']) for r in a if int(r['index'])<=210 and r['decision']=='redessiné'}
assert len(subject)==79 and len([e for e in records if e['modifications']==['teinte_famille']])==16
assert {e['index'] for e in records if 'sujet' in e['modifications']}==subject
assert 202 not in selected # Its correction was in an earlier revision, not the last one.
def inspect(path,selected_only=None):
 w=json.loads(path.read_text());ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(links)==len(w['links'])
 assert max(ns)==w['last_node_id'] and max(links)==w['last_link_id']
 for lid,a,ss,b,ds,typ in links.values():
  assert a in ns and b in ns and ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type']
  assert lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 # Graph digest keeps node widgets and connections but ignores remapped identifiers and layout.
 memo={};visiting=set()
 def digest(nid):
  if nid in memo:return memo[nid]
  assert nid not in visiting,('cycle',nid);visiting.add(nid);n=ns[nid];deps=[]
  for i in n.get('inputs',[]):
   lid=i.get('link')
   if lid is not None:
    l=links[lid];deps.append((i['name'],l[2],digest(l[1])))
  payload={'type':n['type'],'title':n.get('title'),'widgets':n.get('widgets_values'),'named':n.get('widgets_values_named'),'deps':deps}
  h=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode()).hexdigest();visiting.remove(nid);memo[nid]=h;return h
 result={}
 for n in ns.values():
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3])
  if selected_only is not None and ix not in selected_only:continue
  key=(n['title'],tuple(n['widgets_values']));assert key not in result;result[key]=digest(n['id'])
 est=sum(n['type']=='SaveImage' for n in ns.values())+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in ns.values() if n['type']=='GLSLShader')
 return w,result,est
expected={}
for p in sorted(src.glob('lot_*/*.json')):
 if int(p.parent.name[-2:])>7:continue
 _,saves,_=inspect(p,selected)
 for k,v in saves.items():assert k not in expected;expected[k]=v
assert len(expected)==337
counts=collections.Counter(int(title[:3]) for title,_ in expected)
assert all(counts[r['index']]==r['levels_declared'] for r in records)
full,actual,est=inspect(dst/'workflow_unique_tous_modifies_01_07.json');assert actual==expected and est==4824
assert len({int(title[:3]) for title,_ in actual})==95 and len(full['groups'])==95
index=json.loads((dst/'INDEX_PARTIES.json').read_text());assert len(index)==8
packed={}
for info in index:
 w,saves,estimate=inspect(dst/'parties_cloud'/info['file']);assert estimate==info['ui_estimate']<=850
 assert {int(t[:3]) for t,_ in saves}==set(info['enchantments']) and len(saves)==info['levels']
 for k,v in saves.items():assert k not in packed;packed[k]=v
assert packed==expected
# Same exact resource bytes used in the source deliverable.
for f in (dst/'ressources').iterdir():assert f.read_bytes()==(src/'ressources'/f.name).read_bytes()
with zipfile.ZipFile(root/'rdflow_modifies_lots_01_07.zip') as z:
 assert z.testzip() is None
 assert set(z.namelist())=={p.relative_to(dst).as_posix() for p in dst.rglob('*') if p.is_file()}
 for p in dst.rglob('*'):
  if p.is_file():assert z.read(p.relative_to(dst).as_posix())==p.read_bytes()
print('PASS exact 95-enchantment selection, 337 source-identical output dependency graphs, 1 full workflow and 8 Cloud partitions, link symmetry and archive bytes.')
print('NOT TESTED: RD Flow inference, GPU, Cloud execution, actual image quality, resource correspondence or cost.')
