"""把各本书的原始读书笔记 / 思维导图导入成 data/book-notes.json（「读书笔记」Tab 的真源）。

素材（都在 Google Drive，ID 见 SOURCES）：
  doc   —— 5 个读书笔记 Google 文档（P1/P2/K1/K2/K3），下载为 HTML，按 h1「##书名：」切书，
           书的顺序与 book-os.json 的 books[] b-001…b-040 一一对应。
  wx    —— 微信读书导出（纳瓦尔 / Same as Ever / 贪婪的多巴胺），「发表想法」= 我的想法。
  xmind —— mindcharts 文件夹里全部读书 .xmind（XMIND_BOOKS），保留节点的字色 / 加粗 / 底色；
           新版读 content.json，XMind 8 旧格式读 content.xml + styles.xml。
  mm    —— Drive 上的 .md 思维导图（纳瓦尔 / Same as Ever），[方括号] = 我的批注。

输出：{meta, books: {bookId: [ {src, kind, label, driveId, blocks: [[t, lv, html, mine], ...]} ]}}
  t: h1-h4 | li | p | th(我的想法，html=想法，q=原文)
  mine: 1 = 这一整行主要是我的批注/举例（按各来源的批注颜色 / [方括号] / 发表想法识别）
        2 = 没上色，但句式像我自己的举例（"比如我…""感悟："），属推测

用法：
  python3 src/importers/import_book_notes.py --html-dir DIR --xmind-dir DIR --mm-dir DIR
  （DIR 里文件名见 SOURCES 的 file 字段；xmind 需先解压成 DIR/<name>/content.json）
"""
import argparse, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import gdoc_html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 每个来源里"我的批注"用的颜色（不同文档我当年用的颜色不一样，逐个看样本后定的）
SOURCES = [
    # id, kind, file, label, driveId, mine colours, books (按 h1 顺序)
    dict(id='P1', kind='doc', file='P1.html', label='读书笔记文档 · 个人提升_为人处事 P1',
         driveId='1jmNQUAeFXAtIXbHM8VETwdepmexEwBJWf9edZ8NVw9I', mine=['#0070c0'],
         books=['b-001', 'b-002', 'b-003', 'b-004', 'b-005', 'b-006', 'b-007', 'b-008']),
    dict(id='P2', kind='doc', file='P2.html', label='读书笔记文档 · 个人提升_为人处事 P2',
         driveId='1rPPvJs5UocLODyeqF835xO6wr7Ii_F3SF56lIgJnvVo', mine=['#00ccff'],
         books=['b-009', 'b-010', 'b-011', 'b-012', 'b-013', 'b-014', 'b-015', 'b-016', 'b-017']),
    dict(id='K1', kind='doc', file='K1.html', label='读书笔记文档 · 知识面扩宽 P1',
         driveId='1RJJ3YU_X9pZIYH2scQc_VOHzQ_cgwoXmSXsY1eerN-A', mine=['#00ccff'],
         books=['b-018', 'b-019', 'b-020', 'b-021', 'b-022', 'b-023', 'b-024']),
    dict(id='K2', kind='doc', file='K2.html', label='读书笔记文档 · 知识面扩宽 P2',
         driveId='1WTjTg-sz9lJVzgSrLPqyYv8AFiDpwSGktzTVNe3sMe4', mine=['#00ccff'],
         books=['b-025', 'b-026', 'b-027', 'b-028', 'b-029', 'b-030', 'b-031', 'b-032', 'b-033']),
    dict(id='K3', kind='doc', file='K3.html', label='读书笔记文档 · 知识面扩宽 P3',
         driveId='1X3v7AKOh02JrxeA9TTRT8u_PuoWaqsrrXnKRKPtBOV4', mine=['#00ccff'],
         books=['b-034', 'b-035', 'b-036', 'b-037', 'b-038', 'b-039', 'b-040']),
    dict(id='wx-naval', kind='wx', file='naval.html', label='微信读书划线+想法 · 纳瓦尔宝典',
         driveId='15a-g3EWJPeztXyj2g_f8_m_kLcGegDOyzgwx_yvxP90', books=['b-041']),
    dict(id='wx-same', kind='wx', file='sameasever.html', label='微信读书划线+想法 · Same as Ever',
         driveId='1QUvwPnhhRZBujYZq27yMevKHcZmPz9BQYRp6fh00ZO8', books=['b-042']),
    dict(id='wx-dopa', kind='wx', file='dopamine.html', label='微信读书划线+想法 · 贪婪的多巴胺',
         driveId='1KyH-lcYW4ttpNXIaEwLlx__2EMpu_FvQsq-nv5xOxSA', books=['b-013']),
    dict(id='mm-naval', kind='mm', file='naval_mm.md', label='思维导图 · 纳瓦尔宝典',
         driveId='1rr1-gslqYU1NMfu1LEKL_HnJ_gyZXt89wv3B4q8yF84', books=['b-041']),
    dict(id='mm-same', kind='mm', file='sameasever_mm.md', label='思维导图 · Same as Ever',
         driveId='19eMvUQcmRlAR3y2uiNbOj-7yAmSAVpp9Zr6ByFrVo8w', books=['b-042']),
]

