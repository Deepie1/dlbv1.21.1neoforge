#!/usr/bin/env python3
"""Build draft semantic masks from a 960x160 five-book reference.
The user-provided separator mask is read only; pixels under opaque red stay protected.
The result is a manually traced draft, not a segmentation model or working Comfy workflow.
"""
from pathlib import Path
import json,hashlib,subprocess,tempfile,zipfile
W,H=960,160
reference=Path('/tmp/arena-coding-uploads/enchanted_book5-5.jpg')
separator=Path('/tmp/arena-coding-uploads/masque_zones_modifiables_livres-3.png')
out=Path('deliverables/masques_semantiques_livres_prototype.zip')
preview=Path('deliverables/apercu_zones_livres_prototype.png')
orig=reference.read_bytes(); masksrc=separator.read_bytes()
def raw(path,channels):
 args=['convert',str(path)]
 if channels=='gray':args+=['-alpha','extract']
 return subprocess.check_output(args+['-depth','8',channels+':-'])
ref=raw(reference,'rgb'); alpha=raw(separator,'gray')
assert len(ref)==W*H*3 and len(alpha)==W*H
# Coordinates are the 16x16 coarse grid of the reference, approximately 10x10 input pixels/cell.
# These exclude the outlines where possible: untouched structural pixels anchor the book.
def rows(data):return {(x,y) for y,xs in data.items() for x in xs}
cover=rows({2:range(8,11),3:range(6,12),4:range(7,13),5:[2,3,4,8,9,10,11,12,13],6:[1,2,3,4,5,9,10,11,12,13],7:[1,2,3,4,5,6,10,11,12],8:[1,3,4,5,6,7,11],9:[1,4,5,6,7,8]})
upper=rows({3:[4,5],4:[4,5,6],5:[5,6,7],6:[6,7,8],7:[7,8,9],8:[8]})
buckle=rows({8:[9,10],9:[9,10]})
lower=rows({10:[9,10],11:[9,10],12:[9,10],13:[9]})
front=rows({8:[2],9:[2,3],10:[3,4,8],11:[4,5,6,7,8],12:[5,6,7]})
right=rows({7:[14],8:[12,13,14],9:[11,12,13],10:[11]})
zones={'01_couverture_superieure':cover,'02_ruban_superieur':upper,'03_boucle_doree':buckle,'04_ruban_inferieur':lower,'05_pages_avant':front,'06_pages_droite':right}
colors=[(34,185,55),(232,30,45),(255,190,0),(130,30,180),(0,175,235),(0,105,230)]
# Shared grid has shifted origins: boxes as encoded by CreateBoundingBoxes ID55.
origins=[0,198,397,595,793]
labels=bytearray(W*H); masks={}
for zi,(name,cells) in enumerate(zones.items(),1):
 for book,off in enumerate(origins,1):
  plane=bytearray(W*H)
  for cx,cy in cells:
   assert 0<=cx<16 and 0<=cy<16
   for y in range(cy*10,min(cy*10+10,H)):
    for x in range(off+cx*10,min(off+cx*10+10,off+160,W)):
     k=y*W+x
     if alpha[k]!=0:continue # preserve the original red/opaque bands
     assert labels[k] in (0,zi), (name,book,x,y,labels[k])
     labels[k]=zi;plane[k]=255
  assert any(plane), (name,book)
  masks[f'par_livre/livre_{book:02d}/{name}.png']=plane
 forcombined=bytearray(W*H)
 for book in range(1,6):
  plane=masks[f'par_livre/livre_{book:02d}/{name}.png']
  for k,v in enumerate(plane):
   if v:forcombined[k]=255
 masks[f'communs_5_livres/{name}.png']=forcombined
assert all(a==0 or z==0 for a,z in zip(alpha,labels))
# Uniform black/white mask RGB. For Comfy use ImageToMask channel red: white=editable.
def png_gray(path, data):
 subprocess.run(['convert','-size',f'{W}x{H}','-depth','8','gray:-','-define','png:color-type=0',str(path)],input=bytes(data),check=True)
# Colour overlays are only a visual guide, not model inputs or final textures.
rgb=bytearray(ref)
for k,idx in enumerate(labels):
 if idx:
  for ch in range(3):rgb[3*k+ch]=(rgb[3*k+ch]*45+colors[idx-1][ch]*55)//100
subprocess.run(['convert','-size',f'{W}x{H}','-depth','8','rgb:-',str(preview)],input=bytes(rgb),check=True)
legend='''PROTOTYPE — MASQUES SÉMANTIQUES POUR LES CINQ LIVRES (960 × 160)

Ce sont des masques indicatifs tracés manuellement sur une grille approximative de 16 × 16 par livre, sur la référence JPEG enchanted_book5-5.jpg. Ils ne sont pas des contours garantis pixel près : contrôler les frontières sur l’aperçu et dans ComfyUI avant utilisation. La référence est un JPEG, avec artéfacts. L’original n’a pas été modifié.

LÉGENDE DE L’APERÇU
Vert : couverture supérieure ; rouge : ruban supérieur ; jaune : boucle ; violet : ruban inférieur ; bleu clair : pages avant ; bleu foncé : pages droite. La couleur non superposée est conservée dans cet aperçu : elle n’est pas incluse dans ces six sélections. Chaque sélection est limitée aux parties transparentes du masque de séparation local d’origine ; celui-ci n’est ni modifié, ni inclus en remplacement.

FICHIERS
- communs_5_livres : six images, chacune sélectionnant la même partie sur les cinq livres.
- par_livre/livre_01 à livre_05 : les mêmes six zones, individuellement, toujours au format 960 × 160, sans découpe ni redimensionnement.
- PNG monochromes opaques : BLANC = zone sélectionnée ; NOIR = non sélectionné. Pour ComfyUI : Load Image (sortie IMAGE) → ImageToMask, canal red. Ne PAS utiliser la sortie MASK directe de Load Image : ces PNG n’ont pas d’alpha de sélection. Vérifier le masque visualisé avant toute exécution.

IMPORTANT : ces masques ne sont pas encore branchés à un workflow. Les charger seuls ne dit pas à FLUX à quoi correspondent les zones ; il faut des instructions et des opérations de retouche/composition explicites, ainsi que préserver le masque de séparation initial. Le nom « communs » signifie une zone équivalente pour les cinq livres, pas cinq intensités indépendantes. L’utilisation réelle, la précision et le rendu ne sont pas testés. L’ajout de pixels hors du livre (poussières, miasmes) nécessite une zone d’effets séparée, limitée aux cases et à définir ensuite. Aucune génération ni retouche finale n’a été effectuée.
'''
manifest={'reference':reference.name,'reference_sha256':hashlib.sha256(orig).hexdigest(),'separator':separator.name,'separator_sha256':hashlib.sha256(masksrc).hexdigest(),'format':'960x160 grayscale opaque, white selected; black protected','zones':list(zones),'origins':origins,'status':'draft manually traced; not integrated; no runtime test'}
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 z.writestr('LISEZ-MOI.txt',legend);z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');z.write(preview,'apercu_zones.png')
 for name,pixels in masks.items():
  f=Path(tmp)/'mask.png';png_gray(f,pixels);z.write(f,name)
print('created',out,'with',len(masks),'masks, plus preview',preview)
print('selected pixels',sum(v>0 for v in labels),'red overlap',sum(1 for a,z in zip(alpha,labels) if a and z))
