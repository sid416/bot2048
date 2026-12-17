"""Paired keep/reject test. Read-only during the loop.
Usage: python3 eval/compare.py SEEDS_FILE
Compares bot/policy.py (candidate) against the last commit (best) on the same seeds."""
import importlib.util, statistics, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from game.engine import play_game

def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.choose_move

def run(choose, seeds):
    scores, moves, t0 = [], 0, time.perf_counter()
    def timed(board, legal):
        nonlocal moves; moves += 1
        return choose(board, legal)
    for s in seeds:
        scores.append(play_game(s, timed)[0])
    return scores, (time.perf_counter() - t0) / max(moves, 1) * 1000

seeds = [int(x) for x in Path(sys.argv[1]).read_text().split()]
best_src = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:bot/policy.py"],
                          capture_output=True, text=True, check=True).stdout
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
    f.write(best_src)
best, _ = run(load(Path(f.name)), seeds)
cand, ms = run(load(ROOT / "bot" / "policy.py"), seeds)
diffs = [c - b for c, b in zip(cand, best)]
mean, se = statistics.mean(diffs), statistics.stdev(diffs) / len(diffs) ** 0.5
keep = mean > 2 * se and ms <= 50
print(f"best={statistics.mean(best):.0f} cand={statistics.mean(cand):.0f} "
      f"diff={mean:+.0f} se={se:.0f} ms_per_move={ms:.1f} -> {'KEEP' if keep else 'REJECT'}")
sys.exit(0 if keep else 1)
