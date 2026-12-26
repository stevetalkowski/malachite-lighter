"""spark_and_flame.py - the strike of a lighter (Geometry Nodes) and a butane flame (volume shader), built node by node with labels.

HOW TO USE
  In any scene:  open this file in Blender's Text Editor and press Run Script. A collection "Spark and flame" appears at the 3D cursor.
                 Move "Flame" to your nozzle and "Strike burst" 1.6 mm behind and 3.3 mm above it.
                 "Flying sparks" (hidden) are single streaks for slow motion or an angle grinder.
  Demo file:     Blender -b --factory-startup -P spark_and_flame.py -- demo        (writes spark_and_flame_demo.blend next to this file)

SIZE   Everything is real size: 1 unit = 1 m, the flame is 25 mm tall. Volume light adds up along the depth of the flame,
       so if you scale the flame up 10 times, divide both strengths by 10.
Written for Blender 5.3 and Cycles."""
import bpy, math, os, sys
from mathutils import Vector

class Board:
    """Creates nodes and lays them out in labelled bands, so the finished tree can be read like a recipe."""
    def __init__(s, tree): s.t = tree; s.sec = None; s.items = []; s.order = []
    def section(s, title): s.sec = title; s.order.append(title)
    def add(s, kind, label='', ins=None, out=0, **props):
        n = s.t.nodes.new(kind); n.label = label; n.width = 185
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items(): s.plug(n.inputs[k], v)
        s.items.append((s.sec, n)); return n.outputs[out] if len(n.outputs) else n
    def plug(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif v is not None: sock.default_value = v
    def math(s, op, a, b=None, c=None, label='', clamp=False): return s.add('ShaderNodeMath', label, {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp)
    def smooth(s, x, lo, hi, label=''): return s.add('ShaderNodeMapRange', label, {0: x, 1: lo, 2: hi, 3: 0., 4: 1.}, interpolation_type='SMOOTHSTEP')      # 0 at lo, 1 at hi; also works with lo > hi
    def value(s, name, v): o = s.add('ShaderNodeValue', name); o.node.name = name; o.default_value = v; return o
    def arrange(s):
        y = 0
        for title in s.order:
            N = [n for t, n in s.items if t == title]; f = s.t.nodes.new('NodeFrame'); f.label = title; f.label_size = 28; f.use_custom_color = True; f.color = (.13, .20, .17); level = {}; cols = {}
            for n in N: level[n] = max([level[l.from_node] + 1 for i in n.inputs for l in i.links if l.from_node in level] + [0])
            low = 0
            for n in N:
                h = 95 + 22 * (sum(i.enabled for i in n.inputs) + sum(o.enabled for o in n.outputs)) + 24 * (n.bl_idname in ('ShaderNodeMath', 'ShaderNodeVectorMath', 'FunctionNodeRandomValue')) + 48 * (n.bl_idname == 'ShaderNodeMapRange') + 30 * (n.bl_idname == 'ShaderNodeTexNoise')
                c = level[n]; n.parent = f; n.location = (c * 225, -cols.get(c, 0)); cols[c] = cols.get(c, 0) + h; low = max(low, cols[c])
            f.location = (0, y); y -= low + 130

# ------------------------------------------------------------------------------------------------------------ the flame
def flame_material():
    m = bpy.data.materials.get('Butane flame') or bpy.data.materials.new('Butane flame')
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); b = Board(m.node_tree); M = b.math
    b.section('1  Position in millimetres, and h: 0 at the nozzle, 1 at the tip')
    mm = b.add('ShaderNodeVectorMath', 'metres to mm', {0: b.add('ShaderNodeTexCoord', 'object position', out=3), 3: 1000.}, operation='SCALE'); s = b.add('ShaderNodeSeparateXYZ', 'x, y, z', {0: mm}).node; x, y, z = s.outputs
    clock, size, turb = b.value('Clock (seconds)', 0.), b.value('Flame size', 1.), b.value('Turbulence', 1.); height = M('MULTIPLY_ADD', size, 25., .01, 'height = 25 mm x size'); h = M('DIVIDE', z, height, label='h = z / height', clamp=True)
    b.section('2  Turbulence: noise that rises with time and bends the flame more and more towards the tip')
    bend = M('MULTIPLY', M('POWER', h, 1.35, label='stronger towards the tip'), turb, label='bend')
    rise = M('SUBTRACT', M('MULTIPLY', h, 1.15, label='h x 1.15'), M('MULTIPLY', clock, 1.55, label='clock x 1.55'), label='pattern moves up'); slow = M('MULTIPLY', clock, .35, label='and changes slowly')
    noise = lambda v, l: M('SUBTRACT', b.add('ShaderNodeTexNoise', l, {'Vector': v, 'Scale': 1., 'Detail': 2., 'Roughness': .5}), .5, label=l + ', centred on 0')
    n1 = noise(b.add('ShaderNodeCombineXYZ', 'lookup, sideways', {0: rise, 1: slow}), 'sway in x'); n2 = noise(b.add('ShaderNodeCombineXYZ', 'lookup, in depth', {0: rise, 1: M('ADD', slow, 7.3, label='other part of the noise')}), 'sway in y')
    n3 = noise(b.add('ShaderNodeCombineXYZ', 'lookup, flicker', {0: M('SUBTRACT', M('MULTIPLY', h, 3.1, label='h x 3.1'), M('MULTIPLY', clock, 3.6, label='clock x 3.6'), label='faster pattern'), 1: 3.7, 2: M('MULTIPLY', clock, .5, label='clock x 0.5')}), 'flicker')
    dx = M('SUBTRACT', x, M('MULTIPLY', bend, M('MULTIPLY_ADD', n1, 7.5, M('MULTIPLY', n3, 1.6, label='flicker x 1.6'), 'sway x 7.5 mm'), label='shift in x'), label='x from bent axis'); dy = M('SUBTRACT', y, M('MULTIPLY', bend, M('MULTIPLY_ADD', n2, 5.5, M('MULTIPLY', n3, 1.2, label='flicker x 1.2'), 'sway x 5.5 mm'), label='shift in y'), label='y from bent axis')
    r = b.add('ShaderNodeVectorMath', 'r: distance from the bent axis', {0: b.add('ShaderNodeCombineXYZ', 'offset from the axis', {0: dx, 1: dy})}, out=1, operation='LENGTH')
    b.section('3  Outline: how wide the flame is at each height, and q: 0 on the axis, 1 at the edge')
    prof = M('MULTIPLY', b.smooth(h, -.10, .24, 'swells above the nozzle'), M('POWER', M('SUBTRACT', 1., h, label='1 - h', clamp=True), .62, label='closes at the tip'), label='outline'); breathe = M('MULTIPLY_ADD', M('MULTIPLY', n3, turb, label='flicker x turbulence'), .22, 1., 'breathes a little')
    R = M('MULTIPLY_ADD', M('MULTIPLY', prof, breathe, label='outline, breathing'), M('MULTIPLY', M('MULTIPLY_ADD', size, .35, .65, 'small flames are thinner'), 3.35, label='3.35 mm at the widest'), .02, 'R: radius here'); q = M('DIVIDE', r, R, label='q = r / R')
    b.section('4  Gold body: soot glow, bright and yellow inside, orange at the edge, dark just above the nozzle')
    body = b.smooth(q, 1.02, .50, 'soft edge'); core = b.smooth(q, .75, .05, 'core'); lum = M('MULTIPLY', b.smooth(h, .08, .36, 'dark zone at the bottom'), b.smooth(h, 1., .86, 'fades at the tip'), label='where it glows')
    col = b.add('ShaderNodeMix', 'orange edge to yellow core', {0: M('MULTIPLY', core, b.smooth(h, .95, .30, 'less yellow at the top'), label='amount of yellow'), 6: (1., .42, .02, 1.), 7: (1., .75, .13, 1.)}, out=2, data_type='RGBA')
    inner = M('MULTIPLY_ADD', core, b.add('ShaderNodeMapRange', 'core gets brighter with height', {0: h, 1: .10, 2: .45, 3: .10, 4: .95}), .42, 'core + rest'); gold = b.value('Gold strength', 1350.)
    e1 = b.add('ShaderNodeEmission', 'gold body', {0: col, 1: M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', body, lum, label='edge x glow zone'), inner, label='glow, 0 to 1'), M('MULTIPLY', gold, M('MULTIPLY_ADD', size, .4, .6, 'small flames are weaker'), label='strength'), label='gold emission')})
    b.section('5  Blue base: a thin hollow shell, only in the lowest third')
    shell = M('MULTIPLY', b.smooth(q, 1.06, .86, 'outside of the shell'), b.smooth(q, .42, .84, 'hollow inside'), label='shell'); low = M('MULTIPLY', b.smooth(h, .34, .02, 'only near the nozzle'), b.smooth(h, -.02, .03, 'starts at the nozzle'), label='lowest third')
    foot = M('MULTIPLY', M('MULTIPLY', body, b.smooth(h, .13, 0., 'lowest 3 mm'), label='body, lowest 3 mm'), .30, label='small filled foot'); blue = b.value('Blue strength', 95.)
    e2 = b.add('ShaderNodeEmission', 'blue base', {0: (.03, .24, 1., 1.), 1: M('MULTIPLY', M('MULTIPLY_ADD', shell, low, foot, 'shell + foot'), blue, label='blue emission')})
    b.section('6  Both emissions added, plugged into Volume (nothing in Surface)')
    b.add('ShaderNodeOutputMaterial', 'to Volume', {1: b.add('ShaderNodeAddShader', 'add', {0: e1, 1: e2})}); b.arrange(); return m

def flame_object(col, fps):
    """a slim closed hull around the flame; the shader does the rest. Controls are custom properties of the object."""
    P = [(0, -.4), (3.2, -.4), (5.2, 3), (6.6, 9), (7.2, 17), (7., 25), (5., 30), (0, 31)]; seg = 24; V = []; F = []; ring = []
    for r, z in P:
        if r == 0: ring.append([len(V)]); V.append((0, 0, z * .001))
        else: ring.append(list(range(len(V), len(V) + seg))); V += [(r * .001 * math.cos(2 * math.pi * j / seg), r * .001 * math.sin(2 * math.pi * j / seg), z * .001) for j in range(seg)]
    for a, c in zip(ring, ring[1:]):
        for j in range(seg):
            k = (j + 1) % seg; F.append([a[0], c[k], c[j]] if len(a) == 1 else [a[j], a[k], c[0]] if len(c) == 1 else [a[j], a[k], c[k], c[j]])
    me = bpy.data.meshes.new('Flame'); me.from_pydata(V, [], F); o = bpy.data.objects.new('Flame', me); col.objects.link(o); m = flame_material(); me.materials.append(m); o.visible_shadow = False
    o['size'] = 1.; o['turbulence'] = 1.; o['playback'] = 1.; o.id_properties_ui('size').update(min=0., max=1.5, description='0 = out, 1 = full flame. Keyframe this to light it')
    N = m.node_tree.nodes
    def drive(node, expr, **props):
        d = N[node].outputs[0].driver_add('default_value').driver
        for v, p in props.items(): q = d.variables.new(); q.name = v; q.targets[0].id = o; q.targets[0].data_path = f'["{p}"]'
        d.expression = expr
    drive('Clock (seconds)', f'frame / {fps} * speed', speed='playback'); drive('Turbulence', 't', t='turbulence'); drive('Flame size', 'max(s * (1 + .040 * sin(frame * .95 * p) + .028 * sin(frame * 1.57 * p + 1.3)), .001)', s='size', p='playback')
    l = bpy.data.lights.new('Flame glow', 'POINT'); g = bpy.data.objects.new('Flame glow', l); col.objects.link(g); g.parent = o; g.location = (0, 0, .015); l.color = (1., .45, .12); l.shadow_soft_size = .003;      # the flame lights the scene through this lamp: cleaner and much faster than volume light. Metal only shows what it reflects, so the lamp stays visible to glossy rays
    d = l.driver_add('energy').driver; q = d.variables.new(); q.name = 's'; q.targets[0].id = o; q.targets[0].data_path = '["size"]'; q = d.variables.new(); q.name = 'p'; q.targets[0].id = o; q.targets[0].data_path = '["playback"]'; d.expression = '.09 * s * (1 + .08 * sin(frame * .95 * p) + .05 * sin(frame * 1.57 * p + 1.3))'
    o.visible_diffuse = False; return o

# ------------------------------------------------------------------------------------------------------------ the sparks
def spark_material():
    m = bpy.data.materials.get('Hot spark') or bpy.data.materials.new('Hot spark')
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); b = Board(m.node_tree); M = b.math; b.section('Heat 1 and more = white, 0.5 = gold, 0 = dark red. The edge of every line is cooler than its middle')
    rim = b.smooth(b.add('ShaderNodeLayerWeight', 'facing: 0 middle, 1 edge', {0: .5}, out=1), .30, 1., 'edge'); h = M('MULTIPLY', b.add('ShaderNodeAttribute', 'heat from Geometry Nodes', out=2, attribute_name='heat'), M('MULTIPLY_ADD', rim, -.42, 1., '42 % cooler at the edge'), label='heat')
    warm = b.add('ShaderNodeMix', 'dark red to gold', {0: b.smooth(h, .04, .40, 'up to gold'), 6: (1., .16, .008, 1.), 7: (1., .60, .10, 1.)}, out=2, data_type='RGBA'); c = b.add('ShaderNodeMix', 'gold to white', {0: b.smooth(h, .70, .98, 'up to white'), 6: warm, 7: (1., .86, .52, 1.)}, out=2, data_type='RGBA')
    b.add('ShaderNodeOutputMaterial', 'to Surface', {0: b.add('ShaderNodeEmission', 'emission', {0: c, 1: M('MULTIPLY_ADD', M('POWER', h, 4.4, label='heat ^ 4.4'), 130., 1.5, 'strength')})}); b.arrange(); return m

STRENGTH = (0., .45, 1., .62, .16)                                          # strength of the strike in the pictures after it: small, full, fading, almost gone
def burst_nodes():
    t = bpy.data.node_groups.new('Strike burst', 'GeometryNodeTree'); t.is_modifier = True; I = t.interface
    def inp(name, kind, v=None, lo=None, hi=None):
        s = I.new_socket(name, in_out='INPUT', socket_type=kind)
        if v is not None: s.default_value = v
        if lo is not None: s.min_value = lo; s.max_value = hi
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); inp('Start frame', 'NodeSocketInt', 10); inp('Spikes', 'NodeSocketInt', 150, 1, 2000); inp('Reach (mm)', 'NodeSocketFloat', 11., .1, 500.); inp('Ball (mm)', 'NodeSocketFloat', 4.3, 0., 100.); inp('Direction', 'NodeSocketVector', (-.46, 0., .40)); inp('Spread', 'NodeSocketFloat', 1., 0., 5.)
    inp('Thickness (mm)', 'NodeSocketFloat', .17, .001, 5.); inp('Tips with a star', 'NodeSocketFloat', .55, 0., 1.); inp('Star size', 'NodeSocketFloat', .17, 0., 1.); inp('Seed', 'NodeSocketInt', 0); inp('Metal', 'NodeSocketCollection'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    b = Board(t); M = b.math; G = lambda name: b.add('NodeGroupInput', name).node.outputs[name]
    V = lambda op, a, c=None, l='', out=0, **k: b.add('ShaderNodeVectorMath', l, {0: a, 1: c, **k}, out=out, operation=op); scale = lambda v, k, l: b.add('ShaderNodeVectorMath', l, {0: v, 3: k}, operation='SCALE')
    def rnd(l, seed, who, lo=0., hi=1.): return b.add('FunctionNodeRandomValue', l, {'ID': who, 'Seed': seed, 0: lo, 1: hi}, data_type='FLOAT')
    def rvec(l, seed, who):
        n = b.t.nodes.new('FunctionNodeRandomValue'); n.data_type = 'FLOAT_VECTOR'; n.label = l; n.width = 185; q = [i for i in n.inputs if i.enabled]; q[0].default_value = (-1,) * 3; q[1].default_value = (1,) * 3; b.plug(q[2], who); b.plug(q[3], seed); b.items.append((b.sec, n)); return [o for o in n.outputs if o.enabled][0]
    b.section('1  Which picture after the strike? Every picture has its own strength and its own spikes')
    k = M('SUBTRACT', b.add('GeometryNodeInputSceneTime', 'frame', out=1), G('Start frame'), label='pictures since the strike'); sw = b.add('GeometryNodeIndexSwitch', 'strength: ' + ', '.join(f'{v:g}' for v in STRENGTH), data_type='FLOAT').node
    while len(sw.index_switch_items) < len(STRENGTH): sw.index_switch_items.new()
    b.plug(sw.inputs[0], k); [setattr(sw.inputs[i + 1], 'default_value', v) for i, v in enumerate(STRENGTH)]; power = sw.outputs[0]; seed = M('MULTIPLY_ADD', k, 10., G('Seed'), 'new seed in every picture'); sd = lambda n: M('ADD', seed, float(n), label=f'seed + {n}')
    b.section('2  One straight line, copied once per spike. u runs from 0 at the ball to 1 at the tip')
    dup = b.add('GeometryNodeDuplicateElements', 'copies = spikes x strength', {0: b.add('GeometryNodeResampleCurve', '9 points', {0: b.add('GeometryNodeCurvePrimitiveLine', 'a line'), 3: 9}), 2: M('MULTIPLY', G('Spikes'), power, label='fewer in weak pictures')}, domain='SPLINE').node; lines, who = dup.outputs; u = b.add('GeometryNodeSplineParameter', 'u', out=0)
    b.section('3  Random direction, length and thickness for every spike. Squared: most are short, a few reach far')
    aim = V('NORMALIZE', V('ADD', G('Direction'), scale(rvec('random vector', sd(1), who), G('Spread'), 'x spread'), 'aim + random'), None, 'direction of the spike'); far = M('MULTIPLY', M('MULTIPLY_ADD', M('POWER', rnd('length', sd(2), who), 3., label='few reach far'), 1.35, .42, '0.42 to 1.77'), M('MULTIPLY', G('Reach (mm)'), M('MULTIPLY_ADD', power, .8, .2, 'weak = shorter'), label='reach now'), label='length, mm')
    thick = M('MULTIPLY', M('MULTIPLY_ADD', M('POWER', rnd('thickness', sd(3), who), 2., label='few are thick'), 1.3, .55, '0.55 to 1.85'), G('Thickness (mm)'), label='thickness, mm')
    b.section('4  Stop at the metal: a ray from the middle of the ball finds the first surface')
    solid = b.add('GeometryNodeRealizeInstances', 'as one mesh', {0: b.add('GeometryNodeCollectionInfo', 'metal parts', {0: G('Metal')}, transform_space='RELATIVE')}); ray = b.add('GeometryNodeRaycast', 'where does it hit?', {0: solid, 3: (0., 0., 0.), 4: aim, 5: M('MULTIPLY', far, .001, label='metres')}).node
    free = b.add('GeometryNodeSwitch', 'cut at the metal', {0: ray.outputs[0], 1: far, 2: M('MULTIPLY', ray.outputs[3], 1000., label='distance, mm')}, input_type='FLOAT'); pos = scale(aim, M('MULTIPLY', M('MULTIPLY', free, u, label='length x u'), .001, label='metres again'), 'position on the spike')
    b.section('5  Hot and thick at the ball, cooler and thinner towards the tip')
    heat = M('SUBTRACT', 1.35, M('MULTIPLY', M('POWER', u, 2.5, label='u ^ 2.5'), 1.2, label='x 1.2'), label='heat: 1.35 to 0.15'); rad = M('MULTIPLY', M('MULTIPLY', thick, .0005, label='half, in metres'), M('SUBTRACT', 1.02, M('POWER', u, 2.2, label='u ^ 2.2'), label='pointed'), label='radius, metres')
    keep = lambda g, h, r: b.add('GeometryNodeStoreNamedAttribute', 'keep the radius', {0: b.add('GeometryNodeStoreNamedAttribute', 'heat for the shader', {0: g, 2: 'heat', 3: h}, data_type='FLOAT', domain='POINT'), 2: 'spark_radius', 3: r}, data_type='FLOAT', domain='POINT')
    spikes = keep(b.add('GeometryNodeSetPosition', 'stretch the lines', {0: lines, 2: pos}), heat, rad)
    b.section('6  One little star: fine hairs, most of them forward (+Z), 1 mm long')
    d2 = b.add('GeometryNodeDuplicateElements', '7 hairs', {0: b.add('GeometryNodeResampleCurve', '4 points', {0: b.add('GeometryNodeCurvePrimitiveLine', 'a line'), 3: 4}), 2: 7}, domain='SPLINE').node; hair, hid = d2.outputs; u2 = b.add('GeometryNodeSplineParameter', 'u', out=0)
    way = V('NORMALIZE', V('ADD', rvec('random vector', sd(5), hid), (0., 0., .8), 'mostly forward'), None, 'direction of the hair'); hl = M('MULTIPLY', M('MULTIPLY', rnd('hair length', sd(6), hid, .5, 1.5), u2, label='length x u'), .001, label='metres')
    star = keep(b.add('GeometryNodeSetPosition', 'stretch the hairs', {0: hair, 2: scale(way, hl, 'position on the hair')}), M('MULTIPLY_ADD', u2, -.70, .85, 'heat: 0.85 to 0.15'), M('MULTIPLY_ADD', u2, -.000022, .000026, 'radius: 0.026 to 0.004 mm'))
    b.section('7  Put a star on some of the tips, turned along the spike')
    tip = b.add('FunctionNodeBooleanMath', 'last point, and lucky', {0: b.add('GeometryNodeCurveEndpointSelection', 'last point', {0: 0, 1: 1}), 1: M('LESS_THAN', rnd('lucky?', sd(4), who), G('Tips with a star'), label='share of tips')}, operation='AND'); turn = b.add('FunctionNodeRotateRotation', 'random spin', {0: b.add('FunctionNodeAlignRotationToVector', 'point along the spike', {2: aim}, axis='Z'), 1: b.add('FunctionNodeEulerToRotation', 'spin', {0: b.add('ShaderNodeCombineXYZ', 'around the spike', {2: rnd('angle', sd(7), who, 0., 6.283)})})}, rotation_space='LOCAL')
    stars = b.add('GeometryNodeRealizeInstances', 'real curves', {0: b.add('GeometryNodeInstanceOnPoints', 'stars', {0: spikes, 1: tip, 2: star, 5: turn, 6: M('MULTIPLY', free, G('Star size'), label='longer spike, bigger star')})})
    b.section('8  The white-hot ball with a bumpy surface')
    p = b.add('GeometryNodeInputPosition', 'position'); lump = b.add('ShaderNodeTexNoise', 'bumps', {'Vector': V('ADD', p, b.add('ShaderNodeCombineXYZ', 'other bumps', {0: seed}), 'moved'), 'Scale': 2.2, 'Detail': 1.}); size = M('MULTIPLY', M('MULTIPLY', G('Ball (mm)'), power, label='radius now'), M('MULTIPLY_ADD', lump, .7, .5, 'bumpy'), label='radius, mm')
    ball = b.add('GeometryNodeStoreNamedAttribute', 'white hot', {0: b.add('GeometryNodeSetPosition', 'size', {0: b.add('GeometryNodeMeshIcoSphere', 'sphere, radius 1', {0: 1., 1: 5}), 2: scale(p, M('MULTIPLY', size, .001, label='metres'), 'ball')}), 2: 'heat', 3: 1.7}, data_type='FLOAT', domain='POINT')
    b.section('9  Lines become thin tubes, everything gets the glowing material')
    j = b.add('GeometryNodeJoinGeometry', 'spikes + stars').node; b.t.links.new(stars, j.inputs[0]); b.t.links.new(spikes, j.inputs[0]); tube = b.add('GeometryNodeCurveToMesh', 'thin tubes', {0: j.outputs[0], 1: b.add('GeometryNodeCurvePrimitiveCircle', 'profile', {0: 5, 4: 1.}), 2: b.add('GeometryNodeInputNamedAttribute', 'radius', {0: 'spark_radius'}, data_type='FLOAT'), 3: True})
    j2 = b.add('GeometryNodeJoinGeometry', '+ ball').node; b.t.links.new(ball, j2.inputs[0]); b.t.links.new(tube, j2.inputs[0]); end = b.add('GeometryNodeSwitch', 'only while it sparks', {0: M('GREATER_THAN', power, .001, label='strength > 0'), 2: j2.outputs[0]}, input_type='GEOMETRY'); b.add('NodeGroupOutput', 'result', {0: b.add('GeometryNodeSetMaterial', 'glowing material', {0: end, 2: spark_material()})}); b.arrange(); return t

def spark_nodes(fps):
    t = bpy.data.node_groups.new('Flint sparks', 'GeometryNodeTree'); t.is_modifier = True; I = t.interface
    def inp(name, kind, v, lo=None, hi=None):
        s = I.new_socket(name, in_out='INPUT', socket_type=kind); s.default_value = v
        if lo is not None: s.min_value = lo; s.max_value = hi
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); inp('Count', 'NodeSocketInt', 260, 1, 5000); inp('Start frame', 'NodeSocketFloat', 10.); inp('Playback', 'NodeSocketFloat', .35, .01, 4.); inp('Burst (s)', 'NodeSocketFloat', .25, .01, 5.); inp('Direction', 'NodeSocketVector', (-1., 0., .20)); inp('Spread', 'NodeSocketFloat', .40, 0., 3.)
    inp('Speed (mm per s)', 'NodeSocketFloat', 330., 1., 5000.); inp('Life (s)', 'NodeSocketFloat', .11, .01, 5.); inp('Thickness (mm)', 'NodeSocketFloat', .06, .001, 5.); inp('Shutter', 'NodeSocketFloat', .55, .05, 2.); inp('Floor height (mm)', 'NodeSocketFloat', -2.4); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    b = Board(t); M = b.math; G = lambda name: b.add('NodeGroupInput', name).node.outputs[name]; V = lambda op, a, c=None, l='', out=0, **k: b.add('ShaderNodeVectorMath', l, {0: a, 1: c, **k}, out=out, operation=op)
    b.section('1  Time in seconds. Playback below 1 is slow motion')
    speed = M('DIVIDE', G('Playback'), float(fps), label='seconds per frame'); now = M('MULTIPLY', M('SUBTRACT', b.add('GeometryNodeInputSceneTime', 'frame', out=1), G('Start frame'), label='frames since start'), speed, label='time since the strike'); shut = M('MULTIPLY', speed, G('Shutter'), label='exposure time')
    b.section('2  One short edge per spark: point 0 is the tail, point 1 the head')
    idx = b.add('GeometryNodeInputIndex', 'point index'); line = b.add('GeometryNodeMeshLine', 'chain of points', {0: M('MULTIPLY', G('Count'), 2., label='two points per spark')}); odd = M('FLOORED_MODULO', idx, 2., label='odd or even'); pairs = b.add('GeometryNodeDeleteGeometry', 'cut every second edge', {0: line, 1: odd}, domain='EDGE', mode='EDGE_FACE'); sid = M('FLOOR', M('DIVIDE', idx, 2., label='index / 2'), label='spark number'); head = odd
    b.section('3  Random values, one set per spark (ID = spark number)')
    rnd = lambda l, lo, hi, seed, kind='FLOAT': b.add('FunctionNodeRandomValue', l, {'ID' if kind == 'FLOAT' else 7: sid, 'Seed' if kind == 'FLOAT' else 8: seed, **({0: lo, 1: hi} if kind == 'FLOAT' else {})}, data_type=kind)
    def rvec(l, seed):
        n = b.t.nodes.new('FunctionNodeRandomValue'); n.data_type = 'FLOAT_VECTOR'; n.label = l; n.width = 185; vin = [i for i in n.inputs if i.enabled]; vin[0].default_value = (-1,) * 3; vin[1].default_value = (1,) * 3; b.plug(vin[2], sid); vin[3].default_value = seed; b.items.append((b.sec, n)); return [o for o in n.outputs if o.enabled][0]
    birth = M('MULTIPLY', rnd('birth', 0., 1., 1), G('Burst (s)'), label='born at'); life = M('MULTIPLY', M('MULTIPLY_ADD', M('POWER', rnd('life', 0., 1., 2), 2., label='few live long'), 1.6, .45, 'life factor'), G('Life (s)'), label='lives for'); v0 = M('MULTIPLY', M('MULTIPLY_ADD', M('POWER', rnd('speed', 0., 1., 3), 2., label='few are fast'), 1.5, .5, 'speed factor'), G('Speed (mm per s)'), label='starts with'); drag = rnd('air drag 7 to 15', 7., 15., 4); thick = rnd('thickness', .55, 1.4, 5)
    wild = M('MULTIPLY_ADD', M('POWER', rnd('stray', 0., 1., 6), 5., label='a few stray far'), 1.1, .50, 'cone width'); drift = b.add('ShaderNodeVectorMath', 'curl, mm per s2', {0: rvec('drift', 8), 3: 300.}, operation='SCALE')
    b.section('4  Age of this point: the tail is one exposure time behind the head, that is the streak')
    age = M('SUBTRACT', now, birth, label='age of the head'); a = M('MAXIMUM', M('MINIMUM', M('SUBTRACT', age, M('MULTIPLY', M('SUBTRACT', 1., head, label='1 = tail, 0 = head'), shut, label='tail is late'), label='age here'), life, label='not beyond its life'), 0., label='a: age here'); dead = M('ADD', M('LESS_THAN', age, 0., label='not born yet'), M('GREATER_THAN', M('SUBTRACT', age, shut, label='age of the tail'), life, label='burnt out'), label='dead', clamp=True)
    b.section('5  Flight path: fast start, braked by air, a little gravity, skips off the floor')
    aim = V('NORMALIZE', V('ADD', G('Direction'), b.add('ShaderNodeVectorMath', 'random cone', {0: rvec('random vector', 7), 3: M('MULTIPLY', wild, G('Spread'), label='cone width x spread')}, operation='SCALE'), 'aim + random'), None, 'flight direction'); dist = M('MULTIPLY', M('DIVIDE', M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', drag, M('MULTIPLY', a, -1., label='-a'), label='-drag x a'), label='exp(-drag x a)'), label='1 - exp(-drag x a)'), drag, label='/ drag'), v0, label='distance flown, mm'); a2 = M('MULTIPLY', a, a, label='a squared')
    p = V('ADD', b.add('ShaderNodeVectorMath', 'straight flight', {0: aim, 3: dist}, operation='SCALE'), b.add('ShaderNodeVectorMath', 'curl and fall', {0: V('ADD', drift, (0., 0., -1700.), 'plus gravity'), 3: a2}, operation='SCALE'), 'position, mm'); s = b.add('ShaderNodeSeparateXYZ', 'x, y, z', {0: p}).node; fl = G('Floor height (mm)'); under = M('SUBTRACT', fl, s.outputs[2], label='depth below floor')
    zz = M('ADD', s.outputs[2], M('MULTIPLY', M('MAXIMUM', under, 0., label='only if below'), 1.45, label='depth x 1.45'), label='bounce: 45 % comes back'); pos = b.add('ShaderNodeVectorMath', 'mm to metres', {0: b.add('ShaderNodeCombineXYZ', 'after the bounce', {0: s.outputs[0], 1: s.outputs[1], 2: zz}), 3: .001}, operation='SCALE')
    b.section('6  Heat, and a streak that is thick at the head and thin at the tail')
    heat = M('MULTIPLY_ADD', M('SUBTRACT', 1., M('POWER', M('DIVIDE', a, life, label='a / life'), 1.6, label='(a / life) ^ 1.6'), label='1 = new, 0 = old', clamp=True), .95, .05, 'heat: 1 to 0.05'); rad = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', thick, G('Thickness (mm)'), label='thickness, mm'), .0005, label='half, in metres'), M('MULTIPLY_ADD', head, .75, .25, 'thick head, thin tail'), label='radius, metres')
    b.section('7  Build the mesh')
    g = b.add('GeometryNodeSetPosition', 'fly', {0: pairs, 2: pos}); g = b.add('GeometryNodeStoreNamedAttribute', 'heat for the shader', {0: g, 2: 'heat', 3: heat}, data_type='FLOAT', domain='POINT'); g = b.add('GeometryNodeStoreNamedAttribute', 'keep the radius', {0: g, 2: 'spark_radius', 3: rad}, data_type='FLOAT', domain='POINT'); g = b.add('GeometryNodeDeleteGeometry', 'remove dead sparks', {0: g, 1: dead}, domain='POINT')
    read = b.add('GeometryNodeInputNamedAttribute', 'radius', {0: 'spark_radius'}, data_type='FLOAT'); g = b.add('GeometryNodeCurveToMesh', 'thin tube', {0: b.add('GeometryNodeMeshToCurve', 'edges to curves', {0: g}), 1: b.add('GeometryNodeCurvePrimitiveCircle', 'profile', {0: 5, 4: 1.}), 2: read, 3: True}); g = b.add('GeometryNodeSetMaterial', 'glowing material', {0: g, 2: spark_material()}); b.add('NodeGroupOutput', 'result', {0: g}); b.arrange(); return t

def spark_object(col, fps):
    me = bpy.data.meshes.new('Flying sparks'); o = bpy.data.objects.new('Flying sparks', me); col.objects.link(o); m = o.modifiers.new('Flint sparks', 'NODES'); m.node_group = spark_nodes(fps); o.visible_shadow = False; o.hide_render = o.hide_viewport = True; return o

def burst_object(col):
    me = bpy.data.meshes.new('Strike burst'); o = bpy.data.objects.new('Strike burst', me); col.objects.link(o); m = o.modifiers.new('Strike burst', 'NODES'); m.node_group = burst_nodes(); o.visible_shadow = o.visible_diffuse = False; return o

def build():
    S = bpy.context.scene; fps = S.render.fps; col = bpy.data.collections.new('Spark and flame'); S.collection.children.link(col); f = flame_object(col, fps); s = burst_object(col); g = spark_object(col, fps); c = S.cursor.location; f.location = c; s.location = c + Vector((.0016, 0, .0033)); g.location = c + Vector((.00975, 0, -.0017)); return f, s

# ------------------------------------------------------------------------------------------------------------ demo scene
def demo(path):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    S = bpy.context.scene; S.render.fps = 24; S.frame_start, S.frame_end = 1, 120; S.unit_settings.length_unit = 'MILLIMETERS'; f, s = build(); f['playback'] = .55
    for fr, v in ((1, 0.), (10, 0.), (11, .38), (12, 1.05), (13, 1.12), (21, 1.), (106, 1.), (108, 0.), (120, 0.)): f['size'] = v; f.keyframe_insert('["size"]', frame=fr)      # lights together with the strike (its Start frame is 10), snuffed out at 106
    def metal(n, c, r): m = bpy.data.materials.new(n); m.node_tree or setattr(m, 'use_nodes', True); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Metallic'].default_value = 1; p.inputs['Roughness'].default_value = r; return m
    brass, dark = metal('Brass', (.80, .48, .16), .28), metal('Dark steel', (.30, .28, .25), .38)
    def cyl(n, r, z0, z1, m, x=0., rot=0., seg=96, smooth=True):
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r * .001, depth=(z1 - z0) * .001, location=(x * .001, 0, (z0 + z1) * .0005), rotation=(rot, 0, 0)); o = bpy.context.object; o.name = n; o.data.materials.append(m); b = o.modifiers.new('Bevel', 'BEVEL'); b.width = .00018; b.segments = 3; smooth and bpy.ops.object.shade_smooth_by_angle(angle=.6); return o
    cyl('Nozzle', .75, -1.6, 0, brass); cyl('Burner', 4.8, -4.4, -1.6, brass); cyl('Base', 30, -9, -4.4, brass, 4); w = cyl('Flint wheel', 4.2, -2, 2, dark, 9.8, math.pi / 2, 40, False); w.location.z = .0025
    S.world = bpy.data.worlds.new('Dark'); S.world.node_tree or setattr(S.world, 'use_nodes', True); S.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .011, .014, 1)
    for n, loc, e, sz in (('Soft key', (-.25, -.10, .28), .35, .12), ('Rim', (.20, .22, .16), .5, .08)): l = bpy.data.lights.new(n, 'AREA'); o = bpy.data.objects.new(n, l); S.collection.objects.link(o); o.location = loc; l.energy = e; l.size = sz; o.rotation_euler = (Vector((0, 0, .005)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    parts = bpy.data.collections.new('Metal parts'); S.collection.children.link(parts)                                 # the spikes stop at everything in this collection
    for n in ('Nozzle', 'Burner', 'Base', 'Flint wheel'): q = bpy.data.objects[n]; [u.objects.unlink(q) for u in list(q.users_collection)]; parts.objects.link(q)
    m = s.modifiers['Strike burst']; getattr(m.properties.inputs, [i for i in m.node_group.interface.items_tree if i.name == 'Metal'][0].identifier).value = parts
    for n, loc, k, r in (('Spark flash', (0., 0., 0.), 1., .0026), ('Spark flash front', (-.003, -.0095, .0025), .4, .003)):       # one lamp in the ball, one for the sparks on the viewer's side
        l = bpy.data.lights.new(n, 'POINT'); o = bpy.data.objects.new(n, l); s.users_collection[0].objects.link(o); o.parent = s; o.location = loc; l.color = (1., .70, .22); l.shadow_soft_size = r
        for fr, v in ((10, 0.), (11, .22), (12, .50), (13, .20), (14, .025), (15, 0.)): l.energy = v * k; l.keyframe_insert('energy', frame=fr)
        for u in l.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for q in u.keyframe_points: q.interpolation = 'CONSTANT'                                                    # on or off, nothing in between
    c = bpy.data.cameras.new('Camera'); o = bpy.data.objects.new('Camera', c); S.collection.objects.link(o); S.camera = o; c.lens = 85; c.clip_start = .005; o.location = (.012, -.180, .042); o.rotation_euler = (Vector((0, 0, .0095)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    S.render.engine = 'CYCLES'; S.cycles.samples = 128; S.cycles.use_denoising = True; S.cycles.device = 'GPU'; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.cycles.preview_samples = 24; S.cycles.use_preview_denoising = True; S.frame_set(60)
    for a in [a for sc in bpy.data.screens for a in sc.areas if a.type == 'VIEW_3D']: v = a.spaces.active; v.region_3d.view_perspective = 'CAMERA'; v.region_3d.view_location = (.005, 0, .001); v.region_3d.view_distance = .08; v.shading.type = 'RENDERED'; v.clip_start = .001
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print('saved', path)

if 'demo' in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else False: demo(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spark_and_flame_demo.blend'))
elif __name__ == '__main__': build()
