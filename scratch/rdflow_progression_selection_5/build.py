import copy,json,re,collections,heapq,hashlib,csv,io,zipfile,os
from pathlib import Path
root=Path(os.environ.get('RDFLOW_PROGRESSION_ROOT','/tmp/prog5'));inp=root/'source';out=root/'result';out.mkdir(exist_ok=True)
original=json.loads((inp/'rdflow_selection_5_corriges.json').read_text());w=copy.deepcopy(original);ns={n['id']:n for n in w['nodes']};links={l[0]:l for l in w['links']}
centers=[(4,9),(59,9),(4,19),(59,19),(4,46),(59,46),(4,57),(59,57),(14,4),(49,4)]
config={
 2:{'name':'sandpile_critical','colors':['#F0DDB1','#E5C687','#CCA15F'],'mark':'#815426','shape':'dunes en escalier','formula':'((abs(d.y)<=1 && abs(d.x)<=3) || (d.y==2 && d.x>=0 && d.x<=2))'},
 8:{'name':'horizon_gate','colors':['#252550','#3D3778','#603F92'],'mark':'#E8C9FF','shape':'éclats dimensionnels violets','formula':'((abs(d.x)<=1 && abs(d.y)<=3) || (abs(d.y)<=1 && abs(d.x)<=3))'},
 23:{'name':'giant_slayer','colors':['#523B30','#76523C','#A67245'],'mark':'#F0D0A0','shape':'entailles de terre','formula':'(abs(d.x+d.y/2)<=1 && abs(d.y)<=3)'},
 24:{'name':'titan_slayer','colors':['#353553','#514977','#786A9C'],'mark':'#E0DBF9','shape':'fissures de pierre anguleuses','formula':'((d.y>=-3 && d.y<=0 && abs(d.x+d.y)<=1) || (d.y>=1 && d.y<=3 && abs(d.x-(d.y-1))<=1))'},
 26:{'name':'extension','colors':['#15354C','#1A506B','#1B7086'],'mark':'#A9EFF4','shape':'flèches de portée cyan','formula':'((abs(d.y)<=1 && d.x>=-3 && d.x<=2) || (d.x>=0 && d.x<=3 && abs(d.y)==3-d.x))'}}
def color3(h):return [int(h[k:k+2],16) for k in (1,3,5)]
def mixcolor(a,b,t):return '#'+''.join(f'{round(x*(1-t)+y*t):02X}' for x,y in zip(color3(a),color3(b)))
def palette(colors,level,total):
 if total==3:return colors[level-1]
 t=(level-1)/(total-1);return mixcolor(colors[0],colors[1],t*2) if t<=0.5 else mixcolor(colors[1],colors[2],(t-.5)*2)
def prev(n,k):
 x=next(x for x in n.get('inputs',[]) if x['name']==k);return ns[links[x['link']][1]] if x.get('link') is not None else None
def setshader(n,code):
 n['widgets_values'][0]=code
 if n.get('widgets_values_named') is not None:n['widgets_values_named']['fragment_shader']=code
def markblock(i,level,total):
 count=level*2 if total==3 else level;rgb=[x/255 for x in color3(config[i]['mark'])]
 lines=['{ ivec2 pMark=ivec2(floor(mapflat(vec2(xy)+vec2(0.5)))); bool engraved=false;']
 for cx,cy in centers[:count]:lines.append(f'  {{ ivec2 d=pMark-ivec2({cx},{cy}); if {config[i]["formula"]} engraved=true; }}')
 lines.append(f'  if(engraved)orig.rgb=mix(orig.rgb,vec3({rgb[0]:.6f},{rgb[1]:.6f},{rgb[2]:.6f}),0.90);')
 lines.append(' }')
 return '\n'.join(lines),count
