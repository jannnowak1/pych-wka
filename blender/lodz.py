# Pychówka, wiosło i dłonie: budowa, wypalenie barwy, cieni w zakamarkach i wypukłości, eksport do ../dane
import bpy, math, random, json, base64, sys, os
import numpy as np
from mathutils import Vector, Matrix
random.seed(4); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'dane'); SIZE = 2048 if 'pelny' in sys.argv else 1024
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
L, W0, FL, H = 7.0, .43, .25, .42
def sec(t):
    k = abs(t); bow = t < 0; w = W0 * ((1 - k ** 2.6) if bow else (1 - .3 * k ** 3)) + (.045 if bow else 0) * k; r0 = max(0, k - .5) ** 2; y = .05 + (.8 * r0 + 2.1 * max(0, k - .7) ** 2 if bow else .45 * r0); g0 = .05 + (.8 if bow else .45) * r0
    f = FL * ((1 - .72 * k ** 5) if bow else (1 - .1 * k)); return w, y, w + f, g0 + H + (.32 * max(0, k - .45) ** 2 if bow else 0)
B = lambda x, y, z: (x, -z, y)  # gra (x prawo, y góra, -z dziób) -> Blender
parts = {'boat': [], 'oar': [], 'h0': [], 'h1': [], 'rk': []}
def mesh(name, verts, faces, grain, m, grp='boat', bevel=.004, seg=2):
    me = bpy.data.meshes.new(name); me.from_pydata([B(*v) for v in verts], [], faces); me.validate(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    r = random.random(); a = me.attributes.new('sloj', 'FLOAT_VECTOR', 'POINT'); off = random.random() * 40
    for i, v in enumerate(verts): g = grain(v, i); a.data[i].vector = (g[0] + off, g[1] + off * .37, g[2] + off * .11)
    q = me.attributes.new('los', 'FLOAT', 'POINT')
    for i in range(len(verts)): q.data[i].value = r
    me.materials.append(m); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .6; bpy.ops.object.modifier_apply(modifier='b')
    o.select_set(False); parts[grp].append(o); return o
def strip(name, secs, grain, m, **k):  # secs: lista zamkniętych przekrojów (ta sama liczba punktów)
    n = len(secs[0]); v = [p for s in secs for p in s]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(secs) - 1) for j in range(n)]
    f += [tuple(range(n)), tuple(range((len(secs) - 1) * n, len(secs) * n))]; return mesh(name, v, f, grain, m, **k)
