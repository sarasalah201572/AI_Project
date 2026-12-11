# Connect-6 Project Audit Report

## 1. Overall Verdict

**PARTIALLY MET — severely compromised.**

Substantial source code exists for all six requirements (recursive Minimax, Alpha-Beta pruning, a pattern heuristic, board-size selection, a Pygame GUI/CLI, and basic performance controls). However, **the submission is effectively non-runnable as provided**:

- `python -m pytest -q` aborts with 2 collection errors (`cannot import name 'Board' from 'game.board'`).
- `import game`, `import game.game_state`, and `import ai.minimax` all fail.
- `python main.py` fails because `pygame` is not installed and no dependency manifest exists.
- `python -m game.cli` fails on the same package import error.
- `report/project_report.pdf` is a 0-byte file; `game/rules.py`, `ai/move_generator.py`, `experiments/benchmark.py`, `interface/menu.py`, `ai/__init__.py`, and several test files are empty.

In an **isolated copy with a minimal import shim** (emptying `game/__init__.py`), the 26 AI/heuristic tests pass, and Alpha-Beta returns the same moves as Minimax while visiting 2.6–9.5× fewer nodes. So the core algorithms are genuinely implemented, but they cannot be reached from the submitted project, and the playable flow does not implement the two-stone-per-turn Connect-6 rule.

---

## 2. Requirement-by-Requirement Checklist

### Requirement 1 — Minimax Algorithm Implementation: `[PARTIALLY MET]`

**Evidence found:**
- `ai/minimax.py:40–102` — `minimax(board, depth, is_maximizing, ai_player, last_move, stats)` recursively expands moves, checks terminal wins via `game.board.check_winner` (lines 44–51), applies a depth cutoff at line 53, and alternates max/min layers (lines 61–102).
- `ai/minimax.py:104–130` — `find_best_move()` evaluates each candidate at the root and returns the highest-scoring move.
- `ai/minimax.py:5–37` — `get_valid_moves()` generates local candidate moves (neighbours of occupied cells; centre cell on an empty board).
- `tests/test_minimax.py` contains 4 tests (take win, block loss, no board mutation, prefer own win); all 4 pass in the shimmed copy.

**Gaps / Issues:**
- **Unreachable in the submitted tree:** `game/__init__.py:18–26` imports `Board` from `game.board` (no such class exists) and `check_win`/`find_winning_line` from the empty `game/rules.py`; this breaks every import of `ai.minimax`.
- **Wrong game variant:** search places **one stone per ply**. Standard Connect-6 is 1 stone for Black first, then 2 stones per turn. No turn/stone-count state is modeled in the AI.
- `game/constants.py:12` defines `WIN_LENGTH = 6`, but `game/board.py:36` hardcodes `target=6` and `ai/heuristics.py:86` hardcodes a 6-cell window; constants are not used consistently.
- No draw/full-board detection in search; `get_valid_moves()` only returns an empty list in pathological cases, so a terminal draw is never scored.
- No transposition table, no iterative deepening, no move ordering beyond `sorted()` lexicographic order; depth is entirely caller-controlled (GUI uses `depth=2`).
- Terminal scores use `1_000_000 + depth` while `evaluate_window` can return exactly `1_000_000` for a completed line (`ai/heuristics.py:19`) — overlapping scales.

---

### Requirement 2 — Alpha-Beta Pruning Integration: `[PARTIALLY MET]`

**Evidence found:**
- `ai/alpha_beta.py:5–89` — `alpha_beta()` threads `alpha`/`beta` through recursion with proper cutoffs: `if alpha >= beta: break` in the maximizing branch (lines 55–58) and minimizing branch (lines 84–87).
- `ai/alpha_beta.py:93–125` — `find_best_move_alpha_beta()` carries root `alpha` forward between sibling moves (line 123).
- **Empirical verification** in the shimmed copy at depth 3 (6 positions, board sizes 10 and 19): Minimax and Alpha-Beta chose the **same move in all cases**; node counts dropped from 5,682→598 (9.5×), 5,981→2,090/2,267 (2.6–2.9×), and 4,462→1,065/1,101 (4.0–4.2×). `tests/test_alpha_beta.py` (4 tests) passes.

**Gaps / Issues:**
- Same blocking import failure as Minimax; the pruning code cannot run from `main.py` or `game.cli.py`.
- No move ordering, so pruning efficiency depends on lexicographic candidate order; on large boards at depth 4 the search still took ~2.45 s in measurement.
- Tests only assert the chosen move, not score equivalence across random positions; there is no automated Minimax-vs-Alpha-Beta equivalence test in the repository (the comparison in `compare_algorithms.py` is manual and executes at import time).
- Pruning preserves depth/optimality *within the simplified one-stone model*; it does not address the missing Connect-6 turn structure.

