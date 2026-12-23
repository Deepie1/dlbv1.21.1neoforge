#!/usr/bin/env python3
"""Build two 30-enchantment RD Flow workflows from the user-uploaded workflow.
Offline build only: no model inference or ComfyUI execution.
"""
from pathlib import Path
import json,copy,re,subprocess,uuid,collections,random,hashlib
from PIL import Image
import numpy as np
root=Path('deliverables/rdflow_lots_harmonises_full');root.mkdir(parents=True,exist_ok=True)
git=lambda p:subprocess.check_output(['git','show','3cd31540eb719a0adf561030d397f93d68566302:'+p])
source_bytes=git('workflow_unique_enchantements_11_20999.json')
source=json.loads(source_bytes)
by_type={}
for n in source['nodes']:by_type.setdefault(n['type'],n)
T={1:by_type['Note'],2:by_type['LoadImage'],3:by_type['LoadImage'],4:by_type['LoadImage'],5:by_type['JoinImageWithAlpha'],6:by_type['RDFlow64Loader'],7:by_type['RDFlow64Generate'],8:by_type['GLSLShader'],9:by_type['SaveImage']}
registry=git('src/main/java/deepluckyblock/enchantments/ModEnchantments.java').decode()
pat=r'CustomEnchantment\.create\(\s*"([^\"]+)"\s*,\s*Rarity\.([A-Z_]+)\s*,\s*CustomEnchantment\.Cat\.([A-Z_]+)\s*,\s*[^,]+,\s*(\d+)'
raw=re.findall(pat,registry); ids=[a[0] for a in raw]
assert len(ids)==len(set(ids)) and len(ids)>=60
reg={k:{'registry_index':i+1,'rarity':r,'category':c,'maximum_declare':int(mx)} for i,(k,r,c,mx) in enumerate(raw)}
fs=git('src/main/java/deepluckyblock/enchantments/CustomEnchantment.java').decode().split('UPGRADE_FAMILIES = List.of(',1)[1].split('    );',1)[0]
families=[re.findall('"([^\"]+)"',x) for x in re.findall(r'Set.of\((.*?)\)',fs,re.S)]
sharp=next(f for f in families if 'supreme_sharpness' in f);sharp.insert(2,'sharpened_sharpness')
blood=next(f for f in families if 'blood_drinkers_edge' in f);blood.extend(['blood_pact','blood_transfusion','blood_edge'])
families.append(['wither_edge','wither_blade'])
member={x:tuple(f) for f in families for x in f if x in ids}
seen=set();groups=[]
for name in ids:
 if name in seen:continue
 g=[x for x in member.get(name,(name,)) if x in reg and x not in seen]
 groups.append(g);seen.update(g)
selected=[]; batches=[]
for part in range(5):
 batch=[]
 while len(batch)<30:
  k=next(i for i,g in enumerate(groups) if len(g)<=30-len(batch))
  batch.extend(groups.pop(k))
 batches.append(batch);selected.extend(batch)
assert len(selected)==len(set(selected))==150
concepts=json.loads(Path("scratch/rdflow_lots_harmonises/concepts.json").read_text())
assert set(sum(batches[:4],[]))==set(concepts)
lang=json.loads(git("src/main/resources/assets/deep_lucky_block/lang/en_us.json"))
old=json.loads(git('scratch/dix_livres_07_16/niveaux_source.json'))
old={e['enchantment']:e for e in old}
manifest_old=json.loads(git('scratch/dix_livres_07_16/manifest.json'))
manifest_old={e['index']:e for e in manifest_old}
sharp=set(sharp)
custom_themes={
'sharp_edge':'one straight centered complete iron sword with a narrow edge',
'reinforced_sharpness':'one straight centered complete reinforced steel sword with an elegant edge',
'sharpened_sharpness':'one straight centered complete sharpened sword with a polished edge',
'promising_blade':'massive layered stone armor threatened by a small cutting impact at one vulnerable seam',
'minor_crit_rate':'one compact concentrated critical impact star at a precise dark center',
'minor_dive_strike':'one descending steel energy plane driving into a low impact point',
'sweeping_enhancement':'one broad connected curved steel sweep with a direction of force',
'reinforced_sweeping':'one broad connected reinforced curved steel sweep with a direction of force',
'sweeping_fire':'one broad curved orange flame sweep with embedded glowing embers',
'army_summon':'a small orderly legion of linked silhouettes emerging from a single origin'}
family_themes={
'supreme_sharpness':'one single complete straight sword standing upright, exactly centered, tip close to top and pommel close to bottom, complete blade, crossguard, grip and pommel',
'blood_drinkers_edge':'one organic crimson flowing energy channel with inward curves, clear highlights and dark recesses',
'titan_slayer':'a huge heavy connected arrangement of armor-like stone plates separated by a single small concentrated impact seam',
'crit_rate':'one compact bright critical impact concentrated on a dark central point with angular facets',
'meteoric_slam':'one downward directed steel and warm energy impact with a readable heavy contact point',
'annihilating_sweep':'one connected broad steel cutting sweep following one coherent curved direction',
'fiery_sweep':'one connected curved orange-gold flame sweep with a few coherent ember clusters',
'summon_army':'one ordered connected sequence of small protective legion-like facets from a single origin',
'wither_blade':'one dry dark withered seam with cracked charcoal and muted violet edges'}
def family_key(name):
 if name in ('tree_felling','lumberjack'):return 'tree_felling'
 if name in ('vein_miner','extracting'):return 'vein_miner'
 if name in ('echolocation','omniscient_perception'):return 'echolocation'
 if name in ('basic_leap_power','leap_power'):return 'basic_leap_power'
 g=member.get(name,(name,))
 for key in family_themes:
  if key in g:return key
 return name
