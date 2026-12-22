#!/usr/bin/env python3
"""Minimal real RD Flow 64 pilot; no image/mask conditioning claimed."""
import json,copy,uuid,base64,subprocess
from pathlib import Path
raw=subprocess.check_output(['gh','api','repos/Retro-Diffusion/rd-flow-64/contents/workflows/rd-flow-64.json?ref=5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b','--jq','.content'])
up=json.loads(base64.b64decode(raw));u={x['type']:x for x in up['nodes']}
old=json.loads(Path('deliverables/couverture_reference_aplatie/pilote_reference_aplatie_NIVEAU_I.json').read_text());o={x['id']:x for x in old['nodes']}
nodes={};links=[]

def node(template,i,title,pos):
 x=copy.deepcopy(template);x.update(id=i,title=title,pos=list(pos),order=i-1,mode=0)
 for inp in x.get('inputs',[]):inp['link']=None
 for out in x.get('outputs',[]):out['links']=[]
 nodes[i]=x;return i

def connect(a,ss,b,ds):
 typ=nodes[a]['outputs'][ss]['type'];assert typ==nodes[b]['inputs'][ds]['type'] and nodes[b]['inputs'][ds]['link'] is None
 j=len(links)+1;links.append([j,a,ss,b,ds,typ]);nodes[a]['outputs'][ss]['links'].append(j);nodes[b]['inputs'][ds]['link']=j

note=node(o[1],1,'À LIRE — essai RD Flow 64, pas le workflow final',[-700,-250])
text=('PILOTE RD FLOW 64 : 1 image générée nativement en 64×64, graine 1002 fixe, plus une copie d’aperçu ×4 sans lissage. '
'Le modèle officiel reçoit uniquement du texte : la couverture à plat n’est pas fournie au modèle, il ne fait ni img2img, ni inpainting, ni ControlNet. '
'Le résultat est un motif isolé expérimental, pas un livre final, et ne garantit ni dessin reconnaissable ni progression I–III. '
'Vérifier la disponibilité des deux nœuds RD Flow 64 et le coût Cloud avant exécution ; aucun rendu GPU testé.')
nodes[note]['widgets_values']=[text];nodes[note]['widgets_values_named']={'text':text}
loader=node(u['RDFlow64Loader'],2,'RD Flow 64 Loader — officiel',[0,0]);nodes[loader]['widgets_values']=['auto','auto','auto','']
gen=node(u['RDFlow64Generate'],3,'RD Flow 64 Generate — seed 1002 fixe, natif 64×64',[500,0]);nodes[gen]['inputs']=[{'name':'rd_flow_64','type':'RDFLOW64','link':None}]
# The pinned official example predates its current fourth RGBA output; names and
# types here come from RDFlow64Generate.RETURN_TYPES / RETURN_NAMES in code.
nodes[gen]['outputs']=[{'name':'image','type':'IMAGE','links':[]},{'name':'mask','type':'MASK','links':[]},{'name':'palette','type':'STRING','links':[]},{'name':'rgba','type':'IMAGE','links':[]}]
caption=("A single diseased wart made as a carefully designed pixel art game asset, isolated on a transparent background. "
"The wart is an organic raised growth with several unequal, rounded lobes that merge into one continuous and recognizable silhouette. "
"The main material is dull yellow green, with olive midtones, dark recessed creases between the lobes, and a few restrained pale yellow highlights. "
"Its shape is asymmetrical and slightly flattened, as if it belongs on the leather surface of an old enchanted book. "
"Leave generous transparent space around the connected form. The outer contour is deliberately stepped and clearly readable. "
"Inside, use coherent clusters of pixels to show thickness and overlap; place a few small one-pixel accents only where they reinforce the structure. "
"The sprite has a limited, harmonious palette and consistent lighting from the upper left. It is not a flat letter, a geometric icon, a noisy texture, "
"a book, a logo, or a collection of disconnected dots. The image is a single self-contained sprite and has no text or border.")
assert 120<=len(caption.split())<=200
# scale=1 preserves the native image; control_after_generate fixed, one seed.
nodes[gen]['widgets_values']=[caption,1002,'fixed',1,'transparent',16,4.0,1,'']
connect(loader,0,gen,0)
save=node(o[14],4,'SAUVER — motif 64×64 natif (pas un livre final)',[1050,-80]);nodes[save]['widgets_values']=['rdflow64_test/motif_I_natif_64'];nodes[save]['widgets_values_named']={'filename_prefix':'rdflow64_test/motif_I_natif_64'};connect(gen,3,save,0)
scale=node(o[5],5,'APERÇU ×4 — nearest, ne crée pas de détails',[1050,320]);nodes[scale]['widgets_values']=['nearest-exact',256,256,'disabled'];nodes[scale]['widgets_values_named']={'upscale_method':'nearest-exact','width':256,'height':256,'crop':'disabled'};connect(gen,3,scale,0)
preview=node(o[14],6,'SAUVER — aperçu 256×256 ×4',[1650,320]);nodes[preview]['widgets_values']=['rdflow64_test/apercu_motif_I_x4'];nodes[preview]['widgets_values_named']={'filename_prefix':'rdflow64_test/apercu_motif_I_x4'};connect(scale,0,preview,0)
assert len(nodes)==6 and len(links)==4
for j,s,ss,d,ds,t in links:assert nodes[s]['outputs'][ss]['type']==t==nodes[d]['inputs'][ds]['type'] and nodes[s]['order']<nodes[d]['order']
w={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,'rdflow64-1002-single-motif-not-final-2026-11-28')),'revision':0,'last_node_id':6,'last_link_id':4,'nodes':[nodes[i] for i in nodes],'links':links,'groups':[],'config':{},'extra':{'ds':{'scale':.7,'offset':[700,300]}},'version':0.4}
out=Path('deliverables/rd_flow_64_pilote/pilote_rd_flow_64_seed_1002.json');out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
print('PASS 1 RDFlow64Generate: fixed seed=1002, batch=1, scale=1, two saves of same sample (64 native & 256 nearest). Prompt words:',len(caption.split()))
