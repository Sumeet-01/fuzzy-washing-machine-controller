"""
================================================================================
PROJECT  : Fuzzy Logic-Based Washing Machine Controller
TITLE    : Wash Time Prediction Using Load Weight and Dirt Level
AUTHOR   : Sumeet Sangwan
INSTITUTE: Vishwakarma University
SUBJECT  : FSAPR (Fuzzy Systems and Pattern Recognition)
DATE     : 2026
================================================================================

THEORY OVERVIEW
---------------
This system models a washing machine controller using the Mamdani Fuzzy
Inference System (FIS). Classical (crisp) control cannot handle the inherent
vagueness in concepts like "heavy load" or "dirty clothes". Fuzzy Logic allows
us to model these linguistic, imprecise human concepts mathematically.

PIPELINE:
  Crisp Inputs
      ↓
  Fuzzification  → Convert crisp values to fuzzy degrees using MFs
      ↓
  Rule Evaluation → Apply Mamdani MIN-based rule firing
      ↓
  Aggregation     → Combine all fired rule outputs using MAX
      ↓
  Defuzzification → Convert fuzzy output to crisp value via Centroid Method
      ↓
  Crisp Output (Wash Time in minutes)
"""

# ─────────────────────────────────────────────────────────────────────────────
# IMPORTS
# ─────────────────────────────────────────────────────────────────────────────
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib
# Only set TkAgg backend when running as a standalone script (not when imported
# by Streamlit or any other GUI framework that already sets its own backend).
import os, sys
if __name__ == "__main__":
    matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

# ─────────────────────────────────────────────────────────────────────────────
# OUTPUT DIRECTORY SETUP
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR  = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 1 — UNIVERSE OF DISCOURSE
# ═════════════════════════════════════════════════════════════════════════════
# The universe of discourse is the complete numeric range over which a
# fuzzy variable is defined. We use np.arange for discrete sampling.

# Input 1: Load Weight  → 0–10 kg,  resolution 0.1 kg
# Input 2: Dirt Level   → 0–100 %,  resolution 1 %
# Output : Wash Time    → 0–120 min, resolution 1 min

load_weight_range = np.arange(0, 10.1, 0.1)    # [0.0, 0.1, ..., 10.0]
dirt_level_range  = np.arange(0, 101,  1)       # [0, 1, ..., 100]
wash_time_range   = np.arange(0, 121,  1)       # [0, 1, ..., 120]

# ─────────────────────────────────────────────────────────────────────────────
# Declare Fuzzy Variables using skfuzzy's Antecedent / Consequent wrappers
# Antecedent = Input variable
# Consequent = Output variable
# ─────────────────────────────────────────────────────────────────────────────
load_weight = ctrl.Antecedent(load_weight_range, 'load_weight')  # Input 1
dirt_level  = ctrl.Antecedent(dirt_level_range,  'dirt_level')   # Input 2
wash_time   = ctrl.Consequent(wash_time_range,   'wash_time')    # Output


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 2 — MEMBERSHIP FUNCTIONS (MFs)
# ═════════════════════════════════════════════════════════════════════════════
#
# Membership functions map a crisp value to a degree of membership in [0, 1].
# We use:
#   • Triangular MF  — fuzz.trimf(x, [a, b, c])
#       - Rises  linearly from 0 at x=a to 1 at x=b
#       - Falls  linearly from 1 at x=b to 0 at x=c
#   • Trapezoidal MF — fuzz.trapmf(x, [a, b, c, d])
#       - Rises  linearly from 0 at x=a to 1 at x=b
#       - Flat   at 1 between x=b and x=c
#       - Falls  linearly from 1 at x=c to 0 at x=d
#
# Boundary terms (Light, Low, Very Long) use trapezoidal MFs with a flat
# shoulder at the extreme edge, to ensure 100% membership at the limits.
# Interior terms use purely triangular MFs.
# ─────────────────────────────────────────────────────────────────────────────

# ── LOAD WEIGHT MFs ──────────────────────────────────────────────────────────
#
#   Light   : Trapezoid [0, 0, 2, 5]   → Full membership 0–2 kg
#   Medium  : Triangle  [2, 5, 8]      → Peak at 5 kg
#   Heavy   : Trapezoid [5, 8, 10, 10] → Full membership 8–10 kg
#
#     1 |████▄       ▲       ▄████|
#       |    ▀▄     / \     /▀    |
#       |      ▀▄  /   \  /▀      |
#       |        ▀/     \/        |
#     0 +──────────────────────────> kg
#       0    2    4    6    8   10