---

### Requirement 3 — Heuristic Function Design: `[PARTIALLY MET]`

**Evidence found:**
- `ai/heuristics.py:2–54` — `evaluate_window(window, player)` with scores for 1–6 stones (`1, 10, 100, 1000, 10000, 1000000`), a consecutive-run bonus (lines 24–43), and a broken-gap (e.g. `X X . X`) bonus (lines 45–52).
- `ai/heuristics.py:57–94` — `evaluate_board()` scans every 6-cell window in the 4 axes and computes `player − opponent` differential; `tests/test_ai.py` has 16 tests, all passing in the shimmed copy.

**Gaps / Issues:**
- `ai/heuristics.py:5–6` returns **0 for any window containing an opponent stone**, so closed fours and blocked threats are ignored in that window.
- No explicit modelling of key Connect-6 threats: open four, double-three, "three with two open ends", or forced-defence patterns; the gap bonus is a crude proxy.
- Window length hardcoded to 6 (lines 75, 86); no use of `constants.WIN_LENGTH`, no support for variant win lengths.
- Pure-Python O(n² × 4) window construction at every leaf; measured ~0.36 s at depth 3 and ~2.45 s at depth 4 on a nearly empty 19×19 board — "fast" only at the GUI's fixed depth 2.
- No incremental/cached evaluation; overlapping windows double-count stones.

---

### Requirement 4 — User-Selected Board Size (`n`): `[PARTIALLY MET]`

**Evidence found:**
- `interface/game_screen.py:11` — `BOARD_SIZES = [10, 15, 19]`; `choose_board_size()` at lines 19–71 renders a size-selection menu.
- `interface/game_screen.py:151–153` — cell size derived from the chosen `board_size`; drawing loops use `len(board)` (line 77).
- `game/cli.py:23–43` — `_prompt_board_size()` accepts an arbitrary integer `n` from the user.
- `game/board.py:1` — `create_board(size=19)` builds boards dynamically; `ai/minimax.py:6` and `ai/heuristics.py:58` derive size from `len(board)`.

**Gaps / Issues:**
- The **playable GUI only offers 3 fixed presets**; there is no free-form "custom n" entry.
- No validation that `n >= 6` in `create_board()` or the GUI; `constants.WIN_LENGTH` exists but is unused. With `n < 6`, `check_winner()` can never succeed.
- The CLI's arbitrary-size prompt is useless because `GameState` has no `.board.n`, `.is_over()`, `.play()`, `.undo()`, `.stones_left`, or `.current_player`, and its import is broken (`game/game_state.py:1` uses `from board import ...` instead of a relative import).
- Search depth is fixed at 2 regardless of `n`, and candidate radius is hardcoded to 1 (`ai/minimax.py:21–35`); strategy/complexity does **not** adapt to larger boards.
- No full-board draw handling in the GUI loop.

---

### Requirement 5 — User-Friendly Interface: `[PARTIALLY MET]`

**Evidence found:**
- `interface/game_screen.py:134–230` — `run_game()` initializes Pygame, shows the size menu, accepts mouse clicks, displays "Your Turn"/"Computer is thinking…"/winner text, and runs a 60 FPS loop.
- `interface/game_screen.py:196–216` — AI turn scheduling with an 800 ms delay before searching.
- `game/cli.py:45–133` — formatted board rendering, coordinate parsing, `undo`/`quit` commands, size prompt, winner/draw message.
- `main.py:5–6` calls `run_game()`.

**Gaps / Issues:**
- **`main.py` cannot start:** `pygame` is not installed (`ModuleNotFoundError`) and there is no `requirements.txt`, `pyproject.toml`, or setup instructions. The historical `main.py` in commit `c85ab30` had a graceful CLI fallback; the current version (lines 2–6) does not.
- Even with Pygame installed, `interface/game_screen.py:4` triggers the broken `game` package import, so the GUI still fails.
- The GUI implements **one stone per turn**, not Connect-6's 1-then-2 stones rule; the CLI docstring (`game/cli.py:79`) promises the correct rule but the code cannot deliver it.
- No restart button, return-to-menu option, draw detection, AI difficulty/time control, or move history display in the GUI.
- `compare_algorithms.py:5–30` performs searches at module import time (side effects); `game/__main__.py` also leads to the broken CLI.
- `report/project_report.pdf` is empty (0 bytes); no README or user documentation.

---

