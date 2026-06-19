# gcode

Procedural G-code generators that produce printable objects directly from math — no STL or slicer required. Targets the **Bambu Lab P1S** but should work on any Marlin-compatible printer with minor tweaks.

## Objects

| Generator | Description | Approx Size |
|-----------|-------------|-------------|
| `dodecahedron.py` | Regular dodecahedron (12 pentagonal faces) via cross-sectional slicing | 50mm radius |
| `twisted_vase.py` | Hexagonal vase with continuous twist from base to top | 50mm × 80mm tall |
| `helix_spring.py` | Helical coil/spring — continuous spiral extrusion | 30mm × 60mm tall |
| `torus.py` | Torus (donut) via concentric ring slicing | 56mm × 16mm tall |

## Usage

Generate all G-code files:

```bash
make
```

Or run a single generator:

```bash
cd generators
python3 twisted_vase.py
```

Output goes to `output/`.

## Structure

```
generators/     Python scripts that produce G-code
  utils.py      Shared module (start/end sequences, extrusion math, helpers)
output/         Generated .gcode files (gitignored except examples)
Makefile        Build script
```

## Printer Settings

Defaults (configured in `generators/utils.py`):

- **Printer:** Bambu Lab P1S (256×256mm bed)
- **Nozzle:** 0.4mm
- **Layer height:** 0.2mm
- **Filament:** 1.75mm PLA
- **Nozzle temp:** 220°C
- **Bed temp:** 60°C
- **Print speed:** 60 mm/s

## Requirements

Python 3.6+ (standard library only, no dependencies).

## Notes

These generators produce vase-mode / outline-only prints. They demonstrate that interesting geometry can be expressed as pure math → G-code without a 3D modeling or slicing step. Not meant for structural parts — they're single-wall art pieces.

## Quantum Print Scheduler

`quantum_print_scheduler.py` solves the session-planning problem (which prints to run together)
as a Maximum Weight Independent Set on **QuEra Aquila**. See [QUANTUM_SCHEDULER.md](QUANTUM_SCHEDULER.md)
for the full Hamiltonian breakdown, encoding scheme, and pulse schedule.

## License

MIT
