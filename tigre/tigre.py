# Tigre: duży czarny pies, klapnięte uszy, siwa pierś i łapy, biały koniuszek ogona. Części do ruchu: tułów, głowa, ucho, łapy. Przód to -z.
import sys, numpy as np, json, base64, os; sys.path.insert(0, '../dlonie')
from dlonie import smin, cap, ell; from skimage.measure import marching_cubes; import bpy
A = np.array
def rotx(P, c, a): c = A(c); s, k = np.sin(a), np.cos(a); q = P - c; return np.stack([q[..., 0], q[..., 1] * k + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * k], -1) + c
def tulow(P):
    d = ell(P, (0, .465, -.175), (.128, .178, .20)); d = smin(d, ell(P, (0, .435, -.255), (.098, .125, .115)), .05)
    d = smin(d, ell(P, (0, .505, .055), (.112, .135, .25)), .07); d = smin(d, ell(P, (0, .525, .265), (.110, .118, .150)), .06)
    d = smin(d, cap(P, (0, .600, -.16), (0, .60, .20), .055, .060), .06)
    d = smin(d, cap(P, (0, .565, -.235), (0, .735, -.395), .112, .083), .05); d = smin(d, cap(P, (0, .47, -.30), (0, .66, -.415), .075, .062), .05)
    for s in (-1, 1): d = smin(d, ell(P, (s * .088, .48, -.175), (.050, .125, .088)), .045); d = smin(d, ell(P, (s * .083, .475, .265), (.060, .125, .105)), .05)
    return d
def glowa(P):  # początek w potylicy (0,0,0) = świat (0,.755,-.415)
    d = ell(P, (0, .022, -.035), (.079, .073, .092)); d = smin(d, cap(P, (0, -.045, .025), (0, -.005, -.03), .066, .066), .03)
    q = P.copy(); q[..., 1] = (P[..., 1] + .018) * .92 - .018; d = smin(d, cap(q, (0, .004, -.09), (0, -.014, -.198), .046, .035), .032)
    for s in (-1, 1): d = smin(d, ell(P, (s * .026, -.030, -.165), (.021, .026, .048)), .016); d = smin(d, ell(P, (s * .050, -.012, -.055), (.032, .042, .05)), .02); d = smin(d, ell(P, (s * .034, .052, -.083), (.021, .013, .022)), .014)
    d = smin(d, cap(P, (0, -.046, -.06), (0, -.046, -.165), .024, .019), .014); d = smin(d, ell(P, (0, .010, -.212), (.023, .017, .020)), .008)
    for s in (-1, 1): d = np.maximum(d, -(np.linalg.norm(P - A((s * .0115, .008, -.2315)), axis=-1) - .0055)); d = np.maximum(d, -(np.linalg.norm(P - A((s * .0395, .033, -.1005)), axis=-1) - .0105))
    d = np.maximum(d, -(cap(P, (0, -.032, -.225), (0, -.040, -.13), .0022, .0022))); return d
def ucho(P):  # lewe? x>0, początek przy nasadzie (.062,.055,-.02) głowy, zwisa
    t = np.clip(-P[..., 1] / .125, 0, 1); q = P.copy(); q[..., 0] = P[..., 0] - .030 * np.sin(np.minimum(t * 1.9, 1.57)) + .010 * t * t; q[..., 2] = P[..., 2] + .018 * t
    w = .020 + .030 * np.sin(np.clip(t * 2.5 + .35, 0, 3.0)); return np.maximum(np.sqrt((q[..., 0] / .0068) ** 2 + (q[..., 2] / w) ** 2 + (np.maximum(0, np.abs(P[..., 1] + .060) - .055) / .012) ** 2) - 1, -1) * .0062
def lapa_p1(P): d = cap(P, (0, .01, 0), (.002, -.165, .035), .060, .040); return smin(d, ell(P, (0, -.05, .01), (.048, .09, .062)), .03)
def lapa_p2(P):  # łokieć w zerze
    d = cap(P, (0, .01, 0), (-.002, -.165, -.012), .0365, .0255); d = smin(d, cap(P, (-.002, -.165, -.012), (-.002, -.262, -.022), .0265, .0235), .012); d = smin(d, ell(P, (-.002, -.283, -.045), (.034, .024, .046)), .018)
    for i in (-1.5, -.5, .5, 1.5): d = smin(d, ell(P, (-.002 + i * .0155, -.287, -.072 - .006 * (abs(i) < 1)), (.0098, .0165, .022)), .005)
    return np.maximum(d, -(P[..., 1] + .306))
