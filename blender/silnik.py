# Dwusuwowy silnik zaburtowy w stylu radzieckich ósemek (bez znaku firmowego). Korzysta z narzędzi i wypalania z lodz.py.
# Początek układu: środek górnej krawędzi pawęży. x w prawo, y w górę, z do tyłu.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'lodz.py')).read(); __file__ = os.path.join(HERE, 'lodz.py')
exec(SRC[:SRC.index('# ---------- kadłub ----------')])
parts = {k: [] for k in ('mot', 'czapa', 'kolo', 'sruba', 'rumpel', 'bak', 'uchwyt')}
def paint(name, c, chip, bump=.12):
    m = wood(name, [c, c, c, c, chip], .12, bump, .55); return m
ORG = paint('oranz', '#cf7415', '#a08a6a'); LEG = paint('noga', '#1c628f', '#8fa3ad'); ALU = paint('alu', '#85888a', '#c2c5c6', .3); STEEL = paint('stal', '#4b4d4f', '#8f9294', .3); BLK = paint('czarny', '#17181a', '#3c3e40'); BRASS = paint('mosiadz', '#8a6a2e', '#c39a4c'); RED = paint('czerwony', '#8f2418', '#a88878'); GUM = paint('guma', '#1d1c1b', '#33312f')
g0 = lambda v, i: (v[0], v[1], v[2]); cs, sn_, tau = math.cos, math.sin, math.tau
def sup(y, a, b, cz=0, p=3.2, n=28, cx=0):  # zaokrąglony prostokąt w płaszczyźnie xz
    r = []
    for i in range(n): q = i / n * tau; c, s = cs(q), sn_(q); r.append((cx + math.copysign(abs(c) ** (2 / p), c) * a, y, cz + math.copysign(abs(s) ** (2 / p), s) * b))
    return r
def solid(secs, m, grp, bevel=.003): return strip('b', secs, g0, m, grp=grp, bevel=bevel)
def cyl(a, b, r0, r1, m, grp, n=16, bevel=.0015):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u)
    return solid([[tuple(p + (u * cs(e) + v * sn_(e)) * r) for e in [i / n * tau for i in range(n)]] for p, r in ((a, r0), (b, r1))], m, grp, bevel)
def bx(x, y, z, w, h, d, m, grp, bevel=.004): return solid([[(x - w / 2, yy, z - d / 2), (x + w / 2, yy, z - d / 2), (x + w / 2, yy, z + d / 2), (x - w / 2, yy, z + d / 2)] for yy in (y - h / 2, y + h / 2)], m, grp, bevel)
def tube(pts, r, m, grp, n=8):
    P = [Vector(p) for p in pts]; S = []
    for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(Vector((.2, 1, .1))).normalized(); v = d.cross(u); S.append([tuple(p + (u * cs(e) + v * sn_(e)) * r) for e in [k / n * tau for k in range(n)]])
    solid(S, m, grp, 0)
# czapa
S = []
for k in range(9): u = k / 8; y = .12 + .33 * u; e = 1 - .07 * u - (.10 if k == 8 else .035 if k == 7 else 0); S.append([(x, yy - .10 * u * max(0, (z - .10) / .2) , z) for x, yy, z in sup(y, .142 * e, .205 * e, .13)])
solid(S, ORG, 'czapa', .008); solid([sup(.115, .147, .21, .13), sup(.135, .147, .21, .13)], BLK, 'czapa')
for s in (-1, 1): bx(s * .1455, .25, .12, .006, .075, .2, BLK, 'czapa', .002)
# misa, blok, głowica, świece, cewki
solid([sup(.03, .10, .15, .12), sup(.07, .135, .195, .13), sup(.112, .143, .205, .13)], LEG, 'mot', .005); bx(0, .19, .11, .13, .16, .13, ALU, 'mot', .008)
for k in range(5): bx(0, .135 + k * .026, .20, .125, .008, .075, ALU, 'mot', .002)
bx(0, .185, .25, .12, .15, .02, ALU, 'mot')
for y in (.145, .225):
    cyl((.02, y, .26), (.02, y, .278), .014, .014, STEEL, 'mot', 6); cyl((.02, y, .278), (.02, y, .315), .008, .006, ALU, 'mot', 10); cyl((.02, y, .305), (.02, y, .335), .012, .011, GUM, 'mot', 10); tube([(.02, y, .33), (.06, y + .02, .335), (.10, y + .03, .28), (.105, .2, .2)], .0045, GUM, 'mot')
