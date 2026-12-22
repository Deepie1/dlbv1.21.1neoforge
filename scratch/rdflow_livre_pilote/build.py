#!/usr/bin/env python3
"""Assemble a single RD Flow I + flat placements + affine composition test."""
import copy,json,uuid,shutil,subprocess,base64
from pathlib import Path
from PIL import Image
import numpy as np
out=Path('deliverables/rdflow_livre_pilote');out.mkdir(parents=True,exist_ok=True)
src=Path('deliverables/livres_miasma_progression')
ref=np.array(Image.open(src/'reference_livre.png').convert('RGBA'))
cover=np.array(Image.open(src/'masque_couverture_complete.png').convert('L'))>127
band=np.array(Image.open(src/'masque_bandeau_complet.png').convert('L'))>127
clasp=np.array(Image.open(src/'masque_boucle.png').convert('L'))>127
pages=np.array(Image.open(src/'masque_pages_protegees_maskeditor.png').getchannel('A'))<128
allowed=cover&~band&~clasp&~pages&(ref[:,:,3]>0)
Image.fromarray((allowed*255).astype('uint8')).save(out/'masque_autorise_livre_64.png')
shutil.copyfile(src/'reference_livre.png',out/'reference_livre_64.png')
shutil.copyfile('deliverables/couverture_reference_aplatie/couverture_aplatie_approximation_complete.png',out/'couverture_aplatie_64_estimee.png')
pilot=json.loads(Path('deliverables/rd_flow_64_pilote/pilote_rd_flow_64_seed_1002.json').read_text()); pn={n['id']:n for n in pilot['nodes']}
old=json.loads(Path('scratch/miasme_reanalyse_inputs/deep_lucky_block_livres_enchantes666.json').read_text()); on={n['id']:n for n in old['nodes']}
bp=json.loads(base64.b64decode(subprocess.check_output(['gh','api','repos/Comfy-Org/ComfyUI/contents/blueprints/Brightness%20and%20Contrast.json?ref=ef507153a6b96c22e0ba98ceec824682c61d70fb','--jq','.content'])))
shader_template=next(n for sg in bp['definitions']['subgraphs'] for n in sg['nodes'] if n['type']=='GLSLShader')
shader=Path('scratch/rdflow_livre_pilote/projection.frag').read_text()
nodes={}; links=[]
def node(template,id,title,pos):
 n=copy.deepcopy(template);n.update(id=id,title=title,pos=pos,order=id-1,mode=0)
 for i in n.get('inputs',[]):i['link']=None
 for o in n.get('outputs',[]):o['links']=[]
 nodes[id]=n;return id
def link(a,ss,b,ds):
 x=nodes[a]['outputs'][ss];y=nodes[b]['inputs'][ds];assert x['type']==y['type'] and y.get('link') is None
 i=len(links)+1;x['links'].append(i);y['link']=i;links.append([i,a,ss,b,ds,x['type']])
def load(i,name,title,pos):
 node(on[2],i,title,pos);nodes[i]['widgets_values']=[name,'image'];nodes[i]['widgets_values_named']={'image':name,'upload':'image'}
def save(i,title,prefix,pos):
 node(pn[4],i,title,pos);nodes[i]['widgets_values']=[prefix];nodes[i]['widgets_values_named']={'filename_prefix':prefix}
node(pn[1],1,'À LIRE : test unique Miasme I',[-1100,-700]);nodes[1]['widgets_values']=['Miasme I : une génération RD Flow 64 seed 1002, deux placements du même sprite, projection approximative et masque pré-calculé. Charge les 3 PNG du ZIP. Vérifie présence RD Flow 64 et GLSL Shader expérimental ainsi que le coût Cloud avant de lancer. Le livre original est conservé hors sprites et ombres ; le masque protège pages, bande et boucle. Cette projection est à contrôler visuellement. Aucun rendu IA/GPU n’a été testé.'];nodes[1]['widgets_values_named']={'text':nodes[1]['widgets_values'][0]}
load(2,'reference_livre_64.png','1 — Charger le livre original 64×64',[-1050,-350])
load(3,'couverture_aplatie_64_estimee.png','2 — Charger la vraie couverture à plat (zones cachées estimées)',[-1050,80])
load(4,'masque_autorise_livre_64.png','3 — Charger le masque de protection préparé',[-1050,510])
node(on[1088],5,'Restaurer la transparence originale du livre',[-620,-290]);link(2,0,5,0);link(2,1,5,1)
node(pn[2],6,'RD Flow 64 Loader — officiel',[-650,900])
node(pn[3],7,'Sprite unique Miasme I — seed 1002 fixe',[-170,900]);link(6,0,7,0)
node(shader_template,8,'Placement à plat + projection sur original — expérimental',[450,-40]);s=nodes[8];s['size']=[650,650]
s['inputs']=[{'label':f'image{k}','name':f'images.image{k}','type':'IMAGE','link':None,**({'shape':7} if k else {})} for k in range(5)]+[{'name':'fragment_shader','type':'STRING','widget':{'name':'fragment_shader'},'link':None},{'name':'size_mode','type':'COMFY_DYNAMICCOMBO_V3','widget':{'name':'size_mode'},'link':None}]
s['widgets_values']=[shader,'from_input'];s.pop('widgets_values_named',None)
link(5,0,8,0);link(7,3,8,1);link(3,0,8,2);link(4,0,8,3)
save(9,'A — Sauver sprite RD Flow natif 64','miasme_I/01_sprite_rdflow64', [650,950]);link(7,3,9,0)
save(10,'B — Sauver couverture décorée à plat 64','miasme_I/02_couverture_a_plat_64',[1250,320]);link(8,1,10,0)
save(11,'C — Sauver livre final 64×64','miasme_I/03_livre_final_64',[1250,-270]);link(8,0,11,0)
node(pn[5],12,'Aperçu ×4 nearest sans lissage',[1230,30]);link(8,0,12,0)
save(13,'D — Sauver aperçu livre ×4 256×256','miasme_I/04_apercu_livre_x4',[1750,30]);link(12,0,13,0)
for i in range(1,len(nodes)+1):assert nodes[i]['order']==i-1
for lid,a,ss,b,ds,t in links:
 assert a<b and nodes[a]['outputs'][ss]['type']==t==nodes[b]['inputs'][ds]['type'] and nodes[b]['inputs'][ds]['link']==lid
w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow-miasme-I-mask-shader-2026-11-28')),'revision':0,'last_node_id':max(nodes),'last_link_id':len(links),'nodes':list(nodes.values()),'links':links,'groups':[],'config':{},'extra':{'ds':{'scale':.60,'offset':[1200,500]}},'version':0.4}
(out/'miasme_I_rdflow64_complet.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('PASS build',len(nodes),'nodes',len(links),'links; allowed',int(allowed.sum()),'pixels')
