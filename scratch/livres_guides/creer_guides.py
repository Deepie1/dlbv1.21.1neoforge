from PIL import Image, ImageDraw, ImageChops
from pathlib import Path
import json

p=Path('deliverables/livres_miasma_progression'); out=Path('scratch/livres_guides/apercus');out.mkdir(parents=True,exist_ok=True)
ref=Image.open(p/'reference_livre.png').convert('RGBA')
cover=Image.open(p/'masque_couverture_complete.png').convert('L')
band=Image.open(p/'masque_bandeau_complet.png').convert('L')
clasp=Image.open(p/'masque_boucle.png').convert('L')
shadow=Image.open('deliverables/miasme_avec_ombres/masque_ombres_couverture.png').convert('L')
manifest=[{'index':6,'enchantment':'miasma_shroud','palette_couverture':['#4D6945','#263B2C','#D6C74A'],'bandeau':'#90AB79'}]+json.loads(Path('scratch/dix_livres_07_16/manifest.json').read_text())

def draw(ix,level):
    e=manifest[ix-6];base,dark,light=e['palette_couverture']; bandcol=e['bandeau']
    img=ref.copy();fill=Image.new('RGBA',(64,64),base);img.paste(fill,(0,0),cover);img.paste(Image.new('RGBA',(64,64),dark),(0,0),ImageChops.multiply(cover,shadow))
    layer=Image.new('RGBA',(64,64));d=ImageDraw.Draw(layer)
    def line(points,color,width=2):d.line(points,fill=color,width=width,joint='curve')
    def poly(points,color):d.polygon(points,fill=color)
    def bubble(x,y,r):
        poly([(x-r,y),(x-r+1,y-r+1),(x,y-r),(x+r-1,y-r+1),(x+r,y),(x+r-1,y+r-1),(x,y+r),(x-r+1,y+r-1)],dark)
        line([(x-r+2,y-1),(x-r+2,y-r+2),(x+1,y-r+2),(x+r-2,y-1)],light,2)
        line([(x+r-2,y+1),(x+r-3,y+r-2),(x,y+r-2)],light,1)
    if ix==6:
        # Poison incrusté dans les plis du cuir, pas une icône détachée.
        poly([(29,10),(34,8),(39,9),(42,12),(40,15),(43,17),(40,20),(35,20),(32,18),(28,17)],dark)
        line([(30,12),(33,10),(37,11),(38,13),(36,14)],light,2)
        line([(31,16),(34,17),(37,16)],light,1)
        if level>=2:
            line([(26,20),(23,21),(21,24),(18,25)],dark,3)
            poly([(8,23),(13,22),(16,24),(16,27),(13,29),(9,28),(7,26)],dark)
            line([(9,24),(12,23),(14,25),(13,26)],light,2)
        if level>=3:
            poly([(13,29),(18,28),(21,30),(20,33),(17,35),(13,34),(11,32)],dark)
            line([(13,30),(16,29),(19,31),(18,32)],light,2)
            line([(23,29),(26,28),(28,27)],dark,2)
            line([(44,19),(47,21),(49,21)],light,1)
    elif ix==7:
        # Un bourrelet crevé, puis deux lésions et un front sortant.
        poly([(29,9),(34,7),(39,8),(42,12),(40,16),(44,19),(41,22),(35,21),(31,18),(27,16)],dark)
        line([(30,12),(33,10),(37,10),(39,12),(38,14),(35,14)],light,2)
        line([(28,17),(31,19),(35,20),(38,19)],light,2)
        if level>=2:
            bubble(49,20,4);line([(44,10),(47,11),(49,14)],light,2)
            line([(8,22),(12,21),(15,23),(14,26),(10,27)],dark,3);line([(8,22),(12,22),(14,24)],light,2)
        if level>=3:
            bubble(15,30,4);line([(5,28),(8,30),(9,33)],light,2);line([(45,25),(48,27),(52,27)],light,2)
    elif ix==8:
        # Un arc ouvert prolongé par des plis qui descendent sur le cuir.
        d.ellipse((32,8,47,23),fill=dark)
        d.arc((31,7,48,24),190,330,fill=light,width=2)
        line([(31,15),(29,18),(27,19),(24,19)],dark,3)
        if level>=2:
            line([(31,18),(28,21),(25,21),(23,24),(20,24)],dark,4);line([(32,19),(30,22),(28,23)],light,1)
            line([(44,20),(47,23),(50,23),(52,25)],dark,3)
        if level>=3:
            line([(22,25),(19,27),(17,28),(15,30),(10,30)],dark,4);line([(21,26),(18,28),(15,29)],light,1)
            line([(48,9),(50,10),(51,12)],light,1)
    elif ix==9:
        # Une ouverture décalée aux lèvres irrégulières, pas une ligne posée.
        poly([(34,8),(39,9),(37,13),(42,14),(39,17),(43,19),(41,22),(35,20),(36,17),(32,16),(34,13),(31,12)],dark)
        line([(32,10),(35,10),(34,13),(33,15),(36,16),(35,19)],light,1)
        if level>=2:
            poly([(39,21),(44,22),(42,25),(45,27),(43,29),(38,27),(39,24),(36,23)],dark)
            line([(43,20),(46,22),(44,24),(46,26)],light,2)
            line([(24,24),(20,26),(21,28),(17,30)],dark,3)
        if level>=3:
            poly([(14,27),(19,28),(17,31),(20,33),(17,36),(12,35),(13,32),(10,31)],dark)
            line([(13,28),(15,29),(14,32),(16,33)],light,2)
    elif ix==10:
        # Un passage rhomboïdal intégré au plan oblique de la couverture.
        poly([(29,13),(37,8),(49,12),(51,17),(42,22),(30,19)],dark)
        line([(30,14),(37,10),(47,13),(49,16)],light,2)
        line([(31,18),(41,21),(48,17)],light,2)
        if level>=2:
            line([(25,18),(29,15),(31,14)],dark,3);line([(43,22),(47,24),(50,24)],dark,3)
            line([(33,16),(36,15),(39,16),(41,15),(44,16)],light,1)
        if level>=3:
            line([(25,19),(22,21),(19,21),(17,23)],light,2);line([(46,20),(49,22),(53,22),(55,24)],light,2)
            line([(32,19),(29,21),(27,22)],dark,3)
    elif ix==11:
        def link(x,y):
            poly([(x,y),(x+4,y-2),(x+8,y),(x+8,y+3),(x+4,y+5),(x,y+3)],dark)
            line([(x+1,y),(x+4,y-1),(x+6,y)],light,1);line([(x+6,y+2),(x+4,y+3),(x+2,y+2)],light,1)
        link(32,11);link(39,15)
        if level>=2:
            link(47,19);line([(25,23),(21,24),(19,26)],dark,3);link(12,26)
        if level>=3:
            link(7,31);line([(17,32),(21,30),(23,32),(26,31)],light,1);line([(39,23),(37,26),(40,28)],dark,3)
    elif ix==12:
        # Strates parallèles, plus épaisses et continues qu'un semis de pixels.
        poly([(27,10),(31,8),(39,9),(43,12),(49,12),(52,15),(46,15),(43,14),(36,14),(32,12)],dark)
        line([(28,10),(32,9),(39,10),(43,13),(49,13)],light,2)
        if level>=2:
            line([(27,17),(32,15),(38,17),(43,17),(48,19),(55,19)],dark,4)
            line([(27,16),(32,15),(38,17),(44,17),(49,19),(55,19)],light,2)
            line([(7,25),(11,23),(16,23),(21,25),(25,25)],light,2)
        if level>=3:
            line([(5,30),(10,28),(16,28),(22,30),(27,30)],dark,4)
            line([(5,29),(10,28),(16,28),(22,30),(27,30)],light,2)
            line([(12,35),(18,34),(25,35),(30,34)],light,2)
    elif ix==13:
        poly([(31,10),(37,8),(47,10),(51,14),(48,18),(43,20),(40,24),(36,23),(37,19),(32,17),(29,14)],dark)
        line([(31,12),(36,10),(44,11),(48,14),(46,16)],light,2)
        line([(45,17),(41,18),(38,20),(37,23)],light,2)
        if level>=2:
            line([(27,16),(29,19),(34,20),(37,21)],light,2)
            line([(25,23),(22,24),(20,26),(20,28),(23,29)],dark,3)
        if level>=3:
            line([(25,24),(22,25),(21,27),(23,28),(27,27)],light,2)
            line([(18,30),(17,32),(20,33),(23,32)],light,2)
    elif ix==14:
        line([(29,10),(34,12),(36,16),(33,19),(30,20)],dark,4)
        poly([(33,12),(36,13),(37,16),(34,15)],light)
        if level>=2:
            line([(49,12),(45,14),(43,17),(44,21),(47,23)],dark,4)
            poly([(43,17),(39,18),(43,20)],light)
            line([(8,23),(11,24),(15,26),(18,29),(17,32)],dark,4)
            poly([(13,25),(12,29),(15,28)],light)
        if level>=3:
            line([(9,34),(13,32),(16,32),(19,31),(22,28)],dark,4)
            poly([(17,32),(19,28),(21,31)],light)
            line([(31,22),(34,23),(36,25),(35,28)],light,2)
    elif ix==15:
        line([(38,20),(38,16),(40,13),(40,10)],dark,3)
        line([(38,16),(34,14),(33,12)],dark,2);line([(40,14),(44,12),(46,10)],dark,2)
        poly([(32,10),(34,8),(38,9),(39,11),(36,12),(33,12)],light)
        if level>=2:
            poly([(42,9),(45,7),(49,9),(50,11),(47,12),(43,11)],light)
            line([(37,19),(34,22),(31,23),(29,24)],dark,3);line([(39,19),(42,21),(45,21)],dark,3)
            line([(38,18),(39,15),(40,13)],light,1)
        if level>=3:
            poly([(35,6),(39,5),(43,7),(43,9),(39,10),(36,9)],light)
            line([(12,26),(15,27),(19,29),(22,31)],dark,3);line([(16,26),(19,27),(22,29)],light,1)
    elif ix==16:
        poly([(29,10),(33,7),(39,8),(42,6),(48,9),(49,12),(45,13),(42,12),(37,13),(34,12),(31,13)],dark)
        line([(31,9),(34,8),(38,9),(42,7),(47,9)],light,2)
        line([(34,12),(34,17),(32,20)],dark,3);line([(44,12),(43,17),(45,20)],dark,3)
        if level>=2:
            line([(32,19),(28,21),(25,23)],dark,4);line([(45,19),(49,21),(51,23)],dark,4)
            line([(37,11),(37,16),(36,18)],light,1);line([(47,11),(48,15),(48,18)],light,1)
            line([(10,25),(14,25),(18,27),(22,29)],dark,4)
        if level>=3:
            line([(9,32),(13,30),(17,30),(21,32),(24,31)],dark,4)
            line([(9,31),(13,30),(17,30),(21,32)],light,1)
            line([(41,12),(41,16),(40,19)],light,1)
    raw_guide=layer.copy()
    alpha=layer.getchannel('A');alpha=Image.composite(alpha,Image.new('L',(64,64),0),cover)
    alpha=Image.composite(Image.new('L',(64,64),0),alpha,band)
    layer.putalpha(alpha);img.alpha_composite(layer)
    img.paste(Image.new('RGBA',(64,64),bandcol),(0,0),band);img.paste(ref,(0,0),clasp)
    return img,raw_guide

