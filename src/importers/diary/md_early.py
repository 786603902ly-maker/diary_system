"""2013–2014 年的日记：Drive「日记」文件夹里只有 markdown（没有 PDF），用 raw/2013.md、raw/2014.md（即 2013merged.md / 2014merged.md）。
保留 **加粗** 和 ==高亮==；日期、星期、时刻来自原文件名（文件名里的 / 和 : 当年被去掉了，这里补回）。"""
import re,html
from datetime import date
WD='monday tuesday wednesday thursday friday saturday sunday'.split()
def line(s):
    """按 ** 和 == 逐个开关；行尾自动关闭。返回 (html, 纯文字)"""
    out=[]; plain=[]; b=h=False
    for tk in re.split(r'(\*\*|==)',s):
        if tk=='**': b=not b
        elif tk=='==': h=not h
        elif tk:
            x=html.escape(tk,quote=False); plain.append(tk)
            if b: x=f'<b>{x}</b>'
            if h: x=f'<mark style="background:#ffff00">{x}</mark>'
            out.append(x)
    t=''.join(out).replace('</b><b>','').replace('</mark><mark style="background:#ffff00">','')
    return t,''.join(plain),b or h
def split_md(n,months):
    """文件名开头的数字 → 月、日；用所在文件夹的月份消除歧义（122 = 12/2 还是 1/22）"""
    m=re.match(r'(\d+)月(\d+)日',n)
    if m: return int(m[1]),int(m[2]),n[m.end():]
    m=re.match(r'\d{2,4}',n); s=m[0]
    c=[(int(s[:i]),int(s[i:])) for i in (1,2) if s[i:] and s[i]!='0' and int(s[:i]) in months and 1<=int(s[i:])<=31]
    assert len(c)==1,(n,c)
    return *c[0],n[m.end():]
def clock(r):
    r=re.sub(r'\b(\d{1,2})(\d\d)(?=\s*(?:am|pm)\b)',r'\1:\2',r,flags=re.I)
    return re.sub(r'\b(\d\d)(\d\d)\b',r'\1:\2',r)
def parse(y,path):
    t=open(path,encoding='utf-8').read(); out=[]
    ps=re.split(r'(?m)^# (20\d\d年[^\n/]*/[^\n]*\.md)$',t); assert not ps[0].strip()
    for name,body in zip(ps[1::2],ps[2::2]):
        d,f=name.split('/',1); f=f[:-3]
        a=[int(x) for x in re.findall(r'\d+',d.split('年')[1])]; months=range(a[0],a[-1]+1)
        pre=re.match(r'^\([^)]*\)',f); pre=pre[0] if pre else ''
        mo,da,rest=split_md(f[len(pre):],months); dt=date(y,mo,da)
        w=re.search('|'.join(WD),rest,re.I)
        if w and WD.index(w[0].lower())!=dt.weekday(): print('星期对不上',name,dt)
        seq=re.match(r'^(?:--| )(\d)$',rest); rest=clock(re.sub(r'\s+',' ',rest)) if not seq else f' ({seq[1]})'
        P=[];pl=[];gap=0
        for l in body.split('\n'):
            s=l.replace('\xa0',' ').strip()
            if not s: gap+=1; continue
            h,p,odd=line(s)
            if odd: print('标记未闭合',name,s[:50])
            cl='' if not gap or not P else ' class="g"' if gap<3 else ' class="gg"'
            P.append(f'<p{cl}>{h}</p>'); pl.append(p); gap=0
        n=lambda x:re.sub(r'\s','',x)
        src=n(re.sub(r'\*\*|==','',body).replace('\xa0',' ')); got=n(html.unescape(re.sub(r'<[^>]+>','',''.join(P))))
        if src!=got: print('LEN',name,len(src),len(got))
        out.append((dt,1 if seq or '--' in rest else 0,len(out),dict(y=y,pg=0,title=(pre+' '+f'{mo}/{da}'+rest).strip(),created=None,date=dt,time=f'原文件：{name}',html=''.join(P),text='\n'.join(pl),src=len(src))))
    return [o[3] for o in sorted(out,key=lambda o:o[:3])]
def early(raw='raw'): return parse(2013,f'{raw}/2013.md')+parse(2014,f'{raw}/2014.md')
if __name__=='__main__':
    for e in early(): print(e['date'],e['title'],e['src'],e['html'].count('<b>'),e['html'].count('<mark'))
