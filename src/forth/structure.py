"""The Forth Bridge, interpreted from W. Westhofen's 1890 Engineering supplement.

Reference chapters: General Description of the Structure; The Members forming the
Cantilevers; The Circular Granite Piers. Set dimensions are in metres. The six
principal bay divisions and intermediate bottom-chord elevations are reconstructed;
the surveyed principal lengths, tower batter and endpost dimensions are retained.
The visibility keys compress a series of erection states into eight dozen frames.
"""

from math import cos, pi, sin
from random import Random

import bpy
from mathutils import Vector

FT = 0.3048
ARM = 680 * FT
SUSPENDED = 350 * FT
INNER_HALF = 130 * FT
OUTER_HALF = 72.5 * FT
SIDE = 2 * ARM + SUSPENDED + INNER_HALF + OUTER_HALF
END = SIDE + OUTER_HALF + ARM
TRACK = 48.0
BASE = 7.85
CROWN = BASE + 330 * FT
TIP = 46.8
BAY = (0.0, 0.224, 0.426, 0.604, 0.758, 0.889, 1.0)
(
    RED,
    DARK,
    EDGE,
    RAIL,
    WALK,
    BLACK,
    STONE,
    STONE2,
    STONE3,
    CAP,
    RUST,
    LAP,
    RECESS,
    TREAD,
) = range(14)


