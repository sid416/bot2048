"""The bot. This is the only file the loop is allowed to change."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from game.engine import move

# Snake weights: biggest tile anchored bottom-left, values descending
# along a snake so merges cascade toward the corner.
WEIGHTS = [
    [3, 2, 1, 0],
    [4, 5, 6, 7],
    [11, 10, 9, 8],
    [12, 13, 14, 15],
]


_LOG2 = {2**i: i for i in range(1, 18)}
_FACTOR = [[2 ** WEIGHTS[r][c] for c in range(4)] for r in range(4)]


def evaluate(board):
    score = 0.0
    empties = 0
    for r in range(4):
        row, frow = board[r], _FACTOR[r]
        for c in range(4):
            v = row[c]
            if v == 0:
                empties += 1
            else:
                score += (_LOG2[v] ** 2) * frow[c]
    # Merge potential: equal neighbours are future merges waiting to happen.
    # Smoothness: big jumps between neighbours block merges.
    for r in range(4):
        for c in range(4):
            v = board[r][c]
            if not v:
                continue
            if c < 3 and board[r][c + 1]:
                w = board[r][c + 1]
                if w == v:
                    score += v * 80
                score -= abs(_LOG2[v] - _LOG2[w]) * 200
            if r < 3 and board[r + 1][c]:
                w = board[r + 1][c]
                if w == v:
                    score += v * 80
                score -= abs(_LOG2[v] - _LOG2[w]) * 200
    return score + empties * 9000


def _spawn_average(board):
    cells = [(r, c) for r in range(4) for c in range(4) if board[r][c] == 0]
    if not cells:
        return evaluate(board)
    total = 0.0
    for r, c in cells:
        for tile, prob in ((2, 0.9), (4, 0.1)):
            board[r][c] = tile
            total += prob * evaluate(board)
            board[r][c] = 0
    return total / len(cells)


from functools import lru_cache


@lru_cache(maxsize=200000)
def _spawn_average_cached(flat):
    board = [list(flat[i * 4:(i + 1) * 4]) for i in range(4)]
    return _spawn_average(board)


def _depth2(board):
    """Best next-move value, averaging over 2-tile spawns only (pruned)."""
    from game.engine import legal_moves

    cells = [(r, c) for r in range(4) for c in range(4) if board[r][c] == 0]
    if not cells:
        return evaluate(board)
    total = 0.0
    for r, c in cells:
        board[r][c] = 2
        moves = legal_moves(board)
        if moves:
            total += max(
                _spawn_average_cached(tuple(v for row in nb for v in row)) + gained
                for nb, gained, _ in (move(board, m) for m in moves)
            )
        else:
            total += evaluate(board) - 10**7
        board[r][c] = 0
    return total / len(cells)


def choose_move(board, legal):
    best, best_key = legal[0], None
    for direction in legal:
        new_board, gained, _ = move(board, direction)
        empties = sum(row.count(0) for row in new_board)
        # Search deeper when the board is nearly full, shallower when open.
        value = _depth2(new_board) if empties <= 6 else _spawn_average(new_board)
        key = value + gained
        if best_key is None or key > best_key:
            best, best_key = direction, key
    return best
