# Viva Question Bank — Fuzzy Washing Machine Controller
## FSAPR | Vishwakarma University | 2026

---

> **Strategy**: Read each question, cover the answer, reason through it, then compare.  
> Questions progress from conceptual → mathematical → implementation → critical → open-ended.

---

## PART A — CONCEPTUAL FOUNDATIONS (Q1–Q5)

---

### Q1. What is fuzzy logic and how does it differ from classical (crisp) logic?

**Answer:**

Classical (Boolean) logic is **bivalent**: every proposition is either TRUE (1) or FALSE (0). There is no middle ground. This fails for concepts like "heavy load" because membership is genuinely continuous — a 6 kg load is not definitively "medium" or "heavy"; it is partially both.

**Fuzzy Logic**, introduced by Lotfi A. Zadeh in 1965, extends classical logic to allow any degree of truth in [0, 1]. A fuzzy set $A$ on universe $X$ is defined by a membership function:

$$\mu_A : X \to [0, 1]$$

where $\mu_A(x) = 0$ means definitely NOT in $A$, $\mu_A(x) = 1$ means definitely IN $A$, and values between represent partial membership.

**Key difference table:**

| Aspect | Classical Logic | Fuzzy Logic |
|--------|----------------|-------------|
| Membership | {0, 1} | [0, 1] |
| Set boundaries | Sharp | Gradual |
| Human language | Limited | Natural fit |
| Rule base | IF/THEN with AND/OR | Linguistic rule base |
| Output | Discrete | Continuous (after defuzzification) |

---

### Q2. What is a membership function? Why do we need different shapes?

**Answer:**

A **membership function (MF)** for a fuzzy set $A$ maps each element $x$ in the universe of discourse $X$ to a real number in $[0, 1]$: $\mu_A(x) \in [0, 1]$.

It answers: _"To what degree does $x$ belong to the concept represented by $A$?"_

**Why different shapes:**

- **Triangular**: Simple, piecewise linear, one peak. Best for interior linguistic terms where membership rises and falls symmetrically. Used here for `Medium` weight, `Medium` dirt, `Normal`/`Long` time.

- **Trapezoidal**: Like a triangle with a flat plateau. Used for boundary terms (`Light`, `Low`, `Short`, `Very Long`) where values at the extreme edge of the universe should have 100% certainty. A 0 kg load is perfectly "Light" with no ambiguity; the flat shoulder ensures $\mu_{Light}(0) = \mu_{Light}(1) = \mu_{Light}(2) = 1$.

- **Gaussian**: Smooth, infinitely differentiable. Used in control theory when derivative continuity matters. More computationally expensive.

- **Sigmoid**: For monotonically increasing/decreasing concepts. Common in medical diagnosis.

For this **academic project**, triangular and trapezoidal MFs are ideal: computationally cheap, analytically tractable, and visually interpretable.

---

### Q3. Explain the complete Mamdani Fuzzy Inference pipeline.

**Answer:**

The Mamdani FIS operates in five stages:

**Stage 1 — Fuzzification:**  
Convert crisp inputs to membership degrees by evaluating each input against every MF.
- Load Weight = 7 kg → $\mu_{Light}=0, \mu_{Medium}=0.33, \mu_{Heavy}=0.67$

**Stage 2 — Rule Evaluation (Premise):**  
For each rule, apply the AND operator (MIN) to the antecedent membership degrees:
$$\alpha_k = \min(\mu_{A_k}(x_1^*), \mu_{B_k}(x_2^*))$$

**Stage 3 — Implication:**  
Clip the consequent MF at the firing strength:
$$\mu'_{C_k}(y) = \min(\alpha_k, \mu_{C_k}(y))$$

**Stage 4 — Aggregation:**  
Combine all 9 clipped output MFs using MAX (union):
$$\mu_{agg}(y) = \max_{k=1}^{9} \mu'_{C_k}(y)$$

**Stage 5 — Defuzzification:**  
Compute the centroid of the aggregated fuzzy set:
$$y^* = \frac{\sum y \cdot \mu_{agg}(y)}{\sum \mu_{agg}(y)}$$

