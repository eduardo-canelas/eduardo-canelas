"""The CETECH ball: the site's own 348-dimple map on a dense sphere, with the print in the shader."""
import bpy, json, math, pathlib
import numpy as np
R = pathlib.Path(__file__).parent
DEPTH = 0.019

def srgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.0,)

def ball_mesh(sub=7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    o = bpy.context.object; me = o.data; n = len(me.vertices)
    p = np.empty(n * 3, np.float64); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)
    p /= np.linalg.norm(p, axis=1)[:, None]
    d = json.loads((R / 'dimples.json').read_text())
    c = np.array(d['centers']); r = np.array(d['radii'])
    depth = np.zeros(n)
    for i in range(0, n, 20000):
        ang = np.arccos(np.clip(p[i:i+20000] @ c.T, -1, 1)) / r
        k = ang.argmin(1); s = ang[np.arange(len(k)), k]
        rim = np.clip((1 - s) / .1, 0, 1)
        depth[i:i+20000] = np.where(s < 1, DEPTH * (1 - s*s) * rim*rim*(3 - 2*rim) * (r[k] / .085), 0)
    me.vertices.foreach_set('co', (p * (1 - depth)[:, None]).ravel())
    me.update(); bpy.ops.object.shade_smooth()
    return o

def cover(name, body, front, back=None, front_w=1.035, back_w=1.5, rough=.38, spec=.5, front_y=0.0, coat=1.0):
    """body: hex cover colour. front/back: RGBA textures projected on +X and -X (Z up)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .07
    b.inputs['Subsurface Weight'].default_value = .0
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    def math_(op, a, v, clamp=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
        for i, x in enumerate((a, v)):
            if hasattr(x, 'links'): L.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    col = N.new('ShaderNodeRGB'); col.outputs[0].default_value = srgb(body); cur = col.outputs[0]
    for path, w, sign, yo in ((front, front_w, 1, front_y), (back, back_w, -1, 0)):
        if not path: continue
        u = math_('ADD', math_('MULTIPLY', sx.outputs['Y'], sign / w), .5)
        v = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', sx.outputs['Z'], yo), 1 / w), .5)
        cx = N.new('ShaderNodeCombineXYZ'); L.new(u, cx.inputs[0]); L.new(v, cx.inputs[1])
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(path)); im.extension = 'CLIP'
        L.new(cx.outputs[0], im.inputs[0])
        side = math_('GREATER_THAN', math_('MULTIPLY', sx.outputs['X'], sign), .2)
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        L.new(math_('MULTIPLY', im.outputs['Alpha'], side), mix.inputs['Factor'])
        L.new(cur, mix.inputs[6]); L.new(im.outputs['Color'], mix.inputs[7]); cur = mix.outputs[2]
    L.new(cur, b.inputs['Base Color'])
    return m
