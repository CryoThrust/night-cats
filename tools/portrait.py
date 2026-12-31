import bpy, math, os, sys, random
from math import sin, cos, pi, sqrt
from mathutils import Vector

# Render via Blender in background mode. Never clear an open user scene.
if not bpy.app.background:
    raise RuntimeError("Use Blender --background --factory-startup")
A = sys.argv[sys.argv.index("--") + 1 :]
assert A[0] in ["night", "berry"]
theme = A[0]
night = theme == "night"
size = int(A[1])
samples = int(A[2])
start = int(A[3])
end = int(A[4])
C = bpy.context
S = C.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
S.render.engine = "CYCLES"
S.cycles.samples = samples
S.cycles.use_denoising = True
S.cycles.max_bounces = 4
S.cycles.diffuse_bounces = 2
S.cycles.adaptive_threshold = 0.025
S.render.resolution_x = S.render.resolution_y = size
S.render.resolution_percentage = 100
S.render.film_transparent = True
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = 0.3
prefs = C.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    S.cycles.device = "GPU"
except:
    pass


def rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)


def mat(c, rough=0.55, fluff=0, bump=0, shine=0):
    m = bpy.data.materials.new(name=c)
    m.use_nodes = True
    ns = m.node_tree.nodes
    L = m.node_tree.links
    B = ns.get("Principled BSDF")
    B.inputs["Base Color"].default_value = rgb(c)
    B.inputs["Roughness"].default_value = rough
    B.inputs["Sheen Weight"].default_value = fluff
    if bump:
        tex = ns.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump
        tex.inputs["Detail"].default_value = 2.8
        tex.inputs["Roughness"].default_value = 0.7
        n = ns.new("ShaderNodeBump")
        n.inputs["Strength"].default_value = 0.38
        n.inputs["Distance"].default_value = 0.018
        L.new(tex.outputs["Fac"], n.inputs["Height"])
        L.new(n.outputs[0], B.inputs["Normal"])
    if shine:
        B.inputs["Emission Color"].default_value = rgb(c)
        B.inputs["Emission Strength"].default_value = shine
    return m


def setcolor(m, c):
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = rgb(c)


def finish(o, m):
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def ball(x, y, z, a, b, d, m, ang=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=(x, y, z))
    o = C.object
    o.scale = (a, b, d)
    o.rotation_euler[2] = ang
    return finish(o, m)


def cushion(x, y, z, a, b, d, m, r):
    bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, z))
    o = C.object
    o.scale = (a, b, d)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    md = o.modifiers.new("hand rolled", "BEVEL")
    md.width = r
    md.segments = 10
    md.harden_normals = True
    o.modifiers.new("soft edges", "WEIGHTED_NORMAL")
    return finish(o, m)


