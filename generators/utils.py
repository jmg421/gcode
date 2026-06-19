"""
utils.py
────────
Shared utilities for G-code generation targeting Bambu Lab P1S.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""
import math

# --- Default P1S settings ---
BED_X, BED_Y = 256, 256
NOZZLE_DIA = 0.4
LAYER_HEIGHT = 0.2
FILAMENT_DIA = 1.75
EXTRUSION_WIDTH = 0.45
BED_TEMP = 60
NOZZLE_TEMP = 220
RETRACT_DIST = 0.8
RETRACT_SPEED = 30
PRINT_SPEED = 60
TRAVEL_SPEED = 150


def e_per_mm(layer_height=LAYER_HEIGHT, width=EXTRUSION_WIDTH):
    """Extrusion length per mm of travel."""
    area = width * layer_height
    filament_area = math.pi * (FILAMENT_DIA / 2) ** 2
    return area / filament_area


def start_gcode(name="Object", bed=BED_TEMP, nozzle=NOZZLE_TEMP):
    """Standard P1S start sequence."""
    return "\n".join([
        f"; {name} - Generated for Bambu Lab P1S",
        f"; Layer height: {LAYER_HEIGHT:.2f}mm, Nozzle: {NOZZLE_DIA}mm",
        "G90 ; absolute positioning",
        "M82 ; absolute extrusion",
        f"M140 S{bed} ; set bed temp",
        f"M190 S{bed} ; wait for bed temp",
        f"M104 S{nozzle} ; set nozzle temp",
        f"M109 S{nozzle} ; wait for nozzle temp",
        "G28 ; home all axes",
        "G29 ; auto bed leveling",
        "G92 E0 ; reset extruder",
        "G1 Z5 F3000 ; lift nozzle",
        "",
    ])


def end_gcode(e_total):
    """Standard P1S end sequence."""
    return "\n".join([
        "",
        "; End G-code",
        f"G1 E{e_total - RETRACT_DIST:.4f} F{int(RETRACT_SPEED * 60)}",
        "G91 ; relative positioning",
        "G1 Z10 F3000 ; lift",
        "G90 ; absolute positioning",
        f"G1 X0 Y{BED_Y} F{int(TRAVEL_SPEED * 60)} ; present print",
        "M104 S0 ; turn off nozzle",
        "M140 S0 ; turn off bed",
        "M84 ; disable motors",
    ])


def retract(e_total):
    """Retract filament, return new E and G-code line."""
    e_total -= RETRACT_DIST
    return e_total, f"G1 E{e_total:.4f} F{int(RETRACT_SPEED * 60)}"


def unretract(e_total):
    """Un-retract filament, return new E and G-code line."""
    e_total += RETRACT_DIST
    return e_total, f"G1 E{e_total:.4f} F{int(RETRACT_SPEED * 60)}"


def travel(x, y):
    """Travel move (no extrusion)."""
    return f"G0 X{x:.3f} Y{y:.3f} F{int(TRAVEL_SPEED * 60)}"


def move_z(z):
    """Move to Z height."""
    return f"G1 Z{z:.3f} F3000"


def extrude_to(x, y, e_total, prev_x, prev_y, speed=PRINT_SPEED, layer_h=LAYER_HEIGHT):
    """Extrude to (x,y), return new E and G-code line."""
    dist = math.sqrt((x - prev_x)**2 + (y - prev_y)**2)
    e_total += dist * e_per_mm(layer_h)
    return e_total, f"G1 X{x:.3f} Y{y:.3f} E{e_total:.4f} F{int(speed * 60)}"


def center():
    """Return bed center coordinates."""
    return BED_X / 2, BED_Y / 2
