# Postać na brzegu: chłop w waciaku, gumowcach i czapce, ręce w kieszeniach. Przód to -z.
import sys, numpy as np; sys.path.insert(0, '../dlonie')
from tigre import A, smin, cap, ell, szum; from skimage.measure import marching_cubes; import bpy, json, base64
def czesci(P):
    nogi = None
    for s in (-1, 1):
        d = smin(cap(P, (s * .095, .90, 0), (s * .105, .50, -.01), .098, .066), cap(P, (s * .105, .50, -.01), (s * .11, .12, .02), .068, .064), .03); nogi = d if nogi is None else np.minimum(nogi, d)
    buty = None
    for s in (-1, 1):
        d = smin(cap(P, (s * .11, .36, .012), (s * .11, .09, .02), .074, .060), ell(P, (s * .118, .052, -.055), (.055, .052, .135)), .03); d = np.maximum(d, -P[..., 1]); buty = d if buty is None else np.minimum(buty, d)
    k = ell(P, (0, 1.22, 0), (.215, .29, .145)); k = smin(k, ell(P, (0, .98, -.005), (.20, .17, .15)), .06); k = smin(k, cap(P, (-.16, 1.40, 0), (.16, 1.40, 0), .075, .075), .05)
    for s in (-1, 1): k = smin(k, cap(P, (s * .215, 1.38, 0), (s * .315, 1.12, .035), .073, .062), .03); k = smin(k, cap(P, (s * .315, 1.12, .035), (s * .205, .95, -.12), .062, .055), .025)
    k = smin(k, cap(P, (0, 1.44, 0), (0, 1.50, -.005), .083, .075), .03); k = np.maximum(k, -(P[..., 1] - .84)); k = k + .0035 * np.sin(P[..., 1] * 95) * (np.abs(P[..., 0]) < .3)
    g = ell(P, (0, 1.645, -.005), (.078, .108, .096)); g = smin(g, ell(P, (0, 1.585, -.035), (.058, .055, .062)), .03); g = smin(g, cap(P, (0, 1.50, .005), (0, 1.60, 0), .057, .056), .02); g = smin(g, cap(P, (0, 1.665, -.095), (0, 1.625, -.118), .011, .017), .012); g = smin(g, cap(P, (-.030, 1.603, -.097), (.030, 1.603, -.097), .012, .012), .012)
    for s in (-1, 1): g = smin(g, ell(P, (s * .083, 1.64, .005), (.012, .03, .02)), .006); g = smin(g, cap(P, (s * .018, 1.69, -.092), (s * .048, 1.69, -.083), .010, .009), .01); g = np.maximum(g, -(np.linalg.norm(P - A((s * .031, 1.668, -.098)), axis=-1) - .012))
    c = np.maximum(ell(P, (0, 1.70, .004), (.098, .082, .112)), -(P[..., 1] - 1.690)); q = P.copy(); q[..., 1] = P[..., 1] - .28 * (P[..., 2] + .09); c = smin(c, np.maximum(ell(q, (0, 1.706, -.105), (.072, .012, .075)), P[..., 2] + .07), .008)
    return [nogi, buty, k, g, c]
KOL = [[.045, .05, .065], [.022, .026, .020], [.075, .085, .052], [.29, .15, .095], [.06, .055, .05]]
f = lambda P: np.min(np.stack(czesci(P)), 0)
H = .0085; lo, hi = A([-.42, -.02, -.24]), A([.42, 1.83, .2]); g = [np.arange(l, h, H) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = np.stack([f(x) for x in X]); v, t, _, _ = marching_cubes(D, 0, spacing=(H,) * 3); v += lo
me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('x', 'DECIMATE'); m.ratio = 9000 / len(t); bpy.ops.object.modifier_apply(modifier='x'); me = o.data; me.calc_loop_triangles(); v = A([q.co[:] for q in me.vertices]); t = A([q.vertices[:] for q in me.loop_triangles])
e = 1e-3; N = np.stack([f(v + np.eye(3)[i] * e) - f(v - np.eye(3)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
if np.einsum('ij,ij->i', np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), N[t].mean(1)).mean() < 0: t = t[:, ::-1]
c = A(KOL)[np.argmin(np.stack(czesci(v)), 0)]; ao = np.ones(len(v))
for s, w in ((.01, .25), (.03, .3), (.07, .25)): ao -= w * np.clip(1 - f(v + N * s) / s, 0, 1)
br = (np.argmin(np.stack(czesci(v)), 0) == 3) & (v[:, 1] < 1.61) & (v[:, 2] < 0); c[br] *= [.72, .78, .85]; was = np.exp(-(((v[:, 1] - 1.612) / .007) ** 2 + (v[:, 0] / .036) ** 2)) * (v[:, 2] < -.08); c = c * (1 - .7 * was[:, None]); c *= (1 + .22 * szum(v, 28) + .12 * szum(v, 140))[:, None]; c *= (.35 + .65 * np.clip(ao, 0, 1))[:, None]; c = np.clip(c, 0, 1) ** (1 / 2.2)
s = float(np.abs(v).max()); q = lambda a, k, ty: base64.b64encode((a * k).round().astype(ty).tobytes()).decode(); d = json.load(open('../dane/tigre.json')); d['chlop'] = dict(n=len(v), s=s, p=q(v / s, 32767, '<i2'), k=q(np.clip(N, -1, 1), 32767, '<i2'), c=q(c, 255, 'u1'), i=base64.b64encode(t.astype('<u2').tobytes()).decode()); json.dump(d, open('../dane/tigre.json', 'w')); print('chlop', len(v), len(t))
