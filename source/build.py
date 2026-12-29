"""Rebuilds Varnished oak.blend. Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

The materials use no pictures. Each board is cut from an imaginary log, whose growth rings make the grain.
Change the settings in LOOKS. Don't edit the .blend file by hand.
"""
import bpy, os
NAME = 'Varnished oak'
#        name: pale wood, dark wood, open pores
LOOKS = {'Light oak': ((.520, .310, .150), (.375, .200, .084), (.185, .088, .034)),
         'Honey oak': ((.455, .222, .076), (.310, .130, .038), (.130, .050, .016)),
         'Brown oak': ((.205, .098, .042), (.120, .052, .022), (.042, .018, .009))}
ATTRIBUTES = ('wear', 'cavity', 'grime', 'tone', 'damp')
SIZES = ('Ring width',)
SETTINGS = (('Pale wood', 'Color', (.52, .31, .15, 1)), ('Dark wood', 'Color', (.375, .2, .084, 1)), ('Pores', 'Color', (.185, .088, .034, 1)), ('Ring width', 'Float', .0034), ('Contrast', 'Float', .5), ('Shine', 'Float', .5), ('Scuffs', 'Float', .4), ('Yellowing', 'Float', .25))


class Shade:   # short names for shader nodes
    def __init__(self, t): self.t, self.n = t, 0
    def N(self, kind, **k):
        n = self.t.nodes.new(kind); n.location = ((self.n % 14) * 190, -(self.n // 14) * 330); self.n += 1; [setattr(n, a, b) for a, b in k.items()]; return n
    def put(self, v, s): self.t.links.new(v, s) if hasattr(v, 'links') else setattr(s, 'default_value', v)
    def m(self, op, *a, clamp=False):
        n = self.N('ShaderNodeMath', operation=op, use_clamp=clamp); [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def cl(self, v): return self.m('ADD', v, 0., clamp=True)
    def ramp(self, v, a, b, lo=0., hi=1.): n = self.N('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [self.put(x, n.inputs[i]) for i, x in enumerate((v, a, b, lo, hi))]; return n.outputs[0]
    def at(self, p, scale): n = self.N('ShaderNodeVectorMath', operation='MULTIPLY'); self.put(p, n.inputs[0]); n.inputs[1].default_value = scale if isinstance(scale, tuple) else (scale,) * 3; return n.outputs[0]
    def noise(self, p, scale, detail=3., rough=.55): n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; self.put(self.at(p, scale), n.inputs['Vector']); return n.outputs[0]
    def cells(self, p, scale, feature='F1'): n = self.N('ShaderNodeTexVoronoi', feature=feature); n.inputs['Scale'].default_value = 1.; self.put(self.at(p, scale), n.inputs['Vector']); return n
    def mix(self, f, a, b, kind='MIX'):
        n = self.N('ShaderNodeMix', data_type='RGBA', blend_type=kind); self.put(f, n.inputs[0]); c = [s for s in n.inputs if s.type == 'RGBA']; [self.put(v if hasattr(v, 'links') else (*v, 1.), s) for v, s in zip((a, b), c)]; return next(o for o in n.outputs if o.type == 'RGBA')


def group(end):
    g = bpy.data.node_groups.new(NAME + (' end grain' if end else ''), 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Varnish', 'Float'), ('Varnish roughness', 'Float'), ('Normal', 'Vector'), ('Varnish normal', 'Vector')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; pick = lambda k: q.m('FRACT', q.mul(ob, k))   # several random numbers for each board
    x = q.N('ShaderNodeSeparateXYZ'); q.put(uv, x.inputs[0]); u, v = x.outputs[0], x.outputs[1]
    def vec(*a): n = q.N('ShaderNodeCombineXYZ'); [q.put(w, n.inputs[i]) for i, w in enumerate(a)]; return n.outputs[0]
    p = vec(q.add(u, q.mul(ob, 37.)), v, q.mul(ob, 11.)); part = lambda a, b: q.mul(q.add(a, -.5), b)
    # the log: how far this spot is from its middle. The middle wanders, which makes the arches in flat-sawn boards
    if end: a, b = q.add(v, -.225, part(pick(17.), .07)), q.add(u, -.225, .035, q.mul(pick(29.), .06))
    else: a = q.add(q.mul(q.m('SINE', q.add(q.mul(v, 14.), q.mul(pick(17.), 6.283))), .072), part(q.noise(p, (1.4, .5, 1.), 1.), .06), part(q.noise(p, (9., 14., 1.), 2.), .006)); b = q.add(.030, q.mul(pick(29.), .03), q.mul(q.m('SINE', q.add(q.mul(u, 2.1), q.mul(pick(43.), 6.283))), .038), part(q.noise(p, (1.5, .5, 1.), 2.), .036), part(q.noise(p, (7., 9., 1.), 2.), .010))   # the log leans and repeats, so any stretch of the map can have arches
    r = q.m('SQRT', q.add(q.mul(a, a), q.mul(b, b))); r = q.add(r, part(q.noise(p, (260., 260., 1.) if end else (5., 160., 1.), 2.), .0006)); n = q.N('ShaderNodeTexNoise'); n.noise_dimensions = '1D'; n.inputs['Scale'].default_value = 90.; n.inputs['Detail'].default_value = 1.; q.put(r, n.inputs['W']); wide = n.outputs[0]
    count = q.add(q.m('DIVIDE', r, gi['Ring width']), part(wide, 6.)); year = q.m('FLOOR', count); s = q.m('FRACT', count); one = q.N('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); q.put(year, one.inputs['W']); one = one.outputs[0]   # s goes from 0 to 1 across each year
    early = q.mul(q.ramp(s, .0, .06), q.ramp(s, .50, .22), q.add(.62, q.mul(one, .55))); late = q.mul(q.ramp(s, .45, .95), q.ramp(s, 1., .97))
    # pores: big ones in spring, tiny ones all through. Along the grain they are long dark lines, at the end they are dots
    if end:
        c = q.cells(p, 2600.); big = q.mul(q.ramp(c.outputs['Distance'], .42, .26), early); small = q.mul(q.ramp(q.cells(p, 7000.).outputs['Distance'], .30, .15), late, .5); way = q.m('ARCTAN2', a, b); n = q.N('ShaderNodeTexNoise'); n.noise_dimensions = '2D'; n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 1.; q.put(vec(q.mul(way, 75.), q.mul(r, 12.), 0.), n.inputs['Vector']); rays = q.ramp(n.outputs[0], .60, .68); flecks = 0.
    else:
        lines = q.noise(p, (110., 3400., 1.), 2., .6); big = q.mul(q.ramp(lines, .42, .60), early); small = q.mul(q.ramp(q.noise(p, (190., 5200., 1.), 1.), .60, .72), .55); rays = 0.; flecks = q.mul(q.ramp(q.noise(p, (70., 3300., 5.), 0.), .73, .79), .7)
    fibre = q.noise(p, (900., 900., 1.) if end else (16., 1500., 1.), 3.); cloud = q.noise(p, (5., 22., 1.), 3.); pores = q.cl(q.add(big, q.mul(small, .7)))
    tone = q.add(q.mul(early, gi['Contrast'], .85), q.mul(late, gi['Contrast'], .45), part(fibre, .40), part(cloud, .45), part(ob, .30), part(at['tone'], .5), .06 if not end else .25)
    col = q.mix(q.cl(tone), gi['Pale wood'], gi['Dark wood']); col = q.mix(q.mul(pores, q.add(.55, q.mul(gi['Contrast'], .5))), col, gi['Pores']); col = q.mix(q.mul(flecks, .75), col, gi['Pores']); col = q.mix(q.mul(rays, .30), col, gi['Pale wood']) if end else col
    col = q.mix(q.mul(gi['Yellowing'], .8), col, (1., .84, .55), 'MULTIPLY')
    # varnish wears dull first, then through to dry wood that hands have darkened
    mid, fine = q.noise(p, 60., 4.), q.noise(p, (300., 900., 1.), 3.); rub = q.add(at['wear'], part(mid, .9), part(fine, .45)); dull = q.ramp(rub, .22, .62); bare = q.ramp(rub, .60, .84)
    scratch = 0.
    for size, turn in (((22., 1500., 1.), .0), ((1300., 26., 1.), .3), ((900., 30., 1.), -.5)): t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; scratch = q.m('MAXIMUM', scratch, q.mul(q.ramp(q.noise(t.outputs[0], size, 1.), .735, .775), q.ramp(q.noise(t.outputs[0], 9., 2.), .52, .66)))
    scratch = q.mul(scratch, gi['Scuffs']); col = q.mix(q.cl(q.mul(scratch, .28)), col, (.62, .46, .30)); col = q.mix(q.mul(bare, .60), col, q.mix(.45, gi['Pores'], gi['Dark wood'])); col = q.mix(q.cl(q.mul(at['cavity'], .7)), col, (.030, .018, .010)); col = q.mix(q.cl(q.mul(at['grime'], q.add(.35, q.mul(mid, .8)))), col, (.050, .033, .021)); col = q.mix(q.mul(at['damp'], .45), col, (.08, .04, .02))
    smear = q.mul(q.ramp(q.noise(p, 13., 4., .6), .42, .72), gi['Scuffs'])   # finger marks and cleaning streaks, only seen in the shine
    coat = q.cl(q.add(1., q.mul(bare, -.95), q.mul(at['cavity'], -.5))); shine = q.cl(q.add(.40, q.mul(gi['Shine'], -.34), q.mul(smear, .12), q.mul(dull, .26), q.mul(scratch, .30), q.mul(at['grime'], .2)))
    ripple = q.mul(q.noise(p, (55., 90., 1.), 2.), .00004); high = q.add(q.mul(pores, -.00005), ripple, q.mul(scratch, -.000025), q.mul(bare, -.00008), q.mul(bare, fibre, .00010)); under = q.add(q.mul(pores, -.00010), q.mul(fibre, .00003))
    bumps = []
    for h in (under, high): b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(h, b.inputs['Height']); bumps.append(b.outputs[0])
    for i, w in enumerate((col, q.cl(q.add(.52, q.mul(bare, .2))), coat, shine, *bumps)): q.put(w, out.inputs[i])
    return g


def build():
    for end in (False, True):
        g = group(end)
        for name, vals in LOOKS.items():
            m = bpy.data.materials.new(name + (' end grain' if end else '')); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
            for s, w in zip(n.inputs, vals): s.default_value = (*w, 1)
            for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Coat Weight', 'Coat Roughness', 'Normal', 'Coat Normal')): t.links.new(s, bs.inputs[d])
            bs.inputs['Specular IOR Level'].default_value = .3; m.asset_mark(); m.use_fake_user = True


if __name__ == '__main__':
    HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); build(); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.environ.get('OUT', os.path.dirname(HERE)), NAME + '.blend'), compress=True)
