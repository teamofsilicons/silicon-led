"""A wide LED wall filling an 18:9 frame: the panel from agents.py, each pixel 2 x 2 round LEDs over a diffuser glow,
seen at an angle with a shallow focus, like the cube's close-up.

Run: /Applications/Blender.app/Contents/MacOS/Blender -b -P build_wall.py -- [--size 2880] [--samples 128] [--fstop .9] [--out name]
"""
import bpy, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default):
    return argv[argv.index('--' + name) + 1] if '--' + name in argv else default

SRC = os.path.join(HERE, arg('panel', 'wall-agents.png'))
P = int(arg('px', '32'))          # texels per panel pixel
PAD = 14                          # unlit panel around the art, so the wall runs on past the frame
WIDTH = int(arg('size', '2880'))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def _box(a, r, axis):
    r = int(r)
    if r < 1: return a
    a = np.moveaxis(a, axis, 0); n = a.shape[0]
    pad = np.zeros((r + 1,) + a.shape[1:], a.dtype); pad2 = np.zeros((r,) + a.shape[1:], a.dtype)
    c = np.cumsum(np.concatenate([pad, a, pad2]), axis=0)
    return np.moveaxis((c[2 * r + 1:2 * r + 1 + n] - c[:n]) / (2 * r + 1), 0, axis)

def _blur(a, r):
    for _ in range(3):
        a = _box(_box(a, r / 1.7, 0), r / 1.7, 1)
    return a

# --- the LED texture ------------------------------------------------------------
src = bpy.data.images.load(SRC); w, h = src.size
s = np.array(src.pixels[:], np.float32).reshape(h, w, 4)[..., :3]      # Blender rows run bottom up, as the texture does
s = np.pad(s, ((PAD, PAD), (PAD, PAD), (0, 0))); h, w = s.shape[:2]
g = h - 1 - (PAD + int(arg('ground', '33')))      # the ground line runs on under the whole wall
if int(arg('ground', '33')) >= 0: s[g, :] = s[g, PAD + 1]
lin = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
lit = (s.max(axis=2) > .12).astype(np.float32)
C = np.repeat(np.repeat(lin * lit[..., None], P, 0), P, 1)
M = np.repeat(np.repeat(lit, P, 0), P, 1)
q = P // 2
k = (np.arange(q) + .5 - q / 2) / q
dot = np.tile(((k[None, :] ** 2 + k[:, None] ** 2) <= .36 ** 2).astype(np.float32), (2, 2))
D = np.tile(dot, (h, w))
rng = np.random.default_rng(7)
vary = np.repeat(np.repeat(rng.uniform(.9, 1.05, (h * 2, w * 2)).astype(np.float32), q, 0), q, 1)   # every LED a little different
out = C * (D * vary)[..., None] * 4.5 + _blur(C, P * .5) * 1.3 + _blur(C, P * 2.8) * .8 + _blur(C, P * 9) * .3
out += ((1 - M) * D)[..., None] * float(arg('offdots', '.012'))          # the unlit grid, just visible
H_, W_ = out.shape[:2]
img = bpy.data.images.new('WallLED', W_, H_, alpha=False, float_buffer=True)
img.pixels.foreach_set(np.concatenate([out, np.ones((H_, W_, 1), np.float32)], axis=2).ravel())
img.pack()

# --- the wall: LEDs under a glossy black front ------------------------------------
WALL_W = 2.0 * w / (w - 2 * PAD)          # the art spans x in [-1, 1]
WALL_H = WALL_W * h / w
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
wall = bpy.context.active_object; wall.name = 'Wall'; wall.scale = (WALL_W, WALL_H, 1)
m = bpy.data.materials.new('LED'); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links; n.clear()
tex = n.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = float(arg('glow', '1.0'))
gl = n.new('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (.004, .004, .005, 1)
gl.inputs['Roughness'].default_value = .18; gl.inputs['Specular IOR Level'].default_value = .5
add = n.new('ShaderNodeAddShader'); o = n.new('ShaderNodeOutputMaterial')
l.new(tex.outputs['Color'], em.inputs['Color']); l.new(em.outputs[0], add.inputs[0]); l.new(gl.outputs[0], add.inputs[1])
l.new(add.outputs[0], o.inputs['Surface'])
wall.data.materials.append(m)

# a dark room; one soft strip above, caught faintly in the front's gloss along the top
world = bpy.data.worlds.new('Dark'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.01, .01, .012, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = .2
bpy.ops.mesh.primitive_plane_add(size=1, location=(-.6, -2.6, 1.6), rotation=(math.radians(-70), 0, 0))
strip = bpy.context.active_object; strip.scale = (6, .35, 1)
sm = bpy.data.materials.new('Strip'); sm.use_nodes = True
sm.node_tree.nodes.clear(); se = sm.node_tree.nodes.new('ShaderNodeEmission'); se.inputs['Strength'].default_value = float(arg('strip', '.6'))
so = sm.node_tree.nodes.new('ShaderNodeOutputMaterial'); sm.node_tree.links.new(se.outputs[0], so.inputs[0]); strip.data.materials.append(sm)
strip.visible_camera = False

# --- camera: from the right and a little low, the wall turning away to the left -------
cd = bpy.data.cameras.new('Cam'); cd.lens = float(arg('lens', '38'))
cam = bpy.data.objects.new('Cam', cd); scene.collection.objects.link(cam)
cam.location = tuple(float(v) for v in arg('cam', '.62,-1.48,-.12').split(','))
aim = bpy.data.objects.new('Aim', None); scene.collection.objects.link(aim)
aim.location = tuple(float(v) for v in arg('aim', '-.04,0,-.06').split(','))
tc = cam.constraints.new('TRACK_TO'); tc.target = aim; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
cd.dof.use_dof = True; cd.dof.focus_object = aim; cd.dof.aperture_fstop = float(arg('fstop', '.9'))
if '--ortho' in argv:   # straight on, framed exactly on the panel: the image is the panel, edge to edge
    rw, rh = (int(v) for v in arg('res', '2880x1440').split('x'))
    art_h = 2.0 * (h - 2 * PAD) / (w - 2 * PAD)
    cd.type = 'ORTHO'; cd.ortho_scale = 2.0 if rw >= rh else art_h   # Blender fits the scale to the longer side; cd.dof.use_dof = False
    cam.location = (0, -3, 0); aim.location = (0, 0, 0)
scene.camera = cam

scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup skipped:', e)
scene.cycles.samples = int(arg('samples', '128')); scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = (int(v) for v in arg('res', f'{WIDTH}x{WIDTH // 2}').split('x'))
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.exposure = float(arg('exposure', '-0.4'))
try:
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.render.filepath = os.path.join(HERE, arg('out', 'wall') + '.png')
bpy.ops.render.render(write_still=True)
print('RENDERED', scene.render.filepath)
