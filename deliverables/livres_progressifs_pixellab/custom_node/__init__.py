"""ComfyUI nodes for sequential 64×64 book prototypes using PixelLab's API."""
import numpy as np
import torch
from PIL import Image
from . import engine

def to_tensor(image):
    return torch.from_numpy(np.asarray(image.convert('RGBA'),dtype=np.float32).copy()/255.0).unsqueeze(0)

def to_image(tensor):
    data=tensor.detach().cpu().numpy()
    if data.shape != (1,64,64,4): raise ValueError('Une seule image RGBA de 64×64 est attendue.')
    return Image.fromarray(np.clip(np.rint(data[0]*255),0,255).astype(np.uint8),'RGBA')

def to_mask(tensor):
    data=tensor.detach().cpu().numpy()
    if data.shape != (1,64,64): raise ValueError('Chaque masque doit être un MASK de 64×64.')
    return Image.fromarray(np.where(data[0]>=0.5,255,0).astype(np.uint8),'L')

class LivreBase:
    @classmethod
    def INPUT_TYPES(cls): return {'required':{}}
    RETURN_TYPES=('IMAGE',)
    FUNCTION='run'
    CATEGORY='DLB/Livres'
    def run(self): return (to_tensor(Image.open(engine.REFERENCE)),)

class LivreAutorisation:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'autoriser_appels_payants':('BOOLEAN',{'default':False})}}
    RETURN_TYPES=('DLB_AUTORISATION',)
    FUNCTION='run'
    CATEGORY='DLB/Livres'
    def run(self,autoriser_appels_payants): return (bool(autoriser_appels_payants),)

class LivreNiveauPixelLab:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{
          'original':('IMAGE',), 'niveau_precedent':('IMAGE',), 'autorisation':('DLB_AUTORISATION',),
          'masque_cuir':('MASK',), 'masque_bandeau':('MASK',), 'masque_boucle':('MASK',),
          'masque_pages':('MASK',), 'masque_contour':('MASK',), 'masque_fond':('MASK',),
          'enchantement':('STRING',{'default':''}), 'niveau':('INT',{'default':1,'min':1,'max':100}),
          'niveau_max':('INT',{'default':1,'min':1,'max':100}),
          'description':('STRING',{'default':'','multiline':True}),
          'couleur_fond':('STRING',{'default':'#684020'}), 'detail_1':('STRING',{'default':'#332211'}),
          'detail_2':('STRING',{'default':'#aa7733'}), 'bandeau':('STRING',{'default':'#662222'}),
          'aura':('STRING',{'default':'#ddddee'}),
          'effets':(['aucun','positions_3_4_5','dernier'],),
          'graine':('INT',{'default':0,'min':0,'max':2147483647})}}
    RETURN_TYPES=('IMAGE',)
    FUNCTION='run'
    CATEGORY='DLB/Livres'
    def run(self,original,niveau_precedent,autorisation,masque_cuir,masque_bandeau,masque_boucle,masque_pages,masque_contour,masque_fond,enchantement,niveau,niveau_max,description,couleur_fond,detail_1,detail_2,bandeau,aura,effets,graine):
        if not autorisation: raise RuntimeError('Appels PixelLab payants désactivés : autorisation sur OFF. Aucun appel effectué.')
        if not 1<=niveau<=niveau_max: raise ValueError('Niveau en dehors de la plage déclarée.')
        ref=to_image(original); prev=to_image(niveau_precedent); expected=Image.open(engine.REFERENCE).convert('RGBA')
        if ref.tobytes()!=expected.tobytes(): raise ValueError('La référence ne correspond pas aux masques fournis.')
        ms=engine.validate_masks(dict(zip(engine.KINDS,map(to_mask,(masque_cuir,masque_bandeau,masque_boucle,masque_pages,masque_contour,masque_fond)))))
        selected,allow=engine.mask_for_level(ms,niveau,niveau_max,effets)
        palette=[engine.hex_color(x) for x in (couleur_fond,detail_1,detail_2)]
        if len(set(palette))!=3: raise ValueError('Trois couleurs distinctes sont nécessaires pour la couverture.')
        band=engine.hex_color(bandeau);gold=engine.hex_color('#D3A216'); glow=engine.hex_color(aura)
        forbidden={*palette,band,gold,*[p[:3] for p in ref.getdata() if p[3]]}
        if allow and glow in forbidden: raise ValueError('La couleur d’aura coïncide avec celle du livre.')
        rendered=engine.request(ref,prev,selected,description,graine,palette,band,gold,glow if allow else None)
        return (to_tensor(engine.compose(ref,prev,rendered,ms,selected,palette,band,gold,glow,allow)),)

NODE_CLASS_MAPPINGS={'DLBLivreBase':LivreBase,'DLBLivreAutorisation':LivreAutorisation,'DLBLivreNiveauPixelLab':LivreNiveauPixelLab}
NODE_DISPLAY_NAME_MAPPINGS={'DLBLivreBase':'DLB — Livre original 64×64','DLBLivreAutorisation':'DLB — Autoriser les appels payants','DLBLivreNiveauPixelLab':'DLB — PixelLab : un niveau progressif'}
