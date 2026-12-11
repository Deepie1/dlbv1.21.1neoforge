import io,sys,os,re
BAN=('ModEnchantments','ElementalCatalog','EnchantmentComboRegistry','WeaponVisualEffectId',
     'ClientTranslationInjector','CustomEnchantment.java','DeepGlintColor','GenerateLuckyItem',
     'EnchantmentComboHandler','PoisonSignatureVfx','DeepElement','AnimFamily','SkillNames')
ids=sys.argv[1:]
for cid in ids:
    out=[];tot=0
    for dp,_,fs in os.walk('src/main/java'):
        for fn in sorted(fs):
            if not fn.endswith('.java') or any(b in fn for b in BAN): continue
            f=os.path.join(dp,fn)
            txt=io.open(f,encoding='utf-8',errors='replace').read()
            for m in re.finditer(r'[:."]'+re.escape(cid)+r'"',txt):
                a=max(0,m.start()-110);b=min(len(txt),m.end()+110)
                out.append("  %s:%d …%s…"%(fn,txt.count('\n',0,m.start())+1,txt[a:b].replace('\n',' ')))
                tot+=1
    print("### %s  (%d occurrence(s))"%(cid,tot))
    for l in out[:6]: print(l[:300])
    if tot==0: print("  !! aucune occurrence hors listes")
