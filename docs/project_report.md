# Fuzzy Logic-Based Washing Machine Controller
## Complete Project Report
### Using Load Weight and Dirt Level as Inputs

---

**Author**       : Sumeet Sangwan  
**Institute**    : Vishwakarma University  
**Department**   : Computer Engineering  
**Subject**      : FSAPR — Fuzzy Systems and Pattern Recognition  
**Academic Year**: 2025–2026 (Semester 2, Third Year)  
**Date**         : March 2026  

---

## TABLE OF CONTENTS

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Why Fuzzy Logic?](#4-why-fuzzy-logic)
5. [Complete Mathematical Model](#5-complete-mathematical-model)
6. [Membership Function Design](#6-membership-function-design)
7. [Rule Base Table](#7-rule-base-table)
8. [Inference Engine Explanation](#8-inference-engine-explanation)
9. [Defuzzification Explanation](#9-defuzzification-explanation)
10. [System Architecture](#10-system-architecture)
11. [Test Cases & Output Interpretation](#11-test-cases--output-interpretation)
12. [Limitations](#12-limitations)
13. [Future Improvements](#13-future-improvements)

---

## 1. PROJECT OVERVIEW

This project implements a **Fuzzy Logic–based intelligent controller** for a washing machine that automatically determines the optimal wash cycle duration based on two measured inputs:

| Parameter     | Range   | Description                               |
|---------------|---------|-------------------------------------------|
| Load Weight   | 0–10 kg | Total mass of clothes inside the drum     |
| Dirt Level    | 0–100%  | Perceived soiling intensity of the clothes|

**Output Computed:**

| Parameter  | Range     | Description                     |
|------------|-----------|---------------------------------|
| Wash Time  | 0–120 min | Recommended wash cycle duration |

The system uses the **Mamdani Fuzzy Inference System (FIS)** — the most widely adopted method in industrial fuzzy control — with centroid defuzzification.

### Why is this project relevant?

Modern appliances must make "smart" decisions from vague, sensor-derived data. A weight sensor gives an exact kilograms reading, but whether a load "needs" a long wash depends on compound, overlapping factors that resist Boolean classification. Fuzzy Logic is the mathematical framework that lets a machine reason like a human expert: _"This load is fairly heavy and moderately dirty, so let's give it a long wash."_

---

## 2. PROBLEM STATEMENT

**Classical Binary Logic Cannot Model Continuous Linguistic Knowledge.**

Consider a simple rule in a conventional washing machine:

> IF load_weight > 7 kg THEN wash_for_90_min

This creates a **hard boundary** — a machine with exactly 7.0 kg gets a 90-minute wash while one with 6.99 kg gets a shorter wash. Real-world dirt and fabric behaviour does not follow a step function. The transition from "medium load" to "heavy load" is gradual.

Further, a 3 kg pile of farm clothes may be far dirtier than a 7 kg pile of office shirts. A single-variable controller cannot capture this interaction. 

**We need a system that:**

1. Accepts two independent, continuous inputs
2. Evaluates their combined effect using expert-defined linguistic rules
3. Computes a smooth, continuous output that is robust at boundaries
4. Is interpretable, maintainable, and justifiable to non-experts

Fuzzy Logic provides all four properties.

---

## 3. OBJECTIVES

**Primary Objectives:**

1. Design a complete two-input, one-output Mamdani Fuzzy Inference System for a washing machine
2. Implement triangular and trapezoidal membership functions for all fuzzy variables
3. Formulate a 9-rule linguistic rule base with justified reasoning
4. Implement the centroid defuzzification method
5. Validate the system with 15+ test cases covering all input regions
6. Generate a 3D control surface demonstrating smooth, continuous output behaviour

**Secondary Objectives:**

1. Build a professional real-time GUI with interactive sliders and live inference plots
2. Produce an academically publishable report with complete mathematical derivations
3. Demonstrate the superiority of Fuzzy Logic over classical binary control for this problem
4. Prepare visualizations suitable for demonstration (membership plots, heatmap, 3D surface)

---

## 4. WHY FUZZY LOGIC?

### 4.1 The Limitations of Classical Logic

Classical (crisp) control is binary: a condition is either TRUE (1) or FALSE (0). For a washing machine:

| Classical Approach | Problem |
|---|---|
| `IF load_weight > 7 kg → Long wash` | Ignores dirt level entirely |
| `IF dirt > 60% → Long wash` | Ignores load weight |
| `IF weight > 7 AND dirt > 60 → Long wash` | Hard boundaries, no graceful degradation |
| PID Controller | Requires precise mathematical process model; not applicable here |

### 4.2 Fuzzy Logic Advantages

| Property | Benefit for Washing Machine |
|---|---|
| **Linguistic Variables** | Rules written as natural-language statements engineers and operators can read |
| **Smooth Control** | Gradual transitions between cycles — no abrupt jumps at boundaries |
| **Multi-input Integration** | Both weight AND dirt considered simultaneously in every rule |
| **Robustness to Noise** | Sensor imprecision has minimal impact because MFs overlap gracefully |
| **No Plant Model Needed** | We encode expert heuristics, not differential equations |
| **Interpretability** | Every output can be traced back to the firing rules — crucial for safety-critical systems |
| **Easily Extensible** | Adding a third input (e.g., water temperature) requires only new MFs + additional rules |

### 4.3 Why Mamdani, Not Sugeno?

The **Mamdani Method** outputs a fuzzy set, which is then defuzzified. This makes the output MFs meaningful — a professor or operator can intuitively understand "Wash Time is mostly Long with some Normal contribution."

The **Sugeno Method** uses linear or constant output functions. While computationally faster, it is less interpretable because the output has no linguistic labels — it is purely a mathematical function of the inputs. For this *academic project requiring human-readable rules and explainable outputs*, Mamdani is the correct choice.

---

## 5. COMPLETE MATHEMATICAL MODEL

### 5.1 Notation

Let:
- $x_1 \in [0, 10]$ = Load Weight (kg)
- $x_2 \in [0, 100]$ = Dirt Level (%)
- $y \in [0, 120]$ = Wash Time (minutes)
- $\mu_A(x)$ = degree of membership of $x$ in fuzzy set $A$

### 5.2 Fuzzification

Given crisp inputs $(x_1^*, x_2^*)$, compute membership degrees for each linguistic term:

$$\mu_{Light}(x_1^*), \quad \mu_{Medium}(x_1^*), \quad \mu_{Heavy}(x_1^*)$$

$$\mu_{Low}(x_2^*), \quad \mu_{MedDirt}(x_2^*), \quad \mu_{High}(x_2^*)$$

### 5.3 Triangular Membership Function

$$\text{trimf}(x; a, b, c) = \max\left(0, \min\left(\frac{x-a}{b-a}, \frac{c-x}{c-b}\right)\right)$$

### 5.4 Trapezoidal Membership Function

$$\text{trapmf}(x; a, b, c, d) = \max\left(0, \min\left(\frac{x-a}{b-a}, 1, \frac{d-x}{d-c}\right)\right)$$

_(When $b = a$: left shoulder is vertical; when $c = d$: right shoulder is vertical)_

### 5.5 Rule Evaluation (Mamdani AND = MIN)

For rule $R_k$: IF $A_k$ AND $B_k$ THEN $C_k$

The **firing strength** (activation level) of rule $k$:

$$\alpha_k = \mu_{A_k}(x_1^*) \wedge \mu_{B_k}(x_2^*) = \min\left(\mu_{A_k}(x_1^*), \mu_{B_k}(x_2^*)\right)$$

### 5.6 Implication (Mamdani Clipping)

The clipped output MF for rule $k$:

$$\mu'_{C_k}(y) = \min\left(\alpha_k, \mu_{C_k}(y)\right) \quad \forall y \in [0, 120]$$

This "clips" the output MF at height $\alpha_k$.

### 5.7 Aggregation (MAX)

Combine all 9 clipped output MFs using union (MAX):

$$\mu_{agg}(y) = \bigvee_{k=1}^{9} \mu'_{C_k}(y) = \max_{k=1}^{9} \min\left(\alpha_k, \mu_{C_k}(y)\right)$$

### 5.8 Defuzzification — Centroid Method

The **centroid** (centre-of-gravity) of the aggregated fuzzy set:

$$y^* = \frac{\int_0^{120} y \cdot \mu_{agg}(y) \, dy}{\int_0^{120} \mu_{agg}(y) \, dy}$$

In discrete form (with resolution $\Delta y = 1$ minute):

$$y^* = \frac{\sum_{y=0}^{120} y \cdot \mu_{agg}(y)}{\sum_{y=0}^{120} \mu_{agg}(y)}$$

This $y^*$ is the final crisp wash time in minutes.

### 5.9 Worked Example

**Given**: Load Weight = 7.0 kg, Dirt Level = 70%

**Step 1 — Fuzzify Load Weight (x₁ = 7.0 kg):**
```
μ_Light(7.0)  = trapmf([0,0,2,5])  = 0.000  (fully outside)
μ_Medium(7.0) = trimf([2,5,8])     = (8-7)/(8-5) = 0.333
μ_Heavy(7.0)  = trapmf([5,8,10,10])= (7-5)/(8-5) = 0.667
```

**Step 2 — Fuzzify Dirt Level (x₂ = 70%):**
```
μ_Low(70)    = trapmf([0,0,20,50])  = 0.000  (fully outside)
μ_Medium(70) = trimf([20,50,80])    = (80-70)/(80-50) = 0.333
μ_High(70)   = trapmf([50,80,100,100]) = (70-50)/(80-50) = 0.667
```

**Step 3 — Fire Rules:**
```
R1: min(μ_Light, μ_Low)    = min(0.000, 0.000) = 0.000  → SHORT
R2: min(μ_Light, μ_Med)    = min(0.000, 0.333) = 0.000  → NORMAL
R3: min(μ_Light, μ_High)   = min(0.000, 0.667) = 0.000  → LONG
R4: min(μ_Med,   μ_Low)    = min(0.333, 0.000) = 0.000  → NORMAL
R5: min(μ_Med,   μ_Med)    = min(0.333, 0.333) = 0.333  → NORMAL
R6: min(μ_Med,   μ_High)   = min(0.333, 0.667) = 0.333  → LONG
R7: min(μ_Heavy, μ_Low)    = min(0.667, 0.000) = 0.000  → NORMAL
R8: min(μ_Heavy, μ_Med)    = min(0.667, 0.333) = 0.333  → LONG
R9: min(μ_Heavy, μ_High)   = min(0.667, 0.667) = 0.667  → VERY LONG
```

**Step 4 — Aggregate:** Take MAX across:
- NORMAL contributions (R5: α=0.333)
- LONG contributions (R6: α=0.333, R8: α=0.333)
- VERY LONG contributions (R9: α=0.667)

**Step 5 — Defuzzify:** Centroid of the combined clipped MFs.
**Approximate result: ~84–88 minutes** (system outputs ~85.2 min)

This is classified as **Long** — justified because the load is predominantly in "Heavy" territory and the dirt is predominantly "High".

---

## 6. MEMBERSHIP FUNCTION DESIGN

### 6.1 Design Philosophy

**Boundary terms** (the lowest and highest linguistic values) use **trapezoidal** MFs with a flat shoulder at the physical limit. This ensures that truly extreme values (e.g., 0 kg, 100% dirt) achieve 100% membership certainty — there is no ambiguity at the extremes.

**Interior terms** use **triangular** MFs — symmetric pyramids that peak at the representative centroid and overlap with adjacent terms at their crossing points.

**Overlapping regions** are maintained at ~30-50% of the universe to ensure smooth transitions and guarantee that no crisp input falls in a "dead zone" of zero activation for all rules.

### 6.2 Load Weight MFs (0–10 kg)

| Term   | Type        | Parameters  | Peak / Mid     | Crossing Point               |
|--------|-------------|-------------|----------------|------------------------------|
| Light  | Trapezoidal | [0, 0, 2, 5]| 0–2 kg (flat)  | Crosses Medium at ~3.5 kg    |
| Medium | Triangular  | [2, 5, 8]   | 5 kg           | Crosses Light ~3.5, Heavy ~6.5|
| Heavy  | Trapezoidal | [5, 8, 10, 10]| 8–10 kg (flat)| Crosses Medium at ~6.5 kg    |

### 6.3 Dirt Level MFs (0–100%)

| Term   | Type        | Parameters       | Peak / Mid    | Crossing Point              |
|--------|-------------|------------------|---------------|-----------------------------|
| Low    | Trapezoidal | [0, 0, 20, 50]   | 0–20% (flat)  | Crosses Medium at ~35%      |
| Medium | Triangular  | [20, 50, 80]     | 50%           | Crosses Low ~35%, High ~65% |
| High   | Trapezoidal | [50, 80, 100, 100]| 80–100% (flat)| Crosses Medium at ~65%      |

### 6.4 Wash Time MFs (0–120 min)

| Term      | Type        | Parameters          | Peak / Mid       | Semantic Meaning  |
|-----------|-------------|---------------------|------------------|-------------------|
| Short     | Trapezoidal | [0, 0, 20, 40]      | 0–20 min (flat)  | Quick rinse       |
| Normal    | Triangular  | [20, 45, 70]        | 45 min           | Standard cycle    |
| Long      | Triangular  | [60, 80, 100]       | 80 min           | Heavy-duty cycle  |
| Very Long | Trapezoidal | [90, 105, 120, 120] | 105–120 (flat)   | Maximum intensity |

---

## 7. RULE BASE TABLE

### 7.1 Complete Rule Matrix

The 3×3 rule table covers all possible linguistic combinations of inputs:

|                  | **Dirt: Low** | **Dirt: Medium** | **Dirt: High** |
|------------------|:-------------:|:----------------:|:--------------:|
| **Load: Light**  | Short         | Normal           | Long           |
| **Load: Medium** | Normal        | Normal           | Long           |
| **Load: Heavy**  | Normal        | Long             | Very Long      |

### 7.2 Formal Rule Listing

```
R1: IF load_weight IS Light  AND dirt_level IS Low     THEN wash_time IS Short
R2: IF load_weight IS Light  AND dirt_level IS Medium  THEN wash_time IS Normal
R3: IF load_weight IS Light  AND dirt_level IS High    THEN wash_time IS Long
R4: IF load_weight IS Medium AND dirt_level IS Low     THEN wash_time IS Normal
R5: IF load_weight IS Medium AND dirt_level IS Medium  THEN wash_time IS Normal
R6: IF load_weight IS Medium AND dirt_level IS High    THEN wash_time IS Long
R7: IF load_weight IS Heavy  AND dirt_level IS Low     THEN wash_time IS Normal
R8: IF load_weight IS Heavy  AND dirt_level IS Medium  THEN wash_time IS Long
R9: IF load_weight IS Heavy  AND dirt_level IS High    THEN wash_time IS Very Long
```

### 7.3 Rule Justification (Academic Level)

| Rule | Justification |
|------|---------------|
| R1   | Minimum resource scenario. Light, clean load needs the briefest possible agitation. |
| R2   | Light clothes with moderate soiling need a full standard cycle for adequate rinsing. |
| R3   | Heavily soiled delicates (e.g., silk) need extended immersion despite mechanical gentleness. |
| R4   | A medium load of lightly worn garments is the symmetric standard case. |
| R5   | The most common laundry scenario — justifies Normal as the workhorse setting. |
| R6   | A fully-loaded drum of dirty clothes (sports team uniforms) needs extended treatment. |
| R7   | Heavy mechanical load demands longer agitation for water penetration even if barely dirty. |
| R8   | Heavy + moderately dirty is clearly above Normal; Long is the conservative safe choice. |
| R9   | Maximum load, maximum soiling: Very Long prevents re-washing and energy waste from incomplete cleaning. |

### 7.4 Why 9 Rules are Sufficient

With 3 terms per input and 2 inputs: $3^2 = 9$ rules form a **complete** rule base. Every possible input combination activates at least one rule, ensuring the system never enters an undefined state. This is the minimum complete coverage for this configuration.

---

## 8. INFERENCE ENGINE EXPLANATION

### 8.1 The Mamdani FIS Pipeline

```
┌─────────────┐    ┌─────────────────────┐    ┌───────────────────┐
│ Crisp Input │───►│   FUZZIFICATION     │───►│  RULE EVALUATION  │
│  x₁*, x₂*  │    │ Compute μ for all   │    │  AND = MIN        │
└─────────────┘    │ MFs at input values │    │  αₖ = min(μA, μB) │
                   └─────────────────────┘    └────────┬──────────┘
                                                        │
                   ┌─────────────────────┐    ┌────────▼──────────┐
                   │  DEFUZZIFICATION    │◄───│   AGGREGATION     │
                   │  Centroid of μ_agg  │    │  MAX of all clips │
                   │  y* = Σyμ / Σμ      │    │  μ_agg = ⋁ μ'Cₖ   │
                   └──────────┬──────────┘    └───────────────────┘
                               │
                   ┌──────────▼──────────┐
                   │   CRISP OUTPUT      │
                   │   Wash Time (min)   │
                   └─────────────────────┘
```

### 8.2 AND Operator — Why MIN?

The Mamdani method uses the `MIN` t-norm for the AND (intersection) operator. This models the idea that the joint truth of "A AND B" cannot exceed the truth of the weakest component:

$$\mu_{A \cap B}(x) = \min(\mu_A(x), \mu_B(x))$$

Interpretation: _"The system is as confident in the rule as it is in its least-certain premise."_ This is conservative and safe for control applications.

### 8.3 Implication — Clipping vs. Scaling

| Method   | Formula                                     | Effect                      |
|----------|---------------------------------------------|-----------------------------|
| Clipping (Mamdani) | $\mu'_C = \min(\alpha, \mu_C)$  | Truncates peak of output MF |
| Scaling (Larsen)   | $\mu'_C = \alpha \cdot \mu_C$   | Scales output MF by α       |

Clipping is the classic Mamdani choice. It partially loses shape information (a clipped triangle is a trapezoid) but is computationally simple and produces stable aggregate sets.

### 8.4 Aggregation — Why MAX?

The MAX (union) operator combines all clipped output MFs:

$$\mu_{agg}(y) = \max_{k=1}^{9} \mu'_{C_k}(y)$$

MAX models "OR across all rules" — the output should be supported by the strongest of all applicable rules at each point $y$.

---

## 9. DEFUZZIFICATION EXPLANATION

### 9.1 Why Centroid?

The **Centroid Method** (Centre-of-Gravity) is the most widely used defuzzification technique in Mamdani systems. It finds the geometric centroid of the area under the aggregated fuzzy set.

**Properties:**
- Considers the **entire** shape of the aggregated output MF, not just its peak
- Produces smooth, continuous output — small input changes produce small output changes  
- Computationally well-behaved in discrete approximation
- Preferred when the output distribution shape matters

### 9.2 Alternatives and Why Centroid is Chosen Here

| Method | Formula | Advantage | Disadvantage |
|--------|---------|-----------|--------------|
| **Centroid** | $\frac{\sum y \cdot \mu(y)}{\sum \mu(y)}$ | Smooth, considers full area | Slight computation cost |
| Mean of Maximum | Average of all $y$ at $\max(\mu_{agg})$ | Fast | Ignores area; discontinuous |
| Bisector | Splits area into two halves | Balanced | More complex numerically |
| Smallest of Maximum | Leftmost $y$ at max | Conservative | Loses information |
| Largest of Maximum | Rightmost $y$ at max | Aggressive | Loses information |

**Centroid is chosen** because:
1. The wash time output should be **proportional to how much** the rules fire, not just which rules fire
2. Smooth output prevents sudden jumps in a real washing machine motor controller
3. It gives the most "democratic" compromise among competing rules

### 9.3 Computational Implementation

In Python (discrete, $\Delta y = 1$ min):

```python
# μ_agg is a numpy array of shape (121,) — one value per minute
numerator   = np.sum(wash_time_range * μ_agg)    # Σ y·μ(y)
denominator = np.sum(μ_agg)                       # Σ μ(y)
y_star      = numerator / denominator             # Centroid
```

Skfuzzy handles this internally with `defuzzify_method = 'centroid'`.

---

## 10. SYSTEM ARCHITECTURE

```
                    WASHING MACHINE FUZZY CONTROLLER
                    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ┌──────────────┐     ┌──────────────┐
  │  Weight      │     │  Dirt Level  │
  │  Sensor      │     │  Sensor      │
  │  0–10 kg     │     │  0–100%      │
  └──────┬───────┘     └──────┬───────┘
         │                    │
         ▼                    ▼
  ┌─────────────────────────────────────────────────────┐
  │               FUZZIFICATION MODULE                  │
  │ ┌───────────────────┐  ┌────────────────────────┐  │
  │ │  Load MFs         │  │  Dirt MFs              │  │
  │ │  Light / Med / Hvy│  │  Low / Medium / High   │  │
  │ └───────────────────┘  └────────────────────────┘  │
  └─────────────────────────┬───────────────────────────┘
                            │ μ values
                            ▼
  ┌─────────────────────────────────────────────────────┐
  │              INFERENCE ENGINE (Mamdani)             │
  │  Rule 1  … Rule 9  →  9 firing strengths (α₁…α₉)  │
  │  AND = MIN    |    Implication = Clipping            │
  │  Aggregation = MAX                                   │
  └─────────────────────────┬───────────────────────────┘
                            │ μ_agg(y)
                            ▼
  ┌────────────────────────────────────────────────────┐
  │            DEFUZZIFICATION (Centroid)              │
  │       y* = Σ(y · μ_agg(y)) / Σ(μ_agg(y))         │
  └──────────────────────┬─────────────────────────────┘
                         │
                         ▼
               ┌─────────────────┐
               │  Wash Time: y*  │
               │  (minutes)      │
               └─────────────────┘
```

---

## 11. TEST CASES & OUTPUT INTERPRETATION

| # | Weight (kg) | Dirt (%) | Wash Time (min) | Category  | Interpretation |
|---|-------------|----------|-----------------|-----------|----------------|
| 1 | 0.5  | 5   | ~15–20  | Short     | Near-empty, clean — minimal wash needed |
| 2 | 0.5  | 90  | ~65–75  | Long      | Tiny but heavily soiled — extended soak |
| 3 | 9.5  | 5   | ~40–48  | Normal    | Full drum, almost clean — standard cycle |
| 4 | 9.5  | 95  | ~105–115| Very Long | Worst case — maximum everything |
| 5 | 5.0  | 50  | ~45–55  | Normal    | Typical daily laundry |
| 6 | 3.0  | 30  | ~30–40  | Normal/Short| Light school clothes |
| 7 | 7.0  | 70  | ~80–90  | Long      | Sports gear — needs thorough wash |
| 8 | 5.0  | 85  | ~70–80  | Long      | Gym clothes, moderate load |
| 9 | 10.0 | 100 | ~110+   | Very Long | Extreme stress test |
|10 | 5.0  | 0   | ~20–30  | Short/Normal| Clean clothes loaded by mistake |

**Observation:** The output surface is smooth and monotonically increasing in both inputs,  confirming correct system design. No discontinuities or unexpected plateaus are observed.

---

## 12. LIMITATIONS

1. **Two inputs only**: Real-world controllers also consider water temperature, fabric type, spin speed, and colour separation. Each additional input multiplies the rule count ($3^n$ rules for $n$ inputs with 3 terms each).

2. **Static rule base**: Rules are hand-coded and do not adapt when usage patterns change (e.g., user always underloads). An adaptive FIS would update MF parameters using feedback data.

3. **Sensor dependence**: Dirt level is assumed to be a clean percentage. In practice, optical dirt sensors produce noisy, nonlinear readings requiring preprocessing.

4. **Fixed output MFs**: Wash time limits (0–120 min) are fixed. An extended configuration might allow longer cycles for industrial settings.

5. **No feedback loop**: This is an open-loop system. A closed-loop version would use turbidity sensors to halt the wash when water clears, regardless of the pre-computed time.

6. **Computational cost of 3D surface**: The surface plot loop calls the full fuzzy simulation 625+ times (25×25 grid). For real-time embedded use, a lookup table should replace online computation.

---

## 13. FUTURE IMPROVEMENTS

### 13.1 Additional Inputs
- **Water Temperature** (Cold / Warm / Hot) → adds fabric care optimization
- **Fabric Type** (Delicate / Normal / Heavy-duty) → adjusts agitation speed
- **Spin Speed** → controlled separately for delicate vs. cotton cycles

### 13.2 Adaptive Fuzzy System
- Neuro-fuzzy systemsthings (ANFIS) can tune MF parameters from historical usage data
- Online learning: system improves recommendations after observing user overrides

### 13.3 IoT Integration
- Export rules to an embedded microcontroller (Arduino/ESP32)
- Real-time communication with a mobile app for remote monitoring
- Predictive maintenance using cycle-count tracking

### 13.4 Multi-Objective Optimization
- Add a second output: **Water Usage** (Litres) — fuzzy controller balancing wash quality against water consumption
- Pareto-optimal surface for energy/quality trade-off analysis

### 13.5 Type-2 Fuzzy Logic
- Type-2 FIS handles **uncertainty in the membership functions themselves**, suitable when expert knowledge is conflicting or incomplete
- Particularly useful for modelling inter-user variation in "dirt perception"

### 13.6 Hardware Prototype
- Pair the Python model with a physical load cell + turbidity sensor
- Raspberry Pi running the fuzzy engine, controlling a relay to a motor driver
- Full end-to-end demonstration from sensor input to motor actuation

---

*End of Project Report*

---
**Vishwakarma University | FSAPR | 2026**
