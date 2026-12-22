#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render all Ver2 papers and reading pieces to standalone human-readable HTML.

Usage: python3 tools/build_html.py [--check]
Outputs: index.html, html/*.html, reading/*.html (copies of the existing reading pages).
"""
import html
import os
import re
import shutil, subprocess, sys
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PARENT = os.path.dirname(ROOT)
PAPERS = os.environ.get("VC_PAPERS_DIR") or (
    _PARENT if os.path.isdir(os.path.join(_PARENT, "vc-ver2")) else os.path.expanduser("~/papers")
)
EXT = os.environ.get("VC_EXT_DIR") or (
    os.path.join(_PARENT, "ver2-extension")
    if os.path.isdir(os.path.join(_PARENT, "ver2-extension"))
    else os.path.expanduser("~/Downloads/ver2-extension")
)
SYNTH = PAPERS + "/vc-ver2-synthesis-20261221"
HTML_DIR = os.path.join(ROOT, "html")
READ_DIR = os.path.join(ROOT, "reading")

CSS = """
:root{--fg:#1c1c1c;--mut:#666;--line:#dedede;--bg:#fff;--acc:#8a5a2b;--soft:#faf8f3}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);overflow-wrap:anywhere;word-break:break-word;
     font:16px/1.8 -apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:44px 24px 96px}
h1{font-size:30px;line-height:1.45;margin:0 0 10px;letter-spacing:.01em}
h2{font-size:22px;margin:2.2em 0 .7em;padding-bottom:.25em;border-bottom:1px solid #e8e8e8}
h3{font-size:18px;margin:1.8em 0 .5em}
h4{font-size:16px;margin:1.4em 0 .4em}
p{margin:.9em 0}
a{color:#2b6cb0;text-decoration:none} a:hover{text-decoration:underline}
code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:.86em;background:#f4f4f4;padding:.1em .35em;border-radius:4px}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
.tablewrap{overflow-x:auto;margin:1em 0}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.6}
th,td{border:1px solid #e2e2e2;padding:7px 9px;text-align:left;vertical-align:top}
th{background:#fafafa;font-weight:600}
blockquote{margin:1em 0;padding:.3em 1em;border-left:3px solid #d8d8d8;color:#444;background:#fcfcfc}
blockquote p{margin:.4em 0}
hr{border:0;border-top:1px solid #e5e5e5;margin:2em 0}
ul,ol{padding-left:1.4em}
.li{margin:.3em 0}
.imath{font-family:"Cambria Math","STIX Two Math","Hiragino Mincho ProN",serif;font-style:normal}
sub,sup{font-size:.78em}
.mathblock{background:#fbfaf7;border-left:3px solid #cdbb96;padding:10px 14px;margin:.9em 0;
  font-family:"Cambria Math","STIX Two Math","Hiragino Mincho ProN",serif;font-size:15.5px;line-height:1.9;white-space:pre-wrap}
.codeblock{background:#f7f7f7;border:1px solid #eee;padding:10px 12px;margin:.9em 0;overflow-x:auto;
  font-family:"SF Mono",Menlo,Consolas,monospace;font-size:13px;line-height:1.6;white-space:pre-wrap}
.f-thm,.f-theorem,.f-definition,.f-defn,.f-finding,.f-corollary,.f-remark,.f-open-problem,.f-proof,.f-formula{
  border-left:3px solid #bfa77a;background:#fbf8f2;padding:8px 14px;margin:.9em 0}
.f-remark{background:#fafafa;border-left-color:#c9c9c9}
.f-finding{border-left-color:#c28a3d;background:#fdf6ea}
.f-proof{background:#fafafa;border-left-color:#c9c9c9}
.f-abstract,.f-abstract-box{background:#f8f8f8;border-left:3px solid #aaa;padding:10px 14px;margin:1em 0}
.f-flabel,.f-finding-label,.f-thm-label,.f-env-label,.f-box-label,.f-result-label,.f-d-label,.f-f-label,
.f-abstract-label,.f-new-label,.f-article-label,.f-ax-label,.f-series-label,.f-label,.f-paper-number{
  font-size:13.5px;color:#666;font-weight:600}
.f-finding-title,.f-thm-title,.f-box-hdr,.f-cell-title,.f-diagram-title{font-weight:700}
.f-paper-title-block,.f-paper-head{text-align:center;margin:1.6em 0 1.2em}
.f-paper-subtitle{font-style:italic;color:#444;margin:.6em 0 1em}
.f-paper-meta,.f-byline,.f-meta,.f-footer{color:#666;font-size:14px}
.f-series-header{color:#666;font-size:13.5px;border-top:1px solid #eee;border-bottom:1px solid #eee;padding:8px 0}
.f-pull-quote{font-style:italic;border-left:3px solid #d8c9a8;padding:6px 14px;margin:1em 0;color:#333}
.f-new-content{border-top:2px dashed #e2d6bd;margin-top:1.4em;padding-top:.6em}
.f-correction{background:#fff8e1;border:1px solid #f1d48a;padding:8px 12px;margin:.9em 0}
.f-footer,.f-references,.f-ref-group{font-size:14px}
.f-keywords{font-size:14.5px;background:#fafafa;padding:8px 12px;border:1px solid #eee}
.f-tbl-wrap{margin:1em 0}
.f-page{display:block}
.f-highlight-box,.f-info-box,.f-central-box{border:1px solid #e5dcc6;background:#fcfaf4;padding:10px 14px;margin:1em 0}
.f-mb{margin:1em 0}
.small{font-size:13px;color:#666}
.hl{background:#fff3b0;padding:0 .2em}
.secnum{font-weight:600;margin-right:.35em}
.jname,.journal-name{font-style:italic}
.badge{display:inline-block;font-size:11px;padding:1px 7px;border:1px solid var(--line);border-radius:10px;color:var(--mut)}
.note{font-size:13.5px;color:#666;line-height:1.7;max-width:820px}
"""

def _match_math(s, start):
    """Return (content, end_index_after_close) for a \\[ ... \\] starting at start, supporting nesting."""
    i = start + 2
    depth = 1
    while i < len(s) - 1:
        if s[i] == "\\" and s[i + 1] == "[":
            depth += 1
            i += 2
            continue
        if s[i] == "\\" and s[i + 1] == "]":
            depth -= 1
            if depth == 0:
                return s[start + 2:i], i + 2
            i += 2
            continue
        i += 1
    return None, -1


def apply_math(s, wrapper_open='<span class="imath">', wrapper_close='</span>'):
    out = []
    i = 0
    while i < len(s):
        j = s.find("\\[", i)
        if j < 0:
            out.append(s[i:])
            break
        out.append(s[i:j])
        content, end = _match_math(s, j)
        if content is None:
            out.append(s[j:])
            break
        inner = content.replace("\\[", "[").replace("\\]", "]")
        out.append(wrapper_open + inner + wrapper_close)
        i = end
    return "".join(out)


def attrs_parse(src):
    """Parse pandoc-like attribute string: #id .cls key="v" style="..."."""
    tokens = re.findall(r'(\w[\w-]*="[^"]*"|[^\s]+)', src)
    ident = ""
    classes = []
    style = ""
    for tk in tokens:
        if tk.startswith("#"):
            ident = tk[1:]
        elif tk.startswith("."):
            classes.append(tk[1:])
        elif tk.startswith("style="):
            style = tk[len("style="):].strip('"')
        elif tk.startswith("=") or tk == "":
            pass
    return ident, classes, style


def split_tail_attrs(s):
    """Split a trailing {...} attribute block; returns (text, attr_inner or None)."""
    s = s.rstrip()
    if not s.endswith("}"):
        return s, None
    i = s.rfind("{")
    if i < 0:
        return s, None
    inner = s[i + 1:-1]
    if '"' in inner and '="' not in inner:
        return s, None
    if "\n" in inner:
        return s, None
    return s[:i].rstrip(), inner


def inline(s, linkmap=None):
    # protect code spans
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    s = re.sub(r"`([^`\n]+)`", stash, s)
    s = html.escape(s, quote=False)
    # markdown links [label](url) (stash before attr spans)
    link_stash = []

    def repl_link(m):
        label, url = m.group(1), m.group(2)
        url = url.strip()
        if linkmap and not url.startswith(("http://", "https://", "#", "mailto:")):
            path, sep, frag = url.partition("#")
            base = os.path.basename(path)
            if base in linkmap:
                url = linkmap[base] + (sep + frag if sep else "")
        link_stash.append('<a href="%s">%s</a>' % (html.escape(url, quote=True), label))
        return "\x02%d\x02" % (len(link_stash) - 1)

    s = re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", repl_link, s)
    # [text]{.class ...} spans
    span_stash = []

    def repl_span(m):
        label, inner = m.group(1), m.group(2)
        _, classes, style = attrs_parse(inner)
        c = " ".join(classes)
        a = (' class="%s"' % html.escape(c)) if c else ""
        a += (' style="%s"' % html.escape(style, quote=True)) if style else ""
        span_stash.append("<span%s>%s</span>" % (a, label))
        return "\x03%d\x03" % (len(span_stash) - 1)

    s = re.sub(r"\[([^\]\n]+)\]\{([^{}\n]+)\}", repl_span, s)
    # bold, italic
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", s)
    # subscript ~x~ and superscript ^x^
    s = re.sub(r"(?<!~)~([^~\n]+?)~(?!~)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([^\^\n]+?)\^", r"<sup>\1</sup>", s)
    # unescape backslash escapes (including ones escaped by html.escape)
    s = s.replace("\\&lt;", "&lt;").replace("\\&gt;", "&gt;").replace("\\&amp;", "&amp;")  # also doubled
    s = s.replace("\\\\&lt;", "&lt;").replace("\\\\&gt;", "&gt;").replace("\\\\&amp;", "&amp;")
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|~^\"'])", r"\1", s)
    s = re.sub(r"\\+&(lt|gt|amp);", r"&\1;", s)
    # restore stashes
    for arr, pat in (
        (span_stash, r"\x03(\d+)\x03"),
        (link_stash, r"\x02(\d+)\x02"),
        (codes, r"\x00(\d+)\x00"),
    ):
        def mk(arr):
            return lambda m: arr[int(m.group(1))]
        s = re.sub(pat, mk(arr), s)
    s = re.sub(r"\\+&(lt|gt|amp);", r"&\1;", s)
    return s


def inline_with_math(s, linkmap=None):
    # 1) protect inline math with placeholders
    maths = []

    def stash_math(m):
        maths.append(m.group(1))
        return "\x04M%d\x04" % (len(maths) - 1)

    # scanner-based stashing
    out = []
    i = 0
    buf = []
    while i < len(s):
        j = s.find("\\[", i)
        if j < 0:
            buf.append(s[i:])
            break
        buf.append(s[i:j])
        content, end = _match_math(s, j)
        if content is None:
            buf.append(s[j:])
            break
        inner = content.replace("\\[", "[").replace("\\]", "]")
        maths.append(inner)
        buf.append("\x04M%d\x04" % (len(maths) - 1))
        i = end
    s2 = "".join(buf)
    res = inline(s2, linkmap)
    for k, mm in enumerate(maths):
        _mc = html.escape(mm).replace("\\&lt;", "&lt;").replace("\\&gt;", "&gt;").replace("\\&amp;", "&amp;")
        res = res.replace("\x04M%d\x04" % k, '<span class="imath">%s</span>' % _mc)
    # autolinks <https://...>
    res = re.sub(r"&lt;(https?://[^&\s]+?)&gt;", r'<a href="\1">\1</a>', res)
    return res


def pre_inline_block(lines_text):
    s = html.escape(lines_text, quote=False)
    s = apply_math(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<=\s)\*([^*\n]+?)\*(?=\s|[.,;:]|$)", r"<em>\1</em>", s)
    s = re.sub(r"(?<!~)~([^~\n]+?)~(?!~)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([^\^\n]+?)\^", r"<sup>\1</sup>", s)
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|~^\"'])", r"\1", s)
    s = re.sub(r"\\+&(lt|gt|amp);", r"&\1;", s)
    s = s.replace("\\&lt;", "&lt;").replace("\\&gt;", "&gt;").replace("\\&amp;", "&amp;")  # also doubled
    s = s.replace("\\\\&lt;", "&lt;").replace("\\\\&gt;", "&gt;").replace("\\\\&amp;", "&amp;")
    return s


def parse_info(info):
    name = ""
    inner = None
    m = re.match(r"^(\S+)\s*(\{.*\})?\s*$", info)
    if m and not info.startswith("{"):
        name = m.group(1)
        if m.group(2):
            inner = m.group(2)[1:-1]
    else:
        mm = re.match(r"^\{(.*)\}$", info)
        if mm:
            inner = mm.group(1)
        else:
            name = info.strip()
    ident, classes, style = "", [], ""
    if inner is not None:
        ident, classes, style = attrs_parse(inner)
    allcls = []
    if name:
        allcls.append("f-" + re.sub(r"[^a-zA-Z0-9_-]", "-", name))
    for c in classes:
        allcls.append(c)
    return name, ident, allcls, style


def convert(md, linkmap=None):
    lines = md.splitlines()
    # strip YAML frontmatter
    if lines and lines[0].strip() == "---":
        for j in range(1, min(len(lines), 80)):
            if lines[j].strip() == "---":
                lines = lines[j + 1:]
                break
    out = []
    i = 0
    n = len(lines)
    div_stack = []
    para = []

    def flush_para():
        if para:
            joined = ""
            for k, p in enumerate(para):
                pr = p.rstrip()
                br = pr.endswith("\\") or (p.endswith("  ") and not pr.endswith("\\"))
                if pr.endswith("\\"):
                    pr = pr[:-1].rstrip()
                if k:
                    joined += "\x06"
                joined += pr
                if br:
                    joined += "\x06"
            res = inline_with_math(joined, linkmap)
            res = res.replace("\x06", "<br/>")
            out.append("<p>" + res + "</p>")
            para.clear()

    while i < n:
        ln = lines[i].rstrip()
        if re.match(r"^:{3,}\s*$", ln):
            flush_para()
            if div_stack:
                div_stack.pop()
                out.append("</div>")
            i += 1
            continue
        mo = re.match(r"^(:{3,})\s*(\S.*)$", ln)
        if mo:
            flush_para()
            info = mo.group(2).strip()
            name, ident, classes, style = parse_info(info)
            pre_kind = name in ("math", "math-block", "formula", "code")
            if pre_kind:
                depth = 1
                j = i + 1
                content = []
                while j < n:
                    l2 = lines[j].rstrip()
                    if re.match(r"^:{3,}\s*$", l2):
                        depth -= 1
                    elif re.match(r"^:{3,}\s*\S", l2):
                        depth += 1
                    if depth == 0:
                        break
                    content.append(lines[j])
                    j += 1
                c = "\n".join(content)
                if name == "code":
                    out.append('<pre class="codeblock"><code>' + pre_inline_block(c) + "</code></pre>")
                else:
                    out.append('<div class="mathblock">' + pre_inline_block(c) + "</div>")
                i = j + 1
                continue
            css = " ".join(classes)
            a = (' class="%s"' % html.escape(css)) if css else ""
            if ident:
                a += ' id="%s"' % html.escape(ident)
            if style:
                a += ' style="%s"' % html.escape(style, quote=True)
            out.append("<div%s>" % a)
            div_stack.append(name)
            i += 1
            continue
        if ln.startswith("```"):
            flush_para()
            j = i + 1
            content = []
            while j < n and not lines[j].startswith("```"):
                content.append(lines[j])
                j += 1
            out.append('<pre class="codeblock"><code>' + pre_inline_block("\n".join(content)) + "</code></pre>")
            i = j + 1
            continue
        if ln.startswith("|"):
            flush_para()
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i].rstrip())
                i += 1

            def cells(row):
                row = row.strip()
                if row.startswith("|"):
                    row = row[1:]
                if row.endswith("|"):
                    row = row[:-1]
                parts = re.split(r"(?<!\\)\|", row)
                return [c.strip().replace("\\|", "|") for c in parts]

            align = []
            header = None
            body = []
            if len(rows) >= 2 and re.match(r"^[\s|:\-]+$", rows[1]):
                header = cells(rows[0])
                sep = cells(rows[1])
                for c in sep:
                    if c.startswith(":") and c.endswith(":"):
                        align.append("center")
                    elif c.endswith(":"):
                        align.append("right")
                    else:
                        align.append("")
                for r in rows[2:]:
                    body.append(cells(r))
            else:
                for r in rows:
                    body.append(cells(r))
            t = ['<div class="tablewrap"><table>']
            if header:
                t.append("<thead><tr>" + "".join("<th>%s</th>" % inline_with_math(c, linkmap) for c in header) + "</tr></thead>")
            t.append("<tbody>")
            for r in body:
                tds = []
                for k, c in enumerate(r):
                    al = align[k] if k < len(align) else ""
                    st = ' style="text-align:%s"' % al if al else ""
                    tds.append("<td%s>%s</td>" % (st, inline_with_math(c, linkmap)))
                t.append("<tr>" + "".join(tds) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if ln.startswith(">"):
            flush_para()
            q = []
            while i < n and lines[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*>\s?", "", lines[i]).rstrip())
                i += 1
            joined = ""
            for k, x in enumerate(q):
                xr = x.rstrip()
                br = xr.endswith("\\")
                if br:
                    xr = xr[:-1].rstrip()
                if k:
                    joined += "\x06"
                joined += xr
                if br:
                    joined += "\x06"
            inner = "<p>%s</p>" % inline_with_math(joined, linkmap).replace("\x06", "<br/>")
            out.append("<blockquote>%s</blockquote>" % inner)
            continue
        if re.match(r"^(---+|\*\*\*+|___+)\s*$", ln):
            flush_para()
            out.append("<hr/>")
            i += 1
            continue
        mh = re.match(r"^(#{1,6})\s+(.*)$", ln)
        if mh:
            flush_para()
            lv = len(mh.group(1))
            text, inner_attr = split_tail_attrs(mh.group(2))
            ident, classes, style = ("", [], "")
            if inner_attr is not None:
                ident, classes, style = attrs_parse(inner_attr)
            a = ""
            if ident:
                a += ' id="%s"' % html.escape(ident, quote=True)
            if classes:
                a += ' class="%s"' % html.escape(" ".join(classes))
            if style:
                a += ' style="%s"' % html.escape(style, quote=True)
            out.append("<h%d%s>%s</h%d>" % (lv, a, inline_with_math(text, linkmap), lv))
            i += 1
            continue
        ml = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", ln)
        if ml:
            flush_para()
            indent = len(ml.group(1))
            marker = ml.group(2)
            text = ml.group(3)
            if re.match(r"^\d+\.$", marker):
                bullet = marker + " "
            else:
                bullet = "• "
            sty = ' style="margin-left:%dpx"' % (indent * 1.0) if indent >= 4 else ""
            out.append('<p class="li"%s>%s%s</p>' % (sty, bullet, inline_with_math(text, linkmap)))
            i += 1
            continue
        if not ln.strip():
            flush_para()
            i += 1
            continue
        para.append(ln)
        i += 1
    flush_para()
    while div_stack:
        div_stack.pop()
        out.append("</div>")
    return "\n".join(out)


def page(title, body, lang="en"):
    return ("<!doctype html>\n<html lang=\"%s\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<title>%s</title><style>%s</style></head><body><div class=\"wrap\">\n%s\n</div></body></html>\n"
            % (lang, html.escape(title), CSS, body))


WORK = [
    # id, kind, abbr, title, src(relative to ~/papers), display lang
    ("RW-01", "本体", "VC", "VC: A Seven-Dimensional Physicochemical Coordinate System for Nucleic Acid Entity Classification", "vc-ver2/papers/Paper_I_VC_Ver2.md"),
    ("RW-02", "本体", "EC-O", "EC-O: A Seven-Dimensional Orthogonal Coordinate System for Enzyme Classification", "vc-ver2/papers/Paper_II_ECO_Ver2.md"),
    ("RW-03", "本体", "IC-O", "IC-O: An Informational-Catalytic Orthogonal Coordinate System for Universal Biocatalyst Classification", "vc-ver2/papers/Paper_III_ICO_Ver2.md"),
    ("RW-04", "本体", "coVC", "coVC: A Coalgebraic Companion to Paper I (VC)", "vc-ver2/papers/Paper_IV_coVC_Ver2.md"),
    ("RW-05", "本体", "coEC-O", "coEC-O: A Coalgebraic Companion to the EC-O Enzyme Classification System", "vc-ver2/papers/Paper_V_coECO_Ver2.md"),
    ("RW-06", "本体", "coIC-O", "coIC-O: A Coalgebraic Companion to the IC-O Universal Biocatalyst Classification System", "vc-ver2/papers/Paper_VI_coICO_Ver2.md"),
    ("RW-07", "本体", "H_RNA", "H_RNA: The RNA World Hopf Algebra (Synthesis)", "vc-ver2-rw07/papers/Paper_VII_HRNA_Ver2.md"),
    ("RW-08", "本体", "Phase", "Toward Resolution of the Phase Transition Problem: Proofs for Q1 and Q3, and a Partial Uniqueness Theorem for the Ribosomal Morphism (Q4)", "vc-ver2-rw08/papers/Paper_VIII_PhaseTransition_Ver2.md"),
    ("RW-09", "本体", "Life", "Paper IX: 2-Leibniz Invariants and the Life Indicator Theorem", "vc-ver2-rw09/papers/PaperIX_Leibniz_LifeIndicator_Ver2.md"),
    ("OC-01", "本体", "SC", "SC: The Structural Coalgebra of Organic Molecules", "vc-ver2-oc01/papers/SC_OrganicCoalgebra_Paper1_Ver2.md"),
    ("OC-02", "本体", "SC+", "SC+: The Topological Extension of the Structural Coalgebra", "vc-ver2-oc02/papers/SCplus_TopologicalExtension_Paper2_Ver2.md"),
    ("OC-03", "本体", "FC", "FC: The Functional Coalgebra of Organic Molecules", "vc-ver2-oc03/papers/FC_FunctionalCoalgebra_Paper3_Ver2.md"),
    ("OC-04", "本体", "MC", "MC: The Mechanistic Coalgebra", "vc-ver2-oc04/papers/MC_MechanisticCoalgebra_Paper4_Ver2.md"),
    ("OC-05", "本体", "B_OC", "B_OC: The Organic Fiber Bundle", "vc-ver2-oc05/papers/BOC_OrganicFiberBundle_Paper5_Ver2.md"),
    ("OC-06", "本体", "iota", "iota: The Information Primitive (Bridge Paper)", "vc-ver2-oc06/papers/Iota_InformationPrimitive_Paper5_Ver2.md"),
    ("SP-01", "スピンオフ", "S-EU", "真核生物の（代数的）起源論", "vc-ver2-sp01/papers/SpinoffSEU_v2_2_Ver2.md"),
    ("SP-02", "スピンオフ", "S-VC", "S-VC: VC_abstract 仮説と定量的 ΔΦ* 解析", "vc-ver2-sp02/papers/SpinoffSVC_v1_Ver2.md"),
    ("XC-01", "横断", "BEC", "BEC: The Fiber Bundle Structure of Biological Classification", "vc-ver2-xc01/papers/BEC_FiberBundle_Paper_Ver2.md"),
    ("XC-02", "横断", "M-FES", "M-FES: Manifold-Fiber Evolutionary Space", "vc-ver2-xc02/papers/MFES_paper_draft_Ver2.md"),
    ("IF-01", "実証", "ICOB", "ICOB: Information–Complexity–Order Bound (旧 IC-O Bound)", "vc-ver2-if01/papers/IC_O_Bound_paper_v2_Ver2.md"),
    ("XC-03-A", "読み物", "Companion", "RNA World Trilogy: Coalgebraic Companion (Complete)", "vc-ver2-xc/papers/RNAWorldTrilogy_CoalgebraicCompanion_Complete_Ver2.md"),
    ("XC-03-B", "読み物", "Companion (旧)", "RNA World Trilogy: Coalgebraic Companion", "vc-ver2-xc/papers/RNAWorldTrilogy_CoalgebraicCompanion_Ver2.md"),
    ("XC-03-C", "読み物", "News", "RNA World Trilogy: News Articles", "vc-ver2-xc/papers/RNAWorldTrilogy_NewsArticles_Ver2.md"),
    ("XC-03-D", "読み物", "Overview", "RNA World Framework Overview", "vc-ver2-xc/papers/RNAWorld_Framework_Overview_Ver2.md"),
    ("EXTRA-HANDOFF", "読み物", "HANDOFF", "RNA World Series HANDOFF", "vc-ver2-xc/papers/HANDOFF_RNA_World_Series_Ver2.md"),
    ("EXTRA-MFES", "読み物", "M-FES 要約", "M-FES 統合理論サマリー (v8完結)", "vc-ver2-xc/papers/MFES_統合理論サマリー_v8完結_Ver2.md"),
    ("EXTRA-MFES-B", "読み物", "M-FES 要約 (別版)", "M-FES 統合理論サマリー (别版)", "vc-ver2-xc/papers/MFES_统合理論サマリー_Ver2.md"),
    ("FC-BEC-MFES", "拡張", "Ver2 追補", "FC・BEC・M-FES の Ver2 構造追補", "EXT:/papers/FC_BEC_MFES_Ver2.md"),
]

READING_FILES = [
    ("SYNTHESIS.html", "統合総説 — 分解の型が、対象を決める。", "SYNTH"),
    ("OVERVIEW_HISTORY_JA.html", "導入コラム — Ver1からVer2へ", "SYNTH"),
    ("OVERVIEW_BEGINNER_JA.html", "初級向け総説", "SYNTH"),
    ("OVERVIEW_INTERMEDIATE_JA.html", "中級向け総説", "SYNTH"),
    ("OVERVIEW_ADVANCED_JA.html", "上級向け総説", "SYNTH"),
    ("OVERVIEW_HISTORY_EN.html", "Opening column — From Ver1 to Ver2", "SYNTH"),
    ("OVERVIEW_BEGINNER_EN.html", "Beginner overview", "SYNTH"),
    ("OVERVIEW_INTERMEDIATE_EN.html", "Intermediate overview", "SYNTH"),
    ("OVERVIEW_ADVANCED_EN.html", "Advanced overview", "SYNTH"),
    ("COLUMN_BEGINNER.html", "初学者向けコラム", "SYNTH"),
    ("COLUMN_INTERMEDIATE.html", "中級者向けコラム", "SYNTH"),
]


def resolve_src(rel):
    if rel.startswith("EXT:"):
        return EXT + "/" + rel[4:]
    return PAPERS + "/" + rel


def build_index(rows):
    badge = {"本体": "sys", "実証": "emp", "スピンオフ": "out", "横断": "out", "読み物": "out", "拡張": "out"}
    h = []
    h.append('<!doctype html><html lang="ja"><head><meta charset="utf-8">')
    h.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    h.append('<title>Ver2 研究シリーズ HTML 索引</title><style>' + CSS + """
.idx-table td.id{font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--acc);font-weight:600}
.badge.sys{background:#efeee9;color:#5a4a33;border:1px solid #dcd6c8}
.badge.emp{background:#f3efe2;color:#7a6540;border:1px dashed #c9b98d}
.badge.out{color:#888;border:1px dashed #d5d5d5}
.idx-table td{font-size:14px}
.idx-table td.ttl{min-width:320px}
.idx-table th{white-space:nowrap}
.idx-table td:nth-child(1),.idx-table td:nth-child(2),.idx-table td:nth-child(3),.idx-table td:nth-child(5),.idx-table td:nth-child(6){white-space:nowrap}
.sec-h{font-size:20px;margin:2em 0 .6em;padding-bottom:.2em;border-bottom:1px solid #e8e8e8}
""" + '</style></head><body><div class="wrap">')
    h.append('<h1>Ver2 研究シリーズ HTML 索引</h1>')
    h.append('<div class="note" style="margin-bottom:22px">全論文・読み物の HTML 版（2026-12-21 生成）。HTML は Markdown 正本から機械生成した閲覧用で、'
             '正本・数値・検証は各パッケージの Markdown / Lean / verify.sh にある。</div>')
    h.append('<p class="note"><b>入口:</b> <a href="reading/SYNTHESIS.html">統合総説「分解の型が、対象を決める。」</a> ／ '
             + ' ／ '.join('<a href="reading/%s">%s</a>' % (fn, html.escape(t)) for fn, t, _ in READING_FILES[1:5]) + '</p>')
    h.append('<p class="note"><b>図:</b> 全 99 図（release 02）を各ページ末尾に組み込み済み（<a href="figures/index.html">図一覧</a> ／ <a href="figures/VC_Ver2_Figure_Gallery_02.html">元ギャラリー</a>）。</p>')
    groups = [("本体（RW・OC）", ("本体",)), ("実証・スピンオフ・横断", ("実証", "スピンオフ", "横断")),
              ("読み物（XC-03 ほか）", ("読み物",)), ("拡張", ("拡張",))]
    for gname, kinds in groups:
        h.append('<h2 class="sec-h">%s</h2>' % gname)
        h.append('<div class="tablewrap"><table class="idx-table"><thead><tr><th>ID</th><th>区分</th><th>略号</th><th>タイトル</th><th>HTML</th><th>Markdown</th></tr></thead><tbody>')
        for r in rows:
            if r[1] not in kinds:
                continue
            rid, kind, abbr, title, src, htmlname = r
            mdlink = src
            h.append('<tr><td class="id">%s</td><td><span class="badge %s">%s</span></td><td>%s</td><td class="ttl">%s</td>'
                     '<td><a href="html/%s">HTML</a></td><td><code>%s</code></td></tr>'
                     % (html.escape(rid), badge.get(kind, "out"), html.escape(kind), html.escape(abbr),
                        html.escape(title), html.escape(htmlname), html.escape(mdlink)))
        h.append('</tbody></table></div>')
    h.append('<p class="note"><b>拡張（CL-01・CL-02・橋渡し）の HTML:</b> <code>ver2-extension/papers/</code> の '
             '<code>MC-O_pMC-O_Ver2.html</code>・<code>UC-O_Ver2.html</code>・<code>MFES_UCO_Bridge_Ver2.html</code>（作業環境では '
             '<code>~/Downloads/ver2-extension/papers/</code>）。Ver2 構造追補は <a href="html/FC_BEC_MFES_Ver2.html">html/FC_BEC_MFES_Ver2.html</a>。</p>')
    h.append('<h2 class="sec-h">読み物・概観（HTML）</h2>')
    h.append('<div class="tablewrap"><table class="idx-table"><thead><tr><th>タイトル</th><th>HTML</th></tr></thead><tbody>')
    for fn, t, _ in READING_FILES:
        h.append('<tr><td class="ttl">%s</td><td><a href="reading/%s">reading/%s</a></td></tr>' % (html.escape(t), fn, html.escape(fn)))
    h.append('</tbody></table></div>')
    h.append('</div></body></html>\n')
    return "".join(h)


def main():
    os.makedirs(HTML_DIR, exist_ok=True)
    os.makedirs(READ_DIR, exist_ok=True)
    rows = []
    htmlnames = {}
    for rid, kind, abbr, title, src in WORK:
        p = resolve_src(src)
        base = os.path.basename(p)
        outname = base[:-3] + ".html" if base.endswith(".md") else base
        htmlnames[base] = outname
        htmlnames[os.path.splitext(base)[0] + ".html"] = None
        rows.append((rid, kind, abbr, title, src, outname))
    # link map basename -> html name for relative cross-paper links
    linkmap = {}
    for rid, kind, abbr, title, src in WORK:
        p = resolve_src(src)
        base = os.path.basename(p)
        linkmap[base] = os.path.basename(p)[:-3] + ".html" if base.endswith(".md") else base
    for rid, kind, abbr, title, src, outname in rows:
        p = resolve_src(src)
        md = open(p, encoding="utf-8").read()
        lm = dict(linkmap)
        if "FC_BEC_MFES" in outname:
            md = md.replace("[統合索引](../VER2_INDEX.md)", "統合索引（ver2-extension/VER2_INDEX.md）")
            md = md.replace("[Lean](../lean/Connections.lean)", "Lean（ver2-extension/lean/Connections.lean）")
            md = md.replace("[橋渡し論文の Ver2](MFES_UCO_Bridge_Ver2.html#weighted-ver2)", "橋渡し論文の Ver2（ver2-extension/papers/MFES_UCO_Bridge_Ver2.html）")
            lm["MFES_UCO_Bridge_Ver2.html"] = "../reading/MFES_UCO_Bridge_Ver2.html"
        body = convert(md, lm)
        # title line for <title>
        t = title
        open(os.path.join(HTML_DIR, outname), "w", encoding="utf-8").write(page(t, body, "ja" if any(ord(c) > 0x2E80 for c in title) else "en"))
        print("html: %-55s %d bytes" % (outname, os.path.getsize(os.path.join(HTML_DIR, outname))))
    # copy reading pages (synthesis package HTMLs + extension HTMLs)
    for fn, t, origin in READING_FILES:
        src = os.path.join(SYNTH if origin == "SYNTH" else EXT + "/papers", fn)
        dst = os.path.join(READ_DIR, fn)
        shutil.copyfile(src, dst)
    keep = {fn for fn, _, _ in READING_FILES}
    for f in os.listdir(READ_DIR):
        if f not in keep:
            os.remove(os.path.join(READ_DIR, f))
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(build_index(rows))
    print("index.html: %d rows, %d bytes" % (len(rows), os.path.getsize(os.path.join(ROOT, "index.html"))))
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "embed_figures.py")], check=True)


if __name__ == "__main__":
    main()
