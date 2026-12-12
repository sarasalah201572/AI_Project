# Connect-6 AI Project — Figures and Experimental Results

This document contains four report-ready figures. The two flowcharts and the heuristic explanation are derived from the submitted source code. Figure 4 uses results obtained by running the project's own benchmark script; it is not a theoretical complexity chart.

## Figure 1. Alpha-Beta Search Flowchart

```mermaid
flowchart TD
    A([AI turn: Alpha-Beta selected]) --> B[Read board-size search parameters]
    B --> C[Start iterative_deepening with deadline]
    C --> D{Depth 1 through maximum depth?}
    D -- No --> Z[Return best move from last completed depth]
    D -- Yes --> E{Deadline already reached?}
    E -- Yes --> Z
    E -- No --> F[Call find_best_move_alpha_beta at current depth]
    F --> G[Validate GameState and AI turn; initialize stats if needed]
    G --> H[Generate ordered root moves]
    H --> I{Any root moves?}
    I -- No --> J[Return None]
    I -- Yes --> K[Set root best score to negative infinity]
    K --> L[Take next root candidate]
    L --> M{Deadline reached?}
    M -- Yes --> N[Raise SearchTimeout]
    M -- No --> O[game.play candidate]
    O --> P[Call alpha_beta at depth minus 1<br/>with alpha = negative infinity, beta = positive infinity]
    P --> Q[game.undo in finally block]
    Q --> R[Update root best score and best move]
    R --> S{More root candidates?}
    S -- Yes --> L
    S -- No --> T[Return best move for this depth]
    T --> U[Keep this completed-depth move]
    U --> V{More depths and time remains?}
    V -- Yes --> D
    V -- No --> Z

    subgraph RECURSIVE_SEARCH[Recursive alpha_beta function]
      AA([Enter alpha_beta]) --> AB[Increment stats nodes]
      AB --> AC{Deadline expired?}
      AC -- Yes --> AD[Raise SearchTimeout]
      AC -- No --> AE{Winner exists?}
      AE -- Yes --> AF[Return +WIN_SCORE + depth<br/>if AI won; otherwise -WIN_SCORE - depth]
      AE -- No --> AG{Game over / board full?}
      AG -- Yes --> AH[Return 0 for draw]
      AG -- No --> AI{Depth equals zero?}
      AI -- Yes --> AJ[Return selected heuristic score<br/>H1 or H2]
      AI -- No --> AK[Generate ordered_moves for current player]
      AK --> AL{No moves?}
      AL -- Yes --> AM[Return 0]
      AL -- No --> AN{Current player is AI?}
      AN -- Yes --> AO[Maximizing node: best = -infinity]
      AN -- No --> AP[Minimizing node: best = +infinity]
      AO --> AQ[For each candidate: play, recurse, then undo]
      AP --> AR[For each candidate: play, recurse, then undo]
      AQ --> AS[best = max(best, score); alpha = max(alpha, best)]
      AR --> AT[best = min(best, score); beta = min(beta, best)]
      AS --> AU{beta less than or equal to alpha?}
      AT --> AV{beta less than or equal to alpha?}
      AU -- Yes --> AW[Prune remaining siblings; return best]
      AV -- Yes --> AW
      AU -- No --> AX{More candidates?}
      AV -- No --> AY{More candidates?}
      AX -- Yes --> AQ
      AY -- Yes --> AR
      AX -- No --> AZ[Return maximizing best score]
      AY -- No --> BA[Return minimizing best score]
    end

    P -. recursive calls .-> AA
    AQ -. recursive call .-> AA
    AR -. recursive call .-> AA
```

**Figure 1 caption.** The implemented Alpha-Beta search first applies iterative deepening in the GUI, then evaluates ordered root candidates through recursive `alpha_beta` calls. Each recursive node checks the deadline, terminal state, draw state, and depth limit before expanding children. Maximizing nodes update alpha, minimizing nodes update beta, and a branch is pruned when `beta <= alpha`. Each temporary move is reversed using `finally: game.undo()`.

