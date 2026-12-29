import re
from datetime import date
MO=dict(jan=1,feb=2,mar=3,apr=4,may=5,jun=6,jul=7,aug=8,sep=9,oct=10,nov=11,dec=12)

def tdate(t,created,y):
    """标题里的日期。年份默认取所在 PDF 的年份；只有当标题月日与 OneNote 创建日期几乎相同（≤3 天）时
    才信创建年份（页面放错了年份分区）。返回 None = 标题没写日期。"""
    s=re.sub(r'^[~@%#*!！\s]+','',t)
    def mk(Y,m,d):
        try: return date(Y,m,d)
        except ValueError: return None
    def yr(a,b):
        if created and mk(created.year,a,b) and abs((mk(created.year,a,b)-created).days)<=3: return mk(created.year,a,b)
        if created and a==12 and created.month==1 and created.day<=5 and created.year==y: return mk(y-1,a,b)
        return mk(y,a,b)
    m=re.match(r'(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日',s) or re.match(r'(20\d\d)[-/.](\d{1,2})[-/.](\d{1,2})',s)
    if m: return mk(int(m[1]),int(m[2]),int(m[3]))
    m=re.search(r'(\d{1,2})[/.](\d{1,2})[/.](20\d\d)',s)
    if m: return mk(int(m[3]),int(m[1]),int(m[2]))
    m=re.match(r'(\d{2})(\d{2})(20\d\d)$',s)
    if m: return mk(int(m[3]),int(m[1]),int(m[2])) if int(m[1])<=12 else None
    m=re.match(r'([A-Za-z]{3})[a-z]*\.?\s*(\d{1,2})(?:,\s*(20\d\d))?',s)
    if m and m[1].lower() in MO:
        a,b=MO[m[1].lower()],int(m[2]); return mk(int(m[3]),a,b) if m[3] else yr(a,b)
    m=re.match(r'(\d{1,2})\s*[/.月、]\s*(\d{1,2})',s)
    if m: return yr(int(m[1]),int(m[2]))
    m=re.search(r'(\d{1,2})/(\d{1,2})',s)
    if m and created:
        d=yr(int(m[1]),int(m[2]))
        if d and abs((d-created).days)<=10: return d
    return None
def edate(t,created,y):
    d=tdate(t,created,y)
    if d: return d
    return created if created and created.year==y else None
