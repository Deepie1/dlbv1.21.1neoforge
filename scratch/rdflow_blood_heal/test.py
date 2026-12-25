#!/usr/bin/env python3
"""Check that only Blood Transfusion changes; no RD or GPU execution."""
from pathlib import Path
import collections,csv,json,re,zipfile
import numpy as np
root=Path('deliverables');src=root/'rdflow_lots_01_02_revue_symboles';out=root/'rdflow_lots_01_02_soin_vert'
full=json.loads((out/'lot_02/lot_02_partie_01.json').read_text());before=json.loads((src/'lot_02/lot_02_partie_01.json').read_text());old={n['id']:n for n in before['nodes']};assert before['links']==full['links'] and len(old)==len(full['nodes'])
changed=[]
for n in full['nodes']:
 b=old[n['id']]
 if n==b:continue
 assert n['title'].startswith('035 '),(n['id'],n['title']);changed.append(n['id'])
 assert n['type'] in ('PrimitiveInt','RDFlow64Generate')
assert sorted(changed)==[125,126,127,303,306],changed
for lot in (1,2):
 for f in (src/f'lot_{lot:02d}').glob('*.json'):
  if f.name=='lot_02_partie_01.json':continue
  assert f.read_bytes()==(out/f'lot_{lot:02d}'/f.name).read_bytes()
def graph(w):
 ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};assert len(ns)==len(w['nodes']) and len(ls)==len(w['links'])
 assert max(ns)==w['last_node_id'] and max(ls)==w['last_link_id']
 for lid,a,ss,b,ds,typ in ls.values():assert ns[a]['outputs'][ss]['type']==typ==ns[b]['inputs'][ds]['type'] and lid in ns[a]['outputs'][ss]['links'] and ns[b]['inputs'][ds]['link']==lid
 for n in ns.values():
  for i in n.get('inputs',[]):
   if i.get('link') is not None:assert i['link'] in ls and ls[i['link']][3]==n['id']
  for o in n.get('outputs',[]):
   for lid in o.get('links') or []:assert lid in ls and ls[lid][1]==n['id']
 return ns,ls
def prev(n,key,ns,ls):
 port=next(i for i in n['inputs'] if i['name']==key);return ns[ls[port['link']][1]]
fn,fl=graph(full);solo=json.loads((out/'correctif_blood_transfusion/blood_transfusion_seul_10_niveaux.json').read_text());sn,sl=graph(solo)
assert [n['widgets_values'][0] for n in sn.values() if n.get('title','').startswith('035 — couleur couverture ')]==[int('C5F2C8',16)]
assert [n['widgets_values'][0] for n in sn.values() if n.get('title','').startswith('035 — couleur bandeau ')]==[int('FAFFFA',16)]
sg=[n for n in sn.values() if n['type']=='RDFlow64Generate'];assert len(sg)==3
for n in sg:
 cap=n['widgets_values'][0];assert n['widgets_values_named']['caption']==cap and n['widgets_values_named']['palette']==n['widgets_values'][-1]
 assert 'green' in cap.lower() and ('plus sign' in cap.lower() or 'plus signs' in cap.lower())
for n in sn.values():
 b=fn[n['id']];assert n['widgets_values']==b['widgets_values'] if 'widgets_values' in n else True
levels=set();active=[]
for n in sn.values():
 if n['type']!='SaveImage':continue
 assert n['title'].startswith('035 blood_transfusion ');lv=int(re.search(r'niveau (\d+)/10',n['title']).group(1));levels.add(lv)
 final=prev(n,'images',sn,sl);book=prev(final,'images.image0',sn,sl);c=prev(book,'ints.u_int0',sn,sl);r=prev(book,'ints.u_int1',sn,sl)
 assert c['widgets_values'][0]==int('C5F2C8',16) and r['widgets_values'][0]==int('FAFFFA',16)
 norm=prev(book,'images.image1',sn,sl);gen=prev(norm,'images.image0',sn,sl);assert 'healing plus sign' in gen['widgets_values'][0].lower()
 code=final['widgets_values'][0];m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m
 if int(m.group(1)):
  assert prev(final,'ints.u_int1',sn,sl)['id']==c['id'];ag=prev(final,'images.image1',sn,sl);assert 'healing plus signs' in ag['widgets_values'][0].lower();active.append(lv)
  assert 'coverLight-0.26' in code and 'edgeFade=smoothstep(2.0,9.0,edgeDistance)' in code
 assert 'if(bookAlpha>0.5){result.rgb*=1.0-masks.g*' in code
assert levels==set(range(1,11)) and sorted(active)==list(range(5,11))
# New cover is light, and the shader adjusts any aura color darker by >= .26 before alpha.
weights=np.array([.2126,.7152,.0722]);v=np.array([197,242,200])/255;L=v@weights;assert L>.70
target=L-.26;rng=np.random.default_rng(123);colors=np.vstack([rng.random((500,3)),np.eye(3),np.zeros((1,3)),np.ones((1,3))]);C=colors@weights;factor=np.where(C>target,np.clip(target/np.maximum(C,.0001),0,1),1);assert np.all((colors*factor[:,None])@weights<=L-.26+1e-9)
rows=list(csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline='')));row=next(r for r in rows if r['enchantement']=='blood_transfusion');assert row['couverture_revue']=='#C5F2C8' and row['ruban_revu']=='#FAFFFA' and 'croix vertes' in row['raison_individuelle']
with zipfile.ZipFile(root/'rdflow_lots_01_02_soin_vert.zip') as z:
 assert z.testzip() is None and set(z.namelist())=={str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print('PASS: exactly 5 Blood Transfusion nodes changed; all other enchantments and six other JSON files untouched.')
print('PASS: 10 levels, green cross prompts and palettes, light-green/white cover, 6 aura levels and preserved shadows.')
print('PASS: standalone dependency closure, links, archive and numerical pre-alpha contrast.')
print('NOT TESTED: RD Flow, GPU, Cloud, Minecraft, actual visual legibility and perceptual contrast.')
