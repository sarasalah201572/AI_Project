CONNECT-6 AI PROJECT FIGURES

Files:
- AI_Project_Figures_Report.md: complete report text, Mermaid diagrams, captions, and benchmark interpretation.
- mermaid/fig_01_alpha_beta_flowchart.mmd: Figure 1 source.
- mermaid/fig_02_game_flowchart.mmd: Figure 2 source.
- mermaid/fig_03_heuristic_h1_h2_explanation.mmd: Figure 3 source.
- fig_04_nodes_visited_chart.png: report-ready chart image.
- fig_04_nodes_visited_chart.svg: scalable chart image.
- experiment_results.csv: raw recorded data for Figure 4.

The .mmd files use Mermaid flowchart syntax and can be pasted into Mermaid Live Editor or opened in compatible Markdown tools.

Benchmark reproduction:
  cd connect6_AI
  python -m experiments.benchmark

The chart's run settings are 11x11 board, depth 4 plies, radius 1, max_candidates 6, with 6 root candidates returned.

Note: Figure 4 intentionally uses the explicit benchmark constants (11x11, depth 4, radius 1, max_candidates 6, Alpha-Beta time limit 10s). The GUI parameter selector for 11x11 instead returns depth 4, radius 2, max_candidates 16, and 2s; its Alpha-Beta path uses iterative deepening.
