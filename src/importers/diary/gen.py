from conv import *; from dates import *
import statistics,os,glob
esc=lambda t:html.escape(t,quote=False)
def rhtml(runs,modal):
    out=[]
    for t,s in runs:
        if not t: continue
        x=esc(t).replace('\n','<br>')
        if t.strip():
            st=''
            if s['c']: st+='color:%s;'%s['c']
            r=s['sz']/modal
            if r>1.14 or r<.86: st+='font-size:%.2gem;'%r
            if st: x=f'<span style="{st[:-1]}">{x}</span>'
            if s['b']: x=f'<b>{x}</b>'
            if s['i']: x=f'<i>{x}</i>'
            if s['s']: x=f'<s>{x}</s>'
            if s['u'] and not s['a']: x=f'<u>{x}</u>'
        if s['bg']: x=f'<mark style="background:{s["bg"]}">{x}</mark>'
        if s['a'] and re.match(r'https?://',s['a']) and t.strip(): x=f'<a href="{html.escape(s["a"])}" target="_blank" rel="noopener">{x}</a>'
        out.append(x)
    return ''.join(out)
stats=collections.Counter(); log=[]
def img_uri(y,oid,cache={}):
    if (y,oid) in cache: return cache[y,oid]
    import subprocess
    L=subprocess.run(['pdfimages','-list',f'raw/{y}.pdf'],capture_output=True,text=True).stdout.splitlines()[2:]
    im=None
    for l in L:
        r=l.split()
        if int(r[10])==oid:
            a=Image.open(f'img/{y}/i-{int(r[1]):03d}.png')
            if r[2]=='image' and im is None: im=a.convert('RGB')
            elif r[2]=='smask' and im is not None:
                bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=a.convert('L').resize(im.size)); im=bg; break
            if r[2]=='image':
                nx=[q.split() for q in L if int(q.split()[1])==int(r[1])+1]
                if not nx or nx[0][2]!='smask': break
    im.thumbnail((1500,2600)); b=[]
    for f,kw in(('WEBP',dict(quality=80,method=6)),):
        o=io.BytesIO(); im.save(o,f,**kw); b.append((f,o.getvalue()))
    cache[y,oid]=(f'data:image/webp;base64,'+base64.b64encode(b[0][1]).decode(),im.size)
    return cache[y,oid]
def cluster(v,tol=3):
    o=[]
    for x in sorted(v):
        if not o or x-o[-1]>tol: o.append(x)
    return o
def table_rows(pg,tb,modal,plain,prevtab):
    L=[l for l in pg.p['lines'] if l[3]>=tb['top']-12 and l[1]<=tb['b']+12]
    xs=cluster([l[0] for l in L if abs(l[0]-l[2])<1 and abs(l[1]-l[3])>4]); ys=cluster([l[1] for l in L if abs(l[1]-l[3])<1 and abs(l[0]-l[2])>4])
    cells=[c for _,c in tb['cells'] if c]
    if len(xs)<2: xs=cluster([min(q['x0'] for q in c)-2 for c in cells],12)+[1e4]; stats['nogrid']+=1
    if len(ys)<1: ys=cluster([min(q['top'] for q in c)-2 for c in cells],5)
    nc=len(xs)-1; g={}; n=0
    for c in cells:
        x=min(q['x0'] for q in c)+1; y=min(q['top'] for q in c)+3
        ci=max(0,min(nc-1,sum(1 for v in xs if v<=x)-1)); ri=sum(1 for v in ys if v<=y)
        its=sorted(c,key=lambda q:q['ls'][0]['b']); yb=[]
        for q in its:
            yb.append(yb[-1] if yb and q['ls'][0]['b']-yb[-1]<4 else q['ls'][0]['b']); q['yb']=yb[-1]
        its.sort(key=lambda q:(q['yb'],q['x0'])); out=[]; pend=''
        for q in its:
            t=norm(q['txt'])
            if BUL.match(q['txt'].strip()) and any(z is not q and abs(z['ls'][0]['b']-q['ls'][0]['b'])<4 and z['x0']>q['x0'] for z in its):
                pend+=q['txt'].strip()+' '; n+=len(t); plain.append(t); continue
            if prevtab and ri==0 and not out and t and len(t)>3 and len(q['ls'])==1 and norm(re.sub('<[^>]+>','',prevtab[-1][ci] if ci<len(prevtab[-1]) else '')).endswith(t): stats['tabdup']+=1; pend=''; continue
            tg=''.join(f'<span class="t t-{k}"></span>' for k in dict.fromkeys(q.get('tags',[])))
            ex=max(l['x1'] for l in q['ls']); out.append(tg+esc(pend)+rhtml(runs_of(pg,q['ls'],ex),modal)); pend=''; n+=len(t); plain.append(q['txt'])
        g.setdefault(ri,{}).setdefault(ci,[]).extend(out)
    return [['<br>'.join(g[r].get(k,[])) for k in range(nc)] for r in sorted(g)],n
