#!/usr/bin/env python3
"""Construire les chaînes à partir des 50 profils et des maxima du registre."""
import json,re,uuid
from pathlib import Path
R=Path('deliverables/livres_progressifs_pixellab'); R.mkdir(exist_ok=True,parents=True)
palettes=json.loads(Path('deliverables/50_livres_couleurs_protegees/palettes_50.json').read_text())
profiles=json.loads(Path('deliverables/retouche_6_zones_individualisee/profils_effets_100.json').read_text())[:50]
old=json.loads(Path('deliverables/retouche_50_premiers/workflow_50_premiers_livres_6_passes.json').read_text());nodes={n['id']:n for n in old['nodes']}
directions={int(line.split('\t')[0]):line.split('\t')[1] for line in Path('scratch/retouche_zones/directions_matieres_100.tsv').read_text().splitlines()}
manifest=[]
for p,profile in zip(palettes,profiles):
 i=p['index']; assert i==profile['index'] and p['enchantment']==profile['enchantment']
 name=p['enchantment']; declared=json.loads(Path(f'src/main/resources/data/deep_lucky_block/enchantment/{name}.json').read_text())['max_level']
 assert declared==profile['declared_maximum'],(name,declared,profile['declared_maximum'])
 # The Lucky Chest directly draws from 1..NormalEnchantLevels.maximum, with no
 # filtering in its registry cache. Cap 10 applies to this mod namespace only.
 maxlevel=min(10,declared)
 node_id={1:64,2:66}.get(i,91+(i-3)*9)
 text=nodes[node_id]['widgets_values'][0]
 core=re.search(r'(?:CORE VISION|CORE VISUAL STORY|CORE ENCHANTMENT SCENE)\s*\n+(.*?)(?=\n\s*ELEMENT-SPECIFIC (?:COLOR )?PALETTE)',text,re.S|re.I)
 if not core: raise RuntimeError(f'CORE introuvable pour {name}')
 sections=re.findall(r'<obj_([1-5])>[^\n]*\n+(.*?)(?=<obj_[1-5]>|\Z)',text,re.S)
 stage={int(k):v.strip() for k,v in sections}
 assert len(stage)==5,(name,len(stage))
 entry={k:p[k] for k in ('index','enchantment','couverture_principale','detail_1','detail_2','bandeau')}
 entry.update({'maximum_declare':declared,'maximum_normal':maxlevel,'effets':profile['outside_gate'],'motion':profile['motion'],'niveaux':[]})
 for level in range(1,maxlevel+1):
  choice=5 if maxlevel==1 else 1+round(4*(level-1)/(maxlevel-1))
  segment=stage[choice]
  segment=re.split(r'\n\s*(?:MOTION AND PHYSICAL COMPOSITION|DISTINCT IDENTITY|MINECRAFT PIXEL ART|READABILITY AND FINAL INSPECTION)',segment,1)[0]
  segment=re.sub(r'\b(?:level|candidate)\s+(?:[IVX]+|[1-5])\b','previous development stage',segment,flags=re.I)
  segment=re.sub(r'\bfive (?:books|candidates|stages)\b','one book',segment,flags=re.I)
  desc=(f'One single closed Minecraft enchanted book, 64 by 64 pixels, same silhouette and view as source. '
        f'Enchantment {name}; actual level {level} of {maxlevel}. '
        f'Continue evolving the previous image, while preserving the original book structure and the protected pages. '
        f'At this level develop the transformation in a visually readable way; avoid repeating unchanged motifs. '
        f'{core.group(1).strip()}\n\nMaterial direction: {directions[i]}.\n\n'
        f'Visual progression guidance: {segment}\n\n'
        f'Use coarse deliberate blocks on the original 4 by 4 pixel grid. No text, letters, extra books, or symbols pasted on. '
        f'Keep a single main cover colour, at most two cover detail colours, a uniform ribbon and gold clasp. '
        f'Keep page pixels exactly as the reference. '
        f'Any exterior effect must follow this theme: {profile["motion"]}. '
        f'Only change masked areas. The model receives the original reference and the previous level.')
  # PixelLab's older endpoint has no advertised text-length cap, but very long
  # prompts can be truncated by the model; this is documented, not hidden.
  entry['niveaux'].append({'niveau':level,'source_visuelle_ancienne':choice,'description':desc,'seed':i*1000+level})
 manifest.append(entry)
