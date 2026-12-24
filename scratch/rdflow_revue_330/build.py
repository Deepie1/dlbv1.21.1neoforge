#!/usr/bin/env python3
"""Second effect-by-effect pass over the 26 previously revised Cloud graphs."""
from pathlib import Path
import collections,csv,json,re,zipfile,sys
sys.path.insert(0,'scratch/rdflow_revue_330')
from designs import D
root=Path('deliverables');src=root/'rdflow_lots_01_11_lisibles';dst=root/'rdflow_lots_01_11_revue';dst.mkdir(exist_ok=True)
for lot in range(1,12):(dst/f'lot_{lot:02d}').mkdir(exist_ok=True)
(dst/'ressources').mkdir(exist_ok=True)
with (src/'AUDIT_330.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==330
byix={int(r['index']):r for r in rows};assert set(byix)==set(range(1,331))
data={};groups=collections.defaultdict(list);sources=[]
for p in sorted(src.glob('lot_*/*.json')):
 w=json.loads(p.read_text());ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};sources.append((p,w))
 def prev(n,key):
  i=next((i for i in n.get('inputs',[]) if i['name']==key),None)
  return ns[ls[i['link']][1]] if i and i.get('link') is not None else None
 for save in (n for n in w['nodes'] if n['type']=='SaveImage'):
  ix=int(save['title'][:3]);
  if ix in data:continue
  final=prev(save,'images');book=prev(final,'images.image0');norm=prev(book,'images.image1');gen=prev(norm,'images.image0')
  assert gen['type']=='RDFlow64Generate'
  controls={}
  for i in book['inputs']:
   if i['name'].startswith('ints.') and i.get('link') is not None:
    n=ns[ls[i['link']][1]];controls[n['title'].split(' — ',1)[-1].split(' (',1)[0]]=n['widgets_values'][0]
  data[ix]={'path':p,'gen_title':gen['title'],'caption':gen['widgets_values'][0],'controls':controls}
  groups[gen['title']].append(ix)
assert len(sources)==26 and len(data)==330
canonical={ix:min(v) for v in groups.values() for ix in v}
assert set(D)<=set(canonical) and all(canonical[ix]==ix for ix in D),[(i,canonical[i]) for i in D if canonical[i]!=i]
for ix in (15,16,17,18,19,20,21,22,23,24,31,32,33,37,38,39,40,41,42,43,44,45,46,47,48,55,56,89,90,91,92,136,137,149,150,160,161,263,264,285,286,287,288,297,298,325,326,327):
 assert len(groups[data[ix]['gen_title']])>1

def caption(s):
 return ('64 by 64 Minecraft pixel-art icon on a transparent background. '+s+' '
  'Show the complete large silhouettes, with thick square outlines and simple broad pixel clusters. Keep the effect symbol visually separate from the object. Use the natural material and effect colors specified above. '
  'Center the design with a small transparent margin. No writing, letters, frame, scene, blurry pixels, anti-aliasing or tiny decorative noise.')
replacements={data[ix]['gen_title']:caption(v[0]) for ix,v in D.items()}
assert len(replacements)==len(D)
changed_ix={ix for ix in data if canonical[ix] in D};stats=collections.Counter();entry=[]
tint_members={ix for ix,d in data.items() if len(groups[d['gen_title']])>1 and ix!=21 and d['controls'].get('couleur motif',16777216)!=16777216}

def update(n,key,new):
 old=n['widgets_values'][0];n['widgets_values'][0]=new
 if n.get('widgets_values_named') is not None:
  assert n['widgets_values_named'][key]==old,(n['title'],key)
  n['widgets_values_named'][key]=new