# mindcharts 文件夹（Drive 1gziBtAyCYrUsfpjRh07OV0EnvpaSYu5Q）里的 XMind：文件名 → bookId。
# 不是书的（1 个人规划 / template）和旧版本（Winning_v1）不收。同一本书多个版本时按列表顺序，第一个是默认显示。
XMIND_BOOKS = {
    '高效能人士的七个习惯': 'b-001', '财富自由之路': 'b-002', '被讨厌的勇气': 'b-003', '被讨厌的勇气_V2': 'b-003',
    '影响力': 'b-004', '穷查理宝典': 'b-005', '认知觉醒': 'b-006', '系统之美': 'b-007', '心流': 'b-008',
    '悉达多': 'b-010', 'winning 2024_v2': 'b-011', '卓有成效的管理者': 'b-012', '贪婪的多巴胺_v2': 'b-013',
    '学习之道': 'b-014', '掌控习惯': 'b-015', '金字塔原理': 'b-016', '远见': 'b-017',
    '中国历代政治得失': 'b-018', '置身事内': 'b-019', '真希望我父母读过这本书': 'b-021', '医生的修炼': 'b-023',
    '定投改变命运': 'b-029', '第一次当奶爸': 'b-030', '人类简史': 'b-031', '你是你吃出来的': 'b-032',
    '法制的细节': 'b-033', '医生的精进': 'b-034', '写给大家看的设计书': 'b-036', '芯片战争': 'b-038',
    '万历十五年': 'b-039',
    '于丹读《论语》': 'b-048', '亲密关系': 'b-049', '美国儿科学会育儿百科': 'b-050', '自控力': 'b-051', '读者梁文道': 'b-052',
}
# XMind 里"我的想法"的识别：有的图开头放了图例节点（"我的个人想法""我个人想到的例子"），
# 就用图例的颜色；其余按句子里有没有第一人称 / 联系到别的书来判断（各图配色不统一，没法只靠颜色）。
FIRST_PERSON = re.compile(r'((?<![自本忘超无唯])我|咱们|公司|TM|Tm|宝宝|柔柔|[Mm]icron|\bmy\b|\bI\b|\bour\b|\bwe\b|类似于|也就是|也是在|书中也|中也提|《[^》]+》(里|中|也))')
GUESS_START = re.compile(r'^[\s\d.、(（-]*(比如我|好比我|像我|我的想法|我觉得|我也|我们|类似于|也就是|e\.?g\.?\s|like )', re.I)
LEGEND_MINE = re.compile(r'^(我的个人想法|我个人想到的例子)$')

