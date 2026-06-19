"""
helix_spring.py
───────────────
Generate G-code for a helical spring/coil for Bambu Lab P1S.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math
import sys
sys.path.insert(0, sys.path[0])
from utils import *

COIL_RADIUS = 15  # mm
WIRE_RADIUS = 2  # thickness of the wire cross-section
HEIGHT = 60  # total spring height
TURNS = 8
POINTS_PER_TURN = 60


def generate():
    lines = [start_gcode("Helix Spring")]
    e_total = 0.0
    cx, cy = center()

    total_points = TURNS * POINTS_PER_TURN
    first = True

    for i in range(total_points + 1):
        t = i / POINTS_PER_TURN  # current turn number
        angle = 2 * math.pi * t
        z = (i / total_points) * HEIGHT + LAYER_HEIGHT

        # Center of wire at this point on the helix
        hx = cx + COIL_RADIUS * math.cos(angle)
        hy = cy + COIL_RADIUS * math.sin(angle)

        # Print a small circle cross-section at each step (simplified: single point)
        if first:
            lines.append(move_z(z))
            e_total, line = retract(e_total)
            lines.append(line)
            lines.append(travel(hx, hy))
            e_total, line = unretract(e_total)
            lines.append(line)
            first = False
            prev_x, prev_y = hx, hy
        else:
            lines.append(move_z(z))
            e_total, line = extrude_to(hx, hy, e_total, prev_x, prev_y)
            lines.append(line)
            prev_x, prev_y = hx, hy

    lines.append(end_gcode(e_total))
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate()
    out = str(__import__("pathlib").Path(__file__).parent.parent / "output" / "helix_spring.gcode")
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Written {out} ({gcode.count(chr(10))+1} lines)")
