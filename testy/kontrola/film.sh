# film.sh scena... : kadry ruchu z oczu gracza -> /tmp/film_<scena>.png ; sceny w filmy.json {nazwa:[start, [odstepy]]}
mkdir -p film; rm -f film/*.png
python3 - "$@" <<'P'
import json,sys
F=json.load(open('filmy.json')); h=open('film_h.txt').read()
open('film.mjs','w').write(h+'\n'.join(f"await film('{k}_',{json.dumps(F[k][0])},{json.dumps(F[k][1])});" for k in sys.argv[1:])+"\nawait b.close();")
P
timeout 560 node film.mjs 2>&1 | grep -v ERR_F | cut -c1-300
python3 - "$@" <<'P'
from PIL import Image
import sys,glob
for k in sys.argv[1:]:
    f=sorted(glob.glob(f'film/{k}_*.png')); n=4; W=480
    if not f: continue
    a=Image.open(f[0]); H=int(W*a.height/a.width); w=Image.new('RGB',(W*n,H*((len(f)+n-1)//n)))
    for i,q in enumerate(f): w.paste(Image.open(q).convert('RGB').resize((W,H)),(i%n*W,i//n*H))
    w.save(f'/tmp/film_{k}.png')
P
