"""Minimal deterministic 2048 engine. Read-only during the loop."""
import random

SIZE = 4
MOVES = ("up", "down", "left", "right")


def empty_board():
    return [[0] * SIZE for _ in range(SIZE)]


def spawn(board, rng):
    cells = [(r, c) for r in range(SIZE) for c in range(SIZE) if board[r][c] == 0]
    if not cells:
        return board
    r, c = rng.choice(cells)
    board[r][c] = 4 if rng.random() < 0.1 else 2
    return board


def _slide(row):
    tiles = [v for v in row if v]
    out, score, i = [], 0, 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            merged = tiles[i] * 2
            out.append(merged)
            score += merged
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    return out + [0] * (SIZE - len(out)), score


def move(board, direction):
    """Return (new_board, gained_score, changed)."""
    b = [row[:] for row in board]
    if direction == "right":
        b = [row[::-1] for row in b]
    elif direction in ("up", "down"):
        b = [list(col) for col in zip(*b)]
        if direction == "down":
            b = [row[::-1] for row in b]
    total = 0
    out = []
    for row in b:
        new_row, gained = _slide(row)
        out.append(new_row)
        total += gained
    if direction == "right":
        out = [row[::-1] for row in out]
    elif direction in ("up", "down"):
        if direction == "down":
            out = [row[::-1] for row in out]
        out = [list(col) for col in zip(*out)]
    return out, total, out != board


def legal_moves(board):
    return [m for m in MOVES if move(board, m)[2]]


def play_game(seed, choose_move, max_steps=10000):
    rng = random.Random(seed)
    board = spawn(spawn(empty_board(), rng), rng)
    score = 0
    for _ in range(max_steps):
        moves = legal_moves(board)
        if not moves:
            break
        direction = choose_move([row[:] for row in board], moves)
        if direction not in moves:
            direction = moves[0]
        board, gained, _ = move(board, direction)
        score += gained
        board = spawn(board, rng)
    max_tile = max(max(row) for row in board)
    return score, max_tile
