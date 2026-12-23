#!/usr/bin/env python3
"""Iconic pixel-art subjects for lots 1–4; family members share one base."""
from pathlib import Path
import json
# Each entry is a main 64x64 RD subject and a separately generated companion.
S={
'feigenbaum_cascade':('A large turquoise crystal tree has one thick trunk dividing into two branches, then four square-stepped branches. Its clear repeated splitting is the dominant shape.','A short turquoise forked energy branch with a bright thick stem.'),
'sandpile_critical':('A broad golden sand pile has a clear triangular silhouette and one stepped avalanche tumbling down its right side. Individual large grains cluster along the slope.','A small ochre falling sand grain with a bright facet.'),
'titan_grasp':('A huge frontal stone hand has four wide blocky fingers curling inward and a heavy thumb. Deep dark joints separate its chunky stone fingers.','A small grey stone fragment with a pale top face.'),
'miasma_shroud':('A single deep green hooded shroud surrounds a large toxic green vapor curl. The hood has a wide dark hollow opening and blocky frayed edges.','A small olive poison wisp with a pale green tip.'),
'plague_nova':('A large bright green poison droplet bursts outward in three thick jagged rays. Its round dark green center and luminous outline dominate the emblem.','A small yellow-green toxic droplet.'),
'eclipse_veil':('A single dark violet eclipsed sun faces forward, its broad black round disk framed by a narrow pale golden crescent. The disk has a clean thick stepped edge.','A small gold and violet eclipse crescent.'),
'null_rift':('A single large jagged violet fissure splits a dark circular stone disk from top to bottom. The bright torn gap is bold and connects the upper and lower edges.','A small purple angular rift fragment.'),
'horizon_gate':('A large upright dark violet portal has a thick angular rectangular frame and a bright inward-curving center. Its lower corners are broad and the open gate is unmistakable.','A small violet inward-pointing portal wisp.'),
'chain_collapse':('Three oversized dark steel chain links form a vertical connected chain. The middle link has one wide glowing violet break, making the collapsing links clear.','A small broken silver chain link.'),
'sandstorm_dune':('A large ochre sand dune curls upward into a thick sweeping sandstorm crest. Its broad lower mound and rightward motion remain clearly visible.','A small ochre windblown sand wedge.'),
'tempest':('A large teal cyclone tapers into a thick dark lower point and curls around one bright hollow eye. Its broad stepped spiral bands stay connected.','A small curved cyan wind streak.'),
'thorn_maw':('A single dark green plant maw faces forward with broad curling thorn-covered jaws and a deep hollow mouth. Two large inward-pointing ivory thorns are prominent.','A small curved green thorn with a dark base.'),
'verdant_sap_bloom':('A single sacred green tree grows from a large amber sap droplet, with a wide trunk and three blocky leafy boughs. The droplet and tree form one icon.','A small amber sap drop with a green rim.'),
'wildwood_awakening':('A single ancient dark-brown tree has a wide twisted trunk, a blocky green crown and three large roots spreading below. Its recognizable tree silhouette fills the icon.','A single short green root sprout.'),
'swift_strike':('A single upright steel sword is crossed by one broad cyan forward speed streak. The full sword has a long blade, crossguard and visible grip.','A short cyan speed wedge.'),
'extension':('A single straight steel spear stretches diagonally upward, with a large triangular point and an unusually long visible shaft.','A small silver spear tip.'),
'cursed_blade':('A single upright cracked dark violet sword has a clear blade, crossguard and grip. A large red fracture runs down its blade, conveying a dangerous curse.','A tiny red cracked sword fragment.'),
'battle_hardened':('A broad iron chestplate faces forward with square shoulders, a thick dark rim and one prominent repaired diagonal seam.','A small steel armor plate with a dark edge.'),
'new_edge':('A single upright newly forged silver blade has a clear pointed tip, thick bright edge and dark central ridge. The complete blade and hilt are visible.','A small clean silver cutting glint.'),
'combo_slash':('Three thick silver slash marks sweep diagonally upward in the same direction. They overlap at one broad base and progressively lengthen.','A short violet angular slash streak.'),
'sweeping_burn_slash':('A single broad red-orange curved flaming blade sweep rises from left to right, with a dark steel edge and two chunky flames.','A small orange flame with a red base.'),
'unbreakable':('A single intact silver shield faces forward with a wide upper edge, pointed lower tip and thick dark rim. A bright continuous steel center ridge shows its strength.','A small silver shield fragment with a bright ridge.'),
'soul_bound':('A single luminous blue-green soul flame is wrapped by one thick silver chain link. The large flame and closed link form one connected emblem.','A small pale cyan soul flame.'),
'beheading':('A broad upright iron axe blade rests beside a large dark skull silhouette. Its solid cutting edge and the skull face are distinct and connected at the base.','A short silver axe blade tip.'),
'decapitation':('A single frontal pale skeleton skull has two square dark eye sockets and a heavy blocky jaw. A short silver axe edge crosses its lower rim.','A small pale blocky bone.'),
'guillotine':('A single heavy silver guillotine blade hangs point-down inside two short dark brown supports. The broad diagonal edge is clearly visible.','A small descending steel wedge.'),
'shadow_hunt':('A single dark hooded wolf eye faces forward with a large luminous blue pupil under a heavy violet brow. The eye fills most of the emblem.','A small pale violet tracking spark.'),
'plunder_wealth':('A single large bright green emerald crystal has a broad hexagonal outline and three distinct angular facets, with a small brown loot sack behind its base.','A small green emerald shard.'),
'weakness_wound':('Three large dark-red claw wounds cut across one broad grey armor plate. Their wide angular cuts and broken armor edges are easy to see.','A small dark red wound slash.'),
'weakness_trauma':('A broad grey shield is split by one prominent violet impact crack with two heavy branching fractures.','A small violet impact shard.'),
}
sword=('A single complete straight upright sword is perfectly centered, with its tip near the top and pommel near the bottom. Its long silver blade, symmetrical crossguard, dark grip and pommel are all connected and unmistakable.','A short silver cutting glint with a dark rim.')
titan=('A single huge frontal stone helmet has two wide armored cheek plates, a dark eye slit and one bright diagonal fracture across its center. Its massive silhouette is clear.','A small angular stone armor chip.')
blood=('A single large crimson heart has two blocky upper lobes and a pointed lower tip. One thick silver fang curves toward its bright red center, forming a connected emblem.','A small crimson blood droplet.')
wither=('One complete dark charcoal sword stands upright, with a broad blade, clear crossguard and grip. A thick violet withered crack runs down its blade.','A small withered violet fragment.')
crit=('A single thick four-point critical impact star surrounds a bright square center. Its long horizontal and vertical points are clearly different from short diagonal facets.','A small sharp silver impact spark.')
dive=('A broad steel arrowhead points straight down into one thick angular orange shockwave. The arrowhead and its low impact edge form a single connected shape.','A small downward orange impact wedge.')
sweep=('One broad silver crescent-shaped sword slash curves from lower left to upper right. Its thick dark-edged middle and two tapered tips form a clear single sweep.','A short silver curved slash fragment.')
fire=('One broad orange flaming sword slash curves from lower left to upper right. Two thick attached flame tongues rise from its dark red cutting edge.','A small yellow-orange flame.')
army=('A single frontal steel helmet has a broad square faceplate, dark horizontal eye slit and two thick shoulders beneath. One upright banner rises behind the helmet.','A small grey upright soldier shield.')
for names,subject in [(['sharp_edge','reinforced_sharpness','sharpened_sharpness','advanced_sharpness','ultra_sharpness','extreme_sharpness','supreme_sharpness'],sword),(['promising_blade','giant_slayer','titan_slayer'],titan),(['bloodthirst','bloodthirsty','blood_drinkers_edge','blood_pact','blood_transfusion','blood_edge'],blood),(['wither_edge','wither_blade'],wither),(['minor_crit_rate','crit_rate'],crit),(['minor_dive_strike','dive_strike','meteoric_slam'],dive),(['sweeping_enhancement','reinforced_sweeping','annihilating_sweep'],sweep),(['sweeping_fire','fiery_sweep'],fire),(['army_summon','summon_army'],army)]:
 for n in names:S[n]=subject
