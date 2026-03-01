"""
================================================================================
FILE    : gui_controller.py
PROJECT : Fuzzy Logic-Based Washing Machine Controller
PURPOSE : Interactive Tkinter GUI with real-time sliders, live graph, and
          step-by-step inference display.
================================================================================

This GUI allows the user to:
  1. Drag sliders for Load Weight and Dirt Level
  2. Instantly see the calculated Wash Time
  3. View a live bar chart showing fired rule strengths
  4. View the aggregated fuzzy output set with the centroid marker
  5. Run all test cases and view results in a table

RUN:
  python gui_controller.py
  (from the project root or src/ directory)

DEPENDENCIES:
  tkinter (built-in), matplotlib, numpy, scikit-fuzzy
================================================================================
"""

# ─────────────────────────────────────────────────────────────────────────────
# IMPORTS
# ─────────────────────────────────────────────────────────────────────────────
import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use("TkAgg")                       # Must be set before pyplot import
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import os, sys

# ─────────────────────────────────────────────────────────────────────────────
# PATH SETUP — allow running from src/ directly or from project root
# ─────────────────────────────────────────────────────────────────────────────
THIS_DIR   = os.path.dirname(os.path.abspath(__file__))
SRC_DIR    = THIS_DIR if os.path.basename(THIS_DIR) == "src" else os.path.join(THIS_DIR, "src")
BASE_DIR   = os.path.dirname(THIS_DIR) if os.path.basename(THIS_DIR) == "src" else THIS_DIR
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

# ─────────────────────────────────────────────────────────────────────────────
# IMPORT THE FUZZY ENGINE  (re-uses all MFs, rules, simulation objects)
# ─────────────────────────────────────────────────────────────────────────────
from fuzzy_washing_machine import (
    compute_wash_time,
    load_weight_range, dirt_level_range, wash_time_range,
    load_weight, dirt_level, wash_time
)
import skfuzzy as fuzz


# ═════════════════════════════════════════════════════════════════════════════
# HELPER — RE-COMPUTE MEMBERSHIP DEGREES AND RULE STRENGTHS
# ═════════════════════════════════════════════════════════════════════════════

def get_inference_details(weight_kg: float, dirt_pct: float) -> dict:
    """
    Manually compute all membership degrees and rule firing strengths
    for display in the GUI without triggering the full simulation loop.
    """
    x_w = load_weight_range
    x_d = dirt_level_range
    x_t = wash_time_range

    # Input MFs
    mf_w = {
        'light' : fuzz.trapmf(x_w, [0, 0, 2, 5]),
        'medium': fuzz.trimf( x_w, [2, 5, 8]),
        'heavy' : fuzz.trapmf(x_w, [5, 8, 10, 10]),
    }
    mf_d = {
        'low'   : fuzz.trapmf(x_d, [0,  0,  20, 50]),
        'medium': fuzz.trimf( x_d, [20, 50, 80]),
        'high'  : fuzz.trapmf(x_d, [50, 80, 100, 100]),
    }
    mf_t = {
        'short'    : fuzz.trapmf(x_t, [0,   0,  20,  40]),
        'normal'   : fuzz.trimf( x_t, [20,  45,  70]),
        'long'     : fuzz.trimf( x_t, [60,  80, 100]),
        'very_long': fuzz.trapmf(x_t, [90, 105, 120, 120]),
    }

    # Membership degrees at crisp inputs
    dw = {k: fuzz.interp_membership(x_w, v, weight_kg) for k, v in mf_w.items()}
    dd = {k: fuzz.interp_membership(x_d, v, dirt_pct)  for k, v in mf_d.items()}

    # Rule firing strengths (AND = MIN)
    rules = {
        'R1 Light+Low→Short'      : min(dw['light'],  dd['low']),
        'R2 Light+Med→Normal'     : min(dw['light'],  dd['medium']),
        'R3 Light+High→Long'      : min(dw['light'],  dd['high']),
        'R4 Med+Low→Normal'       : min(dw['medium'], dd['low']),
        'R5 Med+Med→Normal'       : min(dw['medium'], dd['medium']),
        'R6 Med+High→Long'        : min(dw['medium'], dd['high']),
        'R7 Heavy+Low→Normal'     : min(dw['heavy'],  dd['low']),
        'R8 Heavy+Med→Long'       : min(dw['heavy'],  dd['medium']),
        'R9 Heavy+High→V.Long'    : min(dw['heavy'],  dd['high']),
    }

    # Aggregated output set
    agg_short  = np.fmin(rules['R1 Light+Low→Short'],   mf_t['short'])
    n_agg = np.fmax(
        np.fmax(np.fmin(rules['R2 Light+Med→Normal'],  mf_t['normal']),
                np.fmin(rules['R4 Med+Low→Normal'],    mf_t['normal'])),
        np.fmax(np.fmin(rules['R5 Med+Med→Normal'],    mf_t['normal']),
                np.fmin(rules['R7 Heavy+Low→Normal'],  mf_t['normal']))
    )
    l_agg = np.fmax(
        np.fmax(np.fmin(rules['R3 Light+High→Long'],   mf_t['long']),
                np.fmin(rules['R6 Med+High→Long'],     mf_t['long'])),
        np.fmin(rules['R8 Heavy+Med→Long'],            mf_t['long'])
    )
    vl_agg = np.fmin(rules['R9 Heavy+High→V.Long'], mf_t['very_long'])
    aggregated = np.fmax(np.fmax(agg_short, n_agg), np.fmax(l_agg, vl_agg))

    return {
        'dw'        : dw,
        'dd'        : dd,
        'rules'     : rules,
        'aggregated': aggregated,
        'mf_t'      : mf_t,
        'x_t'       : x_t,
    }


