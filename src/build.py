#!/usr/bin/env python3
"""构建 index.html：把 data/mind-os.json + data/book-os.json 一起内联进模板，
生成自包含单文件网页（日记 Mind OS 与读书 Book OS 合并在同一个页面/同一个 Artifact 里）。

同时生成 site/：GitHub Pages 用的可安装版本（PWA）——同一份页面内容，额外加上
<!doctype>/<head>、manifest、图标和 service worker。Artifact 版不加这些，因为 Artifact
跑在 claude.ai 的 iframe 里，浏览器只看顶层页面的 manifest，加了也没用。
用法：python3 src/build.py
"""
import json
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIND_OS_FILE = ROOT / "data" / "mind-os.json"
BOOK_OS_FILE = ROOT / "data" / "book-os.json"
SUMMARIES_FILE = ROOT / "data" / "book-summaries.json"
NOTES_FILE = ROOT / "data" / "book-notes.json"
TEMPLATE_FILE = ROOT / "src" / "template.html"
PWA_DIR = ROOT / "src" / "pwa"
OUT_FILE = ROOT / "index.html"
PRIVATE_CTX = ROOT / "data" / "private" / "case-context.json"  # 案例当天日记原文，只进私密 Artifact，不进仓库
PRIVATE_OUT = ROOT / "index.private.html"
CASE_DIARY = ROOT / "data" / "case-diary.json"  # 案例 → 日记本页面编号/段落（只有编号，公开版也用）
DIARY_FILE = ROOT / "data" / "private" / "diary.json"  # 日记本全文，只进私密 Artifact，不进仓库
DIARY_IMG = ROOT / "data" / "private" / "diary-img"
PRIVATE_DIR = ROOT / "private-site"  # 私密 Artifact 的发布目录（index.html + diary.json + diary-img/），gitignore
SITE_DIR = ROOT / "site"

PWA_HEAD = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#2f6b57">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="知识宇宙">
<script>
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function(){ navigator.serviceWorker.register('sw.js').catch(function(){}); });
  }
</script>
"""


# 以前由 Artifact 工具自动包在外面的几行样式；现在按文件发布，自己带上，表现保持一致（iOS 安全区留白）
PRIVATE_HEAD_CSS = """<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>
"""


def inline_json(data):
    json_str = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 防止 </script> 提前结束内联脚本标签
    return json_str.replace("</script>", "<\\/script>")


def build_site(page):
    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)
    # 图标是 src/pwa/make_icons.py 一次性生成后提交进仓库的 PNG，构建时只复制，不依赖 Pillow
    shutil.copytree(PWA_DIR / "icons", SITE_DIR / "icons")
    # 页面内容里的 <title>/<meta>/<style> 紧跟在 <head> 里，遇到第一个 <div> 时浏览器自动进入 <body>
    (SITE_DIR / "index.html").write_text(PWA_HEAD + page + "\n</html>\n", encoding="utf-8")
    shutil.copy(PWA_DIR / "manifest.webmanifest", SITE_DIR / "manifest.webmanifest")
    sw = (PWA_DIR / "sw.js").read_text(encoding="utf-8").replace("__BUILD_ID__", str(int(time.time())))
    (SITE_DIR / "sw.js").write_text(sw, encoding="utf-8")
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")


def main():
    mind_os = json.loads(MIND_OS_FILE.read_text(encoding="utf-8"))
    book_os = json.loads(BOOK_OS_FILE.read_text(encoding="utf-8"))
    summaries = json.loads(SUMMARIES_FILE.read_text(encoding="utf-8"))
    notes = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    template = TEMPLATE_FILE.read_text(encoding="utf-8")

    links = json.loads(CASE_DIARY.read_text(encoding="utf-8")) if CASE_DIARY.exists() else {}
    for p in mind_os["principles"]:
        for c in p.get("cases", []):
            nb = links.get(f"{p['id']}|{c['date']}|{c['text']}")
            if nb:
                c["nb"] = nb

    out = template.replace("__MIND_OS_DATA__", inline_json(mind_os))
    out = out.replace("__BOOK_OS_DATA__", inline_json(book_os))
    out = out.replace("__BOOK_SUMMARIES_DATA__", inline_json(summaries))
    out = out.replace("__BOOK_NOTES_DATA__", inline_json(notes))
    OUT_FILE.write_text(out, encoding="utf-8")
    build_site(out)

    # 私密版（发布到 Artifact）：把案例的当天日记原文并进去；公开仓库/Pages 版不带原文
    if PRIVATE_CTX.exists():
        ctx = json.loads(PRIVATE_CTX.read_text(encoding="utf-8"))
        priv = json.loads(json.dumps(mind_os))
        priv.setdefault("meta", {})["privateContext"] = True
        priv["meta"]["diaryBook"] = DIARY_FILE.exists()
        n = 0
        for p in priv["principles"]:
            for c in p.get("cases", []):
                k = f"{p['id']}|{c['date']}|{c['text']}"
                if k in ctx:
                    c["context"] = ctx[k]; n += 1
        pout = template.replace("__MIND_OS_DATA__", inline_json(priv))
        pout = pout.replace("__BOOK_OS_DATA__", inline_json(book_os))
        pout = pout.replace("__BOOK_SUMMARIES_DATA__", inline_json(summaries))
        pout = pout.replace("__BOOK_NOTES_DATA__", inline_json(notes))
        PRIVATE_OUT.write_text(pout, encoding="utf-8")
        shutil.rmtree(PRIVATE_DIR, ignore_errors=True)
        PRIVATE_DIR.mkdir()
        (PRIVATE_DIR / "index.html").write_text(
            '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n' + PRIVATE_HEAD_CSS + pout + "\n</html>\n", encoding="utf-8")
        if DIARY_FILE.exists():
            shutil.copy(DIARY_FILE, PRIVATE_DIR / "diary.json")
            shutil.copytree(DIARY_IMG, PRIVATE_DIR / "diary-img")
        print(f"private build {PRIVATE_OUT} with {n} case contexts")

    distilled = sum(1 for b in book_os["books"] if b.get("status") != "queued")
    print(
        f"built {OUT_FILE} ({len(out)/1024:.1f} KB) + {SITE_DIR}/ (PWA) | "
        f"mind-os: principles={len(mind_os['principles'])}, lifeRecords={len(mind_os.get('lifeRecords', []))} | "
        f"book-os: books={len(book_os['books'])} (distilled/in-progress={distilled}), "
        f"universalTruths={len(book_os['universalTruths'])} | "
        f"summaries: books={sum(1 for r in summaries['rows'] if r['kind'] == 'book')} "
        f"(claude={sum(1 for r in summaries['rows'] if r['kind'] == 'book' and r.get('by') == 'claude')})"
    )


if __name__ == "__main__":
    main()
