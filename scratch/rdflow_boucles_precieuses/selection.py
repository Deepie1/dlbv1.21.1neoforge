#!/usr/bin/env python3
"""Stable 15% selection over the 449 metadata IDs, stratified by family-sorted lot."""
from pathlib import Path
import re,json,subprocess,math,hashlib,collections
ROOT=Path('scratch/rdflow_boucles_precieuses')
PIN='3cd31540eb719a0adf561030d397f93d68566302'
def git(p):return subprocess.check_output(['git','show',PIN+':'+p],text=True)
registry=git('src/main/java/deepluckyblock/enchantments/ModEnchantments.java')
pat=r'CustomEnchantment\.create\(\s*"([^\"]+)"\s*,\s*Rarity\.([A-Z_]+)\s*,\s*CustomEnchantment\.Cat\.([A-Z_]+)\s*,\s*[^,]+,\s*(\d+)'
rows=re.findall(pat,registry);ids=[r[0] for r in rows]
assert len(ids)==len(set(ids))==449
reg={n:{'rarity':rarity,'category':category,'declared_max':int(level)} for n,rarity,category,level in rows}
lang=json.loads(git('src/main/resources/assets/deep_lucky_block/lang/en_us.json'))
fs=git('src/main/java/deepluckyblock/enchantments/CustomEnchantment.java').split('UPGRADE_FAMILIES = List.of(',1)[1].split('    );',1)[0]
families=[re.findall('"([^\"]+)"',x) for x in re.findall(r'Set.of\((.*?)\)',fs,re.S)]
next(f for f in families if 'supreme_sharpness' in f).insert(2,'sharpened_sharpness')
next(f for f in families if 'blood_drinkers_edge' in f).extend(['blood_pact','blood_transfusion','blood_edge'])
families.append(['wither_edge','wither_blade'])
member={x:tuple(f) for f in families for x in f if x in reg}
seen=set();groups=[]
for name in ids:
 if name in seen:continue
 group=[x for x in member.get(name,(name,)) if x in reg and x not in seen]
 groups.append(group);seen.update(group)
parts=[]
while groups:
 batch=[]
 while groups:
  eligible=[i for i,g in enumerate(groups) if len(g)<=30-len(batch)]
  if not eligible:break
  batch.extend(groups.pop(eligible[0]))
  if len(batch)==30:break
 parts.append(batch)