load_weight['light']  = fuzz.trapmf(load_weight.universe, [0,  0, 2, 5])
load_weight['medium'] = fuzz.trimf( load_weight.universe, [2,  5, 8])
load_weight['heavy']  = fuzz.trapmf(load_weight.universe, [5,  8, 10, 10])

# ── DIRT LEVEL MFs ───────────────────────────────────────────────────────────
#
#   Low    : Trapezoid [0,  0,  20, 50]   → Full membership 0–20%
#   Medium : Triangle  [20, 50, 80]       → Peak at 50%
#   High   : Trapezoid [50, 80, 100, 100] → Full membership 80–100%

dirt_level['low']    = fuzz.trapmf(dirt_level.universe, [0,  0,  20, 50])
dirt_level['medium'] = fuzz.trimf( dirt_level.universe, [20, 50, 80])
dirt_level['high']   = fuzz.trapmf(dirt_level.universe, [50, 80, 100, 100])

# ── WASH TIME MFs ────────────────────────────────────────────────────────────
#
#   Short     : Trapezoid [0,  0,  20, 40]    → Full membership 0–20 min
#   Normal    : Triangle  [20, 45, 70]        → Peak at 45 min
#   Long      : Triangle  [60, 80, 100]       → Peak at 80 min
#   Very Long : Trapezoid [90, 105, 120, 120] → Full membership 105–120 min

wash_time['short']     = fuzz.trapmf(wash_time.universe, [0,   0,  20,  40])
wash_time['normal']    = fuzz.trimf( wash_time.universe, [20,  45,  70])
wash_time['long']      = fuzz.trimf( wash_time.universe, [60,  80, 100])
wash_time['very_long'] = fuzz.trapmf(wash_time.universe, [90, 105, 120, 120])

# Defuzzification method: centroid (centre-of-gravity)
wash_time.defuzzify_method = 'centroid'


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 3 — RULE BASE
# ═════════════════════════════════════════════════════════════════════════════
#
# The rule base encodes domain knowledge as IF-THEN linguistic rules.
# Each rule combines one Load term and one Dirt term → one Wash Time term.
#
# DESIGN RATIONALE (Professor-level justification):
# ─────────────────────────────────────────────────
# R1: Light + Low   → Short
#     Minimum soiling on small load → bare minimum wash time.
# R2: Light + Medium → Normal
#     Despite light load, moderate dirt demands a proper wash.
# R3: Light + High   → Long
#     Heavily soiled delicates need extended rinsing, though gentle.
# R4: Medium + Low   → Normal
#     Average load, clean clothes → standard cycle.
# R5: Medium + Medium → Normal
#     Typical laundry scenario → standard wash justifies Normal.
# R6: Medium + High  → Long
#     A full drum of very dirty clothes requires extended wash.
# R7: Heavy + Low    → Normal
#     Heavy mechanical load itself demands adequate water agitation time.
# R8: Heavy + Medium → Long
#     Heavy load + dirty = combination needing thorough treatment.
# R9: Heavy + High   → Very Long
#     Worst case scenario: full capacity, maximum soiling → maximum time.
#
# RULE TABLE:
# ┌────────────┬────────────┬────────────┬────────────┐
# │  Load\Dirt │    Low     │   Medium   │    High    │
# ├────────────┼────────────┼────────────┼────────────┤
# │   Light    │   Short    │   Normal   │    Long    │
# │   Medium   │   Normal   │   Normal   │    Long    │
# │   Heavy    │   Normal   │    Long    │  Very Long │
# └────────────┴────────────┴────────────┴────────────┘
# ─────────────────────────────────────────────────────────────────────────────

rule1  = ctrl.Rule(load_weight['light']  & dirt_level['low'],    wash_time['short'])
rule2  = ctrl.Rule(load_weight['light']  & dirt_level['medium'], wash_time['normal'])
rule3  = ctrl.Rule(load_weight['light']  & dirt_level['high'],   wash_time['long'])
rule4  = ctrl.Rule(load_weight['medium'] & dirt_level['low'],    wash_time['normal'])
rule5  = ctrl.Rule(load_weight['medium'] & dirt_level['medium'], wash_time['normal'])
rule6  = ctrl.Rule(load_weight['medium'] & dirt_level['high'],   wash_time['long'])
rule7  = ctrl.Rule(load_weight['heavy']  & dirt_level['low'],    wash_time['normal'])
rule8  = ctrl.Rule(load_weight['heavy']  & dirt_level['medium'], wash_time['long'])
rule9  = ctrl.Rule(load_weight['heavy']  & dirt_level['high'],   wash_time['very_long'])