def entry_html(e,imgs):
    y=e['y']; sc=e['scale']
    szs=collections.Counter()
    for pg,its,_ in e['pages']:
        for i in its:
            for l in (i.get('ls') or []):
                for c in l['cs']: szs[round(c['s'],1)]+=1
    modal=szs.most_common(1)[0][0] if szs else 10
    pc=collections.defaultdict(list)
    for pg,its,_ in e['pages']:
        for i in its:
            for a,b in zip(i.get('ls') or [],(i.get('ls') or [])[1:]): pc[b['cs'][0]['f'].split('+')[-1].split('#')[0]].append((b['b']-a['b'])/b['s'])
    pitch={k:statistics.median(v) for k,v in pc.items()}
    blocks=[]; plain=[]; src=0; prevp=None; pbase=None; lastoid=None; prevlast=None; prevtab=newtab=None
    for pi,(pg,its,pn) in enumerate(e['pages']):
        # 容器左边界 / 右边界
        sb={};se={}
        for i in its:
            if i['k']=='p': sb[i['s']]=min(sb.get(i['s'],1e9),i['x0']); se[i['s']]=max(se.get(i['s'],0),i['x1'])
        # 标签图标：贴到同一行的段落
        ps=[i for i in its if i['k'] in('p','t')]
        for ic in [i for i in its if i['k']=='i']:
            C=ps+[q for t in ps if t['k']=='t' for _,z in t['cells'] for q in z]
            c=[p for p in C if p['k']=='p' and p['x0']>=ic['x0']-3 and p['top']-6<=(ic['top']+ic['b'])/2<=p['ls'][0]['b']+6]
            if c: min(c,key=lambda p:(abs(p['ls'][0]['top']-ic['top'])//4,p['x0'])).setdefault('tags',[]).append(ic['icon'])
            else: ps.append(dict(k='o',s=None,x0=ic['x0'],x1=ic['x1'],top=ic['top'],b=ic['b'],icon=ic['icon']))
        # 列表符号
        rest=[]
        for i in ps:
            i['bul']=None
        for i in ps:
            if i['k']=='p' and not i.get('cell') and BUL.match(i['txt'].strip()):
                c=[p for p in ps if p is not i and p['k']=='p' and p['s']==i['s'] and p['bul'] is None and p['x0']>=i['x1']-1 and p['x0']-i['x1']<45*max(1,sc) and abs(p['ls'][0]['b']-i['ls'][0]['b'])<max(3,.6*i['ls'][0]['s'])]
                if c:
                    q=min(c,key=lambda p:p['x0']); q['bul']=i; i['isb']=True
                    if i.get('tags'): q.setdefault('tags',[]).extend(i['tags'])
        ps=[i for i in ps if not i.get('isb')]
        ps+=[i for i in its if i['k']=='f']
        # 容器顺序：左右并排的容器整块输出，否则按纵向位置
        grp=collections.OrderedDict()
        for i in ps:
            if i['s'] is not None: grp.setdefault(i['s'],[]).append(i)
        boxes=[[k,min(i['top'] for i in v),max(i['b'] for i in v),min(i['x0'] for i in v),max(i['x1'] for i in v),sorted(v,key=lambda i:(round(i['top']),i['x0']))] for k,v in grp.items()]
        for i in ps:
            if i['s'] is None:
                b=[b for b in boxes if b[1]-2<=i['top']<=b[2]+2 and i['x0']<b[4]+5 and i['x1']>b[3]-20]
                if b: b[0][5].append(i); b[0][5].sort(key=lambda i:(round(i['top']),i['x0']))
                else: boxes.append([None,i['top'],i['b'],i['x0'],i['x1'],[i]])
        boxes.sort(key=lambda b:(b[1],b[3]))
        fl=[(i,b) for b in boxes for i in b[5]]
        prevtab=newtab; first=True; pb=None; pbox=None
        for i,b in fl:
            if i['k']=='o': blocks.append(f'<p><span class="t t-{i["icon"]}"></span></p>'); continue
            if i['k']=='f':
                newtab=None
                if (y,i['oid'])==lastoid: stats['imgdup']+=1; lastoid=None; continue
                lastoid=(y,i['oid']); key=f'{y}-{i["oid"]}'
                uri,(w,h)=img_uri(y,i['oid']); imgs[key]=uri
                wpt=(i['x1']-i['x0'])/sc
                blocks.append(f'<img data-k="{key}" width="{w}" height="{h}" style="width:{max(60,round(wpt*1.35))}px" alt="日记图片">'); stats['img']+=1; prevp=None; pb=i['b']; first=False; continue
            if i['k']=='t':
                rows,nsrc=table_rows(pg,i,modal,plain,prevtab if first and pi else None)
                src+=nsrc
                if first and pi and prevtab and len(prevtab[0])==max(map(len,rows),default=0):
                    if rows and not rows[0][0].strip() and prevtab:      # 上一页最后一行被截断，接着写
                        r0=rows.pop(0); prevtab[-1]=[x+('<br>' if x and z else '')+z for x,z in zip(prevtab[-1],r0)]
                    prevtab.extend(rows); rows=prevtab; blocks.pop(); stats['tabjoin']+=1
                blocks.append('<div class="tw"><table>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table></div>')
                stats['table']+=1; prevp=None; pb=i['b']; first=False; newtab=rows; continue
            newtab=None
            t=i['txt']; n=norm(t)
            if first and pi and prevlast and len(n)>3 and (n==prevlast) and i['bul'] and blocks and 'class="bu"' not in blocks[-1] and norm(html.unescape(re.sub('<[^>]+>','',blocks[-1])))==n: blocks.pop(); plain.pop(); src-=len(n); stats['dupswap']+=1
            elif first and pi and prevlast and len(n)>3 and (n==prevlast): stats['duplast']+=1; log.append((y,pn,'dup',t[:40])); first=False; continue
            cutj=False
            if first and pi and prevlast and len(prevlast)>3 and len(i['ls'])>1 and norm(''.join(c['t'] for c in i['ls'][0]['cs']))==prevlast:
                i['ls']=i['ls'][1:]; t=''.join(c['t'] for l in i['ls'] for c in l['cs']); n=norm(t); i['bul']=None; i['tags']=[]; cutj=True; stats['dupfirst']+=1; log.append((y,pn,'cut',prevlast[:30],t[:30]))
            edge=max(l['x1'] for l in i['ls']) if len(i['ls'])>1 else 0
            R=runs_of(pg,i['ls'],edge); 
            src+=len(n)+(len(norm(i['bul']['txt'])) if i['bul'] else 0)
            base=sb.get(i['s'],i['x0'])
            if pi and first and pbase is not None and 0<=base-pbase<130*sc: base=pbase; sb[i['s']]=base
            elif pi and pbase is not None and 0<base-pbase<130*sc and len(boxes)==1: base=pbase
            pbase_new=base
            # 跨页续段
            if cutj and prevp or first and pi and prevp and not i['bul'] and not i.get('tags') and prevp['cont'] and abs(prevp['x0']-i['x0'])<3*sc and not re.search(r'[。！？!?；;：:…—\-]\s*$',prevp['txt']) :
                a,bb=prevp['txt'].rstrip()[-1:],t.lstrip()[:1]
                sp=' ' if re.match(r'[A-Za-z,.]',a) and re.match(r'[A-Za-z]',bb) else ''
                assert blocks[-1].endswith('</p>'); blocks[-1]=blocks[-1][:-4]+sp+rhtml(R,modal)+'</p>'; plain[-1]+=sp+t; stats['xpage']+=1
            else:
                lh=i['ls'][0]['b']-i['ls'][0]['top']; cls=[]
                if pb is not None and pbox is b:
                    sz=i['ls'][0]['s']; pit=pitch.get(i['ls'][0]['cs'][0]['f'].split('+')[-1].split('#')[0],1.42)
                    g=(i['ls'][0]['cs'][0]['b']-pbl)/sz-pit
                    if g>.35: cls.append('g' if g<1.9 else 'gg')
                elif blocks: cls.append('g')
                ind=max(0,((i['bul']['x0'] if i['bul'] else i['x0'])-base)/ (modal))
                st=f' style="margin-left:{round(ind*2)/2:g}em"' if ind>=.6 else ''
                tg=''.join(f'<span class="t t-{k}"></span>' for k in dict.fromkeys(i.get('tags',[])))
                bu=''
                if i['bul']:
                    bt=i['bul']['txt'].strip().replace('\uf0ae','★'); num=len(bt)>1
                    bu=f'<span class="bu">{rhtml([[bt,pg.style(i["bul"]["ls"][0]["cs"][0])]],modal)}</span>'; cls.append('li')
                blocks.append(f'<p{" class=%s"%chr(34)+" ".join(cls)+chr(34) if cls else ""}{st}>{bu}{tg}{rhtml(R,modal)}</p>')
                plain.append((i['bul']['txt'].strip()+' ' if i['bul'] else '')+t)
            pw=pg.p['w']; last=i['ls'][-1]
            prevp=dict(txt=t,x0=i['x0'],cont=last['x1']>max(se.get(i['s'],0)-1.6*last['s'],pw*.55))
            prevlast=norm(''.join(c['t'] for c in last['cs'])) if len(i['ls'])>1 else n
            first=False; pb=i['b']; pbl=last['cs'][0]['b']; pbox=b; pbase=pbase_new
    h=''.join(blocks); e['src']=src
    txt=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<span class="t [^>]*></span>','',h)))
    got=len(norm(txt)); 
    if got!=src: log.append((y,e['pg'],'LEN',src,got))
    stats['chars']+=src
    return h,'\n'.join(plain)
def google(imgs):
    from bs4 import BeautifulSoup
    s=BeautifulSoup(open('raw/2026.html',encoding='utf-8').read(),'html.parser'); out=[]; cur=None
    cssm={}
    for m in re.finditer(r'\.(c\d+)\{([^}]*)\}',str(s.style or '')): cssm[m[1]]=m[2]
    def sty(el): return dict(x.split(':',1) for x in ((el.get('style') or '')+';'+';'.join(cssm.get(c,'') for c in el.get('class',[]))).split(';') if ':' in x)
    def runs(el,hd=False):
        R=[]
        def w(n,a):
            for c in n.children:
                if isinstance(c,str): R.append([c.replace('\xa0',' '),dict(a)]) if c else None; continue
                if c.name=='br': R.append(['\n',dict(a)]); continue
                q=dict(a); z=sty(c); 
                if c.name=='a' and c.get('href'):
                    u=c['href']; m=re.search(r'[?&]q=([^&]+)',u)
                    if 'google.com/url' in u and m:
                        from urllib.parse import unquote; u=unquote(m[1])
                    q['a']=u
                if z.get('font-weight','').strip() in('700','bold','800','600'): q['b']=True
                elif z.get('font-weight'): q['b']=False
                if 'italic' in z.get('font-style',''): q['i']=True
                td=z.get('text-decoration','')
                if 'underline' in td: q['u']=True
                if 'line-through' in td: q['s']=True
                co=z.get('color','').strip(); 
                if co:
                    q['c']=co
                    if re.match(r'#[0-9a-f]{6}$',co):
                        v=[int(co[k:k+2],16) for k in(1,3,5)]
                        if max(v)-min(v)<12 and max(v)<=125: q['c']=None
                bg=z.get('background-color','').strip()
                if bg and bg not in('#ffffff','transparent'): q['bg']=bg
                fs=z.get('font-size','')
                if fs.endswith('pt'): q['sz']=float(fs[:-2])
                w(c,q)
        w(el,dict(b=False,i=False,c=None,bg=None,u=False,s=False,sz=11.0,a=None)); return R
    n0=0
    for el in s.body.find_all(['p','h1','h2','h3','h4','h5','h6','li','table']):
        if el.find_parent('table') or (el.name=='p' and el.find_parent('li')): continue
        t=el.get_text().replace('\xa0',' ')
        z=t.strip(); dl=re.match(r'^[@%\s]*(20\d\d\s*年\s*\d+\s*月\s*\d+\s*日|20\d\d-\d\d-\d\d|\d{1,2}/\d{1,2}/20\d\d)(\s*[（(].*[)）])?$',z)
        if (el.name=='h1' and z) or (dl and el.name!='li'):     # 有些日期没有设成标题，只是单独一行
            d=tdate(t,None,2026)
            if d or cur is None:
                cur=dict(y=d.year if d else 2026,pg=0,title=t.strip(),created=None,date=d,time='',b=[],plain=[],src=0); out.append(cur); continue
        if cur is None:
            if t.strip(): log.append(('g','before first',t[:50]))
            continue
        cur['src']+=len(norm(t))
        if not t.strip(): cur['gap']=cur.get('gap',0)+1; continue
        cl=[]; st=''
        g=cur.pop('gap',0)
        if g and cur['b']: cl.append('g' if g<2 else 'gg')
        R=runs(el); mod=11.0
        if el.name[0]=='h':
            for r in R: r[1]['b']=True
        bu=''
        if el.name=='li':
            cl.append('li'); lv=0; k=' '.join(el.parent.get('class',[])); m=re.search(r'-(\d+)(?:\s|$)',k); lv=int(m[1]) if m else 0
            ml=sty(el).get('margin-left','36pt'); lv=round(float(re.sub(r'[^\d.]','',ml) or 36)/36)-1
            if el.parent.name=='ol':
                start=int(el.parent.get('start',1)); ix=start+[x for x in el.parent.find_all('li',recursive=False)].index(el); mk=(f'{ix}.' if lv%3==0 else f'{chr(96+ix)}.')
            else: mk='•○▪'[max(0,lv)%3]
            bu=f'<span class="bu">{mk}</span>'; st=f' style="margin-left:{max(0,lv)*2+.5:g}em"'; cur['mk']=cur.get('mk',0)+len(mk)
        cur['b'].append(f'<p{" class=%s"%chr(34)+" ".join(cl)+chr(34) if cl else ""}{st}>{bu}{rhtml(R,mod)}</p>'); cur['plain'].append(t)
    for e in out:
        e['html']=''.join(e.pop('b')); e['text']='\n'.join(e.pop('plain'))
        g=len(norm(html.unescape(re.sub('<[^>]+>','',e['html']))))-e.get('mk',0)
        if g!=e['src']: log.append(('g',e['title'],'LEN',e['src'],g))
        stats['chars']+=e['src']
    return out
def one(y):
    stats.clear(); log.clear(); es,_=parse_year(y); im={}
    for e in es:
        e['html'],e['text']=entry_html(e,im); e['date']=edate(e['title'],e['created'],y); e.pop('pages')
    return es,im,dict(stats),list(log)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    al=[];IM={};S=collections.Counter();L=[]
    with ProcessPoolExecutor(6) as ex:
        for es,im,st,lg in ex.map(one,YR): al+=es; IM.update(im); print(es[0]['y'],st,lg)
        # stats/log 是各进程累计值，直接取最后一次会重复，改为下面串行统计
    G=google(IM); al+=G
    from md_early import early
    al=early()+al   # 2013–2014：只有 markdown
    # 年度 PDF 里没有、只存在于 markdown 导出里的日记
    md=open('raw/2025_md.md',encoding='utf-8').read()
    for sec in re.split(r'(?m)^# (?=1-12月/)',md):
        if sec.startswith('1-12月/%462025'):
            ls=sec.split('\n'); body=[l.strip() for l in ls[1:] if l.strip()]
            al.append(dict(y=2025,pg=0,title='%4/6/2025(支持孩子学习是为了其全面发展，而非仅追求分数成就)',created=None,date=date(2025,4,6),time='年度 PDF 里没有这篇，来自 markdown 导出',html=''.join(f'<p>{esc(l)}</p>' for l in body),text='\n'.join(body),src=0))
    pickle.dump((al,IM),open('all.pkl','wb'))
    print(len(al),'imgs',len(IM),sum(map(len,IM.values()))//1024,'KB','html',sum(len(e['html']) for e in al)//1024,'KB; google',len(G),dict(stats),log)
