# Ramię i dłoń z modelu MakeHuman (zasoby CC0 1.0): siatka bazowa, szkielet, wagi i kształty mięśni. Chwyt palców liczony na walcu o danym promieniu.
# użycie: python ramie.py <makehuman/makehuman/data> <faktura skóry CC0 .png> ; wynik ../dane/ramie.json
import sys, json, re, base64, os, numpy as np; from scipy.optimize import minimize; from scipy.spatial import cKDTree; from PIL import Image
D, SK = sys.argv[1] + '/', sys.argv[2]; A = np.array; nrm = lambda v: v / np.linalg.norm(v)
V, VT, F, FT, g = [], [], [], [], ''
for l in open(D + '3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': V.append([float(x) for x in p[1:4]])
    elif p[0] == 'vt': VT.append([float(x) for x in p[1:3]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f' and g == 'body': F.append([int(q.split('/')[0]) - 1 for q in p[1:]]); FT.append([int(q.split('/')[1]) - 1 for q in p[1:]])
V, VT, F, FT = map(A, (V, VT, F, FT))
def cel(n):
    d = np.zeros_like(V)
    for l in open(D + 'targets/' + n + '.target'):
        q = l.split()
        if len(q) == 4 and q[0][0] != '#': d[int(q[0])] = [float(x) for x in q[1:]]
    return d
av, mx = cel('macrodetails/universal-male-young-averagemuscle-averageweight'), cel('macrodetails/universal-male-young-maxmuscle-averageweight'); lo, up = cel('armslegs/r-lowerarm-muscle-incr'), cel('armslegs/r-upperarm-muscle-incr')
S0 = V + cel('macrodetails/caucasian-male-young') + av * .55 + mx * .45 + lo * .45 + up * .15; dM = (mx - av) * .45 + lo * .75 + up * .85
bd = np.unique(F); SC = 1.80 / np.ptp(S0[bd][:, 1]); S0 = S0 * SC; dM = dM * SC
sk = json.load(open(D + 'rigs/default.mhskel')); JO = {k: S0[v].mean(0) for k, v in sk['joints'].items()}; wg = json.load(open(D + 'rigs/default_weights.mhw'))['weights']
BN = [b for b in wg if b.endswith('.R') and re.search('upperarm|lowerarm|wrist|finger|metac', b)]; W = np.zeros((len(V), len(BN)))
for i, b in enumerate(BN):
    for k, x in wg[b]: W[k, i] = x
f = (W.sum(1)[F] > .5).all(1); F, FT = F[f], FT[f]; us, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 4)
im = np.asarray(Image.open(SK).convert('RGB')).astype(float) / 255; col = np.zeros((len(us), 3)); cn = np.zeros(len(us))
def pr(uv): x = np.clip(uv[:, 0] * im.shape[1] - .5, 0, im.shape[1] - 2); y = np.clip((1 - uv[:, 1]) * im.shape[0] - .5, 0, im.shape[0] - 2); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return im[j, i] * (1 - a) * (1 - b) + im[j, i + 1] * a * (1 - b) + im[j + 1, i] * (1 - a) * b + im[j + 1, i + 1] * a * b
np.add.at(col, F.ravel(), pr(VT[FT.ravel()])); np.add.at(cn, F.ravel(), 1); col /= cn[:, None]
P0, DM, W = S0[us], dM[us], W[us]; W /= W.sum(1, keepdims=True)
# układ ręki: x dłoniowa strona, y kciuk, z ku palcom; początek w nadgarstku
H = lambda b: JO[b + '____head']; T = lambda b: JO[b + '____tail']; wr, el, sh = H('wrist.R'), H('lowerarm01.R'), H('upperarm01.R'); mc = [H(f'finger{i}-1.R') for i in (2, 3, 4, 5)]
z = nrm(A(mc).mean(0) - wr); y = mc[0] - mc[3]; y = nrm(y - z * (y @ z)); x = np.cross(y, z); Rr = A([x, y, z]); loc = lambda p: (p - wr) @ Rr.T
P0, DM = loc(P0), DM @ Rr.T; J = {b: (loc(H(b)), loc(T(b))) for b in BN}; el, sh = loc(el), loc(sh); par = {b: sk['bones'][b]['parent'] for b in BN}; print('łokieć', el.round(3), 'bark', sh.round(3), 'dł. dłoni', np.ptp(P0[W[:, [BN.index(b) for b in BN if 'finger3' in b]].sum(1) > .5][:, 2]).round(3), P0[:, 2].max().round(3), 'szer', np.ptp(P0[(P0[:, 2] > .07) & (P0[:, 2] < .085)][:, 1]).round(3))
mies = W[:, [BN.index(b) for b in BN if 'arm' in b]].sum(1) ** 2; DM = DM * mies[:, None]
# podział Catmulla-Clarka
def dziel(F, n):
    e = {}; fe = []
    for q in F: fe.append([e.setdefault((min(q[k], q[(k + 1) % 4]), max(q[k], q[(k + 1) % 4])), len(e)) for k in range(4)])
    E = A(list(e)); fe = A(fe); m = len(F); ne = len(E); cnt = np.bincount(fe.ravel(), minlength=ne); import scipy.sparse as sp
    Fp = sp.csr_matrix((np.full(m * 4, .25), (np.repeat(np.arange(m), 4), F.ravel())), (m, n)); Em = sp.csr_matrix((np.full(ne * 2, .5), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, n)); EF = sp.csr_matrix((np.ones(m * 4), (fe.ravel(), np.repeat(np.arange(m), 4))), (ne, m)); inn = cnt > 1
    Ep = sp.diags(np.where(inn, .5, 1.)) @ Em + sp.diags(np.where(inn, .25, 0)) @ EF @ Fp; VF = sp.csr_matrix((np.ones(m * 4), (F.ravel(), np.repeat(np.arange(m), 4))), (n, m)); k = np.maximum(A(VF.sum(1)).ravel(), 1); VE = sp.csr_matrix((np.ones(ne * 2), (E.ravel(), np.repeat(np.arange(ne), 2))), (n, ne)); kr = np.zeros(n, bool); kr[E[~inn].ravel()] = True; ke = np.maximum(A(VE.sum(1)).ravel(), 1)
    Vi = sp.diags(1 / k / k) @ VF @ Fp + sp.diags(2 / k / ke) @ VE @ Em + sp.diags((k - 3) / k); VB = sp.csr_matrix((np.ones((~inn).sum() * 2), (E[~inn].ravel(), np.repeat(np.where(~inn)[0], 2))), (n, ne)); Vb = sp.diags(.5 / np.maximum(A(VB.sum(1)).ravel(), 1)) @ VB @ Em + sp.identity(n) * .5
    M = sp.vstack([sp.diags((~kr) * 1.) @ Vi + sp.diags(kr * 1.) @ Vb, Ep, Fp]).tocsr(); return M, A([[q[k], n + fe[i][k], n + ne + i, n + fe[i][k - 1]] for i, q in enumerate(F) for k in range(4)])
def rod(a, t): a = nrm(a); K = A([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
pal = {i: [f'finger{i}-{k}.R' for k in (1, 2, 3)] for i in range(1, 6)}
def os_z(i): a, b, c, d = J[pal[i][0]][0], J[pal[i][1]][0], J[pal[i][2]][0], J[pal[i][2]][1]; t = nrm(d - a); o = A([0, -1, 0.]) * -1; o = nrm(o - t * (o @ t)); return o if np.cross(o, t) @ A([1, 0, 0]) > 0 else -o
def poza(rot):  # rot: kość -> macierz obrotu wokół głowy kości, w spoczynkowych osiach
    G = {}
    def gl(b):
        if b in G: return G[b]
        R0, t0 = (np.eye(3), np.zeros(3)) if par[b] not in BN or 'arm' in b or b == 'wrist.R' else gl(par[b]); R = rot.get(b, np.eye(3)); h = J[b][0]; G[b] = (R0 @ R, t0 + R0 @ (h - R @ h)); return G[b]
    for b in BN: gl(b)
    return G
def skin(G, P, W): return sum(W[:, i:i + 1] * (P @ G[b][0].T + G[b][1]) for i, b in enumerate(BN))
DOM = W.argmax(1); vb = lambda b: np.where((DOM == BN.index(b)) & (W[:, BN.index(b)] > .55))[0]
def chwyt(R, otw=0):
    ax = nrm(A([0, 1, -.16])); mcm = A([J[pal[i][0]][0] for i in (2, 3, 4, 5)]).mean(0); dl = np.where((W[:, [BN.index(b) for b in BN if 'arm' not in b and 'finger1' not in b and not re.search('-[23]', b)]].sum(1) > .6))[0]; c = mcm + A([R + .030, 0, -.004]); od = lambda P: np.linalg.norm((P - c) - ((P - c) @ ax)[:, None] * ax, axis=1)
    while od(P0[dl]).min() > R - .0015: c[0] -= .0004
    rot = {}
    for i in (2, 3, 4, 5):
        t = J[pal[i][1]][0] - J[pal[i][0]][0]; ab = np.arctan2(t[1], t[2]); rot[pal[i][0]] = rod([1, 0, 0], ab * .8); o = os_z(i)
        for k, b in enumerate(pal[i]):
            baz = rot.get(b, np.eye(3)); v = vb(b); mxk = [85, 105, 68][k]; a = 0
            if otw: rot[b] = rod(o, np.radians([14, 22, 14][k] + i * 2)) @ baz; continue
            for a in np.arange(0, mxk, 1.5):
                rot[b] = rod(o, np.radians(a)) @ baz; P = skin(poza(rot), P0[v], W[v]) if 1 else 0
                if od(P).min() < R - .0012 and a > 0: break
            rot[b] = rod(o, np.radians(max(0, a - 1.5))) @ baz
    if not otw:
        kv = np.where(W[:, [BN.index(b) for b in pal[1]]].sum(1) > .6)[0]; k3, k2 = vb(pal[1][2]), vb(pal[1][1]); pv = np.where(W[:, [BN.index(b) for i in (2, 3) for b in pal[i]]].sum(1) > .7)[0]; PP = skin(poza(rot), P0[pv], W[pv]); tr = cKDTree(PP); o1 = nrm(np.cross(J[pal[1][1]][0] - J[pal[1][0]][0], A([1, 0, 0]))); tip = J[pal[1][2]][1]; cen = (c + ax * .020)
        def kc(q):
            r = dict(rot); n = np.linalg.norm(q[:3]) + 1e-9; r[pal[1][0]] = rod(q[:3], n); r[pal[1][1]] = rod(OSK, q[3]); r[pal[1][2]] = rod(OSK, q[4]); return r
        ta, tb, tc_ = J[pal[1][0]][0], J[pal[1][1]][0], J[pal[1][2]][0]; OSK = nrm(np.cross(tb - ta, tip - tc_)) if np.linalg.norm(np.cross(nrm(tb - ta), nrm(tip - tc_))) > .05 else o1
        if np.cross(OSK, nrm(tip - ta)) @ nrm(A([.6, -.8, .2])) < 0: OSK = -OSK
        def kosz(q):
            G = poza(kc(q)); P = skin(G, P0[kv], W[kv]); d = od(P); m3 = np.isin(kv, k3); m2 = np.isin(kv, k2); tp = G[pal[1][2]][0] @ tip + G[pal[1][2]][1]; u = (tp - c); h = u @ ax; u = u - h * ax; kol, _ = tr.query(P); kat = nrm(u) @ A([.90, 0, .25])
            return 4e4 * (d[m3].min() - R + .001) ** 2 + 1.5e4 * max(0, d[m2].min() - R - .002) ** 2 + 8e4 * (np.maximum(0, R - .0015 - d) ** 2).sum() + 6e4 * (np.maximum(0, .0045 - kol) ** 2).sum() + 5e2 * (h - .030) ** 2 * 10 + .9 * (1 - kat) + .10 * (q[:3] @ q[:3]) + .06 * (q[3] - .35) ** 2 + .06 * (q[4] - .35) ** 2 + 8 * (max(0, -q[3] - .1) ** 2 + max(0, -q[4] - .1) ** 2 + max(0, q[3] - 1.0) ** 2 + max(0, q[4] - 1.2) ** 2)
        rg = np.random.default_rng(3); naj = None
        for s in range(26):
            r = minimize(kosz, np.r_[rg.normal(0, .5, 3), rg.uniform(0, .6, 2)], method='Nelder-Mead', options=dict(maxiter=420, xatol=1e-3, fatol=1e-5))
            if naj is None or r.fun < naj.fun: naj = r
        print('kciuk', naj.fun.round(3), naj.x.round(2)); rot = kc(naj.x)
    yy = ax; zz = nrm(A([0, 0, 1]) - yy * yy[2]); xx = np.cross(yy, zz); return poza(rot), A([xx, yy, zz]), c
M1, F1 = dziel(F, len(P0)); W1 = M1 @ W; grp = [['upperarm01.R', 'upperarm02.R'], ['lowerarm01.R'], ['lowerarm02.R']]; Wk = np.stack([W[:, [BN.index(b) for b in q]].sum(1) for q in grp], 1); Wk = np.c_[Wk, 1 - Wk.sum(1)]; Wk1 = M1 @ Wk
q16 = lambda a, s: base64.b64encode((np.clip(a / s, -1, 1) * 32767).round().astype('<i2').tobytes()).decode(); q8 = lambda a: base64.b64encode((np.clip(a, 0, 1) * 255).round().astype('u1').tobytes()).decode(); ix = lambda F: base64.b64encode(np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]).astype('<u2').tobytes()).decode()
S = .62; res = dict(zrodlo='MakeHuman, zasoby CC0 1.0', s=S, n=M1.shape[0], n0=len(P0), i=ix(F1), i0=ix(F), w=q8(Wk1), m=q16(M1 @ DM, .05), c=q8((M1 @ col)), el=el.tolist(), sh=sh.tolist(), pozy={}); PZ = {}
for k, a in {'gruby': (.0215, 0), 'cienki': (.0125, 0), 'otwarta': (.02, 1)}.items():
    G, Rg, c = chwyt(*a); P = M1 @ skin(G, P0, W); res['pozy'][k] = dict(p=q16(P, S), R=Rg.round(5).tolist(), c=c.round(5).tolist()); PZ[k] = (P, Rg, c, a[0])
# rękaw: promień mierzony promieniami z osi kości
P = PZ['gruby'][0]; Pm = P + M1 @ DM; tri = np.concatenate([F1[:, [0, 1, 2]], F1[:, [0, 2, 3]]])
def promien(Q, o, d):
    a, b, c_ = Q[tri[:, 0]], Q[tri[:, 1]], Q[tri[:, 2]]; e1, e2 = b - a, c_ - a; h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(abs(det) < 1e-14, 1e-14, det); s = o - a; u = (s * h).sum(1) / det; q = np.cross(s, e1); v = (q @ d) / det; t = (e2 * q).sum(1) / det; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < .13); return t[ok].max() if ok.any() else np.nan
def rekaw(od, do, n, zima):  # odległość wzdłuż ręki: 0 łokieć, minus do dłoni, plus do barku
    La, Lb = np.linalg.norm(el), np.linalg.norm(sh - el); K = 40; da, db = nrm(el), nrm(sh - el); tr = cKDTree(P); wy = [[], [], [], []]; ref = nrm(np.cross(da, [0, 1, 0]))
    for j, s in enumerate(np.r_[od + (do - od) * np.linspace(0, 1, n)]):
        k = np.clip(.5 + s / .08, 0, 1); k = k * k * (3 - 2 * k); d = nrm(da * (1 - k) + db * k); o = el + (db * s if s > 0 else da * s); a = nrm(ref - d * (ref @ d)); b = np.cross(d, a); r0, r1 = [], []
        th = np.arange(K + 1) / K * 2 * np.pi; dr = np.cos(th)[:, None] * a + np.sin(th)[:, None] * b; st = min(s, Lb * .62); oo = el + (db * st if st > 0 else da * st)
        for q in dr[:-1]: r0.append(promien(P, oo, q)); r1.append(promien(Pm, oo, q))
        r0, r1 = A(r0), A(r1); r0 = np.where(np.isnan(r0), np.nanmean(r0), r0); r1 = np.where(np.isnan(r1), np.nanmean(r1), r1); r0, r1 = np.r_[r0, r0[0]], np.r_[r1, r1[0]]; u = s - od; fa = np.clip((u - .055) / .04, 0, 1)
        of = .0055 + .006 * np.clip(s / Lb, 0, 1) + fa * (.0022 * np.sin(s * 88 + 2.1 * np.sin(th) + np.sin(2 * th + s * 21)) + .0050 * np.maximum(0, np.sin(s * 37 + 3 * np.cos(th + 1))) ** 3)
        if zima: of += .006 * np.exp(-((s + .09) / .08) ** 2) + np.exp(-(s / .05) ** 2) * .003 * np.sin(s * 190 + np.sin(th)); of = np.where(u < .05, .0035 + .0012 * (u > .008), of)
        elif u < .060: q = u / .056; of = .0006 + 0 * th if j == 0 else .0088 + .0024 * abs(np.sin(q * 9.4 + .5 * np.sin(2 * th))) + .0016 * np.sin(3 * th) - .004 * np.clip((q - .88) / .12, 0, 1)
        if s > Lb * .62: of = of + (s - Lb * .62) * .02
        p = o + dr * (r0 + of)[:, None]; wy[0].append(p); wy[1].append(dr * (r1 - r0)[:, None]); dd, ii = tr.query(oo + dr * r0[:, None], k=6); w = (Wk1[ii] / (dd[..., None] + 2e-3)).sum(1); w /= w.sum(1, keepdims=True); b_ = np.clip((s / Lb - .80) / .20, 0, 1); w = np.c_[w[:, 0], w[:, 1], w[:, 2] + w[:, 3]] * (1 - b_); w = np.c_[w, np.full(K + 1, b_)]; wy[2].append(w); wy[3].append(np.c_[th / np.pi, np.full(K + 1, s * 5.6)])
    p, m, w, uv = [np.concatenate(q) for q in wy]; i = A([[j * (K + 1) + k, (j + 1) * (K + 1) + k, (j + 1) * (K + 1) + k + 1, j * (K + 1) + k + 1] for j in range(n - 1) for k in range(K)]); return dict(n=len(p), K=K, p=q16(p, S), m=q16(m, .05), w=q8(w), uv=q16(uv, 8), i=ix(i)), p, i
Lb = np.linalg.norm(sh - el); La = np.linalg.norm(el); res['lato'], RP, RI = rekaw(.045, Lb * 1.0, 46, 0); res['zima'], _, _ = rekaw(-La + .012, Lb * 1.0, 66, 1)
json.dump(res, open('../dane/ramie.json', 'w')); print(os.path.getsize('../dane/ramie.json') // 1024, 'KB', M1.shape[0], len(F1) * 2, 'dł. przedr.', La.round(3), 'ramię', Lb.round(3)); C1 = M1 @ col
def rys(P, F, K, a, e, c, sk, S_=640):
    T_ = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); a, e = np.radians(a), np.radians(e); M = A([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]) @ A([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); N = np.zeros_like(P); fn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); [np.add.at(N, T_[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; p = (P - c) @ M.T; n = N @ M.T; L = nrm(A([.5, .7, .5])); s_ = (K ** 2.2 * (.28 + .85 * np.clip(n @ L, 0, 1))[:, None]) ** (1 / 2.2); im_ = np.full((S_, S_, 3), .75); zb = np.full((S_, S_), -9.); xy = p[:, :2] * S_ * sk * [1, -1] + S_ / 2
    for t in T_:
        q = xy[t]; lo_ = np.maximum(np.floor(q.min(0)).astype(int), 0); hi = np.minimum(np.ceil(q.max(0)).astype(int) + 1, S_)
        if (hi <= lo_).any(): continue
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(lo_[0], hi[0]), np.arange(lo_[1], hi[1])); w1 = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; w2 = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; w0 = 1 - w1 - w2; ok = (w0 >= -.01) & (w1 >= -.01) & (w2 >= -.01); z_ = w0 * p[t[0], 2] + w1 * p[t[1], 2] + w2 * p[t[2], 2]; ok &= z_ > zb[Y, X]; zb[Y[ok], X[ok]] = z_[ok]; im_[Y[ok], X[ok]] = w0[ok][:, None] * s_[t[0]] + w1[ok][:, None] * s_[t[1]] + w2[ok][:, None] * s_[t[2]]
    return im_
def walec(Rg, c, R): th = np.arange(24) / 24 * 6.2832; q = np.concatenate([c + Rg[1] * h + R * (np.cos(th)[:, None] * Rg[0] + np.sin(th)[:, None] * Rg[2]) for h in (-.11, .11)]); return q, A([[k, (k + 1) % 24, (k + 1) % 24 + 24, k + 24] for k in range(24)])
def zl(*q): o = 0; P_, F_, K_ = [], [], []; [(P_.append(p), K_.append(k if k.ndim == 2 else np.tile(k, (len(p), 1)))) for p, f, k in q]; [(F_.append(f + sum(len(x[0]) for x in q[:i]))) for i, (p, f, k) in enumerate(q)]; return np.concatenate(P_), np.concatenate(F_), np.concatenate(K_)
ob = []
for k in ('gruby', 'cienki'):
    P, Rg, c, R = PZ[k]; w, wf = walec(Rg, c, R); q = zl((P, F1, C1), (w, wf, A([.75, .6, .35]))); ob += [rys(*q, a, e, c, 4.2) for a, e in ((-60, 15), (120, 10), (20, 20))]
q = zl((PZ['gruby'][0], F1, C1), (RP, RI, A([.45, .15, .12]))); ob += [rys(*q, 90, 10, el * .9, 1.35), rys(*zl((PZ['gruby'][0] + M1 @ DM, F1, C1)), 90, 10, el * .9, 1.35), rys(*zl((PZ['otwarta'][0], F1, C1)), -90, 10, [0, 0, .05], 3)]
Image.fromarray((np.vstack([np.hstack(ob[i:i + 3]) for i in (0, 3, 6)]) * 255).clip(0, 255).astype('u1')).save('/tmp/ra.png')
