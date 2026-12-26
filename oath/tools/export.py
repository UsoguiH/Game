# joined mesh -> atlas UVs -> baked albedo / normal / occlusion-roughness-metal -> compact skinned binary
import time, gzip; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
T0 = time.time(); SIZE = int(os.environ.get('SIZE', 2048)); OUT = os.environ.get('OUT', './'); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; kdV = cKDTree(V[bi]); WBi = np.zeros((len(bi), len(BN))); WBi[:, :WB.shape[1]] = WB[bi]
def wbody(p):
    d, i = kdV.query(p, k=8); w = 1 / (d + .006) ** 2; w /= w.sum(1, keepdims=True); return (WBi[i] * w[..., None]).sum(1)
def spec(w, p):
    if callable(w): return w(p)
    if isinstance(w, str) and w == 'body': return wbody(p)
    if isinstance(w, tuple) and w[0] == 'at': return wbody(w[1])
    M = np.zeros((len(p), len(BN)))
    if isinstance(w, str) and w.startswith('wrist'):          # forearm armour turns half-way with the hand
        sd = w[-2:]; a, b = J['foarm' + sd], J['hand' + sd]; t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); k = np.clip((t - .25) / .5, 0, 1); M[:, BN.index('foarm' + sd)] = 1 - k; M[:, BN.index('fotw' + sd)] = k; return M
    if isinstance(w, dict):
        for b, q in w.items(): M[:, BN.index(b)] = q
        return M
    M[:, BN.index(w)] = 1; return M
Wt = []; MI = []
for q in PARTS:
    o = q['o']; o.hide_render = False; o.vertex_groups.clear(); p = verts(o); w = spec(q['w'], p); assert len(w) == len(p), (o.name, len(w), len(p)); Wt.append(w); MI.append(np.full(len(p), q['mid']))
    if o.data.uv_layers:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='uv')
Wt = np.concatenate(Wt); MI = np.concatenate(MI); jo = join([q['o'] for q in PARTS], WHO); assert len(jo.data.vertices) == len(Wt); act(jo)
# closed parts whose faces ended up pointing inwards are turned round before anything is baked
import bmesh; bm = bmesh.new(); bm.from_mesh(jo.data); bm.verts.ensure_lookup_table(); seen = np.zeros(len(bm.verts), bool); nfl = 0
for v0 in bm.verts:
    if seen[v0.index]: continue
    st = [v0]; seen[v0.index] = True; fs = set(); rim = set(); lst = []
    while st:
        v_ = st.pop(); lst.append(v_.co); fs.update(v_.link_faces)
        for e_ in v_.link_edges:
            w_ = e_.other_vert(v_)
            if len(e_.link_faces) != 2: rim.add(e_)
            if not seen[w_.index]: seen[w_.index] = True; st.append(w_)
    if len(fs) > 3 and sum(e_.calc_length() for e_ in rim) ** 2 < .15 * sum(f.calc_area() for f in fs):      # closed, or open only at a small hidden end
        o_ = sum(lst, Vec()) / len(lst); vol = sum((f.calc_center_median() - o_).dot(f.normal) * f.calc_area() for f in fs) / 3
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=list(fs)); nfl += 1
    elif rim and len(fs) > 30 and sum(f.calc_area() for f in fs) < .015:      # open-backed caps (studs, discs): faces must look away from the open side
        n_ = sum((f.normal * f.calc_area() for f in fs), Vec()); rc = sum((e_.verts[0].co for e_ in rim), Vec()) / len(rim); o_ = sum(lst, Vec()) / len(lst)
        if n_.length > .25 * sum(f.calc_area() for f in fs) and n_.dot(o_ - rc) < 0: bmesh.ops.reverse_faces(bm, faces=list(fs)); nfl += 1