# ---------- materiały ----------
def wood(name, cols, scale=1, bump=.5, wear=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def nd(t, **k):
        n = N.new(t)
        for a, b in k.items(): setattr(n, a, b)
        return n
    at = nd('ShaderNodeAttribute', attribute_name='sloj'); lo = nd('ShaderNodeAttribute', attribute_name='los')
    mp = nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.9 * scale, 26 * scale, 26 * scale); K.new(at.outputs['Vector'], mp.inputs[0])
    n0 = nd('ShaderNodeTexNoise'); n0.inputs['Scale'].default_value = 1.6; K.new(at.outputs['Vector'], n0.inputs['Vector'])
    ad = nd('ShaderNodeVectorMath', operation='ADD'); sm = nd('ShaderNodeVectorMath', operation='SCALE'); sm.inputs['Scale'].default_value = 1.6; K.new(n0.outputs['Color'], sm.inputs[0]); K.new(mp.outputs[0], ad.inputs[0]); K.new(sm.outputs[0], ad.inputs[1])
    g = nd('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 1; g.inputs['Detail'].default_value = 9; g.inputs['Roughness'].default_value = .68; K.new(ad.outputs[0], g.inputs['Vector'])
    fm = nd('ShaderNodeMapping'); fm.inputs['Scale'].default_value = (3 * scale, 170 * scale, 170 * scale); K.new(at.outputs['Vector'], fm.inputs[0]); f = nd('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 1; f.inputs['Detail'].default_value = 3; K.new(fm.outputs[0], f.inputs['Vector'])
    km = nd('ShaderNodeMapping'); km.inputs['Scale'].default_value = (1.5, 5, 5); K.new(at.outputs['Vector'], km.inputs[0]); kn = nd('ShaderNodeTexVoronoi'); kn.inputs['Scale'].default_value = 1.1; K.new(km.outputs[0], kn.inputs['Vector']); kr = nd('ShaderNodeMapRange'); kr.inputs[1].default_value = .06; kr.inputs[2].default_value = .16; kr.inputs[3].default_value = 1; kr.inputs[4].default_value = 0; K.new(kn.outputs['Distance'], kr.inputs[0])
    mx = nd('ShaderNodeMath', operation='MULTIPLY_ADD'); K.new(f.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = .34; K.new(g.outputs[0], mx.inputs[2]); s2 = nd('ShaderNodeMath', operation='SUBTRACT'); K.new(mx.outputs[0], s2.inputs[0]); s2.inputs[1].default_value = .17
    lm = nd('ShaderNodeMath', operation='MULTIPLY_ADD'); K.new(lo.outputs['Fac'], lm.inputs[0]); lm.inputs[1].default_value = .16; lm.inputs[2].default_value = -.08; s3 = nd('ShaderNodeMath', operation='ADD'); K.new(s2.outputs[0], s3.inputs[0]); K.new(lm.outputs[0], s3.inputs[1])
    cr = nd('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .3; e[1].position = .72; hx = lambda c: tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,); e[0].color = hx(cols[0]); e[1].color = hx(cols[2]); q = cr.color_ramp.elements.new(.52); q.color = hx(cols[1]); K.new(s3.outputs[0], cr.inputs[0])
    kd = nd('ShaderNodeMix', data_type='RGBA'); kd.inputs[7].default_value = hx(cols[3]); K.new(kr.outputs[0], kd.inputs[0]); K.new(cr.outputs[0], kd.inputs[6])
    ge = nd('ShaderNodeNewGeometry'); pr = nd('ShaderNodeMapRange'); pr.inputs[1].default_value = .53; pr.inputs[2].default_value = .62; pr.inputs[4].default_value = wear; K.new(ge.outputs['Pointiness'], pr.inputs[0])
    dn = nd('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 7; dn.inputs['Detail'].default_value = 6; tc = nd('ShaderNodeTexCoord'); K.new(tc.outputs['Object'], dn.inputs['Vector']); dr = nd('ShaderNodeMapRange'); dr.inputs[1].default_value = .56; dr.inputs[2].default_value = .72; dr.inputs[4].default_value = wear * .7; K.new(dn.outputs[0], dr.inputs[0]); sx = nd('ShaderNodeMath', operation='MAXIMUM'); K.new(pr.outputs[0], sx.inputs[0]); K.new(dr.outputs[0], sx.inputs[1])
    wd = nd('ShaderNodeMix', data_type='RGBA'); wd.inputs[7].default_value = hx(cols[4]); K.new(sx.outputs[0], wd.inputs[0]); K.new(kd.outputs[2], wd.inputs[6]); K.new(wd.outputs[2], bs.inputs['Base Color'])
    bp = nd('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .006; K.new(s2.outputs[0], bp.inputs['Height']); K.new(bp.outputs[0], bs.inputs['Normal']); bs.inputs['Metallic'].default_value = 0; return m
SIDE = wood('burta', ['#1c1916', '#37312b', '#5a5147', '#141210', '#81776a']); FLOOR = wood('dno', ['#2b2722', '#514a41', '#7b7265', '#1b1815', '#a39a8a'], wear=.8)
RIB = wood('wrega', ['#191614', '#2f2a25', '#4b433b', '#110f0d', '#71675b'], 1.3, .7); SEAT = wood('lawka', ['#2f2b28', '#4f4a45', '#716b64', '#1d1a17', '#989083'], .8); OAK = wood('dab', ['#201b17', '#3d352c', '#5d5144', '#15110e', '#867a69'], 1.2, .8)
ASH = wood('jesion', ['#7a5c38', '#a3824f', '#c4a470', '#5b4227', '#d9c08e'], 1, .35, .5)
def flat(name, c, c2, sc_=40, bump=.3):
    m = wood(name, [c, c, c2, c, c2], .5, bump, .3); return m
IRON = flat('zelazo', '#2c2826', '#5c4a3c'); GLOVE = flat('rekawica', '#6d4a2b', '#94693f', 60, .5); CUFF = flat('mankiet', '#2f3d4d', '#4a5b6c', 60, .5)
# ---------- kadłub ----------
gx = lambda v, i: (v[2], v[0], v[1]); TS = [i / 40 * 2 - 1 for i in range(41)]; T = .03
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a))))
Th = lambda t: T - .017 * ss(.72, 1, -t)  # deski schodzą się cieniej przy dziobnicy
for s in (-1, 1):
    # dwie dolne deski na zakładkę (druga zachodzi na pierwszą od zewnątrz), trzecia, obszewka, szersza, dostawiona do czoła i wpuszczona w dziobnicę
    for a, b, off, t0, m in ((0, .37, 0, -1, SIDE), (.30, .60, 1, -1, SIDE), (.604, 1.04, 1, -.985, SIDE)):
        S = []
        for t in [t0 + (1 - t0) * k / 40 for k in range(41)]:
            w, y, W, Y = sec(t); z = t * L / 2; q_ = Th(t); p = lambda u: (w + (W - w) * u + off * (q_ + .001), y - .03 + (Y - y + .03) * u); (x0, y0), (x1, y1) = p(a), p(b); S.append([(s * x0, y0, z), (s * x1, y1, z), (s * (x1 + q_), y1 - .005, z), (s * (x0 + q_), y0 - .010, z)])
        strip('burta', S, lambda v, i: (v[2], v[1], v[0] * .3), m)
    S = []
    for t in TS[2:-1]: w, y, W, Y = sec(t); z = t * L / 2; q_ = Th(t); S.append([(s * (w + q_ + .001), y - .045, z), (s * (w + q_ + .028), y + .012, z), (s * (w + q_ + .034), y + .010, z), (s * (w + q_ + .007), y - .047, z)])
    strip('bednarka', S, gx, IRON, bevel=0)
N = 5
for j in range(N):
    S = []
    for t in TS: w, y, W, Y = sec(t); z = t * L / 2; g = .0012; x0 = -w + 2 * w * j / N + g; x1 = -w + 2 * w * (j + 1) / N - g; S.append([(x0, y, z), (x1, y, z), (x1, y - .032, z), (x0, y - .032, z)])
    strip('dno', S, lambda v, i: (v[2], v[0], v[1]), FLOOR)
S = []  # ciemne poszycie pod szparami dna
for t in TS: w, y, W, Y = sec(t); z = t * L / 2; S.append([(-w - .01, y - .026, z), (w + .01, y - .026, z), (w + .01, y - .036, z), (-w - .01, y - .036, z)])
strip('dno', S, lambda v, i: (v[2], v[0], v[1]), RIB, bevel=0)
# pawęż
w, y, W, Y = sec(1)
for a, b in ((0, .5), (.51, 1.12)):
    p = lambda u: (w + (W - w) * u, y + (Y - y) * u); (x0, y0), (x1, y1) = p(a), p(b); x0 += .05; x1 += .055; z = L / 2; strip('pawez', [[(-x0, y0 - .02 * (a == 0), z + q), (x0, y0 - .02 * (a == 0), z + q), (x1, y1, z + q + .03), (-x1, y1, z + q + .03)] for q in (-.028, .028)], lambda v, i: (v[0], v[1], v[2]), SIDE)
# wręgi: denniki i krzywulce
for n, z in enumerate((-2.62, -1.78, -.88, .08, 1.02, 1.95, 2.8)):
    w, y, W, Y = sec(z / 3.5); r = random.uniform; fl = [(-w + .001, y - .003), (w - .001, y - .003), (w - .03, y + .062 + r(0, .012)), (-w + .03, y + .062 + r(0, .012))]
    strip('dennik', [[(a, b, z + q) for a, b in fl] for q in (-.036, .036)], lambda v, i: (v[0], v[1], v[2]), RIB, bevel=.007)
    for s in (-1, 1):
        # krzywulec wcięty na zakładkę: przylega do dolnej deski, a wyżej do obszewki cofniętej o grubość deski; każda strona liczona ze swojego przekroju
        zz = z + (.066 if (n + (s > 0)) % 2 else -.066); ln = r(.93, .985); t0 = .078; rn = [1 + r(-.06, .06) for _ in range(12)]; polys = []
        for dz in (-.032, .032):
            t_ = (zz + dz) / 3.5; w, y, W, Y = sec(t_); q_ = Th(t_); side = lambda v, o: (w + (W - w) * v + o * (q_ + .001) + .004, y - .03 + (Y - y + .03) * v); P = []; v0 = .04 / (Y - y + .03)
            pts = [((w - .29 + .27 * a, y - .003), (0, 1), 0) for a in (0, .4, .75)] + [(side(v, o), (-.86, .5), v) for v, o in ((v0, 0), (.2, 0), (.362, 0), (.374, 1), (.5, 1), (.64, 1), (.76, 1), (.87, 1), (ln, 1))]
            for k, (c, nn, v) in enumerate(pts):
                b = (0, .12, .5, .8, 1)[min(k, 4)]; c0 = (c[0] - (q_ + .001 if v > .37 else 0), c[1]); th = t0 * (1.4 if 2 <= k <= 4 else 1.12 if k == 5 else 1) * (1 - .42 * max(0, v - .3)) * rn[k]; P.append((c, (c0[0] - .86 * b * th, c0[1] + (1 - .5 * b) * th)))
            polys.append([p[0] for p in P] + [p[1] for p in reversed(P)])
        v = [(s * a, b, zz + dz) for dz, poly in zip((-.032, .032), polys) for a, b in poly]; m_ = len(polys[0]); h = m_ // 2
        f = [(i, i + 1, m_ - 2 - i, m_ - 1 - i) for i in range(h - 1)]; F = f + [tuple(m_ + i for i in reversed(q)) for q in f] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)]
        mesh('krzywulec', v, F, lambda v, i: (abs(v[0]) * .7 + v[1], v[0] - v[1], v[2]), RIB, bevel=.006)
