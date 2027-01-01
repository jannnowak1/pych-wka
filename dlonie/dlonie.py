# Dłonie z pola odległości (bez modeli z sieci): lewa dłoń na drągu wzdłuż osi y, kciuk w górę. Wynik: dane/dlonie.json
import numpy as np, json, base64, sys
from skimage.measure import marching_cubes
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(P, a, b, ra, rb):  # kapsuła o zmiennym promieniu
    a = np.array(a, 'f8'); b = np.array(b, 'f8'); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def ell(P, c, r, ax=None):
    q = P - np.array(c); 
    if ax is not None: q = q @ np.array(ax).T
    r = np.array(r); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
pol = lambda d, r, y: np.array([np.cos(np.radians(d)) * r, y, np.sin(np.radians(d)) * r])
def dlon(R, poza):
    Y = [.031, .0095, -.0115, -.031]; W = [.0098, .0102, .0097, .0085]; WR = np.array([.058, -.012, -.078]); F = []; J = []
    for f in range(4):
        w = W[f]; y = Y[f]; c = R + w
        if poza == 'chwyt':
            s = [0, 2, 0, -5][f]; A = [(-16 + s * .4, c + .0125), (56 + s, c + .0035), (108 + s, c + .0015), (147 + s * 1.5, c - .001)] if R > .018 else [(-20, c + .0165), (52 + s, c + .0095), (122 + s, c + .003), (186 + s * 1.5, c)]
            q = [pol(a, r, y + [(.0045, 0, -.0015, -.002), (.0015, 0, 0, 0), (-.0005, 0, .0005, .0008), (-.003, 0, .0018, .003)][f][i]) for i, (a, r) in enumerate(A)]
        else:  # otwarta, podtrzymuje rybę: palce lekko ugięte
            sp = [.004, .001, -.002, -.007][f]; L = [.94, 1, .95, .78][f]; q = [np.array([.030 - .002 * abs(f - 1), y, -.008])]; d = -0.10
            for l, b in ((.045, .34), (.028, .42), (.022, .34)): d += b * (1 + .12 * f); q.append(q[-1] + np.array([-np.sin(d) * l * L, sp * l / .045, np.cos(d) * l * L]))
        J.append(q); F.append(w)
    if poza == 'chwyt': T = [np.array([.040, .022, -.061]), pol(-62, R + .0235, .043), pol(-112, R + .0135, .0485), pol(-152 if R > .018 else -168, R + .0105, .043)]
    else: T = [np.array([.040, .022, -.058]), np.array([.024, .046, -.036]), np.array([.014, .062, -.010]), np.array([.008, .066, .012])]
    def pole(P):
        d = None
        for f, q in enumerate(J):
            w = F[f]; a = cap(P, q[0], q[1], w * 1.14, w * 1.0); a = smin(a, cap(P, q[1], q[2], w * 1.03, w * .93), .0022); a = smin(a, cap(P, q[2], q[3], w * .95, w * .84), .002)
            for p, r in ((q[1], 1.075), (q[2], 1.0)): a = smin(a, np.linalg.norm(P - p, axis=-1) - w * r, .002)
            # śródręcze i kłykieć
            m = WR + np.array([.0005, (1.5 - f) * .0115, .012]); mc = cap(P, m, q[0], .0115, w * 1.26); kn = np.linalg.norm(P - q[0] - np.array([.0022, 0, .0005]), axis=-1) - w * 1.12; mc = smin(mc, kn, .004)
            a = smin(a, mc, .005); d = a if d is None else smin(d, a, .0032)
        # wypełnienie dłoni, kłąb kciuka i kłębik
        mid = (WR + J[1][0]) / 2; d = smin(d, ell(P, mid + np.array([-.0055, 0, .006]), (.0135, .0335, .036)), .009)
        d = smin(d, ell(P, np.array([.037, -.026, -.047]), (.0145, .013, .029)), .009)
        t = cap(P, T[0], T[1], .0158, .0126); t = smin(t, cap(P, T[1], T[2], .0120, .0108), .0035); t = smin(t, cap(P, T[2], T[3], .0112, .0096), .0025); t = smin(t, np.linalg.norm(P - T[1], axis=-1) - .0118, .003)
        t = smin(t, ell(P, np.array([.036, .020, -.050]), (.0145, .0165, .025)), .008); d = smin(d, t, .0065)
        # błona między kciukiem i palcem wskazującym
        d = smin(d, cap(P, T[1] * .55 + J[0][0] * .45, (WR + J[0][0]) / 2 + np.array([-.002, .010, 0]), .0065, .010), .010)
        # nadgarstek i przedramię (owalne)
        fa = WR + np.array([.0165, -.004, -.060]); ab = fa - WR; t_ = np.clip(((P - WR) @ ab) / (ab @ ab), -.15, 1); q = P - WR - t_[..., None] * ab; u = ab / np.linalg.norm(ab); n = np.cross(u, [0, 1, 0]); n /= np.linalg.norm(n); b = np.cross(n, u); rr = .0215 + .0055 * np.clip(t_, 0, 1)
        d = smin(d, np.sqrt((q @ n / .80) ** 2 + (q @ b / 1.16) ** 2 + (q @ u) ** 2) - rr, .012); d = smin(d, np.linalg.norm(P - WR - np.array([.011, -.021, -.008]), axis=-1) - .0075, .008)
        # wgłębienie na drąg, żeby dłoń na nim leżała
        if poza == 'chwyt': d = np.maximum(d, (R - .0008) - np.linalg.norm(P[..., [0, 2]], axis=-1))
        return d
    return pole, J, T, F, WR
