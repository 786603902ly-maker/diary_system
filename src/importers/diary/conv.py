import pickle,re,collections,json,html,io,base64,sys
from datetime import date
from PIL import Image
YR=list(range(2015,2026))
D1=re.compile(r'(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日')
MON={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
D2=re.compile(r'(\w+)\s+(\d{1,2}),\s*(\d{4})')
TM=re.compile(r'^\s*(上午|下午)?\s*\d{1,2}:\d{2}\s*(AM|PM)?\s*$',re.I)
BUL=re.compile(r'^(?:[•○▪●■□◆➢·o\-\uf0ae]|\(?[0-9０-９]{1,2}[.)、）]|\(?[a-zA-Z][.)]|\(?[ivxIVX]{1,4}[.)]|[①-⑳]|[一二三四五六七八九十]{1,2}[、.])$')
def pdate(t):
    m=D1.search(t)
    if m: return date(*map(int,m.groups()))
    m=D2.search(t)
    if m and m[1] in MON: return date(int(m[3]),MON[m[1]],int(m[2]))
def hexc(c):
    if c is None: return None
    if isinstance(c,(int,float)): c=(c,)
    c=[min(1,max(0,float(v))) for v in c]
    if len(c)==1:c=c*3
    if len(c)!=3:return None
    return '#%02x%02x%02x'%tuple(round(v*255) for v in c)
LAT=re.compile(r'[A-Za-z0-9,.;:!?%)\]"\'&/+-]')
def cw(c): return c['x1']-c['x0']
def color(c):
    h=hexc(c['c'])
    if not h:return None
    r,g,b=[int(h[i:i+2],16) for i in(1,3,5)]
    if max(r,g,b)-min(r,g,b)<12 and max(r,g,b)<=125: return None   # 黑/深灰 = 正文默认色
    return h
class Pg:
    def __init__(s,p):
        s.p=p; s.by=collections.defaultdict(list)
        for c in p['chars']: s.by[c['m']].append(c)
        s.hl=[];s.thin=[]
        for r in p['rects']:
            w=r['x1']-r['x0'];h=r['b']-r['top'];c=hexc(r['c'])
            if h<2 and w>2: s.thin.append(r)
            elif h>=2:
                if c!='#ffffff': s.hl.append((r,c))
        for l in p['lines']:
            if abs(l[1]-l[3])<1: s.thin.append(dict(x0=min(l[0],l[2]),x1=max(l[0],l[2]),top=l[1],b=l[3],ln=1))
    def style(s,c):
        x=(c['x0']+c['x1'])/2; h=c['b']-c['top']; y=(c['top']+c['b'])/2
        st=dict(b='Bold' in c['f'],i=abs(c['mx'][2])>.05*abs(c['mx'][0] or 1) or 'Italic' in c['f'],c=color(c),bg=None,u=False,s=False,sz=c['s'],a=None)
        for r,col in s.hl:
            if r['x0']-.3<=x<=r['x1']+.3 and r['top']<=y<=r['b']: st['bg']=col
        for r in s.thin:
            if r.get('ln'): continue
            if r['x0']-.5<=x<=r['x1']+.5:
                if c['top']+h*.30<=r['top']<=c['top']+h*.68: st['s']=True
                elif c['top']+h*.68<r['top']<=c['b']+h*.25: st['u']=True
        for a in s.p['annots']:
            if a[0]-.5<=x<=a[2]+.5 and a[1]-1<=y<=a[3]+1: st['a']=a[4]
        return st
def lines_of(chars):
    ls=[]
    for c in chars:      # 流顺序；基线变化即换行
        y=c['b']
        if ls and abs(ls[-1]['b']-y)<=max(1.2,.55*max(c['s'],ls[-1]['s'])) and c['x0']>=ls[-1]['x1']-3: 
            l=ls[-1]; l['cs'].append(c); l['x1']=max(l['x1'],c['x1']); l['s']=max(l['s'],c['s']); l['top']=min(l['top'],c['top']); l['b']=max(l['b'],c['b'])
        else: ls.append(dict(cs=[c],b=c['b'],top=c['top'],x0=c['x0'],x1=c['x1'],s=c['s']))
    return ls
def runs_of(pg,ls,edge):
    out=[]
    def put(t,st):
        if out and out[-1][1]==st: out[-1][0]+=t
        else: out.append([t,st])
    for i,l in enumerate(ls):
        if i:
            pr=ls[i-1]; a=pr['cs'][-1]; b=l['cs'][0]
            w=0      # 下一行第一个词的宽度
            for c in l['cs']:
                if w and not LAT.match(c['t']): break
                w+=cw(c)
                if not re.match(r'[A-Za-z0-9]',c['t']): break
            st=pg.style(a)
            if pr['x1']+w+1.0*l['s']<edge: put('\n',st)
            elif LAT.match(a['t']) and re.match(r'[A-Za-z0-9(]',b['t']) and re.match(r'[A-Za-z,.;:!?)]',a['t']): put(' ',st)
        pc=None
        for c in l['cs']:
            # OneNote 导出时空格常常只留下字距、没有空格字符：按间距补回（中英文之间约 0.24em 是自动间距，不算）
            if pc is not None and not pc['t'].isspace() and not c['t'].isspace():
                g=(c['x0']-pc['x1'])/max(c['s'],1)
                if g>.42 or (g>.15 and ord(pc['t'][0])<0x250 and ord(c['t'][0])<0x250): put(' ',pg.style(pc))
            put(c['t'],pg.style(c)); pc=c
    return out
icons={}
def load_icons():
    ic={2016:{89:'star',122:'todo',157:'q',164:'done'},2017:{35:'star',250:'todo',263:'dot'},2018:{89:'dot',103:'todo',147:'star',242:'q'},2019:{107:'star',196:'todo'},2020:{17:'done',36:'star'},2021:{25:'star',150:'done',152:'todo'},2022:{40:'star',43:'q',61:'dot',165:'todo',238:'done'},2023:{70:'star'},2024:{26:'star'}}
    return ic
ICON=load_icons()
def parse_year(y):
    d=pickle.load(open(f'{y}.pkl','rb')); st_by=collections.defaultdict(list)
    for e in d['st']: st_by[e.get('page_number')].append(e)
    entries=[]; stats=collections.Counter()
    for pn,p in enumerate(d['pages'],1):
        pg=Pg(p); H=p['h']; items=[]; sect=0; used=set()
        figm=set()
        def leaf(e,sid,cell=None):
            t=e['type']; ms=[m for m in e.get('mcids',[])]
            cs=[c for m in ms for c in pg.by.get(m,[])]
            for m in ms: used.add(m)
            if cs and any(c['t'].strip() for c in cs):
                ls=lines_of(cs); items.append(dict(k='p',s=sid,ls=ls,x0=min(l['x0'] for l in ls),x1=max(l['x1'] for l in ls),top=min(l['top'] for l in ls),b=max(l['b'] for l in ls),cell=cell,txt=''.join(c['t'] for c in cs)))
            for c in e.get('children',[]): leaf(c,sid,cell)
        def table(e,sid):
            cells=[]
            def w(e):
                if e['type'] in('TD','TH'):
                    n0=len(items); leaf(e,sid,cell=1); its=items[n0:]; del items[n0:]
                    cells.append((e['type'],its))
                else:
                    for c in e.get('children',[]): w(c)
            w(e); ys=[i for _,c in cells for i in c]
            if ys: items.append(dict(k='t',s=sid,cells=cells,x0=min(i['x0'] for i in ys),x1=max(i['x1'] for i in ys),top=min(i['top'] for i in ys),b=max(i['b'] for i in ys)))
        def top(e,sid):
            for c in e.get('children',[]):
                if c['type']=='Table': table(c,sid)
                elif c.get('children') and c['type']!='P': top(c,sid)
                else: leaf(c,sid)
        for sid,e in enumerate(st_by[pn]):
            if e['type']=='Table': table(e,sid)
            elif e['type'] in('Sect','Div'): top(e,sid)
            else: leaf(e,sid)
        miss=[m for m in pg.by if m not in used and any(c['t'].strip() for c in pg.by[m])]
        for m in miss:
            cs=pg.by[m]; ls=lines_of(cs); stats['untagged']+=1
            items.append(dict(k='p',s=-1,ls=ls,x0=min(l['x0'] for l in ls),x1=max(l['x1'] for l in ls),top=min(l['top'] for l in ls),b=max(l['b'] for l in ls),cell=None,txt=''.join(c['t'] for c in cs)))
        # 页脚
        def foot(i): return i['k']=='p' and i['top']>H-30 and (not i['txt'].strip() or re.search(r'分区.*第\s*\d+\s*页',i['txt']))
        ft=[i for i in items if foot(i)]; stats['foot']+=sum(len(re.sub(r'\s','',i['txt'])) for i in ft)
        items=[i for i in items if i not in ft]
        # 日期行
        dt=None
        for i in items:
            if i['k']=='p' and i['top']<H*.25 and len(i['txt'])<45 and pdate(i['txt']) and any(j['k']=='p' and TM.match(j['txt']) and abs(j['top']-i['top'])<6 for j in items): dt=i;break
        ent=None
        if dt:
            tm=[j for j in items if j['k']=='p' and TM.match(j['txt']) and abs(j['top']-dt['top'])<6][0]
            ds=dt['ls'][0]['s']; tt=[i for i in items if i['k']=='p' and i['b']<=dt['top']+4 and i['ls'][0]['s']>ds*1.3]
            title=' '.join(i['txt'].strip() for i in sorted(tt,key=lambda i:i['top']))
            items=[i for i in items if i is not dt and i is not tm and i not in tt]
            ent=dict(y=y,pg=pn,title=title,created=pdate(dt['txt']),time=(dt['txt'].strip()+' '+tm['txt'].strip()),scale=ds/9.0,base=dt['x0'],pages=[])
            entries.append(ent); stats['head']+=sum(len(re.sub(r'\s','',i['txt'])) for i in tt+[dt,tm])
        if not entries: entries.append(dict(y=y,pg=pn,title='',created=None,time='',scale=1,base=40,pages=[])); stats['nohead']+=1
        # 图片
        for im in p['images']:
            k=ICON.get(y,{}).get(im['oid'])
            items.append(dict(k='i' if k else 'f',icon=k,s=None,x0=im['x0'],x1=im['x1'],top=im['top'],b=im['b'],oid=im['oid'],src=im['src']))
        entries[-1]['pages'].append((pg,items,pn))
    return entries,stats
def norm(t): return re.sub(r'\s','',t)
if __name__=='__main__':
    for y in YR:
        es,st=parse_year(y); print('==',y,len(es),dict(st))
        for e in es:
            print('  ',e['pg'],len(e['pages']),e['created'],'|',e['title'][:50],'| n',sum(len(norm(i.get('txt',''))) for _,its,_ in e['pages'] for i in its))
