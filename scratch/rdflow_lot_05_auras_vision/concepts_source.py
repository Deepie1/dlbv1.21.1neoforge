#!/usr/bin/env python3
"""Themed designs derived from the registered effects, chosen as readable icons."""
import json
from pathlib import Path
# name: (large icon, complementary sprite, base/band/accent, aura style, size %)
sonar=("One single very large open human eye faces straight toward the viewer. Its thick pale eyelid forms a complete wide almond around a large bright cyan iris and one unmistakable round black central pupil. A small white square glint sits inside the pupil, contrasting strongly with the iris. The whole eye fills the icon and is the only dominant subject. Two short thick stepped sonar arcs join the upper sides of the eyelid.","A compact cyan stepped sound-wave arc with a broad bright inner edge and a dark blue outer edge.")
leap=("A single sturdy blocky boot points upward, with a wide sole and a thick outlined shaft. Two connected angular upward motion strokes rise from the heel. The boot remains the large central shape and its stepping sole is unmistakable.","A small upright mint-green angular upward arrow has a broad head and a short thick stem.")
C={
'null_shot':("A dark purple arrowhead points into a large black-violet void ring. A thick curved violet pull trail leads from the ring back toward the arrow shaft, making the inward pull clear. The arrowhead and ring form one compact bold emblem.","A short hooked violet pull-arrow with a broad bright point and dark edge.",['#4C405E','#292335','#C3A0E9'],'vortex',72),
'entropy_bolt':("A wide upright arrowhead contains three bold irregular colored facets, violet, turquoise and amber. A few stepped cracks split the central face while the outer arrowhead stays intact and clearly recognizable.","A single three-faceted colored shard with distinct turquoise, violet and amber planes.",['#594B65','#2D2939','#CFB8E0'],'prism',68),
'brimstone':("A chunky upright arrowhead is wrapped along its lower edges by thick sulfur-yellow and orange flames. Its charcoal metal face shows a clear withered dark crack and one hot golden central highlight.","A sulfur-yellow flame with a thick orange base and dark inner notch.",['#604B37','#302823','#E5B85C'],'fire',74),
'scatter':("Three thick complete arrows fan outward from a common base. The middle arrow points upward, the other two point diagonally outward, and each arrow has a clear triangular head and dark shaft.","A single silver arrowhead with a broad triangular tip and short dark shaft.",['#58646B','#2C353A','#C9D6DA'],'sweep',84),
 'torch':("A single Minecraft-style wooden torch stands upright, with a thick dark-brown square handle and a broad stepped yellow-orange flame. The flame has a bright yellow core and darker orange outer pixels.","A compact orange ember with a yellow center and dark red lower edge.",['#69503A','#352820','#E5B95B'],'fire',67),
'poison_arrow':("A wide silver arrowhead pierces a single large bright green poison droplet. The rounded green drop has a pointed top, a dark green edge and a few bold bright facets. The arrowhead remains clear against the droplet.","A single vivid green poison droplet with one pale green highlight and dark rim.",['#496247','#263729','#A9DA72'],'smoke',73),
'warp':("A single thick purple arrow passes through a blocky oval teleport portal. The portal has a dark center and a broad luminous violet rim; the arrow head emerges clearly on the right. Both shapes are large and connected.","A small violet portal crescent with squared ends and one bright inner edge.",['#55446D','#2B253B','#C9A8EE'],'rift',71),
'leech':("A large ruby-red blood droplet overlaps a broad pale silver fang that curves inward toward its center. The droplet has a wide rounded bottom, pointed top and bright red facet; the fang has a thick dark outline.","A small red blood drop with a bright upper facet and a dark crimson base.",['#673F4B','#34232A','#DD858E'],'blood_down',68),
'thunderstruck':("One broad upright steel arrowhead has a thick bright yellow zigzag lightning bolt crossing its blue-black face. Two solid triangular side edges keep the arrowhead shape clear.","A short bright yellow lightning bolt with two blocky angular turns.",['#40586B','#23303C','#EEDD73'],'vortex',70),
'meteor':("A large blocky meteor with a dark stony core falls diagonally downward. Broad orange and yellow flame streaks extend upward behind it; chunky charcoal facets and a glowing hot rim make the meteor unmistakable.","A compact orange falling ember with a bright yellow upper edge and dark red tail.",['#694439','#352521','#F1A75C'],'fire',78),
'disarm':("A single steel sword tilts away from a wide open armored hand. The sword has a clear bright blade, crossguard and dark grip; the hand is a compact grey gauntlet with three stepped fingers releasing the handle.","A small steel sword hilt with a broad crossguard and dark brown grip.",['#5D6066','#303037','#D2D5DA'],'impact',72),
'grapple':("A single large dark steel grappling hook has two thick upward curved prongs and a central pointed barb. A coiled tan rope joins the sturdy stem at the bottom, creating one connected recognizable hook icon.","A short golden-brown rope loop with a thick outline and open center.",['#5A5950','#302F29','#C7B88D'],'edge',71),
'commander':("A single broad iron golem head faces forward, with a rectangular pale iron face, long central nose and dark square eyes. A small blocky white wolf silhouette stands across its lower edge, linking both shapes.","A small white wolf paw print with a broad central pad and three square toes.",['#6C7066','#333D34','#DCE4D2'],'prism',75),
'illager_commander':("A single Minecraft illager face looks forward with a large rectangular grey head, thick dark unibrow, long square nose and narrow green eyes. The broad face occupies the whole icon.","A small steel crossbow bolt head with a broad dark-edged triangular tip.",['#5D665E','#303C33','#B5CB9C'],'edge',77),
'undead_commander':("A single blocky skeleton skull faces forward with a broad off-white square cranium, two dark square eye sockets and a dark stepped jaw. A small moss-green zombie helmet caps the upper edge.","A small pale square bone with thick blocky knobs on both ends.",['#566352','#29362D','#D7E0BB'],'wither',75),
'echolocation':(*sonar,['#425F68','#24363E','#9DD7E1'],'vortex',72),
'omniscient_perception':(*sonar,['#515F78','#293343','#B6D5F0'],'prism',72),
'veil':("A single large rounded kite shield faces forward, covered by one wide purple translucent-looking cloth fold. The shield has a thick silver rim and one bright central vertical ridge; both shield and protective veil are clearly recognizable.","A short violet cloth wisp with a broad folded curve and pale rim.",['#554D6B','#2E293C','#C9BBE0'],'smoke',72),
'mystic_mind':("A single blocky human head in profile contains one large luminous green experience orb inside its dark open silhouette. A thick angular forehead and jaw surround the bright orb, which dominates the center.","A single lime-green experience orb with a dark green lower rim and bright square highlight.",['#4C644C','#29372F','#B5E88A'],'prism',70),
'assimilation':("A single large red Minecraft apple with a square-edged outline, a brown stem and one green leaf. One broad bite-shaped notch on the right reveals pale golden flesh; the recognizable apple fills the icon.","A small golden food crumb with a broad ochre edge and one pale highlight.",['#65483C','#362A25','#D78D6B'],'sand',71),
'inner_fear':("A single dark shadowy face looks forward with two large pale cyan square eyes, a wide furrowed brow and a small downturned mouth. Thick charcoal contours form an ominous compact mask.","A small pale cyan jagged fear spark with two broad angular points.",['#3F4D58','#232E37','#ABD3D8'],'smoke',70),
'wardenspine':("A single Minecraft Warden head faces forward with two thick turquoise horn-like antennae curving upward, a broad deep teal face, and a bright cyan rib-shaped sonic mark across its chest-like lower edge.","A short cyan sonic ripple with a bright inner ridge and dark teal edge.",['#385A5C','#1E3439','#8AD6CB'],'vortex',77),
'punching_armor':("A single iron chestplate faces forward with broad square shoulders and a thick dark rim. A large blocky armored fist extends straight out from the center, with four squared knuckles clearly defined.","A compact grey impact wedge has one pale edge and a broad dark base.",['#60656A','#30353A','#CBD1D1'],'impact',75),
'adrenaline':("A single bright red heart with a broad stepped outline contains a thick golden lightning bolt. The heart has two square lobes and a pointed bottom; the lightning remains clearly visible against the red center.","A short warm gold lightning bolt with a thick dark red outline.",['#6B4247','#39272C','#E9A18A'],'blood_down',71),
'strafe':("A pair of broad silver arrows point in opposite horizontal directions from a shared center. Two short cyan motion lines extend beside them, making sideways evasion clear with one compact readable silhouette.","A small pale blue sideways arrow with a thick triangular head.",['#4B6472','#273840','#B8DFEB'],'sweep',72),
'amphibious':("A single Minecraft-style blue fish faces right with a square head, one dark eye, broad angular tail and pale blue fins. A thick curled turquoise wave rises along its lower edge, connected to the fish.","A single round cyan water bubble with a dark blue rim and bright corner.",['#406578','#243B49','#A0DAE8'],'sweep',73),
'slide':("A single sturdy steel boot points right and rests on a broad cyan sliding streak. The boot has a thick dark sole and angular cuff, while two short stepped speed lines trail to the left.","A short cyan speed streak with a broad tapered right tip.",['#526774','#2C3C45','#B5DAE3'],'sweep',74),
'dash':("A single sturdy steel boot points diagonally upward and right. One large bright blue forward arrow extends from its toe, and a short stepped motion trail follows its dark sole.","A compact bright blue forward arrow has a broad point and short thick shaft.",['#4C637A','#293846','#B9D9EE'],'edge',74),
'basic_leap_power':(*leap,['#536B56','#2C3B31','#B9E6AD'],'vortex',72),
'leap_power':(*leap,['#536D67','#2B3D39','#B4EBD3'],'vortex',72),
}
# Distinct cloth ribbons per enchantment: deliberately separated from the base
# cover, yet related to the icon. These remain constant across its levels.
RIBBONS={
 'null_shot':'#AD85C2','entropy_bolt':'#B6A2CF','brimstone':'#C28B4B','scatter':'#9EA9A4','torch':'#C19859',
 'poison_arrow':'#99BC6A','warp':'#AD86D6','leech':'#B57B8A','thunderstruck':'#C7AD58','meteor':'#BD7A52',
 'disarm':'#AAA69C','grapple':'#B5A875','commander':'#B7AD81','illager_commander':'#A7B081','undead_commander':'#B4B99B',
 'echolocation':'#86B9C3','omniscient_perception':'#D2ACDF','veil':'#B4A3CA','mystic_mind':'#A8BC6F','assimilation':'#C69568',
 'inner_fear':'#86A9AF','wardenspine':'#7EB9AD','punching_armor':'#B6AAA0','adrenaline':'#C68977','strafe':'#93B6C5',
 'amphibious':'#78B3C8','slide':'#A2BDCB','dash':'#8FB4D6','basic_leap_power':'#BBA469','leap_power':'#D6AD58',
}
assert set(C)==set(RIBBONS)
# Families share the same silhouette and sprites, not the same finish.
# The more powerful tiers receive a larger fixed logo and a clear palette shift.
def revise(name,base,accent,size):
 icon,minor,palette,style,_=C[name]
 C[name]=(icon,minor,[base,palette[1],accent],style,size)
revise('echolocation','#405A61','#A0D0D7',65)
revise('omniscient_perception','#4C3A78','#F1CC72',82)
revise('basic_leap_power','#465D46','#B9E6AD',66)
revise('leap_power','#354E7C','#F5D172',84)
assert len(C)==30
p=Path('scratch/rdflow_lot_05_auras_vision')
(p/'concepts.json').write_text(json.dumps({k:list(v[:4]) for k,v in C.items()},ensure_ascii=False,indent=2)+'\n')
(p/'couleurs_rubans.json').write_text(json.dumps(RIBBONS,ensure_ascii=False,indent=2)+'\n')
(p/'pourcentages_logos.json').write_text(json.dumps({k:v[4] for k,v in C.items()},ensure_ascii=False,indent=2)+'\n')