saves=sorted((n for n in w['nodes'] if n['type']=='SaveImage'),key=lambda n:(int(n['title'][:3]),int(re.search(r'niveau (\d+)',n['title'])[1])))
counts=collections.Counter(int(n['title'][:3]) for n in saves);assert counts=={2:3,8:3,23:10,24:10,26:10}
old_colors=set();rows=[];changed_nodes=set();nextnode=w['last_node_id'];seen_cover_levels={}
for s in saves:
 i=int(s['title'][:3]);level=int(re.search(r'niveau (\d+)',s['title'])[1]);total=counts[i];f=prev(s,'images');book=prev(f,'images.image0');oldcover=prev(book,'ints.u_int0');old_colors.add(oldcover['id']);value=palette(config[i]['colors'],level,total);ivalue=int(value[1:],16);block,nmarks=markblock(i,level,total)
 nextnode+=1;c=copy.deepcopy(oldcover);c['id']=nextnode;c['title']=f'{i:03d} — niveau {level:02d} — couleur couverture (modifiable)';c['pos']=[book['pos'][0]-390,book['pos'][1]+30];c['widgets_values'][0]=ivalue
 if c.get('widgets_values_named') is not None:c['widgets_values_named']['value']=ivalue
 for o in c.get('outputs',[]):o['links']=[]
 w['nodes'].append(c);ns[c['id']]=c
 # Keep each cover setting wired to both the artwork and the active aura's color-contrast adjustment.
 inpnode=next(x for x in book['inputs'] if x['name']=='ints.u_int0');link=links[inpnode['link']];assert link[1]==oldcover['id'];link[1]=c['id']
 for x in f.get('inputs',[]):
  if x['name']=='ints.u_int1' and x.get('link') is not None:
   link=links[x['link']];assert link[1]==oldcover['id'];link[1]=c['id']
 seen_cover_levels[(i,level)]=c['id']
 code=book['widgets_values'][0];needle='if(mask.r>0.5){if(u_int0!=16777216)orig.rgb=colorInt(u_int0);orig.rgb=mix(orig.rgb,motif.rgb,motif.a);}'
 assert code.count(needle)==1;replacement='if(mask.r>0.5){if(u_int0!=16777216)orig.rgb=colorInt(u_int0);\n '+block+'\n orig.rgb=mix(orig.rgb,motif.rgb,motif.a);}'
 code=code.replace(needle,replacement)
 code,n=re.subn(r'o\.rgb=clamp\(o\.rgb\*[0-9.]+,0\.0,1\.0\);','o.rgb=clamp(o.rgb*1.00000,0.0,1.0);',code);assert n==1
 # Preserve the original shadow condition, including all affected areas; only hold its strength constant across levels.
 code,n=re.subn(r'(float castShadow=\(mask\.r>0\.5&&motif\.a<0\.5&&shadow\.a>0\.5\)\?)[0-9.]+(:0\.0;)',r'\g<1>0.13000\2',code);assert n==1
 setshader(book,code);changed_nodes.add(book['id'])
 fcode=f['widgets_values'][0];fcode,n=re.subn(r'(result\.rgb\*=1\.0-masks\.g\*)[0-9.]+;',r'\g<1>0.55000;',fcode);assert n==1
 setshader(f,fcode);changed_nodes.add(f['id'])
 s['widgets_values'][0]=s['widgets_values'][0].replace('rdflow_selection_5_corriges/','rdflow_selection_5_progression/');
 if s.get('widgets_values_named') is not None:s['widgets_values_named']['filename_prefix']=s['widgets_values'][0]
 changed_nodes.add(s['id'])
 rows.append({'index':f'{i:03d}','enchantement':config[i]['name'],'niveau':level,'maximum':total,'couverture':value,'couleur_gravure':config[i]['mark'],'forme':config[i]['shape'],'marques_max':nmarks,'bandeau':'#E86B18' if i==2 else ('#CAE8EE' if i==26 else 'inchangé'),'ombre_masque':'0.55','ombre_motif':'0.13'})
assert len(rows)==36 and len(seen_cover_levels)==36
# No old shared cover colors remain in the modified graph; rebuilding output lists prevents dangling links.
assert all(l[1] not in old_colors for l in w['links']);w['nodes']=[n for n in w['nodes'] if n['id'] not in old_colors]
ns={n['id']:n for n in w['nodes']}
for n in w['nodes']:
 for o in n.get('outputs',[]):o['links']=[]
