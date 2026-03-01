"""
================================================================================
FILE    : app.py
PROJECT : Fuzzy Logic-Based Washing Machine Controller
PURPOSE : Streamlit web app — fully interactive, user-driven, runs in browser
RUN     : streamlit run src/app.py
================================================================================
"""

import streamlit as st
import numpy as np
import matplotlib
matplotlib.use("Agg")          # headless — required for Streamlit
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import sys, os

# ── path setup so app.py can import the engine from the same src/ folder ──────
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from fuzzy_washing_machine import (
    compute_wash_time,
    load_weight_range, dirt_level_range, wash_time_range,
)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title  = "Fuzzy Washing Machine Controller",
    page_icon   = "🫧",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS  (subtle polish, works with Streamlit's dark & light theme)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title   { font-size:2.1rem; font-weight:800; text-align:center;
                    color:#4DA6FF; margin-bottom:0; }
    .sub-title    { font-size:1rem; text-align:center; color:#888;
                    margin-bottom:1.2rem; }
    .result-box   { background:#0F3460; border-radius:12px; padding:20px 28px;
                    text-align:center; border:2px solid #4DA6FF; }
    .result-num   { font-size:3.2rem; font-weight:900; color:#4DFFB4; }
    .result-label { font-size:1.1rem; color:#AAD4FF; margin-top:4px; }
    .category-tag { display:inline-block; padding:5px 18px; border-radius:20px;
                    font-weight:700; font-size:1rem; margin-top:8px; }
    .cat-short    { background:#1E4D2B; color:#4DFFB4; }
    .cat-normal   { background:#1E3A5C; color:#4DA6FF; }
    .cat-long     { background:#4D3A00; color:#FFD966; }
    .cat-vlong    { background:#4D1E1E; color:#FF6B6B; }
    .explain-box  { background:#1A1A2E; border-left:4px solid #4DA6FF;
                    padding:12px 18px; border-radius:6px; margin:10px 0;
                    font-size:0.93rem; }
    .rule-active  { background:#0F2D0F; border-left:4px solid #4DFFB4;
                    padding:6px 14px; border-radius:4px; margin:3px 0; }
    .rule-weak    { background:#1A1A1A; border-left:4px solid #333;
                    padding:6px 14px; border-radius:4px; margin:3px 0;
                    color:#666; }
    hr.divider    { border-color:#2A2A3E; margin:1.5rem 0; }
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═════════════════════════════════════════════════════════════════════════════

def get_category(minutes: float) -> tuple[str, str, str]:
    """Return (label, css_class, plain_English_explanation)."""
    if minutes < 35:
        return ("Short  (< 35 min)",  "cat-short",
                "A quick rinse cycle is enough. Your load is light and barely dirty.")
    elif minutes < 65:
        return ("Normal  (35–65 min)", "cat-normal",
                "A standard wash cycle. Suitable for everyday laundry.")
    elif minutes < 95:
        return ("Long  (65–95 min)",   "cat-long",
                "A heavy-duty cycle. Your clothes need thorough cleaning.")
    else:
        return ("Very Long  (> 95 min)", "cat-vlong",
                "Maximum wash intensity. Full drum with heavily soiled clothes.")


def get_rule_strengths(weight_kg: float, dirt_pct: float) -> dict:
    """Return all 9 rule firing strengths with full labels."""
    x_w = load_weight_range
    x_d = dirt_level_range

    dw = {
        'Light' : fuzz.interp_membership(x_w, fuzz.trapmf(x_w,[0,0,2,5]),   weight_kg),
        'Medium': fuzz.interp_membership(x_w, fuzz.trimf( x_w,[2,5,8]),      weight_kg),
        'Heavy' : fuzz.interp_membership(x_w, fuzz.trapmf(x_w,[5,8,10,10]), weight_kg),
    }
    dd = {
        'Low'   : fuzz.interp_membership(x_d, fuzz.trapmf(x_d,[0,0,20,50]),    dirt_pct),
        'Medium': fuzz.interp_membership(x_d, fuzz.trimf( x_d,[20,50,80]),     dirt_pct),
        'High'  : fuzz.interp_membership(x_d, fuzz.trapmf(x_d,[50,80,100,100]),dirt_pct),
    }

    # Rule matrix and consequents
    rules_raw = {
        'R1: Light + Low → Short'       : (dw['Light'],  dd['Low'],    'Short'),
        'R2: Light + Medium → Normal'   : (dw['Light'],  dd['Medium'], 'Normal'),
        'R3: Light + High → Long'       : (dw['Light'],  dd['High'],   'Long'),
        'R4: Medium + Low → Normal'     : (dw['Medium'], dd['Low'],    'Normal'),
        'R5: Medium + Medium → Normal'  : (dw['Medium'], dd['Medium'], 'Normal'),
        'R6: Medium + High → Long'      : (dw['Medium'], dd['High'],   'Long'),
        'R7: Heavy + Low → Normal'      : (dw['Heavy'],  dd['Low'],    'Normal'),
        'R8: Heavy + Medium → Long'     : (dw['Heavy'],  dd['Medium'], 'Long'),
        'R9: Heavy + High → Very Long'  : (dw['Heavy'],  dd['High'],   'Very Long'),
    }

    result = {}
    for label, (a, b, consequent) in rules_raw.items():
        result[label] = {
            'strength'   : min(a, b),
            'consequent' : consequent,
            'mu_load'    : a,
            'mu_dirt'    : b,
        }
    return result, dw, dd


def mf_plot_all():
    """Return matplotlib figure of all 3 membership function plots."""
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
    fig.patch.set_facecolor('#0E1117')

    configs = [
        (axes[0], load_weight_range, 'Load Weight (kg)',
         [('#4DA6FF','trapmf',[0,0,2,5],'Light'),
          ('#4DFFB4','trimf', [2,5,8],  'Medium'),
          ('#FF6B9D','trapmf',[5,8,10,10],'Heavy')]),
        (axes[1], dirt_level_range, 'Dirt Level (%)',
         [('#4DA6FF','trapmf',[0,0,20,50],'Low'),
          ('#4DFFB4','trimf', [20,50,80], 'Medium'),
          ('#FF6B9D','trapmf',[50,80,100,100],'High')]),
        (axes[2], wash_time_range, 'Wash Time (min)',
         [('#4DA6FF','trapmf',[0,0,20,40],'Short'),
          ('#4DFFB4','trimf', [20,45,70], 'Normal'),
          ('#FFD966','trimf', [60,80,100],'Long'),
          ('#FF6B6B','trapmf',[90,105,120,120],'Very Long')]),
    ]

    for ax, x, title, mfs in configs:
        ax.set_facecolor('#1A1A2E')
        for color, func, params, label in mfs:
            if func == 'trapmf':
                y = fuzz.trapmf(x, params)
            else:
                y = fuzz.trimf(x, params)
            ax.plot(x, y, color=color, lw=2.2, label=label)
            ax.fill_between(x, y, alpha=0.12, color=color)
        ax.set_title(title, color='#AAD4FF', fontsize=10, pad=8)
        ax.set_ylabel('Membership μ(x)', color='#666', fontsize=8)
        ax.set_ylim(-0.05, 1.2)
        ax.tick_params(colors='#555', labelsize=8)
        for spine in ax.spines.values():
            spine.set_color('#2A2A3E')
        ax.legend(fontsize=8, facecolor='#1A1A2E',
                  labelcolor='white', framealpha=0.8)
        ax.grid(True, color='#2A2A3E', alpha=0.6)

    plt.tight_layout(pad=1.5)
    return fig


def inference_plot(weight_kg, dirt_pct, result_time, rule_strengths):
    """Return matplotlib figure showing aggregated output + centroid."""
    x_t = wash_time_range
    mf_short  = fuzz.trapmf(x_t, [0,   0,  20,  40])
    mf_normal = fuzz.trimf( x_t, [20,  45,  70])
    mf_long   = fuzz.trimf( x_t, [60,  80, 100])
    mf_vlong  = fuzz.trapmf(x_t, [90, 105, 120, 120])

    # Collect firing strengths by consequent
    alpha = {'Short':0, 'Normal':0, 'Long':0, 'Very Long':0}
    for info in rule_strengths.values():
        c = info['consequent']
        alpha[c] = max(alpha[c], info['strength'])

    agg_s  = np.fmin(alpha['Short'],     mf_short)
    agg_n  = np.fmin(alpha['Normal'],    mf_normal)
    agg_l  = np.fmin(alpha['Long'],      mf_long)
    agg_vl = np.fmin(alpha['Very Long'], mf_vlong)
    aggregated = np.fmax(np.fmax(agg_s, agg_n), np.fmax(agg_l, agg_vl))

    fig, ax = plt.subplots(figsize=(8, 3.5))
    fig.patch.set_facecolor('#0E1117')
    ax.set_facecolor('#1A1A2E')

    ax.plot(x_t, mf_short,  '--', color='#4DA6FF', lw=1, alpha=0.4, label='Short')
    ax.plot(x_t, mf_normal, '--', color='#4DFFB4', lw=1, alpha=0.4, label='Normal')
    ax.plot(x_t, mf_long,   '--', color='#FFD966', lw=1, alpha=0.4, label='Long')
    ax.plot(x_t, mf_vlong,  '--', color='#FF6B6B', lw=1, alpha=0.4, label='Very Long')

    ax.fill_between(x_t, aggregated, alpha=0.5, color='#FF8C42')
    ax.plot(x_t, aggregated, color='#FF8C42', lw=2, label='Aggregated Output')
    ax.axvline(result_time, color='#4DFFB4', lw=2.5, ls='-.',
               label=f'Centroid = {result_time:.1f} min')

    ax.set_title('Defuzzification — Aggregated Fuzzy Output Set',
                 color='#AAD4FF', fontsize=10)
    ax.set_xlabel('Wash Time (minutes)', color='#888', fontsize=9)
    ax.set_ylabel('μ(x)', color='#888', fontsize=9)
    ax.set_xlim(0, 120); ax.set_ylim(-0.05, 1.2)
    ax.tick_params(colors='#555', labelsize=8)
    for spine in ax.spines.values(): spine.set_color('#2A2A3E')
    ax.legend(fontsize=8, facecolor='#1A1A2E', labelcolor='white',
              framealpha=0.8, loc='upper right')
    ax.grid(True, color='#2A2A3E', alpha=0.6)

    plt.tight_layout()
    return fig


def rule_strength_plot(rule_strengths):
    """Return horizontal bar chart of rule strengths."""
    labels    = list(rule_strengths.keys())
    strengths = [v['strength'] for v in rule_strengths.values()]
    conseqs   = [v['consequent'] for v in rule_strengths.values()]

    color_map = {
        'Short'     : '#4DA6FF',
        'Normal'    : '#4DFFB4',
        'Long'      : '#FFD966',
        'Very Long' : '#FF6B6B',
    }
    colors = [color_map[c] if s > 0.001 else '#333' for c, s in zip(conseqs, strengths)]

    fig, ax = plt.subplots(figsize=(7, 4))
    fig.patch.set_facecolor('#0E1117')
    ax.set_facecolor('#1A1A2E')

    bars = ax.barh(labels, strengths, color=colors, edgecolor='none', height=0.55)
    for bar, val in zip(bars, strengths):
        if val > 0.02:
            ax.text(val + 0.01, bar.get_y() + bar.get_height()/2,
                    f'{val:.3f}', va='center', fontsize=8, color='white')

    ax.set_xlim(0, 1.15)
    ax.set_title('Rule Firing Strengths (α = MIN of both antecedents)',
                 color='#AAD4FF', fontsize=9)
    ax.set_xlabel('Firing Strength α', color='#888', fontsize=8)
    ax.tick_params(colors='#888', labelsize=8)
    ax.axvline(0, color='#2A2A3E')
    for spine in ax.spines.values(): spine.set_color('#2A2A3E')

    legend_patches = [mpatches.Patch(color=v, label=k) for k, v in color_map.items()]
    ax.legend(handles=legend_patches, fontsize=8, facecolor='#1A1A2E',
              labelcolor='white', framealpha=0.8, loc='lower right')
    ax.grid(axis='x', color='#2A2A3E', alpha=0.6)

    plt.tight_layout()
    return fig


# ═════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## ⚙️ Input Parameters")
    st.markdown("---")

    st.markdown("### 🏋️ Load Weight")
    st.caption("How much clothes are in the washing machine drum?")
    weight_kg = st.slider(
        label      = "Load Weight (kg)",
        min_value  = 0.0,
        max_value  = 10.0,
        value      = 5.0,
        step       = 0.1,
        help       = "0 kg = empty drum  |  10 kg = completely full drum"
    )
    # Plain-English description of the selected weight
    if weight_kg <= 3:
        st.info("🪶 **Light load** — just a few items (e.g., 2–3 shirts)")
    elif weight_kg <= 7:
        st.info("👕 **Medium load** — typical daily laundry (e.g., 4–6 items)")
    else:
        st.info("🧺 **Heavy load** — full drum (e.g., bedsheets + clothes)")

    st.markdown("---")

    st.markdown("### 🪣 Dirt Level")
    st.caption("How dirty are the clothes? (0% = perfectly clean, 100% = extremely dirty)")
    dirt_pct = st.slider(
        label     = "Dirt Level (%)",
        min_value = 0,
        max_value = 100,
        value     = 50,
        step      = 1,
        help      = "0% = freshly worn once  |  100% = farm or paint-covered clothes"
    )
    if dirt_pct <= 25:
        st.info("✨ **Lightly soiled** — barely worn, just needs a refresh")
    elif dirt_pct <= 60:
        st.info("👔 **Moderately dirty** — normal everyday wear")
    else:
        st.info("🤢 **Heavily soiled** — sports gear, gardening, or work clothes")

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.caption("This tool uses **Mamdani Fuzzy Inference** to decide wash time. "
               "No rigid rules — it thinks like a human expert would.")
    st.caption("Built for FSAPR | Vishwakarma University | 2026")


# ═════════════════════════════════════════════════════════════════════════════
# MAIN PAGE
# ═════════════════════════════════════════════════════════════════════════════

st.markdown('<p class="main-title">🫧 Fuzzy Washing Machine Controller</p>',
            unsafe_allow_html=True)
st.markdown('<p class="sub-title">Intelligent wash cycle prediction using Load Weight & Dirt Level  '
            '|  Mamdani Fuzzy Inference  |  FSAPR Project 2026</p>',
            unsafe_allow_html=True)

# ── RUN INFERENCE ─────────────────────────────────────────────────────────────
try:
    result_time   = compute_wash_time(weight_kg, dirt_pct)
    rule_strengths, dw, dd = get_rule_strengths(weight_kg, dirt_pct)
    cat_label, cat_class, cat_explain = get_category(result_time)
    inference_ok  = True
except Exception as e:
    inference_ok = False
    st.error(f"Inference error: {e}")

if inference_ok:

    # ── TOP: RESULT CARD + FUZZIFIED INPUTS SIDE BY SIDE ──────────────────────
    col_result, col_fuzz = st.columns([1, 1], gap="large")

    with col_result:
        st.markdown("### 🕐 Computed Wash Time")
        st.markdown(f"""
        <div class="result-box">
            <div class="result-num">{result_time:.1f} min</div>
            <div class="result-label">Recommended Wash Duration</div>
            <span class="category-tag {cat_class}">{cat_label}</span>
            <div style="margin-top:10px; font-size:0.88rem; color:#88AACC;">
                {cat_explain}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🔍 What happened in plain English")
        st.markdown(f"""
        <div class="explain-box">
        You told the system: load = <b>{weight_kg} kg</b>, dirt = <b>{dirt_pct}%</b>.<br><br>
        The fuzzy system checked how much your load belongs to each size category
        (Light / Medium / Heavy) and how dirty it belongs to (Low / Medium / High).<br><br>
        It then fired matching rules, combined the results, and calculated the
        <b>centre-of-gravity</b> of the combined output — giving you <b>{result_time:.1f} minutes</b>.
        </div>
        """, unsafe_allow_html=True)

    with col_fuzz:
        st.markdown("### 📊 Fuzzified Inputs")
        st.caption("These bars show: to what degree does your input belong to each fuzzy category?")

        st.markdown("**Load Weight Categories:**")
        for term, val in dw.items():
            pct_bar = int(val * 100)
            color   = "#4DA6FF" if val > 0.3 else ("#4DA6FF55" if val > 0 else "#333")
            st.markdown(f"**{term}** — μ = `{val:.3f}`")
            st.progress(int(val * 100), text=f"{val*100:.1f}% membership")

        st.markdown("**Dirt Level Categories:**")
        for term, val in dd.items():
            st.markdown(f"**{term}** — μ = `{val:.3f}`")
            st.progress(int(val * 100), text=f"{val*100:.1f}% membership")

    # ── DIVIDER ────────────────────────────────────────────────────────────────
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── TABS: RULE STRENGTHS | INFERENCE PLOT | MF REFERENCE ──────────────────
    tab1, tab2, tab3 = st.tabs([
        "📏 Rule Firing Strengths",
        "🔬 Inference & Defuzzification",
        "📐 Membership Functions",
    ])

    with tab1:
        st.markdown("#### Which rules fired and how strongly?")
        st.caption(
            "Each rule has 2 conditions (load AND dirt). "
            "The firing strength = MIN of both membership degrees. "
            "A strength of 0 = rule did not fire. Strength of 1.0 = fully matched."
        )

        col_chart, col_rules = st.columns([1, 1], gap="medium")

        with col_chart:
            st.pyplot(rule_strength_plot(rule_strengths))

        with col_rules:
            st.markdown("**Rule-by-rule breakdown:**")
            for rule_label, info in rule_strengths.items():
                s = info['strength']
                c = info['consequent']
                ml = info['mu_load']
                md = info['mu_dirt']
                if s > 0.001:
                    st.markdown(
                        f'<div class="rule-active">✅ <b>{rule_label}</b><br>'
                        f'&nbsp;&nbsp;&nbsp;α = MIN({ml:.3f}, {md:.3f}) = <b>{s:.3f}</b>'
                        f'  →  <b>{c}</b></div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="rule-weak">⬜ {rule_label} — α = 0.000 (did not fire)</div>',
                        unsafe_allow_html=True
                    )

    with tab2:
        st.markdown("#### Aggregated fuzzy output set + centroid")
        st.caption(
            "The orange area is the combined result of all fired rules. "
            "The green dashed line is the centroid — the 'balance point' of that area. "
            "That's your final wash time."
        )
        st.pyplot(
            inference_plot(weight_kg, dirt_pct, result_time, rule_strengths)
        )
        st.markdown(f"""
        <div class="explain-box">
        <b>Centroid formula:</b><br>
        y* = Σ(y × μ_agg(y)) / Σ(μ_agg(y))<br><br>
        This is the weighted average of all wash time values,
        weighted by how strongly the fuzzy output supports each value.
        Result: <b>{result_time:.2f} minutes</b>
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.markdown("#### Membership Functions — all three variables")
        st.caption(
            "These graphs define what 'Light', 'Heavy', 'Dirty', 'Short', etc. mean mathematically. "
            "Your current inputs are shown by the vertical marker."
        )
        st.pyplot(mf_plot_all())

        st.markdown("""
        **How to read these graphs:**
        - The **x-axis** is the actual value (kg, %, or minutes)
        - The **y-axis** is the membership degree μ from 0 to 1
        - A value can partially belong to **multiple** categories at the same time
        - Example: 6 kg is ~67% Heavy and ~33% Medium simultaneously
        """)

    # ── DIVIDER ────────────────────────────────────────────────────────────────
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── RULE TABLE REFERENCE ──────────────────────────────────────────────────
    with st.expander("📋 Full Rule Base Reference  (click to expand)", expanded=False):
        st.markdown("#### The 9 Linguistic Rules")
        st.markdown("""
        | # | IF Load is... | AND Dirt is... | THEN Wash Time is... | Why? |
        |---|:-:|:-:|:-:|---|
        | R1 | Light | Low | **Short** | Almost nothing to wash — just a quick rinse |
        | R2 | Light | Medium | **Normal** | Light clothes but decent dirt → standard cycle |
        | R3 | Light | High | **Long** | Delicates can be heavily soiled too — needs a soak |
        | R4 | Medium | Low | **Normal** | Average load, barely dirty → standard |
        | R5 | Medium | Medium | **Normal** | The most common everyday laundry scenario |
        | R6 | Medium | High | **Long** | A full-ish load with lots of dirt → long wash |
        | R7 | Heavy | Low | **Normal** | Heavy load needs adequate water circulation time |
        | R8 | Heavy | Medium | **Long** | Heavy + moderately dirty = thorough treatment |
        | R9 | Heavy | High | **Very Long** | Worst case: max load + max dirt = max wash time |
        """)

    # ── TRY EXAMPLES ─────────────────────────────────────────────────────────
    with st.expander("🧪 Try example scenarios  (click to expand)", expanded=False):
        st.markdown("#### Quick comparison — what would these scenarios give?")
        examples = [
            ("🪶 Empty + barely dirty",  0.5, 5),
            ("👕 Typical daily laundry", 5.0, 50),
            ("🏋️ Full drum, average dirt",6.0, 55),
            ("⚽ Sports gear",            7.0, 75),
            ("🌾 Farm / work clothes",    8.5, 90),
            ("💥 Worst case",            10.0, 100),
        ]
        scenario_cols = st.columns(3)
        for i, (label, wt, dp) in enumerate(examples):
            t   = compute_wash_time(wt, dp)
            cat_lbl, cat_cls, _ = get_category(t)
            with scenario_cols[i % 3]:
                st.markdown(f"**{label}**")
                st.markdown(f"`{wt} kg` + `{dp}%` dirt")
                st.markdown(f"→ **{t:.1f} min** ({cat_lbl.split()[0]})")
                st.markdown("---")

# ═════════════════════════════════════════════════════════════════════════════
# FOOTER
# ═════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center; color:#555; font-size:0.8rem; margin-top:2rem;">
    Fuzzy Washing Machine Controller &nbsp;|&nbsp;
    Vishwakarma University &nbsp;|&nbsp; FSAPR 2026 &nbsp;|&nbsp;
    Mamdani FIS · Centroid Defuzzification · 9-Rule Base
</div>
""", unsafe_allow_html=True)
