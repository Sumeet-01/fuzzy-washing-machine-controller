# 🫧 HOW TO USE THIS PROJECT
## Complete Beginner's Guide — No Prior Knowledge Required

> **You do NOT need to know fuzzy logic, Python, or FSAPR to run this project.**  
> Just follow the steps below in order.

---

## WHAT DOES THIS PROJECT ACTUALLY DO?

Imagine a smart washing machine that can figure out **how long to wash your clothes**
by itself — based on:

1. **How heavy the load is** (are you washing 2 shirts or a full drum of bedsheets?)
2. **How dirty the clothes are** (lightly worn office shirt, or muddy football kit?)

You tell the machine those two things, and it tells you:
> *"Wash for 45 minutes"* or *"Wash for 85 minutes"*

That's it. This project simulates exactly that smart controller using a technique called
**Fuzzy Logic** — which basically means the computer thinks in human terms like
*"medium dirty"* or *"fairly heavy"* instead of just raw numbers.

---

## STEP 0 — DO YOU HAVE PYTHON?

Before anything else, check if Python is installed on your computer.

**Open a terminal / command prompt and type:**
```
python --version
```

You should see something like: `Python 3.10.x` or `Python 3.11.x`

✅ If you see that → **Go to Step 1**  
❌ If you get an error → **Download Python from https://www.python.org/downloads/**
(choose version 3.10 or higher, make sure to check "Add to PATH" during install)

---

## STEP 1 — OPEN THE PROJECT FOLDER

Navigate to the project folder in your terminal:

```
cd "C:\Users\Sumeet Sangwan\Desktop\Vishwakarma University\Vishwakarma University 3rd Year\Sem 2\FSAPR\Project"
```

> **Tip:** You can also right-click the `Project` folder in Windows Explorer and
> choose "Open in Terminal" or "Open PowerShell window here".

---

## STEP 2 — INSTALL THE REQUIRED LIBRARIES (ONE TIME ONLY)

The project needs a few Python libraries. Install them with this single command:

```
pip install -r requirements.txt
```

You will see a bunch of text scrolling — that's normal. Wait until it says
*"Successfully installed..."*.

> ⚠️ If you see `pip: command not found`, try `pip3` instead of `pip`.  
> ⚠️ If you see a `permissions` error, try adding `--user` at the end:
> `pip install -r requirements.txt --user`

For the **Streamlit web app** also run:
```
pip install streamlit
```

You only need to do Step 2 **once** on your computer.

---

## STEP 3 — CHOOSE HOW TO RUN THE PROJECT

There are **3 ways** to use this project. Pick the one that suits you:

---

### 🌐 OPTION A — Streamlit Web App (RECOMMENDED — Easiest & Most Impressive)

This opens a **professional web page in your browser** with sliders you can drag.

**Run this command:**
```
streamlit run src/app.py
```

Your browser will automatically open at `http://localhost:8501`

**What you'll see:**
```
┌─────────────────────────────────────────────────────────────────┐
│  🫧 FUZZY WASHING MACHINE CONTROLLER                            │
│                                                                 │
│  SIDEBAR:                  MAIN AREA:                           │
│  ┌──────────────────┐      ┌───────────────────────────────┐   │
│  │ 🏋️ Load Weight   │      │ ⏱ Computed Wash Time          │   │
│  │  ●────────  5 kg │      │     45.0 min                  │   │
│  │                  │      │   [ Normal Cycle ]            │   │
│  │ 🪣 Dirt Level    │      └───────────────────────────────┘   │
│  │  ●────────  50%  │      [Tabs: Rules | Inference | MF]      │
│  └──────────────────┘                                          │
└─────────────────────────────────────────────────────────────────┘
```

**How to use it:**
1. Drag the **"Load Weight"** slider in the sidebar to set how heavy the clothes are
2. Drag the **"Dirt Level"** slider to set how dirty the clothes are
3. The wash time **updates instantly** on the right side
4. Click the **tabs** (Rule Firing Strengths / Inference / Membership Functions)
   to explore what's happening inside the system
5. Scroll down to see the **rule table** and **example scenarios**

**To stop the app:** Press `Ctrl + C` in the terminal.

---

### 💻 OPTION B — Command Line (Text-based, for terminal users)

This runs directly in your terminal. You type the input values and get text output.

