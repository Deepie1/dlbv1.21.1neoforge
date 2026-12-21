#!/usr/bin/env python3
"""Static, independent structural checks plus small synthetic pixel invariants."""
from pathlib import Path
import collections,json,random,re,subprocess
branch='origin/arena/19ce4d66-dlbv1-21-1neoforge';old=json.loads(subprocess.check_output(['git','show',branch+':deliverables/retouche_50_premiers/workflow_50_premiers_livres_6_passes.json']))
root=Path('deliverables/50_livres_couleurs_protegees');w=json.loads((root/'workflow_50_livres_couleurs_protegees.json').read_text());prof=json.loads((root/'palettes_50.json').read_text());a={x['id']:x for x in old['nodes']};n={x['id']:x for x in w['nodes']};l={x[0]:x for x in w['links']}
assert len(n)==len(w['nodes'])==4640 and len(l)==len(w['links'])==9273 and len(prof)==50
for lid,s,so,d,di,typ in w['links']:
 assert lid in n[s]['outputs'][so]['links'] and n[d]['inputs'][di]['link']==lid,(lid,s,d)
 assert n[s]['outputs'][so]['type']==typ or '*' in (typ,n[s]['outputs'][so]['type'])
adj=collections.defaultdict(list);rev=collections.defaultdict(list);deg={id:0 for id in n}
for _,s,so,d,di,t in w['links']:adj[s].append(d);rev[d].append(s);deg[d]+=1
q=collections.deque(i for i in deg if deg[i]==0);vis=0
while q:
 u=q.popleft();vis+=1
 for v in adj[u]:
  deg[v]-=1
  if deg[v]==0:q.append(v)
assert vis==len(n)
def src(id,key):return l[next(x['link'] for x in n[id]['inputs'] if x['name']==key)][1]
def anc(root):
 seen=set();q=[root]
 while q:
  u=q.pop()
  if u in seen:continue
  seen.add(u);q.extend(rev[u])
 return seen
outputs={x['id'] for x in n.values() if x['type']=='SaveImage' and x.get('mode',0)==0};assert len(outputs)==50
assert len([v for v in n.values() if v['type']=='KSampler'])==300
allks=set()
for item in prof:
 i=item['index'];pid={1:64,2:66}.get(i,91+(i-3)*9)
 assert n[pid]['widgets_values']==a[pid]['widgets_values'] and n[pid]['widgets_values_named']==a[pid]['widgets_values_named']
 for st in range(1,7):
  t=next(v for v in n.values() if v.get('title')==f'Retouche {i:03d} — consigne zone {st:02d}')
  assert 'FINAL MATERIAL' in t['widgets_values'][1] and t['widgets_values_named']['string_b']==t['widgets_values'][1]
 out=item['save_node'];assert out in outputs and src(out,'images')==item['final_node']
 ancestors=anc(out);ks={v for v in ancestors if n[v]['type']=='KSampler'};assert len(ks)==6 and not ks&allks;allks.update(ks)
 assert item['source_ai'] in ancestors and item['model_sampler'] in ks and {54,63,78,974}.issubset(ancestors)
 base=int(item['couverture_principale'][1:],16);dark=int(item['detail_1'][1:],16);accent=int(item['detail_2'][1:],16);band=int(item['bandeau'][1:],16);gold=int(item['boucle'][1:],16)
 assert len({base,dark,accent})==3 and gold==0xC6A365
 assert all(c in [int(x[1:],16) for x in item['palette_originale']] for c in (base,dark,accent,band))
 for label,col in [('COUVERTURE PRINCIPALE',base),('DÉTAIL 1',dark),('DÉTAIL 2',accent),('BANDEAU UNI',band)]:
  v=next(x for x in n.values() if x.get('title','').startswith(f'{i:03d} — {label} '));assert v['type']=='EmptyImage' and v['widgets_values']==[960,160,1,col] and v['id'] in ancestors
 # Traverse backwards: optional aura, exact page restoration, gold, and two
 # band segments with the very same source EmptyImage.
 final=item['final_node'];book=src(final,'destination') if item['aura'] else final
 if item['aura']:
  assert n[final]['title'].endswith('aura facultative bornée');key=item['aura']['collision_node'];assert src(key,'image')==book
  assert n[key]['widgets_values']==[int(item['aura']['color'][1:],16)] and 5153 in anc(final)
 assert n[book]['title']==f'{i:03d} — pages originales restaurées' and src(book,'source')==54
 page_mask=src(book,'mask');assert n[page_mask]['title']=='PROTECTION — union des deux pages'
 b=src(book,'destination');assert n[b]['title']==f'{i:03d} — boucle dorée unie';assert n[src(b,'source')]['widgets_values']==[960,160,1,gold]
 b=src(b,'destination');assert n[b]['title']==f'{i:03d} — bandeau bas même couleur';band_source=src(b,'source')
 b=src(b,'destination');assert n[b]['title']==f'{i:03d} — bandeau haut uni' and src(b,'source')==band_source
 assert n[band_source]['widgets_values']==[960,160,1,band]
