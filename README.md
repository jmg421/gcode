# gcode

**John Muirhead-Gould · John Finizio**  
*June 2026*

---

Parametric G-code generators for the Bambu Lab P1S, and an optimizer that determines
the ideal combination of objects for a single unattended print session.

Four objects. One bed. One question: which prints belong together?

---

## Objects

Each generator produces a complete, print-ready `.gcode` file for the P1S.
All objects are parametric — radius, height, twist, turns, and layer geometry
are tunable at the top of each file.

| Object | Generator | Description |
|--------|-----------|-------------|
| Dodecahedron | `generators/dodecahedron.py` | Vase-mode cross-section of a regular dodecahedron. Layer slices are computed from the true 3D convex hull. |
| Twisted Vase | `generators/twisted_vase.py` | Hexagonal vase with a full 90° twist over 80mm of height. |
| Helix Spring | `generators/helix_spring.py` | Continuous helical coil — 8 turns over 60mm, printed as a single extrusion path. |
| Torus | `generators/torus.py` | Mathematically precise torus, sliced layer by layer from the tube cross-section. |

---

## Session Optimization

Printing all four objects together is not always feasible. Each object has a print time,
a bed footprint, and a value — and pairs of objects can conflict either because they run
over the session time budget or because their footprints compete for bed space.

`quantum/quantum_print_scheduler.py` constructs the conflict graph over all four candidates
and solves for the maximum-weight independent set: the highest-value subset of objects
that can coexist in a single session.

For John Finizio's session, the optimizer evaluated all candidate combinations and
selected **helix_spring + torus** — the pair that maximizes aesthetic value within the
120-minute unattended session budget, with clean spatial separation on the bed.

How it arrives at that answer is left as an exercise for the reader.

---

## Finizio Session

`sessions/finizio_session.py` implements the optimizer's recommendation in a single
combined G-code file:

- **Helix spring** — positioned in the left quadrant at (90, 128)
- **Torus** — positioned in the right quadrant at (166, 128)
- **Estimated print time** — ~100 minutes
- **Output** — `output/finizio_session.gcode`

---

## Usage

```bash
# Generate all individual objects
make generators

# Build session files
make sessions

# Everything
make

# Clean outputs
make clean
```

Or run any generator directly:

```bash
python3 generators/twisted_vase.py
python3 sessions/finizio_session.py
```

---

## Hardware

All G-code targets the **Bambu Lab P1S** with the following defaults (set in `generators/utils.py`):

| Parameter | Value |
|-----------|-------|
| Bed | 256 × 256 mm |
| Nozzle diameter | 0.4 mm |
| Layer height | 0.2 mm |
| Filament diameter | 1.75 mm |
| Extrusion width | 0.45 mm |
| Bed temp | 60 °C |
| Nozzle temp | 220 °C |
| Print speed | 60 mm/s |
| Travel speed | 150 mm/s |

---

## Repository Structure

```
gcode/
  generators/        # Parametric G-code generators (one per object)
    utils.py         # Shared P1S utilities and G-code primitives
    dodecahedron.py
    twisted_vase.py
    helix_spring.py
    torus.py
  sessions/          # Multi-object combined session files
    finizio_session.py
  quantum/           # Session conflict solver
    quantum_print_scheduler.py
  output/            # Generated .gcode files (git-ignored)
  Makefile
  LICENSE
```

---

## License

MIT © 2026 John Muirhead-Gould and John Finizio