**Run this command:**
```
python src/fuzzy_washing_machine.py
```

**What you'll see — walk-through:**

```
═══════════════════════════════════════════════════════════════════
  FUZZY LOGIC WASHING MACHINE CONTROLLER
  Vishwakarma University | FSAPR Project 2026
═══════════════════════════════════════════════════════════════════

This tool calculates the ideal wash time for your laundry.

──────────────────────────────────────────────────────
QUESTION 1 — How heavy is the load?
  (0 kg = empty drum,  10 kg = completely full drum)
  Enter load weight in kg [0 – 10]:
```

> You type a number, e.g. `7` and press Enter.

```
  ✔ Load category: Heavy (full drum)

──────────────────────────────────────────────────────
QUESTION 2 — How dirty are the clothes?
  (0% = clean/barely worn,  100% = extremely dirty)
  Enter dirt level in % [0 – 100]:
```

> You type a number, e.g. `70` and press Enter.

```
  Running fuzzy inference ... done.

┌─────────────────────────────────────────────┐
│  Load Weight :   7.0 kg  →  Heavy (full drum)              │
│  Dirt Level  :  70.0 %   →  High (heavily soiled)          │
│                                             │
│  ★ WASH TIME :   79.1 minutes               │
│    Category  : Long   — heavy-duty cycle    │
└─────────────────────────────────────────────┘

What would you like to do next?
  [1] Show membership function plots
  [2] Show step-by-step inference diagram for these inputs
  [3] Generate 3D control surface
  [4] Run all 15 test cases
  [5] Try different inputs
  [0] Exit
```

> Type the option number and press Enter to continue.

**Input rules:**
- Load Weight: any number from `0` to `10` (decimals allowed, e.g. `4.5`)
- Dirt Level: any whole number from `0` to `100`
- Type `0` to exit the menu

---

### 🖥️ OPTION C — Desktop GUI with Tkinter (Dark-themed window)

This opens a native desktop application window.

**Run this command:**
```
python src/gui_controller.py
```

**What you'll see:**  
A desktop window with:
- Sliders on the left for Load Weight and Dirt Level
- Live wash time display (updates as you drag)
- Charts on the right showing fired rules and fuzzy output

---

## INPUT REFERENCE GUIDE

### Load Weight — What value should I enter?

| Your situation | Estimated weight | Enter |
|---|---|---|
| Just a few socks/underwear | ~0.5 kg | `0.5` |
| 2–3 T-shirts | ~1 kg | `1` |
| A week's worth of shirts | ~3 kg | `3` |
| Mixed load (shirts + jeans) | ~5 kg | `5` |
| Heavy load (jeans + jackets) | ~7 kg | `7` |
| Full drum (bedsheets + towels) | ~9 kg | `9` |
| Completely packed drum | 10 kg | `10` |

### Dirt Level — What % should I enter?

| Your situation | Dirt Level |
|---|---|
| Clothes worn once to office | 5–15% |
| Clothes worn for a full day | 30–40% |
| Gym clothes after workout | 55–65% |
| Clothes worn for two days | 60–70% |
| Sports kit (football, etc.) | 70–80% |
| Garden/farm work clothes | 85–95% |
| Paint-covered or mud-caked | 95–100% |

---

## UNDERSTANDING THE OUTPUT

### What do the category names mean?

| Category | Wash Time | What it means |
|---|---|---|
| **Short** | < 35 min | Quick rinse — clothes barely need washing |
| **Normal** | 35–65 min | Standard everyday wash cycle |
| **Long** | 65–95 min | Thorough heavy-duty wash |
| **Very Long** | > 95 min | Maximum wash — heavily soiled full load |

### Why isn't the answer simply "30 minutes" or "60 minutes"?

Because fuzzy logic gives a **precise continuous answer**, not just a preset level.
The exact number (like 45.0 or 79.1 minutes) is calculated from the combined effect
of both your inputs using mathematics — it's not rounded to the nearest preset.

---

## WHAT ARE ALL THOSE CHARTS? (Simple Explanations)

### Membership Functions Chart
Shows how fuzzy words like "Heavy" or "Dirty" are defined mathematically.
For example, 6 kg is not just "Heavy" — it's **67% Heavy and 33% Medium** at the same time.
That's fuzzy logic in action.

