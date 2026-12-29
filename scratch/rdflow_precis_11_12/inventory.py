import json,csv,glob,re,collections,math
src='source';plan={e['index']:e for e in json.load(open('scratch/rdflow_boucles_precieuses/plan_global_449.json'))['records'][300:360]};old={int(r['index']):r for r in csv.DictReader(open(src+'/REVUE_330.csv',encoding='utf8'))};inv={}
def prev(n,k,ns,ls):
 i=next(x for x in n['inputs'] if x['name']==k);return ns[ls[i['link']][1]] if i.get('link') is not None else None
for f in sorted(glob.glob(src+'/lot_11/lot_11_partie_*.json')+glob.glob(src+'/lot_12/lot_12_partie_*.json')):
 w=json.load(open(f));ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']}
 for n in w['nodes']:
  if n['type']!='SaveImage':continue
  ix=int(n['title'][:3]);lv=int(re.search(r'niveau (\d+)/',n['title'])[1]);e=inv.setdefault(ix,{'levels':[],'aura':[]});e['levels'].append(lv);fin=prev(n,'images',ns,ls);book=prev(fin,'images.image0',ns,ls);g=prev(prev(book,'images.image1',ns,ls),'images.image0',ns,ls);sm=prev(prev(book,'images.image2',ns,ls),'images.image0',ns,ls);e['main']=(f,g['id']);e['minor']=(f,sm['id']);e['cover']=prev(book,'ints.u_int0',ns,ls)['widgets_values'][0];e['band']=prev(book,'ints.u_int1',ns,ls)['widgets_values'][0];e['size']=next((prev(book,i['name'],ns,ls)['widgets_values'][0] for i in book['inputs'] if i.get('link') is not None and 'taille du logo' in prev(book,i['name'],ns,ls).get('title','')),None);m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',fin['widgets_values'][0]);assert m
  if int(m[1]):e['aura'].append(lv);e['auranode']=(f,prev(fin,'images.image1',ns,ls)['id'])
groups=collections.defaultdict(list)
for i,e in inv.items():groups[e['main']].append(i)
print('GROUPS', [v for v in groups.values() if len(v)>1]);print('COUNT',len(inv),'main',len(groups),'auras',sum(bool(e['aura']) for e in inv.values()),'levels',sum(len(e['levels']) for e in inv.values()))
def l(c):
 x=[((c>>s)&255)/255 for s in (16,8,0)];return sum(k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for k,v in zip((.2126,.7152,.0722),x))
def cr(a,b):
 aa,bb=sorted([l(a),l(b)]);return (bb+.05)/(aa+.05)
for i,e in sorted(inv.items()):
 print(f"{i:03} {plan[i]['enchantment']:<30} cover #{e['cover']:06X} fil #{e['band']:06X} contrast {cr(e['cover'],e['band']):.2f} size {e['size']} aura {','.join(map(str,sorted(e['aura'])))}")
 if e['aura']:
  p,n=e['auranode'];w=json.load(open(p));g=next(x for x in w['nodes'] if x['id']==n);print('  AURA:',g['widgets_values'][0].split('isometric closed book; do not draw the book. ')[-1].split(' Preserve that specific')[0][:400])