def material(name, color, rough=0.68, metal=0.0, alternate=None, grain=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Base Color"].default_value = (*color, 1)
    if alternate:
        uv = tree.nodes.new("ShaderNodeTexCoord")
        uv.location = (-740, 60)
        patch = tree.nodes.new("ShaderNodeTexNoise")
        patch.location = (-540, 60)
        patch.inputs["Scale"].default_value = grain
        patch.inputs["Detail"].default_value = 3.0
        tree.links.new(uv.outputs["Object"], patch.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-290, 60)
        ramp.color_ramp.elements[0].position = 0.19
        ramp.color_ramp.elements[0].color = (*alternate, 1.0)
        ramp.color_ramp.elements[1].position = 0.79
        ramp.color_ramp.elements[1].color = (*color, 1.0)
        tree.links.new(patch.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
    return m


def palette():
    return [
        material(
            "Forth Bridge · iron-oxide topcoat",
            (0.39, 0.090, 0.042),
            0.59,
            0.22,
            (0.20, 0.031, 0.018),
            0.36,
        ),
        material(
            "Forth Bridge · sheltered red oxide",
            (0.22, 0.046, 0.024),
            0.69,
            0.19,
            (0.115, 0.020, 0.014),
            0.46,
        ),
        material(
            "Forth Bridge · exposed flange edges",
            (0.43, 0.103, 0.050),
            0.61,
            0.24,
            (0.29, 0.051, 0.022),
            0.51,
        ),
        material("Forth Bridge · polished rail heads", (0.30, 0.31, 0.285), 0.30, 0.76),
        material(
            "Forth Bridge · permanent way and walkways",
            (0.088, 0.070, 0.052),
            0.84,
            0.08,
        ),
        material("Forth Bridge · bedplate steel", (0.054, 0.055, 0.050), 0.63, 0.52),
        material(
            "Forth Bridge · pier granite",
            (0.31, 0.278, 0.227),
            0.87,
            0,
            (0.156, 0.144, 0.119),
            1.9,
        ),
        material(
            "Forth Bridge · pink granite courses",
            (0.342, 0.286, 0.244),
            0.88,
            0,
            (0.22, 0.185, 0.157),
            2.0,
        ),
        material(
            "Forth Bridge · grey granite courses",
            (0.28, 0.265, 0.235),
            0.91,
            0,
            (0.159, 0.153, 0.138),
            1.4,
        ),
        material(
            "Forth Bridge · cut masonry coping",
            (0.387, 0.355, 0.295),
            0.81,
            0,
            (0.265, 0.249, 0.214),
            1.2,
        ),
        material("Forth Bridge · rail web oxide", (0.145, 0.078, 0.043), 0.78, 0.25),
        material(
            "Forth Bridge · dark oxide on lap plates",
            (0.272, 0.055, 0.027),
            0.64,
            0.24,
            (0.160, 0.027, 0.015),
            0.48,
        ),
        material(
            "Forth Bridge · sheltered plate join",
            (0.156, 0.031, 0.018),
            0.79,
            0.15,
            (0.099, 0.019, 0.012),
            0.64,
        ),
        material(
            "Forth Bridge · worn buckle-plate tops",
            (0.148, 0.120, 0.092),
            0.58,
            0.44,
            (0.090, 0.082, 0.068),
            1.6,
        ),
    ]


class Batch:
    """One editable mesh per erection group; shares a small material palette."""

    def __init__(self):
        self.v = []
        self.faces = []
        self.mats = []
        self.soft = []

    def add(self, verts, faces, material, smooth=False):
        off = len(self.v)
        self.v.extend(verts)
        self.faces.extend(tuple(off + i for i in f) for f in faces)
        self.mats.extend([material] * len(faces))
        self.soft.extend([smooth] * len(faces))

    def emit(self, collection, name, pal, erect=None):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.faces, shade_flat=False)
        me.materials.clear()
        used = sorted(set(self.mats))
        for i in used:
            me.materials.append(pal[i])
        table = {m: i for i, m in enumerate(used)}
        me.polygons.foreach_set("material_index", [table[m] for m in self.mats])
        me.polygons.foreach_set("use_smooth", self.soft)
        me.update()
        ob = bpy.data.objects.new(name, me)
        collection.objects.link(ob)
        if erect is not None:
            ob["Erection frame"] = int(erect)
            for f, hide in (
                (1, False),
                (56, False),
                (57, True),
                (erect - 1, True),
                (erect, False),
            ):
                visibility_key(ob, hide, f)
        return ob


def visibility_key(obj, hidden, frame):
    for prop in ("hide_render", "hide_viewport"):
        setattr(obj, prop, hidden)
        obj.keyframe_insert(prop, frame=frame)


def basis(a, b):
    a, b = Vector(a), Vector(b)
    z = b - a
    length = z.length
    if length < 0.0001:
        return None
    z /= length
    ref = Vector((0, 1, 0)) if abs(z.y) < 0.92 else Vector((1, 0, 0))
    u = (ref - z * ref.dot(z)).normalized()
    v = z.cross(u).normalized()
    return a, b, u, v, length


def member(g, a, b, w, h=None, mat=RED):
    axes = basis(a, b)
    if axes is None:
        return
    p, q, u, v, _ = axes
    u *= w / 2
    v *= (h or w) / 2
    corners = (-u - v, u - v, u + v, -u + v)
    g.add(
        [tuple(end + d) for end in (p, q) for d in corners],
        [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        mat,
    )


def tube(g, a, b, r, r2=None, mat=RED, n=16):
    axes = basis(a, b)
    if axes is None:
        return
    p, q, u, v, _ = axes
    r2 = r if r2 is None else r2
    unit = [u * cos(2 * pi * i / n) + v * sin(2 * pi * i / n) for i in range(n)]
    start = len(g.v)
    g.v.extend(
        tuple(end + d * radius) for end, radius in ((p, r), (q, r2)) for d in unit
    )
    g.faces.extend(
        (start + i, start + (i + 1) % n, start + n + (i + 1) % n, start + n + i)
        for i in range(n)
    )
    g.faces.extend(
        [
            tuple(start + i for i in reversed(range(n))),
            tuple(start + n + i for i in range(n)),
        ]
    )
    g.mats.extend([mat] * (n + 2))
    g.soft.extend([True] * n + [False, False])


def shell(g, a, b, r0, r1, seams=True):
    close = (
        abs((a[0] + b[0]) / 2) < 109 and max(a[2], b[2]) > 35 and min(a[2], b[2]) < 89
    )
    tube(g, a, b, r0, r1, n=48 if close else 24)
    if not seams:
        return
    p, q, u, v, length = basis(a, b)
    vec = (q - p).normalized()
    if close:
        plated_strut(g, p, q, u, v, length, r0, r1)
        return
    count = max(1, round(length / 3.05))
    for j in range(1, count):
        f = j / count
        c = p.lerp(q, f)
        r = r0 + (r1 - r0) * f
        tube(g, c - vec * 0.049, c + vec * 0.049, r + 0.023, mat=LAP, n=24)
    # The raised longitudinal plies are visible closer to the lower chord.
    for i in range(5):
        d = u * cos(2 * pi * i / 5) + v * sin(2 * pi * i / 5)
        member(g, p + d * r0, q + d * r1, 0.056, 0.047, EDGE)


def plated_strut(g, p, q, u, v, length, r0, r1):
    """Curved shell plates with staggered ends and raised, flush-fitting lap strips."""
    axis = (q - p) / length
    sectors = 8
    arc = 2 * pi / sectors

    def point(s, angle, lift):
        d = u * cos(angle) + v * sin(angle)
        return p + axis * s + d * (r0 + (r1 - r0) * s / length + lift)

    def strip(along0, along1, angle0, angle1, lift, mat, steps):
        ring = [angle0 + (angle1 - angle0) * j / steps for j in range(steps + 1)]
        vs = [tuple(point(s, theta, lift)) for s in (along0, along1) for theta in ring]
        n = len(ring)
        g.add(vs, [(i, i + 1, n + i + 1, n + i) for i in range(steps)], mat, True)

    for i in range(sectors):
        a0 = i * arc
        a1 = a0 + arc
        # Plate-end seams break joint around the circumference; they do not form complete hoops.
        step = 10 * FT
        cut = step * (0.42 if i % 2 else 1.0)
        edges = [0.0]
        while cut < length - 0.18:
            edges.append(cut)
            cut += step
        edges.append(length)
        for j, (s0, s1) in enumerate(zip(edges, edges[1:])):
            if s1 - s0 < 0.13:
                continue
            plate = RED if (j + 2 * i) % 5 else LAP
            strip(s0 + 0.015, s1 - 0.015, a0 + 0.006, a1 - 0.006, 0.012, plate, 6)
            if j:
                strip(s0 - 0.145, s0 + 0.145, a0 + 0.006, a1 - 0.006, 0.025, RECESS, 6)
                strip(s0 - 0.105, s0 + 0.105, a0 + 0.004, a1 - 0.004, 0.043, LAP, 6)
                count = max(4, round(arc * r0 / 0.17))
                for k in range(count):
                    theta = a0 + arc * (k + 0.5) / count
                    direction = u * cos(theta) + v * sin(theta)
                    for along in (s0 - 0.063, s0 + 0.063):
                        boss(g, point(along, theta, 0.041), direction, 0.060, EDGE, 6)
        # Rolled plate edges stand proud over a narrow, sheltered, darker joint.
        width = 0.080 / r0
        strip(0, length, a0 - width * 1.48, a0 + width * 1.48, 0.026, RECESS, 3)
        strip(0, length, a0 - width, a0 + width, 0.044, LAP, 3)
        count = max(1, round(length / 0.199))
        direction = u * cos(a0) + v * sin(a0)
        for k in range(count):
            s = (k + 0.5) * length / count
            boss(g, point(s, a0, 0.043), direction, 0.061, EDGE, 6)


def lattice(g, a, b, w, h=None, flange=0.18, web=0.105, pitch=None, mat=RED):
    axes = basis(a, b)
    if axes is None:
        return
    p, q, u, v, length = axes
    h = h or w
    sides = (
        -u * w / 2 - v * h / 2,
        u * w / 2 - v * h / 2,
        u * w / 2 + v * h / 2,
        -u * w / 2 + v * h / 2,
    )
    for os in sides:
        member(g, p + os, q + os, flange, flange * 1.16, mat)
    cells = max(1, round(length / (pitch or 1.65 * w)))
    for i in range(cells):
        left = p.lerp(q, i / cells)
        right = p.lerp(q, (i + 1) / cells)
        for j in range(4):
            k = (j + 1) % 4
            if (i + j) % 2:
                member(g, left + sides[k], right + sides[j], web, web * 0.78, mat)
            else:
                member(g, left + sides[j], right + sides[k], web, web * 0.78, mat)
            if j in (1, 3) and w >= 1.4:
                if (i + j) % 2:
                    member(
                        g,
                        left + sides[j],
                        right + sides[k],
                        web * 0.77,
                        web * 0.64,
                        DARK,
                    )
                else:
                    member(
                        g,
                        left + sides[k],
                        right + sides[j],
                        web * 0.77,
                        web * 0.64,
                        DARK,
                    )


def panel(g, points, thick, mat=RED):
    points = [Vector(p) for p in points]
    norm = (points[1] - points[0]).cross(points[2] - points[0]).normalized() * thick / 2
    n = len(points)
    g.add(
        [tuple(p + norm * s) for s in (-1, 1) for p in points],
        [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
        mat,
    )


def boss(g, center, normal, d=0.17, mat=EDGE, n=7):
    p = Vector(center)
    N = Vector(normal).normalized()
    u = N.orthogonal().normalized()
    v = N.cross(u)
    ring = [
        p + d * 0.5 * (u * cos(2 * pi * j / n) + v * sin(2 * pi * j / n))
        for j in range(n)
    ]
    verts = [tuple(p) for p in ring] + [tuple(p + N * d * 0.38)]
    g.add(verts, [(i, (i + 1) % n, n) for i in range(n)], mat, True)


def cheek(g, c, scale, side):
    x, y, z = c
    outline = [
        (-1.12, -0.31),
        (-0.73, -0.83),
        (0.38, -0.87),
        (1.07, -0.26),
        (0.84, 0.47),
        (0.22, 0.92),
        (-0.44, 0.83),
        (-1.06, 0.31),
    ]
    y += side * 0.27 * scale
    panel(g, [(x + a * scale, y, z + b * scale) for a, b in outline], 0.15 * scale, RED)
    for j in range(8):
        a, b = outline[j]
        c, d = outline[(j + 1) % 8]
        for t in (0.18, 0.49, 0.79):
            X = x + ((1 - t) * a + t * c) * scale * 0.80
            Z = z + ((1 - t) * b + t * d) * scale * 0.80
            boss(
                g,
                (X, y + side * 0.076 * scale, Z),
                (0, side, 0),
                min(0.19, 0.096 * scale),
            )


def pier(g, x, y, short_foundation=False):
    rng = Random(round(100 * x + 10 * y))
    base = (-7 if short_foundation else -18) * FT
    shoulder = (12 + 8 / 12) * FT
    radius = (45 if short_foundation else 49) * FT / 2
    foot_radius = radius + (shoulder - base) / 10.5
    tube(
        g, (x, y, base), (x, y, shoulder), foot_radius - 0.14, radius - 0.14, STONE, 36
    )
    count = 12 if short_foundation else 19
    weights = [21 - 5 * j / (count - 1) for j in range(count)]
    z = base
    for row, weight in enumerate(weights):
        bottom = z
        z += (shoulder - base) * weight / sum(weights)
        low = radius + (shoulder - bottom) / 10.5
        high = radius + (shoulder - z) / 10.5
        for j in range(24):
            step = 2 * pi / 24
            angle = (j + 0.5 * (row % 2)) * step
            verts = []
            for level, R in ((bottom, low), (z - 0.018, high)):
                for a in (angle + 0.0009, angle + step - 0.0009):
                    verts.extend(
                        (
                            (x + (R - 0.13) * cos(a), y + (R - 0.13) * sin(a), level),
                            (x + R * cos(a), y + R * sin(a), level),
                        )
                    )
            g.add(
                verts,
                [(1, 3, 7, 5), (0, 1, 5, 4), (3, 2, 6, 7), (4, 5, 7, 6)],
                rng.choice((STONE, STONE, STONE2, STONE3)),
            )
    top = 18 * FT
    neck = shoulder + 19 * 0.0254
    tube(g, (x, y, shoulder), (x, y, neck), radius + 0.10, radius + 0.06, CAP, 48)
    tube(g, (x, y, neck), (x, y, top - 0.16), radius + 0.28, radius + 0.28, CAP, 48)
    tube(g, (x, y, top - 0.16), (x, y, top), radius + 0.28, radius + 0.11, CAP, 48)


def chordpoint(cx, direction, half, frac, side, top):
    x = cx + direction * (half + ARM * frac)
    lo = BASE + (TIP - BASE) * (1 - (1 - frac) ** 2.34)
    hi = CROWN + (TIP + 34 * FT - CROWN) * frac
    # Bottom axes converge on straight plan lines, with the common transverse batter.
    ylo = (60 + (16.0833 - 60) * frac) * FT
    yhi = (16.5 + (11 - 16.5) * frac) * FT
    return Vector((x, side * (yhi if top else ylo), hi if top else lo))


def at(v, w, t):
    return Vector(v).lerp(Vector(w), t)


def railbed(g, x1, x2, kind="inside"):
    if x1 > x2:
        x1, x2 = x2, x1
    photographed = x1 < 110 and x2 > -110
    # The permanent way was laid in longitudinal steel troughs and closed by buckle plates.
    member(g, (x1, 0, 47.40), (x2, 0, 47.40), 9.0, 0.24, DARK)
    for yc in (-2.1, 2.1):
        for y in (yc - 0.7175, yc + 0.7175):
            member(g, (x1, y, 47.60), (x2, y, 47.60), 0.43, 0.19, WALK)
            member(g, (x1, y, 47.78), (x2, y, 47.78), 0.095, 0.24, RUST)
            member(g, (x1, y, 47.958), (x2, y, 47.958), 0.112, 0.084, RAIL)
            if photographed:
                member(g, (x1, y, 47.693), (x2, y, 47.693), 0.221, 0.034, RUST)
                count = max(1, round((x2 - x1) / 0.98))
                for i in range(count):
                    x = x1 + (i + 0.5) * (x2 - x1) / count
                    member(
                        g,
                        (x - 0.065, y, 47.699),
                        (x + 0.065, y, 47.699),
                        0.333,
                        0.040,
                        BLACK,
                    )
                    for sign in (-1, 1):
                        boss(
                            g, (x, y + sign * 0.142, 47.724), (0, 0, 1), 0.043, RAIL, 6
                        )
    for sign in (-1, 1):
        y = sign * 4.48
        member(g, (x1, y, 48.94), (x2, y, 48.94), 0.089, 0.09, EDGE)
        member(g, (x1, y, 48.16), (x2, y, 48.16), 0.065, 0.07, RED)
        member(g, (x1, sign * 3.97, 47.5), (x2, sign * 3.97, 47.5), 1.08, 0.13, WALK)
        if photographed:
            # Shallow buckled footplates, set between the bearings of the footpath brackets.
            count = max(1, round((x2 - x1) / 1.68))
            for i in range(count):
                xa = x1 + (i + 0.012) * (x2 - x1) / count
                xb = x1 + (i + 0.988) * (x2 - x1) / count
                c = (xa + xb) / 2
                walk_y = sign * 3.99
                rim = [
                    (xa, walk_y - 0.51, 47.577),
                    (xb, walk_y - 0.51, 47.577),
                    (xb, walk_y + 0.51, 47.577),
                    (xa, walk_y + 0.51, 47.577),
                ]
                top = [
                    (c + (x - c) * 0.78, walk_y + (y - walk_y) * 0.68, z + 0.033)
                    for x, y, z in rim
                ]
                g.add(
                    rim + top,
                    [
                        (0, 1, 5, 4),
                        (1, 2, 6, 5),
                        (2, 3, 7, 6),
                        (3, 0, 4, 7),
                        (4, 5, 6, 7),
                    ],
                    TREAD,
                )
                for x, y, z in rim:
                    boss(
                        g,
                        (
                            x + 0.048 * (1 if x < c else -1),
                            y + 0.042 * (1 if y < walk_y else -1),
                            z + 0.002,
                        ),
                        (0, 0, 1),
                        0.042,
                        BLACK,
                        6,
                    )
        count = max(1, round((x2 - x1) / 3.8))
        for i in range(count):
            a = x1 + (x2 - x1) * i / count
            b = x1 + (x2 - x1) * (i + 1) / count
            member(g, (a, y, 47.54), (a, y, 48.95), 0.10, 0.10)
            # Period lattice wind fences—not an open modern rail.
            member(g, (a, y, 47.67), (b, y, 48.81), 0.057, 0.075)
            member(g, (a, y, 48.81), (b, y, 47.67), 0.057, 0.075, DARK)
            if photographed:
                # Riveted tabs where the crossed flats meet the vertical angle and each other.
                outer = y + sign * 0.061
                for xx, zz, width, height in (
                    (a, 47.74, 0.24, 0.24),
                    (a, 48.80, 0.21, 0.22),
                    ((a + b) / 2, 48.24, 0.135, 0.13),
                ):
                    member(
                        g,
                        (xx - width / 2, outer, zz),
                        (xx + width / 2, outer, zz),
                        0.021,
                        height,
                        LAP,
                    )
                    for dx in (-0.30 * width, 0.30 * width):
                        boss(
                            g,
                            (xx + dx, outer + sign * 0.013, zz),
                            (0, sign, 0),
                            0.043,
                            EDGE,
                            6,
                        )
                bracket = [
                    (a - 0.15, y, 47.54),
                    (a + 0.17, y, 47.54),
                    (a + 0.17, y, 47.19),
                    (a + 0.07, y, 47.11),
                ]
                panel(g, bracket, 0.086, LAP)
                member(
                    g,
                    (a, sign * 4.5, 47.40),
                    (a, sign * 2.93, 45.52),
                    0.106,
                    0.13,
                    DARK,
                )
    spacing = 3.34
    n = max(1, round((x2 - x1) / spacing))
    for i in range(n):
        x = x1 + (x2 - x1) * i / n
        member(g, (x, -4.52, 47.20), (x, 4.52, 47.20), 0.18, 0.32)
    if kind == "inside":
        for y in (-2.9, 2.9):
            lattice(
                g, (x1, y, 45.44), (x2, y, 45.44), 0.46, 2.63, 0.16, 0.086, 2.2, DARK
            )


def tower_gusset(g, c, side):
    """Doubled web at the crossing, with cover straps continuing along both struts."""
    x, y, z = c
    face = y + side * 1.495

    # The plan batter means the plate face inclines toward the bridge centre at its head.
    def surface(dx, dz, offset=0):
        return (x + dx, face - side * 0.132 * dz + side * offset, z + dz)

    normal = Vector((0, side, 0.132)).normalized()
    silhouette = [
        (-3.06, -1.76),
        (-1.68, -3.22),
        (-0.59, -2.47),
        (0.55, -2.48),
        (1.67, -3.19),
        (3.13, -1.76),
        (2.07, -0.48),
        (2.16, 0.48),
        (3.06, 1.83),
        (1.60, 3.25),
        (0.55, 2.52),
        (-0.54, 2.52),
        (-1.68, 3.17),
        (-3.10, 1.79),
        (-2.10, 0.41),
        (-2.13, -0.47),
    ]
    panel(g, [surface(dx, dz) for dx, dz in silhouette], 0.115, LAP)
    for (ax, az), (bx, bz) in zip(silhouette, silhouette[1:] + silhouette[:1]):
        count = max(2, round(((ax - bx) ** 2 + (az - bz) ** 2) ** 0.5 / 0.19))
        for j in range(count):
            t = (j + 0.5) / count
            dx = (ax + (bx - ax) * t) * 0.952
            dz = (az + (bz - az) * t) * 0.952
            boss(g, surface(dx, dz, 0.057), normal, 0.064, EDGE, 7)
    for sign in (-1, 1):
        unit = Vector((0.6225, sign * 0.7826))
        lateral = Vector((-unit.y, unit.x))
        for along in (-1.66, 0, 1.66):
            xy = unit * along
            hw = 0.204 if along else 0.257
            length = 1.53 if along else 0.93
            outline = [
                xy + unit * l * length / 2 + lateral * w * hw
                for l, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            panel(
                g,
                [surface(v.x, v.y, 0.096 + (sign + 1) * 0.021) for v in outline],
                0.066,
                EDGE,
            )
            for k in range(7):
                for w in (-1, 1):
                    v = (
                        xy
                        + unit * (k / 6 - 0.5) * (length - 0.16)
                        + lateral * w * (hw - 0.075)
                    )
                    boss(
                        g,
                        surface(v.x, v.y, 0.13 + (sign + 1) * 0.021),
                        normal,
                        0.060,
                        LAP,
                        6,
                    )


def tower_section(g, cx, half, j, section_count):
    t0 = j / section_count
    t1 = (j + 1) / section_count

    def point(end, side, t):
        return Vector(
            (
                cx + end * half,
                side * (18.288 + (5.0292 - 18.288) * t),
                BASE + (CROWN - BASE) * t,
            )
        )

    for side in (-1, 1):
        for end in (-1, 1):
            a = point(end, side, t0)
            b = point(end, side, t1)
            shell(g, a, b, 1.83 - 0.16 * t0, 1.83 - 0.16 * t1)
            if j == 0:
                panel(
                    g,
                    [
                        (a.x + dx, a.y + dy, 5.60)
                        for dx, dy in [
                            (-3.3, -2.9),
                            (3.3, -2.9),
                            (3.3, 2.9),
                            (-3.3, 2.9),
                        ]
                    ],
                    0.24,
                    CAP,
                )
                panel(
                    g,
                    [
                        (a.x + dx, a.y + dy, 5.98)
                        for dx, dy in [(-3, -2.65), (3, -2.65), (3, 2.65), (-3, 2.65)]
                    ],
                    0.58,
                    BLACK,
                )
                tube(g, (a.x, a.y, 6.22), a, 2.43, 2.12, RED, 20)
                for xx in (-2.1, 2.1):
                    for yy in (-2.0, 2.0):
                        boss(g, (a.x + xx, a.y + yy, 6.28), (0, 0, 1), 0.28, BLACK)
        # Join pieces of the two major crossing compression struts at the storey breaks.
        for e in (-1, 1):
            p, q = point(e, side, 0), point(-e, side, 1)
            shell(
                g,
                at(p, q, t0),
                at(p, q, t1),
                1.28 if half < 30 else 1.42,
                1.28 if half < 30 else 1.42,
            )
        if half > 30:
            a = point(0, side, t0)
            b = point(0, side, t1)
            if j < 2:
                lattice(g, a, b, 1.52, 1.55, 0.20, 0.095)
            else:
                shell(g, a, b, 1.04, 0.93)
        if j == 0:
            shell(g, point(-1, side, 0), point(1, side, 0), 1.83, 1.83)
        if j == section_count - 1:
            lattice(g, point(-1, side, 1), point(1, side, 1), 2.4, 2.65, 0.31, 0.17)
        if j == 1:
            lattice(
                g, point(-1, side, 0.5), point(1, side, 0.5), 1.35, 1.65, 0.19, 0.105
            )
            cheek(g, point(0, side, 0.5), 2.0, side)
            if half > 30:
                tower_gusset(g, point(0, side, 0.5), side)
    for e in (-1, 1):
        a, b = point(e, -1, t0), point(e, 1, t0)
        c, d = point(e, -1, t1), point(e, 1, t1)
        # Internal transverse X bracing. Leave a portal around both tracks.
        if not (a.z < TRACK + 6 and c.z > TRACK - 1.3):
            for p, q in ((a, d), (b, c)):
                lattice(g, p, q, 1.04, 0.97, 0.14, 0.083, 2.09)
            lattice(g, c, d, 1.04, 1.05, 0.14, 0.08)
        else:
            for side in (-1, 1):
                lo = point(e, side, 0.37)
                hi = point(e, side, 0.55)
                member(g, lo, (hi.x, side * 5.25, 54.25), 0.61, 0.62)
            lattice(
                g, (c.x, -abs(c.y), 54.4), (c.x, abs(c.y), 54.4), 0.77, 0.92, 0.12, 0.07
            )
        if j == 0:
            lattice(g, a, b, 1.75, 1.82, 0.24, 0.13)
    if j in (0, 1, section_count - 1):
        t = (0, 0.50, 0, 1.0)[j]
        for side in (-1, 1):
            lattice(
                g,
                point(-1, side, t),
                point(1, -side, t),
                0.85,
                0.86,
                0.124,
                0.076,
                2.28,
            )
    if j == 1:
        railbed(g, cx - half, cx + half)


def arm_bay(g, cx, direction, half, j):
    f0, f1 = BAY[j : j + 2]
    p = lambda f, s, top: chordpoint(cx, direction, half, f, s, top)
    r0 = 1.829 - 0.84 * min(1.0, f0 / BAY[4])
    r1 = 1.829 - 0.84 * min(1.0, f1 / BAY[4])
    for sign in (-1, 1):
        a, b, c, d = (
            p(f0, sign, False),
            p(f1, sign, False),
            p(f0, sign, True),
            p(f1, sign, True),
        )
        if j < 4:
            shell(g, a, b, r0, r1)
        else:
            member(
                g,
                a,
                b,
                max(0.91, 2.03 - 0.48 * (j - 4)),
                max(0.95, 1.92 - 0.47 * (j - 4)),
            )
        lattice(
            g,
            c,
            d,
            2.35 - 1.25 * f0,
            2.82 - 1.46 * f0,
            0.29 - 0.13 * f0,
            0.14 - 0.052 * f0,
        )
        # Compressive strut points forward; tension tie slopes back toward tower.
        if j < 5:
            shell(g, a, d, 1.38 - 0.98 * f0, 1.16 - 0.67 * f1)
        else:
            lattice(g, a, d, 0.83, 0.90, 0.14, 0.083)
        lattice(
            g,
            c,
            b,
            2.02 - 1.07 * f0,
            1.89 - 0.95 * f0,
            0.25 - 0.12 * f0,
            0.124 - 0.045 * f0,
        )
        # Compute the actual X intersection instead of joining arbitrary midpoints.
        t = (c.z - a.z) / ((d.z - a.z) - (b.z - c.z))
        cross = a.lerp(d, t)
        lattice(
            g,
            cross,
            a.lerp(b, t),
            1.03 - 0.36 * f0,
            0.99 - 0.29 * f0,
            0.153 - 0.046 * f0,
            0.08 - 0.017 * f0,
        )
        cheek(g, cross, 1.68 - 0.87 * f0, sign)
        cheek(g, b, 1.72 - 0.85 * f0, sign)
        if j < 4:
            cheek(g, d, 1.35 - 0.6 * f0, sign)
        if j == 5:
            lattice(g, b, d, 1.1, 1.22, 0.18, 0.10)
    for v in (0.0, 0.5):
        k = f0 + (f1 - f0) * v
        l = f0 + (f1 - f0) * (v + 0.5)
        for sign in (-1, 1):
            v0 = p(k, sign, False)
            v1 = p(l, -sign, False)
            lattice(
                g,
                v0,
                v1,
                0.88 - 0.33 * f0,
                0.81 - 0.26 * f0,
                0.119 - 0.03 * f0,
                0.068,
                2.4,
                DARK,
            )
    for end in (f1,):
        v1, v2 = p(end, -1, True), p(end, 1, True)
        lattice(g, v1, v2, 1.0 - 0.36 * f0, 1.18 - 0.28 * f0, 0.17, 0.085)
    for sign in (-1, 1):
        # Wind diagonals between paired struts and transverse staging below rail level.
        a, b = p(f0, sign, False), p(f1, sign, True)
        c, d = p(f0, -sign, False), p(f1, -sign, True)
        if j < 3:
            for t0, t1 in ((0.02, 0.28), (0.65, 0.96)):
                v0 = a.lerp(b, t0)
                v1 = c.lerp(d, t1)
                if (v0.z > 54 and v1.z > 54) or (v0.z < 44.3 and v1.z < 44.3):
                    lattice(g, v0, v1, 0.59, 0.57, 0.088, 0.051, 1.89)
    for u in (0.5, 1.0) if j < 4 else (1.0,):
        f = f0 + (f1 - f0) * u
        a, b = p(f, -1, False), p(f, 1, False)
        if a.z < 44.2:
            for side in (-1, 1):
                lo = a if side < 0 else b
                lattice(g, lo, (lo.x, side * 3.2, 44.1), 0.74, 0.79, 0.12, 0.072)
            lattice(g, (a.x, -4.14, 44.23), (a.x, 4.14, 44.23), 0.62, 0.84, 0.12, 0.064)
    railbed(g, p(f0, 1, True).x, p(f1, 1, True).x, "inside" if j < 4 else "tip")


def suspended_bay(g, start, end, j):
    f0, j1 = j / 8, (j + 1) / 8

    def pt(t, side, top):
        x = start + (end - start) * t
        z = TIP + 34 * FT + 5.1 * (1 - (2 * t - 1) ** 2) if top else TIP
        return Vector((x, side * (3.35 if top else 4.9), z))

    for side in (-1, 1):
        a, b, c, d = (
            pt(f0, side, False),
            pt(j1, side, False),
            pt(f0, side, True),
            pt(j1, side, True),
        )
        lattice(g, a, b, 0.84, 1.01, 0.15, 0.079, 1.6)
        lattice(g, c, d, 1.02, 1.14, 0.16, 0.087, 1.65)
        member(g, a, d, 0.48, 0.54)
        member(g, c, b, 0.31, 0.38)
        member(g, a, c, 0.34, 0.4)
        midpoint = a.lerp(d, 0.5)
        member(g, midpoint, a.lerp(b, 0.5), 0.22, 0.25)
        cheek(g, midpoint, 0.62, side)
        if j == 7:
            member(g, b, d, 0.38, 0.43)
    for side in (-1, 1):
        member(g, pt(f0, side, True), pt(j1, -side, True), 0.17, 0.18)
    member(g, pt(f0, -1, True), pt(f0, 1, True), 0.39, 0.47)
    railbed(g, pt(f0, 1, False).x, pt(j1, 1, False).x, "suspended")


def tapered_box(g, x, z0, z1, half_x0, half_y0, half_x1, half_y1, mat):
    verts = [
        (x + sx * dx, sy * dy, z)
        for z, dx, dy in [(z0, half_x0, half_y0), (z1, half_x1, half_y1)]
        for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    g.add(
        verts,
        [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
        mat,
    )


def masonry_stem(g, x, base, width=3.3, thick=5.4):
    tapered_box(g, x, base, 39.8, width + 1.65, thick + 1.55, width, thick, STONE)
    for i, z in enumerate((base + 2.1, base + 4.0, 37.75, 39.45)):
        if z >= 39.75:
            continue
        t = (z - base) / (39.8 - base)
        ax = width + 1.65 * (1 - t)
        ay = thick + 1.55 * (1 - t)
        tapered_box(g, x, z, z + 0.39, ax + 0.13, ay + 0.13, ax + 0.12, ay + 0.12, CAP)


def approach_arch(g, x1, x2, rise):
    steps = 16
    ring = 0.72
    half = 4.95
    cx = (x1 + x2) / 2
    rx = (x2 - x1) * 0.5 - 0.63
    for j in range(steps):
        a0 = pi * j / steps
        a1 = pi * (j + 1) / steps
        outline = [
            (cx + rx * cos(a0), 46 - rise + rise * sin(a0)),
            (cx + rx * cos(a1), 46 - rise + rise * sin(a1)),
            (cx + (rx + ring) * cos(a1), 46 - rise + (rise + ring) * sin(a1)),
            (cx + (rx + ring) * cos(a0), 46 - rise + (rise + ring) * sin(a0)),
        ]
        for side in (-1, 1):
            verts = [
                (x, side * y, z) for y in (half - 0.32, half + 0.02) for x, z in outline
            ]
            g.add(
                verts,
                [
                    (0, 1, 2, 3),
                    (4, 7, 6, 5),
                    (0, 4, 5, 1),
                    (1, 5, 6, 2),
                    (2, 6, 7, 3),
                    (3, 7, 4, 0),
                ],
                CAP if j % 4 else STONE2,
            )
        # Masonry spandrels and barrel soffit; ground covers the foundations.
        x0, z0 = outline[0]
        x1a, z1 = outline[1]
        vertices = [
            (x, y, z)
            for y in (-half + 0.2, half - 0.2)
            for x, z in [(x0, z0), (x1a, z1), (x1a, 47.27), (x0, 47.27)]
        ]
        g.add(vertices, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (2, 6, 7, 3)], STONE)


def approaches(g, sign):
    n = 10 if sign < 0 else 5
    span = 168 * FT
    for i in range(n):
        x1 = sign * (END + i * span)
        x2 = sign * (END + (i + 1) * span)
        if i <= (4 if sign < 0 else 1):
            base = -4
        else:
            base = min(31.0, (i - 3 if sign < 0 else i) * 4.3)
        masonry_stem(g, x1, base, 3.3 if i else 5.4, 5.4 if i else 6.9)
        for side in (-1, 1):
            y = side * 3.8
            lattice(g, (x1, y, 43.52), (x2, y, 43.52), 0.76, 6.82, 0.29, 0.19, 4.1)
        for s in (-1, 1):
            member(g, (x1, -3.75 * s, 40.17), (x2, 3.75 * s, 40.17), 0.19, 0.20, DARK)
        railbed(g, x1, x2, "approach")
    x = sign * (END + n * span)
    masonry_stem(g, x, 26.5)
    widths = [66 * FT] * 4 if sign < 0 else [37 * FT, 31 * FT, 46 * FT]
    for w in widths:
        next_x = x + sign * w
        approach_arch(g, min(x, next_x), max(x, next_x), w * 0.46)
        railbed(g, x, next_x, "masonry")
        tapered_box(g, x, 27, 46.4, 1.19, 5.22, 1.1, 5.06, STONE)
        x = next_x


def staging(g, cx, half):
    # Cantilevering erection jibs and staging from the contemporary construction plates.
    for end in (-1, 1):
        for side in (-1, 1):
            x = cx + end * half
            y = side * 5.1
            z = CROWN
            member(g, (x - 3.7, y, z + 1.82), (x + 3.7, y, z + 1.82), 4.05, 0.32, WALK)
            pole = (x + end * 1.4, y, z + 11.6)
            foot = (x, y, z + 2.0)
            member(g, foot, pole, 0.25, 0.24, BLACK)
            head = (x + end * 11.4, y + side * 2.04, z + 10)
            for dy in (-0.25, 0.25):
                member(
                    g,
                    (x, y + dy, z + 2.25),
                    (head[0], head[1] + dy, head[2]),
                    0.19,
                    0.2,
                    WALK,
                )
            member(g, pole, head, 0.071, 0.074, BLACK)
            member(g, pole, (x - end * 4, y, z + 1.9), 0.071, 0.074, BLACK)
            member(g, head, (head[0], head[1], z + 2.4), 0.055, 0.055, BLACK)


def build_bridge(scene):
    """Create the completed span, staged side members, and the permanent way.

    X increases from Queensferry to Fife. Water datum is high water. All bridge
    sections are present before the construction insert and again from frame 144.
    """
    group = bpy.data.collections.new("Forth Bridge · steelwork and permanent way")
    scene.collection.children.link(group)
    pal = palette()
    count = 0
    verts = 0
    faces = 0

    def finish(batch, label, frame=None):
        nonlocal count, verts, faces
        count += 1
        verts += len(batch.v)
        faces += len(batch.faces)
        return batch.emit(group, label, pal, frame)

    points = []
    for ti, (cx, half, name) in enumerate(
        (
            (-SIDE, OUTER_HALF, "Queensferry"),
            (0.0, INNER_HALF, "Inchgarvie"),
            (SIDE, OUTER_HALF, "Fife"),
        )
    ):
        foundations = Batch()
        for e in (-1, 1):
            for s in (-1, 1):
                pier(
                    foundations,
                    cx + e * (half + 5 * FT),
                    s * 18.288,
                    short_foundation=(ti == 2 and e == 1),
                )
        finish(foundations, name + " · coursed granite caissons")
        for j in range(4):
            g = Batch()
            tower_section(g, cx, half, j, 4)
            finish(g, f"{name} · tower course {j + 1}", 59 + j * 6 + (ti % 2))
        for dr in (-1, 1):
            for j in range(6):
                g = Batch()
                arm_bay(g, cx, dr, half, j)
                finish(
                    g,
                    f"{name} · {'north' if dr > 0 else 'south'} arm · panel {j + 1}",
                    82 + j * 8 + (ti % 2),
                )
        rig = Batch()
        staging(rig, cx, half)
        equipment = finish(rig, name + " · temporary erection jibs")
        for f, hidden in (
            (1, True),
            (75, True),
            (76, False),
            (127, False),
            (128, True),
        ):
            visibility_key(equipment, hidden, f)
        points.append(cx)
    for sign, title in ((-1, "South"), (1, "North")):
        inner = sign * (INNER_HALF + ARM)
        outer = sign * (SIDE - OUTER_HALF - ARM)
        for j in range(8):
            g = Batch()
            suspended_bay(g, inner, outer, j)
            finish(
                g, f"{title} suspended span · panel {j + 1}", 129 + min(j, 7 - j) * 5
            )
        g = Batch()
        approaches(g, sign)
        finish(g, title + " · approach lattice spans and arch viaduct")
    group["Units"] = "metres"
    group["Source"] = (
        "W. Westhofen, The Forth Bridge, Engineering, 1890; general description, Plate III, and chapter on cantilevers."
    )
    group["Interpretation"] = (
        "Principal dimensions are from period engineering records; intermediate sections and material appearance are a visual reconstruction."
    )
    group["Mesh vertices"] = verts
    group["Mesh polygons"] = faces
    return {
        "tower_centres": points,
        "outer_end": END,
        "inner_half": INNER_HALF,
        "outer_half": OUTER_HALF,
        "cantilever": ARM,
        "suspended": SUSPENDED,
        "south_tip": -(INNER_HALF + ARM),
        "north_tip": INNER_HALF + ARM,
        "track_z": TRACK,
        "track_y": (-2.1, 2.1),
        "tower_top": CROWN,
        "faces": faces,
        "vertices": verts,
        "objects": count,
        "collection": group,
    }