assert [len(p) for p in parts]==[30]*14+[29]
old_files=['scratch/rdflow_aura_variee/ordre_lot_01.json','scratch/rdflow_aura_variee/ordre_lot_02.json','scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json','scratch/rdflow_lot_04_projection_corrigee/ordre_lot_04.json','scratch/rdflow_lot_05_auras_vision/ordre_lot_05.json']
for b,file in zip(parts,old_files):assert b==[x['enchantment'] for x in json.loads(Path(file).read_text())]
N=len(ids);target=round(N*.15)
quota=[math.floor(target*len(p)/N) for p in parts]
rank=sorted(range(len(parts)),key=lambda i:(-(target*len(parts[i])/N-quota[i]),hashlib.sha256(f'1002-buckle-quota-{i+1}'.encode()).hexdigest()))
for i in rank[:target-sum(quota)]:quota[i]+=1
chosen={n for p,q in zip(parts,quota) for n in sorted(p,key=lambda n:hashlib.sha256(('1002-buckle:'+n).encode()).hexdigest())[:q]}
assert len(chosen)==sum(quota)==target==67
colors={'emeraude':'#35C978','rubis':'#E74B59','saphir':'#4C8FEA','amethyste':'#B16CDF','diamant':'#7DDDE4','argent':'#CCD5DE','cuivre':'#C8794E'}
# First 150 choices are individually curated; later assignments are provisional
# theme heuristics to be revisited when their own lot is designed.
curated={
 'titan_grasp':'cuivre','advanced_sharpness':'argent','extreme_sharpness':'rubis','promising_blade':'cuivre',
 'crit_rate':'rubis','reinforced_sweeping':'argent','decapitation':'argent','shadow_hunt':'amethyste',
 'sense':'saphir','food_power_strike':'emeraude','devour':'rubis','sluggish_weakness':'amethyste','leader':'argent',
 'heavy_hit':'cuivre','armor_pry':'argent','shovel_blade':'argent','snow_remover':'saphir',
 'null_shot':'amethyste','thunderstruck':'cuivre','wardenspine':'emeraude','adrenaline':'rubis','dash':'saphir',
}
assert set(curated)==chosen.intersection(set(sum(parts[:5],[])))
# Provisional art direction for the future lots; retained in the plan and
# subject to review when those actual designs are created.
future={
'electric_speed':'cuivre','bash_damage':'argent','earth_heart':'emeraude','electric_heart':'cuivre','stonebound_roots':'emeraude',
'seraphs_judgment':'diamant','nether_corrosion':'cuivre','end_corrosion':'amethyste','ricochet':'argent','dragons_breath_arrow':'amethyste',
'swap_arrow':'saphir','sustained_resistance':'diamant','sprint_impact':'cuivre','life_block':'emeraude','pebblekin':'emeraude',
'focused_punch_gauntlet':'argent','blaze_repulsion_heart':'rubis','scorching_bath':'cuivre','blazing_rage':'rubis','sturdy_brute':'argent',
'campfire_heal':'rubis','hypoxia_haste':'saphir','air_hover':'diamant','armor_shatter':'argent','overworld_curse':'emeraude',
'nether_curse':'rubis','blunt':'argent','soul_reaping_sickle':'amethyste','reapers_scythe':'amethyste','transfer_misfortune':'amethyste',
'wall_runner':'saphir','miners_eye':'emeraude','concentration':'diamant','kinetic_conversion':'cuivre','frost_trail':'saphir',
'stealth_ambush':'amethyste','selective_excavation':'cuivre','suppression_shot':'argent','ocean_current':'saphir','reliability':'argent',
'barbed_hook':'argent','monster_fishing':'saphir','curse_of_false_bite':'amethyste','winging':'diamant','iron_wings':'argent',
}
assert set(future)==chosen.difference(curated)
def classify(name):
 text=(name+' '+re.sub('§.','',lang.get('enchantment.deep_lucky_block.'+name+'.desc',''))).lower()
 terms=[('emeraude',('poison','forest','tree','nature','toxic','wood','venom','plant','growth')),
        ('rubis',('blood','bleed','health','heart','life steal','lifesteal','vampir')),
        ('amethyste',('void','shadow','soul','wither','curse','chaos','warp','dark','mystic')),
        ('saphir',('water','ice','snow','frost','ocean','sea','cold','sight','vision')),
        ('cuivre',('fire','flame','burn','lava','lightning','thunder','spark','electric','heat')),
        ('diamant',('radiant','holy','light','heal','protection','crystal'))]
 for material,words in terms:
  if any(re.search(r'(?<![a-z])'+re.escape(word),text) for word in words):return material
 return 'argent'
records=[];ix=0
for part,quota_p in zip(parts,quota):
 for n in part:
  ix+=1;material=(curated.get(n) or future.get(n) or classify(n)) if n in chosen else 'or_original'
  records.append({'index':ix,'lot':(ix-1)//30+1,'enchantment':n,'material':material,'rgb':colors.get(material),
                  'decision':'revue' if n in curated else ('indicative_pour_lot_futur' if n in chosen else 'origine'),**reg[n]})
assert len(records)==449 and sum(x['material']!='or_original' for x in records)==67
(ROOT/'plan_global_449.json').write_text(json.dumps({'source_commit':PIN,'count':N,'selected_count':target,'quotas':quota,'materials':colors,'records':records},ensure_ascii=False,indent=2)+'\n')
print('449 metadata IDs; 67 selections; quotas:',quota,'first five applied:',sum(x['material']!='or_original' for x in records[:150]))
print('Selected material distribution',dict(collections.Counter(x['material'] for x in records if x['material']!='or_original')))