ALL_RULES = [rule1, rule2, rule3, rule4, rule5, rule6, rule7, rule8, rule9]


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 4 — CONTROL SYSTEM & SIMULATION
# ═════════════════════════════════════════════════════════════════════════════
# skfuzzy uses ControlSystem to link rules, and ControlSystemSimulation to
# perform inference. Inputs are set via .input[], output read via .output[].

washing_ctrl   = ctrl.ControlSystem(ALL_RULES)
washing_sim    = ctrl.ControlSystemSimulation(washing_ctrl)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 5 — INFERENCE FUNCTION
# ═════════════════════════════════════════════════════════════════════════════

def compute_wash_time(weight_kg: float, dirt_pct: float) -> float:
    """
    Perform Mamdani fuzzy inference and return defuzzified wash time.

    Parameters
    ----------
    weight_kg : float  — Load weight  in kg  (0 – 10)
    dirt_pct  : float  — Dirt level   in %   (0 – 100)

    Returns
    -------
    float — Wash time in minutes (defuzzified via centroid)

    Inference steps (internally handled by skfuzzy):
    1. Fuzzify weight_kg and dirt_pct through each MF → membership degrees
    2. Evaluate each rule using AND = MIN operator (Mamdani)
    3. Clip each output MF at the firing strength (implication = MIN)
    4. Aggregate all clipped output MFs using MAX (union)
    5. Defuzzify the aggregated fuzzy set using centroid:
           Centroid = Σ(x * μ(x)) / Σ(μ(x))
    """
    # Clamp inputs to valid universe range
    weight_kg = float(np.clip(weight_kg, 0, 10))
    dirt_pct  = float(np.clip(dirt_pct,  0, 100))

    washing_sim.input['load_weight'] = weight_kg
    washing_sim.input['dirt_level']  = dirt_pct
    washing_sim.compute()

    return washing_sim.output['wash_time']


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 6 — MEMBERSHIP FUNCTION PLOTS
# ═════════════════════════════════════════════════════════════════════════════