assert len(manifest)==50
(R/'niveaux_et_prompts.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

def light(p):
 r,g,b=(int(p[i:i+2],16) for i in (1,3,5))
 # visibly lighter and chosen from a fixed tinted spectrum; collision still
 # checked against the actual original + palette at runtime.
 a=[round(c+(255-c)*.78) for c in (r,g,b)]
 return '#%02X%02X%02X'%tuple(a)

def workflow(entries):
 ns=[];ls=[];nid=0;lid=0
 def node(typ,title,pos,inputs,outputs,widgets,size=(300,150)):
  nonlocal nid
  nid+=1
  n={'id':nid,'type':typ,'pos':pos,'size':list(size),'flags':{},'order':len(ns),'mode':0,
   'inputs':[{'name':a,'type':b,'link':None} for a,b in inputs],
   'outputs':[{'name':a,'type':b,'links':[]} for a,b in outputs],
   'properties':{'Node name for S&R':typ},'widgets_values':widgets,'title':title}
  ns.append(n);return n
 def link(a,slot,b,index):
  nonlocal lid
  lid+=1; t=a['outputs'][slot]['type'];assert t==b['inputs'][index]['type'];b['inputs'][index]['link']=lid;a['outputs'][slot]['links'].append(lid);ls.append([lid,a['id'],slot,b['id'],index,t])
 text=('LIVRES PROGRESSIFS PIXELLAB — 64×64. Un nœud par niveau réellement accessible via les livres de coffres, plafond normal du mod pris en compte. '
       'Charger les six PNG des masques dans les six nœuds CHARGER MASQUE. La référence est incluse dans le pack du nœud. Le niveau précédent est l’image inpaintée ; la référence d’origine est envoyée comme init_image. '
       'Les pages et le contour reprennent les pixels de l’original ; bandeau et boucle sont unis. Aura confinée au fond et aux bords de 64×64. '
       'L’autorisation est désactivée par défaut : chaque niveau peut facturer un appel PixelLab. Ce prototype nécessite un Custom Build et une configuration sécurisée de PIXELLAB_API_KEY. '
       'Aucune garantie de compatibilité Cloud, de coût, de qualité ou de progression. Ne pas relancer après un délai sans vérifier l’historique PixelLab.')
 note=node('Note','À LIRE — prototype non testé',[-540,-500],[],[],[text],(650,260))
 base=node('DLBLivreBase','RÉFÉRENCE 64×64',[-540,-100],[],[('IMAGE','IMAGE')],[])
 consent=node('DLBLivreAutorisation','APPELS PAYANTS — OFF PAR DÉFAUT',[-540,100],[],[('AUTORISATION','DLB_AUTORISATION')],[False])
 masks=[]
 for idx,k in enumerate(('cuir','bandeau','boucle','pages','contour','fond')):
  load=node('LoadImage',f'CHARGER MASQUE {k.upper()} — {k}.png',[-1500,idx*260-450],[],[('IMAGE','IMAGE'),('MASK','MASK')],[k+'.png','image'],(300,170))
  conv=node('ImageToMask',f'MASQUE {k.upper()} — canal rouge',[-1100,idx*260-450],[('image','IMAGE')],[('MASK','MASK')],['red'],(300,90))
  link(load,0,conv,0);masks.append(conv)
 for row,e in enumerate(entries):
  prev=base; y=row*470
  glow=light(e['couverture_principale'])
  for lev in e['niveaux']:
   level=lev['niveau']; x=(level-1)*440
   ins=[('original','IMAGE'),('niveau_precedent','IMAGE'),('autorisation','DLB_AUTORISATION')]+[(f'masque_{k}','MASK') for k in ('cuir','bandeau','boucle','pages','contour','fond')]
   vals=[e['enchantment'],level,e['maximum_normal'],lev['description'],e['couverture_principale'],e['detail_1'],e['detail_2'],e['bandeau'],glow,e['effets'],lev['seed']]
   n=node('DLBLivreNiveauPixelLab',f'{e["index"]:03d} — {e["enchantment"]} — niveau {level}',[x,y],ins,[('IMAGE','IMAGE')],vals,(390,250))
   link(base,0,n,0);link(prev,0,n,1);link(consent,0,n,2)
   for j,m in enumerate(masks):link(m,0,n,3+j)
   save=node('SaveImage',f'SORTIE — {e["enchantment"]} niveau {level}',[x,y+290],[('images','IMAGE')],[],[f'livres/{e["index"]:03d}_{e["enchantment"]}/niveau_{level:02d}'],(350,120));link(n,0,save,0);prev=n
 return {'id':str(uuid.uuid4()),'revision':0,'last_node_id':nid,'last_link_id':lid,'nodes':ns,'links':ls,'groups':[], 'config':{},'extra':{},'version':0.4}
for e in manifest:
 p=R/'workflows'/f'{e["index"]:03d}_{e["enchantment"]}.json';p.write_text(json.dumps(workflow([e]),ensure_ascii=False,indent=2)+'\n')
(R/'workflow_50_enchantements.json').write_text(json.dumps(workflow(manifest),ensure_ascii=False,indent=2)+'\n')
print('50 enchantements ;',sum(e['maximum_normal'] for e in manifest),'niveaux ;',len(list((R/'workflows').glob('*.json'))),'workflows individuels + 1 global.')