def siatka(R, poza, cel):
    pole, J, T, F, WR = dlon(R, poza); H = .0013; lo = np.array([-.062, -.062, -.155]); hi = np.array([.095, .085, .085 if poza != 'chwyt' else .062]); g = [np.arange(l, h, H) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = np.empty(X.shape[:3])
    for i in range(len(g[0])): D[i] = pole(X[i])
    v, f, _, _ = marching_cubes(D, 0, spacing=(H,) * 3); v += lo
    import bpy
    me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('x', 'DECIMATE'); m.ratio = cel / len(f); bpy.ops.object.modifier_apply(modifier='x'); me = o.data; me.calc_loop_triangles()
    v = np.array([q.co[:] for q in me.vertices]); f = np.array([t.vertices[:] for t in me.loop_triangles]); bpy.data.objects.remove(o)
    e = 6e-4; N = np.stack([pole(v + np.eye(3)[i] * e) - pole(v - np.eye(3)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if np.einsum('ij,ij->i', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), N[f].mean(1)).mean() < 0: f = f[:, ::-1]
    # zacienienie: ile wolnego miejsca wzdłuż normalnej (drąg też zasłania)
    ao = np.ones(len(v))
    for s, w in ((.003, .30), (.007, .28), (.014, .24), (.026, .18)):
        q = v + N * s; d = pole(q); d = np.minimum(d, np.linalg.norm(q[:, [0, 2]], axis=1) - R) if poza == 'chwyt' else d; ao -= w * np.clip(1 - d / s, 0, 1)
    ao = np.clip(ao, .12, 1)
    skin = np.array([.56, .315, .205]); col = np.tile(skin, (len(v), 1)); r_ = np.random.default_rng(4); ph = r_.random((5, 3)) * 6.28; fr = r_.normal(0, 1, (5, 3)) * 130; pl = sum(np.sin(v @ fr[i] + ph[i, 0]) for i in range(5)) / 5; col *= (1 + .10 * pl)[:, None]
    red = np.zeros(len(v)); cr = np.zeros(len(v)); na = np.zeros(len(v)); fingers = J + [T]; zew = []
    for fi, q in enumerate(fingers):
        w = (F + [.0095])[fi]; tip = q[3]; ax = (q[3] - q[2]) / np.linalg.norm(q[3] - q[2])
        out = np.array([q[2][0], 0, q[2][2]]) if poza == 'chwyt' else np.array([1, 0, .25]); out = out - ax * (out @ ax); out /= np.linalg.norm(out); side = np.cross(ax, out)
        for p, k in ((q[0], 1), (q[1], .9), (q[2], .55)): red += k * np.exp(-((v - p) ** 2).sum(1) / (w * 1.25) ** 2)
        red += .8 * np.exp(-((v - tip) ** 2).sum(1) / (w * 1.3) ** 2)
        for p, n in ((q[1], 3), (q[2], 2)):  # fałdki na grzbiecie stawu
            a = (v - p) @ ax; o_ = np.einsum('ij,j->i', N, out); nr = np.exp(-((v - p) ** 2).sum(1) / (w * 1.3) ** 2); cr += nr * np.clip(o_, 0, 1) * (.5 + .5 * np.cos(a / .0021 * 6.28)) * .8
        c = tip + ax * w * .12 + out * w * .72; a = (v - c) @ ax; b = (v - c) @ side; o_ = N @ out; n_ = np.clip(1.25 - np.maximum(np.abs(a) / (w * .80), np.abs(b) / (w * .74)) ** 4, 0, 1) * (o_ > .25) * (((v - c) @ out) > -w * .5); na = np.maximum(na, n_)
    col = col * (1 - .16 * np.clip(red, 0, 1)[:, None] * np.array([-.25, 1, 1])); col *= (1 - .42 * np.clip(cr, 0, 1))[:, None]; col = col * (1 - na[:, None]) + na[:, None] * np.array([.70, .46, .37]); edge = np.clip(1 - np.abs(na - .5) * 2, 0, 1); col *= (1 - .45 * edge)[:, None]
    # żyły i ścięgna na grzbiecie dłoni
    for f_ in range(4):
        a = WR + np.array([.012, (1.5 - f_) * .010, .01]); b = J[f_][0] + np.array([.009, 0, 0]); ab = b - a; t = np.clip(((v - a) @ ab) / (ab @ ab), 0, .9); d = np.linalg.norm((v - a - t[:, None] * ab)[:, [1, 2]], axis=1); col *= (1 + .10 * np.exp(-(d / .0026) ** 2) * np.clip(N[:, 0], 0, 1))[:, None]
    palm = np.clip(-N[:, 0] * 1.2, 0, 1) * (v[:, 2] > -.08); col = col * (1 + palm[:, None] * np.array([.16, .22, .24])); col *= (.25 + .75 * ao)[:, None] ** np.array([.8, 1.05, 1.15]); col = np.clip(col, 0, 1)
    s = float(np.abs(v).max()); q = lambda a, k, t: base64.b64encode((a * k).round().astype(t).tobytes()).decode(); print(poza, R, len(v), len(f))
    return dict(n=len(v), s=s, p=q(v / s, 32767, '<i2'), k=q(np.clip(N, -1, 1), 32767, '<i2'), c=q(col, 255, 'u1'), i=base64.b64encode(f.astype('<u2').tobytes()).decode()), v, N, col, f
if __name__ == '__main__':
    res = {}; M = {}
    for k, a in {'gruby': (.0215, 'chwyt'), 'cienki': (.0125, 'chwyt'), 'otwarta': (.02, 'otwarta')}.items(): r = siatka(*a, 6800); res[k] = r[0]; M[k] = r[1:]
    json.dump(res, open('../dane/dlonie.json', 'w')); import os; print(os.path.getsize('../dane/dlonie.json') // 1024, 'KB')
    # podgląd
    from PIL import Image
    def rys(v, N, c, f, a, e, S=420):
        a, e = np.radians(a), np.radians(e); Rm = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); Re = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]); M_ = Re @ Rm; p = (v - v.mean(0) * .6) @ M_.T; n = N @ M_.T; L = np.array([.45, .7, .55]); L /= np.linalg.norm(L); sh = (.30 + .85 * np.clip(n @ L, 0, 1))[:, None] * c; sh = np.clip(sh, 0, 1) ** (1 / 2.2); im = np.full((S, S, 3), .86); zb = np.full((S, S), -9.); xy = p[:, :2] * S * 4.2 * [1, -1] + S / 2
        for t in f:
            A = xy[t]; lo = np.maximum(np.floor(A.min(0)).astype(int), 0); hi = np.minimum(np.ceil(A.max(0)).astype(int) + 1, S)
            if (hi <= lo).any(): continue
            d = (A[1, 0] - A[0, 0]) * (A[2, 1] - A[0, 1]) - (A[2, 0] - A[0, 0]) * (A[1, 1] - A[0, 1])
            if d >= -1e-9: continue
            X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); w1 = ((X - A[0, 0]) * (A[2, 1] - A[0, 1]) - (A[2, 0] - A[0, 0]) * (Y - A[0, 1])) / d; w2 = ((A[1, 0] - A[0, 0]) * (Y - A[0, 1]) - (X - A[0, 0]) * (A[1, 1] - A[0, 1])) / d; w0 = 1 - w1 - w2; ok = (w0 >= -.01) & (w1 >= -.01) & (w2 >= -.01); z = w0 * p[t[0], 2] + w1 * p[t[1], 2] + w2 * p[t[2], 2]; ok &= z > zb[Y, X]; Yk, Xk = Y[ok], X[ok]; zb[Yk, Xk] = z[ok]; im[Yk, Xk] = w0[ok][:, None] * sh[t[0]] + w1[ok][:, None] * sh[t[1]] + w2[ok][:, None] * sh[t[2]]
        return im
    Image.fromarray((np.vstack([np.hstack([rys(*M[k], a, 18) for a in (20, 110, 200, 290)]) for k in M]) * 255).astype('u1')).save('/tmp/dl.png')
