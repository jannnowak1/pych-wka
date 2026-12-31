# Lżejsza kopia łodzi do scenerii: czyta ../dane/lodz.json, upraszcza siatkę i dopisuje część boatL
import bpy, json, base64, os, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dane', 'lodz.json'); D = json.load(open(P)); d = D['boat']; dec = lambda t, k: np.frombuffer(base64.b64decode(t), k)
V = dec(d['p'], 'i2').reshape(-1, 3) / 32767 * d['s']; U = dec(d['u'], 'u2').reshape(-1, 2) / 65535; I = dec(d['i'], 'u4').reshape(-1, 3); K = np.round(V, 4); W, inv = np.unique(K, axis=0, return_inverse=True); F = inv.reshape(-1)[I]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, I = F[ok], I[ok]
me = bpy.data.meshes.new('l'); me.from_pydata(W.tolist(), [], F.tolist()); uv = me.uv_layers.new(name='u'); uv.data.foreach_set('uv', U[I.reshape(-1)].astype('f').ravel()); o = bpy.data.objects.new('l', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
# drobiazgi (łańcuch, kolce) znikają, reszta się upraszcza
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
for q in list(bpy.context.selected_objects):
    if max(q.dimensions) < .16: bpy.data.objects.remove(q)
L = [q for q in bpy.data.objects if q.type == 'MESH']
for q in L:
    n = len(q.data.polygons); bpy.context.view_layer.objects.active = q
    if n > 24: m = q.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = .12; m.delimit = set(); bpy.ops.object.modifier_apply(modifier='d')
    n = sum(len(p.vertices) - 2 for p in q.data.polygons)
    if n > 160: m = q.modifiers.new('e', 'DECIMATE'); m.ratio = 160 / n; bpy.ops.object.modifier_apply(modifier='e')
for q in L: q.select_set(True)
bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.object
for p in o.data.polygons: p.use_smooth = False
me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); g = lambda c, a, k, t='f': (lambda b: (c.foreach_get(a, b), b)[1])(np.empty(len(c) * k, t)); li = g(me.loop_triangles, 'loops', 3, 'i4'); X = np.concatenate([g(me.vertices, 'co', 3).reshape(-1, 3)[g(me.loops, 'vertex_index', 1, 'i4')], g(me.corner_normals, 'vector', 3).reshape(-1, 3), g(me.uv_layers[0].data, 'uv', 2).reshape(-1, 2)], 1)
_, ix, inv = np.unique(np.round(X, 4), axis=0, return_index=True, return_inverse=True); Q = X[ix]; s = float(np.abs(Q[:, :3]).max()); b = lambda a, t: base64.b64encode(a.round().astype(t).tobytes()).decode()
D['boatL'] = dict(n=len(Q), s=s, p=b(Q[:, :3] / s * 32767, 'i2'), k=b(np.clip(Q[:, 3:6], -1, 1) * 32767, 'i2'), u=b(np.clip(Q[:, 6:8], 0, 1) * 65535, 'u2'), i=b(inv.reshape(-1)[li].astype('f8'), 'u4')); json.dump(D, open(P, 'w'), separators=(',', ':')); 
if 'podglad' in __import__('sys').argv:
    sc = bpy.context.scene; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; from mathutils import Vector; o.rotation_euler = (1.5708, 0, 0); c.location = (3.2, 4.5, 2.6); c.rotation_euler = (Vector((0, .3, .2)) - c.location).to_track_quat('-Z', 'Y').to_euler(); l = bpy.data.objects.new('l2', bpy.data.lights.new('l2', 'SUN')); l.data.energy = 4; l.rotation_euler = (.6, .4, .3); sc.collection.objects.link(l); sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.world = bpy.data.worlds.new('w'); sc.world.color = (.4, .4, .4); sc.render.filepath = '/tmp/lekka.png'; bpy.ops.render.render(write_still=True)
print('lekka lodz: trojkatow', n)
