#!/usr/bin/env python3
"""Review lots 9-10, preserving shared families, without running RD or GPU."""
from pathlib import Path
import contextlib,io,runpy,json,csv,re,collections,shutil,zipfile
from designs import DESIGNS,COLORS,AURAS,OLD_MOTIFS,OLD_AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source');root=Path('deliverables');out=root/'rdflow_lots_09_10_revue_complete';out.mkdir(parents=True,exist_ok=True)
files=sorted([*src.glob('lot_09/*.json'),*src.glob('lot_10/*.json')]);wfs={str(p):json.loads(p.read_text()) for p in files}
families=((263,264),(285,286),(287,288),(297,298))
canon=lambda i:{264:263,286:285,288:287,298:297}.get(i,i)
assert len(files)==4 and set(inv)==set(range(241,301)) and set(DESIGNS)=={canon(i) for i in inv}
assert set(AURAS)=={i for i,e in inv.items() if e['aura']}
for f in families:assert len({inv[i]['main'] for i in f})==1 and len({inv[i]['minor'] for i in f})==1
FAMILY_CHOICES={
264:('Le même poing et la même pierre que Brise-Roche forment la base ; le palier diamant garde ses couleurs, dimensions et son aura cristalline.', 'Le nombre de blocs et l’éclat diamant ne sont pas dessinés sur la base commune.'),
286:('La même botte et la même plume que Légèreté Basique forment la base, avec les couleurs, dimensions et l’aura de plané du palier supérieur.', 'La commande d’accroupissement et les différences exactes de dégâts ne sont pas dessinées.'),
288:('La même botte et la même traînée que Vélocité Instable forment la base, avec couleurs, dimensions et sillage propres.', 'Le bonus de sprint de ce palier ne se lit pas sur la base commune.'),
298:('La même botte et le même nuage que Pieds Malodorants forment la base, avec couleurs, dimensions et vapeur plus ample propres.', 'Poison II, Lenteur et les rayons ne sont pas explicités sur la base commune.'),
} 
lang=json.loads(Path('src/main/resources/assets/deep_lucky_block/lang/fr_fr.json').read_text())
# Static source observations supplement the language text and are not runtime tests.
CODE_NOTES={
246:'La description annonce cinq charges à +8 % ; le handler plafonne les charges au niveau de l’enchantement et applique +7 % par charge, avec une durée de 90 ticks. Aucun comportement en jeu n’a été vérifié.',
251:'Le handler retire les blocs d’eau dans une zone puis ne soigne qu’une fois par passage si au moins un bloc a été retiré ; ce n’est pas un soin séparé par bloc.',
253:'Le contrôle du type de dégâts « teleport » se trouve dans le traitement offensif, après une exigence de source vivante ; son efficacité contre les dégâts de perle reçus mérite un test en jeu.',
260:'La description annonce +1,5 bloc de portée par niveau ; EquipmentExpansionHandler applique +0,75 bloc de portée aux entités et +0,5 aux blocs, tandis que le handler ajoute bien 1,5 dégât par niveau.',
263:'Le minage groupé est déclenché lors de la destruction d’un bloc étiqueté minable à la pioche, main vide ; le symbole ne montre ni ce tag ni les six blocs.',
264:'Le même mécanisme de destruction à main vide utilise une limite de 16 blocs et ajoute des particules lumineuses ; le motif est partagé avec Brise-Roche.',
266:'Le renvoi et l’embrasement du handler demandent notamment un coup supérieur à 5 % des PV maximaux et une source vivante.',
271:'Le handler ajoute +8 % de vitesse de sprint par niveau et, à l’impact, des dégâts de feu aux monstres proches ; la description annonce +12 % de dégâts et de vitesse. Le comportement effectif reste à tester.',
280:'Le handler soigne chaque seconde sans rechercher de feu de camp ; il émet néanmoins périodiquement une particule de fumée de feu de camp.',
286:'En chute contrôlée sans accroupissement, la physique remet la distance de chute à zéro ; le traitement de dégâts résiduels applique en outre une réduction de 30 % par niveau. Il ne faut pas déduire une immunité dans toutes les situations du seul prompt.',
290:'Le handler réduit d’abord le montant de chute et cherche à laisser 2 PV, mais ne remonte pas une vie déjà inférieure à 2 PV ; d’autres modificateurs peuvent encore intervenir.',
295:'Le bonus de sprint du handler commence à 270 points d’air, pas seulement à la réserve strictement pleine ; la nage accélérée consomme aussi de l’air dans la branche correspondante.',
}

