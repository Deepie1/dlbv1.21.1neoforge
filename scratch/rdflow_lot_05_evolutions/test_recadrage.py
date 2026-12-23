#!/usr/bin/env python3
"""CPU equivalent of crop decisions/nearest sampling; not GPU/Comfy execution."""
import numpy as np

def bounds(a):
 opaque=a>0.5;connected=np.zeros((64,64),bool);p=np.pad(opaque,1)
 for dy in (-1,0,1):
  for dx in (-1,0,1):
   if dx or dy:connected|=p[1+dy:65+dy,1+dx:65+dx]
 good=opaque&connected; chosen=good if good.any() else opaque
 if not chosen.any():return None
 y,x=np.where(chosen);return (int(x.min()),int(y.min()),int(x.max()),int(y.max()))
def normalize(rgba):
 b=bounds(rgba[:,:,3]);out=np.zeros_like(rgba)
 if b is None:return out
 x0,y0,x1,y1=b;side=min(64,max(8,max(x1-x0+1,y1-y0+1)+2));cx=(x0+x1+1)/2;cy=(y0+y1+1)/2
 for y in range(64):
  for x in range(64):
   sx=int(np.floor(cx-side/2+(x+.5)*side/64));sy=int(np.floor(cy-side/2+(y+.5)*side/64))
   if 0<=sx<64 and 0<=sy<64:out[y,x]=rgba[sy,sx]
 return out
s=np.zeros((64,64,4),float);s[19:46,20:45]=[.8,.4,.1,1];s[27:29,26:28,:3]=[0,0,0];s[0,0]=[1,0,0,1]
assert bounds(s[:,:,3])==(20,19,44,45)
r=normalize(s);assert (r[:,:,3]>.5).sum()>2800 and np.any((r[:,:,0]==0)&(r[:,:,3]>.5));assert not np.any((r[:,:,0]==1)&(r[:,:,1]==0))
one=np.zeros_like(s);one[30,20]=[.2,.8,.3,1]
assert bounds(one[:,:,3])==(20,30,20,30) and (normalize(one)[:,:,3]>.5).any()
assert bounds(np.zeros((64,64))) is None and not normalize(np.zeros_like(s)).any()
# A connected outlier is not filtered: do not claim to detect every spurious mark.
print('PASS synthetic CPU crop: ignores a lone outlier, retains a connected feature, falls back for a single-pixel sprite, leaves empty input empty.')
print('NOT TESTED: GPU shader runtime, generated RD Flow images; connected outliers or detached highlights may still affect the crop.')