**Implementation notes.** The GUI calls `iterative_deepening()` and retains the best move from the last completed depth if the time limit is reached. Inside `find_best_move_alpha_beta()`, each root candidate is searched with fresh `alpha = -infinity` and `beta = +infinity` bounds; the root loop does not carry alpha between root siblings. The recursive node counter is incremented inside `alpha_beta()`, not at the root candidate loop.

**Main source files:** `interface/game_screen.py`, `ai/alpha_beta.py`, `ai/move_generator.py`, `ai/config.py`.

## Figure 2. Game Flowchart

```mermaid
flowchart TD
    A([Start]) --> B[Initialize Pygame window]
    B --> C[Choose board size: presets or custom size 6 to 30]
    C --> D[Choose search algorithm: Minimax or Alpha-Beta]
    D --> E[Choose heuristic: H1 or H2]
    E --> F[Load get_search_params for selected board size]
    F --> G[Create GameState; Black starts with stones_left = 1]
    G --> H{Main game loop}
    H --> I{Window quit requested?}
    I -- Yes --> X[Stop worker if needed; close Pygame]
    I -- No --> J{Winner or full board?}
    J -- Yes --> K[Display winner or draw]
    K --> L{Restart clicked?}
    L -- Yes --> M[Create a fresh GameState on same board size]
    M --> H
    L -- No --> H
    J -- No --> N{Current player is Black / human?}
    N -- Yes --> O[Wait for mouse click]
    O --> P{Clicked cell is inside board and empty?}
    P -- No --> H
    P -- Yes --> Q[game_state.play(row, col)]
    Q --> R[Check six-in-a-row immediately]
    R --> S{Winner or draw now?}
    S -- Yes --> H
    S -- No --> T{Turn changed to White / AI?}
    T -- No --> H
    T -- Yes --> U[Copy GameState snapshot; start AI worker thread]
    N -- No --> U
    U --> V{Selected algorithm?}
    V -- Minimax --> W[find_best_move at configured depth]
    V -- Alpha-Beta --> Y[iterative_deepening from depth 1 to configured maximum]
    W --> Z[Worker publishes selected move or error]
    Y --> Z
    Z --> AA[Wait for result and minimum 150 ms visual delay]
    AA --> AB{AI move available?}
    AB -- No --> AC[Stop thinking state; return to game loop]
    AC --> H
    AB -- Yes --> AD[Apply AI move to live GameState]
    AD --> AE[Check win / full board]
    AE --> AF{Game ended?}
    AF -- Yes --> H
    AF -- No --> AG{Current player is still White?}
    AG -- Yes --> U
    AG -- No --> H

    subgraph TURN_RULES[Turn handling in GameState.play]
      TR1[After every legal stone: check_win] --> TR2{Winner found?}
      TR2 -- Yes --> TR3[Set winner; stop turn update]
      TR2 -- No --> TR4[Decrement stones_left]
      TR4 --> TR5{stones_left equals zero?}
      TR5 -- No --> TR6[Same player places next stone]
      TR5 -- Yes --> TR7[Switch player and set stones_left = 2]
    end
    Q -. follows .-> TR1
    AD -. follows .-> TR1
```

**Figure 2 caption.** The GUI flow starts with board-size, algorithm, and heuristic selection. The human plays as Black, while the AI plays as White. After each legal stone, `GameState.play()` checks for six in a row; when a turn's stone allowance is exhausted, the active player changes. The AI searches a copied game-state snapshot in a worker thread, and its selected move is applied to the live game state. A player continues placing stones while `current_player` remains unchanged.

**Turn-rule detail.** `GameState` initializes Black with one stone for the opening move. After that opening move, turns are configured for two stones. The same player remains active after the first stone of a two-stone turn and changes only after the second stone, unless a win occurs first. The GUI offers preset board sizes and custom sizes; validation restricts the board to 6–30 cells per side.