tint_re=re.compile(r'if\(u_int4!=16777216\)\{float l=dot\(motif\.rgb,vec3\(0\.2126,0\.7152,0\.0722\)\);motif\.rgb=clamp\(mix\(motif\.rgb,colorInt\(u_int4\)\*\(0\.32\+0\.95\*l\),0\.75\)\*[0-9.]+,0\.0,1\.0\);\}')
tint_new='if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.20),0.0,1.0);}'
for path,w in sources:
 for n in w['nodes']:
  title=n.get('title','')
  if n['type']=='RDFlow64Generate' and title in replacements:
   update(n,'caption',replacements[title]);stats['generators_changed']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   m=re.match(r'^(\d{3}) ',title);assert m;ix=int(m.group(1))
   if ix in tint_members:
    old=n['widgets_values'][0];new,num=tint_re.subn(tint_new,old);assert num==1,(ix,title)
    new,num=re.subn(r'o\.rgb=clamp\(o\.rgb\*[0-9.]+,0\.0,1\.0\);','o.rgb=clamp(o.rgb*1.00000,0.0,1.0);',new);assert num==1,(ix,title)
    # The shadow output and coverage are deliberately untouched.
    assert 'fragColor2=vec4(castShadow,0.0,0.0,1.0);' in new
    update(n,'fragment_shader',new);stats['tinted_book_shaders']+=1
 lot=int(path.parent.name[-2:]);out=dst/path.parent.name/path.name;out.write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 est=sum(n['type']=='SaveImage' for n in w['nodes'])+sum(1+sum(i['name'].startswith('images.image') and i.get('link') is not None for i in n['inputs']) for n in w['nodes'] if n['type']=='GLSLShader')
 assert est<=850
 entry.append({'lot':lot,'name':path.name,'saves':sum(n['type']=='SaveImage' for n in w['nodes']),'generators':sum(n['type']=='RDFlow64Generate' for n in w['nodes']),'estimate':est})
assert stats['generators_changed']>=len(D)
for p in (src/'ressources').iterdir():
 if p.is_file():(dst/'ressources'/p.name).write_bytes(p.read_bytes())
def summary(p):
 for token in ['The complete subject is centered','One simple readable game icon','The main subject is centered','The complete subject is centred']:
  p=p.split(token)[0]
 for prefix in ['A native 64 by 64 pixel art icon with crisp square pixels and hard stepped outlines. ','Native 64 by 64 pixel art with crisp square stepped pixels. ','Native 64 by 64 pixel art, transparent background. ']:p=p.replace(prefix,'')
 return p.strip()
with (dst/'REVUE_330.csv').open('w',newline='',encoding='utf-8') as f:
 wr=csv.writer(f);wr.writerow(['index','enchantement','effet_source','symbole_avant','symbole_apres','decision','motif_de_correction','couverture_initiale','teinte_famille_initiale','teinte_famille_apres'])
 for ix in range(1,331):
  r=byix[ix];d=data[ix];is_changed=ix in changed_ix;v=D.get(canonical[ix]);old=summary(d['caption']);new=v[0] if v else old
  cover=d['controls'].get('couleur couverture');tint=d['controls'].get('couleur motif')
  fmt=lambda x:('original' if x==16777216 else f'#{x:06X}') if x is not None else 'aucune'
  after=('20 % du réglage, au lieu de 75 %' if ix in tint_members else ('doré spécifique conservé' if ix==21 else fmt(tint)))
  wr.writerow([ix,r['enchantement'],r['effet_source'],old,new,'redessiné' if is_changed else 'conservé pour test',v[1] if v else 'Effet et sujet ci-contre : concept conservé ; lisibilité réelle à tester.',fmt(cover),fmt(tint),after])
lines=['# Décisions de conception — seconde revue','','Chaque entrée redessinée indique l’effet source, le problème et le nouveau symbole. La table `REVUE_330.csv` contient aussi les autres concepts, leurs couleurs configurées et leurs limites. Aucun n’a été validé par rendu.','']
for ix in sorted(changed_ix):
 r=byix[ix];v=D[canonical[ix]]
 lines += [f"## {ix:03d} — {r['enchantement']}",'',f"**Effet :** {r['effet_source']}",'',f"**Pourquoi :** {v[1]}",'',f"**Symbole demandé :** {v[0]}",'']
(dst/'DECISIONS.md').write_text('\n'.join(lines))
summary_by=collections.defaultdict(collections.Counter)
for e in entry:
 s=summary_by[e['lot']];s['jobs']+=1;s['saves']+=e['saves'];s['gens']+=e['generators']
