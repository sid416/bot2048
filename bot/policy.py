"""The bot. This is the only file the loop is allowed to change."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from game.engine import move


def choose_move(board, legal):
    """Baseline: greedy — most merge score, tie-break on empty cells."""
    best, best_key = legal[0], None
    for direction in legal:
        new_board, gained, _ = move(board, direction)
        empties = sum(row.count(0) for row in new_board)
        key = (gained, empties)
        if best_key is None or key > best_key:
            best, best_key = direction, key
    return best