def plot_membership_functions(save: bool = True):
    """Plot all membership functions for the three fuzzy variables."""

    fig, axes = plt.subplots(3, 1, figsize=(10, 11))
    fig.suptitle(
        "Fuzzy Washing Machine Controller\nMembership Functions",
        fontsize=14, fontweight='bold', y=0.98
    )

    # ── Plot 1: Load Weight ──────────────────────────────────────────────────
    ax = axes[0]
    x = load_weight_range
    ax.plot(x, fuzz.trapmf(x, [0,  0, 2, 5]),  'b-',  lw=2, label='Light')
    ax.plot(x, fuzz.trimf( x, [2,  5, 8]),      'g-',  lw=2, label='Medium')
    ax.plot(x, fuzz.trapmf(x, [5,  8, 10, 10]), 'r-',  lw=2, label='Heavy')
    ax.fill_between(x, fuzz.trapmf(x, [0, 0, 2, 5]),  alpha=0.15, color='b')
    ax.fill_between(x, fuzz.trimf( x, [2, 5, 8]),      alpha=0.15, color='g')
    ax.fill_between(x, fuzz.trapmf(x, [5, 8, 10, 10]), alpha=0.15, color='r')
    ax.set_title('Input 1: Load Weight (kg)', fontsize=11)
    ax.set_xlabel('Load Weight (kg)')
    ax.set_ylabel('Membership Degree μ(x)')
    ax.set_xlim(0, 10); ax.set_ylim(-0.05, 1.15)
    ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)
    ax.annotate('[0,0,2,5]' , xy=(1, 0.8),  fontsize=8, color='b')
    ax.annotate('[2,5,8]'   , xy=(4.5, 0.7), fontsize=8, color='g')
    ax.annotate('[5,8,10,10]', xy=(7.2, 0.8), fontsize=8, color='r')

    # ── Plot 2: Dirt Level ───────────────────────────────────────────────────
    ax = axes[1]
    x = dirt_level_range
    ax.plot(x, fuzz.trapmf(x, [0,  0,  20, 50]), 'b-',  lw=2, label='Low')
    ax.plot(x, fuzz.trimf( x, [20, 50, 80]),      'g-',  lw=2, label='Medium')
    ax.plot(x, fuzz.trapmf(x, [50, 80, 100,100]), 'r-',  lw=2, label='High')
    ax.fill_between(x, fuzz.trapmf(x, [0,  0,  20, 50]),  alpha=0.15, color='b')
    ax.fill_between(x, fuzz.trimf( x, [20, 50, 80]),       alpha=0.15, color='g')
    ax.fill_between(x, fuzz.trapmf(x, [50, 80, 100, 100]), alpha=0.15, color='r')
    ax.set_title('Input 2: Dirt Level (%)', fontsize=11)
    ax.set_xlabel('Dirt Level (%)')
    ax.set_ylabel('Membership Degree μ(x)')
    ax.set_xlim(0, 100); ax.set_ylim(-0.05, 1.15)
    ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)

    # ── Plot 3: Wash Time ────────────────────────────────────────────────────
    ax = axes[2]
    x = wash_time_range
    ax.plot(x, fuzz.trapmf(x, [0,   0,  20,  40]),  'b-',  lw=2, label='Short')
    ax.plot(x, fuzz.trimf( x, [20,  45,  70]),       'g-',  lw=2, label='Normal')
    ax.plot(x, fuzz.trimf( x, [60,  80, 100]),       'm-',  lw=2, label='Long')
    ax.plot(x, fuzz.trapmf(x, [90, 105, 120, 120]),  'r-',  lw=2, label='Very Long')
    ax.fill_between(x, fuzz.trapmf(x, [0,   0,  20,  40]),  alpha=0.12, color='b')
    ax.fill_between(x, fuzz.trimf( x, [20,  45,  70]),       alpha=0.12, color='g')
    ax.fill_between(x, fuzz.trimf( x, [60,  80, 100]),       alpha=0.12, color='m')
    ax.fill_between(x, fuzz.trapmf(x, [90, 105, 120, 120]),  alpha=0.12, color='r')
    ax.set_title('Output: Wash Time (min)', fontsize=11)
    ax.set_xlabel('Wash Time (minutes)')
    ax.set_ylabel('Membership Degree μ(x)')
    ax.set_xlim(0, 120); ax.set_ylim(-0.05, 1.15)
    ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)

    plt.tight_layout(rect=[0, 0, 1, 0.97])

    if save:
        path = os.path.join(OUTPUT_DIR, "membership_functions.png")
        plt.savefig(path, dpi=150, bbox_inches='tight')
        print(f"[SAVED] Membership function plot → {path}")

    plt.show()


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 7 — 3D CONTROL SURFACE PLOT
# ═════════════════════════════════════════════════════════════════════════════

def plot_control_surface(save: bool = True, resolution: int = 25):
    """
    Generate and display the 3D control surface of the fuzzy system.

    The surface maps every (load_weight, dirt_level) combination to its
    defuzzified wash_time output, revealing the system's full behaviour.

    Parameters
    ----------
    save       : bool — Save PNG to outputs/
    resolution : int  — Grid sampling density (higher = smoother but slower)
    """
    print("[INFO] Computing control surface (this may take ~30 seconds)...")

    # Build a meshgrid of input combinations
    weight_vals = np.linspace(0, 10,  resolution)
    dirt_vals   = np.linspace(0, 100, resolution)
    W, D        = np.meshgrid(weight_vals, dirt_vals)
    Z           = np.zeros_like(W)

    # Evaluate the fuzzy system for each grid point
    for i in range(resolution):
        for j in range(resolution):
            try:
                Z[i, j] = compute_wash_time(W[i, j], D[i, j])
            except Exception:
                Z[i, j] = np.nan

    # 3D Plot
    fig = plt.figure(figsize=(12, 8))
    ax  = fig.add_subplot(111, projection='3d')

    surf = ax.plot_surface(W, D, Z,
                           cmap='RdYlGn_r',
                           linewidth=0.4,
                           antialiased=True,
                           alpha=0.92)

    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10,
                 label='Wash Time (min)', pad=0.1)

    ax.set_title(
        'Fuzzy Washing Machine — 3D Control Surface\n'
        'Output: Wash Time vs. Load Weight & Dirt Level',
        fontsize=12, fontweight='bold'
    )
    ax.set_xlabel('Load Weight (kg)',  fontsize=10, labelpad=8)
    ax.set_ylabel('Dirt Level (%)',    fontsize=10, labelpad=8)
    ax.set_zlabel('Wash Time (min)',   fontsize=10, labelpad=8)
    ax.set_zlim(0, 120)
    ax.view_init(elev=30, azim=-60)

    if save:
        path = os.path.join(OUTPUT_DIR, "control_surface_3d.png")
        plt.savefig(path, dpi=150, bbox_inches='tight')
        print(f"[SAVED] 3D control surface → {path}")

    plt.show()


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 8 — 2D HEATMAP (alternative surface view)
# ═════════════════════════════════════════════════════════════════════════════

