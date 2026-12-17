# Ideas backlog

## STRUCTURAL
- [ ] Real depth-2 expectimax, made fast with a precomputed table of all 65,536 possible rows (slide result + score for each).
- [ ] Skip unlikely spawns in deep search (only the 2-tile, or only cells next to big tiles) to save time.
- [ ] Cache board evaluations (transposition table).
- [ ] Search deeper when the board is nearly full, shallower when it's open.
- [x] Monotonicity feature: FAILED iter 11 (diff=-150) — snake weights already encode ordering.
- [ ] Penalty when the max tile leaves the corner.

- [ ] Depth-2 search only when empties <= 6 (late game), depth-1 otherwise.

## TUNING
- [ ] Retune the empty-cell, merge and smoothness weights after each structural change.

## Rules
- At most 2 TUNING iterations in a row, then a STRUCTURAL one.
- Never retry a FAILED idea unless what's different is written down.
- Mark each idea DONE or FAILED with the reason after its iteration.