**Main source files:** `interface/game_screen.py`, `game/game_state.py`, `game/rules.py`, `game/constants.py`, `ai/config.py`.

## Figure 3. Heuristic H1 and H2 Explanation

```mermaid
flowchart TD
    A([Input: board and player]) --> B[Check terminal position across all 6-cell windows]
    B --> C{A player already has six in a row?}
    C -- Yes --> D[If both players have a six-line return 0;<br/>otherwise +1,000,000,000 for AI win<br/>or -1,000,000,000 for opponent win]
    C -- No --> E[Scan every 6-cell window in four directions:<br/>horizontal, vertical, diagonal down-right, diagonal up-right]
    E --> F1[Heuristic H1: stone-count evaluation]
    E --> F2[Heuristic H2: open-end, threat and center evaluation]

    subgraph H1[H1 - Count stones in each uncontested window]
      F1 --> H1A{Window contains both players?}
      H1A -- Yes --> H1B[Ignore this window]
      H1A -- No --> H1C[Count AI stones and opponent stones]
      H1C --> H1D[AI-only window: add H1 weight]
      H1C --> H1E[Opponent-only window: subtract H1 weight]
      H1D --> H1F[Sum all window scores]
      H1E --> H1F
      H1B --> H1F
      H1F --> H1G[Clamp final score to -999,000,000 through +999,000,000]
    end

    subgraph H2[H2 - Open ends, threat priority and center control]
      F2 --> H2A{Window is mixed or empty?}
      H2A -- Yes --> H2B[Ignore this window]
      H2A -- No --> H2C[Count open ends before and after the 6-cell window]
      H2C --> H2D[Base weights: 1:2; 2:20; 3:250; 4:6,000; 5:90,000]
      H2D --> H2E[If open ends exist, multiply base score by 1 + 1.5 × open_ends]
      H2E --> H2F[Add +45,000 for four stones or +250,000 for five stones]
      H2F --> H2G[Opponent window score is multiplied by 3 and subtracted]
      H2G --> H2H[Count own and opponent threats with at least four stones]
      H2H --> H2I[For every extra threat: +80,000 for AI;<br/>-240,000 for opponent]
      H2I --> H2J[Add center balance: 3 × (board size - Manhattan distance),<br/>positive for AI stones and negative for opponent stones]
      H2J --> H2K[Clamp final score to -999,000,000 through +999,000,000]
      H2B --> H2K
    end

    H1G --> Z([Return heuristic score])
    H2K --> Z
```

**Figure 3 caption.** Both heuristics first detect terminal wins and losses (returning 0 if both players already have a six-line), then evaluate six-cell windows in the four winning directions. H1 scores uncontested windows mainly by the number of stones they contain. H2 extends this evaluation with open-end multipliers, stronger threat bonuses, heavier opponent-threat penalties, double-threat bonuses, and a Manhattan-distance-based center-control term.

**H1 weights (own stones add; opponent stones subtract):**

| Stones in an uncontested window | H1 weight |
|---:|---:|
| 1 | 1 |
| 2 | 10 |
| 3 | 100 |
| 4 | 10,000 |
| 5 | 100,000 |

**H2 weights (before bonuses):**

| Stones in an uncontested window | H2 base weight |
|---:|---:|
| 1 | 2 |
| 2 | 20 |
| 3 | 250 |
| 4 | 6,000 |
| 5 | 90,000 |

For H2, if one or two open ends exist, the base score is multiplied by `1 + 1.5 × open_ends`. Four-stone and five-stone patterns receive additional bonuses of 45,000 and 250,000 respectively. Opponent pattern scores are multiplied by 3 before subtraction. Each additional four-or-more-stone threat adds 80,000 for the AI and subtracts 240,000 for the opponent. Center control adds three times the non-negative difference between board size and Manhattan distance, positive for the AI and negative for the opponent. Both heuristic functions clamp non-terminal scores to ±999,000,000, while terminal win/loss values are ±1,000,000,000.