readme=f'''# Lots 1 à 11 — deuxième revue des symboles

Cette archive contient les 26 JSON mis à jour et les ressources communes. Importez chaque partie séparément dans ComfyUI, en remplacement des versions précédentes ; ne fusionnez pas les workflows.

## Revue des effets

Les 330 effets ont été comparés au sujet demandé dans le générateur réellement relié au livre. {len(changed_ix)} entrées ({len(D)} bases de génération, les familles partageant leurs bases) ont reçu un nouveau sujet ; les autres restent à tester et ne sont pas déclarées visuellement réussies. `REVUE_330.csv` montre, pour chaque enchantement, l'effet source, les sujets avant/après, la décision et les réglages de couleur. `DECISIONS.md` explique les corrections ciblées.

Inverted Arrows conserve la flèche Minecraft complète devant le grand symbole de demi-tour rouge-orange déjà demandé. Exemples supplémentaires : racines qui retiennent une cible pour Thorn Maw ; soldats et bannière pour Army Summon ; volée parallèle pour Toy ; houe Minecraft en L pour les deux Sickle.

## Couleurs et limites

Les shaders de famille recoloraient jusqu'à 75 % de tous les pixels du motif, puis les assombrissaient : les couleurs naturelles promises par les prompts pouvaient donc disparaître. Pour {len(tint_members)} membres dont la teinte était active ({stats['tinted_book_shaders']} compositions de niveau), le mélange est réduit à 20 % et l'assombrissement supplémentaire retiré. La forme et le générateur commun restent partagés ; la couleur personnalisée, la taille et les effets peuvent toujours différencier les paliers. Supreme Sharpness conserve son traitement doré spécifique. La couleur finale dépend toujours du sprite généré, de la projection et des ombres : elle n'est pas garantie visuellement.

Ombres du ruban et shaders d'aura inchangés. Pas de rendu RD Flow, de shader GPU, de job Cloud ni de test Minecraft pour cette révision. La lisibilité des motifs et le contraste après projection doivent être vérifiés sur des rendus réels. Les images déjà produites ne changent pas : les workflows doivent être réexécutés, avec un coût éventuel.

**Lot 1 :** Advanced, Ultra, Extreme et Supreme Sharpness restent plafonnés à 10 niveaux dans les fichiers publiés, contre 25, 15, 20 et 100 déclarés. Les 120 niveaux manquants ne sont pas ajoutés ici.

Les `LoadImage` conservent les noms hachés ; vérifier la correspondance des ressources et le coût Cloud. La couverture aplatie est indicative et n'est pas une entrée du calcul.

| Lot | JSON | PNG prévus | Générations RD possibles |
|---|---:|---:|---:|
'''
for lot in range(1,12):
 s=summary_by[lot];readme+=f"| {lot:02d} | {s['jobs']} | {s['saves']} | {s['gens']} |\n"
readme+='\n## Parties et budgets UI estimés\n\n'
for e in entry:readme+=f"- `lot_{e['lot']:02d}/{e['name']}` : {e['saves']} PNG, {e['generators']} générations, {e['estimate']} liens UI estimés.\n"
(dst/'LISEZ-MOI.md').write_text(readme)
(dst/'INDEX.md').write_text('\n'.join(f"- [Lot {e['lot']:02d} — {e['name']}](lot_{e['lot']:02d}/{e['name']}) : {e['estimate']} liens UI estimés." for e in entry)+'\n')
archive=root/'rdflow_lots_01_11_revue.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(dst.rglob('*')):
  if f.is_file():z.write(f,f.relative_to(dst).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={f.relative_to(dst).as_posix() for f in dst.rglob('*') if f.is_file()}
 for f in dst.rglob('*'):
  if f.is_file():assert z.read(f.relative_to(dst).as_posix())==f.read_bytes()
print('PASS',dict(stats),'changed effects',len(changed_ix),'family tint members',len(tint_members),'parts',len(entry),'saves',sum(x['saves'] for x in entry),'gens',sum(x['generators'] for x in entry),'max_est',max(x['estimate'] for x in entry),'zip',archive.stat().st_size)
