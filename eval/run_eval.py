"""Eval: fixed seeds, prints one score line. Read-only during the loop."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot.policy import choose_move
from game.engine import play_game

SEEDS = list(range(1, 51))  # 50 fixed games, same every run


def main():
    scores, tiles = [], []
    for seed in SEEDS:
        score, max_tile = play_game(seed, choose_move)
        scores.append(score)
        tiles.append(max_tile)
    avg = sum(scores) / len(scores)
    print(f"score={avg:.1f} games={len(scores)} best_tile={max(tiles)}")
    return avg


if __name__ == "__main__":
    main()