R={i:r for i,r in enumerate(['COMMON','UNCOMMON','RARE','VERY_RARE','EPIC','MYTHIC','LEGENDARY'])}
# Keep established 50 palettes and their normal maxima; new additions use actual declared maxima (cap 10).
records={}
for i,name in enumerate(selected,1):
 meta=reg[name];orig=old.get(name);ori=orig['index'] if orig else None
 if orig:
  lv=orig['maximum_normal'];colors=[orig['couverture_principale'],orig['detail_1'],orig['detail_2']];band=orig['bandeau']
  if ori in manifest_old:colors=manifest_old[ori]['palette_couverture'];band=manifest_old[ori]['bandeau']
  if name=='miasma_shroud':colors=['#4D6945','#263B2C','#D6C74A'];band='#90AB79'
  mat=re.search(r'Material direction: (.*?)\.',orig['niveaux'][0]['description'])
  theme=(mat.group(1) if mat else name.replace('_',' ')).replace('wo woody','woody')
 else:
  lv=min(meta['maximum_declare'],10);colors=['#6A7078','#252A31','#C4D0D9'];band='#423932';theme=custom_themes.get(name,name.replace('_',' '))
 if name in sharp:
  pal={
   'sharp_edge':('#776D5D','#948D80'),'reinforced_sharpness':('#696C70','#A7AEB2'),
   'sharpened_sharpness':('#647588','#B0C2D2'),'advanced_sharpness':('#607D91','#ABB7C0'),
   'ultra_sharpness':('#635C8A','#ABB1DF'),'extreme_sharpness':('#525D68','#E4D0BE'),
   'supreme_sharpness':('#C69B36','#F5C84E')}
  base,tint=pal[name];colors=[base,'#30343B',tint];band='#795918' if name=='supreme_sharpness' else '#30343B'
 else:tint=colors[2]
 if name in concepts:
  theme=concepts[name][0];colors=concepts[name][2];band=colors[1];tint=colors[2]
 records[name]={'index':i,'enchantment':name,'levels':lv,'family':family_key(name),'theme':theme,'palette':colors,'band':band,'motif_tint':tint,'old_index':ori,**meta}
# 20% of all 60 receive a light progressive aura at III, selected reproducibly among
# enchantments with enough levels; retain existing historical aura rules as well.
rng=random.Random(1002);eligible=[n for n in selected if records[n]['levels']>=5]
progressive=set(rng.sample(eligible,min(12,len(eligible))))
lastonly=[n for n in selected if n in old and old[n]['effets']=='dernier' and records[n]['levels']>=3]
advanced=set(rng.sample(lastonly,round(len(lastonly)*.2)))
for name in selected:
 r=records[name];r['aura_levels']=[]
 for lv in range(1,r['levels']+1):
  existing=False
  if name in old:
   o=old[name]
   if o['effets']=='dernier':existing=lv==r['levels']
   elif o['effets']=='positions_3_4_5':existing=o['niveaux'][lv-1]['source_visuelle_ancienne']>=3
  if name in progressive and lv>=3:existing=True
  if name in advanced and lv>=r['levels']-1:existing=True
  if existing:r['aura_levels'].append(lv)
 r['progressive_selected']=name in progressive;r['advanced_last_only']=name in advanced

# Retain the original level counts, family order and aura schedules exactly.
legacy=[]
for lot in (1,2):legacy+=json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{lot:02d}.json').read_text())
legacy+=json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text())
legacy+=json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/ordre_lot_04.json').read_text())
assert [e['enchantment'] for e in legacy]==sum(batches[:4],[])
plan=json.loads(Path('scratch/rdflow_boucles_precieuses/plan_global_449.json').read_text())
buckles={e['enchantment']:e for e in plan['records']}
assert len(buckles)==449
sizes={
 'feigenbaum_cascade':80,'sandpile_critical':75,'titan_grasp':82,'miasma_shroud':75,'plague_nova':78,'eclipse_veil':74,'null_rift':78,'horizon_gate':78,'chain_collapse':74,'sandstorm_dune':80,'tempest':82,'thorn_maw':82,'verdant_sap_bloom':78,'wildwood_awakening':80,
 'promising_blade':70,'giant_slayer':78,'titan_slayer':86,'swift_strike':72,'extension':78,'cursed_blade':78,'battle_hardened':72,'new_edge':74,'combo_slash':78,
 'bloodthirst':67,'bloodthirsty':71,'blood_drinkers_edge':82,'blood_pact':74,'blood_transfusion':76,'blood_edge':80,'wither_edge':72,'wither_blade':84,'minor_crit_rate':66,'crit_rate':82,'minor_dive_strike':65,'dive_strike':74,'meteoric_slam':84,'sweeping_enhancement':68,'reinforced_sweeping':77,'annihilating_sweep':86,'sweeping_fire':72,'fiery_sweep':84,'sweeping_burn_slash':80,'unbreakable':76,'soul_bound':76,'beheading':78,'decapitation':76,'guillotine':80,'army_summon':70,'summon_army':84,'shadow_hunt':78,'plunder_wealth':72,'weakness_wound':76,'weakness_trauma':78,
 'brutal':76,'mighty_strike':80,'sighing_strike':80,'flint_strike':72,'poison_scar':76,'predators_scent':78,'sense':76,'desperate_kill':74,'food_power_strike':70,'devour':76,'experience_harvest':70,'blaze_sanctuary':86,'straight_punch_gauntlet':76,'lone_wolf':86,'mass_slaughter':80,'sluggish_weakness':76,'heavy_slow_hit':74,'duelists_mastery':80,'blazing_trauma':76,'blazing_soul_sweep':82,'sweeping_strike':76,'sweeping_slash':74,'agony_breaker':80,'focused_ambush':76,'cavalier':80,'leader':76,'peerless':84,'poison_fang':74,'tree_felling':72,'lumberjack':84}
