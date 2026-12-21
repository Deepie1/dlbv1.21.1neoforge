"""Masques prototypes pour la référence PNG 64×64 fournie par l'utilisateur."""
from PIL import Image
from collections import Counter
from pathlib import Path
root = Path(__file__).resolve().parent
im = Image.open(root/'reference.png').convert('RGBA')
assert im.size == (64,64)
# La référence est constituée de blocs uniformes de 4 × 4 pixels.
for y in range(0,64,4):
    for x in range(0,64,4):
        assert len(set(im.crop((x,y,x+4,y+4)).getdata())) == 1
cells = {(x,y):im.getpixel((4*x,4*y)) for y in range(16) for x in range(16)}
def kind(c):
    r,g,b,a = c
    if a == 0: return 'fond'
    if r == g == b: return 'pages'
    if r > 180 and g > 120 and b < 60: return 'boucle'
    if r >= 97 and r > g*2 and r > b*2: return 'bandeau'
    return 'cuir'
classes = {k: kind(v) for k,v in cells.items()}
def is_outer(x,y):
    return any(nx < 0 or nx >= 16 or ny < 0 or ny >= 16 or classes[(nx,ny)] == 'fond'
               for nx in range(x-1,x+2) for ny in range(y-1,y+2))
# Un contour conservateur : cellules de cuir touchant la transparence.
for (x,y), value in list(classes.items()):
    if value == 'cuir' and is_outer(x,y): classes[(x,y)] = 'contour'
types = ('cuir','bandeau','boucle','pages','contour','fond')
for name in types:
    mask=Image.new('L',(64,64),0)
    px=mask.load()
    for (cx,cy),cls in classes.items():
        if cls == name:
            for y in range(cy*4,cy*4+4):
                for x in range(cx*4,cx*4+4): px[x,y]=255
    mask.save(root/'masques'/f'{name}.png')
# Aperçu lisible (la source et les masques restent de 64×64, aucun redimensionnement du livrable).
preview=Image.new('RGB',(64,64))
colors={'cuir':(176,108,42), 'bandeau':(232,49,83), 'boucle':(255,207,53),
        'pages':(220,220,220),'contour':(71,44,24),'fond':(42,53,68)}
for (cx,cy),cls in classes.items():
    for y in range(cy*4,cy*4+4):
        for x in range(cx*4,cx*4+4): preview.putpixel((x,y),colors[cls])
preview.resize((512,512),Image.Resampling.NEAREST).save(root/'apercu_masques.png')
print('Cellules 4×4 :',Counter(classes.values()))
# Partition exhaustive, sans recouvrement ni pixel partiellement sélectionné.
for y in range(64):
    for x in range(64):
        assert sum(Image.open(root/'masques'/f'{name}.png').getpixel((x,y)) == 255 for name in types) == 1
print('OK: six masques 64×64, exhaustifs et disjoints ; référence inchangée.')
