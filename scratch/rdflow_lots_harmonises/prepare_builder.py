#!/usr/bin/env python3
"""Adapt the lot-5 source template; explicit checks avoid silent substitutions."""
from pathlib import Path
s=Path('scratch/rdflow_lot_05_auras_vision/build.py').read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
swap("root=Path('deliverables/rdflow_lot_05_auras_vision_full')", "root=Path('deliverables/rdflow_lots_harmonises_full')")
swap('concepts=json.loads(Path("scratch/rdflow_lot_05_auras_vision/concepts.json").read_text())\nassert set(batches[4])==set(concepts)', 'concepts=json.loads(Path("scratch/rdflow_lots_harmonises/concepts.json").read_text())\nassert set(sum(batches[:4],[]))==set(concepts)')
a=s.index('# Six reproducible progressive aura selections');b=s.index('\ndef pal(e):',a)
s=s[:a]+Path('scratch/rdflow_lots_harmonises/records_patch.py.txt').read_text()+s[b:]
# Same silhouette, size and pixel mapping for every member and level of Sharpness.
swap("offsets=[-1.5,-0.5,0.0,0.5,1.5]\n x=(64.0-w)*0.5+offsets[e['index']%len(offsets)]", "offsets=[-1.5,-0.5,0.0,0.5,1.5]\n x=(64.0-w)*0.5+(0.0 if e['family']=='supreme_sharpness' else offsets[e['index']%len(offsets)])")
swap("y=max(0,(64-w)*0.5+(-8 if e['enchantment'] in ('echolocation','omniscient_perception') else -4));central=(x,y,w)", "y=max(0,(64-w)*0.5+(-8 if e['enchantment'] in ('sense','burrowing') else -4));central=(x,y,w)")
a=s.index('def bookshader(e,lv):');b=s.index('\ndef aurashader(e,lv):',a)
s=s[:a]+Path('scratch/rdflow_lots_harmonises/projection_shader.py.txt').read_text()+s[b:]
a=s.index('def aurashader(e,lv):');b=s.index('\ndef generator(e,kind,loader,y):',a)
s=s[:a]+Path('scratch/rdflow_lots_harmonises/aura_shader.py.txt').read_text()+s[b:]
swap("return (subject+' The complete subject is centered", "return ('A native 64 by 64 pixel art icon with crisp square pixels and hard stepped outlines. '+subject.rstrip('.')+'. The complete subject is centered")
swap('Several related tones show the material while keeping the dominant silhouette clear.', 'Several related tones clearly show the material while keeping the dominant silhouette clear.')
swap('for batch_i,names in enumerate(batches[4:],5):','for batch_i,names in enumerate(batches[:4],1):')
swap("('boucle',16777216)","('boucle',e['buckle_int'])")
swap("(int(e['motif_tint'][1:],16) if name in ('omniscient_perception','leap_power') else 16777216)","int(e['motif_tint'][1:],16)")
swap("(-8 if name in ('echolocation','omniscient_perception') else -4)","(-8 if name in ('sense','burrowing') else -4)")
swap("(Path('scratch/rdflow_lot_05_auras_vision')/f'ordre_lot_{batch_i:02d}.json')", "(Path('scratch/rdflow_lots_harmonises')/f'ordre_lot_{batch_i:02d}.json')")
swap("f'rdflow-lot-05-auras-vision-v3'", "f'rdflow-lots-harmonises-v1-{batch_i}'")
swap("f'rdflow_lot_{batch_i:02d}_auras_vision/", "f'rdflow_lot_{batch_i:02d}_harmonise/")
Path('scratch/rdflow_lots_harmonises/build.py').write_text(s)
