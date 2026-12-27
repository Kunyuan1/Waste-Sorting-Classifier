# Rule design — final

Signed off by a TA on 2026-09-29. Implemented in `rule_based.py`.

**Final rule:** hue < 32 and saturation > 60 → organics; saturation < 30 → garbage; otherwise recycling.

## Structure

Rules run top to bottom; the first one that matches decides the bin.

```
Rule 1:  if ______  then ______
Rule 2:  if ______  then ______
Rule 3:  if ______  then ______
Otherwise: recycling
```

## Evidence (FINDINGS.md F10)

Baseline over the 1,160 measured training photos: 69% recycling, 10% organics,
21% garbage.

| Test | rec | org | gar | Signal |
|---|---|---|---|---|
| `saturation < 30` | 73% | 1% | 26% | almost never organics |
| `saturation > 95` | 58% | 20% | 22% | organics x2 |
| `hue < 32` | 67% | 18% | 15% | organics x1.8, plus both cardboards |
| `edge_density > 0.1` | 63% | 16% | 20% | magazines, newspaper, food waste |
| `brightness > 200` | 78% | 5% | 18% | mild recycling |
| `hough_circles < 1` | 78% | 3% | 19% | mild recycling |

## Constraint

Macro-F1 averages the three bins equally. A rule set that never outputs
"garbage" scores zero on garbage and loses a third of its score up front, so at
least one rule must output organics and at least one must output garbage.

Nothing strongly identifies garbage. The best signal, `saturation < 30`, reaches
26% against a 21% baseline.

## Questions to answer

1. What is the organics rule?
2. What is the garbage rule, given that no signal is strong?
3. What order? `hue < 32` catches cardboard as well as food, so whatever runs
   first decides which bin cardboard lands in.

## Next

Write the answers in plain English, then run the full rule set against the
training photos to see what it actually does before TA sign-off.