---

### Q4. What is the universe of discourse? How did you choose the ranges for your variables?

**Answer:**

The **universe of discourse** is the numerical domain over which a fuzzy variable is defined. It must cover all physically meaningful values without unnecessarily extended ranges that waste resolution.

**My choices:**

| Variable | Range | Justification |
|----------|-------|---------------|
| Load Weight | 0–10 kg | Standard apartment washing machine capacity is 7–9 kg; 10 kg is a conservative maximum |
| Dirt Level | 0–100% | Natural percentage scale; 0% = pristine, 100% = maximally soiled |
| Wash Time | 0–120 min | Industry standard: quick wash = 15 min, cotton cycle = 90–120 min |

The universe is sampled at resolution $\Delta = 0.1$ kg / $1\%$ / $1$ min — fine enough for smooth MF evaluation without excessive memory.

---

### Q5. Why are 9 rules sufficient? Is the rule base complete?

**Answer:**

With 2 inputs, each with 3 linguistic terms, every possible linguistic combination of premises is:
$$3 \times 3 = 9 \text{ combinations}$$

A rule base is **complete** if every possible input combination activates at least one rule with non-zero firing strength. Since our MFs overlap and cover the entire universe with no gaps, for any $(x_1^*, x_2^*)$:

- At least one load term has $\mu > 0$
- At least one dirt term has $\mu > 0$

Therefore at least one rule fires, guaranteeing a valid output. The rule base is **complete**.

A rule base is **inconsistent** if two rules have the same antecedent but different consequents. Our matrix has no duplicates, so it is also **consistent**.

---

## PART B — MATHEMATICAL DEPTH (Q6–Q10)

---

### Q6. Why do you use MIN for AND? Could you use other t-norms?

**Answer:**

The **MIN t-norm** models the logical AND operation in Mamdani systems. A **t-norm** (triangular norm) is any function $T: [0,1]^2 \to [0,1]$ satisfying:
1. Boundary: $T(x, 1) = x$
2. Commutativity: $T(x, y) = T(y, x)$  
3. Monotonicity: $T(x, y) \leq T(x, z)$ if $y \leq z$
4. Associativity: $T(x, T(y, z)) = T(T(x, y), z)$

**Common t-norms:**

| T-norm | Formula | Behaviour |
|--------|---------|-----------|
| Minimum (Mamdani) | $\min(a, b)$ | Conservative, bounded by weakest term |
| Algebraic Product | $a \cdot b$ | Smooth, aggressive reduction |
| Łukasiewicz | $\max(a+b-1, 0)$ | Strong, zero unless both terms strong |
| Drastic | $\min(a,b)$ if $\max(a,b)=1$, else 0 | Very strict |

**Why MIN for this project:**  
MIN is computationally simplest, most interpretable, and is the classic Mamdani choice. It never inflates certainty — the rule firing strength is limited by the "bottleneck" premise, which is intellectually honest: the system is only as confident as its least certain input.

Product t-norm is also valid and produces smoother (though sometimes weaker) activations; it is the standard in Sugeno systems.

---

### Q7. Mathematically explain centroid defuzzification. When can it fail?

**Answer:**

**Centroid (Centre-of-Gravity):**

$$y^* = \frac{\int_{y_{min}}^{y_{max}} y \cdot \mu_{agg}(y) \, dy}{\int_{y_{min}}^{y_{max}} \mu_{agg}(y) \, dy}$$

In discrete form:
$$y^* = \frac{\sum_{i=0}^{N} y_i \cdot \mu_{agg}(y_i)}{\sum_{i=0}^{N} \mu_{agg}(y_i)}$$

This is the **weighted mean** of all output values, weighted by their membership degree.

**When it can fail:**

1. **Zero denominator**: If ALL rules fire with zero strength (impossible in our complete rule base, but could theoretically occur if inputs are outside the universe). Mitigation: hard-clamp inputs to universe bounds.