TREE_RE = re.compile(r'^[\s\u00a0│├└─┌┐┘┬┴┼|]+')

def visible(h):
    return html.unescape(re.sub(r'<[^>]+>', '', h.replace('<br>', '\n')))

def strip_tree(h):
    """去掉文字开头的 │ ├── └── 树形字符，返回 (新 html, 额外层级)。"""
    txt = visible(h)
    m = TREE_RE.match(txt)
    if not m or not re.search(r'[│├└]', m.group(0)): return h, 0
    pre = m.group(0)
    depth = pre.count('│') + (1 if re.search(r'[├└]', pre) else 0)
    n = len(pre)  # 要从可见文字里删掉的字符数
    out = []; i = 0
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<') or n <= 0:
            out.append(part); continue
        # part 是转义后的文本：逐个可见字符删
        toks = re.findall(r'&[a-zA-Z#0-9]+;|.', part, re.S)
        k = 0
        while k < len(toks) and n > 0:
            k += 1; n -= 1
        out.append(''.join(toks[k:]))
    h2 = ''.join(out)
    h2 = re.sub(r'<(b|i|u|span|mark)(?: [^>]*)?></\1>', '', h2)
    return h2, depth

def mark_mine(h, colours):
    total = len(visible(h).strip()) or 1
    mine = sum(len(visible(x).strip()) for x in re.findall(r'<span class="mine">(.*?)</span>', h, re.S))
    if not colours: return h, 1 if mine / total >= 0.6 else 0
    def rep(m):
        nonlocal mine
        mine += len(visible(m.group(2)).strip())
        return '<span class="mine">' + m.group(2) + '</span>'
    pat = re.compile(r'<span style="color:(' + '|'.join(re.escape(c) for c in colours) + r')">(.*?)</span>', re.S)
    h2 = pat.sub(rep, h)
    return h2, 1 if mine / total >= 0.6 else 0

GUESS_MINE = re.compile(r'^[-+·\s\d.、]*(比如我|比如在我|好比我|如我们|我们公司|感悟[:：]|结合到自己|我也要|我也可以|我觉得)')

TAG_ONLY = re.compile(r'^(啊|额|典|辟|★|☆|大开眼界|学到了|原来如此|有道理|特有感)$')

def tag_brackets(h):
    """【特有感】[啊] 这类反应标签变成小 chip；[较长的方括号话] = 我的批注。只改文字部分，不碰标签。"""
    def fix_text(t):
        t = re.sub(r'【([^】]{1,8})】', lambda m: '<span class="nt-tag">' + m.group(1) + '</span>', t)
        def br(m):
            inner = m.group(1)
            if re.fullmatch(r'[a-zA-Z]|\d+', inner): return m.group(0)   # 评论锚点 / 脚注
            if TAG_ONLY.match(inner) or len(inner) <= 2:
                return '<span class="nt-tag">' + inner + '</span>'
            return '<span class="mine">[' + inner + ']</span>'
        return re.sub(r'\[([^\[\]<>]{1,300})\]', br, t)
    return ''.join(part if part.startswith('<') else fix_text(part) for part in re.split(r'(<[^>]+>)', h))

def book_title_text(h):
    t = visible(h)
    t = re.sub(r'^#*\s*书名[:：]\s*', '', t).strip()
    return re.sub(r'^11\s+', '', t).rstrip('》').strip()

