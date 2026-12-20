#!/usr/bin/env python3
import collections,json,subprocess
from pathlib import Path
R=Path('deliverables/retouche_6_zones_effets_progressifs');base=json.loads(Path('deliverables/retouche_6_zones/workflow_100_livres_6_passes_lora32.json').read_text());b={x['id']:x for x in base['nodes']};w=json.loads((R/'workflow_100_livres_6_passes_effets_progressifs.json').read_text());n={x['id']:x for x in w['nodes']};L={x[0]:x for x in w['links']};profiles=json.loads((R/'profils_effets_100.json').read_text());ins=collections.defaultdict(list)
assert len(n)==len(w['nodes'])==5084 and len(L)==len(w['links'])==12196 and len(profiles)==100
for lid,s,so,d,di,ty in w['links']:
 assert lid in n[s]['outputs'][so]['links'] and n[d]['inputs'][di]['link']==lid
 assert n[s]['outputs'][so]['type']==ty or '*' in (n[s]['outputs'][so]['type'],ty)
 ins[d].append(s)
def src(id,name):
 a=next(v for v in n[id]['inputs'] if v['name']==name);l=L[a['link']];return (l[1],l[2])
def expect(id,name,s,slot=0):assert src(id,name)==(s,slot),(id,name,src(id,name),(s,slot))
def ancestors(r):
 S={r};q=[r]
 while q:
  for x in ins[q.pop()]:
   if x not in S:S.add(x);q.append(x)
 return S
def title(t):
 v=[x['id'] for x in n.values() if x.get('title')==t];assert len(v)==1,(t,v);return v[0]
mask={'aucun':977,'dernier':996,'positions_3_4_5':title('Couverture + effets positions_3_4_5'),'positions_2_3_4_5':title('Couverture + effets positions_2_3_4_5')}
noise={'dernier':998}
for t in ['aucun','positions_3_4_5','positions_2_3_4_5']:
 noise[t]=title('Contexte couverture × séparateurs — '+t)
 expect(noise[t],'source',78,1)
 grow=src(noise[t],'destination')[0];expect(grow,'mask',mask[t]);assert n[grow]['widgets_values']==[12,True]
expect(noise['dernier'],'source',78,1);expect(src(noise['dernier'],'destination')[0],'mask',mask['dernier'])
compm=[None,980,983,986,989,992]; all_samplers=set()
orig_prompt_ids=[63,64,66]+[91+(i-3)*9 for i in range(3,101)]
for i in orig_prompt_ids:
 assert n[i]['widgets_values']==b[i]['widgets_values'] and n[i].get('widgets_values_named')==b[i].get('widgets_values_named')
assert n[974]['widgets_values']==['klein_pixel_32.safetensors',1]
for profile in profiles:
 i=profile['index'];g=profile['outside_gate'];out={1:9,2:76}.get(i,99+(i-3)*9);layout={1:49,2:68}.get(i,93+(i-3)*9);sam={1:7,2:74}.get(i,96+(i-3)*9)
 assert profile['declared_maximum']>=3 or g=='aucun'
 st=title(f'Retouche {i:03d} — consigne zone 01');assert profile['motion'] in n[st]['widgets_values_named']['string_b']
 A=ancestors(out);used={k for k in A if n[k]['type']=='KSampler'};assert len(used)==6,(i,len(used));all_samplers.update(used)
 assert {54,78,974,2,3,63,layout,sam}.issubset(A)
 lt=src(sam,'latent_image')[0];assert n[lt]['type']=='SetLatentNoiseMask';expect(lt,'samples',83);expect(lt,'mask',noise[g]);assert n[sam]['widgets_values']==b[sam]['widgets_values']
 prev=src(out,'images')[0]
 for stage in range(6,1,-1):
  co=prev;expect(co,'mask',compm[stage-1]);vd=src(co,'source')[0];ks=src(vd,'samples')[0];assert n[ks]['type']=='KSampler';expect(ks,'model',974)
  assert n[ks]['widgets_values'][2:]==[50,1.5,'euler','simple',1]
  ref=src(ks,'positive')[0];expect(ks,'negative',ref,1)
  latent=src(ks,'latent_image')[0];assert n[latent]['type']=='SetLatentNoiseMask';expect(latent,'mask',998+2*(stage-1))
  vae=src(latent,'samples')[0];prev=src(co,'destination')[0];expect(vae,'pixels',prev);expect(ref,'images.image0',prev)
  enc=src(ref,'positive')[0];txt=src(enc,'text')[0];expect(txt,'string_a',layout)
 if i>=3:assert prev==98+(i-3)*9
 else:assert n[prev]['title'].startswith(f'{i:03d} — couverture et effets autorisés uniquement')
 expect(prev,'destination',54);expect(prev,'source',{1:8,2:75}.get(i,97+(i-3)*9));expect(prev,'mask',mask[g])
 assert n[out]['widgets_values']==b[out]['widgets_values'] and n[out]['mode']==0
assert len(all_samplers)==600
# Independently validate physical position gating and original alpha protection.
sep=subprocess.check_output(['convert','/tmp/arena-coding-uploads/masque_zones_modifiables_livres-3.png','-alpha','extract','-depth','8','gray:-']);boxes=[0,198,397,595,793];files={'dernier':'07_effets_final.png','positions_3_4_5':'08_effets_positions_3_4_5.png','positions_2_3_4_5':'09_effets_positions_2_3_4_5.png'};gatepos={'dernier':{5},'positions_3_4_5':{3,4,5},'positions_2_3_4_5':{2,3,4,5}}
for g,f in files.items():
 raw=subprocess.check_output(['convert',str(R/'masques'/f),'-depth','8','gray:-']);assert len(raw)==960*160 and set(raw)=={0,255};assert not any(a and x for a,x in zip(sep,raw))
 for book,start in enumerate(boxes,1):
  has=any(raw[y*960+x] for y in range(160) for x in range(start,start+160));assert has==(book in gatepos[g]),(f,book)
print('OK: 100 active outputs; exactly 6 distinct reachable samplers each, 600 unique in all.')
print('OK: per-enchantment 1st pass exact mask and noise match the declared gate; subsequent five passes use their six expected zones.')
print('OK: all effect masks select only allowed candidate positions, never the original local opaque separator bands; earlier user prompts unchanged.')
print('No actual Comfy Cloud execution, cost, duration, control reliability or visual quality was tested.')