### Requirement 6 — Optimization and Performance: `[PARTIALLY MET]`

**Evidence found:**
- Depth limits: `ai/minimax.py:53`, `ai/alpha_beta.py:26`; GUI calls `depth=2` (`interface/game_screen.py:200–204`).
- Local candidate generation: `ai/minimax.py:5–37` (avoids scanning all moves at deeper plies).
- Alpha-Beta cutoffs and node counters: `ai/alpha_beta.py:55–58, 84–87`; `stats["nodes"]` in both search modules; `compare_algorithms.py:24–30` prints node counts.
- UI responsiveness: 800 ms delay before AI move (`interface/game_screen.py:199`) and `clock.tick(60)` (line 228).
- Measured pruning benefit: 2.6–9.5× fewer nodes; depth 2 on a 19×19 board with one stone: 35 nodes, ~0.03 s.

**Gaps / Issues:**
- **No transposition table/caching, no move ordering, no iterative deepening, no time or node budget controls** anywhere.
- `ai/move_generator.py` and `experiments/benchmark.py` are **empty (0 lines)** despite their names suggesting dedicated move generation and benchmarking.
- The "800 ms delay" is an artificial sleep, not non-blocking search; the AI still computes synchronously on the UI thread and can freeze the window at higher depth/large `n` (measured depth 4 ≈ 2.45 s).
- Complexity grows sharply with depth: ~0.36 s at depth 3 vs ~2.45 s at depth 4 on a sparse 19×19 board; fixed depth is not adapted to board size.
- Heuristic recomputes full-board windows at every leaf; no incremental scoring or bitboard representation.

---

## 3. Missing & Incomplete Items Summary (Prioritized)

### P0 — Critical (must fix before submission; currently blocks all functionality)

- **Restore a consistent `game` package.** `game/__init__.py:18–26` exports `Board`, `check_win`, and `find_winning_line`, but `game/board.py` has no `Board` class and `game/rules.py` is empty. Fix the exports **or** restore the implementations. Note: commit `c85ab30` in this repository contains a complete `Board` class, `rules.py`, and `GameState` that were overwritten by commit `ecc182e`; recovering them is the fastest path.
- **Fix `game/game_state.py:1`** (`from board import ...` → relative import) and complete its API to match `game/cli.py` (`play`, `is_over`, `undo`, `copy`, `stones_left`, `current_player`, `legal_moves`, `board.n/grid`) — or rewrite the CLI against the simplified `play_move` API. Currently `GameState(19)` cannot even be constructed.
- **Implement actual Connect-6 turn rules:** Black places 1 stone, then each player places **2 stones per turn**, with an immediate win on the first stone of a turn. The GUI (`interface/game_screen.py:186–214`) and the AI both use one stone per turn. `tests/test_game.py` already specifies the correct behaviour.
- **Make the project runnable:** declare/install `pygame` (add `requirements.txt`) and restore the CLI fallback in `main.py` (present in commit `c85ab30`, absent now) so the game works headlessly; ensure `python -m pytest` collects without errors.

### P1 — High priority

- **Add custom board-size input to the GUI** (currently only 10/15/19 presets) and validate `n >= 6` everywhere using `constants.WIN_LENGTH`.
- **Adapt search to board size and user control:** configurable depth/time/node limits, iterative deepening, and move ordering; avoid a hard-coded `depth=2` for all boards.
- **Implement the missing modules:** `experiments/benchmark.py` (real benchmarks of nodes/time/minimax-vs-alpha-beta) and `ai/move_generator.py` (dedicated threat-aware candidate ordering), both currently empty.
- **Integrate automated tests into a runnable suite:** the 526-line `tests/test_game.py` cannot collect at all; current `pytest` run aborts with 2 errors.
- **Add a transposition table and non-blocking AI search** (worker/thread or incremental search) instead of the 800 ms sleep on the UI thread.

### P2 — Medium / polish

- Strengthen the heuristic with open-end and double-threat detection, use `WIN_LENGTH` instead of hardcoded 6, and consider incremental window evaluation.
- Add draw/full-board handling, restart/back-to-menu buttons, undo, and AI difficulty selection to the GUI.
- Remove import-time side effects from `compare_algorithms.py`; remove committed `__pycache__` bytecode artifacts.
- Replace the 0-byte `report/project_report.pdf` with a real report and add a README with setup/run instructions.

**Bottom line:** the algorithmic ideas are present and the core search was verified correct in isolation, but the submitted tree is broken at the package/import level, lacks the defining two-stone Connect-6 rule, and has no working dependency/setup path. These must be resolved before the project can be considered a complete submission.
