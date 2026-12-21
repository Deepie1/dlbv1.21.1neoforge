from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
from collections import deque
import numpy as np
A=Path('deliverables/livres_sdxl_miasma');R=Path('deliverables/livres_miasma_superpose');R.mkdir(parents=True,exist_ok=True)
ref=Image.open(A/'reference_livre.png').convert('RGBA');band=Image.open(A/'masque_bandeau.png').convert('L');clasp=Image.open(A/'masque_boucle.png').convert('L');pages=Image.open(A/'masque_pages_protegees.png').convert('L')
# Projected top on the supplied 64x64 reference (4x4 cells). Includes top
# leather outline and upper ribbon/clasp; excludes actual page pixels. Row 10
# keeps the last three top leather cells. This is a geometric prototype.
top=Image.new('L',(64,64),0);d=ImageDraw.Draw(top)
for y in range(1,10):
 for x in range(16):
  if (x,y) not in ((14,9),(15,9)) and ref.getpixel((x*4,y*4))[3] and not pages.getpixel((x*4,y*4)):
   d.rectangle((x*4,y*4,x*4+3,y*4+3),fill=255)
d.rectangle((5*4,10*4,8*4-1,11*4-1),fill=255)
fullband=ImageChops.lighter(band,clasp)
assert np.any((np.array(top)>0)&(np.array(fullband)>0))
assert np.all(np.array(fullband)[np.array(clasp)>0]==255)
assert not np.any((np.array(top)>0)&(np.array(pages)>0))
# Every filled connected shape must have no enclosed unset components; pages and
# outside remain protected, so no artificial filling of outside silhouettes.
def no_holes(im):
 a=np.array(im)>0;h,w=a.shape;seen=np.zeros_like(a);q=deque()
 for x in range(w):
  for y in (0,h-1):
   if not a[y,x] and not seen[y,x]:seen[y,x]=1;q.append((y,x))
 for y in range(h):
  for x in (0,w-1):
   if not a[y,x] and not seen[y,x]:seen[y,x]=1;q.append((y,x))
 while q:
  y,x=q.popleft()
  for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
   if 0<=yy<h and 0<=xx<w and not a[yy,xx] and not seen[yy,xx]:seen[yy,xx]=1;q.append((yy,xx))
 return not np.any((~a)&(~seen))
def connected(im):
 a=np.array(im)>0;seen=set();ys,xs=np.where(a);q=deque([(ys[0],xs[0])]);seen.add(q[0]);h,w=a.shape
 while q:
  y,x=q.popleft()
  for z in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
   yy,xx=z
   if 0<=yy<h and 0<=xx<w and a[yy,xx] and z not in seen:seen.add(z);q.append(z)
 return len(seen)==a.sum()
for n,m in [('couverture_complete',top),('bandeau_complet',fullband),('boucle',clasp)]:
 assert no_holes(m) and connected(m),(n,no_holes(m),connected(m))
 assert all(len(set(m.crop((x,y,x+4,y+4)).getdata()))==1 for y in range(0,64,4) for x in range(0,64,4))
 m.save(R/f'masque_{n}.png');h=ref.convert('RGB').convert('RGBA');h.putalpha(ImageChops.invert(m));h.save(R/f'masque_{n}_maskeditor.png')
 print(n,'pixels',np.count_nonzero(m),'4x4 cells',np.count_nonzero(m)//16,'connected, hole-free')
# Single image illustrating priority layers, not a generated result.
vis=Image.new('RGBA',(64,64),(42,47,53,255));vis.alpha_composite(ref)
for m,c in [(top,(100,165,66,210)),(fullband,(203,54,69,230)),(clasp,(243,200,59,255))]:
 layer=Image.new('RGBA',(64,64),c);alpha=ImageChops.multiply(m,Image.new('L',(64,64),c[3]));layer.putalpha(alpha);vis.alpha_composite(layer)
vis.resize((512,512),Image.Resampling.NEAREST).save(R/'apercu_ordre_masques.png')