def plot_heatmap(save: bool = True, resolution: int = 40):
    """2D heatmap of wash time over the input domain."""
    print("[INFO] Computing 2D heatmap ...")

    weight_vals = np.linspace(0, 10,  resolution)
    dirt_vals   = np.linspace(0, 100, resolution)
    W, D        = np.meshgrid(weight_vals, dirt_vals)
    Z           = np.zeros_like(W)

    for i in range(resolution):
        for j in range(resolution):
            try:
                Z[i, j] = compute_wash_time(W[i, j], D[i, j])
            except Exception:
                Z[i, j] = np.nan

    fig, ax = plt.subplots(figsize=(9, 6))
    hm = ax.contourf(W, D, Z, levels=20, cmap='RdYlGn_r')
    fig.colorbar(hm, ax=ax, label='Wash Time (minutes)')
    CS = ax.contour(W, D, Z, levels=10, colors='k', linewidths=0.5, alpha=0.5)
    ax.clabel(CS, inline=True, fontsize=7, fmt='%.0f min')

    ax.set_title(
        'Fuzzy Washing Machine — Control Surface Heatmap\n'
        'Wash Time (min) across Input Domain',
        fontsize=12, fontweight='bold'
    )
    ax.set_xlabel('Load Weight (kg)', fontsize=11)
    ax.set_ylabel('Dirt Level (%)',   fontsize=11)
    ax.grid(False)

    if save:
        path = os.path.join(OUTPUT_DIR, "control_surface_heatmap.png")
        plt.savefig(path, dpi=150, bbox_inches='tight')
        print(f"[SAVED] Heatmap → {path}")

    plt.show()


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 9 — TEST CASES WITH EXPLANATIONS
# ═════════════════════════════════════════════════════════════════════════════

def run_test_cases():
    """
    Execute a battery of test cases that cover all corners and center of the
    input domain. Print a formatted table with fuzzy classification and result.
    """

    # ── Define test cases: (weight_kg, dirt_pct, expected_category, scenario)
    test_cases = [
        # Corner cases
        (0.5, 5,    "Short",     "Near-empty drum, clean clothes (e.g., gym towel)"),
        (0.5, 90,   "Long",      "Very light but extremely dirty (e.g., paint rag)"),
        (9.5, 5,    "Normal",    "Full drum, lightly soiled workwear"),
        (9.5, 95,   "Very Long", "Full drum, heavily soiled (farm/industrial)"),
        # Nominal cases
        (5.0, 50,   "Normal",    "Typical household laundry — midpoint"),
        (3.0, 30,   "Normal",    "School uniform, lightly worn"),
        (7.0, 70,   "Long",      "Sports gear, moderately dirty"),
        (5.0, 85,   "Long",      "Gym clothes, heavily soiled"),
        # Edge transitions
        (2.0, 50,   "Normal",    "Light-Medium boundary weight, medium dirt"),
        (8.0, 50,   "Long",      "Medium-Heavy boundary, medium dirt"),
        (5.0, 20,   "Normal",    "Medium weight, Low-Medium dirt boundary"),
        (5.0, 80,   "Long",      "Medium weight, Medium-High dirt boundary"),
        # Extreme edge
        (0.0, 0.0,  "Short",     "Empty drum (minimum case)"),
        (10.0, 100, "Very Long", "Maximum load + Maximum dirt (stress test)"),
        (5.0, 0,    "Short",     "Medium load, perfectly clean (anomaly test)"),
    ]

    print("\n" + "="*100)
    print(f"{'FUZZY WASHING MACHINE CONTROLLER — TEST CASE RESULTS':^100}")
    print("="*100)
    print(f"{'#':<4} {'Weight(kg)':<12} {'Dirt(%)':<10} {'Wash Time (min)':<18} {'Expected':<12} {'Scenario'}")
    print("-"*100)

    for idx, (wt, dp, expected, scenario) in enumerate(test_cases, 1):
        result = compute_wash_time(wt, dp)
        flag   = "✓" if abs(result - _expected_midpoint(expected)) < 25 else "?"
        print(
            f"{idx:<4} {wt:<12.1f} {dp:<10.1f} "
            f"{result:<18.2f} {expected:<12} {scenario}"
        )

    print("-"*100)
    print("Note: Defuzzified centroid values are continuous — 'Expected' column "
          "shows qualitative region.\n")


