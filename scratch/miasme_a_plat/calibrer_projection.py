#!/usr/bin/env python3
"""Non-AI geometry experiment on the locally provided 64px sprite and masks.
This does not validate Comfy, any AI output, or the chosen reference's actual corners.
"""
from pathlib import Path
from PIL import Image
import numpy as np
root=Path('deliverables/livres_miasma_progression');out=Path('deliverables/miasme_a_plat')
ref=np.array(Image.open(root/'reference_livre.png').convert('RGBA'))
cover_raw=np.array(Image.open(root/'masque_couverture_complete.png').convert('L'))>127
band=np.array(Image.open(root/'masque_bandeau_complet.png').convert('L'))>127
clasp=np.array(Image.open(root/'masque_boucle.png').convert('L'))>127
pages=np.array(Image.open(root/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
cover=cover_raw&(ref[:,:,3]>0)&~pages
allowed=cover&~band&~clasp
# Approximate affine parallelogram, extrapolated beyond sprite edges; not a
# validated physical top-face quadrilateral and does not cover the entire mask.
P=np.array([36.0,4.0]);U=np.array([32.0,20.0]);V=np.array([-40.0,20.0]);inv=np.linalg.inv(np.column_stack((U,V)))
y,x=np.indices((64,64));xy=np.stack((x+0.5-P[0],y+0.5-P[1]),axis=-1);uv=xy@inv.T;u,v=uv[:,:,0],uv[:,:,1]
inside=(u>=0)&(u<1)&(v>=0)&(v<1);sx=np.clip(np.floor(u*64).astype(int),0,63);sy=np.clip(np.floor(v*64).astype(int),0,63)
yy,xx=np.indices((64,64));cal=np.zeros((64,64,3),dtype=np.uint8)
cal[:]=[77,105,69]
# Tech-only colored calibration grid, not a proposed sprite or AI rendering.
cal[((xx//8+yy//8)%2)==0]=[144,171,121]
cal[(xx%8==0)|(yy%8==0)]=[38,59,44]
cal[(xx<8)&(yy<8)]=[230,35,35];cal[(xx>=56)&(yy<8)]=[35,130,240];cal[(xx>=56)&(yy>=56)]=[245,210,40];cal[(xx<8)&(yy>=56)]=[190,50,200]
use=inside&allowed;projected=ref.copy();projected[use,:3]=cal[sy[use],sx[use]]
assert np.array_equal(projected[~use],ref[~use]);assert not np.any(use&pages) and not np.any(use&band) and not np.any(use&clasp)
assert all(tuple(p) in {tuple(x) for x in cal.reshape(-1,3)} for p in projected[use,:3])
Image.fromarray(cal,'RGB').save(out/'calibration_SOURCE_NON_IA.png')
Image.fromarray(projected,'RGBA').save(out/'calibration_projection_NON_IA.png')
print(f'Coverage within supplied approximate cover mask: {np.count_nonzero(inside&cover)}/{cover.sum()} ({100*np.count_nonzero(inside&cover)/cover.sum():.1f}%)')
print(f'Coverage within cover excluding band and clasp: {use.sum()}/{allowed.sum()} ({100*use.sum()/allowed.sum():.1f}%)')
print(f'Sampled distinct source pixels on visible cover: {len(set(zip(sx[use].tolist(),sy[use].tolist())))}/4096')
print('PASS synthetic calibration only, nearest sampling without invented colors; pages, band and clasp unchanged; no GPU run')