bm.to_mesh(jo.data); bm.free(); jo.data.update(); print('turned', nfl, 'inverted parts', flush=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0, area_weight=.4, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); me = jo.data
# shrink islands nobody sees (plate backs)
nl = len(me.loops); uv = np.zeros(nl * 2); me.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2); lv = np.zeros(nl, int); me.loops.foreach_get('vertex_index', lv); nf = len(me.polygons); ls = np.zeros(nf, int); lt = np.zeros(nf, int); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); pol = np.repeat(np.arange(nf), lt)
sm = np.zeros(nf); at = me.attributes.get('back')
if at: at.data.foreach_get('value', sm)
key = np.unique(np.concatenate([lv[:, None], np.round(uv * 1e6)], 1), axis=0, return_inverse=True)[1].ravel(); g = coo_matrix((np.ones(nl), (pol, key + nf)), shape=(nf + key.max() + 1,) * 2); lab = connected_components(g, False)[1][:nf]; k = lab.max() + 1; fr = np.bincount(lab, sm, k) / np.bincount(lab, minlength=k); L_ = lab[pol]; ce = np.stack([np.bincount(L_, uv[:, i], k) / np.maximum(np.bincount(L_, minlength=k), 1) for i in (0, 1)], 1); sc = np.where(fr > .5, .22, 1.)
sc = sc[:, None]; uv = ce[L_] + (uv - ce[L_]) * sc[L_]; me.uv_layers[0].uv.foreach_set('vector', uv.ravel().astype(np.float32)); print('islands', k, round(time.time() - T0, 1), flush=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=2.2 / SIZE, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers[0].uv.foreach_get('vector', b_ := np.zeros(nl * 2, np.float32)); uv = b_.reshape(-1, 2).astype(float)
me.calc_loop_triangles(); tri = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', tri); a, b, c = (uv[tri[i::3]] for i in range(3)); print('uv fill', round(float(np.abs(np.cross(np.c_[b - a, np.zeros(len(a))], np.c_[c - a, np.zeros(len(a))])[:, 2]).sum() / 2), 3), round(time.time() - T0, 1), flush=True)
co = verts(jo); no = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
# the skeleton is the library's 65-joint rig; our own helpers (forearm twist, plates, weapons) are appended after it
import rig; RN, RP, RJ, RC = rig.rig(J, TIP); XB = [b for b in BN if rig.UP.get(b) not in RN]; RP += [rig.UP.get(PAR[b], PAR[b]) for b in XB]; RJ = np.concatenate([RJ, [J[b] for b in XB]]); RN = RN + [rig.UP.get(b, b) for b in XB]; assert len(RN) == 65 + len(XB) and all(p in RN or not p for p in RP)
W2 = np.zeros((len(Wt), len(RN)))
for i, b in enumerate(BN): W2[:, RN.index(rig.UP.get(b, b))] += Wt[:, i]
Wt = W2; ix = np.argsort(-Wt, 1)[:, :4]; ww = np.take_along_axis(Wt, ix, 1); ww /= ww.sum(1, keepdims=True)
key = np.concatenate([lv[tri][:, None], np.round(uv[tri] * 8192), np.round(no[tri] * 40)], 1); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); L = tri[first]; vi = lv[L]
P = co[vi]; lo, hi = P.min(0), P.max(0); q16 = np.round((P - lo) / (hi - lo) * 65535).astype('<u2'); q16 = np.c_[q16, MI[vi]].astype('<u2'); n8 = np.c_[np.round(norm(no[L]) * 127), np.zeros(len(L))].astype(np.int8); u16 = np.round(np.clip(np.c_[uv[L][:, 0], 1 - uv[L][:, 1]], 0, 1) * 65535).astype('<u2'); w8 = np.round(ww[vi] * 255).astype(int); w8[:, 0] += 255 - w8.sum(1)
blob = q16.tobytes() + n8.tobytes() + u16.tobytes() + ix[vi].astype(np.uint8).tobytes() + w8.astype(np.uint8).tobytes() + inv.ravel().astype('<u4').tobytes()
hd = dict(nv=len(u), ni=len(tri), lo=lo.tolist(), hi=hi.tolist(), bones=RN, par=RP, J=np.round(RJ, 5).tolist(), C=np.round(RC, 6).tolist(), **EXTRA)
os.makedirs(OUT, exist_ok=True); gz = gzip.compress(blob, 9); open(f'{OUT}/{WHO}.bin', 'wb').write(gz); json.dump(hd, open(f'{OUT}/{WHO}.json', 'w')); print('mesh', len(u), 'verts', len(tri) // 3, 'tris', len(gz) // 1024, 'KB', round(time.time() - T0, 1), flush=True)
if 'nobake' not in sys.argv:
    if 'ground' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['ground'])
    tns = []
    for m in {ms.material for ms in jo.material_slots if ms.material}: t = m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active = t; tns.append(t)
    s.cycles.use_denoising = False; s.render.bake.margin = 5; I = {}; act(jo); s.world = s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance = .22
    for k_, ty, mo, sp in (('c', 'EMIT', 1, 6), ('o', 'EMIT', 2, 6), ('n', 'NORMAL', 0, 4), ('a', 'AO', 0, 24)):
        im = bpy.data.images.new(k_, SIZE, SIZE, alpha=False, float_buffer=k_ == 'n'); im.colorspace_settings.name = 'sRGB' if k_ == 'c' else 'Non-Color'
        for t in tns: t.image = im
        mode(mo); s.cycles.samples = sp; bpy.ops.object.bake(type=ty, use_clear=True, use_selected_to_active=False, margin=5); a = np.zeros(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); I[k_] = (np.clip(a.reshape(SIZE, SIZE, 4)[::-1, :, :3], 0, 1) * 255).round().astype(np.uint8); print('bake', k_, round(time.time() - T0, 1), flush=True)
    orm = I['o']; orm[..., 0] = I['a'][..., 0]; Image.fromarray(I['c']).save(f'{OUT}/{WHO}_c.webp', quality=88, method=5); Image.fromarray(orm).save(f'{OUT}/{WHO}_o.webp', quality=84, method=5); Image.fromarray(I['n']).save(f'{OUT}/{WHO}_n.webp', quality=88, method=5)
print('done', round(time.time() - T0, 1))