# ławka masztowa z otworem i podporami
z0 = -1.42; w, y, W, Y = sec(z0 / 3.5); yb = Y - .055
def plank(x0, x1, y0, y1, z0, z1, g, m, **k): return strip('deska', [[(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)] for x in np.linspace(x0, x1, 9)], g, m, **k)
be = plank(-W + .012, W - .012, yb - .045, yb, z0 - .17, z0 + .17, lambda v, i: (v[0], v[2], v[1]), SEAT, bevel=.006)
bpy.ops.mesh.primitive_cylinder_add(radius=.062, depth=.3, vertices=28, location=B(0, yb, z0)); cu = bpy.context.object; bm = be.modifiers.new('o', 'BOOLEAN'); bm.object = cu; bm.operation = 'DIFFERENCE'; bpy.context.view_layer.objects.active = be; bpy.ops.object.modifier_apply(modifier='o'); bpy.data.objects.remove(cu)
for s in (-1, 1): plank(s * (W - .1) - .03, s * (W - .1) + .03, y + .1, yb - .045, z0 - .03, z0 + .03, lambda v, i: (v[1], v[0], v[2]), RIB)
# kratownica podłogi i podest rufowy
for i in range(9):
    x = -.33 + i * .0825; strip('listwa', [[(x - .034, .128, z), (x + .034, .128, z), (x + .034, .106, z), (x - .034, .106, z)] for z in np.linspace(-1.1 + random.uniform(0, .03), 1.98, 14)], gx, FLOOR, bevel=.004)
