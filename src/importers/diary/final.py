"""把提取结果写成 diary.json + diary-img/，并算出「案例 → 日记页/段落」对照表 case-diary.json（只含编号，可公开）。"""
import pickle,json,re,html,base64,collections,sys,shutil
from pathlib import Path
ROOT=Path(sys.argv[1]); al,IM=pickle.load(open('all.pkl','rb'))
from dates import tdate
P=ROOT/'data/private'; im=P/'diary-img'; shutil.rmtree(im,ignore_errors=True); im.mkdir(parents=True)
for k,u in IM.items(): (im/f'{k}.webp').write_bytes(base64.b64decode(u.split(',',1)[1]))
W='一二三四五六日'
for n,e in enumerate(al): e['n']=n; e['yr']=e['date'].year if e['date'] else e['y']
al.sort(key=lambda e:(e['yr'],e['date'] is None,str(e['date']),e['n']))
seen=collections.Counter(); out=[]
for e in al:
    b='d-'+(str(e['date']) if e['date'] else f"{e['yr']}-x"); seen[b]+=1; e['id']=b+(f'-{seen[b]}' if seen[b]>1 else '')
    h=re.sub(r'data-k="([^"]+)"',r'loading="lazy" src="diary-img/\1.webp"',e['html'])
    t=re.sub(r'\s+',' ',e['title']).strip()
    # 侧栏短标题：去掉开头的日期
    s=re.sub(r'^[~@%#*!！\s]+','',t)
    s2=re.sub(r'^(\d{4}\s*年\s*\d+\s*月\s*\d+\s*日|20\d\d-\d\d?-\d\d?|\d{1,2}/\d{1,2}/20\d\d|\d{8}$|[A-Z][a-z]{2,8}\s*\d{1,2}(,\s*20\d\d)?|\d{1,2}\s*[/、]\s*\d{1,2})','',s).strip(' -—–:：')
    m=re.match(r'^[（(](.*)[)）]$',s2); s2=m[1] if m else s2
    out.append(dict(id=e['id'],y=e['yr'],d=str(e['date']) if e['date'] else '',t=t,s=s2,c=e['time'],h=h))
def norm(t): return re.sub(r'[\s\W_]','',t)
mind=json.loads((ROOT/'data/mind-os.json').read_text(encoding='utf-8')); ctx=json.loads((P/'case-context.json').read_text(encoding='utf-8'))
paras={}
for o in out:
    ps=re.findall(r'<(?:p|div|img)\b.*?(?:</p>|</table></div>|(?<=日记图片)">)',o['h'],flags=re.S)
    paras[o['id']]=[norm(html.unescape(re.sub(r'<[^>]+>','',x))) for x in ps]
full={k:''.join(v) for k,v in paras.items()}
def grams(t,n=6): return {t[i:i+n] for i in range(max(0,len(t)-n+1))}
G={k:grams(v) for k,v in full.items()}
mp={}; bad=[]; far=[]
bydate=collections.defaultdict(list)
for o in out: bydate[o['d']].append(o['id'])
for p in mind['principles']:
    for c in p['cases']:
        q=[x['text'] for x in p.get('quotes',[]) if x['date']==c['date']]
        cx=ctx.get(f"{p['id']}|{c['date']}|{c['text']}",'')
        g=grams(norm(' '.join(q)+' '+cx)) ; g2=grams(norm(c['text']),4)
        same=bydate.get(c['date'],[])
        best=max(G,key=lambda k:len(g&G[k])) if g else None
        score=len(g&G[best])/len(g) if g else 0
        ss=max(same,key=lambda k:len(g&G[k])) if same else None
        if ss and (not g or len(g&G[ss])>=.5*len(g&G[best])): tgt=ss
        elif best and score>=.3: tgt=best; far.append((p['id'],c['date'],best,round(score,2)))
        elif ss: tgt=ss
        elif g2 and max(len(g2&grams(v,4)) for v in full.values())>=.4*len(g2): tgt=max(full,key=lambda k:len(g2&grams(full[k],4))); far.append((p['id'],c['date'],tgt,'text'))
        else: bad.append((p['id'],c['date'],c['text'][:30],best,round(score,2))); continue
        # 段落定位：先用原话，再用案例文字；要求明显重合
        ref=grams(norm(' '.join(q)),5) or set(); pi=-1; bs=0
        for i,x in enumerate(paras[tgt]):
            s=len(ref&grams(x,5)) if ref else len(g2&grams(x,4))
            if s>bs: bs,pi=s,i
        if bs<3: pi=-1
        mp[f"{p['id']}|{c['date']}|{c['text']}"]=[tgt,pi]
# 人工核对：这条案例没有写明具体日期，内容出自 2018/02/21「人是怎么废掉的」
for p in mind['principles']:
    for c in p['cases']:
        if p['id']=='MAS-A-60' and c['date']=='2018-08': mp[f"{p['id']}|{c['date']}|{c['text']}"]=mp[next(k for k in mp if k.startswith('INW-A-40|2018-08|'))]
(P/'diary.json').write_text(json.dumps(dict(years=sorted({o['y'] for o in out}),entries=out),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(ROOT/'data/case-diary.json').write_text('{\n'+',\n'.join(json.dumps(k,ensure_ascii=False)+': '+json.dumps(v) for k,v in mp.items())+'\n}\n',encoding='utf-8')
print(len(out),'cases',len(mp),'nopara',sum(v[1]<0 for v in mp.values()),'bad',bad); print('moved',len(far),far[:60])