2. **Bimodal aggregation**: If two widely separated output terms (e.g., Short and Very Long) both fire strongly, the centroid may fall in a low-membership region between them — a physically meaningless value. In this system's current design, rules produce monotonically increasing output with input values, preventing this.

3. **Symmetric cancellation**: If the aggregated set is perfectly symmetric around the midpoint (60 min), all cases produce y*=60 min regardless of which rules fired. This is an MF design flaw, not inherent to the centroid method.

4. **Low resolution**: If $\Delta y$ is too large (e.g., 10 min steps), the discretization error may be significant. At $\Delta y = 1$ min the error is negligible.

---

### Q8. Why Mamdani over Sugeno? When would you use Sugeno?

**Answer:**

**Mamdani FIS:**
- Output: fuzzy sets → requires defuzzification
- Output MFs: any shape
- Rules: `IF A AND B THEN C` where C is a fuzzy set
- Interpretability: HIGH — each consequent has a linguistic label
- Computational cost: MODERATE (area computation for defuzzification)

**Sugeno (Takagi-Sugeno-Kang) FIS:**
- Output: crisp constant or linear function of inputs
- Rules: `IF A AND B THEN y = p·x₁ + q·x₂ + r`
- No defuzzification step needed (weighted average of crisp outputs)
- Interpretability: LOWER — output functions have no physical meaning
- Computational cost: LOW
- Suitable for: mathematical optimization, adaptive neuro-fuzzy systems (ANFIS), systems requiring guaranteed continuity of derivatives

**Why Mamdani here:**
This is an academic project focused on explainability and human-readable design. The output labels (Short, Normal, Long, Very Long) have direct semantic meaning that makes the system auditable by a domain expert (appliance engineer). A professor evaluating this system can trace any output back to specific rules.

**When to use Sugeno:** Real-time industrial embedded control where computational speed matters, or when ANFIS training is used to learn parameters from data.

---

### Q9. What happens when inputs are at the exact boundary between two membership functions?

**Answer:**

When a crisp input falls exactly at the **crossover point** of two adjacent MFs (where $\mu_A = \mu_B$), both terms have equal membership. For example, at Load Weight = 3.5 kg (approx. 50% crossover of Light and Medium):

- $\mu_{Light}(3.5) ≈ 0.5$  
- $\mu_{Medium}(3.5) ≈ 0.5$  
- $\mu_{Heavy}(3.5) = 0.0$

Both `Light` and `Medium` rules fire with equal weight on their weight-related activation. The weighted average output is the smooth linear interpolation between what the "Light" rules and "Medium" rules would produce independently. **This is fuzzy logic's graceful handling of boundary uncertainty** — instead of a hard flip, you get a proportional blend.

Mathematically, the output at the crossover point is exactly the weighted blend:
$$y^*_{boundary} = \frac{\alpha_{Light} \cdot C_{Light} + \alpha_{Medium} \cdot C_{Medium}}{\alpha_{Light} + \alpha_{Medium}}$$
_(approximation for single-active output terms)_

---

### Q10. How does the system behaviour change with extreme inputs?

**Answer:**

**Case: Maximum load (10 kg) + Maximum dirt (100%):**
- $\mu_{Heavy}(10) = 1.0$, $\mu_{Light}=\mu_{Medium}=0$
- $\mu_{High}(100) = 1.0$, $\mu_{Low}=\mu_{Medium}=0$
- Only Rule 9 fires: $\alpha_9 = \min(1, 1) = 1.0$
- The Very Long output MF is clipped at 1.0 (unchanged)
- Centroid of Very Long: $[90, 105, 120, 120]$  
  $y^* = $ centroid of trapmf centered at ~107.5 min ≈ **107–110 min**

**Case: Minimum load (0 kg) + Minimum dirt (0%):**
- Only Rule 1 fires at full strength: $\alpha_1 = 1.0$
- Short MF fully activated
- Centroid of Short trapmf $[0,0,20,40] ≈$ **15–18 min**

**Case: Medium (5 kg) + Medium (50%):**
- Rule 5 fires at $\alpha_5 = 1.0$ (both inputs at peak of Medium MFs)
- Rules 4, 6, 2, 8 may fire with lower strength due to MF shoulders
- Output centers tightly around the Normal MF centroid ≈ **~45 min**

