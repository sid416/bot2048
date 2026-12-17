# Log

- Iteration 0: baseline greedy bot committed.
- Iteration 1: snake-corner heuristic. Score 3028.9 vs 2745.4 baseline. KEPT.
- Iteration 2: 2-ply expectimax over spawns. Eval did not finish in 120s (baseline: under 1s). REJECTED on time budget, policy reset to iteration 1.
- Iteration 3: merge-potential + smoothness terms added to heuristic. Score 5916.0 vs 3028.9, best tile 2048. KEPT.
- Iteration 4: empty-cell weight 5000 to 9000. Score 6061.4 vs 5916.0, best tile 2048. KEPT.
- Iteration 5: merge-potential bonus v*40 to v*80. Score 8331.4 vs 6061.4, best tile 2048. KEPT.
- Iteration 6: smoothness penalty 200 to 400. Score 6987.8 vs 8331.4, best tile 1024. REJECTED, reset.
- Iteration 7: corner bonus for max tile bottom-left. Score 8230.6 vs 8331.4, best tile 2048. REJECTED, reset.
- Iteration 8: merge-potential bonus v*80 to v*120. Score 8220.1 vs 8331.4, best tile 2048. REJECTED, reset.
- Iteration 9: expectimax-lite spawn-averaged evaluation. Score 9416.5 vs 8331.4, best tile 2048. KEPT.
- Iteration 10: empty-cell weight 9000 to 12000. Score 8515.8 vs 9416.5, best tile 1024. REJECTED, reset.
- Iteration 11 (STRUCTURAL, monotonicity feature): Weakness: bot loses ordered structure late-game. Hypothesis: I expect a monotonicity penalty (rows/cols only increase or only decrease) to improve the score because ordered boards keep merge paths open. Screen: 8064.7. Judge: best=9063 cand=8913 diff=-150 se=487 ms_per_move=1.4 -> REJECT. Lesson: snake weights already encode ordering; extra monotonicity term double-counts it and fights merges.
- Iteration 12 (STRUCTURAL, depth-2 expectimax late-game): Weakness: 1-step search dies when board fills. Hypothesis: I expect depth-2 search when empties<=6 (2-tile spawns only, cached spawn-average) to improve the score because late-game move choice decides survival and big merges. Screen: 25729.0, best tile 4096. Judge: best=9063 cand=25924 diff=+16861 se=1088 ms_per_move=2.5 -> KEEP. Lesson: depth is the big lever, as predicted; caching made it affordable (first uncached version was too slow to screen).
- Iteration 13 (STRUCTURAL, depth-2 at all empties): Weakness: shallow search early may misplace big tiles. Hypothesis: I expect depth-2 everywhere to improve the score because early structure decides late survival. Screen: 24327.9. Judge: best=25924 cand=25425 diff=-499 se=1505 ms_per_move=4.0 -> REJECT. Lesson: depth-2 early adds cost without gain; late-game depth is where it pays. Note: first judge run was interrupted by a service restart before completing; re-ran once to get the verdict.
- Iteration 14 (STRUCTURAL, include 4-tile spawns in depth-2): Weakness: depth-2 assumes only 2-tiles spawn, mispricing 10% of spawns. Hypothesis: I expect weighted 2/4 spawns in depth-2 to improve the score because the search model then matches the real spawn distribution. Screen: 26974.6. Judge: best=25924 cand=28313 diff=+2388 se=1594 ms_per_move=4.6 -> REJECT (diff < 2*se). Lesson: likely real but not proven at this sample size; judge correctly refuses to keep on noise. Revisit only with faster search so more games fit.
- Iteration 15 (TUNING, merge bonus v*80 to v*100): Weakness: weights were tuned pre-depth-2. Hypothesis: I expect a stronger merge bonus to improve the score because depth-2 can now exploit merge setups it creates. Screen: 28312.1. Judge: best=25924 cand=26650 diff=+725 se=1425 ms_per_move=2.5 -> REJECT (diff < 2*se). Lesson: tuning gains are small vs noise at current strength; speed (row tables) is the unlock for proving smaller gains.
