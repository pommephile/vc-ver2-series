#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
python3 - <<'PY'
import hashlib, os, re, subprocess, sys
ROOT=os.getcwd()
def h(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
htmls=sorted(f for f in os.listdir('html') if f.endswith('.html'))
reads=sorted(f for f in os.listdir('reading') if f.endswith('.html'))
assert len(htmls)==28, len(htmls)
assert len(reads)==11, len(reads)
assert os.path.isfile('index.html')
files=[os.path.join('html',f) for f in htmls]+[os.path.join('reading',f) for f in reads]+['index.html']
for pat in [r':::', r'\{\.[A-Za-z]', r'\\\[', r'\\&lt;', r'\\&gt;']:
    for f in files:
        t=open(f,encoding='utf-8').read()
        assert not re.search(pat,t), "leftover %s in %s" % (pat,f)
# links and anchors
ids={os.path.abspath(f):set(re.findall(r'id="([^"]+)"',open(f,encoding='utf-8').read())) for f in files}
bad=[]
for f in files:
    t=open(f,encoding='utf-8').read()
    for href in re.findall(r'href="([^"]+)"',t):
        if href.startswith(('http://','https://','mailto:')): continue
        path,_,frag=href.partition('#')
        target=os.path.abspath(os.path.join(os.path.dirname(f),path)) if path else f
        if path and not os.path.exists(target): bad.append((f,'file',href)); continue
        if frag and os.path.abspath(target) in ids and frag not in ids[os.path.abspath(target)]:
            bad.append((f,'anchor',href))
assert not bad, bad[:10]
# figures embedded
import json
man=json.load(open('figures/MANIFEST.json'))
assert len(man['figures'])==99, len(man['figures'])
for f in man['figures']:
    for k in ('file','svg','caption'):
        assert os.path.isfile('figures/'+f[k]), f['id']+' '+k
blocks=0; pages=0
for f in files:
    t=open(f,encoding='utf-8').read()
    n=t.count('<figure class="fig" id="fig-')
    if n:
        pages+=1; blocks+=n
        assert 'id="figcss"' in t, f
        assert 'id="figures"' in t, f
        for src in re.findall(r'<img[^>]+src="([^"]+)"',t):
            assert os.path.exists(os.path.join(os.path.dirname(f),src)), (f,src)
assert blocks==107, blocks
assert pages==39, pages
figids=set()
for f in files:
    figids|=set(re.findall(r'<figure class="fig" id="fig-([^"]+)"',open(f,encoding='utf-8').read()))
assert figids=={f['id'] for f in man['figures']}, 'figure id mismatch'
assert len(figids)==99
assert os.path.isfile('figures/index.html')
assert os.path.isfile('figures/VC_Ver2_Figure_Gallery_02.html')
# deterministic rebuild: hashes before/after
before={f:h(f) for f in files}
r=subprocess.run([sys.executable,'tools/build_html.py'],capture_output=True,text=True)
assert r.returncode==0, r.stderr[-400:]
after={f:h(f) for f in files}
diff=[f for f in before if before[f]!=after[f]]
assert not diff, diff[:5]
print("html verify PASS: %d html + %d reading + index, %d figures on %d pages, links OK, rebuild byte-identical" % (len(htmls),len(reads),blocks,pages))
PY
shasum -a 256 -c SHA256SUMS >/dev/null