prev=[]
for k in (1,2):prev+=json.loads(Path(f'scratch/rdflow_aura_variee/ordre_lot_{k:02d}.json').read_text())
assert set(S)=={e['enchantment'] for e in prev},(set(S)^{e['enchantment'] for e in prev})
# Keep the established aura styles and per-enchantment palettes.
allc={}
for e in prev:
 n=e['enchantment'];allc[n]=[S[n][0],S[n][1],e['palette'],e.get('aura_style') or 'shadow']
for p in ('scratch/rdflow_lot_03_sans_clous/concepts.json','scratch/rdflow_lot_04_projection_corrigee/concepts.json'):
 allc.update(json.loads(Path(p).read_text()))
# Burrowing also grants night vision: retain a tunnel and add a prominent eye.
allc['burrowing'][0]='A large dark rounded tunnel entrance faces the viewer. Inside the opening, a luminous green eye with a wide pale iris and dark square pupil is clearly visible. The thick brown stone frame and eye together fill the emblem.'
# Both tiers keep the *same* base drawing, even when their palettes differ.
for a,b in [('tree_felling','lumberjack'),('vein_miner','extracting')]:allc[b][0:2]=allc[a][0:2]
assert len(allc)==120
Path('scratch/rdflow_lots_harmonises/concepts.json').write_text(json.dumps(allc,ensure_ascii=False,indent=2)+'\n')