for lid,a,sa,b,sb,t in w['links']:ns[a]['outputs'][sa]['links'].append(lid)
# Topological order retained after inserting adjustable controls.
indeg={i:0 for i in ns};children=collections.defaultdict(list)
for lid,a,sa,b,sb,t in w['links']:indeg[b]+=1;children[a].append(b)
heap=[i for i,d in indeg.items() if d==0];heapq.heapify(heap);order=[]
while heap:
 i=heapq.heappop(heap);order.append(i)
 for b in children[i]:
  indeg[b]-=1
  if indeg[b]==0:heapq.heappush(heap,b)
assert len(order)==len(ns)
for orderno,i in enumerate(order):ns[i]['order']=orderno
w['nodes'].sort(key=lambda n:n['id']);w['last_node_id']=max(ns)
for g in w['groups']:
 x,y,width,height=g['bounding'];g['bounding']=[x-400,y,width+400,height]
note=next(n for n in w['nodes'] if n['type']=='Note');txt=('5 enchantements, 36 PNG. Progression de couverture par niveau : couleur + marques visibles thématiques, sous le motif. Ombres fixes à tous les niveaux, conservées également sur le ruban. Dans les trois LoadImage, charger reference_livre_64.png, masques_livre_couverture_bande_boucle.png et masques_pages_ombres_aura.png. Sandpile conserve son bandeau orange ; Giant et Titan ont des motifs séparés et des X rouges non teintés. Les petits générateurs secondaires peuvent consommer des crédits sans être visibles. Aucun rendu RD/GPU ou test Cloud effectué ; tester d’abord quelques niveaux.')
note['title']='À LIRE — progression de couverture, 5 enchantements';note['widgets_values'][0]=txt
if note.get('widgets_values_named') is not None:note['widgets_values_named']['text']=txt
# Validate links in both directions, exact counts, aura setting, cover controls, constant shadow and preservation.
ls={l[0]:l for l in w['links']};assert len(ls)==len(w['links'])
for lid,a,sa,b,sb,t in w['links']:
 assert a in ns and b in ns and ns[a]['outputs'][sa]['type']==t and ns[b]['inputs'][sb]['type']==t
 assert ns[b]['inputs'][sb]['link']==lid and lid in ns[a]['outputs'][sa]['links']
for n in w['nodes']:
 for j,x in enumerate(n.get('inputs',[])):
  if x.get('link') is not None:assert ls[x['link']][3:5]==[n['id'],j]
 for j,x in enumerate(n.get('outputs',[])):
  for link in x.get('links',[]) or []:assert ls[link][1:3]==[n['id'],j]
prev_orig={n['id']:n for n in original['nodes']}
for n in w['nodes']:
 if n['type']=='GLSLShader' and n['id'] not in changed_nodes:assert n['widgets_values']==prev_orig[n['id']]['widgets_values']
 if n['type']=='RDFlow64Generate':assert n['widgets_values']==prev_orig[n['id']]['widgets_values']
for i,total in counts.items():
 rr=[r for r in rows if int(r['index'])==i];assert len({r['couverture'] for r in rr})==total and len({r['marques_max'] for r in rr})==total
for s in saves:
 i=int(s['title'][:3]);level=int(re.search(r'niveau (\d+)',s['title'])[1]);f=prev(s,'images');book=prev(f,'images.image0');assert prev(book,'ints.u_int0')['id']==seen_cover_levels[(i,level)]
 assert 'masks.g*0.55000' in f['widgets_values'][0] and '?0.13000:0.0' in book['widgets_values'][0] and 'o.rgb*1.00000' in book['widgets_values'][0]
 old=prev_orig[f['id']]['widgets_values'][0];assert re.search(r'if\((\d+)>0 && bookAlpha',old)[1]==re.search(r'if\((\d+)>0 && bookAlpha',f['widgets_values'][0])[1]
 if i in (23,24):assert prev(book,'ints.u_int4')['widgets_values'][0]==16777216
 if i==2:assert prev(book,'ints.u_int1')['widgets_values'][0]==0xE86B18
 if i==26:assert prev(book,'ints.u_int1')['widgets_values'][0]==0xCAE8EE
 for x in f.get('inputs',[]):
  if x['name']=='ints.u_int1' and x.get('link') is not None:assert prev(f,'ints.u_int1')['id']==seen_cover_levels[(i,level)]
