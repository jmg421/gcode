"""
twisted_vase.py
───────────────
Generate G-code for a twisted polygon vase for Bambu Lab P1S.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math
import sys
sys.path.insert(0, sys.path[0])
from utils import *

SIDES = 6          # hexagonal base
RADIUS = 25        # mm
HEIGHT = 80        # mm
TWIST_ANGLE = 90   # total twist in degrees over full height
POINTS_PER_SIDE = 5


def generate():
    lines = [start_gcode("Twisted Vase")]
    e_total = 0.0
    cx, cy = center()

    z = LAYER_HEIGHT
    while z <= HEIGHT:
        twist = math.radians(TWIST_ANGLE * z / HEIGHT)
        lines.append(f"; Layer Z={z:.2f}")
        lines.append(move_z(z))

        # Generate polygon points with twist
        points = []
        for i in range(SIDES):
            angle = 2 * math.pi * i / SIDES + twist
            px = cx + RADIUS * math.cos(angle)
            py = cy + RADIUS * math.sin(angle)
            points.append((px, py))
        points.append(points[0])  # close the polygon

        # Travel to first point
        e_total, line = retract(e_total)
        lines.append(line)
        lines.append(travel(points[0][0], points[0][1]))
        e_total, line = unretract(e_total)
        lines.append(line)

        # Print polygon
        prev_x, prev_y = points[0]
        for px, py in points[1:]:
            e_total, line = extrude_to(px, py, e_total, prev_x, prev_y)
            lines.append(line)
            prev_x, prev_y = px, py

        z += LAYER_HEIGHT

    lines.append(end_gcode(e_total))
    return "\n".join(lines)


if __name__ == "__main__":
    gcode = generate()
    out = str(__import__("pathlib").Path(__file__).parent.parent / "output" / "twisted_vase.gcode")
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Written {out} ({gcode.count(chr(10))+1} lines)")