def _expected_midpoint(label: str) -> float:
    """Return rough centroid midpoint for qualitative validation."""
    return {'Short': 20, 'Normal': 45, 'Long': 80, 'Very Long': 110}.get(label, 60)


# ═════════════════════════════════════════════════════════════════════════════
# SECTION 10 — SINGLE INFERENCE VISUALIZER
# ═════════════════════════════════════════════════════════════════════════════

def visualize_single_inference(weight_kg: float, dirt_pct: float, save: bool = True):
    """
    Show the full Mamdani inference process:
    - Fuzzified input degrees for each MF
    - Which rules fired and at what strength
    - Final defuzzified output on the wash_time axis
    """
    # ── Step 1: Fuzzification (compute membership degrees) ──────────────────
    x_w = load_weight_range
    x_d = dirt_level_range
    x_t = wash_time_range

    mf_light  = fuzz.trapmf(x_w, [0,  0, 2, 5])
    mf_medium = fuzz.trimf( x_w, [2,  5, 8])
    mf_heavy  = fuzz.trapmf(x_w, [5,  8, 10, 10])

    mf_low    = fuzz.trapmf(x_d, [0,  0,  20, 50])
    mf_mdirt  = fuzz.trimf( x_d, [20, 50, 80])
    mf_high   = fuzz.trapmf(x_d, [50, 80, 100, 100])

    mf_short  = fuzz.trapmf(x_t, [0,   0,  20,  40])
    mf_normal = fuzz.trimf( x_t, [20,  45,  70])
    mf_long   = fuzz.trimf( x_t, [60,  80, 100])
    mf_vlong  = fuzz.trapmf(x_t, [90, 105, 120, 120])

    # Interpolate membership degree at the crisp input points
    deg_light  = fuzz.interp_membership(x_w, mf_light,  weight_kg)
    deg_medium = fuzz.interp_membership(x_w, mf_medium, weight_kg)
    deg_heavy  = fuzz.interp_membership(x_w, mf_heavy,  weight_kg)

    deg_low    = fuzz.interp_membership(x_d, mf_low,   dirt_pct)
    deg_mdirt  = fuzz.interp_membership(x_d, mf_mdirt, dirt_pct)
    deg_high   = fuzz.interp_membership(x_d, mf_high,  dirt_pct)

    # ── Step 2: Rule Firing (AND = MIN) ─────────────────────────────────────
    fire = {
        'Short':    min(deg_light,  deg_low),
        'Normal_1': min(deg_light,  deg_mdirt),
        'Long_1':   min(deg_light,  deg_high),
        'Normal_2': min(deg_medium, deg_low),
        'Normal_3': min(deg_medium, deg_mdirt),
        'Long_2':   min(deg_medium, deg_high),
        'Normal_4': min(deg_heavy,  deg_low),
        'Long_3':   min(deg_heavy,  deg_mdirt),
        'Very Long':min(deg_heavy,  deg_high),
    }

    # ── Step 3: Implication + Aggregation (Mamdani: clip each output MF) ──
    agg_short  = np.fmin(fire['Short'],    mf_short)
    agg_normal = np.fmax(
                    np.fmax(np.fmin(fire['Normal_1'], mf_normal),
                            np.fmin(fire['Normal_2'], mf_normal)),
                    np.fmax(np.fmin(fire['Normal_3'], mf_normal),
                            np.fmin(fire['Normal_4'], mf_normal))
                 )
    agg_long   = np.fmax(
                    np.fmax(np.fmin(fire['Long_1'], mf_long),
                            np.fmin(fire['Long_2'], mf_long)),
                    np.fmin(fire['Long_3'], mf_long)
                 )
    agg_vlong  = np.fmin(fire['Very Long'], mf_vlong)

    # ── Step 4: Final Aggregated Set ────────────────────────────────────────
    aggregated = np.fmax(np.fmax(agg_short, agg_normal),
                         np.fmax(agg_long,  agg_vlong))

    # ── Step 5: Defuzzification ──────────────────────────────────────────────
    result_crisp = compute_wash_time(weight_kg, dirt_pct)

    # ── PLOT ─────────────────────────────────────────────────────────────────
    fig, axes = plt.subplots(3, 1, figsize=(11, 12))
    fig.suptitle(
        f"Mamdani Inference — Weight={weight_kg} kg | Dirt={dirt_pct}%\n"
        f"Defuzzified Wash Time = {result_crisp:.1f} minutes",
        fontsize=13, fontweight='bold'
    )

    # Panel A: Input – Load Weight with activation lines
    ax = axes[0]
    ax.plot(x_w, mf_light,  'b',  lw=1.5, label=f'Light  (μ={deg_light:.2f})')
    ax.plot(x_w, mf_medium, 'g',  lw=1.5, label=f'Medium (μ={deg_medium:.2f})')
    ax.plot(x_w, mf_heavy,  'r',  lw=1.5, label=f'Heavy  (μ={deg_heavy:.2f})')
    ax.axvline(weight_kg, color='k', lw=2, ls='--', label=f'Input={weight_kg} kg')
    ax.axhline(deg_light,  color='b', lw=1, ls=':', alpha=0.7)
    ax.axhline(deg_medium, color='g', lw=1, ls=':', alpha=0.7)
    ax.axhline(deg_heavy,  color='r', lw=1, ls=':', alpha=0.7)
    ax.set_title('Fuzzification: Load Weight'); ax.set_xlabel('kg')
    ax.set_ylabel('μ(x)'); ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 10); ax.set_ylim(-0.05, 1.15)

    # Panel B: Input – Dirt Level with activation lines
    ax = axes[1]
    ax.plot(x_d, mf_low,   'b',  lw=1.5, label=f'Low    (μ={deg_low:.2f})')
    ax.plot(x_d, mf_mdirt, 'g',  lw=1.5, label=f'Medium (μ={deg_mdirt:.2f})')
    ax.plot(x_d, mf_high,  'r',  lw=1.5, label=f'High   (μ={deg_high:.2f})')
    ax.axvline(dirt_pct, color='k', lw=2, ls='--', label=f'Input={dirt_pct}%')
    ax.set_title('Fuzzification: Dirt Level'); ax.set_xlabel('%')
    ax.set_ylabel('μ(x)'); ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 100); ax.set_ylim(-0.05, 1.15)

    # Panel C: Output – Aggregated Fuzzy Set + Centroid
    ax = axes[2]
    ax.plot(x_t, mf_short,  'b--',  lw=1,   alpha=0.5, label='Short (base)')
    ax.plot(x_t, mf_normal, 'g--',  lw=1,   alpha=0.5, label='Normal (base)')
    ax.plot(x_t, mf_long,   'm--',  lw=1,   alpha=0.5, label='Long (base)')
    ax.plot(x_t, mf_vlong,  'r--',  lw=1,   alpha=0.5, label='V.Long (base)')
    ax.fill_between(x_t, aggregated, alpha=0.4, color='orange', label='Aggregated')
    ax.plot(x_t, aggregated,         color='darkorange', lw=2)
    ax.axvline(result_crisp, color='navy', lw=2.5, ls='-.',
               label=f'Centroid = {result_crisp:.1f} min')
    ax.set_title('Defuzzification: Aggregated Output (Centroid Method)')
    ax.set_xlabel('Wash Time (minutes)'); ax.set_ylabel('μ(x)')
    ax.legend(loc='upper right'); ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 120); ax.set_ylim(-0.05, 1.15)

    plt.tight_layout(rect=[0, 0, 1, 0.95])

    if save:
        fname = (f"inference_w{int(weight_kg*10)}_d{int(dirt_pct)}.png"
                  .replace('.', '_'))
        path  = os.path.join(OUTPUT_DIR, fname)
        plt.savefig(path, dpi=150, bbox_inches='tight')
        print(f"[SAVED] Inference diagram → {path}")

    plt.show()
    return result_crisp


