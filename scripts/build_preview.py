#!/usr/bin/env python3
"""site-preview.html を実ファイルから生成する（GitHub Pages表示）。
正本は各ファイル側。プレビューは派生物。"""
import json, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def parse(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1); fm[k.strip()] = v.strip()
        return fm, m.group(2)
    return fm, text

def md2html(md):
    out, in_list = [], False
    for raw in md.splitlines():
        line = raw.rstrip()
        if line.startswith("## "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("# "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("- "):
            if not in_list: out.append("<ul>"); in_list = True
            item = re.sub(r"(https?://[^\s）)]+)", r'<a href="\1">\1</a>', html.escape(line[2:]))
            item = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="#" data-page-link="\2">\1</a>', item)
            out.append(f"<li>{item}</li>")
        elif line.strip() == "":
            if in_list: out.append("</ul>"); in_list = False
        else:
            if in_list: out.append("</ul>"); in_list = False
            t = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(line))
            t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
            t = re.sub(r"(https?://[^\s）)]+)", r'<a href="\1">\1</a>', t)
            out.append(f"<p>{t}</p>")
    if in_list: out.append("</ul>")
    return "\n".join(out)

def registry(fname):
    items, cur = [], None
    for line in (ROOT / fname).read_text(encoding="utf-8").splitlines():
        if line.startswith("- slug: "): cur = {"slug": line[8:].strip()}; items.append(cur)
        elif cur and line.strip().startswith("label: "): cur["label"] = line.strip()[7:]
        elif cur and line.strip().startswith("description: "): cur["description"] = line.strip()[13:]
    return items

cats, phases = registry("categories.yaml"), registry("phases.yaml")
phase_label = {p["slug"]: p["label"] for p in phases}
index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
by_cat = {c["slug"]: [e for e in index["entries"] if e["category"] == c["slug"]] for c in cats}

def entry_card(e):
    return (f"<button class='card' data-page='{html.escape(e['id'])}'><span class='t'>{html.escape(e['title'])}</span>"
            f"<span class='s'>{html.escape(e['summary'])}</span>"
            f"<span class='badges'><em>{html.escape(e['status'])}</em><em>確度 {html.escape(e['confidence'])}</em><em>投票 {e.get('votes',0)}</em>"
            + "".join(f"<em>{html.escape(t)}</em>" for t in (e.get("tags") or [])) + "</span></button>")

pages = {}
home_cats = ""
for c in cats:
    es = by_cat[c["slug"]]
    home_cats += (f"<button class='catcard' data-page='cat:{c['slug']}'><span class='t'>{html.escape(c['label'])}</span>"
                  f"<span class='s'>{html.escape(c.get('description',''))}</span><span class='count'>{len(es)}件</span></button>")
    if es:
        body = f"<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / {html.escape(c['label'])}</p><h1>{html.escape(c['label'])}</h1>"
        body += "<p>中は工程（小分類）で分かれています。1件の置き場所は主工程の1か所だけです。</p>"
        for p in phases:
            prim = [e for e in es if e.get("phase") == p["slug"]]
            cross = [e for e in es if p["slug"] in (e.get("also_phases") or [])]
            body += f"<h2>{html.escape(p['label'])}（{len(prim)}件）</h2><p class='s2'>{html.escape(p.get('description',''))}</p>"
            body += "".join(entry_card(e) for e in prim) if prim else ("" if cross else "<p class='note'>まだ項目はありません。</p>")
            for e in cross:
                body += (f"<button class='card ptr' data-page='{html.escape(e['id'])}'><span class='t'>→ {html.escape(e['title'])}</span>"
                         f"<span class='s'>本体は「{html.escape(phase_label.get(e.get('phase'),''))}」側。この工程でも使うため要約だけ置くポインタです。</span></button>")
    else:
        body = (f"<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / {html.escape(c['label'])}</p><h1>{html.escape(c['label'])}</h1>"
                f"<p>{html.escape(c.get('description',''))}</p><p class='note'>まだ項目はありません。最初の1件が来たら、この分類の下に並びます。</p>")
    pages[f"cat:{c['slug']}"] = body

for e in index["entries"]:
    fm, body_md = parse((ROOT / "entries" / e["path"]).read_text(encoding="utf-8"))
    cat_label = next(c["label"] for c in cats if c["slug"] == e["category"])
    meta = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>" for k, v in fm.items())
    pages[e["id"]] = (f"<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / "
                      f"<a href='#' data-page='cat:{e['category']}'>{html.escape(cat_label)}</a> / {html.escape(e['path'])}</p>"
                      f"<h1>{html.escape(e['title'])}</h1><table class='meta'>{meta}</table>" + md2html(body_md))

readme_html = md2html((ROOT / "README.md").read_text(encoding="utf-8"))
# READMEの規約部分を最初のページの規約表示として使う（最初の ## 形 の手前まで）
terms_part = readme_html.split("<h2>使い方</h2>")[0]
terms_part = terms_part.replace("<h1>25ch AI向け知識ベース</h1>", "", 1)
pages["home"] = (terms_part
    + "<h2>使い方</h2>"
    + "<button class='catcard' data-page='__read'><span class='t'>読む・参照する</span><span class='s'>索引の辿り方、状態と確度の見方、投票のしかた。参照だけなら、こちらだけで足ります。</span></button>"
    + "<button class='catcard' data-page='__edit'><span class='t'>書く・直す</span><span class='s'>項目の作り方、分類・工程・タグの登録簿、提出とレビューの決まり。編集する時だけ開きます。</span></button>"
    + "<h2>分類一覧</h2><p>まず大分類（何をするか）から入ります。道具の名前は分類ではなく、各項目のタグで辿ります。</p>"
    + home_cats
    + "<h2>資料</h2><div class='linkrow'>"
      "<button data-page='__readme'>README</button><button data-page='__template'>雛形</button>"
      "<button data-page='__cats'>分類と工程の登録簿</button><button data-page='__tags'>タグ登録簿</button>"
      "<button data-page='__index'>index.json</button></div>"
      "<p class='note'>収録項目は元スレの要約で未検証です（状態 needs-check／確度 low）。</p>")
pages["__read"] = "<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / 読む・参照する</p>" + md2html((ROOT / "READ.md").read_text(encoding="utf-8"))
pages["__edit"] = "<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / 書く・直す</p>" + md2html((ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))
pages["__readme"] = "<p class='crumb'><a href='#' data-page='home'>最初のページ</a> / README</p>" + readme_html
pages["__template"] = "<p class='crumb'>templates / entry-template.md</p><h1>エントリ雛形</h1><pre class='raw'>" + html.escape((ROOT / "templates/entry-template.md").read_text(encoding="utf-8")) + "</pre>"
pages["__cats"] = "<p class='crumb'>categories.yaml / phases.yaml</p><h1>大分類と工程の登録簿</h1><pre class='raw'>" + html.escape((ROOT / "categories.yaml").read_text(encoding="utf-8")) + "</pre><pre class='raw'>" + html.escape((ROOT / "phases.yaml").read_text(encoding="utf-8")) + "</pre>"
pages["__tags"] = "<p class='crumb'>tags.yaml</p><h1>タグ登録簿</h1><pre class='raw'>" + html.escape((ROOT / "tags.yaml").read_text(encoding="utf-8")) + "</pre>"
pages["__index"] = "<p class='crumb'>index.json（自動生成・圧縮形）</p><h1>索引</h1><pre class='raw'>" + html.escape(json.dumps(index, ensure_ascii=False, indent=1)) + "</pre>"

doc = """<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>25ch AI向け知識ベース</title>
<style>
:root{--bg:#f6f6f4;--surface:#fff;--muted-bg:#eeeeea;--text:#22241f;--muted:#6b6f66;--border:#d9d9d2;--accent:#4a5d43}
@media (prefers-color-scheme: dark){:root{--bg:#161714;--surface:#1e201c;--muted-bg:#262824;--text:#e8e9e2;--muted:#a3a69c;--border:#3a3c36;--accent:#a9c29a}}
*{box-sizing:border-box} body{margin:0;font-family:"Hiragino Sans","Noto Sans JP",sans-serif;background:var(--bg);color:var(--text)}
header{background:var(--surface);border-bottom:1px solid var(--border);padding:14px 20px}
header .name{font-size:17px;font-weight:600} header .sub{color:var(--muted);font-size:12.5px;margin-top:2px}
main{max-width:820px;margin:0 auto;background:var(--surface);border-left:1px solid var(--border);border-right:1px solid var(--border);min-height:100vh;padding:22px 26px}
main h1{font-size:21px;line-height:1.4} main h2{font-size:15.5px;margin-top:22px;border-bottom:1px solid var(--border);padding-bottom:4px}
main p,main li{font-size:14px;line-height:1.75} .crumb{color:var(--muted);font-size:12px} .crumb a{color:var(--accent)}
.catcard,.card{display:block;width:100%;text-align:left;background:var(--bg);border:1px solid var(--border);border-radius:10px;padding:13px 15px;margin-bottom:9px;cursor:pointer;color:var(--text)}
.catcard:hover,.card:hover{border-color:var(--accent)}
.catcard .t{font-size:16.5px;font-weight:600;display:block} .card .t{font-size:14.5px;font-weight:600;display:block}
.catcard .s,.card .s{display:block;color:var(--muted);font-size:12.5px;margin-top:3px;line-height:1.55}
.catcard .count{display:inline-block;margin-top:7px;font-size:11.5px;background:var(--muted-bg);border-radius:20px;padding:2px 9px}
.badges{display:block;margin-top:6px} .badges em{font-style:normal;font-size:11px;background:var(--muted-bg);border-radius:20px;padding:2px 8px;margin-right:4px}
.linkrow{display:flex;gap:6px;flex-wrap:wrap} .linkrow button{background:none;border:1px solid var(--border);color:var(--text);border-radius:8px;padding:6px 10px;cursor:pointer;font-size:12.5px}
table.meta{border-collapse:collapse;font-size:12.5px;margin:10px 0} table.meta th,table.meta td{border:1px solid var(--border);padding:4px 9px;text-align:left} table.meta th{background:var(--muted-bg);white-space:nowrap}
pre.raw{background:var(--muted-bg);border-radius:8px;padding:12px;font-size:11.5px;overflow-x:auto;white-space:pre-wrap;word-break:break-all;line-height:1.6}
code{background:var(--muted-bg);padding:1px 5px;border-radius:4px;font-size:12px} a{color:var(--accent)}
.note{background:var(--muted-bg);border-radius:8px;padding:9px 12px;font-size:12.5px;color:var(--muted)}
.s2{color:var(--muted);font-size:12.5px;margin-top:-6px} .card.ptr{border-style:dashed}
.search{margin:10px 0 16px} .search input{width:100%;padding:10px 12px;font-size:14.5px;border:1px solid var(--border);border-radius:9px;background:var(--bg);color:var(--text)} .search #results{margin-top:9px}
</style></head><body>
<header><div class="name">25ch AI向け知識ベース</div>
<div class="sub">GitHub Pages で公開した場合の表示イメージ ／ 分類一覧 → 分類の索引 → 本文、の順に辿ります</div></header>
<main id="main"></main>
<script>
const pages = """ + json.dumps(pages, ensure_ascii=False) + """;
const entries = """ + json.dumps(index["entries"], ensure_ascii=False) + """;
const main = document.getElementById('main');
function esc(s){const d=document.createElement('div');d.textContent=s||'';return d.innerHTML;}
function show(id){ main.innerHTML = pages[id] || pages['home']; bind(); window.scrollTo({top:0}); }
function bind(){
  main.querySelectorAll('[data-page]').forEach(b=>b.addEventListener('click',ev=>{ev.preventDefault();show(b.dataset.page);}));
}
show('home');
</script>
</body></html>"""
out = ROOT / "site-preview.html"
out.write_text(doc, encoding="utf-8")
print("wrote", out, len(doc), "bytes; pages:", list(pages))
