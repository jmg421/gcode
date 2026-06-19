"""
Generate G-code for a dodecahedron (vase-mode outline) targeting Bambu Lab P1S.
Outputs layer-by-layer pentagonal cross-sections that approximate a dodecahedron.
"""
import math

# --- Printer / print settings (P1S defaults) ---
BED_X, BED_Y = 256, 256  # build plate mm
NOZZLE = 0.4
LAYER_HEIGHT = 0.2
FILAMENT_DIA = 1.75
EXTRUSION_WIDTH = 0.45
BED_TEMP = 60
NOZZLE_TEMP = 220
RETRACT_DIST = 0.8
RETRACT_SPEED = 30  # mm/s
PRINT_SPEED = 60  # mm/s
TRAVEL_SPEED = 150  # mm/s

# --- Dodecahedron geometry ---
RADIUS = 25  # circumradius of the dodecahedron in mm
CENTER_X, CENTER_Y = BED_X / 2, BED_Y / 2


def extrusion_per_mm():
    """Calculate E per mm of travel for a single-wall extrusion."""
    area = EXTRUSION_WIDTH * LAYER_HEIGHT
    filament_area = math.pi * (FILAMENT_DIA / 2) ** 2
    return area / filament_area


def dodecahedron_vertices():
    """Return the 20 vertices of a regular dodecahedron centered at origin."""
    phi = (1 + math.sqrt(5)) / 2
    verts = []
    # Cube vertices
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                verts.append((i, j, k))
    # Rectangle vertices
    for i in (-1, 1):
        for j in (-1, 1):
            verts.append((0, i * phi, j / phi))
            verts.append((i / phi, 0, j * phi))
            verts.append((i * phi, j / phi, 0))
    # Normalize to desired radius
    max_r = max(math.sqrt(x**2 + y**2 + z**2) for x, y, z in verts)
    scale = RADIUS / max_r
    return [(x * scale, y * scale, z * scale) for x, y, z in verts]


def slice_dodecahedron(vertices, z):
    """Slice the convex hull at height z, return ordered polygon points."""
    from functools import cmp_to_key
    # Get all edges of convex hull by brute force (pairs within threshold)
    # For a dodecahedron we use the cross-section of bounding polygon
    # Simpler approach: compute intersection of z-plane with each edge
    points = []
    n = len(vertices)
    for i in range(n):
        for j in range(i + 1, n):
            x1, y1, z1 = vertices[i]
            x2, y2, z2 = vertices[j]
            # Check if edge length is consistent with dodecahedron edges
            dist = math.sqrt((x2-x1)**2 + (y2-y1)**2 + (z2-z1)**2)
            # Edge length of dodecahedron with circumradius R: 2*R/phi/sqrt(3) * ~factor
            # Use a generous threshold for connectivity
            edge_len = 2 * RADIUS / ((1 + math.sqrt(5)) / 2)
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
    # Order points by angle around centroid
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    points.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    # Remove near-duplicates
    filtered = [points[0]]
    for p in points[1:]:
        if math.sqrt((p[0]-filtered[-1][0])**2 + (p[1]-filtered[-1][1])**2) > 0.01:
            filtered.append(p)
    return filtered


def generate_gcode():
    lines = []
    e_per_mm = extrusion_per_mm()
    e_total = 0.0

    # Start G-code (P1S compatible)
    lines.append("; Dodecahedron - Generated for Bambu Lab P1S")
    lines.append("; Layer height: {:.2f}mm, Nozzle: {:.1f}mm".format(LAYER_HEIGHT, NOZZLE))
    lines.append("G90 ; absolute positioning")
    lines.append("M82 ; absolute extrusion")
    lines.append("M140 S{} ; set bed temp".format(BED_TEMP))
    lines.append("M190 S{} ; wait for bed temp".format(BED_TEMP))
    lines.append("M104 S{} ; set nozzle temp".format(NOZZLE_TEMP))
    lines.append("M109 S{} ; wait for nozzle temp".format(NOZZLE_TEMP))
    lines.append("G28 ; home all axes")
    lines.append("G29 ; auto bed leveling")
    lines.append("G92 E0 ; reset extruder")
    lines.append("G1 Z5 F3000 ; lift nozzle")
    lines.append("")

    vertices = dodecahedron_vertices()
    z_min = min(v[2] for v in vertices)
    z_max = max(v[2] for v in vertices)
    # Shift so bottom sits on bed
    z_offset = -z_min + 0.0
    vertices = [(x, y, z + z_offset) for x, y, z in vertices]
    z_max += z_offset

    layer_num = 0
    z = LAYER_HEIGHT
    while z <= z_max - 0.01:
        polygon = slice_dodecahedron(vertices, z)
        if len(polygon) < 3:
            z += LAYER_HEIGHT
            continue

        layer_num += 1
        lines.append("; Layer {}  Z={:.2f}".format(layer_num, z))
        lines.append("G1 Z{:.3f} F3000".format(z))

        # Travel to first point
        x0 = polygon[0][0] + CENTER_X
        y0 = polygon[0][1] + CENTER_Y
        # Retract
        e_total -= RETRACT_DIST
        lines.append("G1 E{:.4f} F{}".format(e_total, int(RETRACT_SPEED * 60)))
        lines.append("G0 X{:.3f} Y{:.3f} F{}".format(x0, y0, int(TRAVEL_SPEED * 60)))
        # Un-retract
        e_total += RETRACT_DIST
        lines.append("G1 E{:.4f} F{}".format(e_total, int(RETRACT_SPEED * 60)))

        # Print the polygon outline
        for i in range(1, len(polygon) + 1):
            px = polygon[i % len(polygon)][0] + CENTER_X
            py = polygon[i % len(polygon)][1] + CENTER_Y
            prev_x = polygon[(i-1) % len(polygon)][0] + CENTER_X
            prev_y = polygon[(i-1) % len(polygon)][1] + CENTER_Y
            dist = math.sqrt((px - prev_x)**2 + (py - prev_y)**2)
            e_total += dist * e_per_mm
            lines.append("G1 X{:.3f} Y{:.3f} E{:.4f} F{}".format(
                px, py, e_total, int(PRINT_SPEED * 60)))

        z += LAYER_HEIGHT

    # End G-code
    lines.append("")
    lines.append("; End G-code")
    lines.append("G1 E{:.4f} F{}".format(e_total - RETRACT_DIST, int(RETRACT_SPEED * 60)))
    lines.append("G91 ; relative positioning")
    lines.append("G1 Z10 F3000 ; lift")
    lines.append("G90 ; absolute positioning")
    lines.append("G1 X0 Y{} F{} ; present print".format(BED_Y, int(TRAVEL_SPEED * 60)))
    lines.append("M104 S0 ; turn off nozzle")
    lines.append("M140 S0 ; turn off bed")
    lines.append("M84 ; disable motors")
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate_gcode()
    out_path = "../output/dodecahedron.gcode"
    with open(out_path, "w") as f:
        f.write(gcode)
    print(f"Written {out_path} ({gcode.count(chr(10))+1} lines)")