atlas=Image.new('RGB',(64,64*len(manifest)*3),(0,0,0))
for e in manifest:
 for level in (1,2,3):
  im,raw=draw(e['index'],level)
  dark=tuple(bytes.fromhex(e['palette_couverture'][1][1:]));light=tuple(bytes.fromhex(e['palette_couverture'][2][1:]));tile=Image.new('RGB',(64,64),(0,0,0)); pix=tile.load()
  for yy in range(64):
   for xx in range(64):
    r,g,b,a=raw.getpixel((xx,yy))
    if a and (r,g,b)==dark:pix[xx,yy]=(255,0,0)
    elif a and (r,g,b)==light:pix[xx,yy]=(0,255,0)
  atlas.paste(tile,(0,64*((e['index']-6)*3+level-1)))
  im.save(out/f"{e['index']:03d}_{e['enchantment']}_niveau_{level}.png")
  im.resize((512,512),Image.Resampling.NEAREST).save(out/f"{e['index']:03d}_{e['enchantment']}_niveau_{level}_zoom.png")
atlas.save('scratch/livres_guides/atlas_guides.png')
lines=['<!doctype html><meta charset="utf-8"><title>Aperçus synthétiques — pistes de correction</title><style>body{background:#151c20;color:#eee;font-family:sans-serif;padding:32px}section{border-top:1px solid #555;padding:20px 0}img{width:192px;height:192px;image-rendering:pixelated;background:#263036;margin:4px}small{color:#bfc9c9}</style><h1>Guides expérimentaux — sans IA</h1><p>Images de diagnostic local, pas des sorties Comfy ; aucun rendu GPU.</p>']
for e in manifest:
 lines.append(f"<section><h2>{e['index']:03d} {e['enchantment']}</h2>")
 for level in (1,2,3):lines.append(f"<img alt='niveau {level}' src='{e['index']:03d}_{e['enchantment']}_niveau_{level}.png'>")
 lines.append('</section>')
(out/'index.html').write_text('\n'.join(lines))
print('33 aperçus synthétiques et atlas de guides écrits',flush=True)
