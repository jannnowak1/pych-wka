# Dwusuwowy silnik zaburtowy w stylu radzieckich ósemek (bez znaku firmowego). Korzysta z narzędzi i wypalania z lodz.py.
# Początek układu: środek górnej krawędzi pawęży. x w prawo, y w górę, z do tyłu.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'lodz.py')).read(); __file__ = os.path.join(HERE, 'lodz.py')
exec(SRC[:SRC.index('# ---------- kadłub ----------')])
parts = {k: [] for k in ('mot', 'czapa', 'kolo', 'sruba', 'rumpel', 'bak', 'uchwyt')}
def paint(name, c, chip, bump=.12):
    m = wood(name, [c, c, c, c, chip], .12, bump, .55); return m
ORG = paint('oranz', '#cf7415', '#a08a6a'); LEG = paint('noga', '#1c628f', '#8fa3ad'); ALU = paint('alu', '#85888a', '#c2c5c6', .3); STEEL = paint('stal', '#4b4d4f', '#8f9294', .3); BLK = paint('czarny', '#17181a', '#3c3e40'); BRASS = paint('mosiadz', '#8a6a2e', '#c39a4c'); RED = paint('czerwony', '#8f2418', '#a88878'); GUM = paint('guma', '#1d1c1b', '#33312f')
COP = paint('miedz', '#8a4f2c', '#c98a5a'); GLS = paint('szklo', '#a9a06a', '#d6d0a8'); PLT = paint('tabliczka', '#b8b9b4', '#e4e4de', .05); YEL = paint('zolty', '#b8902a', '#d8b860')
def wear(m, lo, hi, tone, grime):
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = bs.inputs['Base Color'].links; src = L[0].from_socket if L else None
    if src is None: return
    N = nt.nodes.new; ge = N('ShaderNodeNewGeometry'); bv = N('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = .0035; dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; nt.links.new(ge.outputs['True Normal'], dt.inputs[0]); nt.links.new(bv.outputs[0], dt.inputs[1]); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .985; mr.inputs['From Max'].default_value = .9; nt.links.new(dt.outputs['Value'], mr.inputs['Value'])
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38; nz.inputs['Detail'].default_value = 7; r2 = N('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = .42; r2.inputs['From Max'].default_value = .6; nt.links.new(nz.outputs[0], r2.inputs['Value'])
    mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(mr.outputs[0], mu.inputs[0]); nt.links.new(r2.outputs[0], mu.inputs[1])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (*tone, 1); cin = [i for i in mx.inputs if i.type == 'RGBA']; nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(src, cin[0]); cin[1].default_value = (*tone, 1); o1 = [o for o in mx.outputs if o.type == 'RGBA'][0]
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .03; n3 = N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 11; n3.inputs['Detail'].default_value = 6; ad = N('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(ao.outputs['AO'], ad.inputs[0]); nt.links.new(n3.outputs[0], ad.inputs[1]); r3 = N('ShaderNodeMapRange'); r3.inputs['From Min'].default_value = .75; r3.inputs['From Max'].default_value = 1.38; r3.inputs['To Min'].default_value = grime; r3.inputs['To Max'].default_value = 0; nt.links.new(ad.outputs[0], r3.inputs['Value'])
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; c2 = [i for i in m2.inputs if i.type == 'RGBA']; nt.links.new(r3.outputs[0], m2.inputs[0]); nt.links.new(o1, c2[0]); c2[1].default_value = (.028, .02, .012, 1); nt.links.new([o for o in m2.outputs if o.type == 'RGBA'][0], bs.inputs['Base Color'])
for m, tn, gr in ((ORG, (.42, .37, .3), .5), (LEG, (.45, .47, .48), .7), (ALU, (.62, .62, .6), .85), (STEEL, (.5, .48, .45), .8), (BRASS, (.72, .58, .3), .75), (COP, (.8, .5, .3), .6), (PLT, (.8, .8, .78), .5)): wear(m, .515, .58, tn, gr)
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
for i in range(8): q = i / 8 * tau; cyl((cs(q) * .083, .346, sn_(q) * .083), (cs(q) * .083, .3474, sn_(q) * .083), .0125, .0125, BLK, 'kolo', 18, 0)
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
    for k in range(15):
        u = k / 14; r = .024 + .086 * u; w = .036 * math.sin(math.pi * min(1, .28 + u * .68)) ** .6 + .004; pt = math.atan2(.17, tau * r); q0 = b / 3 * tau + .15 * u; ring = []
        for sx, th in ((-1, 1), (0, 1), (1, 1), (1, -1), (0, -1), (-1, -1)): t = sx * w; dz = t * math.sin(pt) + th * .0022 * (1 if sx == 0 else .5); dq = t * cs(pt) / r; ring.append((cs(q0 + dq) * r, sn_(q0 + dq) * r, .032 + dz))
        S.append(ring)
    solid(S, ALU, 'sruba', 0)
# uchwyt na pawęży ze śrubami
for s in (-1, 1): bx(s * .07, -.05, -.055, .022, .16, .018, LEG, 'uchwyt'); bx(s * .07, .02, -.01, .022, .022, .11, LEG, 'uchwyt'); bx(s * .07, -.06, .045, .022, .18, .018, LEG, 'uchwyt'); cyl((s * .07, -.08, -.115), (s * .07, -.08, -.02), .007, .007, STEEL, 'uchwyt', 10); cyl((s * .07 - .03, -.08, -.112), (s * .07 + .03, -.08, -.112), .006, .006, STEEL, 'uchwyt', 8)
cyl((-.095, .015, .05), (.095, .015, .05), .012, .012, STEEL, 'uchwyt', 12)
# ---------- osprzęt i detale ----------
def bolt(a, d, r=.0055, m=None, grp='mot'):  # łeb sześciokątny z podkładką
    a = Vector(a); d = Vector(d).normalized(); m = m or STEEL; cyl(a, a + d * .0015, r * 1.7, r * 1.7, m, grp, 10, 0); cyl(a + d * .0015, a + d * .0065, r, r, m, grp, 6, .0006)
def clip(p, m=STEEL, r=.009): cyl((p[0], p[1] - .004, p[2]), (p[0], p[1] + .004, p[2]), r, r, m, 'mot', 10, 0)
# czapa: szpary powietrza po bokach, zatrzaski, uchwyt do zdejmowania, przetłoczenie
for s in (-1, 1):
    for k in range(5): bx(s * .1425, .335 + k * .0135, .15, .006, .005, .12 - k * .008, BLK, 'czapa', .001)
    bx(s * .149, .128, .06, .008, .034, .026, STEEL, 'czapa', .002); bx(s * .154, .146, .06, .006, .012, .018, STEEL, 'czapa', .001); bx(s * .149, .128, .24, .008, .034, .026, STEEL, 'czapa', .002); bx(s * .154, .146, .24, .006, .012, .018, STEEL, 'czapa', .001)
tube([(-.045, .33, .285), (-.045, .345, .338), (-.03, .35, .35), (.03, .35, .35), (.045, .345, .338), (.045, .33, .285)], .0075, BLK, 'czapa')
# głowica: dwa rzędy śrub, wspornik cewek, blaszki
for y in (.12, .185, .25):
    for x in (-.045, .052): bolt((x, y, .26), (0, 0, 1))
bx(.078, .18, .17, .008, .13, .085, STEEL, 'mot', .001)
for y in (.15, .21):
    bolt((.083, y - .012, .205), (1, 0, 0), .0035); tube([(.095, y, .14), (.10, y + .012, .10), (.07, .262, .07), (.03, .278, .06)], .0028, BLK, 'mot', 6); cyl((.095, y, .20), (.095, y, .212), .008, .006, GUM, 'mot', 10)
# iskrownik pod kołem zamachowym: podstawa z żebrem, dźwignia przyspieszenia zapłonu i cięgno do przepustnicy
cyl((0, .268, .11), (0, .284, .11), .092, .094, ALU, 'mot', 32); bx(-.098, .274, .10, .034, .006, .016, STEEL, 'mot', .001); cyl((-.112, .27, .10), (-.112, .283, .10), .004, .004, BRASS, 'mot', 8, 0); tube([(-.112, .274, .10), (-.116, .24, .085), (-.113, .20, .035)], .0026, STEEL, 'mot', 6)
# gaźnik: kołnierz ze śrubami, dźwigienka, korek spustowy, siatka wlotu, popychacz pływaka
for q in (-1, 1): bolt((-.066 + q * .018, .19 + q * .022, .066), (-.62, 0, -.78), .0045, BRASS)
bx(-.082, .222, .045, .022, .004, .008, STEEL, 'mot', .0008); cyl((-.095, .108, .055), (-.095, .115, .055), .009, .009, BRASS, 'mot', 6); cyl((-.095, .196, .055), (-.095, .206, .055), .0045, .004, BRASS, 'mot', 8); cyl((-.095, .196, .055), (-.095, .2, .055), .02, .017, BRASS, 'mot', 16)
for q in range(3): a_ = q / 3 * tau; bolt((-.095 + cs(a_) * .024, .196, .055 + sn_(a_) * .024), (0, 1, 0), .003, STEEL)
for q in (-1, 0, 1): tube([(-.1125 + q * .012, .167, .0055 - q * .0095), (-.1125 + q * .012, .213, .0055 - q * .0095)], .0012, STEEL, 'mot', 5); tube([(-.137, .19 + q * .012, .026), (-.089, .19 + q * .012, -.013)], .0012, STEEL, 'mot', 5)
cyl((-.07, .275, .03), (-.07, .279, .03), .0165, .013, BRASS, 'mot', 20)
for q in range(14): a_ = q / 14 * tau; bx(-.07 + cs(a_) * .0162, .269, .03 + sn_(a_) * .0162, .002, .011, .002, BRASS, 'mot', 0)
# pompa paliwa z odstojnikiem, opaski na wężykach, króciec
bx(-.082, .145, .125, .03, .05, .045, ALU, 'mot', .005); cyl((-.098, .145, .125), (-.106, .145, .125), .02, .018, ALU, 'mot', 20); [bolt((-.1, .145 + sn_(q / 4 * tau + .78) * .017, .125 + cs(q / 4 * tau + .78) * .017), (-1, 0, 0), .003) for q in range(4)]
tube([(-.085, .118, .12), (-.10, .10, .10), (-.115, .125, .075), (-.108, .15, .062)], .005, GUM, 'mot'); clip((-.085, .115, .12), STEEL, .0065); cyl((-.1, .05, -.06), (-.1, .05, -.09), .010, .009, BRASS, 'mot', 12)
# misa: krawędź ze śrubami, dźwignia biegu z gałką (guzika STOP nie ma: gasi się manetką rumpla)
for q in range(10): a_ = q / 10 * tau; bolt((cs(a_) * .125, .112, .13 + sn_(a_) * .185), (0, 1, 0), .004)
cyl((.135, .075, .06), (.155, .075, .06), .02, .018, ALU, 'mot', 18); bolt((.155, .075, .06), (1, 0, 0), .006); tube([(.158, .075, .06), (.162, .12, .035), (.164, .165, .012)], .006, STEEL, 'mot', 8); cyl((.164, .165, .012), (.166, .195, 0), .012, .013, BLK, 'mot', 14, .003)
# noga: kołnierz, amortyzatory gumowe, krzyżak, obejma, wylot wody kontrolnej, wydech, kratka ssąca, śruby przekładni, anoda
solid([sup(yy, .062, .092, .11, 2.6) for yy in (-.168, -.154)], LEG, 'mot', .002); [bolt((sx * .05, -.154, .11 + sz * .068), (0, 1, 0), .0045) for sx in (-1, 1) for sz in (-1, 1)]
for s in (-1, 1):
    for y in (-.02, -.40): cyl((s * .03, y, .055), (s * .052, y, .055), .019, .019, GUM, 'mot', 16); cyl((s * .052, y, .055), (s * .056, y, .055), .021, .021, STEEL, 'mot', 16); bolt((s * .056, y, .055), (s, 0, 0), .006)
    for k in range(6): bx(s * .0262, -.735 - k * .009, .125, .004, .0035, .05, BLK, 'mot', 0)
    for z in (.06, .19): bolt((s * .037, -.872, z), (s, .25, 0), .005)
cyl((0, -.02, .03), (0, -.42, .03), .022, .022, LEG, 'mot', 18); [cyl((0, y, .03), (0, y - .02, .03), .027, .027, STEEL, 'mot', 18) for y in (-.03, -.39)]; bx(0, -.42, .06, .09, .035, .05, LEG, 'mot', .006); bx(0, -.02, .05, .085, .035, .055, LEG, 'mot', .006)
cyl((-.035, .05, .24), (-.04, .036, .30), .006, .005, BRASS, 'mot', 10); solid([[(x * k, y, zz) for x, y in ((-.022, -.60), (.022, -.60), (.018, -.66), (-.018, -.66))] for zz, k in ((.18, .9), (.197, 1))], LEG, 'mot', .002); bx(0, -.63, .198, .028, .036, .002, BLK, 'mot', 0)
solid([[(x, y, z) for x, z in ((-.004, .20), (.004, .20), (.003, .265), (-.003, .265))] for y in (-.735, -.70)], ALU, 'mot', .001); cyl((0, -.952, .06), (0, -.952, .062), .01, .01, STEEL, 'mot', 8, 0)
# wał napędowy widoczny za śrubą: uszczelniacz
cyl((0, -.9, .232), (0, -.9, .24), .02, .02, BLK, 'mot', 16, 0)
# uchwyt: talerzyki śrub z motylkami, łuk regulacji pochylenia z otworami, linka zabezpieczająca
for s in (-1, 1):
    cyl((s * .07, -.08, -.022), (s * .07, -.08, -.016), .021, .021, STEEL, 'uchwyt', 18)
    for k in range(5): cyl((s * .0815, -.045 - k * .022, .046 + .004 * k), (s * .0825, -.045 - k * .022, .046 + .004 * k), .0045, .0045, BLK, 'uchwyt', 10, 0)
    bolt((s * .081, .015, .05), (s, 0, 0), .009, STEEL, 'uchwyt')
cyl((-.088, -.111, .06), (.088, -.111, .06), .005, .005, STEEL, 'uchwyt', 10); tube([(.055, .02, -.02), (.05, -.05, -.09), (.02, -.13, -.075), (-.02, -.14, -.07), (-.06, -.1, -.09)], .003, STEEL, 'uchwyt', 6)
# zbiornik: przetłoczenia, wlew z odpowietrznikiem, złączka, pas
for y in (.06, .15): solid([sup(y - .006, .2035, .1385, 0, 4.5), sup(y + .006, .2035, .1385, 0, 4.5)], ORG, 'bak', .003)
cyl((-.1, .24, 0), (-.1, .247, 0), .012, .01, STEEL, 'bak', 12); [bx(-.1 + cs(q / 12 * tau) * .035, .226, sn_(q / 12 * tau) * .035, .004, .022, .004, BLK, 'bak', 0) for q in range(12)]; cyl((.14, .205, .04), (.14, .24, .04), .012, .01, BRASS, 'bak', 12); cyl((.14, .205, .04), (.14, .212, .04), .02, .02, STEEL, 'bak', 6)
# ---------- odlewy, żebra, przewody: wygląd używanego silnika ----------
bx(0, .19, .073, .146, .172, .014, ALU, 'mot', .003); [bolt((sx * .066, y, .066), (0, 0, -1), .005) for sx in (-1, 1) for y in (.115, .165, .215, .265)]
for y in (.145, .225): cyl((0, y, .12), (0, y, .245), .0715, .0715, ALU, 'mot', 28, .002)
for y in (.145, .225):
    for k in range(6): cyl((0, y, .145 + k * .016), (0, y, .149 + k * .016), .079, .079, ALU, 'mot', 28, .0008)
solid([sup(y, .062, .010, .262, 3.4) for y in (.098, .102, .272, .276)], ALU, 'mot', .003); [bx(0, y, .276, .085, .005, .006, ALU, 'mot', .001) for y in (.165, .185, .205)]
[bx(-.045 + k * .0225, .19, .0435, .005, .125, .007, ALU, 'mot', .0015) for k in range(5)]; bx(0, .262, .0435, .1, .012, .006, ALU, 'mot', .0015); bx(0, .118, .0435, .1, .012, .006, ALU, 'mot', .0015)
# pokrywa wydechu z żebrami po lewej, płaszcz wodny
bx(-.083, .205, .2, .010, .125, .075, ALU, 'mot', .003)
for k in range(4): bx(-.0895, .162 + k * .028, .2, .004, .006, .06, ALU, 'mot', .001)
[bolt((-.088, .205 + sy * .054, .2 + sz * .03), (-1, 0, 0), .0042) for sy in (-1, 1) for sz in (-1, 1)]
# kolektor ssący: wygięta rura z kołnierzem
tube([(-.03, .19, .085), (-.05, .19, .078), (-.068, .19, .06)], .024, ALU, 'mot', 18); cyl((-.058, .19, .074), (-.065, .19, .065), .031, .031, ALU, 'mot', 20)
# cewki: blaszki rdzenia, zaciski; wiązka przewodów z opaskami
for y in (.15, .21):
    for k in range(7): bx(.0785 + k * .0032, y, .17, .0016, .05, .052, STEEL, 'mot', 0)
    bx(.118, y, .17, .004, .012, .05, BRASS, 'mot', .001); cyl((.118, y, .195), (.126, y, .195), .004, .004, BRASS, 'mot', 8, 0)
for q, m in enumerate((BLK, RED, YEL)): tube([(.05 + q * .006, .272, .04), (.074 + q * .004, .255, .05), (.082 + q * .004, .2, .068), (.084 + q * .004, .135, .07), (.08 + q * .004, .118, .055)], .0022, m, 'mot', 6)
for p in ((.0865, .2, .068), (.0865, .145, .07)): bx(p[0], p[1], p[2], .018, .005, .009, BLK, 'mot', .001)
for y in (.145, .225): tube([(.02, y, .335), (.05, y + .035, .352), (.092, y + .045, .31), (.108, y + .02, .235), (.104, y - .01, .2)], .0056, GUM, 'mot', 8); cyl((.02, y, .285), (.02, y, .289), .0125, .0125, STEEL, 'mot', 6); cyl((.02, y, .281), (.02, y, .284), .0155, .0155, COP, 'mot', 14)
# miedziany przewód paliwa, odstojnik ze szkłem, opaski ślimakowe
tube([(-.098, .135, .118), (-.118, .122, .108), (-.124, .105, .098)], .0035, COP, 'mot', 8); cyl((-.124, .072, .098), (-.124, .1, .098), .0155, .0165, GLS, 'mot', 20); cyl((-.124, .1, .098), (-.124, .109, .098), .0185, .0175, ALU, 'mot', 20); cyl((-.124, .066, .098), (-.124, .072, .098), .006, .006, BRASS, 'mot', 6); tube([(-.143, .094, .098), (-.144, .068, .098), (-.124, .063, .098), (-.104, .068, .098), (-.105, .094, .098)], .0016, STEEL, 'mot', 5); tube([(-.124, .11, .098), (-.13, .13, .08), (-.118, .16, .064)], .0035, COP, 'mot', 8)
# linka gazu z rumpla, cięgno zapłonu, sprężynka
tube([(-.012, .09, -.1), (-.05, .1, -.06), (-.09, .15, -.02), (-.092, .215, .02), (-.085, .223, .042)], .0035, BLK, 'mot', 7); cyl((-.092, .2, .012), (-.092, .215, .02), .0055, .0055, STEEL, 'mot', 8)
for k in range(9): a_ = k / 9; cyl((-.108, .222 + a_ * .03, .05), (-.108, .2235 + a_ * .03, .05), .0045, .0045, STEEL, 'mot', 8, 0)
# misa: żebra odlewu i próg pod czapę, zawiasy zatrzasków
for q in range(22): a_ = q / 22 * tau; x_ = math.copysign(abs(cs(a_)) ** .62, cs(a_)); z_ = math.copysign(abs(sn_(a_)) ** .62, sn_(a_)); solid([[(x_ * r1 - .003 * sn_(a_), y, .125 + z_ * r2 + .003 * cs(a_)), (x_ * r1 + .003 * sn_(a_), y, .125 + z_ * r2 - .003 * cs(a_)), (x_ * (r1 + .006) + .003 * sn_(a_), y, .125 + z_ * (r2 + .006) - .003 * cs(a_)), (x_ * (r1 + .006) - .003 * sn_(a_), y, .125 + z_ * (r2 + .006) + .003 * cs(a_))] for y, r1, r2 in ((.034, .1, .15), (.07, .134, .194), (.104, .141, .203))], LEG, 'mot', 0)
# noga: żebra wzmacniające, szew odlewu, cięgno biegów, tabliczka znamionowa z nitami, korek oleju
for s in (-1, 1):
    bx(s * .012, -.33, .172, .005, .3, .016, LEG, 'mot', .002); bx(s * .02, -.55, .06, .005, .2, .014, LEG, 'mot', .002)
    for y in (-.2, -.64): bx(s * .03, y, .115, .007, .01, .1, LEG, 'mot', .002)
bx(0, -.42, .179, .003, .5, .004, LEG, 'mot', 0); cyl((.036, .02, .075), (.033, -.69, .078), .0032, .0032, STEEL, 'mot', 8, 0); [bx(.035, y, .077, .012, .012, .014, BRASS, 'mot', .002) for y in (-.08, -.36, -.66)]
bx(-.0345, -.28, .118, .002, .058, .078, PLT, 'mot', .0006); [cyl((-.0352, -.28 + sy * .024, .118 + sz * .034), (-.0375, -.28 + sy * .024, .118 + sz * .034), .0026, .002, BRASS, 'mot', 8, 0) for sy in (-1, 1) for sz in (-1, 1)]
for k in range(5): bx(-.0358, -.264 - k * .0085, .116, .0008, .003, .05 - .008 * (k % 3), BLK, 'mot', 0)
cyl((.036, -.9, .12), (.0425, -.9, .12), .0085, .0085, BRASS, 'mot', 16); bx(.0432, -.9, .12, .001, .002, .012, BLK, 'mot', 0); cyl((-.036, -.915, .09), (-.0425, -.915, .09), .0085, .0085, BRASS, 'mot', 16)
# koło: żeberka wentylatora pod rantem, znak GMP, nacięcie na węzeł linki
for i in range(24): q = i / 24 * tau; w_ = .0016; solid([[(cs(q) * r_ - sn_(q) * k_ * w_, y_, sn_(q) * r_ + cs(q) * k_ * w_) for r_, k_ in ((.101, -1), (.101, 1), (.113, 1), (.113, -1))] for y_ in (.3465, .3492)], ALU, 'kolo', 0)
bx(-.112, .3485, 0, .012, .002, .003, RED, 'kolo', 0); cyl((0, .347, 0), (0, .353, 0), .036, .034, STEEL, 'kolo', 30); [bolt((cs(q / 3 * tau) * .026, .353, sn_(q / 3 * tau) * .026), (0, 1, 0), .0045, STEEL, 'kolo') for q in range(3)]
# czapa: przetłoczenia, rant, wkręty, zaczepy
for q_ in (-1, 0, 1):  # trzy niskie, proste przetłoczenia na wierzchu
    S = []
    for z_ in (-.012, .004, .04, .09, .12, .16, .2, .232, .246): h_ = -.004 if z_ in (-.012, .246) else .0042; y_ = .4492 - .5 * max(0, z_ - .1); x_ = q_ * .05; S.append([(x_ - .0105, y_ - .005, z_), (x_ - .006, y_ + h_, z_), (x_ + .006, y_ + h_, z_), (x_ + .0105, y_ - .005, z_)])
    solid(S, ORG, 'czapa', .0015)
solid([sup(.142, .1485, .2115, .13), sup(.149, .1485, .2115, .13)], ORG, 'czapa', .002); [bolt((s * .1465, .19, z), (s, 0, 0), .0045, STEEL, 'czapa') for s in (-1, 1) for z in (.0, .26)]
# rumpel: zawias z nakrętką, podziałka gazu START, pierścień
cyl((-.03, .078, -.045), (.03, .078, -.045), .017, .017, LEG, 'rumpel', 18); bolt((.03, .078, -.045), (1, 0, 0), .009, STEEL, 'rumpel'); bolt((-.03, .078, -.045), (-1, 0, 0), .009, STEEL, 'rumpel'); cyl((0, .0985, -.255), (0, .1, -.27), .0225, .0225, ALU, 'rumpel', 24)
for k in range(5): bx(-.012 + k * .006, .124, -.263, .0012, .0016, .009, BLK if k else RED, 'rumpel', 0)
# ---------- sterowanie i osprzęt zewnętrzny ----------
def put(o, m, grp):  # dowolna siatka Blendera do części
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; a = me.attributes.new('sloj', 'FLOAT_VECTOR', 'POINT'); me.attributes.new('los', 'FLOAT', 'POINT'); [setattr(a.data[i], 'vector', v.co) for i, v in enumerate(me.vertices)]; me.materials.clear(); me.materials.append(m); parts[grp].append(o)
def ball(p, r, m, grp, sg=14): bpy.ops.mesh.primitive_uv_sphere_add(segments=sg, ring_count=sg // 2, radius=r, location=B(*p)); put(bpy.context.object, m, grp)
def ring(p, R, r, m, grp, ax='y', sg=22):
    bpy.ops.mesh.primitive_torus_add(major_segments=sg, minor_segments=6, major_radius=R, minor_radius=r, location=B(*p), rotation={'y': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'z': (math.pi / 2, 0, 0)}[ax]); put(bpy.context.object, m, grp)
def text(t, p, h, u, v, m, grp, d=.0007):  # wypukły napis: u kierunek pisania, v góra liter
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = h; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = d; c.resolution_u = 2; o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); U = Vector(B(*u)).normalized(); W = Vector(B(*v)).normalized(); N_ = U.cross(W)
    from mathutils import Matrix
    o.matrix_world = Matrix.Translation(Vector(B(*p))) @ Matrix((U, W, N_)).transposed().to_4x4(); bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH'); put(bpy.context.object, m, grp)
# manetka: pierścień z napisami STOP i START, strzałka na rumplu, karby, korek na końcu
cyl((0, .101, -.277), (0, .1035, -.292), .0236, .0236, BLK, 'rumpel', 28); cyl((0, .1254, -.463), (0, .1275, -.478), .0225, .019, ALU, 'rumpel', 22); bolt((0, .1275, -.478), (0, .13, -1), .006, BRASS, 'rumpel')
for t_, a_ in (('STOP', -.95), ('START', 0), ('GAZ', .95)): text(t_, (sn_(a_) * .0238, .1022 + cs(a_) * .0238, -.2845), .0086, (cs(a_), -sn_(a_), 0), (0, .13, -1), YEL if t_ != 'STOP' else RED, 'rumpel')
solid([[(-.005, y, -.246), (.005, y, -.246), (0, y, -.258)] for y in (.1105, .1122)], RED, 'rumpel', 0)
for q in range(14): a_ = q / 14 * tau; cyl((cs(a_) * .0196, .1035 + sn_(a_) * .0196, -.296), (cs(a_) * .0198, .1242 + sn_(a_) * .0198, -.455), .0016, .0016, GUM, 'rumpel', 5, 0)
# linka gazu w pancerzu pod rumplem, obejmy, końcówki
tube([(.012, .083, -.262), (.014, .072, -.2), (.012, .063, -.12), (.006, .066, -.065), (-.012, .09, -.06)], .0034, BLK, 'rumpel', 8); [ring((0, y_, z_), .0165, .0024, STEEL, 'rumpel', 'z', 18) for y_, z_ in ((.089, -.18), (.0975, -.243))]; cyl((.012, .082, -.255), (.0118, .0835, -.268), .0052, .0052, BRASS, 'rumpel', 6)
# hamulec skrętu: pokrętło motylkowe z boku zawiasu
cyl((.032, .078, -.045), (.05, .078, -.045), .006, .006, STEEL, 'rumpel', 10); solid([[(.05, .078 + sy * .007, -.045 + sz * .005) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(.062, .078 + sy * .018, -.045 + sz * .0022) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], BRASS, 'rumpel', .001)
# zębatka gazu z wycinkiem i krzywka zapłonu przed blokiem
cyl((.03, .1135, .012), (.03, .1215, .012), .006, .006, STEEL, 'mot', 12)
S = [[(.03 + cs(q / 48 * tau) * (.021 if q % 4 < 2 else .0178), y_, .012 + sn_(q / 48 * tau) * (.021 if q % 4 < 2 else .0178)) for q in range(48)] for y_ in (.1165, .1205)]; solid(S, BRASS, 'mot', 0); bolt((.03, .1215, .012), (0, 1, 0), .005, STEEL)
tube([(.03, .119, .03), (.0, .121, .036), (-.05, .15, .034), (-.1, .2, .03)], .002, STEEL, 'mot', 6); ring((.03, .119, .012), .0125, .002, STEEL, 'mot')
# ssanie: dźwigienka z kulką przy gardzieli, podpis
tube([(-.118, .214, .004), (-.128, .232, -.002), (-.131, .246, -.006)], .0026, STEEL, 'mot', 7); ball((-.131, .25, -.007), .0074, BLK, 'mot'); cyl((-.112, .207, .006), (-.12, .2165, -.001), .0045, .0045, BRASS, 'mot', 10)
# wkręt wolnych obrotów ze sprężyną, podkładki na gaźniku
cyl((-.123, .18, .035), (-.139, .18, .03), .0032, .0032, BRASS, 'mot', 8); [ring((-.1245 - k_ * .0022, .18, .0345 - k_ * .0007), .0042, .0007, STEEL, 'mot', 'x', 10) for k_ in range(5)]; cyl((-.139, .18, .03), (-.1425, .18, .029), .006, .006, BRASS, 'mot', 10)
# luz na misie: tabliczka BIEG / LUZ przy dźwigni, fartuch gumowy
bx(.1515, .1, .1, .0016, .03, .05, PLT, 'mot', .0006); text('BIEG', (.1528, .106, .1), .0095, (0, 0, -1), (0, 1, 0), BLK, 'mot', .0004); text('LUZ', (.1528, .094, .1), .0095, (0, 0, -1), (0, 1, 0), BLK, 'mot', .0004); [ring((.157 + k_ * .0014, .079 + k_ * .006, .058 - k_ * .0035), .0125 - k_ * .0022, .0026, GUM, 'mot', 'y', 16) for k_ in range(4)]
# podpisy odlewane: tabliczka na nodze, numer na bloku
text('8 KM', (-.0362, -.262, .118), .017, (0, 0, 1), (0, 1, 0), BLK, 'mot', .0005); text('Nr 41 837', (0, .2555, .0348), .0115, (-1, 0, 0), (0, 1, 0), ALU, 'mot', .0009)
# świece: sześciokąt, prążki izolatora; fajki z kołnierzem
for y in (.145, .225):
    for k in range(4): cyl((.02, y, .291 + k * .0034), (.02, y, .2926 + k * .0034), .0092, .0092, PLT, 'mot', 14, 0)
    ring((.02, y, .31), .0118, .0022, GUM, 'mot', 'z', 16)
# czapa: uszczelka i klamry z drutu
ring_ = [sup(.108, .1445, .2075, .13), sup(.116, .1445, .2075, .13)]; solid(ring_, GUM, 'czapa', .002)
for s in (-1, 1):
    for z in (.06, .24): tube([(s * .153, .112, z - .009), (s * .158, .126, z - .009), (s * .1575, .142, z - .007), (s * .1575, .142, z + .007), (s * .158, .126, z + .009), (s * .153, .112, z + .009)], .0016, STEEL, 'czapa', 6)
# śruba: nakrętka z zawleczką, rant piasty
cyl((0, 0, .098), (0, 0, .11), .0105, .0095, BRASS, 'sruba', 6); tube([(-.014, 0, .104), (.014, 0, .104), (.0175, .003, .104)], .0014, STEEL, 'sruba', 6); ring((0, 0, .004), .0305, .002, STEEL, 'sruba', 'z', 20)
# noga: pokrywa pompy wody ze śrubami, obejmy cięgna, korki
solid([sup(y_, .034, .05, .118, 2.6) for y_ in (-.668, -.655)], ALU, 'mot', .002); [bolt((sx * .025, -.655, .118 + sz * .035), (0, 1, 0), .0042) for sx in (-1, 1) for sz in (-1, 1)]
# zbiornik: napis, korek z łańcuszkiem, obejma węża
text('BENZYNA + OLEJ', (.0, .105, -.1365), .021, (-1, 0, 0), (0, 1, 0), BLK, 'bak', .0006); [ring((-.06 + k_ * .0062, .2185 + .0014 * (k_ % 2), .03), .0034, .0009, STEEL, 'bak', 'y' if k_ % 2 else 'z', 8) for k_ in range(9)]; ring((.14, .232, .04), .0135, .0022, STEEL, 'bak', 'y', 16)
# uchwyt: pokrętła z kulkami, ząbkowany talerz
for s in (-1, 1):
    for q in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.0085, location=B(s * .07 + q * .03, -.08, -.115)); o_ = bpy.context.object; me = o_.data; a_ = me.attributes.new('sloj', 'FLOAT_VECTOR', 'POINT'); q_ = me.attributes.new('los', 'FLOAT', 'POINT'); [setattr(a_.data[i], 'vector', v.co) for i, v in enumerate(me.vertices)]; me.materials.append(STEEL); parts['uchwyt'].append(o_)
# zbiornik: wskaźnik paliwa, tłoczona krata, pasek
cyl((.04, .213, 0), (.04, .2185, 0), .026, .025, STEEL, 'bak', 24); cyl((.04, .2185, 0), (.04, .2195, 0), .021, .021, PLT, 'bak', 24); bx(.046, .2202, 0, .024, .0008, .002, RED, 'bak', 0)
for s in (-1, 1):
    for q in (-1, 1): solid([[(s * .03 * a + q * .09, y, s * (.139 + d)) for a, y in ((-1.9, .075), (1.9, .075), (1.9, .135), (-1.9, .135))] for d in (-.004, .003)][::s], ORG, 'bak', .002)
# rumpel z manetką gazu, w stronę dziobu
tube([(.0, .075, -.03), (0, .085, -.14), (0, .10, -.28)], .013, LEG, 'rumpel', 10); cyl((0, .10, -.27), (0, .125, -.46), .019, .0195, GUM, 'rumpel', 16); cyl((0, .125, -.46), (0, .1262, -.47), .021, .018, GUM, 'rumpel', 16)
for k in range(7): cyl((0, .1025 + k * .0032, -.29 - k * .024), (0, .1033 + k * .0032, -.296 - k * .024), .0212, .0212, GUM, 'rumpel', 16, 0)
# zbiornik
solid([[(x, y, z) for x, y, z in sup(y, a, b, 0, 4.5)] for y, a, b in ((0, .19, .125), (.02, .2, .135), (.19, .2, .135), (.215, .185, .12))], ORG, 'bak', .006); cyl((-.1, .21, 0), (-.1, .24, 0), .035, .035, BLK, 'bak', 16); tube([(-.05, .28, 0), (-.05, .285, 0), (0, .29, 0), (.05, .285, 0), (.05, .22, 0)], .008, STEEL, 'bak'); tube([(-.05, .285, 0), (-.05, .21, 0)], .008, STEEL, 'bak')
A = SRC[SRC.index('# ---------- wspólny atlas'):SRC.index('# podgląd')]; A = A.replace("{'boat': (0, 0, 0), 'oar': (4, 0, 0), 'h0': (6, 0, 0), 'h1': (7, 0, 0), 'rk': (8, 0, 0)}[g]", "(2 * list(obs).index(g), 0, 0)").replace("obs['boat']", "obs['mot']").replace("'lodz_", "'silnik_").replace('lodz.json', 'silnik.json').replace('distance = .5', 'distance = .25'); SIZE = 2048 if 'pelny' in sys.argv else 1024; assert '(4, 0, 0)' not in A; exec(A)
for g, o in obs.items(): o.location = {'kolo': (0, -.11, 0), 'sruba': (0, -.24, -.9), 'bak': (-.55, .1, -.8), 'czapa': (.42, -.1, -.35)}.get(g, (0, 0, 0)); o.select_set(False)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40; q = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); q.data.energy = 4; q.rotation_euler = (.8, .2, -.6); sc.collection.objects.link(q); sc.world.color = (.4, .46, .52); sc.cycles.samples = 40; sc.render.resolution_x = 900; sc.render.resolution_y = 700; sc.view_settings.view_transform = 'Standard'
for n, (p, t) in enumerate((((-1.3, 1.5, .5), (0, -.1, -.3)), ((-.55, .55, .62), (-.02, -.1, .2)), ((.75, -1.15, .1), (0, -.1, -.35)))): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, f'm{n}.png'); bpy.ops.render.render(write_still=True)