for n in sharp:sizes[n]=86
sizes.update(json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/pourcentages_logos.json').read_text()))
assert set(sizes)==set(sum(batches[:4],[])) and all(40<=n<=90 for n in sizes.values())
# Intentionally sparse decorations on images that already have a strong central icon.
no_minors={'eclipse_veil','null_rift','horizon_gate','chain_collapse','tempest','sharp_edge','reinforced_sharpness','sharpened_sharpness','advanced_sharpness','ultra_sharpness','extreme_sharpness','supreme_sharpness','unbreakable','soul_bound','sense','blaze_sanctuary','lone_wolf','decapitation','burrowing','core_harvesting','molten','snow_remover','sniper','fan_volley','chaos','chaos_entropy','chaos_nexus'}
# Explicitly separate the stronger family variants instead of copying palettes.
palette_overrides={
 'sharp_edge':['#6C5548','#393029','#CCD1D5'],'reinforced_sharpness':['#465462','#26323C','#A6C7D1'],
 'sharpened_sharpness':['#385D65','#22383D','#7BE4D7'],'advanced_sharpness':['#334E7C','#202F49','#8CBDF2'],
 'ultra_sharpness':['#533B77','#302343','#CCA5F3'],'extreme_sharpness':['#683943','#39232B','#F19E99'],
 'supreme_sharpness':['#C69B36','#795918','#F5C84E'],
 'bloodthirst':['#4F2533','#302830','#D86C67'],'bloodthirsty':['#7D2C3A','#3E1F2B','#F47978'],
 'blood_drinkers_edge':['#502A52','#321E34','#E796B7'],'blood_pact':['#542E39','#332129','#D69A67'],
 'blood_transfusion':['#A54250','#673043','#EFB1AE'],'blood_edge':['#3E5C43','#273A2A','#94D97D'],
 'wither_edge':['#5A5A4E','#302F2B','#B4C39E'],'wither_blade':['#463758','#292231','#C5A7D8'],
 'promising_blade':['#69717A','#343B43','#C9D5DB'],'giant_slayer':['#78604D','#433329','#E3BA78'],'titan_slayer':['#52446B','#2D253A','#E1A45D'],
 'minor_crit_rate':['#58646F','#303A44','#B6D0DD'],'crit_rate':['#684F40','#392B2A','#FFB85D'],
 'minor_dive_strike':['#526A72','#2B3B40','#A7CDD1'],'dive_strike':['#416779','#253B49','#80C8DF'],'meteoric_slam':['#724939','#3B2926','#F6AA5C'],
 'sweeping_enhancement':['#56636F','#303740','#B6CAD4'],'reinforced_sweeping':['#436B72','#253E44','#7ED4D1'],'annihilating_sweep':['#5A4973','#30263F','#D3A6ED'],
 'sweeping_fire':['#775942','#3E3028','#F3B06C'],'fiery_sweep':['#8F3327','#2D2425','#F6A83D'],
 'tree_felling':['#486A4A','#293A2B','#A0D486'],'lumberjack':['#765039','#402D26','#E1BD82'],
 'vein_miner':['#3D6060','#253B3B','#86D8D1'],'extracting':['#6F5B3D','#403425','#E3C078'],
 'army_summon':['#566660','#2C3B36','#B5CDC0'],'summon_army':['#514976','#2F2944','#D0BEF1'],
}
import colorsys,hashlib

def ribbon_for(base,accent,name):
 # Lighten a cloth hue related to the cover and accent; deterministic per book.
 b=[int(base[i:i+2],16)/255 for i in (1,3,5)];c=[int(accent[i:i+2],16)/255 for i in (1,3,5)]
 h,s,v=colorsys.rgb_to_hsv(*b);ha,_,_=colorsys.rgb_to_hsv(*c)
 h=(h+(((ha-h+0.5)%1)-0.5)*0.24+(int(hashlib.sha256(name.encode()).hexdigest()[:2],16)/255-.5)*.035)%1
 s=max(.20,min(.55,s*.78+.08));v=max(.68,min(.89,v*.40+.48))
 rgb=colorsys.hsv_to_rgb(h,s,v)
 # Select a harmonious lighter or darker cloth that remains distinguishable
 # from the cover rather than choosing a fallback closer to the base.
 candidates=[rgb,colorsys.hsv_to_rgb(h,s*.65,.94),colorsys.hsv_to_rgb(h,s*.75,.20)]
 distances=[sum((v[i]-b[i])**2 for i in range(3))**.5 for v in candidates]
 if distances[0]<.38:
  rgb=max(zip(distances,candidates),key=lambda x:x[0])[1]
 return '#'+''.join(f'{round(z*255):02X}' for z in rgb)
for old_item in legacy:
 name=old_item['enchantment'];r=records[name];r['levels']=old_item['levels'];r['family']=old_item['family']
 r['palette']=list(palette_overrides.get(name,concepts[name][2]));r['motif_tint']=r['palette'][2]
 r['band']=ribbon_for(r['palette'][0],r['palette'][2],name)
 if name=='supreme_sharpness':r['band']='#8A5E1E'
 r['logo_percent']=sizes[name];r['logo_size']=max(26,min(57,(sizes[name]*64+50)//100))
 r['aura_levels']=old_item['aura_levels'];r['progressive_selected']=old_item.get('progressive_selected',False);r['advanced_last_only']=old_item.get('advanced_last_only',False)
 r['show_minors']=name not in no_minors
 r['buckle_int']=int(buckles[name]['rgb'][1:],16) if buckles[name]['rgb'] else 16777216
 r['effect_description']=lang.get('enchantment.deep_lucky_block.'+name+'.desc') or lang.get('skill.deep_lucky_block.'+name+'.2') or 'Declared effect: '+old_item['theme']

def pal(e):return e['palette'],e['band']
def boxes(e,lv):
 # One adjustable size per enchantment, fixed across its levels.
 t=lv/e['levels'];w=e['logo_size']
 offsets=[-1.5,-0.5,0.0,0.5,1.5]
 x=(64.0-w)*0.5+(0.0 if e['family']=='supreme_sharpness' else offsets[e['index']%len(offsets)])
 y=max(0,(64-w)*0.5+(-8 if e['enchantment'] in ('sense','burrowing') else -4));central=(x,y,w)
 z=round(9+3*t)
 layouts=[[(5,40),(26,49),(51,25)],[(50,15),(30,50),(6,35)],
          [(6,39),(12,48),(38,48)],[(51,25),(34,49),(8,41)],[(7,42),(38,48),(50,15)]]
 choices=layouts[e['index']%len(layouts)]
 count=2+(t>=0.60)
 sat=[(x,y,z) for x,y in choices[:count]]
 # Let a small motif travel toward the center as levels evolve, without corner studs.
 shift=2*((lv-1)%3)
 x0,y0,_=sat[0];sat[0]=(x0+(shift if x0<32 else -shift),y0,z)
 return [central]+(sat if e['show_minors'] else [])

def active(e,lv):return lv in e['aura_levels']
def aura_radius(e,lv):
 if not active(e,lv):return 0
 return max(1,min(8,round(8*(e['aura_levels'].index(lv)+1)/len(e['aura_levels']))))

SWORD_CAPTION=('One single complete upright sword pixel art icon on a fully transparent background, made for the cover of an enchanted book. '
'The sword is exactly centered vertically and horizontally: its tip nearly touches the top and its pommel nearly touches the bottom of the square. '
'The straight long blade, crossguard, grip and pommel are all visible and connected as a single unmistakable silhouette. '
'Use a neutral silver and grey palette only, with deliberate dark outlines, a strong central blade facet and crisp stepped edges. '
'It must be detailed and elegant but legible at a small size, with thick purposeful pixel clusters and a few intentional highlights. '
'Leave only a narrow transparent margin and avoid a drop shadow, background, book, letters, symbols, frame, glow, extra weapons or floating pieces. '
'Draw on a native 64 by 64 pixel grid with no anti-aliasing, blur or gradients. The result is a single centered complete sword.')
NEUTRAL=['#CDD4DB','#59616D','#F2F5F8']
aura_themes={
'supreme_sharpness':'regal golden radiance with stepped rays and brilliant glints',
'blood_drinkers_edge':'deep crimson luminous flowing wisps with occasional attached droplet shapes',
'miasma_shroud':'sickly green and violet drifting vapour, luminous organic wisps and sparse spores',
'plague_nova':'sickly olive outward spore waves with luminous broken rims',
'eclipse_veil':'dark violet eclipse radiance with a broken pale crescent rim',
'null_rift':'black and violet energy wisps bent inward with angular bright fractures',
'horizon_gate':'violet-blue dimensional flowing arcs with pale offset rays',
'sandstorm_dune':'ochre sand-wind ribbons streaming horizontally with broad sparse grains',
'tempest':'teal cyclone-like rising energy streams and irregular airy broken arcs',
'verdant_sap_bloom':'warm golden-green living energy radiance with a few leaf-like glints',
'wildwood_awakening':'pale green organic wisps and sparse upward spores',
'advanced_sharpness':'cool cyan radiant light with fine forked edge glints',
'ultra_sharpness':'violet-steel light with forked stepped rays',
'extreme_sharpness':'pale steel and crimson-edged cutting radiance',
'promising_blade':'warm low shockwave radiating from a concentrated impact',
'giant_slayer':'amber and silver force rays from a monumental impact',
'titan_slayer':'ochre impact aura with stepped shock bands and sparse angular fragments',
'fiery_sweep':'orange-gold sweeping tongues of flame and sparse glowing embers',
'sweeping_fire':'orange-gold sweeping tongues of flame and sparse glowing embers',
'withering':'charcoal violet withering wisps with pale crumbling edges'}
def aura_theme(e):
 n=e['enchantment'];f=e['family']
 if n in aura_themes:return aura_themes[n]
 if f in aura_themes:return aura_themes[f]
 return 'asymmetric luminous energy wisps and short stepped rays reflecting '+e['theme']


# Distinct art directions, as a style expression and a sprite sampling motion.
# 'phase' changes with the enchantment and level to avoid identical silhouettes.
AURA_PROFILES={
 'royal': ('smoothstep(-0.25,0.65,cos(a*7.0+phase))', (0,1), 'a majestic asymmetrical crown of long golden rays, with a few uneven stepped tips rising high'),
 'prism': ('smoothstep(-0.35,0.60,sin(a*5.0+r*0.16-phase))', (1,0), 'a prismatic forked aura of differently angled violet steel light blades, not a round halo'),
 'edge': ('smoothstep(-0.25,0.70,sin((x+y)*0.24+phase))', (1,-1), 'directional diagonal cutting-light facets, a long strong slant with shorter divergent reflections'),
 'smoke': ('smoothstep(-0.40,0.55,sin(x*0.27+y*0.17+phase))*(1.0-smoothstep(2.0,32.0,y)*0.60)', (1,1), 'unequal languid smoke tendrils that drift upward and to one side, with a few slow swollen lobes'),
 'spores': ('smoothstep(-0.20,0.75,cos(a*5.0+r*0.23+phase))', (1,0), 'an uneven outward spore front, bold fragments flaring at different angles, never a smooth ring'),
 'crescent': ('smoothstep(-0.30,0.40,cos(a-2.10))*smoothstep(-0.70,0.45,sin(a*2.0+phase))', (-1,0), 'a broken crescent hugging one side, with trailing veil strips fading on the other side'),
 'rift': ('smoothstep(-0.30,0.65,cos(a*3.0-r*0.20+phase))', (-1,-1), 'torn angular shards curving inward toward a dark central fissure, jagged broken rays'),
 'horizon': ('smoothstep(-0.25,0.65,cos(y*0.33+phase+x*0.04))', (-1,0), 'two or three elongated horizontal light bands, offset from each other like a displaced horizon'),
 'sand': ('smoothstep(-0.25,0.55,sin(y*0.37+x*0.11+phase))*(0.55+0.45*smoothstep(-25.0,25.0,x))', (-1,0), 'ochre windborne dust bands streaming to the right with a few connected broad sand clusters'),
 'vortex': ('smoothstep(-0.35,0.55,sin(a*3.0+r*0.20-phase))*(1.0-smoothstep(0.0,32.0,y)*0.45)', (0,1), 'a compact upward turning cyclone with a hollow eye and uneven spiraling stepped wind ribbons'),
 'holy': ('smoothstep(-0.25,0.65,cos(a*6.0+phase))* (1.0-smoothstep(2.0,32.0,y)*0.35)', (0,1), 'a warm golden vertical radiance with branching upward rays and tiny leaf-like luminous tips'),
 'flora': ('smoothstep(-0.30,0.60,sin(x*0.31+sin(y*0.17+phase)*1.4))* (1.0-smoothstep(2.0,32.0,y)*0.45)', (1,1), 'rising green leaf-like wisps and dangling root-shaped threads, not a regular ring'),
 'blood_down': ('smoothstep(-0.25,0.65,sin(x*0.40+phase+y*0.08))*(0.50+0.50*smoothstep(-20.0,20.0,y))', (0,-1), 'heavy crimson trails with slow descending droplets and dark viscous gaps'),
 'blood_in': ('smoothstep(-0.20,0.65,cos(a*3.0+r*0.13-phase))', (1,-1), 'dark crimson currents curling inward, with hooked channels and uneven glints'),
 'blood_out': ('smoothstep(-0.30,0.60,cos(y*0.30+phase-x*0.12))', (-1,0), 'a directional red energy transfer in several flowing bands, avoiding radial symmetry'),
 'wither': ('smoothstep(-0.20,0.70,sin(x*0.28-y*0.22+phase)*cos(y*0.17+phase))', (1,1), 'dry charcoal-violet withering wisps with interrupted brittle fractures and gaps'),
 'impact': ('smoothstep(-0.25,0.65,cos(a*5.0+r*0.08+phase))', (0,-1), 'a low asymmetric impact aura with sparse chunky rays and a wider base'),
 'sweep': ('smoothstep(-0.30,0.60,sin(y*0.28+x*0.14+r*0.07-phase))', (-1,0), 'one broad directional sweeping arc with a thinner return trail, no repeated circle'),
 'fire': ('smoothstep(-0.35,0.55,sin(x*0.32+sin(y*0.18-phase)*1.7+phase))*(1.0-smoothstep(1.0,32.0,y)*0.30)', (0,1), 'irregular upward flame tongues of different heights, with sparse attached ember facets'),
 'shadow': ('smoothstep(-0.25,0.65,cos(x*0.21-y*0.25+phase))*(0.60+0.40*smoothstep(-24.0,24.0,x))', (1,1), 'an asymmetrical dark veil with one strong hiding edge and quiet drifting shadow wisps')
}
AURA_STYLE={
'miasma_shroud':'smoke','plague_nova':'spores','eclipse_veil':'crescent','null_rift':'rift','horizon_gate':'horizon','sandstorm_dune':'sand','tempest':'vortex','verdant_sap_bloom':'holy','wildwood_awakening':'flora','sharpened_sharpness':'edge','ultra_sharpness':'prism','supreme_sharpness':'royal','titan_slayer':'impact',
'bloodthirst':'blood_in','bloodthirsty':'blood_out','blood_drinkers_edge':'blood_down','blood_pact':'blood_in','blood_transfusion':'blood_out','blood_edge':'edge','wither_edge':'wither','minor_crit_rate':'impact','meteoric_slam':'impact','annihilating_sweep':'sweep','fiery_sweep':'fire','sweeping_burn_slash':'fire','beheading':'edge','shadow_hunt':'shadow'}
def aura_style(e):
 n=e['enchantment']
 if n in concepts:return concepts[n][3]
 assert n in AURA_STYLE or not e['aura_levels'], f'missing aura style: {n}'
 return AURA_STYLE.get(n,'shadow')

def text(e,kind):
 if e['enchantment'] in concepts and kind in ('motif','minor'):
  c=concepts[e['enchantment']]
  subject=c[0] if kind=='motif' else c[1]
  return ('A native 64 by 64 pixel art icon with crisp square pixels and hard stepped outlines. '+subject.rstrip('.')+'. The complete subject is centered and fills most of the frame, with its main form broad and clearly separated from its edges. '
   'Its silhouette has a thick continuous outline and a few unmistakable features. The major surfaces are distinct and easy to read. '
   'The whole subject is visible with a clear margin on every side and nothing cut off. The background is transparent. '
   'Dark colored edges define the outer shape. Broad clusters of adjacent colors describe solid planes and hard stepped contours. '
   'The lighting comes from the upper left, with deeper shadow on the lower right. Small intentional highlights brighten the most prominent surfaces. '
   'Several related tones clearly show the material while keeping the dominant silhouette clear.')
 if kind=='motif' and e['enchantment'] in sharp:return SWORD_CAPTION
 if kind=='aura':
  style=aura_style(e); direction=AURA_PROFILES[style][2]
  return ('Single full pixel-art magical energy effect on a transparent 64 by 64 canvas; no book and no central object. '
   'The center is open for an isometric closed book and the energy gathers around that empty central silhouette. '
   'The distinctive visual direction is '+aura_theme(e)+': '+direction+'. '
   'Give the effect an unmistakable direction and an irregular asymmetric silhouette, not a generic round halo. '
   'Use connected clusters of crisp square pixels, interrupted outer branches, restrained dark gaps and a few smaller facets where they describe the motion. '
   'Layer contrasting colours from the chosen palette so inner energy feels brighter and outer wisps visibly thin out. '
   'Keep meaningful large transparent spaces, including the whole center; no opaque background, no blur, no smooth gradients and no random confetti. '
   'The effect is energy surrounding something outside the frame, never an isolated token, weapon, icon, character, letters or an extra book.')

 theme=family_themes.get(e['family'],e['theme'])
 return ('One single detailed connected pixel art game sprite, isolated on transparent background. Depict '+theme+'. '
  'Make the subject unmistakable at small size with a legible silhouette, clear direction, coherent overlapping parts, dark recessed areas and deliberate internal facets. '
  'Use the supplied restricted palette, with purposeful pixel clusters and a few tiny highlights only where they describe the shape. '
  'Occupy most of a native 64 by 64 square grid, with a modest transparent margin; no anti-aliasing, blur, smooth gradients or random isolated noise. '
  'Do not draw a book, text, logo, border, background, person or unrelated objects. The result is one self-contained pixel art element.')
header='''#version 300 es
precision highp float;
precision highp int;
uniform sampler2D u_image0;uniform sampler2D u_image1;uniform sampler2D u_image2;uniform sampler2D u_image3;uniform sampler2D u_image4;
layout(location=0) out vec4 fragColor0;
layout(location=1) out vec4 fragColor1;
layout(location=2) out vec4 fragColor2;
vec4 top(sampler2D tex,ivec2 p){ivec2 s=textureSize(tex,0);if(p.x<0||p.y<0||p.x>=s.x||p.y>=s.y)return vec4(0.0);return texelFetch(tex,ivec2(p.x,s.y-1-p.y),0);}
vec4 sampleBox(sampler2D tex,vec2 p,vec3 box){vec2 q=(p-box.xy)/box.z;if(q.x<0.0||q.y<0.0||q.x>=1.0||q.y>=1.0)return vec4(0.0);vec4 a=top(tex,ivec2(floor(q*64.0)));a.a=step(0.5,a.a);return a;}
vec3 colorInt(int c){return vec3(float((c>>16)&255),float((c>>8)&255),float(c&255))/255.0;}
'''
# Compute the alpha bounding box in two inexpensive passes, once per sprite.
# Each pass preserves nearest-neighbour pixels and transparency; the subject is
# centred into a 64x64 square with a small margin, without changing aspect ratio.
# A stray opaque pixel can still make the crop larger than the intended subject.
# Bounds ignore isolated opaque specks when connected pixels exist; raw bounds
# remain a fallback for a legitimate one-pixel subject. No model inference here.
row_bounds_shader=header+'''void main(){
 int y=63-int(floor(gl_FragCoord.y));
 int rawLo=64,rawHi=-1,cleanLo=64,cleanHi=-1;
 for(int x=0;x<64;x++){
  ivec2 p=ivec2(x,y);
  if(top(u_image0,p).a>0.5){
   rawLo=min(rawLo,x);rawHi=max(rawHi,x);
   bool connected=false;
   for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
    if((dx!=0||dy!=0)&&top(u_image0,p+ivec2(dx,dy)).a>0.5)connected=true;
   }
   if(connected){cleanLo=min(cleanLo,x);cleanHi=max(cleanHi,x);}
  }
 }
 fragColor0=vec4(rawHi<0?0.0:float(rawLo+1)/65.0,rawHi<0?0.0:float(rawHi+1)/65.0,
                 cleanHi<0?0.0:float(cleanLo+1)/65.0,cleanHi<0?0.0:float(cleanHi+1)/65.0);
 fragColor1=vec4(0.0);fragColor2=vec4(0.0);
}
'''
normalize_shader=header+'''void main(){
 int rlx=64,rhx=-1,rly=64,rhy=-1,clx=64,chx=-1,cly=64,chy=-1;
 for(int y=0;y<64;y++){
  vec4 row=top(u_image1,ivec2(0,y));
  if(row.g>0.0){rlx=min(rlx,int(floor(row.r*65.0+0.5))-1);rhx=max(rhx,int(floor(row.g*65.0+0.5))-1);rly=min(rly,y);rhy=max(rhy,y);}
  if(row.a>0.0){clx=min(clx,int(floor(row.b*65.0+0.5))-1);chx=max(chx,int(floor(row.a*65.0+0.5))-1);cly=min(cly,y);chy=max(chy,y);}
 }
 bool useClean=chx>=clx&&chy>=cly;
 int lx=useClean?clx:rlx;int hx=useClean?chx:rhx;int ly=useClean?cly:rly;int hy=useClean?chy:rhy;
 if(hx<lx||hy<ly){fragColor0=vec4(0.0);}
 else{
  float side=min(64.0,max(8.0,float(max(hx-lx+1,hy-ly+1))+2.0));
  vec2 center=vec2(float(lx+hx+1),float(ly+hy+1))*0.5;
  vec2 xy=vec2(floor(gl_FragCoord.x),63.0-floor(gl_FragCoord.y));
  ivec2 source=ivec2(floor(center-vec2(side*0.5)+(xy+vec2(0.5))*side/64.0));
  fragColor0=top(u_image0,source);
 }
 fragColor1=vec4(0.0);fragColor2=vec4(0.0);
}
'''

nodes={};links=[];groups=[]
def node(t,title,pos):
 n=copy.deepcopy(T[t]);i=len(nodes)+1;n.update(id=i,title=title,pos=list(pos),order=i-1,mode=0)
 for v in n.get('inputs',[]):v['link']=None
 for v in n.get('outputs',[]):v['links']=[]
 nodes[i]=n;return i
def connect(a,ss,b,ds):
 x=nodes[a]['outputs'][ss];y=nodes[b]['inputs'][ds];assert y.get('link') is None and x['type']==y['type'];i=len(links)+1;x['links'].append(i);y['link']=i;links.append([i,a,ss,b,ds,x['type']])
def save(src,slot,title,prefix,pos):
 i=node(9,title,pos);nodes[i]['widgets_values']=[prefix];nodes[i]['widgets_values_named']={'filename_prefix':prefix};connect(src,slot,i,0);return i
def load(t,title,name,pos):
 i=node(t,title,pos);nodes[i]['widgets_values']=[name,'image'];nodes[i]['widgets_values_named']={'image':name,'upload':'image'};return i
def integer(title,val,pos):
 i=len(nodes)+1;nodes[i]={'id':i,'type':'PrimitiveInt','title':title,'pos':list(pos),'size':[290,90],'flags':{},'order':i-1,'mode':0,'properties':{'Node name for S&R':'PrimitiveInt'},'inputs':[{'name':'value','type':'INT','widget':{'name':'value'},'link':None}],'outputs':[{'name':'INT','type':'INT','links':[]}],'widgets_values':[val,'fixed']};return i
def glsl(title,fragment,pos,images,ints):
 i=node(8,title,pos);n=nodes[i];n['size']=[480,300];n['widgets_values']=[fragment,'from_input'];n['widgets_values_named']={'fragment_shader':fragment,'size_mode':'from_input'}
 n['inputs']=[{'name':'images','type':'COMFY_AUTOGROW_V3','link':None}]+[{'name':f'images.image{j}','label':f'image{j}','type':'IMAGE','link':None,**({'shape':7} if j else {})} for j in range(5)]
 n['inputs'] += [{'name':'floats','type':'COMFY_AUTOGROW_V3','link':None},{'name':'floats.u_float0','type':'FLOAT','shape':7,'link':None},{'name':'ints','type':'COMFY_AUTOGROW_V3','link':None}]+[{'name':f'ints.u_int{j}','type':'INT','shape':7,'link':None} for j in range(len(ints)+1)]+[{'name':'bools','type':'COMFY_AUTOGROW_V3','link':None},{'name':'bools.u_bool0','type':'BOOLEAN','shape':7,'link':None},{'name':'curves','type':'COMFY_AUTOGROW_V3','link':None},{'name':'curves.u_curve0','type':'CURVE','shape':7,'link':None}]
 ports={v['name']:j for j,v in enumerate(n['inputs'])}
 for j,(src,slot) in enumerate(images):connect(src,slot,i,ports[f'images.image{j}'])
 for j,src in enumerate(ints):connect(src,0,i,ports[f'ints.u_int{j}'])
 return i
def bookshader(e,lv):
 # One nearest sample of each normalized sprite per destination pixel. The
 # 2-D axes still use the original *approximate* affine calibration.
 t=lv/e['levels'];family=e['enchantment'] in member and len(member[e['enchantment']])>1
 size_slot=5 if family else 4;vertical_slot=size_slot+1
 draws='\n'.join(' {vec4 v=sampleBox(u_image2,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%box for box in boxes(e,lv)[1:])
 offset=0.0 if e['family']=='supreme_sharpness' else [-1.5,-0.5,0.0,0.5,1.5][e['index']%5]
 tint=(" if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.75)*%.5f,0.0,1.0);}\n"%(.65+.35*t)) if family else ''
 if e['family']=='vein_miner':
  tint=(" if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.75)*%.5f,0.0,1.0);}\n"%(.65+.35*t))
 declarations='\n'.join(f'uniform int u_int{i};' for i in range(vertical_slot+1))
 placed='''vec4 placed(vec2 p){
 vec4 o=vec4(0.0);
 '''+draws+'''
 float logoSize=clamp(floor(clamp(float(u_int%d),40.0,90.0)*0.64+0.5),26.0,57.0);
 float logoX=(64.0-logoSize)*0.5+%.2f;
 float logoY=clamp((64.0-logoSize)*0.5+clamp(float(u_int%d),-12.0,12.0),0.0,64.0-logoSize);
 {vec4 v=sampleBox(u_image1,p,vec3(logoX,logoY,logoSize));if(v.a>0.5)o=v;}
 o.rgb=clamp(o.rgb*%.5f,0.0,1.0);
 return o;
}
'''%(size_slot,offset,vertical_slot,0.72+0.4*t)
 return header+declarations+'\n'+placed+'''vec2 mapflat(vec2 xy){vec2 p=xy-vec2(36.0,4.0);return vec2((20.0*p.x+40.0*p.y)/1440.0,(-20.0*p.x+32.0*p.y)/1440.0)*64.0;}
void main(){
 ivec2 xy=ivec2(int(floor(gl_FragCoord.x)),63-int(floor(gl_FragCoord.y)));
 vec4 orig=top(u_image0,xy);vec4 mask=top(u_image3,xy);vec4 more=top(u_image4,xy);
 vec4 motif=placed(mapflat(vec2(xy)+vec2(0.5)));
'''+tint+''' vec4 shadow=placed(mapflat(vec2(xy)+vec2(-0.5,-0.5)));
 if(orig.a>0.5){
  if(mask.r>0.5){if(u_int0!=16777216)orig.rgb=colorInt(u_int0);orig.rgb=mix(orig.rgb,motif.rgb,motif.a);}
  if(mask.g>0.5&&u_int1!=16777216)orig.rgb=colorInt(u_int1);
  if(mask.b>0.5&&u_int2!=16777216)orig.rgb=colorInt(u_int2)*clamp(2.0*dot(orig.rgb,vec3(0.2126,0.7152,0.0722))-0.4,0.3,1.0);
  if(more.r>0.5&&u_int3!=16777216)orig.rgb=colorInt(u_int3)*max(max(orig.r,orig.g),orig.b);
 }
 float castShadow=(mask.r>0.5&&motif.a<0.5&&shadow.a>0.5)?%.5f:0.0;
 fragColor0=orig;fragColor1=orig;fragColor2=vec4(castShadow,max(mask.g,mask.b),0.0,1.0);
}
'''%(.09+.13*t)

def aurashader(e,lv):
 radius=aura_radius(e,lv); t=lv/e['levels'];sty=aura_style(e);expr,direction,_=AURA_PROFILES[sty]
 stage=e['aura_levels'].index(lv)+1 if active(e,lv) else 0
 phase=e['index']*0.731+stage*0.83
 shift=(stage-1)%3 if stage else 0;sx,sy=direction[0]*shift,direction[1]*shift
 return header+'''uniform int u_int0;
int distanceBook(ivec2 p){
 int best=9;
 for(int y=-8;y<=8;y++)for(int x=-8;x<=8;x++){
  int d=max(abs(x),abs(y));
  if(d<=%d && d<best && top(u_image0,p+ivec2(x,y)).a>0.5)best=d;
 }
 return best;
}
float auraProfile(ivec2 pixel){
 vec2 p=vec2(pixel)-vec2(32.0,27.0);
 float x=p.x;float y=p.y;float r=length(p);float a=atan(y,x+0.001);
 float phase=%.6f;
 return clamp(%s,0.0,1.0);
}
// Find the first actual generated energy pixel along the inward ray. This
// allows an aura drawn nearer the centre to show beyond the book silhouette.
// Empty source stays empty: this does not invent a replacement image.
vec4 sampleEnergy(ivec2 p){
 vec2 target=vec2(p+ivec2(%d,%d));vec2 center=vec2(32.0,27.0);
 for(int k=0;k<=8;k++){
  vec4 v=top(u_image1,ivec2(floor(mix(target,center,float(k)*0.10)+vec2(0.5))));
  if(v.a>0.05)return v;
 }
 return vec4(0.0);
}
void main(){
 ivec2 xy=ivec2(int(floor(gl_FragCoord.x)),63-int(floor(gl_FragCoord.y)));
 vec4 result=top(u_image0,xy);vec4 masks=top(u_image2,xy);vec4 castShadow=top(u_image3,xy);
 float bookAlpha=result.a;
 if(%d>0 && bookAlpha<0.5){
  int dist=distanceBook(xy);
  if(dist>0 && dist<=%d && (masks.b>0.5 || dist==1)){
   vec4 v=sampleEnergy(xy);
   if(v.a>0.05){
    float fade=float(%d+1-dist)/float(%d+1);
    float fadeSteps=ceil(fade*8.0)/8.0;
    float profile=auraProfile(xy);
    if(profile>0.28){
     float opacity=clamp(v.a*(0.46+0.54*profile)*(0.48+0.52*fadeSteps)*%.5f,0.0,1.0);
     vec3 c=u_int0!=16777216?colorInt(u_int0):v.rgb;
     result=vec4(c,opacity);
    }
   }
  }
 }
 if(bookAlpha>0.5){if(castShadow.g<0.5 && masks.r<0.5)result.rgb*=1.0-masks.g*%.5f;result.rgb*=1.0-castShadow.r;}
 fragColor0=result;fragColor1=result;fragColor2=result;
}
'''%(radius,phase,expr,sx,sy,radius,radius,radius,radius,.68+.32*t,.4+.6*t)

def generator(e,kind,loader,y):
 family=e['enchantment'] in member and len(member[e['enchantment']])>1
 cols=[] if kind in ('motif','minor') else e['palette']
 if kind=='aura' and e['enchantment']=='supreme_sharpness':cols=['#F5C84E','#FFF2B2','#B78019']
 ps=', '.join(cols);cap=text(e,kind)
 i=node(7,f"{e['index']:03d} {e['enchantment']} — sprite {kind} — seed 1002",[-30,y])
 nodes[i]['widgets_values']=[cap,1002,'fixed',1,'transparent',16,4.,1,ps]
 nodes[i]['widgets_values_named']={'caption':cap,'seed':1002,'control_after_generate':'fixed','batch_size':1,'background':'transparent','steps':16,'guidance':4.,'scale':1,'palette':ps}
 connect(loader,0,i,0);return i

input_names=[]
for title in ('01 — Livre original','02 — Couverture 2D réelle, parties cachées estimées','03 — Masques couverture, bande, boucle RGB','04 — Masques pages, ombres, aura RGB'):
 source_node=next(n for n in source['nodes'] if n['type']=='LoadImage' and n.get('title')==title)
 input_names.append((title,source_node['widgets_values'][0]))

for batch_i,names in enumerate(batches[:4],1):
 nodes={};links=[];groups=[];y=1200;family_cache={};batch_records=[]
 note=node(1,'À LIRE — 30 enchantements, coût avant lancement',[-1200,-700])
 msg=(f'Lot {batch_i} : 30 enchantements triés par familles. Seed fixe 1002, batch 1. Aura RGBA posée derrière le livre, bords atténués. Seules les textures 64 sont enregistrées. Avant exécution, vérifier le nombre de générations RD Flow et le coût Cloud. Aucun rendu Cloud testé. Les niveaux sont plafonnés à 10 lorsque les anciennes données le prévoyaient.')
 nodes[note]['widgets_values']=[msg];nodes[note]['widgets_values_named']={'text':msg}
 loadids=[load(2,title,filename,[-1200,-300+i*330]) for i,(title,filename) in enumerate(input_names)]
 refnode,flatnode,amask,bmask=loadids
 ref=node(5,'Rétablir transparence du livre',[-700,-200]);connect(refnode,0,ref,0);connect(refnode,1,ref,1)
 loader=node(6,'RD Flow 64 Loader commun',[-700,480])
 for name in names:
  e=records[name];ix=e['index'];maxlevel=e['levels'];start=y;family=e['family'];shared=name in member and len(member[name])>1
  if shared and family in family_cache:g,fixed,minor_g,minor_fixed=family_cache[family]
  else:
   g=generator(e,'motif',loader,y)
   bounds=glsl(f'{ix:03d} — détecter la zone opaque du motif',row_bounds_shader,[480,y-80],[(g,3)],[])
   fixed=glsl(f'{ix:03d} — recentrer le motif sans marge excessive',normalize_shader,[480,y+200],[(g,3),(bounds,0)],[])
   minor_g=generator(e,'minor',loader,y+450)
   minor_bounds=glsl(f'{ix:03d} — détecter la zone opaque du petit sprite',row_bounds_shader,[480,y+400],[(minor_g,3)],[])
   minor_fixed=glsl(f'{ix:03d} — recentrer le petit sprite',normalize_shader,[480,y+600],[(minor_g,3),(minor_bounds,0)],[])
   if shared:family_cache[family]=(g,fixed,minor_g,minor_fixed)
  ga=generator(e,'aura',loader,y+310) if e['aura_levels'] else g
  settings=[]
  for j,(label,val) in enumerate([('couverture',int(e['palette'][0][1:],16)),('bandeau',int(e['band'][1:],16)),('boucle',e['buckle_int']),('pages',16777216),('aura',16777216)]):
   settings.append(integer(f'{ix:03d} — couleur {label} (16777216 = original)',val,[860+j*320,y]))
  if shared:
   label='épée' if name in sharp else 'motif'
   settings.append(integer(f'{ix:03d} — couleur {label} (16777216 = original)',int(e['motif_tint'][1:],16),[2460,y]))
  logo_size_setting=integer(f'{ix:03d} — taille du logo (% de chaque côté, 40 à 90)',e['logo_percent'],[2780,y])
  logo_y_setting=integer(f'{ix:03d} — décalage vertical du logo (-12 à +12 cases)',(-8 if name in ('sense','burrowing') else -4),[3100,y])
  for lv in range(1,maxlevel+1):
   yy=y+740+(lv-1)*370;title=f'{ix:03d} {name} — niveau {lv:02d}/{maxlevel:02d}'
   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(fixed,0),(minor_fixed,0),(amask,0),(bmask,0)],settings[:4]+([settings[5]] if shared else [])+[logo_size_setting,logo_y_setting])
   out=glsl(title+' — aura derrière et ombres finales',aurashader(e,lv),[540,yy],[(bs,0),(ga,3),(bmask,0),(bs,2)],[settings[4]])
   save(out,0,title+' — texture 64',f'rdflow_lot_{batch_i:02d}_harmonise/{ix:03d}_{name}/niveau_{lv:02d}_64',[1080,yy])
  height=1050+maxlevel*370;groups.append({'id':ix,'title':f'{ix:03d} — {name} — niveaux 1 à {maxlevel}','bounding':[-100,start-80,2900,height],'color':'#44606B','font_size':36,'flags':{}});y+=height+100
  batch_records.append({**e,'placements':[boxes(e,lv) for lv in range(1,maxlevel+1)],'aura_radii':[aura_radius(e,lv) for lv in range(1,maxlevel+1)],'aura_style':aura_style(e) if e['aura_levels'] else None,'central_prompt':text(e,'motif'),'minor_prompt':text(e,'minor')})
 for lid,origin,ss,dest,ds,typ in links:
  assert origin<dest and nodes[origin]['outputs'][ss]['type']==typ==nodes[dest]['inputs'][ds]['type'] and nodes[dest]['inputs'][ds]['link']==lid
 cnt=collections.Counter(n['type'] for n in nodes.values());gen=cnt['RDFlow64Generate'];lvsum=sum(e['levels'] for e in batch_records)
 msg+=f' Générations potentielles : {gen} ; PNG de sortie : {lvsum}.';nodes[note]['widgets_values']=[msg];nodes[note]['widgets_values_named']={'text':msg}
 workflow={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,f'rdflow-lots-harmonises-v1-{batch_i}')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':list(nodes.values()),'links':links,'groups':groups,'config':{},'extra':{'ds':{'scale':.25,'offset':[1250,500]}},'version':0.4}
 (root/f'workflow_lot_{batch_i:02d}_30_enchantements.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+'\n')
 (Path('scratch/rdflow_lots_harmonises')/f'ordre_lot_{batch_i:02d}.json').write_text(json.dumps(batch_records,ensure_ascii=False,indent=2)+'\n')
 print('lot',batch_i,'niveaux',lvsum,'nœuds',len(nodes),'liens',len(links),'générations',gen,'compte',cnt)
 print('auras',[(e['enchantment'],e['aura_levels']) for e in batch_records if e['aura_levels']])
# Human-readable resources retain their filenames; JSON keeps the user's hashed Cloud names.
for fn in ['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']:
 (root/fn).write_bytes((Path('deliverables/rdflow_11_20')/fn).read_bytes())
(root/'SOURCE.txt').write_text('Source workflow: workflow_unique_enchantements_11_20999.json\nSHA256: '+hashlib.sha256(source_bytes).hexdigest()+'\n',encoding='utf8')