The system produces bounded, physically sensible outputs at all extremes — a key property of a well-designed Mamdani FIS.

---

## PART C — DESIGN CHOICES (Q11–Q13)

---

### Q11. How would you add fabric type as a third input? What impact would it have?

**Answer:**

**New Input:** Fabric Type with terms: {Delicate, Normal, Sturdy}

**Impact on rule base:**
The 9-rule matrix becomes a 27-rule cube:
$$3 \times 3 \times 3 = 27 \text{ rules}$$

**Modified rules (examples):**
```
IF Load is Light AND Dirt is High AND Fabric is Delicate THEN Wash Time is Normal
  (high dirt but delicate → increase soak but not mechanical intensity)
IF Load is Heavy AND Dirt is High AND Fabric is Sturdy  THEN Wash Time is Very Long
  (same as R9 — maximum everything)
```

**Implementation changes:**
- Add new `Antecedent` with universe [0, 10] mapped to {0=Delicate, 5=Normal, 10=Sturdy}
- Add 3-term MFs for fabric
- Expand rule list to 27 entries
- The 3D control surface becomes a 4D hypervolume (not directly visualizable — use conditional slices)

**Challenge:** Rule explosion. At 4 inputs × 3 terms: $3^4 = 81$ rules. Hierarchical FIS can mitigate this: decompose into two two-input subsystems.

---

### Q12. What if two rules conflict (same antecedent, different consequent)?

**Answer:**

A **conflicting rule pair** would look like:
```
R_a: IF Load is Heavy AND Dirt is High THEN Wash Time is Short
R_b: IF Load is Heavy AND Dirt is High THEN Wash Time is Very Long
```

In Mamdani FIS, both rules fire with identical strength $\alpha$. The aggregation step (MAX) combines both clipped output MFs:

$$\mu_{agg}(y) = \max(\min(\alpha, \mu_{Short}(y)), \min(\alpha, \mu_{VeryLong}(y)))$$

The centroid of this bimodal distribution would fall somewhere in the middle (approximately Normal or Long range), which is **physically wrong** — it neither represents Short nor Very Long behaviour.

**How to resolve:**
1. **Rule prioritization**: Assign weights to rules; higher-priority rule overrides
2. **Rule merging**: Replace conflicting rules with a compromise consequent
3. **Author correction**: Review domain knowledge — conflicting rules indicate design error
4. **Weighted average**: Compute weighted centroid where weights are rule reliability scores

In our **well-designed 9-rule matrix**, no conflicts exist by construction — each (Load term, Dirt term) pair maps to exactly one Wash Time term.

---

### Q13. Why is a 3D control surface useful? What would an ideal surface look like?

**Answer:**

The **3D control surface** plots $y^* = f(x_1, x_2)$ — wash time as a function of all possible input combinations. It is the single most informative visualization for a 2-input fuzzy system.

**What to check in the surface:**

| Property | Ideal Behaviour | What it Confirms |
|----------|----------------|------------------|
| **Monotonicity** | Surface increases with both inputs | Rules are logically consistent |
| **Smoothness** | No sharp cliffs or discontinuities | MFs overlap adequately |
| **Range coverage** | Output spans the full [0, 120] range | All 4 output terms accessible |
| **Boundary values** | Extremes reach expected values | Trapezoidal boundary MFs work correctly |
| **Interior shape** | Smooth saddle-like interpolation | System generalises well |

**An ideal surface** for this system would:
- Rise from ~15 min at (0 kg, 0%) to ~108 min at (10 kg, 100%)
- Show a smooth, quasi-linear increase in both dimensions
- Have a slight flattening near the centre (Normal plateau around medium inputs)
- Show steeper gradient in the dirt direction (dirt affects wash time more aggressively than weight alone)

---

## PART D — CRITICAL & ADVANCED (Q14–Q15)

---

### Q14. Can fuzzy logic be replaced by a neural network here? What are the trade-offs?

