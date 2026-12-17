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


def evaluate(board):
    score = 0.0
    empties = 0
    for r in range(4):
        for c in range(4):
            v = board[r][c]
            if v == 0:
                empties += 1
            else:
                score += (math.log2(v) ** 2) * (2 ** WEIGHTS[r][c])
    # Merge potential: equal neighbours are future merges waiting to happen.
    # Smoothness: big jumps between neighbours block merges.
    for r in range(4):
        for c in range(4):
            v = board[r][c]
            if not v:
                continue
            for dr, dc in ((0, 1), (1, 0)):
                nr, nc = r + dr, c + dc
                if nr < 4 and nc < 4 and board[nr][nc]:
                    if board[nr][nc] == v:
                        score += v * 80
                    score -= abs(math.log2(v) - math.log2(board[nr][nc])) * 200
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


def choose_move(board, legal):
    best, best_key = legal[0], None
    for direction in legal:
        new_board, gained, _ = move(board, direction)
        key = _spawn_average(new_board) + gained
        if best_key is None or key > best_key:
            best, best_key = direction, key
    return best
