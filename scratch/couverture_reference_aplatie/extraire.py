#!/usr/bin/env python3
"""Approximate flat reference from the user's provided coarse book sprite.

Every visible color is sampled from the real 64x64 reference. Pixels hidden by
strap/clasp, pages, sprite bounds or a mask are *unknown*. The optional filled
image only copies the closest observed 4x4 cell, and is not original data.
"""
from pathlib import Path
from collections import Counter
import hashlib,json
import numpy as np
from PIL import Image
root=Path('deliverables/livres_miasma_progression');out=Path('deliverables/couverture_reference_aplatie');out.mkdir(parents=True,exist_ok=True)
files=['reference_livre.png','masque_couverture_complete.png','masque_bandeau_complet.png','masque_boucle.png','masque_pages_protegees_maskeditor.png']
images={x:Image.open(root/x) for x in files}
a=np.array(images[files[0]].convert('RGBA'));cover=np.array(images[files[1]].convert('L'))>127;band=np.array(images[files[2]].convert('L'))>127;clasp=np.array(images[files[3]].convert('L'))>127;pages=np.array(images[files[4]].getchannel('A'))<128
assert a.shape==(64,64,4) and all(im.size==(64,64) for im in images.values())
allowed=cover&~band&~clasp&~pages&(a[:,:,3]>0)
# Tentative affine map: flat top-left => (36,4), top-right => (68,24),
# bottom-left => (-4,24), bottom-right => (28,44), in source image coordinates.
# This calibration is approximate; book and mask do not form an exact parallelogram.
P=np.array([36.,4.]);U=np.array([32.,20.]);V=np.array([-40.,20.]);cols=np.zeros((16,16,3),dtype=np.uint8);valid=np.zeros((16,16),dtype=bool)
for y in range(16):
 for x in range(16):
  sample=P+(x+.5)/16*U+(y+.5)/16*V;ix,iy=np.floor(sample).astype(int)
  if 0<=ix<64 and 0<=iy<64 and allowed[iy,ix]:
   cols[y,x]=a[iy,ix,:3];valid[y,x]=True
assert valid.any()
rgba=np.zeros((16,16,4),dtype=np.uint8);rgba[:,:,:3]=cols;rgba[:,:,3]=valid.astype(np.uint8)*255
# Under the strap, outside frame, etc.: fill with closest known cell, entirely
# copying observed colors. This is an approximation, not recovered hidden art.
filled=cols.copy();known=np.argwhere(valid)
for y,x in np.argwhere(~valid):
 dist=np.square(known-[y,x]).sum(axis=1);ny,nx=known[dist.argmin()];filled[y,x]=cols[ny,nx]
repeat=lambda z:np.repeat(np.repeat(z,4,axis=0),4,axis=1)
Image.fromarray(repeat(rgba),'RGBA').save(out/'couverture_aplatie_zones_visibles.png')
Image.fromarray(repeat(valid.astype(np.uint8)*255),'L').save(out/'masque_zones_reellement_visibles.png')
Image.fromarray(repeat(filled),'RGB').save(out/'couverture_aplatie_approximation_complete.png')
assert all(tuple(c) in {tuple(t) for t in a[allowed,:3]} for c in filled.reshape(-1,3))
assert all((repeat(filled)[y:y+4,x:x+4]==repeat(filled)[y,x]).all() for y in range(0,64,4) for x in range(0,64,4))
manifest={'source_files_sha256':{f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in files},'sampled_cells':int(valid.sum()),'reconstructed_cells':int((~valid).sum()),'total_cells':256,'sampled_palette_rgb':[list(map(int,c)) for c in sorted({tuple(c) for c in cols[valid]})],'corners_approximate':[[36,4],[68,24],[28,44],[-4,24]],'not_rendered_by_ai':True}
(out/'calibration.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
