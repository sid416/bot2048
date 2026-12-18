# Ideas backlog

## STRUCTURAL
- [x] Real depth-2 expectimax + row tables: DONE iters 12+16.
- [x] Skip unlikely spawns in deep search: DONE iter 12 (2-tile only).
- [x] Cache board evaluations: DONE iter 12 (lru_cache on spawn-average).
- [x] Search deeper when nearly full: DONE iter 12.
- [x] Depth-2 at all empties: FAILED iter 13 (diff=-499).
- [x] Depth-3 late-game only (empties<=3), spawn-pruned: DONE iter 18 (diff=+4896 se=1125).
- [ ] Depth-3 at empties<=4, or depth-4 at empties<=2.
- [ ] Weighted 4-tile spawns at depth-3 ply (needs more speed first).
- [x] Speed: row-table move generation: DONE iter 16 (1.66x, identical scores).
- [ ] Speed: incremental evaluation under spawns (delta update instead of full evaluate).
- [x] Include 4-tile spawns in depth-2: FAILED iter 14 (200 games, under bar), DONE iter 17 (400 games, diff=+3596 se=1009).
- [x] Monotonicity feature: FAILED iter 11 (diff=-150) — snake weights already encode ordering.
- [ ] Penalty when the max tile leaves the corner.

- [x] Depth-2 search only when empties <= 6: DONE iter 12 (diff=+16861).

## TUNING
- [x] Retune weights after structural change: merge bonus FAILED iter 15 (diff=+725, under bar). Empty/smoothness retune still open.

## Rules
- At most 2 TUNING iterations in a row, then a STRUCTURAL one.
- Never retry a FAILED idea unless what's different is written down.
- Mark each idea DONE or FAILED with the reason after its iteration.

## Process fixes (Dec 17)
- Commit immediately after each judge verdict, with the real local timestamp in the commit message body. Note: remote GitHub timestamps are push-batch times because history is recreated through the connector; local git log is the live record.
- Save every rejected attempt before resetting: `git diff > attempts/iterN.patch`, and commit the patch with the reflect commit. Rejected-but-promising code must be recoverable.
- Pure speedups are exempt from the judge (identical behavior means diff=0 by design): keep only if decisions/scores are identical on the screen set and timing improves measurably. Log both timings.
- Judge set expanded to 400 fresh holdout games for iterations 17+ to lower noise; seeds stay outside the repo and are never read by the loop.