def import_doc(src, path):
    blocks = gdoc_html.convert(path)
    out = {}; cur = None; idx = -1
    for b in blocks:
        if b['t'] == 'h1' and '书名' in visible(b['h']):
            idx += 1
            cur = out.setdefault(src['books'][idx], {'title': book_title_text(b['h']), 'blocks': []})
            continue
        if cur is None: continue
        t = b['t'] if b['t'] in ('h2', 'h3', 'h4', 'li', 'p') else ('h2' if b['t'] == 'h1' else 'p')
        # 有的书整本是一个段落，用换行 + │├└ 树形字符排版：拆成一行一个 block
        lines = re.split(r'(?:\s*<br>\s*)+', b['h']) if '<br>' in b['h'] else [b['h']]
        in_tree = -1
        for ln in lines:
            h, extra = strip_tree(ln)
            if not visible(h).strip(): continue
            if extra: in_tree = extra
            elif in_tree >= 0: extra = in_tree + 1   # 树里的续行（例如…）挂在上一行下面
            h = tag_brackets(h)
            h, mine = mark_mine(h, src.get('mine'))
            if not mine and GUESS_MINE.search(visible(h).strip()):
                mine = 2   # 没上色，但按句式推测是我自己的举例/感悟（页面上用虚线区分）
            cur['blocks'].append([t if len(lines) == 1 else 'li', b['lv'] + extra, h, mine])
    assert idx + 1 == len(src['books']), (src['id'], idx + 1)
    return out

WX_RE = re.compile(r'^<b>(\d{4}/\d{2}/\d{2}) 发表想法</b>(.*?)(?:<br>\s*)+原文[:：](.*)$', re.S)

def import_wx(src, path):
    blocks = gdoc_html.convert(path)
    res = []
    for b in blocks[3:]:  # 前 3 行是书名/作者/笔记数
        m = WX_RE.match(b['h'].strip())
        if m:
            th = re.sub(r'^(\s*<br>\s*)+|(\s*<br>\s*)+$', '', m.group(2)).strip()
            q = re.sub(r'(\s*<br>\s*)+$', '', m.group(3)).strip()
            res.append(['th', 0, th, 1, m.group(1), q])
        else:
            t = 'h3' if b['t'].startswith('h') else 'li'
            res.append([t, 0, b['h'].strip(), 0])
    return {src['books'][0]: {'blocks': res}}

MM_TAG = re.compile(r'【!*([★☆][^】]*)】|\[([★☆][A-Za-z]+)\]')

def import_mm(src, path):
    res = []
    for line in open(path, encoding='utf8').read().splitlines():
        if not line.strip(): continue
        hm = re.match(r'^(#{1,4})\s*(.*)$', line)
        t, lv, body = 'li', 0, line
        if hm:
            t, body = 'h' + str(min(len(hm.group(1)) + 1, 4)), hm.group(2)
        else:
            m = TREE_RE.match(line)
            if m:
                pre = m.group(0)
                lv = pre.count('│') + pre.count('    ') + (1 if re.search(r'[├└]', pre) else 0)
                body = line[len(pre):]
            else:
                t = 'p'
        imp = '!!' in body
        body = body.replace('!!', '').strip()
        h = html.escape(body, quote=False)
        h = h.replace('⟦B⟧', '<b>').replace('⟦/⟧', '</b>')
        h = MM_TAG.sub(lambda m: '<span class="nt-tag">' + (m.group(1) or m.group(2)) + '</span>', h)
        # [方括号] = 我的批注
        mine_len = 0
        def rep(m):
            nonlocal mine_len
            mine_len += len(m.group(1))
            return '<span class="mine">[' + m.group(1) + ']</span>'
        h = re.sub(r'\[([^\[\]]+)\]', rep, h)
        if imp: h = '<span style="color:#d0021b"><b>' + h + '</b></span>'
        tot = len(visible(h).strip()) or 1
        res.append([t, lv, h, 1 if mine_len / tot >= 0.6 else 0])
    return {src['books'][0]: {'blocks': res}}

def _xm_color(c):
    if not c or not c.startswith('#'): return None
    c = c[:7].lower()
    return None if c in ('#000000', '#272727', '#00070a', '#333333', '#0a0e16', '#33332d') else c