def lapa_t1(P): d = cap(P, (0, .01, 0), (.012, -.185, -.085), .088, .050); return smin(d, ell(P, (0, -.055, -.005), (.060, .115, .098)), .04)
def lapa_t2(P):  # kolano w zerze
    d = cap(P, (0, .0, 0), (-.004, -.128, .145), .046, .0215); d = smin(d, cap(P, (-.004, -.120, .146), (-.004, -.262, .116), .0205, .0195), .012); d = smin(d, ell(P, (-.004, -.279, .090), (.032, .022, .047)), .018)
    for i in (-1.5, -.5, .5, 1.5): d = smin(d, ell(P, (-.004 + i * .0148, -.283, .062 - .006 * (abs(i) < 1)), (.0094, .0158, .022)), .005)
    return np.maximum(d, -(P[..., 1] + .300))
rng = np.random.default_rng(7); FR = rng.normal(0, 1, (7, 3)); PH = rng.random(7) * 6.28
def szum(v, f): return sum(np.sin(v @ (FR[i] * f) + PH[i]) for i in range(7)) / 7
def siatka(n, f, lo, hi, H, cel):
    lo, hi = A(lo), A(hi); g = [np.arange(l, h, H) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = np.stack([f(x) for x in X]); v, t, _, _ = marching_cubes(D, 0, spacing=(H,) * 3); v += lo
    me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('x', 'DECIMATE'); m.ratio = min(1, cel / len(t)); bpy.ops.object.modifier_apply(modifier='x'); me = o.data; me.calc_loop_triangles(); v = A([q.co[:] for q in me.vertices]); t = A([q.vertices[:] for q in me.loop_triangles]); bpy.data.objects.remove(o)
    e = 8e-4; N = np.stack([f(v + np.eye(3)[i] * e) - f(v - np.eye(3)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if np.einsum('ij,ij->i', np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), N[t].mean(1)).mean() < 0: t = t[:, ::-1]
    ao = np.ones(len(v))
    for s, w in ((.006, .3), (.016, .3), (.035, .25)): ao -= w * np.clip(1 - f(v + N * s) / s, 0, 1)
    c = np.tile(A([.020, .0185, .018]), (len(v), 1)); c *= (1 + .35 * szum(v, 60) + .25 * szum(v * [1, 1, .35], 260))[:, None]; c += np.clip(N[:, 1], 0, 1)[:, None] * A([.010, .008, .007])
    si = np.zeros(len(v)); z, y, x = v[:, 2], v[:, 1], v[:, 0]; sz = .5 + .5 * szum(v, 330)
    if n == 'tulow': si = np.clip(1.5 - np.abs(x) / .05, 0, 1) * np.clip((-z - .20) / .07, 0, 1) * np.clip((.60 - y) / .09, 0, 1) * np.clip(-N[:, 2] + .25 - N[:, 1] * .4, 0, 1); si = np.maximum(si, .8 * np.clip(-N[:, 1] * 1.6 - .5, 0, 1) * np.clip(1.2 - np.abs(x) / .06, 0, 1))
    if n == 'glowa': si = .55 * np.clip((-.028 - y) / .02, 0, 1) * np.clip((-z - .05) / .05, 0, 1); ns = np.linalg.norm(v - [0, .010, -.214], axis=1) < .026; c[ns] = [.012, .011, .012]; br = np.exp(-(((np.abs(x) - .034) / .012) ** 2 + ((y - .062) / .008) ** 2 + ((z + .088) / .02) ** 2)); c += br[:, None] * A([.03, .018, .008])
    if n in ('p2', 't2'): si = .95 * np.clip((-.175 - y) / .09, 0, 1)
    si = si * np.clip(.25 + 1.5 * sz, 0, 1); c = c * (1 - si[:, None]) + si[:, None] * A([.155, .15, .145]) * (.55 + .8 * sz[:, None]); c *= (.35 + .65 * np.clip(ao, 0, 1))[:, None]; c = np.clip(c, 0, 1) ** (1 / 2.2)
    s = float(np.abs(v).max()); q = lambda a, k, ty: base64.b64encode((a * k).round().astype(ty).tobytes()).decode(); print(n, len(v), len(t)); return dict(n=len(v), s=s, p=q(v / s, 32767, '<i2'), k=q(np.clip(N, -1, 1), 32767, '<i2'), c=q(c, 255, 'u1'), i=base64.b64encode(t.astype('<u2').tobytes()).decode()), v, N, c ** 2.2, t
C = {'tulow': (tulow, (-.2, .2, -.52), (.2, .85, .46), .006, 5200), 'glowa': (glowa, (-.12, -.13, -.25), (.12, .12, .11), .0034, 4600), 'ucho': (ucho, (-.02, -.14, -.08), (.06, .02, .06), .0026, 700), 'p1': (lapa_p1, (-.09, -.23, -.09), (.09, .09, .1), .0048, 700), 'p2': (lapa_p2, (-.06, -.32, -.12), (.06, .06, .05), .0036, 1500), 't1': (lapa_t1, (-.11, -.26, -.17), (.11, .12, .12), .0052, 800), 't2': (lapa_t2, (-.07, -.32, -.06), (.07, .06, .2), .0036, 1500)}
if __name__ == '__main__':
    res = {}; M = {}
    for n, a in C.items(): r = siatka(n, *a); res[n] = r[0]; M[n] = r[1:]
    json.dump(res, open('../dane/tigre.json', 'w')); print(os.path.getsize('../dane/tigre.json') // 1024, 'KB')
    V, N, K, T = [], [], [], []; o = 0
    def dod(n, t, lus=1):
        global o; v, nn, c, f = M[n]; v = v * [lus, 1, 1] + t; V.append(v); N.append(nn * [lus, 1, 1]); K.append(c); T.append((f if lus > 0 else f[:, ::-1]) + o); o += len(v)
    dod('tulow', A([0, 0, 0])); H = A([0, .765, -.415]); dod('glowa', H)
    for s in (1, -1): dod('ucho', H + [s * .056, .058, -.012], s); dod('p1', A([s * .083, .475, -.205]), s); dod('p2', A([s * .085, .306, -.170]), s); dod('t1', A([s * .078, .490, .275]), s); dod('t2', A([s * .090, .300, .190]), s)
    V, N, K, T = map(np.concatenate, (V, N, K, T)); from PIL import Image
    def rys(a, e, S=620):
        a, e = np.radians(a), np.radians(e); Rm = A([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); Re = A([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]); M_ = Re @ Rm; p = (V - [0, .44, -.08]) @ M_.T; n = N @ M_.T; L = A([.45, .7, .55]); L /= np.linalg.norm(L); hv = A([.25, .4, .88]); sh = (.5 + 1.6 * np.clip(n @ L, 0, 1))[:, None] * K * 2.2 + .05 * np.clip(n @ hv, 0, 1)[:, None] ** 14; sh = np.clip(sh, 0, 1) ** (1 / 2.2); im = np.full((S, S, 3), .8); zb = np.full((S, S), -9.); xy = p[:, :2] * S * .92 * [1, -1] + S / 2
        for t in T:
            a_ = xy[t]; lo = np.maximum(np.floor(a_.min(0)).astype(int), 0); hi = np.minimum(np.ceil(a_.max(0)).astype(int) + 1, S)
            if (hi <= lo).any(): continue
            d = (a_[1, 0] - a_[0, 0]) * (a_[2, 1] - a_[0, 1]) - (a_[2, 0] - a_[0, 0]) * (a_[1, 1] - a_[0, 1])
            if d >= -1e-9: continue
            X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); w1 = ((X - a_[0, 0]) * (a_[2, 1] - a_[0, 1]) - (a_[2, 0] - a_[0, 0]) * (Y - a_[0, 1])) / d; w2 = ((a_[1, 0] - a_[0, 0]) * (Y - a_[0, 1]) - (X - a_[0, 0]) * (a_[1, 1] - a_[0, 1])) / d; w0 = 1 - w1 - w2; ok = (w0 >= -.01) & (w1 >= -.01) & (w2 >= -.01); z = w0 * p[t[0], 2] + w1 * p[t[1], 2] + w2 * p[t[2], 2]; ok &= z > zb[Y, X]; Yk, Xk = Y[ok], X[ok]; zb[Yk, Xk] = z[ok]; im[Yk, Xk] = w0[ok][:, None] * sh[t[0]] + w1[ok][:, None] * sh[t[1]] + w2[ok][:, None] * sh[t[2]]
        return im
    Image.fromarray((np.vstack([np.hstack([rys(90, 8), rys(215, 8)]), np.hstack([rys(165, 12), rys(40, 15)])]) * 255).astype('u1')).save('/tmp/ti.png')
