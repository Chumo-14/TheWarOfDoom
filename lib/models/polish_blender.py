# Run with: blender -b --factory-startup --python polish_blender.py -- in.json out.json
# Polishes the sculpted ape meshes in Blender: voxel remesh (even topology), light smoothing,
# then decimate to a clean low-poly look. Axes stay in game space (y up).
import bpy, bmesh, sys, json
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
data = json.load(open(src)); res = {}
for name, voxel, tris in (('body', .028, 1300), ('head', .018, 1100)):
    p, ix = data[name]['p'], data[name]['i']
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[i], p[i + 1], p[i + 2]) for i in range(0, len(p), 3)], [], [ix[i:i + 3] for i in range(0, len(ix), 3)])
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    r = ob.modifiers.new('re', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='re')
    sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = .5; sm.iterations = 4; bpy.ops.object.modifier_apply(modifier='sm')
    n = len(ob.data.polygons)
    d = ob.modifiers.new('dec', 'DECIMATE'); d.decimate_type = 'COLLAPSE'; d.ratio = min(1, tris / max(1, n * 2)); bpy.ops.object.modifier_apply(modifier='dec')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.verts.index_update()
    res[name] = {'p': [round(c, 4) for v in bm.verts for c in v.co], 'i': [v.index for f in bm.faces for v in f.verts]}
    print(name, len(bm.verts), 'verts', len(bm.faces), 'tris')
json.dump(res, open(out, 'w'), separators=(',', ':'))