for i in range(4): zc = 2.2 + i * .2; w, y, W, Y = sec(min(zc, 3.4) / 3.5); plank(-w - .02, w + .02, y + .075, y + .1, zc - .094, zc + .094, lambda v, i: (v[0], v[2], v[1]), FLOOR)
# dziobnica z klocka dębowego: obły czub i kliny wchodzące między burty
w1, y1_, W1, Y1 = sec(-1); S = []
for k in range(22):
    u = k / 21; z = -3.74 + .70 * u; t = max(-1, z / 3.5); w, y, W, Y = sec(t); R = .19 * (1 - .22 * (1 - min(1, u / .28)) ** 2.5); yt = Y1 - .07 + .1 * (1 - .12 * (1 - min(1, u / .28)) ** 2); yt += (Y + .012 - yt) * ss(.3, .62, u); yb = Y1 - .07 - .245 * (1 - .45 * (1 - min(1, u / .34)) ** 2); yb += (max(y + .02, yb) - yb) * ss(.34, .6, u); yb -= .05 * math.exp(-((u - .345) / .07) ** 2)
    m = ss(.3, .52, u); ring = []  # przód obły, dalej klin dopasowany do wewnętrznej strony burt
    for a in range(28):
        q = a / 28 * math.tau; c, e = math.cos(q), math.sin(q); yc = Y1 - .07 + ((yt + yb) / 2 - Y1 + .07) * m; yy = yc + (e * (yt - yc) if e > 0 else -e * (yb - yc)); xr = c * R * (1 if e > 0 else 1 - .22 * e * e)
        v_ = min(1.04, max(0, (yy - y + .03) / (Y - y + .03))); inn = w + (W - w) * v_ + (Th(t) + .001 if v_ > .3 else 0) + .004; xh = math.copysign(min(1, abs(c) * 1.9) ** .7, c) * inn; ring.append((xr + (xh - xr) * m, yy, z))
    S.append(ring)