for y in (.15, .21): cyl((.095, y, .14), (.095, y, .20), .022, .022, RED, 'mot', 14)
# gaźnik: gardziel, komora pływakowa, iglica, przepustnica ssania
cyl((-.06, .19, .07), (-.10, .19, .02), .026, .026, BRASS, 'mot'); cyl((-.10, .19, .02), (-.112, .19, .006), .032, .034, ALU, 'mot'); cyl((-.095, .115, .055), (-.095, .185, .055), .027, .027, BRASS, 'mot', 20); cyl((-.095, .185, .055), (-.095, .196, .055), .031, .031, BRASS, 'mot', 20)
cyl((-.07, .215, .03), (-.07, .265, .03), .006, .005, STEEL, 'mot', 8); cyl((-.07, .262, .03), (-.07, .275, .03), .016, .016, BRASS, 'mot', 12); tube([(-.12, .15, .055), (-.15, .14, .02), (-.14, .09, -.03), (-.10, .05, -.06)], .006, GUM, 'mot')
# koło zamachowe z rowkiem na linkę i nacięciem
S = [[(cs(e) * r, y, .11 + sn_(e) * r) for e in [i / 40 * tau for i in range(40)]] for y, r in ((.285, .10), (.29, .118), (.303, .118), (.307, .106), (.325, .106), (.329, .118), (.342, .118), (.347, .112), (.347, .05), (.352, .045))]; strip('k', [[(x, y, z - .11) for x, y, z in q] for q in S], g0, ALU, grp='kolo', bevel=0)
for i in range(8): q = i / 8 * tau; cyl((cs(q) * .083, .346, sn_(q) * .083), (cs(q) * .083, .3485, sn_(q) * .083), .013, .013, BLK, 'kolo', 12, 0)
cyl((0, .35, 0), (0, .368, 0), .016, .016, STEEL, 'kolo', 6); bx(.112, .336, 0, .016, .02, .012, BLK, 'kolo', .001)
for i in range(30): q = i / 30 * tau; cyl((cs(q) * .117, .287, sn_(q) * .117), (cs(q) * .117, .3, sn_(q) * .117), .0045, .0045, ALU, 'kolo', 5, 0)
# noga, płyta antykawitacyjna, przekładnia, płetwa
def foil(y, a, b, cz): return [(math.copysign(abs(sn_(e)), sn_(e)) * a * (1 - .35 * cs(e)), y, cz - cs(e) * b * -1) for e in [i / 24 * tau for i in range(24)]]
solid([foil(y, a, b, c) for y, a, b, c in ((.04, .05, .075, .11), (-.06, .045, .07, .11), (-.15, .033, .062, .115), (-.45, .027, .06, .12), (-.68, .024, .065, .125), (-.82, .026, .075, .13), (-.9, .024, .07, .13))], LEG, 'mot', 0)
solid([[(x, y, z) for x, y, z in sup(yy, .085, .13, .17, 2.4)] for yy in (-.70, -.692)], LEG, 'mot', .002)
S = []
for z, r in ((-.02, .006), (0, .022), (.04, .036), (.12, .040), (.2, .037), (.235, .031)): S.append([(cs(e) * r, -.9 + sn_(e) * r, z) for e in [i / 18 * tau for i in range(18)]])
solid(S, LEG, 'mot', 0); solid([[(-.006, y, a), (.006, y, a), (.005, y, b), (-.005, y, b)] for y, a, b in ((-.92, .04, .17), (-1.03, .10, .17))], LEG, 'mot')
# śruba trójłopatkowa, oś w z = 0 lokalnie
cyl((0, 0, 0), (0, 0, .065), .031, .026, ALU, 'sruba', 18); cyl((0, 0, .065), (0, 0, .10), .022, .010, BLK, 'sruba', 14); cyl((-.036, 0, .045), (.036, 0, .045), .0035, .0035, STEEL, 'sruba', 8, 0)
for b in range(3):
    S = []
    for k in range(8):
        u = k / 7; r = .024 + .086 * u; w = .036 * math.sin(math.pi * min(1, .28 + u * .68)) ** .6 + .004; pt = math.atan2(.17, tau * r); q0 = b / 3 * tau + .15 * u; ring = []
        for sx, th in ((-1, 1), (0, 1), (1, 1), (1, -1), (0, -1), (-1, -1)): t = sx * w; dz = t * math.sin(pt) + th * .0022 * (1 if sx == 0 else .5); dq = t * cs(pt) / r; ring.append((cs(q0 + dq) * r, sn_(q0 + dq) * r, .032 + dz))
        S.append(ring)
    solid(S, ALU, 'sruba', 0)
