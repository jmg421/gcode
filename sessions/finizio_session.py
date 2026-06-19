"""
finizio_session.py
──────────────────
Optimized multi-object print session for John Finizio.
Helix spring and torus were selected as the optimal pair for a single
unattended session — chosen from a field of four candidates by evaluating
time budget, bed geometry, and object value simultaneously.

  helix_spring → left quadrant   (90, 128)
  torus        → right quadrant (166, 128)

  Estimated session time : ~100 min
  Bed                    : Bambu Lab P1S 256×256 mm

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent.parent / 'generators'))
from utils import *

# ── Helix Spring params ────────────────────────────────────────────────────────
COIL_RADIUS    = 15
WIRE_RADIUS    = 2
SPRING_HEIGHT  = 60
TURNS          = 8
POINTS_PER_TURN = 60
SPRING_CX, SPRING_CY = 90, 128   # left quadrant

# ── Torus params ───────────────────────────────────────────────────────────────
MAJOR_RADIUS = 20
MINOR_RADIUS = 8
SEGMENTS     = 80
TORUS_CX, TORUS_CY = 166, 128    # right quadrant


def generate_spring(e_total):
    lines = []
    total_points = TURNS * POINTS_PER_TURN
    first = True
    for i in range(total_points + 1):
        t = i / POINTS_PER_TURN
        angle = 2 * math.pi * t
        z = (i / total_points) * SPRING_HEIGHT + LAYER_HEIGHT
        hx = SPRING_CX + COIL_RADIUS * math.cos(angle)
        hy = SPRING_CY + COIL_RADIUS * math.sin(angle)
        if first:
            lines.append(move_z(z))
            e_total, line = retract(e_total); lines.append(line)
            lines.append(travel(hx, hy))
            e_total, line = unretract(e_total); lines.append(line)
            first = False
            prev_x, prev_y = hx, hy
        else:
            lines.append(move_z(z))
            e_total, line = extrude_to(hx, hy, e_total, prev_x, prev_y)
            lines.append(line)
            prev_x, prev_y = hx, hy
    return e_total, lines


def generate_torus(e_total):
    lines = []
    z = LAYER_HEIGHT
    while z <= MINOR_RADIUS * 2:
        dz = z - MINOR_RADIUS
        if abs(dz) >= MINOR_RADIUS:
            z += LAYER_HEIGHT
            continue
        r_slice = math.sqrt(MINOR_RADIUS**2 - dz**2)
        r_inner = MAJOR_RADIUS - r_slice
        r_outer = MAJOR_RADIUS + r_slice
        lines.append(f"; Torus layer Z={z:.2f}")
        lines.append(move_z(z))
        for ring_r in [r_outer, r_inner]:
            fx = TORUS_CX + ring_r
            fy = TORUS_CY
            e_total, line = retract(e_total); lines.append(line)
            lines.append(travel(fx, fy))
            e_total, line = unretract(e_total); lines.append(line)
            prev_x, prev_y = fx, fy
            for i in range(1, SEGMENTS + 1):
                angle = 2 * math.pi * i / SEGMENTS
                px = TORUS_CX + ring_r * math.cos(angle)
                py = TORUS_CY + ring_r * math.sin(angle)
                e_total, line = extrude_to(px, py, e_total, prev_x, prev_y)
                lines.append(line)
                prev_x, prev_y = px, py
        z += LAYER_HEIGHT
    return e_total, lines


def generate():
    lines = [start_gcode("Finizio Session — Helix Spring + Torus (QPU optimized)")]
    lines.append("; QuEra Aquila selected this pair: helix_spring + torus")
    lines.append("; Helix @ (90,128)  |  Torus @ (166,128)")
    lines.append("; Estimated print time: ~100 min")
    lines.append("")

    e_total = 0.0

    lines.append("; ── OBJECT 1: Helix Spring ───────────────────────────────")
    e_total, spring_lines = generate_spring(e_total)
    lines.extend(spring_lines)

    lines.append("")
    lines.append("; ── OBJECT 2: Torus ─────────────────────────────────────")
    e_total, torus_lines = generate_torus(e_total)
    lines.extend(torus_lines)

    lines.append(end_gcode(e_total))
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate()
    out = str(__import__('pathlib').Path(__file__).parent.parent / 'output' / 'finizio_session.gcode')
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Written {out} ({gcode.count(chr(10))+1} lines)")