def clean(s):return re.sub(r'§.', '', s).replace('• ','',1)
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
def caption(layout):
 return ('Single flat Minecraft inventory pixel-art icon on a transparent 64 by 64 canvas. '+layout+' '
 'Design as if on a 16 by 16 grid with chunky square-stepped 4 by 4 pixel blocks; important strokes and tool shafts are at least two grid cells thick. '
 'The listed shapes occupy most of the canvas, with a clear margin and no cropped tips. Use clear simple material colors, a thick dark outline and at most one simple highlight per object. '
 'Keep objects distinct even when they touch. Draw only the listed shapes. No scene, extra object, decorative dots, frame, labels, tiny textures, smooth gradients, blur or antialiasing.')
def aura_caption(i):
 colors,shape,_=AURAS[i]
 return ('Create one 64 by 64 Minecraft-like pixel-art magical energy effect on a transparent canvas around the empty silhouette of an isometric closed book; do not draw the book. '
 +shape+' Palette: '+colors+'. Place energy outside the empty central book area. Use square-stepped pixels and irregular natural silhouettes with transparent gaps; let wisps and particles fade by alpha toward the outside, leaving a fully transparent margin before every canvas edge. '
 'No opaque background, hard square frame, solid ring, blur, labels, extra emblem, creature, weapon or book. The output is energy, not an icon.')
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
# Widen only existing active radius-limited shaders at low tiers. Their source alpha,
# monotonic level activation, shadow code, blue masks, contrast and edge fade remain.
def enlarge(code):
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',code);assert m
 r=int(m[1]);
 if not r:return code,0
 if 'int distanceBook(' not in code:return code,0 # preserve any already-unbounded shader
 nr=max(5,r)
 if nr==r:return code,0
 changes=[(f'if(d<={r} && d<best',f'if(d<={nr} && d<best'),(f'if(dist>0 && dist<={r} &&',f'if(dist>0 && dist<={nr} &&'),(f'float reach=float({r}+1-dist)/float({r}+1);',f'float reach=float({nr}+1-dist)/float({nr}+1);')]
 for a,b in changes:
  assert code.count(a)==1,(r,a);code=code.replace(a,b)
 return code,1
main_nodes={e['main']:canon(i) for i,e in inv.items()};assert len(main_nodes)==56
aura_nodes={e['auranode']:i for i,e in inv.items() if e['aura']};assert len(aura_nodes)==47
band_nodes={};oldprompt={};oldaura={}
for i,e in inv.items():
 f,g=e['main'];w=wfs[f];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};oldprompt[i]=ns[g]['widgets_values'][0]
 if i in AURAS:oldaura[i]=ns[e['auranode'][1]]['widgets_values'][0]
 if i in COLORS:
  sv=next(n for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3])==i);b=prev(prev(sv,'images',ns,ls),'images.image0',ns,ls);bn=prev(b,'ints.u_int1',ns,ls);band_nodes[(f,bn['id'])]=i
