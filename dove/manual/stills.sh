#!/bin/bash
# Renders the still picture of every figure (site/<id>.webp), in a few browsers side by side, and closes them again.
# Give picture ids to render only those: ./stills.sh fp5 fp6
export S=$(mktemp -d) N=4 ONLY="$*"; cd "$(dirname "$0")/site"
python3 -m http.server 8932 --bind 127.0.0.1 >/dev/null 2>&1 & H=$!
python3 - <<'P'
import os
t=open('index.html').read();n=int(os.environ['N']);only=os.environ['ONLY'].split()
if only: t=t.replace('Object.keys(FIGS).filter',repr(only)+'.filter',1)
for k in range(n):
    head=f"<head><script>window.STILLS=[{k},{n}];window.requestAnimationFrame=f=>setTimeout(f,0)</script>"
    grab="""<script>addEventListener('load',()=>{let n=0;const t=setInterval(()=>{const c=[...document.querySelectorAll('.pic canvas')];if(!c.length||c.length!==n){n=c.length;return}clearInterval(t);
const p=document.createElement('pre');p.id='dump';p.textContent=JSON.stringify(c.map(x=>[x.closest('.fig').id,x.toDataURL('image/png')]));document.body.append(p)},700)})</script></body>"""
    open(f'_grab{k}.html','w').write(t.replace('<head>',head,1).replace('</body>',grab))
P
P=(); for k in $(seq 0 $((N-1))); do timeout 70 google-chrome-stable --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --no-first-run --window-size=1280,2000 --virtual-time-budget=15000 --user-data-dir=$S/p$k --dump-dom http://127.0.0.1:8932/_grab$k.html > $S/dump$k.html 2>$S/e$k & P+=($!); done
wait ${P[@]}; kill $H; rm -f _grab*.html
python3 - <<'P'
import re,json,base64,io,os
from PIL import Image
n=0
for k in range(int(os.environ['N'])):
    m=re.search(r'<pre id="dump">(.*?)</pre>',open(f"{os.environ['S']}/dump{k}.html").read(),re.S)
    if not m: print('NO PICTURES from browser',k);continue
    for i,u in json.loads(m.group(1)): Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).save(i+'.webp',quality=86,method=6);n+=1
print(n,'pictures')
P
rm -rf $S
