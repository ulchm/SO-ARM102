#!/bin/bash
# usage: shot.sh  -> screenshots of light desktop, dark desktop, phone
S=$(mktemp -d); cd "$(dirname "$0")/site"
python3 -m http.server 8931 --bind 127.0.0.1 >/dev/null 2>&1 & H=$!
sed 's/<html lang="en">/<html lang="en" data-theme="dark">/' index.html > $S/dark.html; cp $S/dark.html ./_dark.html
C="timeout 60 google-chrome-stable --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars --virtual-time-budget=15000 --no-first-run"
$C --user-data-dir=$S/p1 --window-size=1280,8000 --screenshot=$S/light.png http://127.0.0.1:8931/index.html 2>$S/e1 &  A=$!
$C --user-data-dir=$S/p2 --window-size=1280,8000 --screenshot=$S/dark.png http://127.0.0.1:8931/_dark.html 2>$S/e2 & B=$!
$C --user-data-dir=$S/p3 --window-size=500,5000 --screenshot=$S/phone.png http://127.0.0.1:8931/index.html 2>$S/e3 & D=$!
wait $A $B $D; kill $H; rm -f _dark.html; pgrep -af "scratchpad/p[123]" | head; ls -la $S/*.png