assert len(band_nodes)==len(COLORS)==35
stats=collections.Counter();parts=[]
for f,w in wfs.items():
 p=Path(f)
 for n in w['nodes']:
  key=(f,n['id']);title=n.get('title','');m=re.match(r'^(\d{3})\s',title);ix=int(m[1]) if m else None
  if key in main_nodes:update(n,'caption',caption(DESIGNS[main_nodes[key]][0]));stats['generateurs_motif']+=1
  if key in aura_nodes:update(n,'caption',aura_caption(aura_nodes[key]));stats['generateurs_aura']+=1
  if key in band_nodes:n['widgets_values'][0]=int(COLORS[band_nodes[key]][0][1:],16);stats['fils_recolores']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   old=n['widgets_values'][0];code,num=sat_re.subn('',old)
   if num:
    stats['compositions_epurees']+=1;stats['satellites_retires']+=num;update(n,'fragment_shader',code)
    assert old[old.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):]
  if n['type']=='GLSLShader' and 'aura derrière et ombres finales' in title and ix in AURAS:
   code,count=enlarge(n['widgets_values'][0]);
   if count:update(n,'fragment_shader',code);stats['auras_elargies_niveaux']+=1
 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in w['nodes']);est=cnt['SaveImage']+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'fichier':str((d/p.name).relative_to(out)),'png':cnt['SaveImage'],'generateurs':cnt['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['generateurs_motif']==56 and stats['generateurs_aura']==47 and stats['fils_recolores']==35,stats
res=out/'ressources';res.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():shutil.copyfile(p,res/p.name)
rows=[]
for i,e in sorted(plan.items()):
 name=e['enchantment'];d=DESIGNS[canon(i)];choice,limit=FAMILY_CHOICES.get(i,(d[1],d[2]));old=inv[i]['band'];new=int(COLORS[i][0][1:],16) if i in COLORS else old
 mech=clean(lang.get(f'enchantment.deep_lucky_block.{name}.desc','DESCRIPTION ABSENTE'));assert mech!='DESCRIPTION ABSENTE',name
 rows.append(dict(index=i,lot=e['lot'],enchantement=name,mecanique_source=mech,note_code=CODE_NOTES.get(i,'Description de langue utilisée ; aucun écart particulier affirmé ici.'),motif_avant_resume=OLD_MOTIFS[i],motif_avant_prompt=oldprompt[i],motif_apres_prompt=caption(d[0]),choix=choice,limite=limit,base_commune=plan[canon(i)]['enchantment'],couverture=f"#{inv[i]['cover']:06X}",fil_avant=f'#{old:06X}',fil_apres=f'#{new:06X}',contraste_avant=f"{cr(inv[i]['cover'],old):.2f}",contraste_apres=f"{cr(inv[i]['cover'],new):.2f}",choix_fil=COLORS[i][1] if i in COLORS else 'fil conservé',aura_avant_resume=OLD_AURAS.get(i,'aucune aura active'),aura_avant_prompt=oldaura.get(i,'aucune aura active'),aura_apres_prompt=aura_caption(i) if i in AURAS else 'aucune aura active',aura_choix=AURAS[i][2] if i in AURAS else 'aucune aura active dans les niveaux fournis',niveaux_aura=','.join(map(str,sorted(inv[i]['aura']))),niveaux=len(inv[i]['levels'])))
with (out/'REVUE_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def shortprompt(s):
 # Preserve exact source prompt rather than claiming anything about rendered pixels.
 return s
lines=['# Revue complète — lots 9 et 10','','Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_60.csv`.','', 'Les quatre familles de la source gardent leur générateur de base commun ; leurs variations restent individuelles. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.','']
for r in rows:
 lines += [f"## {r['index']} — {r['enchantement']}",'',f"- **Mécanique déclarée :** {r['mecanique_source']}",f"- **Contrôle du code :** {r['note_code']}",f"- **Motif précédemment demandé :** {r['motif_avant_resume']}",f"- **Motif demandé maintenant :** {r['choix']} *Consigne exacte :* {DESIGNS[canon(int(r['index']))][0]}",f"- **Limite :** {r['limite']}",f"- **Fil :** {r['fil_avant']} → {r['fil_apres']} ({r['choix_fil']}) ; couverture {r['couverture']}, contraste nominal {r['contraste_avant']} → {r['contraste_apres']}."]
 if r['niveaux_aura']:
  lines += [f"- **Aura précédemment demandée :** {r['aura_avant_resume']}",f"- **Aura demandée maintenant :** {r['aura_choix']} Niveaux actifs : {r['niveaux_aura']}."]
 else:lines += ['- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.']
 lines+=['']
(out/'REVUE_60.md').write_text('\n'.join(lines))
index={'parties':parts,'stats':dict(stats),'niveaux':sum(len(e['levels']) for e in inv.values()),'enchantements_aura':len(AURAS),'niveaux_aura':sum(len(e['aura']) for e in inv.values())};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lots 9 et 10 — revue complète

Quatre workflows séparés, 60 enchantements et 162 niveaux fournis. `REVUE_60.md` compare individuellement les anciennes consignes, la mécanique déclarée, le nouveau motif, l’aura, les choix de fil et les limites. Les prompts exacts avant/après et les valeurs nominales figurent dans le CSV. Certains écarts identifiés entre description et code sont signalés avec prudence ; aucune modification des mécaniques du jeu n’est incluse.

Les quatre paires **Rock Breaking / Diamond Glow**, **Basic Lightness / Lightness**, **Basic Swiftness / Swiftness** et **Stinky Feet / Super Stinky Feet** conservent chacune leur générateur partagé et leur prompt commun ; leurs tailles, couleurs, niveaux et effets propres restent en place. 56 générateurs de motif et 47 prompts d’aura ont été précisés. 35 fils ont été recolorés selon le thème. Les rapports sRGB sont nominaux, avant ombres et projection, sans garantie de contraste final.

Les shaders d’aura limités auparavant à 1–4 pixels ont une portée minimale de 5 pixels aux seuls niveaux déjà actifs ; les portées 5–8, niveaux d’activation, coefficient d’opacité, alpha de génération, masque, contraste avec la couverture et fondu vers les bords restent inchangés. Le fondu radial est recalculé sur la nouvelle portée, ce qui peut changer l’opacité finale ; plusieurs niveaux peuvent partager la même portée. La découpe de 5–8 pixels peut encore tronquer les formes, et le modèle peut ne pas suivre les prompts ou générer un alpha opaque. Les ombres, y compris sur le ruban, et les liens sont conservés.

Les petits motifs satellites sont retirés des compositions visibles pour éviter la surcharge ; leurs nœuds restent connectés et peuvent entraîner des générations RD et leur coût. **Campfire Heal** soigne passivement selon le code et ne nécessite pas de feu de camp ; son aura désormais verte n’en suggère plus un, même si le jeu produit une particule de fumée.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
''' 
for p in parts:readme+=f"| `{p['fichier']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='\n**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité Campfire Heal, les quatre familles et les auras à bas et haut niveaux avant un lancement complet.\n'
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/(out.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False),'ZIP',archive.stat().st_size)