def xmind8_to_json(path):
    """XMind 8 的 content.xml + styles.xml 转成和新版 content.json 一样的结构。"""
    import xml.etree.ElementTree as ET
    ns = {'x': 'urn:xmind:xmap:xmlns:content:2.0'}
    styles = {}
    sp = os.path.join(path, 'styles.xml')
    if os.path.exists(sp):
        for st in ET.parse(sp).getroot().iter('{urn:xmind:xmap:xmlns:style:2.0}style'):
            props = {}
            for child in st:
                for k, v in child.attrib.items():
                    k = k.replace('{http://www.w3.org/1999/XSL/Format}', 'fo:').replace('{http://www.w3.org/2000/svg}', 'svg:')
                    props[k] = v
            styles[st.get('id')] = props
    def conv(t):
        title = t.find('x:title', ns)
        d = {'title': title.text if title is not None else '', 'style': {'properties': styles.get(t.get('style-id'), {})}}
        notes = t.find('x:notes/x:plain', ns)
        if notes is not None and (notes.text or '').strip(): d['notes'] = {'plain': {'content': notes.text}}
        kids = []
        for tp in t.findall('x:children/x:topics', ns):
            if tp.get('type') == 'attached': kids += [conv(c) for c in tp.findall('x:topic', ns)]
        if kids: d['children'] = {'attached': kids}
        return d
    root = ET.parse(os.path.join(path, 'content.xml')).getroot()
    return [{'rootTopic': conv(sh.find('x:topic', ns))} for sh in root.findall('x:sheet', ns)]