# uchwyt na pawęży ze śrubami
for s in (-1, 1): bx(s * .07, -.05, -.055, .022, .16, .018, LEG, 'uchwyt'); bx(s * .07, .02, -.01, .022, .022, .11, LEG, 'uchwyt'); bx(s * .07, -.06, .045, .022, .18, .018, LEG, 'uchwyt'); cyl((s * .07, -.08, -.115), (s * .07, -.08, -.02), .007, .007, STEEL, 'uchwyt', 10); cyl((s * .07 - .03, -.08, -.112), (s * .07 + .03, -.08, -.112), .006, .006, STEEL, 'uchwyt', 8)
cyl((-.095, .015, .05), (.095, .015, .05), .012, .012, STEEL, 'uchwyt', 12)
# rumpel z manetką gazu, w stronę dziobu
tube([(.0, .075, -.03), (0, .085, -.14), (0, .10, -.28)], .013, LEG, 'rumpel', 10); cyl((0, .10, -.27), (0, .125, -.46), .019, .0195, GUM, 'rumpel', 16); cyl((0, .125, -.46), (0, .1262, -.47), .021, .018, GUM, 'rumpel', 16)
for k in range(7): cyl((0, .1025 + k * .0032, -.29 - k * .024), (0, .1033 + k * .0032, -.296 - k * .024), .0212, .0212, GUM, 'rumpel', 16, 0)
# zbiornik
solid([[(x, y, z) for x, y, z in sup(y, a, b, 0, 4.5)] for y, a, b in ((0, .19, .125), (.02, .2, .135), (.19, .2, .135), (.215, .185, .12))], ORG, 'bak', .006); cyl((-.1, .21, 0), (-.1, .24, 0), .035, .035, BLK, 'bak', 16); tube([(-.05, .28, 0), (-.05, .285, 0), (0, .29, 0), (.05, .285, 0), (.05, .22, 0)], .008, STEEL, 'bak'); tube([(-.05, .285, 0), (-.05, .21, 0)], .008, STEEL, 'bak')
A = SRC[SRC.index('# ---------- wspólny atlas'):SRC.index('# podgląd')]; A = A.replace("{'boat': (0, 0, 0), 'oar': (4, 0, 0), 'h0': (6, 0, 0), 'h1': (7, 0, 0), 'rk': (8, 0, 0)}[g]", "(2 * list(obs).index(g), 0, 0)").replace("obs['boat']", "obs['mot']").replace("'lodz_", "'silnik_").replace('lodz.json', 'silnik.json').replace('distance = .5', 'distance = .25'); SIZE = 1024; assert '(4, 0, 0)' not in A; exec(A)
for g, o in obs.items(): o.location = {'kolo': (0, -.11, 0), 'sruba': (0, -.24, -.9), 'bak': (-.55, .1, -.8), 'czapa': (.42, -.1, -.35)}.get(g, (0, 0, 0)); o.select_set(False)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40; q = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); q.data.energy = 4; q.rotation_euler = (.8, .2, -.6); sc.collection.objects.link(q); sc.world.color = (.4, .46, .52); sc.cycles.samples = 40; sc.render.resolution_x = 900; sc.render.resolution_y = 700; sc.view_settings.view_transform = 'Standard'
for n, (p, t) in enumerate((((-1.3, 1.5, .5), (0, -.1, -.3)), ((-.55, .55, .62), (-.02, -.1, .2)))): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, f'm{n}.png'); bpy.ops.render.render(write_still=True)