**Answer:**

**Neural Network approach:**
- Train a regression network on input-output pairs $(x_1, x_2) \to y$
- Given enough data, can approximate the same surface with high accuracy
- **Black box**: cannot extract rules; a professor cannot audit the decision
- Requires labelled training data (hundreds of examples)
- No guarantee of physical plausibility for unseen inputs

**Fuzzy Logic approach:**
- **White box**: every output is directly traceable to a linguistic rule
- Requires expert knowledge, not training data
- Graceful degradation: adding rules improves accuracy without retraining
- Physically bounded output guaranteed

**Hybrid — ANFIS (Adaptive Neuro-Fuzzy Inference System):**
- Uses neural backpropagation to optimize MF parameters
- Combines interpretability of FL with adaptiveness of NN
- Best of both worlds — suitable for the Future Work section

**Conclusion for this project:** Fuzzy Logic is the correct choice because:
1. We have domain knowledge (expert rules) but no labelled data
2. The system must be interpretable and auditable
3. Computational cost of running 9 rules is negligible

---

### Q15. How would you validate that your fuzzy system is correct?

**Answer:**

**Validation strategy at multiple levels:**

**Level 1 — Logical Consistency:**
- Verify rule matrix has no conflicts or gaps
- Ensure every input combination activates ≥ 1 rule (completeness check)
- Confirm output increases monotonically with both inputs (physical sanity)

**Level 2 — Boundary Check:**
- Test all 4 corners: (0,0), (0,100), (10,0), (10,100)
- Expected: outputs near Short, Long, Normal, Very Long respectively

**Level 3 — Expert Validation:**
- Present 20 input scenarios to a washing machine domain expert
- Compare their recommended time with system output
- Compute Mean Absolute Error (MAE) against expert judgement

**Level 4 — Control Surface Analysis:**
- Generate 3D surface and verify:
  - No non-monotonic regions (local minima/maxima)
  - Smooth gradients (first derivative bounded)
  - Full output range utilised

**Level 5 — Sensitivity Analysis:**
- Perturb each input by ±5% and measure output sensitivity
- Large sensitivity → MF boundaries need widening
- Near-zero sensitivity → MFs too narrow (dead zone)

**Level 6 — Cross-validation (if data available):**
- Collect experimental wash quality scores at different (weight, dirt) combos
- Compute R² between predicted wash time and expert-rated adequate time
- Target R² > 0.85 for a production-quality system

---

## BONUS QUESTIONS

---

### BQ1. What is the difference between Type-1 and Type-2 fuzzy logic?

**Answer:** In Type-1 FL, membership functions are crisp: $\mu_A(x) \in [0,1]$ is a single number. In **Type-2 FL**, the membership degree is itself a fuzzy set — a distribution of possible membership values, capturing uncertainty *in the expert's knowledge itself*. Type-2 is more computationally expensive and suited for systems where different experts disagree on where the boundaries should be. For this project, Type-1 is sufficient.

---

### BQ2. If someone washes clean clothes, what does the system output?

**Answer:** With `dirt_level = 0%`, the `Low` dirt MF activates fully. Rules R1, R4, R7 fire depending on weight. R1 (Light + Low → Short) would dominate for low weights. Even at heavy load (R7: Heavy + Low → Normal), the output is ~40–50 min because heavy mechanical load requires water penetration time regardless of soiling. The system conservatively ensures the minimum viable cycle rather than "0 minutes" — which is physically correct.

---

### BQ3. Why do you use `np.arange` instead of `np.linspace` for the universe?

**Answer:** `np.arange(0, 10.1, 0.1)` generates exactly the same number of points as `np.linspace(0, 10, 101)` for this case. However, `np.arange` is preferred when an exact stepsize is important (ensuring the endpoint is handled explicitly). For fuzzy universes the choice is stylistic; both are equally correct. The critical factor is that the resolution (0.1 kg, 1%, 1 min) is fine enough that the discrete centroid approximation error is below 0.5 min.

---

*End of Viva Preparation Document*  
**Vishwakarma University | FSAPR 2026**