def import_xmind_file(path):
    if os.path.exists(os.path.join(path, 'content.json')):
        d = json.load(open(os.path.join(path, 'content.json'), encoding='utf8'))
    else:
        d = xmind8_to_json(path)
    # 图例颜色
    legend = set()
    def scan(t):
        c = _xm_color(t.get('style', {}).get('properties', {}).get('fo:color'))
        if c and LEGEND_MINE.match((t.get('title') or '').strip()): legend.add(c)
        for ch in t.get('children', {}).get('attached', []): scan(ch)
    for sh in d: scan(sh['rootTopic'])
    res = []
    def fmt_run(text, props, base):
        p = dict(base); p.update(props or {})
        s = html.escape(text, quote=False).replace('\n', '<br>')
        if str(p.get('fo:font-weight', '')) in ('700', 'bold'): s = '<b>' + s + '</b>'
        if 'underline' in str(p.get('fo:text-decoration', '')): s = '<u>' + s + '</u>'
        c = _xm_color(p.get('fo:color'))
        if c in legend: s = '<span class="mine">' + s + '</span>'
        elif c and c != '#ffffff':
            r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
            if (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.72:   # 黄色/浅粉这类浅色字在白底上看不清：改成同色高亮底
                s = '<mark style="background:' + c + '">' + s + '</mark>'
            else:
                s = '<span style="color:' + c + '">' + s + '</span>'
        return s, c
    def walk(t, lv):
        props = t.get('style', {}).get('properties', {})
        runs = t.get('attributedTitle')
        title = t.get('title') or ''
        cols = []
        if runs and ''.join(r.get('text', '') for r in runs).strip() == title.strip():
            parts = []
            for r in runs:
                s_, c = fmt_run(r.get('text', ''), {k: v for k, v in r.items() if k != 'text'}, props); parts.append(s_); cols.append(c)
            h = ''.join(parts)
        else:
            h, c = fmt_run(title, {}, props); cols.append(c)
        fill = props.get('svg:fill', '') or ''
        fc = None
        if fill.startswith('#') and not (len(fill) == 9 and fill[7:] == '00'):
            fc = fill[:7].lower()
        if fc and fc != '#ffffff' and lv > 0:
            h = '<mark style="background:' + fc + (';color:#fff' if _xm_color(props.get('fo:color')) == '#ffffff' else '') + '">' + h + '</mark>'
        in_legend = any(c in legend for c in cols if c)
        mine = 0
        if in_legend: mine = 1
        elif lv > 1 and any(c and c != '#ffffff' for c in cols) and FIRST_PERSON.search(title): mine = 1
        elif lv > 1 and GUESS_START.search(title): mine = 2
        if mine == 1 and not in_legend:
            # 我的批注统一用批注蓝：去掉原来的字色/浅色高亮，只留加粗下划线
            h = '<span class="mine">' + re.sub(r'</?(mark|span)( [^>]*)?>', '', h) + '</span>'
        res.append(['h2' if lv == 0 else 'li', max(lv - 1, 0), h, mine])
        n = t.get('notes', {})
        if n:
            txt = (n.get('plain') or {}).get('content') or ''
            if txt.strip(): res.append(['p', lv, '📝 ' + html.escape(txt, quote=False).replace('\n', '<br>'), 1])
        for ch in t.get('children', {}).get('attached', []): walk(ch, lv + 1)
    for sheet in d: walk(sheet['rootTopic'], 0)
    return res, sorted(legend)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html-dir', required=True)
    ap.add_argument('--xmind-dir', required=True)
    ap.add_argument('--mm-dir', required=True)
    a = ap.parse_args()
    books = {}
    # XMind：--xmind-dir 下每个子目录是一个解压好的 .xmind，index.json = {driveFileId: 文件名}
    idx = json.load(open(os.path.join(a.xmind_dir, 'index.json'), encoding='utf8'))
    order = {k: i for i, k in enumerate(XMIND_BOOKS)}
    xm_sources = []
    for fid, fname in sorted(idx.items(), key=lambda kv: order.get(kv[1].replace('.xmind', '').strip(), 999)):
        name = fname.replace('.xmind', '').strip()
        bid = XMIND_BOOKS.get(name)
        if not bid: continue
        blocks, legend = import_xmind_file(os.path.join(a.xmind_dir, fid))
        books.setdefault(bid, []).append({'src': 'xm-' + fid[:8], 'kind': 'xmind', 'label': 'XMind 思维导图 · ' + name,
                                          'driveFileId': fid, 'blocks': blocks})
        xm_sources.append({'id': 'xm-' + fid[:8], 'kind': 'xmind', 'label': name, 'driveFileId': fid, 'mine': legend})
    for src in SOURCES:
        base = {'doc': a.html_dir, 'wx': a.html_dir, 'mm': a.mm_dir}[src['kind']]
        fn = {'doc': import_doc, 'wx': import_wx, 'mm': import_mm}[src['kind']]
        for bid, v in fn(src, os.path.join(base, src['file'])).items():
            entry = {'src': src['id'], 'kind': src['kind'], 'label': src['label'],
                     'driveId': src.get('driveId'), 'blocks': v['blocks']}
            if v.get('title'): entry['docTitle'] = v['title']
            books.setdefault(bid, []).append(entry)
    korder = {'xmind': 0, 'doc': 1, 'mm': 2, 'wx': 3}   # 有 XMind 的书默认显示 XMind（用户要求，更好读）
    for bid in books: books[bid].sort(key=lambda e: korder[e['kind']])   # sort 稳定，同类保持原顺序
    out = {'meta': {
        'generatedBy': 'src/importers/import_book_notes.py',
        'legend': '保留我当年在文档/XMind 里的加粗、字色、底色；我的批注与举例统一显示为「批注蓝」底色（各文档我当年用的颜色不同：P1 深蓝、P2/K 系列青色、XMind 按各图的颜色；微信读书里的「发表想法」、思维导图里的 [方括号] 也算我的批注）。',
        'sources': [{k: s.get(k) for k in ('id', 'kind', 'label', 'driveId', 'mine')} for s in SOURCES] + xm_sources},
        'books': books}
    p = os.path.join(ROOT, 'data', 'book-notes.json')
    json.dump(out, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    n = sum(len(e['blocks']) for v in books.values() for e in v)
    print('books', len(books), 'blocks', n, 'bytes', os.path.getsize(p))

if __name__ == '__main__':
    main()
