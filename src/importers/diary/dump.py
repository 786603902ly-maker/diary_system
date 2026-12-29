import pdfplumber,sys,pickle,logging
from pdfminer.converter import PDFLayoutAnalyzer
logging.disable(logging.ERROR)
_rs=PDFLayoutAnalyzer.render_string; _rc=PDFLayoutAnalyzer.render_char
def rs(self,ts,*a,**k):
    self._tr=ts.render; return _rs(self,ts,*a,**k)
def rc(self,*a,**k):
    n=len(self.cur_item._objs); r=_rc(self,*a,**k)
    if getattr(self,'_tr',0)==2:
        for o in self.cur_item._objs[n:]: o.fontname+='#Bold'
    return r
PDFLayoutAnalyzer.render_string=rs; PDFLayoutAnalyzer.render_char=rc
y=sys.argv[1]
pdf=pdfplumber.open(f'raw/{y}.pdf'); out=[]
def walk(e):
    m=[(e.get('page_number'),m) if isinstance(m,int) else m for m in e.get('mcids',[])]
    return dict(t=e.get('type'),pg=e.get('page_number'),m=m,k=[walk(c) for c in e.get('children',[])])
for p in pdf.pages:
    out.append(dict(w=p.width,h=p.height,
     chars=[dict(t=c['text'],f=c['fontname'],s=c['size'],x0=c['x0'],x1=c['x1'],top=c['top'],b=c['bottom'],c=c['non_stroking_color'],m=c['mcid'],mx=c['matrix']) for c in p.chars],
     rects=[dict(x0=r['x0'],x1=r['x1'],top=r['top'],b=r['bottom'],c=r['non_stroking_color'],m=r.get('mcid')) for r in p.rects],
     lines=[(l['x0'],l['top'],l['x1'],l['bottom']) for l in p.lines],
     images=[dict(x0=i['x0'],x1=i['x1'],top=i['top'],b=i['bottom'],n=i['name'],src=i['srcsize'],m=i.get('mcid'),oid=getattr(i['stream'],'objid',None)) for i in p.images],
     annots=[(a['x0'],a['top'],a['x1'],a['bottom'],a.get('uri')) for a in p.annots if a.get('uri')]))
    p.close()
pickle.dump(dict(pages=out,st=pdf.structure_tree),open(f'{y}.pkl','wb'))
b=sum('#Bold' in c['f'] for p in out for c in p['chars']); print(y,'synthbold',b)
