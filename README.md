# Fuzzy Logic-Based Washing Machine Controller

**Intelligent wash cycle prediction using Load Weight and Dirt Level.**  
*Vishwakarma University | FSAPR Project | Sumeet Sangwan | 2026*

---

## Project Overview

This project implements a complete **Mamdani Fuzzy Inference System (FIS)** that automatically computes the optimal wash cycle duration for a washing machine based on two sensor inputs:

| Input             | Range    | Description                      |
|-------------------|----------|----------------------------------|
| Load Weight       | 0–10 kg  | Total mass of clothes in drum    |
| Dirt Level        | 0–100%   | Estimated soiling intensity      |
| **Output**        | **Range**| **Description**                  |
| Wash Time         | 0–120 min| Recommended wash cycle duration  |

### Method: Mamdani FIS
- **Fuzzification**: Triangular + Trapezoidal MFs
- **Inference**: AND = MIN operator (9 rules)
- **Aggregation**: MAX operator
- **Defuzzification**: Centroid (Centre-of-Gravity)

---

## Folder Structure

```
Project/
│
├── src/
│   ├── fuzzy_washing_machine.py   ← Main fuzzy engine + plots
│   └── gui_controller.py         ← Interactive Tkinter GUI
│
├── docs/
│   ├── project_report.md         ← Full academic report
│   ├── viva_questions.md         ← 15+ Q&A with academic answers
│   └── presentation_outline.md  ← Slide-by-slide PPT structure
│
├── outputs/                      ← Auto-generated plots saved here
│   ├── membership_functions.png
│   ├── control_surface_3d.png
│   ├── control_surface_heatmap.png
│   └── inference_*.png
│
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Main Fuzzy System

```bash
cd src
python fuzzy_washing_machine.py
```

This will:
1. Display all membership function plots
2. Run 15 test cases and print a results table
3. Visualize a single inference step-by-step (default: 7 kg, 70%)
4. Generate the 2D heatmap
5. Generate the 3D control surface
6. Save all plots to `outputs/`

### 3. Launch the Interactive GUI

```bash
cd src
python gui_controller.py
```

The GUI provides:
- Real-time sliders for Load Weight and Dirt Level
- Live wash time display updated on every slider move
- Rule firing strength bar chart
- Aggregated fuzzy output plot with centroid marker
- Membership function reference panel
- Test case results table

---

## Membership Functions

### Load Weight (0–10 kg)

| Term   | Type        | Parameters    |
|--------|-------------|---------------|
| Light  | Trapezoidal | [0, 0, 2, 5]  |
| Medium | Triangular  | [2, 5, 8]     |
| Heavy  | Trapezoidal | [5, 8, 10, 10]|

### Dirt Level (0–100%)

| Term   | Type        | Parameters         |
|--------|-------------|--------------------|
| Low    | Trapezoidal | [0, 0, 20, 50]     |
| Medium | Triangular  | [20, 50, 80]       |
| High   | Trapezoidal | [50, 80, 100, 100] |

### Wash Time (0–120 min)

| Term      | Type        | Parameters           |
|-----------|-------------|----------------------|
| Short     | Trapezoidal | [0, 0, 20, 40]       |
| Normal    | Triangular  | [20, 45, 70]         |
| Long      | Triangular  | [60, 80, 100]        |
| Very Long | Trapezoidal | [90, 105, 120, 120]  |

---

## Rule Base

```
R1: IF Load=Light  AND Dirt=Low    THEN Time=Short
R2: IF Load=Light  AND Dirt=Medium THEN Time=Normal
R3: IF Load=Light  AND Dirt=High   THEN Time=Long
R4: IF Load=Medium AND Dirt=Low    THEN Time=Normal
R5: IF Load=Medium AND Dirt=Medium THEN Time=Normal
R6: IF Load=Medium AND Dirt=High   THEN Time=Long
R7: IF Load=Heavy  AND Dirt=Low    THEN Time=Normal
R8: IF Load=Heavy  AND Dirt=Medium THEN Time=Long
R9: IF Load=Heavy  AND Dirt=High   THEN Time=Very Long
```

**Rule Matrix:**

|               | Dirt: Low | Dirt: Medium | Dirt: High |
|---------------|:---------:|:------------:|:----------:|
| Load: Light   | Short     | Normal       | Long       |
| Load: Medium  | Normal    | Normal       | Long       |
| Load: Heavy   | Normal    | Long         | Very Long  |

---

## Sample Outputs

| Weight (kg) | Dirt (%) | Wash Time (min) | Category  |
|-------------|----------|-----------------|-----------|
| 0.5         | 5        | ~17             | Short     |
| 5.0         | 50       | ~46             | Normal    |
| 7.0         | 70       | ~85             | Long      |
| 9.5         | 95       | ~108            | Very Long |
| 0.5         | 90       | ~70             | Long      |
| 9.5         | 5        | ~45             | Normal    |

---

## Mathematical Model

**Fuzzification** (Triangular MF example):

$$\text{trimf}(x; a, b, c) = \max\left(0,\ \min\left(\frac{x-a}{b-a},\ \frac{c-x}{c-b}\right)\right)$$

**Rule Evaluation** (AND = MIN):

$$\alpha_k = \min\left(\mu_{A_k}(x_1^*),\ \mu_{B_k}(x_2^*)\right)$$

**Aggregation** (MAX):

$$\mu_{agg}(y) = \max_{k=1}^{9}\ \min\left(\alpha_k,\ \mu_{C_k}(y)\right)$$

**Defuzzification** (Centroid):

$$y^* = \frac{\displaystyle\sum_{y=0}^{120} y \cdot \mu_{agg}(y)}{\displaystyle\sum_{y=0}^{120} \mu_{agg}(y)}$$

---

## Documentation

| Document | Description |
|----------|-------------|
| [Project Report](docs/project_report.md) | Full academic writeup with math, design rationale, test cases |
| [Viva Q&A](docs/viva_questions.md) | 15+ tough questions with complete technical answers |
| [Presentation Outline](docs/presentation_outline.md) | 18-slide PPT structure with speaker notes |

---

## Dependencies

```
numpy>=1.22
scikit-fuzzy>=0.4.2
matplotlib>=3.5
scipy>=1.8
networkx>=2.7
```

Install with: `pip install -r requirements.txt`

---

## Key Design Decisions

1. **Why Mamdani, not Sugeno?** — Mamdani produces linguistically interpretable output sets with semantic labels (Short/Normal/Long/Very Long). Sugeno's crisp output functions are less interpretable for academic evaluation.

2. **Why trapezoidal MFs at boundaries?** — Ensures values at the physical extremes (0 kg, 100% dirt) achieve full (1.0) membership certainty without ambiguity.

3. **Why centroid defuzzification?** — Considers the complete shape of the aggregated fuzzy set, producing smooth and proportional output. Preferred over Mean-of-Maximum for continuous control applications.

4. **Why 9 rules?** — Complete coverage: $3^2 = 9$ covers every possible linguistic combination of 2 three-term inputs. No inconsistencies; no dead zones.

---

## Author

**Sumeet Sangwan**  
Third Year, Computer Engineering  
Vishwakarma University, Pune  
Subject: FSAPR (Fuzzy Systems and Pattern Recognition)  
Academic Year: 2025–2026, Semester 2

---

*For questions, refer to the [Viva Q&A](docs/viva_questions.md) document.*
