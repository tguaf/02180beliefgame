# Belief Revision Agent — 02180 Introduction to Artificial Intelligence

## Overview

This project implements a **belief revision engine** in Python for propositional logic, as part of the DTU course *02180 Intro to AI*. The agent maintains a belief base and supports logical entailment checking, expansion, contraction, and revision — all verified against the five AGM postulates.

---

## Files

| File | Description |
|---|---|
| `belief_revision.py` | Core engine: parser, CNF conversion, resolution-based entailment, and belief base operations (expand, contract, revise). Also contains AGM postulate test functions. |
| `main.py` | Interactive command-line interface. Lets the user perform expansion, contraction, or revision step by step, and runs AGM tests after each operation. |
| `agm_benchmark.py` | Automated test suite. Runs all five AGM postulates across multiple scenarios and prints a comparative results table. |

---

## Requirements

- **Python 3.8 or higher**
- No external libraries required, the entire implementation uses only the Python standard library.

---

## How to Run

### Interactive mode (`main.py`)

Run the interactive agent from the terminal:

```bash
python main.py
```

The program will:
1. Display the current belief base (default: `["p", "p >> q"]`).
2. Ask you to choose an operation: **Expansion**, **Contraction**, or **Revision**.
3. Ask you to type a propositional formula.
4. Show the updated belief base.
5. Automatically run the AGM postulate tests on the formula you used.

**Example session:**
```
Current Belief Base:
0  p
1  p >> q

What operation do you want to perform?
  1 = Expansion
  2 = Contraction
  3 = Revision
  q = Quit

Your choice: 3

Revision:
What symbol are you considering? ~p

After revision by '~p': ['p >> q', '~p']
```

To exit, enter `q` at the operation prompt.

---

### AGM benchmark (`agm_benchmark.py`)

The benchmark is a **separate entry point** from the interactive agent. Running `main.py` will never trigger the benchmark — you interact with the agent only. To run the automated postulate test suite independently:

```bash
python agm_benchmark.py
```

This prints a formatted table showing, for each AGM postulate and scenario: the initial belief base, the formula applied, the resulting base, and whether the test passed or failed.

---

## Formula Syntax

When prompted for a formula, use the following notation:

| Connective | Symbol | Example |
|---|---|---|
| Negation (NOT) | `~` | `~p` |
| Conjunction (AND) | `&` | `p & q` |
| Disjunction (OR) | `\|` | `p \| q` |
| Implication | `>>` | `p >> q` |
| Biconditional | `<->` | `p <-> q` |

Parentheses are supported: e.g. `(p >> q) & ~r`

---

## Modifying the Initial Belief Base

The default belief base is defined at the top of `belief_revision.py`:

```python
belief_base = ["p", "p >> q"]
```

Edit this list to change the starting beliefs before running the program.

---

## AGM Postulates Tested

The implementation is verified against the following five AGM postulates:

1. **Success** — after revision by φ, φ is in the resulting belief base.
2. **Inclusion** — revision produces no more consequences than simple expansion.
3. **Vacuity** — if the base does not contradict φ, revision equals expansion.
4. **Consistency** — if φ is consistent, the revised base is consistent.
5. **Extensionality** — logically equivalent formulas produce equivalent revised bases.

---

## Implementation Notes

- **Entailment** is checked via resolution on CNF clauses.
- **Contraction** removes beliefs from oldest to newest until the target formula is no longer entailed.
- **Revision** is implemented via the Levi identity: contract by ¬φ, then expand by φ.
- The formula parser supports full propositional logic with operator precedence (`~` > `&` > `|` > `>>` > `<->`).