# Every effective node remains an ancestor of a SaveImage (except Note).
visited=set()
def walk(id):
 if id in visited:return
 visited.add(id)
 for x in ns[id].get('inputs',[]):
  if x.get('link') is not None:walk(ls[x['link']][1])
for s in saves:walk(s['id'])
assert all(n['type']=='Note' or n['id'] in visited for n in w['nodes'])
file=out/'rdflow_selection_5_progression.json';file.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n');assert json.loads(file.read_text())==w
buf=io.StringIO(newline='');wr=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n');wr.writeheader();wr.writerows(rows);(out/'PROGRESSION_36.csv').write_text(buf.getvalue())
readme='''# Progression de couverture — 5 enchantements

Importer `rdflow_selection_5_progression.json`, qui contient uniquement Sandpile Critical, Horizon Gate, Giant Slayer, Titan Slayer et Extension : **36 niveaux** au total.

Le workflow précédent utilisait une seule couleur de couverture par enchantement et augmentait les ombres avec les niveaux. Cette version donne à chaque niveau **sa propre couleur réglable et des marques de couverture progressives liées à son thème**, derrière le motif principal :

- **Sandpile Critical** : sable beige vers ocre doré, 2/4/6 marques de dunes ; bandeau orange conservé.
- **Horizon Gate** : bleu nuit vers violet dimensionnel, 2/4/6 éclats ; portail ovale, brume et crâne cornu conservés.
- **Giant Slayer** : terre brune vers bronze, une entaille de terre supplémentaire par niveau ; tête de géant et X rouge foncé conservés.
- **Titan Slayer** : pierre violacée vers ardoise claire, une fissure anguleuse supplémentaire par niveau ; tête de titan et X rouge foncé conservés.
- **Extension** : bleu acier vers bleu-cyan, une marque de portée supplémentaire par niveau ; épée et flèche d’extension conservées.

Les marques sont placées sur les parties de couverture et **sous le motif** : elles ne dessinent ni sur le ruban ni par-dessus le crâne ou les yeux. Elles restent soumises au masque et peuvent être partiellement masquées par le motif généré. `PROGRESSION_36.csv` détaille les couleurs nominales et les nombres de marques pour chaque niveau ; les couleurs finales dépendent des ombres et du rendu.

L’intensité de l’ombre du livre est maintenant **fixe** à tous les niveaux : l’ombre reste active, y compris sur le ruban et les autres zones concernées. L’ombre portée du motif est également constante, et la luminosité du motif ne varie plus artificiellement avec le niveau. Les auras et leurs niveaux d’activation restent ceux du workflow précédent. Les générateurs et leurs prompts sont inchangés.

## Avant lancement

Dans les trois nœuds LoadImage, charger les images du dossier `ressources` : `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. Les nœuds RD Flow 64 et GLSL Shader doivent être disponibles. Vérifier les coûts avant de lancer les 36 sorties ; les générateurs secondaires peuvent aussi consommer des crédits sans être visibles.

Les graphes et les shaders ont été contrôlés statiquement ; aucun rendu RD Flow, GPU, Cloud ni test en jeu n’a été exécuté. La visibilité des détails et le contraste réel restent à vérifier sur des images générées.
'''
(out/'LISEZ-MOI.md').write_text(readme)
zipname=out/'rdflow_selection_5_progression_avec_ressources.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,data in [(file.name,file.read_bytes()),('LISEZ-MOI.md',readme.encode()),('PROGRESSION_36.csv',buf.getvalue().encode())]+[('ressources/'+p.name,p.read_bytes()) for p in sorted((inp/'ressources').glob('*.png'))]:
  zi=zipfile.ZipInfo(name,(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,data,compresslevel=9)
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None and z.read(file.name)==file.read_bytes()
print('PASS nodes',len(ns),'links',len(w['links']),'unique level colors',len(rows),'rows',dict(counts))
print('JSON sha256',hashlib.sha256(file.read_bytes()).hexdigest(),'ZIP',zipname.stat().st_size)