### Rule Firing Strengths Bar Chart
Shows which of the 9 rules matched your input and how strongly.
Example: if you enter 7 kg + 70% dirt, the rule
*"IF Heavy AND High THEN Very Long"* will fire with a strength of 0.67.

### Aggregated Output Plot (Inference Diagram)
Shows the combined fuzzy result of all the rules that fired.
The orange shaded area is the "fuzzy answer".
The green line is the **centroid** — the middle balancing point of that area.
That centroid = your final wash time number.

---

## COMMON ERRORS & FIXES

| Error | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'skfuzzy'` | Run `pip install scikit-fuzzy` |
| `ModuleNotFoundError: No module named 'streamlit'` | Run `pip install streamlit` |
| `ModuleNotFoundError: No module named 'matplotlib'` | Run `pip install matplotlib` |
| Streamlit opens but shows an error | Make sure you run from the project root folder, not from inside `src/` |
| `python: command not found` | Try `python3` instead of `python` on Mac/Linux |
| Window closes immediately | Run from terminal, not by double-clicking the file |
| Plots don't appear | They are saved to the `outputs/` folder automatically |

---

## PROJECT FILE MAP — What is each file?

```
Project/
│
├── README.md                      ← Project summary + technical details
├── requirements.txt               ← List of Python packages to install
├── GUIDE.md                       ← ★ THIS FILE — how to use the project
│
├── src/
│   ├── app.py                     ← 🌐 Streamlit web app (RECOMMENDED)
│   ├── fuzzy_washing_machine.py   ← 💻 Command-line tool + all the math
│   └── gui_controller.py          ← 🖥️ Desktop window app (Tkinter)
│
├── docs/
│   ├── project_report.md          ← 📝 Full academic report (for submission)
│   ├── viva_questions.md          ← 🎓 15+ viva Q&A with deep answers
│   └── presentation_outline.md   ← 📊 Slide-by-slide PPT guide (18 slides)
│
└── outputs/                       ← 🖼️ All generated plots are saved here
    ├── membership_functions.png
    ├── control_surface_3d.png
    ├── control_surface_heatmap.png
    └── inference_*.png
```

**Question: Which file should I open for my viva/exam?**
- Start with `docs/viva_questions.md` — it has everything you need for tough questions
- Then read `docs/project_report.md` for the full theory
- Use `docs/presentation_outline.md` to prepare your slides

---

## QUICK-START CHEAT SHEET

```
# 1. Open terminal in the Project folder

# 2. Install packages (first time only)
pip install -r requirements.txt
pip install streamlit

# 3. Run the web app
streamlit run src/app.py

# --- OR ---

# 3b. Run the command-line version
python src/fuzzy_washing_machine.py

# --- OR ---

# 3c. Run the desktop GUI
python src/gui_controller.py
```

---

## WHAT IS FSAPR? (One-paragraph plain-English explanation)

**FSAPR stands for Fuzzy Systems and Pattern Recognition.**
It is a branch of computer science / engineering that deals with problems
where things don't have a definite yes/no answer.

Real life is full of such things:
- Is this water *hot*? (at what exact degree does it become "hot"?)
- Is this person *tall*?
- Is this load of laundry *heavy*?

Classical computers only understand 0 and 1. Fuzzy Systems let computers
work with concepts like *"somewhat hot"*, *"fairly tall"*, or *"moderately dirty"*
— just like a human expert would think.

**Pattern Recognition** is the other half of FSAPR: teaching computers to
identify patterns (like recognising spoken words, handwriting, or images).
This project focuses on the **Fuzzy Systems** part.

---

## WHAT IS FUZZY LOGIC? (One-paragraph plain-English explanation)

Think of a light dimmer switch. A classical switch is either ON or OFF.
A dimmer switch can be at 30%, 70%, or anywhere in between.

Fuzzy Logic is like a dimmer switch for truth.

Instead of saying *"this load IS heavy"* (ON/OFF),
fuzzy logic says *"this load is 67% heavy and 33% medium"*.

The washing machine's brain rules are written in human-like language:
*"IF the load is heavy AND the clothes are very dirty THEN wash for a very long time."*

The math then combines all such rules and calculates the exact number of minutes.
That's the whole project.

---

*Guide written for Sumeet Sangwan | Vishwakarma University | FSAPR 2026*
