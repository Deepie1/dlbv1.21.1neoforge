#!/usr/bin/env python3
"""Isolate the three existing Miasma levels without running ComfyUI."""
from pathlib import Path
from collections import Counter,defaultdict
import copy,json,re,shutil,uuid
A=Path('deliverables/livres_sdxl_multizones'); R=Path('deliverables/livres_sdxl_miasma');R.mkdir(parents=True,exist_ok=True)
for p in A.glob('*.png'):shutil.copy2(p,R/p.name)
w=json.loads((A/'deep_lucky_block_livres_enchantes.json').read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
outs=[n for n in w['nodes'] if n['type']=='SaveImage' and re.fullmatch(r'006 miasma_shroud niveau [123] — SORTIE PNG',n.get('title',''))]
assert len(outs)==3
# A graph execution of the output nodes needs exactly these ancestors.
selected=set();stack=[n['id'] for n in outs]
while stack:
 n=stack.pop()
 if n in selected:continue
 selected.add(n)
 for p in ns[n].get('inputs',[]):
  if p.get('link') is not None:stack.append(ls[p['link']][1])
notes=[n for n in w['nodes'] if n['type']=='Note' and 'PAS DE LANCEMENT' in n.get('title','')];assert len(notes)==1
selected.add(notes[0]['id'])
nodes=[copy.deepcopy(n) for n in w['nodes'] if n['id'] in selected]
links=[copy.deepcopy(l) for l in w['links'] if l[1] in selected and l[3] in selected];ids={l[0] for l in links}
for n in nodes:
 for p in n.get('outputs',[]):p['links']=[x for x in (p.get('links') or []) if x in ids]
 for p in n.get('inputs',[]):assert p.get('link') is None or p['link'] in ids
 if n['type']=='Note':
  n['title']='À LIRE — UN ENCHANTEMENT, 3 NIVEAUX, 10 PASSES'
  n['widgets_values']=['MIASME : 3 niveaux, 10 passes KSampler, 3 fichiers PNG. Une exécution complète peut être facturée. Vérifier SDXL, ControlNet et les six masques avant de lancer. Les pages et le contour sont protégés si les masques sont corrects. Effets extérieurs au niveau III uniquement, transparence approximative. Aucun rendu réel ni exécution Cloud testés.']
 if n['type']=='CLIPTextEncode' and '— couverture — consigne' in n.get('title',''):
  n['widgets_values'][0]=n['widgets_values'][0].replace('details #463451 and #7D9B4C','details #463451 and #D6C74A')
# Lay out the setup followed by one row per level, grouped by material.
common=[];stage=defaultdict(list); saves=[]
for n in nodes:
 m=re.match(r'^006 miasma_shroud niveau (\d+) — (couverture|bandeau|boucle|effets_exterieurs) —',n.get('title',''))
 if m:stage[(int(m[1]),m[2])].append(n)
 elif n['type']=='SaveImage':saves.append(n)
 else:common.append(n)
common.sort(key=lambda n:n['order'])
for i,n in enumerate(common):n['pos']=[(i%8)*980,-3000+(i//8)*410]
for (level,name),items in stage.items():
 x={'couverture':0,'bandeau':2150,'boucle':4300,'effets_exterieurs':6450}[name];y=(level-1)*2600
 for i,n in enumerate(sorted(items,key=lambda n:n['order'])):n['pos']=[x+(i%4)*500,y+(i//4)*360]
for n in saves:
 level=int(re.search(r'niveau (\d+)',n['title']).group(1));n['pos']=[8700,(level-1)*2600]
w.update({'id':str(uuid.uuid4()),'nodes':nodes,'links':links,'last_node_id':max(n['id'] for n in nodes),'last_link_id':max(l[0] for l in links),'groups':[],'extra':{'ds':{'scale':0.7,'offset':[35,3040]}}})
(R/'deep_lucky_block_livres_enchantes.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
c=Counter(n['type'] for n in nodes)
assert c['KSampler']==10 and c['SaveImage']==3 and c['ControlNetApplyAdvanced']==10
assert sum(n['type']=='KSampler' and 'effets_exterieurs' in n['title'] for n in nodes)==1
print('Miasma only:',len(nodes),'nodes,',len(links),'links,',c['KSampler'],'samplers,',c['SaveImage'],'outputs')