assert len(allks)==300
for id in allks:
 assert n[id]['widgets_values'][2:]==[50,1.5,'euler','simple',0.55]
 assert n[id]['widgets_values_named']['denoise']==0.55
for id in [54,78,974,975,978,981,984,987,990,993,5109,5112]:assert n[id]['widgets_values']==a[id]['widgets_values']
assert n[974]['widgets_values']==['klein_pixel_32.safetensors',1]
assert n[5153]['type']=='SolidMask' and n[5153]['widgets_values']==[0.0,960,160]
# Pure-Python bit-exact simulation of the final compositing with synthetic masks.
# It deliberately tests overlap and page precedence; it is not a visual test.
r=random.Random(6812)
for _ in range(150):
 size=400;original=[tuple(r.randrange(256) for _ in range(3)) for _ in range(size)]
 cover=[r.randrange(2) for _ in range(size)];up=[r.randrange(2) for _ in range(size)];low=[r.randrange(2) for _ in range(size)];clasp=[r.randrange(2) for _ in range(size)];front=[r.randrange(2) for _ in range(size)];right=[r.randrange(2) for _ in range(size)];page=[bool(x or y) for x,y in zip(front,right)]
 safe=[bool(cover[i] and not (page[i] or up[i] or low[i] or clasp[i])) for i in range(size)];su=[bool(up[i] and not page[i] and not clasp[i]) for i in range(size)];sl=[bool(low[i] and not page[i] and not clasp[i]) for i in range(size)];sg=[bool(clasp[i] and not page[i]) for i in range(size)]
 color=[(22,66,30),(50,34,65),(125,155,76)];band=(35,22,68);gold=(198,163,101);pixels=original.copy()
 for k in range(size):
  if safe[k]:pixels[k]=color[r.randrange(3)]
  if su[k] or sl[k]:pixels[k]=band
  if sg[k]:pixels[k]=gold
  if page[k]:pixels[k]=original[k]
 assert all(pixels[k]==original[k] for k in range(size) if page[k])
 assert all(pixels[k] in color for k in range(size) if safe[k])
 assert all(pixels[k]==band for k in range(size) if (su[k] or sl[k]))
 assert all(pixels[k]==gold for k in range(size) if sg[k])
print('OK: acyclic graph, reciprocal links, 50 outputs × six distinct samplers = 300, LoRA and image references retained.')
print('OK: 50 three-colour cover palettes, one matching ribbon colour, one gold clasp and source-page restoration paths; 0.55 denoise experimental.')
print('OK: auras disabled by default; optional colour collision gate wired for each of',sum(x['aura'] is not None for x in prof),'eligible profiles.')
print('OK: 150 synthetic overlap tests for page precedence, at-most-three colours on safe cover, fixed ribbon and fixed clasp.')
print('NOT tested: Comfy Cloud node availability/import/runtime; selected Cloud images; real-mask geometric accuracy; coherent AI motifs; aura semantics; performance and cost.')