**Important implementation distinction.** H1/H2 are leaf-evaluation functions. `ordered_moves()` uses its own local `evaluate_window()` score for move ordering, not the selected H1 or H2 function. Therefore, on the same position and with deterministic ordering, selecting H1 versus H2 does not necessarily change the number of visited nodes. This is exactly what happened in the benchmark shown in Figure 4.

**Main source file:** `ai/heuristics.py`; move ordering is in `ai/move_generator.py`.

## Figure 4. Nodes Visited Chart

![Figure 4. Nodes Visited by Search Configuration](fig_04_nodes_visited_chart.png)

**Figure 4 caption.** Measured node visits for Minimax and Alpha-Beta using H1 and H2 on the same 11×11 Connect-6 position. The experiment used search depth 4 plies, candidate radius 1, and a maximum of 6 candidates; the root move generator returned exactly 6 candidates. Minimax visited 1,554 recursive nodes, while Alpha-Beta visited 403, a reduction of approximately 74.1% (1,151 fewer nodes). All four runs returned move `(3, 5)` and passed the state-preservation check.

### Experimental configuration and results

| Setting | Actual value |
|---|---:|
| Board size | 11 × 11 |
| Search depth | 4 plies / individual placements |
| Candidate radius | 1 |
| Maximum candidates | 6 |
| Root candidates returned | 6 |
| Alpha-Beta benchmark time limit | 10 seconds |
| Position | Same fixed position created by `create_test_position()` |

**Benchmark-versus-GUI parameter note.** The chart uses the explicit constants in `experiments/benchmark.py`: depth 4, radius 1, maximum candidates 6, and a 10-second Alpha-Beta limit. This is a controlled benchmark configuration, not the GUI defaults. For an 11×11 board, `get_search_params(11)` supplies depth 4, radius 2, maximum candidates 16, and a 2-second time limit; the GUI also wraps Alpha-Beta in iterative deepening. Thus Figure 4 reports the actual benchmark script run, while Figures 1 and 2 describe the GUI search/game path.

| Algorithm | Heuristic | Visited nodes | Execution time (s) | Best move | State unchanged |
|---|---|---:|---:|---|---|
| Minimax | H1 | 1,554 | 0.550468 | (3, 5) | PASS |
| Minimax | H2 | 1,554 | 0.605389 | (3, 5) | PASS |
| Alpha-Beta | H1 | 403 | 0.156595 | (3, 5) | PASS |
| Alpha-Beta | H2 | 403 | 0.162373 | (3, 5) | PASS |

The execution times above are the measurements from this single benchmark run and may vary by machine. The node counts are the measured outputs for the fixed position and settings. The node counter is incremented for recursive search calls (`minimax()` or `alpha_beta()`); the outer root loop that enumerates candidate moves is not itself counted as a node.

**Candidate-limit caveat.** `max_candidates=6` is the configured limit for ordinary candidates. `ordered_moves()` deliberately preserves every immediate winning or blocking move, even if the number of tactical moves exceeds the configured limit. In this benchmark position, the root actually returned 6 candidates.

**Reproduction command:** from the `connect6_AI` directory, run:

```bash
python -m experiments.benchmark
```

**Main source file:** `experiments/benchmark.py`.

## Source-to-figure map

- Figure 1: `ai/alpha_beta.py`, `ai/move_generator.py`, `ai/config.py`, `interface/game_screen.py`.
- Figure 2: `interface/game_screen.py`, `game/game_state.py`, `game/rules.py`, `game/constants.py`.
- Figure 3: `ai/heuristics.py`, `ai/move_generator.py`.
- Figure 4: actual execution of `experiments/benchmark.py`; raw measurements are in `experiment_results.csv`.
