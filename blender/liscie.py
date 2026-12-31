# Faktury liści, igieł i trawy (rysowane, w skali szarości z lekkim zróżnicowaniem barwy)
from PIL import Image, ImageDraw, ImageFilter; import random, math, os
random.seed(9); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dane')
def leaf(d, x, y, a, l, w, c):
    p = []
    for i in range(9): t = i / 8; q = math.sin(math.pi * t ** .8) * w; p.append((t * l, q))
    p += [(t, -q) for t, q in reversed(p)]; ca, sa = math.cos(a), math.sin(a); d.polygon([(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in p], fill=c); d.line([(x, y), (x + l * ca * .95, y + l * sa * .95)], fill=tuple(int(k * .72) for k in c[:3]) + (255,), width=3)
S = 2048; im = Image.new('RGBA', (S, S), (150, 140, 90, 0)); d = ImageDraw.Draw(im); C = S / 2
for b in range(26): a = random.random() * 6.28; r = random.uniform(.5, .92) * C; d.line([(C, C), (C + math.cos(a) * r * .5 + random.uniform(-60, 60), C + math.sin(a) * r * .5), (C + math.cos(a) * r, C + math.sin(a) * r)], fill=(70, 58, 44, 255), width=random.randint(5, 11))
for n in range(1150):
    u = n / 1150; a = random.random() * 6.28; r = random.random() ** .55 * C * .9; lob = .82 + .18 * math.sin(a * 5 + 1); r *= lob; k = 105 + 130 * u + random.uniform(-22, 22); h = random.uniform(-14, 14); l = random.uniform(80, 140); x, y = C + math.cos(a) * r, C + math.sin(a) * r
    leaf(d, x, y, a + random.uniform(-1.3, 1.3), min(l, max(20, C * .98 - r)), l * .27, (int(min(255, k + h)), int(min(255, k)), int(max(0, k * .86 - h)), 255))
im.resize((512, 512), Image.LANCZOS).save(OUT + '/lisc.webp', quality=88, exact=True)
im = Image.new('RGBA', (S, S), (110, 120, 90, 0)); d = ImageDraw.Draw(im)
for b in range(46):
    a = random.uniform(-.2, 3.34) if random.random() < .75 else random.random() * 6.28; r = random.random() ** .5 * C * .74; x, y = C + math.cos(a) * r, C - math.sin(a) * r * .8 + 120; k = 90 + 130 * b / 46
    for i in range(130): q = random.random() * 6.28; l = random.uniform(90, 200); c = int(k + random.uniform(-25, 25)); d.line([(x, y), (x + math.cos(q) * l, y + math.sin(q) * l * .8 - 20)], fill=(int(c * .9), c, int(c * .78), 255), width=7)
im.resize((512, 512), Image.LANCZOS).save(OUT + '/sosna.webp', quality=88, exact=True)
im = Image.new('RGBA', (S, S), (170, 160, 100, 0)); d = ImageDraw.Draw(im)
for n in range(170):
    x = C + random.gauss(0, .2) * S; l = random.uniform(.45, .97) * S * (1 - .5 * abs(x - C) / C); be = random.gauss(0, .16) * S + (x - C) * .35; w = random.uniform(9, 20); k = 95 + 135 * n / 170; c = (int(k), int(k * .97), int(k * .72), 255); L_, R_ = [], []
    for i in range(13): t = i / 12; px, py = x + be * t * t, S - l * t; q = w * (1 - t) ** .7; L_.append((px - q, py)); R_.append((px + q, py))
    d.polygon(L_ + R_[::-1], fill=c)
    if n % 6 == 0: px, py = L_[-1]; [d.ellipse((px - 14 + random.uniform(-14, 14), py + j * 16 - 12, px + 14 + random.uniform(-14, 14), py + j * 16 + 14), fill=(210, 190, 140, 255)) for j in range(12)]
im.resize((512, 512), Image.LANCZOS).save(OUT + '/trawa.webp', quality=88, exact=True)
