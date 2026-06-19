"""
dodecahedron.py
───────────────
Generate G-code for a dodecahedron (vase-mode outline) targeting Bambu Lab P1S.
Outputs layer-by-layer pentagonal cross-sections that approximate a dodecahedron.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math
import sys
sys.path.insert(0, sys.path[0])
from utils import *

# ── Geometry ───────────────────────────────────────────────────────────────────
RADIUS = 25          # circumradius in mm
cx, cy = center()


def dodecahedron_vertices():
    """Return the 20 vertices of a regular dodecahedron centered at origin."""
    phi = (1 + math.sqrt(5)) / 2
    verts = []
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                verts.append((i, j, k))
    for i in (-1, 1):
        for j in (-1, 1):
            verts.append((0, i * phi, j / phi))
            verts.append((i / phi, 0, j * phi))
            verts.append((i * phi, j / phi, 0))
    max_r = max(math.sqrt(x**2 + y**2 + z**2) for x, y, z in verts)
    scale = RADIUS / max_r
    return [(x * scale, y * scale, z * scale) for x, y, z in verts]


def slice_dodecahedron(vertices, z):
    """Slice the convex hull at height z, return ordered polygon points."""
    edge_len = 2 * RADIUS / ((1 + math.sqrt(5)) / 2)
    points = []
    n = len(vertices)
    for i in range(n):
        for j in range(i + 1, n):
            x1, y1, z1 = vertices[i]
            x2, y2, z2 = vertices[j]
            dist = math.sqrt((x2-x1)**2 + (y2-y1)**2 + (z2-z1)**2)
            if dist > edge_len * 1.05:
                continue
            if z1 == z2:
                continue
            if (z1 <= z <= z2) or (z2 <= z <= z1):
                t = (z - z1) / (z2 - z1)
                px = x1 + t * (x2 - x1)
                py = y1 + t * (y2 - y1)
                points.append((px, py))
    if len(points) < 3:
        return []
    ox = sum(p[0] for p in points) / len(points)
    oy = sum(p[1] for p in points) / len(points)
    points.sort(key=lambda p: math.atan2(p[1] - oy, p[0] - ox))
    filtered = [points[0]]
    for p in points[1:]:
        if math.sqrt((p[0]-filtered[-1][0])**2 + (p[1]-filtered[-1][1])**2) > 0.01:
            filtered.append(p)
    return filtered


def generate():
    lines = [start_gcode("Dodecahedron")]
    e_total = 0.0

    vertices = dodecahedron_vertices()
    z_min = min(v[2] for v in vertices)
    vertices = [(x, y, z - z_min) for x, y, z in vertices]
    z_max = max(v[2] for v in vertices)

    z = LAYER_HEIGHT
    layer_num = 0
    while z <= z_max - 0.01:
        polygon = slice_dodecahedron(vertices, z)
        if len(polygon) < 3:
            z += LAYER_HEIGHT
            continue
        layer_num += 1
        lines.append(f"; Layer {layer_num}  Z={z:.2f}")
        lines.append(move_z(z))

        x0 = polygon[0][0] + cx
        y0 = polygon[0][1] + cy
        e_total, line = retract(e_total); lines.append(line)
        lines.append(travel(x0, y0))
        e_total, line = unretract(e_total); lines.append(line)

        prev_x, prev_y = x0, y0
        for i in range(1, len(polygon) + 1):
            px = polygon[i % len(polygon)][0] + cx
            py = polygon[i % len(polygon)][1] + cy
            e_total, line = extrude_to(px, py, e_total, prev_x, prev_y)
            lines.append(line)
            prev_x, prev_y = px, py

        z += LAYER_HEIGHT

    lines.append(end_gcode(e_total))
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate()
    out = str(__import__("pathlib").Path(__file__).parent.parent / "output" / "dodecahedron.gcode")
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Written {out} ({gcode.count(chr(10))+1} lines)")