# ═════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═════════════════════════════════════════════════════════════════════════════

def _ask_float(prompt: str, lo: float, hi: float) -> float:
    """Ask the user for a float within [lo, hi], re-prompt on bad input."""
    while True:
        raw = input(prompt).strip()
        try:
            val = float(raw)
            if lo <= val <= hi:
                return val
            print(f"   ⚠  Please enter a value between {lo} and {hi}.")
        except ValueError:
            print("   ⚠  Invalid input — please type a number (e.g. 5.5).")


def _describe_weight(kg: float) -> str:
    if kg <= 3:   return "Light (a few items)"
    if kg <= 7:   return "Medium (typical daily laundry)"
    return "Heavy (full drum)"


def _describe_dirt(pct: float) -> str:
    if pct <= 25:  return "Low (barely soiled)"
    if pct <= 60:  return "Medium (normally dirty)"
    return "High (heavily soiled)"


def _describe_output(minutes: float) -> str:
    if minutes < 35:  return "Short  — quick rinse cycle"
    if minutes < 65:  return "Normal — standard wash cycle"
    if minutes < 95:  return "Long   — heavy-duty cycle"
    return "Very Long — maximum intensity cycle"


if __name__ == "__main__":
    print("\n" + "="*65)
    print("  FUZZY LOGIC WASHING MACHINE CONTROLLER")
    print("  Vishwakarma University | FSAPR Project 2026")
    print("="*65)
    print("\nThis tool calculates the ideal wash time for your laundry.")
    print("Answer the two questions below, then choose what to do next.\n")

    # ── Get user inputs ────────────────────────────────────────────────────
    print("─" * 50)
    print("QUESTION 1 — How heavy is the load?")
    print("  (0 kg = empty drum,  10 kg = completely full drum)")
    weight_kg = _ask_float("  Enter load weight in kg [0 – 10]: ", 0.0, 10.0)
    print(f"  ✔ Load category: {_describe_weight(weight_kg)}\n")

    print("─" * 50)
    print("QUESTION 2 — How dirty are the clothes?")
    print("  (0% = clean/barely worn,  100% = extremely soiled)")
    dirt_pct = _ask_float("  Enter dirt level in %  [0 – 100]: ", 0.0, 100.0)
    print(f"  ✔ Dirt category: {_describe_dirt(dirt_pct)}\n")

    # ── Compute result ─────────────────────────────────────────────────────
    print("─" * 50)
    print("  Running fuzzy inference ...", end=" ", flush=True)
    result = compute_wash_time(weight_kg, dirt_pct)
    print("done.\n")

    print("┌─────────────────────────────────────────────┐")
    print(f"│  Load Weight : {weight_kg:>5.1f} kg  →  {_describe_weight(weight_kg):<23}│")
    print(f"│  Dirt Level  : {dirt_pct:>5.1f} %   →  {_describe_dirt(dirt_pct):<23}│")
    print("│                                             │")
    print(f"│  ★ WASH TIME : {result:>6.1f} minutes               │")
    print(f"│    Category  : {_describe_output(result):<29}│")
    print("└─────────────────────────────────────────────┘\n")

    # ── Menu ───────────────────────────────────────────────────────────────
    print("What would you like to do next?\n")
    print("  [1] Show membership function plots")
    print("  [2] Show step-by-step inference diagram for these inputs")
    print("  [3] Generate 3D control surface")
    print("  [4] Run all 15 test cases")
    print("  [5] Try different inputs")
    print("  [0] Exit\n")

    while True:
        choice = input("  Enter option number: ").strip()

        if choice == "1":
            print("  Plotting membership functions ...")
            plot_membership_functions(save=True)

        elif choice == "2":
            print(f"  Showing inference for ({weight_kg} kg, {dirt_pct}%) ...")
            visualize_single_inference(weight_kg, dirt_pct, save=True)

        elif choice == "3":
            print("  Generating 3D control surface (takes ~30 sec) ...")
            plot_control_surface(save=True, resolution=25)

        elif choice == "4":
            run_test_cases()

        elif choice == "5":
            print()
            weight_kg = _ask_float("  New load weight in kg [0 – 10]: ", 0.0, 10.0)
            dirt_pct  = _ask_float("  New dirt level in %  [0 – 100]: ", 0.0, 100.0)
            result    = compute_wash_time(weight_kg, dirt_pct)
            print(f"\n  ★ WASH TIME = {result:.1f} minutes  ({_describe_output(result)})\n")

        elif choice == "0":
            print("\n  Goodbye!\n")
            break

        else:
            print("  ⚠  Please enter 0–5.")

        print()
        print("  [1] MF plots  [2] Inference  [3] 3D surface  [4] Test cases "
              " [5] New inputs  [0] Exit")