strip('dziobnica', S, lambda v, i: (v[2], v[0], v[1]), OAK, bevel=.012)
w, y, W, Y = sec(-1)
def link(c, R, r, rot, m=IRON, el=1.5):
    vs, fs = [], []; A, C = 10, 5
    for i in range(A):
        q = i / A * math.tau; d = Vector((math.cos(q) * R, math.sin(q) * R * el, 0)); nd_ = Vector((math.cos(q), math.sin(q), 0))
        for j in range(C): e = j / C * math.tau; p = rot @ (d + nd_ * math.cos(e) * r + Vector((0, 0, math.sin(e) * r))) + Vector(c); vs.append(tuple(p))
    for i in range(A):
        for j in range(C): fs.append((i * C + j, i * C + (j + 1) % C, (i + 1) % A * C + (j + 1) % C, (i + 1) % A * C + j))
    mesh('ogniwo', vs, fs, gx, m, bevel=0)
E3 = lambda a, b, c: Matrix.Rotation(a, 3, 'X') @ Matrix.Rotation(b, 3, 'Y') @ Matrix.Rotation(c, 3, 'Z')
link((0, Y + .085, -3.5), .036, .008, E3(0, 1.57, 0)); link((0, Y + .035, -3.5), .024, .007, E3(0, 0, 0))
for i in range(64):
    a = random.random() * math.tau; q = random.random() ** .6; zc = -2.98 + math.sin(a) * .2 * q; w, y, W, Y = sec(zc / 3.5); link((math.cos(a) * min(.17, w * .8) * q, y + .012 + .055 * (1 - q) * random.random(), zc), .019, .0045, E3(random.uniform(-.9, .9), random.uniform(-.9, .9), random.random() * 6))
