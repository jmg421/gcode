"""
torus.py
────────
Generate G-code for a torus (donut shape) for Bambu Lab P1S.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math
import sys
sys.path.insert(0, sys.path[0])
from utils import *

MAJOR_RADIUS = 20  # distance from center of torus to center of tube
MINOR_RADIUS = 8   # radius of the tube
SEGMENTS = 80      # points around the major circle per layer


def generate():
    lines = [start_gcode("Torus")]
    e_total = 0.0
    cx, cy = center()

    # Slice the torus layer by layer
    z_min = -MINOR_RADIUS
    z_max = MINOR_RADIUS
    z = LAYER_HEIGHT

    while z <= z_max * 2:
        # At height z, the torus cross-section is a ring
        # z relative to torus center (torus center is at z = MINOR_RADIUS)
        dz = z - MINOR_RADIUS
        if abs(dz) >= MINOR_RADIUS:
            z += LAYER_HEIGHT
            continue

        # Radius of tube cross-section at this height
        r_slice = math.sqrt(MINOR_RADIUS**2 - dz**2)
        # Inner and outer radii of the ring at this Z
        r_inner = MAJOR_RADIUS - r_slice
        r_outer = MAJOR_RADIUS + r_slice

        lines.append(f"; Layer Z={z:.2f} r_inner={r_inner:.2f} r_outer={r_outer:.2f}")
        lines.append(move_z(z))

        # Print outer ring
        for ring_r in [r_outer, r_inner]:
            first_x = cx + ring_r
            first_y = cy
            e_total, line = retract(e_total)
            lines.append(line)
            lines.append(travel(first_x, first_y))
            e_total, line = unretract(e_total)
            lines.append(line)

            prev_x, prev_y = first_x, first_y
            for i in range(1, SEGMENTS + 1):
                angle = 2 * math.pi * i / SEGMENTS
                px = cx + ring_r * math.cos(angle)
                py = cy + ring_r * math.sin(angle)
                e_total, line = extrude_to(px, py, e_total, prev_x, prev_y)
                lines.append(line)
                prev_x, prev_y = px, py

        z += LAYER_HEIGHT

    lines.append(end_gcode(e_total))
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate()
    out = str(__import__("pathlib").Path(__file__).parent.parent / "output" / "torus.gcode")
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Written {out} ({gcode.count(chr(10))+1} lines)")