# ═════════════════════════════════════════════════════════════════════════════
# MAIN GUI CLASS
# ═════════════════════════════════════════════════════════════════════════════

class WashingMachineGUI:
    """
    Interactive Fuzzy Washing Machine Controller GUI.

    Layout:
    ┌─────────────────────────────────────────────────────────────┐
    │                    TITLE BAR                                │
    ├─────────────────┬─────────────────────────────────────────┤
    │  CONTROL PANEL  │              PLOT AREA                   │
    │  (sliders +     │  Tab 1: Rule Fire Strengths (bar chart)  │
    │   output label) │  Tab 2: Aggregated Output (line chart)   │
    │                 │  Tab 3: MF Plots                         │
    ├─────────────────┴─────────────────────────────────────────┤
    │              TEST CASES TABLE                               │
    └─────────────────────────────────────────────────────────────┘
    """

    # ── COLOUR PALETTE ───────────────────────────────────────────────────────
    BG_DARK    = "#1E1E2E"
    BG_PANEL   = "#2A2A3E"
    BG_CARD    = "#313150"
    ACCENT     = "#7C9EFF"
    ACCENT2    = "#FF7C9E"
    TEXT_WHITE = "#EAEAF4"
    TEXT_GRAY  = "#A0A0CC"
    BTN_BG     = "#4A4A7A"
    BTN_ACT    = "#6A6AAA"
    GREEN      = "#55E8A2"
    YELLOW     = "#FFD966"
    RED        = "#FF6B6B"

    def __init__(self, root: tk.Tk):
        self.root = root
        self._configure_window()
        self._build_ui()
        self._update_display(None)      # Initial render

    # ── WINDOW CONFIGURATION ─────────────────────────────────────────────────
    def _configure_window(self):
        self.root.title("Fuzzy Logic Washing Machine Controller  |  FSAPR Project 2026")
        self.root.configure(bg=self.BG_DARK)
        self.root.geometry("1280x820")
        self.root.minsize(1000, 700)
        self.root.resizable(True, True)

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook",      background=self.BG_PANEL, borderwidth=0)
        style.configure("TNotebook.Tab",  background=self.BG_CARD,
                        foreground=self.TEXT_GRAY, padding=[12, 5], font=('Consolas', 9))
        style.map("TNotebook.Tab",
                  background=[("selected", self.BTN_BG)],
                  foreground=[("selected", self.TEXT_WHITE)])
        style.configure("Treeview",       background=self.BG_PANEL,
                        foreground=self.TEXT_WHITE, fieldbackground=self.BG_PANEL,
                        font=('Consolas', 9), rowheight=22)
        style.configure("Treeview.Heading", background=self.BTN_BG,
                        foreground=self.TEXT_WHITE, font=('Consolas', 9, 'bold'))
        style.map("Treeview", background=[("selected", self.ACCENT)])
        style.configure("Vertical.TScrollbar", background=self.BG_CARD)

    # ── MAIN UI BUILD ─────────────────────────────────────────────────────────
    def _build_ui(self):
        # --- Title bar -----------------------------------------------------
        title_frame = tk.Frame(self.root, bg=self.BG_PANEL, height=55)
        title_frame.pack(fill='x', side='top')
        title_frame.pack_propagate(False)
        tk.Label(
            title_frame,
            text="⚙  FUZZY LOGIC WASHING MACHINE CONTROLLER",
            font=('Consolas', 15, 'bold'), bg=self.BG_PANEL, fg=self.ACCENT
        ).pack(side='left', padx=20, pady=10)
        tk.Label(
            title_frame,
            text="Vishwakarma University  |  FSAPR Project  |  2026",
            font=('Consolas', 9), bg=self.BG_PANEL, fg=self.TEXT_GRAY
        ).pack(side='right', padx=20)

        # --- Main content area (left panel + right notebook) ---------------
        main_frame = tk.Frame(self.root, bg=self.BG_DARK)
        main_frame.pack(fill='both', expand=True, padx=10, pady=(5, 0))

        self._build_left_panel(main_frame)
        self._build_right_notebook(main_frame)

        # --- Bottom test case table ----------------------------------------
        self._build_test_table()

    # ── LEFT CONTROL PANEL ───────────────────────────────────────────────────
    def _build_left_panel(self, parent):
        left = tk.Frame(parent, bg=self.BG_PANEL, width=310)
        left.pack(side='left', fill='y', padx=(0, 8), pady=0)
        left.pack_propagate(False)

        # Section: Inputs
        self._section_label(left, "INPUT PARAMETERS")

        # ── Slider 1: Load Weight ──────────────────────────────────────────
        self._slider_block(
            left,
            label="Load Weight",
            unit="kg",
            from_=0, to=10, resolution=0.1,
            default=5.0,
            attr_var='weight_var',
            attr_lbl='weight_lbl',
            color=self.ACCENT
        )

        # ── Slider 2: Dirt Level ───────────────────────────────────────────
        self._slider_block(
            left,
            label="Dirt Level",
            unit="%",
            from_=0, to=100, resolution=1,
            default=50,
            attr_var='dirt_var',
            attr_lbl='dirt_lbl',
            color=self.ACCENT2
        )

        # ── Output Display Card ────────────────────────────────────────────
        self._section_label(left, "COMPUTED OUTPUT")
        out_card = tk.Frame(left, bg=self.BG_CARD, bd=0)
        out_card.pack(fill='x', padx=14, pady=6)

        tk.Label(out_card, text="WASH TIME", font=('Consolas', 9, 'bold'),
                 bg=self.BG_CARD, fg=self.TEXT_GRAY).pack(pady=(10, 2))
        self.output_lbl = tk.Label(
            out_card, text="--.-  min",
            font=('Consolas', 32, 'bold'), bg=self.BG_CARD, fg=self.GREEN
        )
        self.output_lbl.pack(pady=(2, 4))
        self.output_category = tk.Label(
            out_card, text="Category: —",
            font=('Consolas', 10), bg=self.BG_CARD, fg=self.YELLOW
        )
        self.output_category.pack(pady=(0, 10))

        # ── Membership degree display ──────────────────────────────────────
        self._section_label(left, "FUZZIFIED INPUTS")
        self.fuzz_frame = tk.Frame(left, bg=self.BG_PANEL)
        self.fuzz_frame.pack(fill='x', padx=14)
        self.fuzz_labels = {}
        fuzz_items = [
            ("W: Light",  self.ACCENT),  ("W: Medium", self.ACCENT),
            ("W: Heavy",  self.ACCENT),  ("D: Low",    self.ACCENT2),
            ("D: Medium", self.ACCENT2), ("D: High",   self.ACCENT2),
        ]
        for text, clr in fuzz_items:
            row = tk.Frame(self.fuzz_frame, bg=self.BG_PANEL)
            row.pack(fill='x', pady=1)
            tk.Label(row, text=f"{text:<12}", font=('Consolas', 8),
                     bg=self.BG_PANEL, fg=self.TEXT_GRAY, width=12, anchor='w'
                     ).pack(side='left')
            bar_canvas = tk.Canvas(row, height=14, bg=self.BG_CARD,
                                   highlightthickness=0, width=130)
            bar_canvas.pack(side='left', padx=(4, 4))
            val_lbl = tk.Label(row, text="0.000", font=('Consolas', 8),
                               bg=self.BG_PANEL, fg=clr, width=5)
            val_lbl.pack(side='left')
            self.fuzz_labels[text] = (bar_canvas, val_lbl, clr)

        # ── Buttons ───────────────────────────────────────────────────────
        self._section_label(left, "ACTIONS")
        btn_frame = tk.Frame(left, bg=self.BG_PANEL)
        btn_frame.pack(fill='x', padx=14, pady=4)

        self._btn(btn_frame, "Save All Plots",   self._save_all_plots)
        self._btn(btn_frame, "Run Test Cases",   self._populate_test_table)
        self._btn(btn_frame, "Reset Sliders",    self._reset_sliders)
        self._btn(btn_frame, "About",            self._show_about)

    # ── RIGHT NOTEBOOK (plots) ────────────────────────────────────────────────
    def _build_right_notebook(self, parent):
        nb = ttk.Notebook(parent)
        nb.pack(side='left', fill='both', expand=True)

        # Tab 1: Rule Firing Strengths
        tab1 = tk.Frame(nb, bg=self.BG_DARK)
        nb.add(tab1, text="  Rule Strengths  ")
        self.fig_rules, self.ax_rules = plt.subplots(figsize=(7, 4.2))
        self.fig_rules.patch.set_facecolor(self.BG_DARK)
        self.canvas_rules = FigureCanvasTkAgg(self.fig_rules, master=tab1)
        self.canvas_rules.get_tk_widget().pack(fill='both', expand=True)

        # Tab 2: Aggregated Output
        tab2 = tk.Frame(nb, bg=self.BG_DARK)
        nb.add(tab2, text="  Inference Output  ")
        self.fig_output, self.ax_output = plt.subplots(figsize=(7, 4.2))
        self.fig_output.patch.set_facecolor(self.BG_DARK)
        self.canvas_output = FigureCanvasTkAgg(self.fig_output, master=tab2)
        self.canvas_output.get_tk_widget().pack(fill='both', expand=True)

        # Tab 3: MF Viewer
        tab3 = tk.Frame(nb, bg=self.BG_DARK)
        nb.add(tab3, text="  MF Reference  ")
        self._build_mf_tab(tab3)

    def _build_mf_tab(self, parent):
        """Static membership function reference plot embedded in notebook tab."""
        fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
        fig.patch.set_facecolor(self.BG_DARK)
        fig.suptitle("Membership Function Reference", color=self.TEXT_WHITE,
                     fontsize=10)

        ax_style = dict(facecolor=self.BG_PANEL)

        # Load Weight
        ax = axes[0]; ax.set(**ax_style)
        x = load_weight_range
        ax.plot(x, fuzz.trapmf(x,[0,0,2,5]),  'b-', lw=2, label='Light')
        ax.plot(x, fuzz.trimf( x,[2,5,8]),     'g-', lw=2, label='Medium')
        ax.plot(x, fuzz.trapmf(x,[5,8,10,10]), 'r-', lw=2, label='Heavy')
        ax.set_title('Load Weight (kg)', color=self.TEXT_WHITE, fontsize=8)
        ax.set_facecolor(self.BG_PANEL)
        ax.tick_params(colors=self.TEXT_GRAY, labelsize=7)
        ax.spines[:].set_color(self.BG_CARD)
        ax.legend(fontsize=7, facecolor=self.BG_CARD,
                  labelcolor=self.TEXT_WHITE)

        # Dirt Level
        ax = axes[1]; ax.set(**ax_style)
        x = dirt_level_range
        ax.plot(x, fuzz.trapmf(x,[0,0,20,50]),   'b-', lw=2, label='Low')
        ax.plot(x, fuzz.trimf( x,[20,50,80]),      'g-', lw=2, label='Medium')
        ax.plot(x, fuzz.trapmf(x,[50,80,100,100]), 'r-', lw=2, label='High')
        ax.set_title('Dirt Level (%)', color=self.TEXT_WHITE, fontsize=8)
        ax.set_facecolor(self.BG_PANEL)
        ax.tick_params(colors=self.TEXT_GRAY, labelsize=7)
        ax.spines[:].set_color(self.BG_CARD)
        ax.legend(fontsize=7, facecolor=self.BG_CARD, labelcolor=self.TEXT_WHITE)

        # Wash Time
        ax = axes[2]; ax.set(**ax_style)
        x = wash_time_range
        ax.plot(x, fuzz.trapmf(x,[0,0,20,40]),    'b-', lw=2, label='Short')
        ax.plot(x, fuzz.trimf( x,[20,45,70]),       'g-', lw=2, label='Normal')
        ax.plot(x, fuzz.trimf( x,[60,80,100]),      'm-', lw=2, label='Long')
        ax.plot(x, fuzz.trapmf(x,[90,105,120,120]), 'r-', lw=2, label='V.Long')
        ax.set_title('Wash Time (min)', color=self.TEXT_WHITE, fontsize=8)
        ax.set_facecolor(self.BG_PANEL)
        ax.tick_params(colors=self.TEXT_GRAY, labelsize=7)
        ax.spines[:].set_color(self.BG_CARD)
        ax.legend(fontsize=7, facecolor=self.BG_CARD, labelcolor=self.TEXT_WHITE)

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        canvas.draw()

    # ── BOTTOM TEST CASE TABLE ────────────────────────────────────────────────
    def _build_test_table(self):
        frame = tk.Frame(self.root, bg=self.BG_PANEL, height=180)
        frame.pack(fill='x', padx=10, pady=(4, 8))
        frame.pack_propagate(False)

        hdr = tk.Frame(frame, bg=self.BG_PANEL)
        hdr.pack(fill='x')
        tk.Label(hdr, text="TEST CASE RESULTS TABLE",
                 font=('Consolas', 9, 'bold'), bg=self.BG_PANEL,
                 fg=self.ACCENT).pack(side='left', padx=12, pady=4)
        tk.Label(hdr, text="(Click 'Run Test Cases' to populate)",
                 font=('Consolas', 8), bg=self.BG_PANEL,
                 fg=self.TEXT_GRAY).pack(side='left')

        cols = ('#', 'Weight(kg)', 'Dirt(%)', 'Wash Time(min)',
                'Category', 'Scenario')
        self.tree = ttk.Treeview(frame, columns=cols, show='headings', height=6)
        col_widths = [30, 95, 80, 130, 100, 400]
        for c, w in zip(cols, col_widths):
            self.tree.heading(c, text=c)
            self.tree.column(c,  width=w, anchor='center' if w < 300 else 'w')

        scrollbar = ttk.Scrollbar(frame, orient='vertical',
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.tree.pack(fill='both', expand=True, padx=2)

    # ── SLIDER FACTORY ────────────────────────────────────────────────────────
    def _slider_block(self, parent, label, unit, from_, to, resolution,
                      default, attr_var, attr_lbl, color):
        frame = tk.Frame(parent, bg=self.BG_PANEL)
        frame.pack(fill='x', padx=14, pady=6)

        top = tk.Frame(frame, bg=self.BG_PANEL)
        top.pack(fill='x')
        tk.Label(top, text=f"  {label}", font=('Consolas', 10, 'bold'),
                 bg=self.BG_PANEL, fg=color).pack(side='left')
        lbl = tk.Label(top, text=f"{default} {unit}",
                       font=('Consolas', 10, 'bold'),
                       bg=self.BG_PANEL, fg=self.TEXT_WHITE)
        lbl.pack(side='right', padx=6)
        setattr(self, attr_lbl, lbl)

        var = tk.DoubleVar(value=default)
        slider = tk.Scale(
            frame, variable=var, from_=from_, to=to, resolution=resolution,
            orient='horizontal', bg=self.BG_CARD, fg=self.TEXT_WHITE,
            troughcolor=self.BG_DARK, highlightthickness=0,
            activebackground=color, length=260, showvalue=False,
            command=self._update_display
        )
        slider.pack(fill='x', pady=(2, 0))

        tk.Label(frame, text=f"{from_} {unit}", font=('Consolas', 7),
                 bg=self.BG_PANEL, fg=self.TEXT_GRAY).pack(side='left')
        tk.Label(frame, text=f"{to} {unit}", font=('Consolas', 7),
                 bg=self.BG_PANEL, fg=self.TEXT_GRAY).pack(side='right')

        setattr(self, attr_var, var)

    # ── SECTION LABEL ─────────────────────────────────────────────────────────
    def _section_label(self, parent, text):
        fr = tk.Frame(parent, bg=self.BG_PANEL)
        fr.pack(fill='x', padx=14, pady=(12, 2))
        tk.Label(fr, text=f"▸ {text}", font=('Consolas', 8, 'bold'),
                 bg=self.BG_PANEL, fg=self.TEXT_GRAY).pack(side='left')
        tk.Frame(fr, bg=self.BTN_BG, height=1).pack(
            side='left', fill='x', expand=True, padx=(6, 0))

    # ── BUTTON FACTORY ────────────────────────────────────────────────────────
    def _btn(self, parent, text, command):
        tk.Button(
            parent, text=text, command=command,
            font=('Consolas', 8, 'bold'), bg=self.BTN_BG, fg=self.TEXT_WHITE,
            activebackground=self.BTN_ACT, activeforeground=self.TEXT_WHITE,
            relief='flat', bd=0, padx=8, pady=5, cursor='hand2'
        ).pack(fill='x', pady=3)

    # ═════════════════════════════════════════════════════════════════════════
    # CORE UPDATE CALLBACK — called on every slider move
    # ═════════════════════════════════════════════════════════════════════════
    def _update_display(self, _event):
        wt = self.weight_var.get()
        dp = self.dirt_var.get()

        # Update slider value labels
        self.weight_lbl.config(text=f"{wt:.1f} kg")
        self.dirt_lbl.config(  text=f"{dp:.0f} %")

        # ── Run fuzzy inference ────────────────────────────────────────────
        try:
            result = compute_wash_time(wt, dp)
        except Exception as e:
            self.output_lbl.config(text="Error", fg=self.RED)
            return

        # Update output label
        self.output_lbl.config(text=f"{result:.1f}  min", fg=self.GREEN)
        self.output_category.config(
            text=f"Category: {self._categorize(result)}", fg=self.YELLOW)

        # Get detailed breakdown
        details = get_inference_details(wt, dp)

        # ── Update fuzzification bars ──────────────────────────────────────
        mapping = {
            "W: Light" : details['dw']['light'],
            "W: Medium": details['dw']['medium'],
            "W: Heavy" : details['dw']['heavy'],
            "D: Low"   : details['dd']['low'],
            "D: Medium": details['dd']['medium'],
            "D: High"  : details['dd']['high'],
        }
        for key, (canvas, lbl, color) in self.fuzz_labels.items():
            val = mapping.get(key, 0)
            canvas.delete("all")
            bar_w = int(val * 130)
            if bar_w > 0:
                canvas.create_rectangle(0, 0, bar_w, 14,
                                        fill=color, outline="")
            lbl.config(text=f"{val:.3f}")

        # ── Update Rule Strength Bar Chart ────────────────────────────────
        self._plot_rule_strengths(details['rules'])

        # ── Update Aggregated Output Plot ─────────────────────────────────
        self._plot_inference_output(
            details['x_t'], details['aggregated'],
            details['mf_t'], result
        )

    # ── CATEGORISE OUTPUT ─────────────────────────────────────────────────────
    @staticmethod
    def _categorize(minutes: float) -> str:
        if minutes < 35:   return "Short     (0–40 min)"
        elif minutes < 65: return "Normal    (20–70 min)"
        elif minutes < 95: return "Long      (60–100 min)"
        else:              return "Very Long (90–120 min)"

    # ── RULE STRENGTH PLOT ────────────────────────────────────────────────────
    def _plot_rule_strengths(self, rules: dict):
        ax = self.ax_rules
        ax.clear()
        ax.set_facecolor(self.BG_PANEL)
        self.fig_rules.patch.set_facecolor(self.BG_DARK)

        names  = [k.split('→')[1].strip() + f"\n{k.split(' ')[0]}"
                  for k in rules.keys()]
        values = list(rules.values())

        bar_colors = []
        for v in values:
            if v < 0.1:   bar_colors.append('#3A3A5A')
            elif v < 0.4: bar_colors.append('#5577BB')
            elif v < 0.7: bar_colors.append('#55AADD')
            else:         bar_colors.append(self.GREEN)

        bars = ax.bar(names, values, color=bar_colors, edgecolor='none',
                      width=0.65)
        for bar, val in zip(bars, values):
            if val > 0.05:
                ax.text(bar.get_x() + bar.get_width()/2,
                        bar.get_height() + 0.02,
                        f"{val:.2f}", ha='center', va='bottom',
                        fontsize=7.5, color=self.TEXT_WHITE)

        ax.set_title(
            f"Rule Firing Strengths  "
            f"(Weight={self.weight_var.get():.1f} kg, "
            f"Dirt={self.dirt_var.get():.0f}%)",
            color=self.TEXT_WHITE, fontsize=9, pad=6
        )
        ax.set_xlabel("Rule", color=self.TEXT_GRAY, fontsize=8)
        ax.set_ylabel("Firing Strength α", color=self.TEXT_GRAY, fontsize=8)
        ax.set_ylim(0, 1.18)
        ax.tick_params(colors=self.TEXT_GRAY, labelsize=7)
        ax.spines[:].set_color(self.BG_CARD)
        ax.axhline(0, color=self.BG_CARD, lw=1)

        self.canvas_rules.draw()

    # ── AGGREGATED OUTPUT PLOT ────────────────────────────────────────────────
    def _plot_inference_output(self, x_t, aggregated, mf_t, result):
        ax = self.ax_output
        ax.clear()
        ax.set_facecolor(self.BG_PANEL)
        self.fig_output.patch.set_facecolor(self.BG_DARK)

        # Base MFs (faint)
        ax.plot(x_t, mf_t['short'],     'b--', lw=1, alpha=0.4, label='Short')
        ax.plot(x_t, mf_t['normal'],    'g--', lw=1, alpha=0.4, label='Normal')
        ax.plot(x_t, mf_t['long'],      'm--', lw=1, alpha=0.4, label='Long')
        ax.plot(x_t, mf_t['very_long'], 'r--', lw=1, alpha=0.4, label='V.Long')

        # Aggregated filled area
        ax.fill_between(x_t, aggregated, alpha=0.55, color='#FF8C42')
        ax.plot(x_t, aggregated, color='#FF8C42', lw=1.8)

        # Centroid line
        ax.axvline(result, color=self.GREEN, lw=2.5, ls='-.',
                   label=f'Centroid = {result:.1f} min')

        ax.set_title("Defuzzification — Aggregated Fuzzy Set",
                     color=self.TEXT_WHITE, fontsize=9)
        ax.set_xlabel("Wash Time (minutes)", color=self.TEXT_GRAY, fontsize=8)
        ax.set_ylabel("μ(x)", color=self.TEXT_GRAY, fontsize=8)
        ax.set_xlim(0, 120); ax.set_ylim(-0.05, 1.2)
        ax.legend(fontsize=7, facecolor=self.BG_CARD, labelcolor=self.TEXT_WHITE,
                  loc='upper right')
        ax.tick_params(colors=self.TEXT_GRAY, labelsize=7)
        ax.spines[:].set_color(self.BG_CARD)
        ax.grid(True, color=self.BG_CARD, alpha=0.5)

        self.canvas_output.draw()

    # ── TEST CASE TABLE POPULATION ────────────────────────────────────────────
    def _populate_test_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        test_cases = [
            (0.5,  5,   "Near-empty drum, clean clothes"),
            (0.5,  90,  "Very light but extremely dirty"),
            (9.5,  5,   "Full drum, lightly soiled"),
            (9.5,  95,  "Full drum, heavily soiled (stress test)"),
            (5.0,  50,  "Typical household laundry"),
            (3.0,  30,  "School uniform, lightly worn"),
            (7.0,  70,  "Sports gear, moderately dirty"),
            (5.0,  85,  "Gym clothes, heavily soiled"),
            (2.0,  50,  "Light-Medium boundary, medium dirt"),
            (8.0,  50,  "Medium-Heavy boundary, medium dirt"),
            (5.0,  20,  "Medium weight, Low-Medium boundary"),
            (5.0,  80,  "Medium weight, Med-High boundary"),
            (0.0,  0.0, "Empty drum (minimum)"),
            (10.0, 100, "Max load + Max dirt (extreme)"),
            (5.0,  0,   "Medium load, perfectly clean"),
        ]

        for idx, (wt, dp, scenario) in enumerate(test_cases, 1):
            time   = compute_wash_time(wt, dp)
            cat    = self._categorize(time)
            tag    = 'alt' if idx % 2 == 0 else ''
            self.tree.insert('', 'end',
                             values=(idx, f"{wt:.1f}", dp,
                                     f"{time:.2f}", cat, scenario),
                             tags=(tag,))

        self.tree.tag_configure('alt', background='#252535')

    # ── SAVE ALL PLOTS ────────────────────────────────────────────────────────
    def _save_all_plots(self):
        wt = self.weight_var.get()
        dp = self.dirt_var.get()
        try:
            self.fig_rules.savefig(
                os.path.join(OUTPUT_DIR, "gui_rule_strengths.png"),
                dpi=150, facecolor=self.BG_DARK)
            self.fig_output.savefig(
                os.path.join(OUTPUT_DIR, "gui_inference_output.png"),
                dpi=150, facecolor=self.BG_DARK)
            messagebox.showinfo(
                "Saved",
                f"Plots saved to:\n{OUTPUT_DIR}\n\n"
                "• gui_rule_strengths.png\n"
                "• gui_inference_output.png"
            )
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ── RESET ─────────────────────────────────────────────────────────────────
    def _reset_sliders(self):
        self.weight_var.set(5.0)
        self.dirt_var.set(50)
        self._update_display(None)

    # ── ABOUT ─────────────────────────────────────────────────────────────────
    def _show_about(self):
        messagebox.showinfo(
            "About — Fuzzy Washing Machine Controller",
            "Project   : Fuzzy Logic-Based Washing Machine Controller\n"
            "Author    : Sumeet Sangwan\n"
            "Institute : Vishwakarma University\n"
            "Subject   : FSAPR (2026)\n\n"
            "Method    : Mamdani FIS\n"
            "Inputs    : Load Weight (kg), Dirt Level (%)\n"
            "Output    : Wash Time (minutes)\n"
            "Defuzz    : Centroid (Centre-of-Gravity)\n\n"
            "Rules     : 9 (3×3 matrix)\n"
            "MF Types  : Triangular + Trapezoidal"
        )


# ═════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()
    app  = WashingMachineGUI(root)
    root.mainloop()