# ---------- wiosło pychowe: x szerokość pióra, y długość ----------
P = 3.7
def ell(y, a, b, n=16): return [(math.cos(q / n * math.tau) * a, y, math.sin(q / n * math.tau) * b) for q in range(n)]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); mixf = lambda a, b, t: a + (b - a) * t; ys = [0, .02] + list(np.linspace(.1, 1.5, 15)) + list(np.linspace(1.7, P - .06, 14)); S = []
for yy in ys: k = sm(.75, 1.45, yy); S.append(ell(yy, mixf(.066, .0215, k) * (.9 if yy == 0 else 1), mixf(.013, .0215, k) * (.7 if yy == 0 else 1)))
strip('drag', S, lambda v, i: (v[1], v[0], v[2]), ASH, grp='oar', bevel=0)
strip('okucie', [ell(q, .0685, .0155) for q in (-.004, .09, .17)], lambda v, i: (v[1], v[0], v[2]), IRON, grp='oar', bevel=0)
for x in (-.036, .036): strip('kolec', [[(x + math.cos(a) * r, y0, math.sin(a) * r) for a in (0, 1.57, 3.14, 4.71)] for y0, r in ((.01, .011), (-.085, .002))], lambda v, i: v, IRON, grp='oar', bevel=0)
strip('jarzemko', [[(x, P + math.sin(q / 12 * math.tau) * r, math.cos(q / 12 * math.tau) * r) for q in range(12)] for x, r in ((-.125, .014), (-.115, .02), (0, .0225), (.115, .02), (.125, .014))], lambda v, i: v, ASH, grp='oar', bevel=0)
# ---------- dłonie w skórzanych rękawicach, zaciśnięte na drągu (oś y) ----------
for g, sg in (('h0', 1), ('h1', -1)):
    mb = bpy.data.metaballs.new(g); mb.resolution = .0055; mb.threshold = .25; o = bpy.data.objects.new(g + 'mb', mb); sc.collection.objects.link(o)
    def ball(p, r): e = mb.elements.new(); e.co = B(*p); e.radius = r * 1.45; e.stiffness = 2.4
    for f in range(4):  # palce obejmują drąg
        yy = .033 - f * .0215; R = .0345 - .001 * abs(f - 1)
        for k in range(15): a = -.55 + k / 14 * 4.15; ball((sg * math.cos(a) * R, yy + .003 * math.sin(a), math.sin(a) * R), .0125 if k < 12 else .0118)
    for k in range(7): u = k / 6; ball((sg * (.036 - .02 * u), .034 - .078 * u * .6, -.034 - .004 * u), .021); ball((sg * (.046 + .004 * u), .03 - .062 * u, -.012), .02)
    for k in range(9): a = -.9 - k / 8 * 2.1; ball((sg * math.cos(a) * .038, .052 + .006 * k / 8, math.sin(a) * .038), .0145 - .002 * k / 8)
    wr = Vector((sg * .085, -.03, -.05)); st = Vector((sg * .042, -.005, -.028))
    for k in range(7): p = st.lerp(wr, k / 6); ball(p, .026 - .001 * k)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; me = o.data
    a = me.attributes.new('sloj', 'FLOAT_VECTOR', 'POINT'); q = me.attributes.new('los', 'FLOAT', 'POINT')
    for i, v in enumerate(me.vertices): a.data[i].vector = v.co * 6; q.data[i].value = .5
    me.materials.clear(); me.materials.append(GLOVE); dm = o.modifiers.new('d', 'DECIMATE'); dm.ratio = min(1, 2600 / max(1, len(me.polygons))); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False); parts[g].append(o)
strip('rekaw', [[(math.cos(e) * r * (1 + .05 * math.sin(e * 2 + y * 23)), y, math.sin(e) * r * (1 + .05 * math.cos(e * 3 + y * 17))) for e in [i / 18 * math.tau for i in range(18)]] for y, r in ((-.004, .024), (0, .034), (.045, .0365), (.05, .0325), (.062, .039), (.12, .043), (.2, .041), (.3, .046), (.42, .045), (.6, .052))], lambda v, i: (v[1] * 3, v[0] * 5, v[2] * 5), CUFF, grp='rk', bevel=0)
# ---------- wspólny atlas, wypalanie ----------
obs = {}
for g, l in parts.items():
    for o in bpy.data.objects: o.select_set(False)
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active = l[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = g; obs[g] = o; print(g, len(o.data.polygons))
for g, o in obs.items(): o.location = {'boat': (0, 0, 0), 'oar': (4, 0, 0), 'h0': (6, 0, 0), 'h1': (7, 0, 0), 'rk': (8, 0, 0)}[g]
for o in obs.values(): o.select_set(True); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='atlas')
bpy.context.view_layer.objects.active = obs['boat']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.0012, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .5
for o in obs.values():
    for p in o.data.polygons: p.use_smooth = True
