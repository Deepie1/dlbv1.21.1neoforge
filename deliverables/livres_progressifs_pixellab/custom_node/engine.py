"""Prototype PixelLab: no automatic retry, no image resizing, no secrets in workflows."""
from pathlib import Path
from collections import Counter
import base64, io, json, os, urllib.request, urllib.error
from PIL import Image

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'reference.png'
KINDS = ('cuir','bandeau','boucle','pages','contour','fond')

def validate_masks(ms):
    if set(ms) != set(KINDS) or any(m.size != (64,64) for m in ms.values()):
        raise ValueError('Les six masques doivent faire 64×64.')
    reference=Image.open(REFERENCE).convert('RGBA')
    for y in range(64):
        for x in range(64):
            vals=[ms[k].getpixel((x,y)) for k in KINDS]
            if any(v not in (0,255) for v in vals) or sum(v==255 for v in vals)!=1:
                raise ValueError('Les masques doivent être binaires, disjoints et couvrir toute l’image.')
            if (ms['fond'].getpixel((x,y))==255)!=(reference.getpixel((x,y))[3]==0):
                raise ValueError('Le masque fond doit correspondre exactement à la transparence originale.')
            cx,cy=(x//4)*4,(y//4)*4
            if any(ms[k].getpixel((x,y))!=ms[k].getpixel((cx,cy)) for k in KINDS):
                raise ValueError('Les masques doivent respecter la grille 4×4 du livre.')
    return ms

def masks():
    return validate_masks({k:Image.open(ROOT/'masques'/f'{k}.png').convert('L') for k in KINDS})

def image_payload(img):
    out = io.BytesIO(); img.save(out, format='PNG')
    return {'type':'base64','format':'png','base64':base64.b64encode(out.getvalue()).decode('ascii')}

def hex_color(s):
    if len(s)!=7 or s[0]!='#': raise ValueError('Couleur attendue #RRGGBB.')
    try: return tuple(int(s[i:i+2],16) for i in (1,3,5))
    except ValueError: raise ValueError('Couleur attendue #RRGGBB.') from None

def closest(rgb, palette):
    return min(palette, key=lambda c: sum((int(rgb[i])-c[i])**2 for i in range(3)))

def mask_for_level(ms, level, maxlevel, gate):
    mask = ms['cuir'].copy()
    eligible = (level >= 3 and gate == 'positions_3_4_5') or (level == maxlevel and level >= 3 and gate == 'dernier')
    if eligible:
        # Restrict exterior effects to at most two logical 4×4 cells from the
        # original book. This preserves the 64×64 canvas, but effects can clip.
        for cy in range(16):
            for cx in range(16):
                x,y = cx*4,cy*4
                if ms['fond'].getpixel((x,y)) != 255: continue
                near = any(0<=nx<16 and 0<=ny<16 and ms['fond'].getpixel((nx*4,ny*4))==0
                           for nx in range(cx-2,cx+3) for ny in range(cy-2,cy+3))
                if near:
                    for yy in range(y,y+4):
                        for xx in range(x,x+4): mask.putpixel((xx,yy),255)
    return mask,eligible

def compose(reference, previous, generated, ms, selected, palette, band, gold, aura_color, aura_eligible):
    if any(im.size != (64,64) for im in (reference, previous, generated, selected)):
        raise ValueError('Les images et masques doivent faire exactement 64×64.')
    out=reference.convert('RGBA').copy(); prev=previous.convert('RGBA'); gen=generated.convert('RGBA')
    for cy in range(16):
        for cx in range(16):
            x,y=cx*4,cy*4
            typ=next(k for k in KINDS if ms[k].getpixel((x,y))==255)
            if typ == 'cuir':
                # One representative colour per source-grid cell, without resizing.
                colors = [gen.getpixel((xx,yy)) for yy in range(y,y+4) for xx in range(x,x+4)]
                opaque = [p[:3] for p in colors if p[3]>=128]
                color=closest(Counter(opaque).most_common(1)[0][0],palette) if opaque else closest(prev.getpixel((x,y))[:3],palette)
                pixel=(*color,255)
            elif typ == 'bandeau': pixel=(*band,255)
            elif typ == 'boucle': pixel=(*gold,255)
            elif typ in ('pages','contour'): continue
            elif aura_eligible and selected.getpixel((x,y))==255:
                # Keep an effect only when the model returns at least 8 opaque
                # pixels in the 4×4 cell. This is not a semantic quality check.
                count=sum(gen.getpixel((xx,yy))[3]>=128 for yy in range(y,y+4) for xx in range(x,x+4))
                pixel=(*aura_color,255) if count>=8 else (0,0,0,0)
            else: pixel=(0,0,0,0)
            for yy in range(y,y+4):
                for xx in range(x,x+4): out.putpixel((xx,yy),pixel)
    return out

def request(reference, previous, selected, description, seed, palette, band, gold, aura_color=None, key=None, opener=None):
    # Bitforge's official legacy /v2/inpaint: original as init_image; previous
    # output as the image being edited. Separate references are advisory, not
    # proof of semantic retention. No automatic POST retry on uncertainty.
    key = key or os.environ.get('PIXELLAB_API_KEY','')
    if not key: raise RuntimeError('PIXELLAB_API_KEY absent du serveur : aucun appel effectué.')
    if selected.size != (64,64): raise ValueError('Masque invalide')
    allcolors=list(dict.fromkeys([*palette,band,gold,*([aura_color] if aura_color else []),*[p[:3] for p in reference.convert('RGBA').getdata() if p[3]]]))
    palimg=Image.new('RGB',(len(allcolors),1));palimg.putdata(allcolors)
    payload={'description':description,'image_size':{'width':64,'height':64},
      'inpainting_image':image_payload(previous.convert('RGBA')), 'init_image':image_payload(reference.convert('RGBA')),
      'init_image_strength':300, 'mask_image':image_payload(selected.convert('RGB')),
      'color_image':image_payload(palimg), 'seed':int(seed), 'no_background':True}
    data=json.dumps(payload).encode('utf-8')
    req=urllib.request.Request('https://api.pixellab.ai/v2/inpaint', data=data,
        headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'}, method='POST')
    try:
        with (opener or urllib.request.urlopen)(req,timeout=180) as response:
            body=json.load(response)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'PixelLab HTTP {e.code} ; arrêt, aucune relance automatique. Vérifier le compte et l’historique avant de réessayer.') from None
    except (OSError, TimeoutError) as e:
        raise RuntimeError('Réponse PixelLab incertaine : arrêt sans relance. Vérifier le compte et l’historique avant de réessayer.') from None
    try:
        image=body['image']['base64']
        if image.startswith('data:'): image=image.split(',',1)[1]
        result=Image.open(io.BytesIO(base64.b64decode(image,validate=True))).convert('RGBA')
        if result.size != (64,64): raise ValueError('PixelLab a retourné une autre taille')
        return result
    except (KeyError,ValueError,TypeError) as e:
        raise RuntimeError('Réponse PixelLab non comprise ; vérifier l’historique avant toute relance.') from None
