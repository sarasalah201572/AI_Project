# Connect-6 Heuristics

This document explains the two independent evaluation functions in
`ai/heuristics.py`, how they differ, and what that difference costs.

Both functions have the same public contract:

```python
score = heuristic_x(board, player)
```

* `board` may be a `game.board.Board` or a plain `board[row][col]` grid.
* `player` is `BLACK` (1) or `WHITE` (2).
* The score is from `player`'s point of view: positive is good, negative is
  bad.
* A completed line returns `+HEURISTIC_WIN_SCORE`
  (1,000,000,000) or `-HEURISTIC_WIN_SCORE`, far above any non-terminal
  position.
* Neither function calls the other, shares cached state, or knows anything
  about Minimax / Alpha-Beta.

The search algorithms receive the heuristic as an injected callable, so all
four combinations (Minimax/Alpha-Beta × Heuristic 1/2) use exactly the same
algorithm code.

---

## Heuristic 1 — simple clean-window material

`heuristic_1` scans every length-6 window on the four axes (horizontal,
vertical, both diagonals). For each window:

1. If the window contains **both** colours it is ignored.
2. If it contains only the opponent, the opponent's value is subtracted.
3. If it contains only `player`, the value below is added.

| Stones in clean window | 1 | 2 | 3 | 4 | 5 |
|------------------------|---|---|---|---|---|
| Weight                 | 1 | 10 | 100 | 10,000 | 100,000 |

A window with six stones is a terminal win. The final score is the
player's total minus the opponent's total.

**What it measures:** raw material / potential. It is cheap, stable and
easy to explain, but it treats a blocked line and a useless line the same
way (both are ignored) and it has no explicit notion of open ends or of a
four being an immediate two-stone threat.

---

## Heuristic 2 — threat- and position-aware evaluation

`heuristic_2` starts from the same clean-window idea but adds five pieces
of Connect-6-specific knowledge:

1. **Larger base values**

   | Stones in clean window | 1 | 2 | 3 | 4 | 5 |
   |------------------------|---|---|---|---|---|
   | Weight                 | 2 | 20 | 250 | 6,000 | 90,000 |

2. **Open / half-open / closed multiplier.** The cells immediately before
   and after a window are inspected along the same axis:
   * two empty exterior ends → value × 3/2 (fully open),
   * one empty exterior end or a connected own stone → value × 5/4,
   * closed on both ends → value × 4/5.

3. **Explicit forcing threats.** In Connect-6 a player places **two**
   stones per turn, so:
   * a clean **four** can be completed in one turn → `+45,000`,
   * a clean **five** needs only one stone → `+250,000`.
   The opponent's fours and fives receive the same bonus and are then
   multiplied by `OPPONENT_THREAT_FACTOR = 3`, creating a deliberate
   defensive bias: stopping a forcing line is worth more than building a
   symmetric one.

4. **Double-threat bonus.** Two or more simultaneous forcing windows add
   `80,000` per extra threat.

5. **Central-position bonus.** Every stone adds
   `max(0, centre - Chebyshev_distance_to_centre) * 3`; the opponent's
   stones subtract the same amount.

**What it measures:** not just how many stones are near a line, but how
dangerous the line is right now, whether it is extendable, and whether the
opponent is about to force a win.

---

## Why Heuristic 2 should be stronger

* A four in Connect-6 is not “slightly better than a three”; it is a
  one-turn win threat. Heuristic 1 gives four stones 10,000, while
  Heuristic 2 gives at least 6,000 + 45,000 and multiplies it when open.
* Heuristic 1 ignores the difference between an open and a blocked line of
  the same length. Heuristic 2 explicitly rewards open ends and penalises
  closed ones.
* Heuristic 2 is deliberately defensive: the opponent's forcing threats
  are weighted more heavily than the player's own, which helps the search
  choose blocking moves instead of racing to lose.
* The central bonus discourages pointless edge play during the opening.

These advantages are most visible in tactical positions (open fours,
double threats, must-block situations). On quiet positions both functions
usually agree, which is expected.

---

## Time-cost trade-off

Both heuristics use the same four-direction window scan, so their
asymptotic cost is the same: `O(n² × 4 × 6)`. Heuristic 2 does more work
per window (open-end inspection, threat bookkeeping) plus one extra
`O(n²)` centre pass. The benchmark on an 8×8 board at depth 2 produced
identical node counts for H1 and H2 (the search explores the same tree);
wall-clock time differed by only a small constant factor, typically in the
0–20 % range depending on the run:

| Combination | Nodes | Typical time |
|---|---:|---:|
| Minimax + H1 | 156 | ~40 ms |
| Minimax + H2 | 156 | ~45 ms |
| Alpha-Beta + H1 | 68 | ~35 ms |
| Alpha-Beta + H2 | 68 | ~35 ms |

The extra cost buys better tactical evaluation at the leaves, which matters
much more than the per-leaf constant factor. On larger boards or deeper
searches the dominant cost is still the branching factor, not the
heuristic difference.

---

## Reproducing the comparison

```bash
python -m pytest -q tests/test_heuristics.py -s
python -m experiments.benchmark
```

`tests/test_heuristics.py` prints both scores for hand-made positions
(empty, three, open four, blocked four, six in a row). The benchmark runs
all four algorithm/heuristic combinations and then plays Heuristic 1 vs
Heuristic 2 self-play matches with Alpha-Beta at the same depth, reporting
wins/losses/draws, nodes and average time per move.
