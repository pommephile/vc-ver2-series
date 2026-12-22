#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Embed the produced figures (figures/MANIFEST.json) into the HTML pages."""
import html, json, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
STYLE = """<style id="figcss">
.figures{margin:2.2em 0 2.6em;padding:0}
.figures h2{font-size:1.25em;margin:0 0 .8em}
figure.fig{margin:0 0 1.6em;padding:0}
figure.fig img{display:block;width:100%;height:auto;border:1px solid rgba(0,0,0,.12);background:#fff}
figure.fig figcaption{margin-top:.55em;font-size:.88em;line-height:1.65}
.figen{display:block;font-weight:600}
.figja{display:block;opacity:.8}
.fignote{display:block;font-size:.88em;opacity:.65;margin-top:.25em}
.figid{display:block;font-size:.8em;opacity:.55;margin-top:.25em}
</style>
"""

def parse_caption(path):
    t = open(path, encoding="utf-8").read().strip()
    parts = re.split(r"(?m)^(JA|EN|NOTE):\s*", t)
    d = {}
    if parts and parts[0].strip():
        d["NOTE"] = parts[0].strip()
    for i in range(1, len(parts) - 1, 2):
        d[parts[i]] = parts[i + 1].strip()
    return d

def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return w, h

def target_files(src):
    """Map manifest source to page files (relative to ROOT)."""
    if src.startswith("vc-ver2-synthesis-20261221/"):
        base = src.split("/", 1)[1]
        if base == "SYNTHESIS.md":
            return ["reading/SYNTHESIS.html"]
        if base.endswith(".html"):
            stem = base[:-5]
            if stem.startswith("OVERVIEW_") and stem.endswith("_JA"):
                return ["reading/" + stem + ".html", "reading/" + stem[:-3] + "_EN.html"]
            return ["reading/" + base]
        raise SystemExit("unexpected source: " + src)
    base = os.path.basename(src).rsplit(".", 1)[0]
    return ["html/" + base + ".html"]

def build_block(figs, lang):
    out = ['<section class="figures" id="figures">']
    out.append("<h2>%s</h2>" % ("Figures" if lang == "en" else "図"))
    for f in figs:
        cap = f["_cap"]
        img = f["file"]; svg = f.get("svg")
        w, h = png_size(os.path.join(FIG, img))
        alt = html.escape(cap.get("EN") or cap.get("JA") or f["id"], quote=True)
        out.append('<figure class="fig" id="fig-%s">' % f["id"])
        if svg:
            out.append('<a href="../figures/%s"><img src="../figures/%s" alt="%s" width="%d" height="%d"></a>'
                       % (svg, img, alt, w, h))
        else:
            out.append('<img src="../figures/%s" alt="%s" width="%d" height="%d">' % (img, alt, w, h))
        out.append('<figcaption>')
        if lang == "en":
            if cap.get("EN"): out.append('<span class="figen">%s</span>' % html.escape(cap["EN"]))
            if cap.get("JA"): out.append('<span class="figja" lang="ja">%s</span>' % html.escape(cap["JA"]))
        else:
            if cap.get("JA"): out.append('<span class="figen" lang="ja">%s</span>' % html.escape(cap["JA"]))
        if cap.get("NOTE"):
            out.append('<span class="fignote">NOTE: %s</span>' % html.escape(cap["NOTE"]))
        links = []
        links.append('<a href="../figures/%s">PNG</a>' % img)
        if svg:
            links.append('<a href="../figures/%s">SVG</a>' % svg)
        links.append('<a href="../figures/index.html">figure index</a>')
        out.append('<span class="figid">%s · %s</span>' % (f["id"], " · ".join(links)))
        out.append('</figcaption></figure>')
    out.append("</section>\n")
    return "\n".join(out)

def main():
    man = json.load(open(os.path.join(FIG, "MANIFEST.json"), encoding="utf-8"))
    pages = {}
    for f in man["figures"]:
        capf = f.get("caption")
        f["_cap"] = parse_caption(os.path.join(FIG, capf)) if capf else {}
        for page in target_files(f["source"]):
            pages.setdefault(page, []).append(f)
    for page in sorted(pages):
        p = os.path.join(ROOT, page)
        if not os.path.isfile(p):
            raise SystemExit("missing page: " + page)
        t = open(p, encoding="utf-8").read()
        # strip previous embedding (idempotent)
        t = re.sub(r'<style id="figcss">.*?</style>\s*', "", t, flags=re.S)
        t = re.sub(r'<section class="figures" id="figures">.*?</section>\s*', "", t, flags=re.S)
        m = re.search(r'<html[^>]*\blang="([a-zA-Z-]+)"', t)
        lang = "en" if (m and m.group(1).lower().startswith("en")) else "ja"
        if page.startswith("html/"):
            anchor = '<div class="f-footer">'
        elif page == "reading/SYNTHESIS.html":
            anchor = "</main>"
        elif page.startswith("reading/OVERVIEW_") or page.startswith("reading/COLUMN_"):
            anchor = "<footer"
        else:
            anchor = "</main>"
        i = t.find(anchor)
        if i < 0:
            for alt in ("</main>", "</body>"):
                i = t.find(alt)
                if i >= 0:
                    break
        if i < 0:
            raise SystemExit("anchor %s not found in %s" % (anchor, page))
        block = build_block(pages[page], lang)
        t = t[:i] + block + t[i:]
        if "</head>" not in t:
            raise SystemExit("no </head> in " + page)
        t = t.replace("</head>", STYLE + "</head>", 1)
        open(p, "w", encoding="utf-8").write(t)
    build_figure_index(man)
    print("embedded %d figures across %d pages" % (sum(len(v) for v in pages.values()), len(pages)))

def build_figure_index(man):
    rows = []
    for f in man["figures"]:
        cap = parse_caption(os.path.join(FIG, f["caption"])) if f.get("caption") else {}
        rows.append("<tr><td><code>%s</code></td><td><a href=\"%s\"><img src=\"%s\" alt=\"%s\" loading=\"lazy\" style=\"width:220px;height:auto;border:1px solid #ddd\"></a></td><td><b>%s</b><br><span lang=\"ja\">%s</span></td></tr>"
                    % (html.escape(f["id"]), html.escape(f["file"]), html.escape(f["file"]), html.escape(cap.get("EN", ""), quote=True), html.escape(cap.get("EN", "")), html.escape(cap.get("JA", ""))))
    doc = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>図一覧 — Ver2 研究シリーズ（全 99 図）</title><style>
body{margin:0;font:15px/1.7 -apple-system,BlinkMacSystemFont,"Hiragino Sans",sans-serif;color:#1c1c1c;background:#fff}
.wrap{max-width:1100px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:24px;margin:0 0 6px}p.lead{color:#555;margin:0 0 24px}
table{border-collapse:collapse;width:100%%}td{border-top:1px solid #e5e1d8;padding:12px 10px;vertical-align:top}
</style></head><body><div class="wrap">
<h1>図一覧 — Ver2 研究シリーズ（全 99 図）</h1>
<p class="lead">各ページにも本文の末尾に組み込み済み。全体の閲覧は <a href="VC_Ver2_Figure_Gallery_02.html">元のギャラリー</a> でも見られます。残り 65 図は未作成（指示書: <code>~/papers/vc-ver2-figures-brief-20261221/</code>）。</p>
<table>
%s
</table></div></body></html>
""" % "\n".join(rows)
    open(os.path.join(FIG, "index.html"), "w", encoding="utf-8").write(doc)

if __name__ == "__main__":
    main()