def bake(kind, spp, cs, **k):
    im = bpy.data.images.new(kind, SIZE, SIZE, float_buffer=kind != 'c'); im.colorspace_settings.name = cs
    for m in bpy.data.materials:
        if m.use_nodes: n = m.node_tree.nodes.get('CEL') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'CEL'; n.image = im; m.node_tree.nodes.active = n
    sc.cycles.samples = spp; bpy.ops.object.bake(margin=4, **k); a = np.empty(SIZE * SIZE * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(SIZE, SIZE, 4)[::-1, :, :3]
col = bake('c', 6, 'sRGB', type='DIFFUSE', pass_filter={'COLOR'}); ao = bake('a', 90 if SIZE > 1024 else 40, 'Non-Color', type='AO'); nr = bake('n', 4, 'Non-Color', type='NORMAL')
from PIL import Image
ao = np.clip(ao.mean(2, keepdims=True), 0, 1); print('kolor', col.mean(), 'ao', ao.mean())
Image.fromarray((np.clip(np.concatenate([col, ], 2), 0, 1) * 255).astype('u1')).save(os.path.join(OUT, 'lodz_kolor.webp'), quality=86)
rough = np.clip(1.15 - col.mean(2, keepdims=True) * .9, .55, 1); Image.fromarray((np.concatenate([ao, rough, np.zeros_like(ao)], 2) * 255).astype('u1')).resize((SIZE // 2, SIZE // 2)).save(os.path.join(OUT, 'lodz_ao.webp'), quality=84); Image.fromarray((np.clip(nr, 0, 1) * 255).astype('u1')).save(os.path.join(OUT, 'lodz_wyp.webp'), quality=86)
res = {}
for g, o in obs.items():
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); li = np.empty(nt * 3, 'i4'); me.loop_triangles.foreach_get('loops', li); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; no = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    X = np.concatenate([co[:, [0]], co[:, [2]], -co[:, [1]], no[:, [0]], no[:, [2]], -no[:, [1]], uv], 1); key = np.round(X, 4); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V = X[ix]; I = inv.reshape(-1)[li]; assert len(V) < 65536 * 4
    m = np.abs(V[:, :3]).max(); q = lambda a, s: base64.b64encode((np.clip(a, -1, 1) * s).round().astype('i2').tobytes()).decode(); res[g] = dict(n=len(V), s=float(m), p=q(V[:, :3] / m, 32767), k=q(V[:, 3:6], 32767), u=base64.b64encode((np.clip(V[:, 6:8], 0, 1) * 65535).round().astype('u2').tobytes()).decode(), i=base64.b64encode(I.astype('u4').tobytes()).decode()); print(g, 'wierzch', len(V), 'troj', nt)
json.dump(res, open(os.path.join(OUT, 'lodz.json'), 'w'))
# podgląd
for o in obs.values(): o.select_set(False)
obs['oar'].location = (.75, 1.2, .5); obs['oar'].rotation_euler = (1.5, 0, 0); obs['h0'].location = (.15, 1.9, .75); obs['h1'].location = (-.1, 1.9, .75)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 26; sn = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sn.data.energy = 4; sn.data.angle = .02; sn.rotation_euler = (.9, .3, .6); sc.collection.objects.link(sn); sc.world.color = (.35, .42, .5)
sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.render.resolution_x = 900; sc.render.resolution_y = 560; sc.view_settings.view_transform = 'Standard'
for n, (p, t) in enumerate((((.0, -2.45, 1.75), (0, 1.2, .2)), ((1.9, 5.0, 1.1), (0, 2.4, .35)), ((.55, 1.45, .95), (.02, 1.95, .74)))):
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, f'p{n}.png'); bpy.ops.render.render(write_still=True)