def cord(points, r, m, loop=False):
    cu = bpy.data.curves.new("yarn", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.resolution_u = 12
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for pt, co in zip(sp.bezier_points, points):
        pt.co = co
        pt.handle_left_type = "AUTO"
        pt.handle_right_type = "AUTO"
    sp.use_cyclic_u = loop
    o = bpy.data.objects.new("thread", cu)
    C.collection.objects.link(o)
    cu.materials.append(m)
    if not loop:
        for p in [points[0], points[-1]]:
            ball(*p, r, r, r, m)
    return o


def cookie(x, y, z, xy, d, r, m):
    n = len(xy)
    V = [(a, b, h) for h in (-d, d) for a, b in xy]
    F = [list(reversed(range(n))), list(range(n, 2 * n))] + [
        (i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)
    ]
    me = bpy.data.meshes.new("cut")
    me.from_pydata(V, [], F)
    me.update()
    o = bpy.data.objects.new("cut", me)
    C.collection.objects.link(o)
    o.location = (x, y, z)
    o.data.materials.append(m)
    md = o.modifiers.new("tumbled", "BEVEL")
    md.width = r
    md.segments = 8
    md.use_clamp_overlap = False
    md.harden_normals = True
    o.modifiers.new("soft", "WEIGHTED_NORMAL")
    return o


def star(x, y, z, w, m, rot=0.18):
    pts = []
    for i in range(10):
        t = pi / 2 + i * pi / 5 + rot
        rr = w * (1 if i % 2 == 0 else 0.61)
        pts.append((rr * cos(t), rr * sin(t)))
    return cookie(x, y, z, pts, 0.24 * w, 0.21 * w, m)


def light(loc, power, sz, col, at=(0, 0, 0)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    ob = C.object
    ob.data.energy = power
    ob.data.color = rgb(col)[:3]
    ob.data.shape = "DISK"
    ob.data.size = sz
    ob.rotation_euler = (Vector(at) - ob.location).to_track_quat("-Z", "Y").to_euler()


S.world.use_nodes = True
bg = S.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = rgb("e6daff" if night else "fff3ee")
bg.inputs[1].default_value = 0.32
bpy.ops.object.camera_add(location=(0, 0, 11))
S.camera = C.object
S.camera.data.type = "ORTHO"
S.camera.data.ortho_scale = 4.45
light((-3.4, 4.6, 5.2), 520, 4, "ffdfa2" if night else "ffe8d4")
light((4, 2.1, 2.3), 280, 3, "b5baff" if night else "ffcdcb")
light((-0.5, -3.2, 4.3), 90, 4, "ffc7b2")
light((-2, 2, -0.4), 240, 2.5, "ffb872")
fur = mat("f8b964", 0.77, 0.17, 140)
mark = mat("cc653a", 0.82, 0.1, 85)
cream = mat("fff0cd", 0.74, 0.15, 105)
pink = mat("ff9087", 0.7, 0.08, 85)
cheek = mat("f68378", 0.8, 0.1, 90)
ink = mat("361b2c", 0.46)
eye = mat("291526", 0.16)
nose = mat("8f3b48", 0.43)
white = mat("fff8dc", 0.28, shine=0.36)
gold = mat("ffb32b", 0.39, shine=0.32)
yellow = mat("ffdc76", 0.45, shine=0.27)
seam = mat("ffdfb6", 0.66, 0.05)
jacket = mat("7564bd" if night else "ee536e", 0.72, 0.22, 100)
edge = mat("b7a4f5" if night else "ff9a98", 0.76, 0.26, 112)
pillow = mat("f4b89d" if night else "ffe1b4", 0.82, 0.27, 90)
wall = mat("3f3269" if night else "ffbbaa", 0.64, 0.1, 75)
rim = mat("a87577" if night else "f78777", 0.47, 0.06, 92)
line = mat("98565a")
leaf = mat("46a273", 0.6, 0.1, 85)
# Upholstered alcove, pillow piping and cat-shaped blanket.
cushion(0, 0, -0.72, 2.08, 2.08, 0.46, rim, 0.44)
cushion(0, 0, -0.44, 1.97, 1.97, 0.4, wall, 0.38)
ball(0, -0.14, 0.01, 1.91, 1.57, 0.54, pillow)
for i in range(4):
    x = (-1 if i < 2 else 1) * (1.70 if i % 2 else 1.12)
    y = 1.64 if i % 2 else 1.805
    if night:
        star(x, y, 0.09, 0.12 if i % 2 else 0.07, yellow, 0.25)
    else:
        ball(x, y, 0.1, 0.075, 0.075, 0.05, cream)
# Sculpt the ears with rounded triangular outlines.
for side in [-1, 1]:
    for x, y, z, w, h, r, m in [
        (1.03, 0.99, 0.62, 0.54, 0.73, 0.21, fur),
        (1.07, 0.99, 0.88, 0.32, 0.45, 0.12, pink),
    ]:
        pts = [(-w, -h * 0.59), (w, -h * 0.59), (side * w * 0.51, h)]
        cookie(x * side, y, z, pts, 0.26 if m == fur else 0.14, r, m)
# Head and curved markings follow an ellipsoid.
cy = 0.22
cz = 0.68
rx = 1.57
ry = 1.24
rz = 0.92
ball(0, cy, cz, rx, ry, rz, fur)


def z(x, y):
    return cz + rz * sqrt(max(0, 1 - (x / rx) ** 2 - ((y - cy) / ry) ** 2))


outer = []
for i in [-1, 0, 1]:
    before = set(S.objects)
    pts = [
        (i * x, y, z(i * x, y) - 0.065)
        for x, y in [
            (0.34, 1.385 - abs(i) * 0.04),
            (0.33, 1.28 - abs(i) * 0.035),
            (0.32, 1.12),
            (0.28, 0.92 + abs(i) * 0.085),
        ]
    ]
    cord(pts, 0.119, mark)
    if i:
        outer.extend(set(S.objects) - before)
for s in [-1, 1]:
    for row in [0, 1]:
        pts = [
            (s * x, y, z(s * x, y) - 0.04)
            for x, y in [
                (1.49, 0.42 - row * 0.24),
                (1.4, 0.4 - row * 0.24),
                (1.29, 0.36 - row * 0.24),
            ]
        ]
        cord(pts, 0.082, mark)
    ball(
        s * 0.88, -0.019, z(0.88, 0) - 0.015, 0.257, 0.134, 0.061, cheek, -s * 0.14
    ).rotation_euler[1] = s * 0.38
    for j in [-1, 0, 1]:
        x = s * 0.88 + j * 0.072
        cord(
            [
                (x - 0.014, -0.051, z(x, -0.05) + 0.047),
                (x + 0.013, 0.008, z(x, 0) + 0.05),
            ],
            0.012,
            pink,
        )
    ball(s * 0.173, -0.19, 1.529, 0.307, 0.239, 0.126, cream)
    for k in range(2):
        cord(
            [
                (s * 1.1, -0.16 - k * 0.107, 1.34),
                (s * 1.39, -0.125 - k * 0.16, 1.22),
                (s * 1.62, -0.12 - k * 0.245, 1.04),
            ],
            0.022,
            line,
        )
    cord(
        [(0, -0.177, 1.681), (s * 0.089, -0.248, 1.669), (s * 0.196, -0.215, 1.65)],
        0.028,
        ink,
    )
cookie(
    0, -0.125, 1.682, [(0, -0.085), (0.136, 0.068), (-0.136, 0.068)], 0.062, 0.052, nose
)
ball(-0.035, -0.089, 1.747, 0.025, 0.012, 0.009, white)
# Padded duvet with two seams, embroidered motif and toes.
cushion(0, -1.292, 0.75, 1.92, 0.677, 0.53, jacket, 0.45)
cord(
    [
        (-1.78, -0.79, 1.18),
        (-1.32, -0.699, 1.28),
        (0, -0.77, 1.31),
        (1.32, -0.699, 1.28),
        (1.78, -0.79, 1.18),
    ],
    0.166,
    edge,
)
for i in range(23):
    x = (i - 11) * 0.148
    y = -1.06 + 0.055 * abs(x)
    cord([(x - 0.038, y, 1.298), (x + 0.038, y, 1.298)], 0.014, seam)
paws = {}
for s in [-1, 1]:
    before = set(S.objects)
    ball(0.91 * s, -0.669, 1.487, 0.35, 0.29, 0.21, cream, s * 0.17)
    for j in [-1, 1]:
        x = 0.91 * s + 0.09 * j
        cord(
            [(x, -0.911, 1.597), (x, -0.859, 1.64), (x, -0.81, 1.667)],
            0.013,
            mat("df9a75"),
        )
    paws[s] = set(S.objects) - before
    for j in [0, 1, 2]:
        x = s * (0.61 + j * 0.37)
        y = -1.41 + (j % 2) * 0.12
        if j != 1:
            star(x, y, 1.308, 0.123, edge, j + 0.14)
        else:
            ball(x, y, 1.31, 0.042, 0.042, 0.035, seam)
if night:
    star(0, -1.426, 1.36, 0.34, yellow, -0.08)
    for s in [-1, 1]:
        ball(0.075 * s, -1.415, 1.448, 0.021, 0.031, 0.017, ink)
    for x, y, w in [(-1.38, 1.36, 0.255), (-0.855, 1.57, 0.107)]:
        star(x, y, 1.08, w, gold, 0.23)
else:

    def berry(x, y, zz, w):
        red = mat("fb3e50", 0.43, 0.04, 74)
        ball(x, y, zz, w, w * 1.06, 0.16, red)
        for i in range(3):
            ball(
                x + (i - 1) * 0.103,
                y + w * 0.93,
                zz + 0.125,
                0.118,
                0.055,
                0.041,
                leaf,
                (1 - i) * 0.61,
            )
        for i in range(5):
            t = 2 * pi * i / 5
            ball(
                x + w * 0.54 * sin(t),
                y + w * 0.47 * cos(t),
                zz + 0.143,
                0.016,
                0.028,
                0.013,
                yellow,
                -t,
            )

    berry(0, -1.46, 1.38, 0.242)
    berry(-1.27, 1.24, 1.18, 0.266)
# Swap expression and fabric colours without changing the camera.
closed = {}
opened = {}
for s in [-1, 1]:
    before = set(S.objects)
    cord(
        [
            (s * x, y, z(x, y) + 0.017)
            for x, y in [
                (0.384, 0.305),
                (0.45, 0.225),
                (0.574, 0.188),
                (0.70, 0.224),
                (0.79, 0.312),
            ]
        ],
        0.048,
        ink,
    )
    closed[s] = set(S.objects) - before
    before = set(S.objects)
    x = s * 0.575
    ball(x, 0.295, z(x, 0.295), 0.219, 0.269, 0.127, eye).rotation_euler[1] = 0.16 * s
    ball(x - 0.058, 0.395, z(x, 0.295) + 0.113, 0.069, 0.079, 0.031, white)
    ball(x + 0.071, 0.245, z(x, 0.295) + 0.122, 0.027, 0.027, 0.016, white)
    opened[s] = set(S.objects) - before
# Interchangeable details use the same camera and key light as the base portrait.
variants = {}
before = set(S.objects)
for s in [-1, 1]:
    cord(
        [
            (0.56 * s + 0.358 * cos(t * pi / 6), 0.30 + 0.351 * sin(t * pi / 6), 1.731)
            for t in range(12)
        ],
        0.053,
        ink,
        True,
    )
cord([(-0.2, 0.33, 1.729), (0, 0.385, 1.73), (0.2, 0.33, 1.729)], 0.041, ink)
variants["glasses"] = set(S.objects) - before
before = set(S.objects)
ball(0, -0.337, 1.642, 0.129, 0.167, 0.053, nose)
ball(0, -0.368, 1.701, 0.104, 0.132, 0.033, mat("ff5465", 0.47))
variants["tongue"] = set(S.objects) - before
before = set(S.objects)
for s in [-1, 1]:
    ball(0.235 * s, 1.163, 1.512, 0.262, 0.203, 0.115, mat("e73d61", 0.56), s * 0.33)
ball(0, 1.157, 1.603, 0.142, 0.136, 0.08, gold)
variants["bow"] = set(S.objects) - before
before = set(S.objects)
cushion(0, 0.305, 1.65, 1.002, 0.372, 0.134, mat("535398"), 0.13)
for s in [-1, 1]:
    star(0.525 * s, 0.285, 1.786, 0.225, yellow)
variants["mask"] = set(S.objects) - before
before = set(S.objects)
ball(0, -0.334, 1.672, 0.156, 0.162, 0.06, ink)
variants["yawn"] = set(S.objects) - before
colors = (
    [
        ["f6b15a", "cd683d", "7862b6", "b4a0ed"],
        ["fff1d0", "dda583", "368b9e", "8bd4d1"],
        ["a3b2cb", "5c5b88", "d25d73", "ff9a9a"],
    ]
    if night
    else [
        ["fff1d1", "eaaa77", "e6677b", "ffada3"],
        ["ffb668", "d76e48", "60bfa6", "a2ddbd"],
        ["f5c4b1", "b2786f", "ea9373", "ffbe80"],
    ]
)
poses = [
    "sleep",
    "awake",
    "left",
    "right",
    "glasses",
    "mask",
    "stripe",
    "hidden",
    "tongue",
    "bow",
    "paw",
    "yawn",
]
for i in range(start, end):
    pose = poses[i // 3]
    color = i % 3
    for s in [-1, 1]:
        up = pose in ("awake", "glasses") or pose == ("left" if s < 0 else "right")
        for o in closed[s]:
            o.hide_render = up
        for o in opened[s]:
            o.hide_render = not up
        for o in paws[s]:
            o.hide_render = pose == "hidden" or (pose == "paw" and s > 0)
    for o in outer:
        o.hide_render = pose == "stripe"
    for name, group in variants.items():
        for o in group:
            o.hide_render = pose != name
    for m, h in zip([fur, mark, jacket, edge], colors[color]):
        setcolor(m, h)
    S.render.filepath = os.path.join(os.getcwd(), "art", theme, f"{pose}-{color}.png")
    bpy.ops.render.render(write_still=True)
