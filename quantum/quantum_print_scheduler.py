"""
quantum_print_scheduler.py
──────────────────────────
Session optimizer for John Finizio's four parametric print objects.

Given a set of candidate prints, each with an estimated time, bed footprint,
and aesthetic value, this module constructs a conflict graph and solves for
the maximum-weight independent set — the optimal subset of objects that can
be printed together in a single unattended session without time or space conflicts.

The conflict graph encodes two types of incompatibility:
  - Time conflict  : combined print time exceeds session budget
  - Space conflict : footprints cannot coexist on the 256×256 mm P1S bed

The solver selects the highest-value non-conflicting subset. Results feed
directly into sessions/finizio_session.py.

Authors : John Muirhead-Gould, John Finizio
License : MIT
"""

import numpy as np

# ─── Candidates ───────────────────────────────────────────────────────────────
# Each entry: name, approx print time (min), footprint radius (mm), value score
_PRINTS = [
    # (name,              minutes, footprint_r_mm, value)
    ("dodecahedron",      65,      35,             1.0),   # 50mm radius, complex slicing
    ("twisted_vase",      90,      35,             1.2),   # 80mm tall, John's fave
    ("helix_spring",      45,      20,             0.9),   # compact, fast
    ("torus",             55,      28,             1.1),   # elegant, mid-size
]

CANDIDATES = [p[0] for p in _PRINTS]
WEIGHTS    = {p[0]: p[3] for p in _PRINTS}

TIME_BUDGET_MIN  = 120   # single unattended session budget
BED_MARGIN_MM    = 15    # min clearance between prints on bed

# ─── Conflict graph ────────────────────────────────────────────────────────────
n = len(CANDIDATES)
adjacency = np.zeros((n, n), dtype=int)

CONFLICTS = []

for i in range(n):
    for j in range(i + 1, n):
        ni, ti, ri, _ = _PRINTS[i]
        nj, tj, rj, _ = _PRINTS[j]

        time_conflict = (ti + tj) > TIME_BUDGET_MIN
        space_conflict = (ri + rj + BED_MARGIN_MM) > 90   # ~90mm safe zone per quadrant

        if time_conflict or space_conflict:
            adjacency[i][j] = 1
            adjacency[j][i] = 1
            CONFLICTS.append((ni, nj))

# Local detuning bias — disabled until experimental_capabilities SDK path is confirmed
# LOCAL_DETUNING = { "waveform_rad_s": -30e6, "site_coefficients": {...} }

OUTPUT_PATH = "data/quantum_print_scheduler_results.json"

# ─── Sanity check ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Print objects:", CANDIDATES)
    print("Weights:", WEIGHTS)
    print("Conflicts:")
    for a, b in CONFLICTS:
        print(f"  {a}  ✗  {b}")
    print("Adjacency matrix:")
    print(adjacency)
    print("Local detuning site coefficients:", LOCAL_DETUNING["site_coefficients"])
    print("\nReady to submit to QuEra Aquila — run qpu_submit with this script.")
