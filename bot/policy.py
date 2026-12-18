"""The bot. This is the only file the loop is allowed to change.

Iteration 16: row-table speedup. Same search, same evaluation, same
arithmetic as iteration 12; boards are tuples of 4 row-ints (one nibble
per cell, exponent of 2) and row slides / row evaluations are memoized
in precomputed-on-demand tables instead of recomputed per move.
"""
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

WEIGHTS = [
    [3, 2, 1, 0],
    [4, 5, 6, 7],
    [11, 10, 9, 8],
    [12, 13, 14, 15],
]
_FACTOR = [[2 ** WEIGHTS[r][c] for c in range(4)] for r in range(4)]
_LOG2 = {2**i: i for i in range(1, 18)}


def _cells(row):
    return (row >> 12) & 15, (row >> 8) & 15, (row >> 4) & 15, row & 15


def _pack(a, b, c, d):
    return (a << 12) | (b << 8) | (c << 4) | d


@lru_cache(maxsize=None)
def _slide_row(row):
    """Row table: slide left. Returns (new_row, gained)."""
    tiles = [e for e in _cells(row) if e]
    out, score, i = [], 0, 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            out.append(tiles[i] + 1)
            score += 2 ** (tiles[i] + 1)
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    out += [0] * (4 - len(out))
    return _pack(*out), score


@lru_cache(maxsize=None)
def _reverse_row(row):
    a, b, c, d = _cells(row)
    return _pack(d, c, b, a)


def _transpose(b):
    cols = [0, 0, 0, 0]
    for r in range(4):
        a, c1, c2, d = _cells(b[r])
        cols[0] |= a << (12 - 4 * r)
        cols[1] |= c1 << (12 - 4 * r)
        cols[2] |= c2 << (12 - 4 * r)
        cols[3] |= d << (12 - 4 * r)
    return tuple(cols)


def _move(b, direction):
    if direction == "left":
        rows = [_slide_row(r) for r in b]
        return tuple(r for r, _ in rows), sum(g for _, g in rows)
    if direction == "right":
        rows = [_slide_row(_reverse_row(r)) for r in b]
        return tuple(_reverse_row(r) for r, _ in rows), sum(g for _, g in rows)
    t = _transpose(b)
    if direction == "up":
        rows = [_slide_row(r) for r in t]
        return _transpose(tuple(r for r, _ in rows)), sum(g for _, g in rows)
    rows = [_slide_row(_reverse_row(r)) for r in t]  # down
    return _transpose(tuple(_reverse_row(r) for r, _ in rows)), sum(g for _, g in rows)


_MOVES = ("up", "down", "left", "right")


def _legal(b):
    return [m for m in _MOVES if _move(b, m)[0] != b]


@lru_cache(maxsize=None)
def _row_eval(r, row):
    """Position score + horizontal merge/smoothness + empty count for a row."""
    es = _cells(row)
    score, empties = 0, 0
    for c in range(4):
        e = es[c]
        if e == 0:
            empties += 1
        else:
            score += (e ** 2) * _FACTOR[r][c]
    for c in range(3):
        e, w = es[c], es[c + 1]
        if e and w:
            if w == e:
                score += (2 ** e) * 80
            score -= abs(e - w) * 200
    return score, empties


def evaluate(b):
    score, empties = 0, 0
    for r in range(4):
        s, e = _row_eval(r, b[r])
        score += s
        empties += e
    rows = [_cells(row) for row in b]
    for r in range(3):
        for c in range(4):
            e, w = rows[r][c], rows[r + 1][c]
            if e and w:
                if w == e:
                    score += (2 ** e) * 80
                score -= abs(e - w) * 200
    return score + empties * 9000


def _empty_cells(b):
    return [(r, c) for r in range(4) for c, e in enumerate(_cells(b[r])) if e == 0]


def _with_tile(b, r, c, exp):
    rows = list(b)
    rows[r] |= exp << (12 - 4 * c)
    return tuple(rows)


def _spawn_average(b):
    cells = _empty_cells(b)
    if not cells:
        return evaluate(b)
    total = 0.0
    for r, c in cells:
        for exp, prob in ((1, 0.9), (2, 0.1)):
            total += prob * evaluate(_with_tile(b, r, c, exp))
    return total / len(cells)


@lru_cache(maxsize=200000)
def _spawn_average_cached(b):
    return _spawn_average(b)


@lru_cache(maxsize=200000)
def _depth2(b):
    """Best next-move value, averaging over 2-tile spawns only (pruned)."""
    cells = _empty_cells(b)
    if not cells:
        return evaluate(b)
    total = 0.0
    for r, c in cells:
        for exp, prob in ((1, 0.9), (2, 0.1)):
            nb0 = _with_tile(b, r, c, exp)
            results = [(nb, g) for nb, g in (_move(nb0, m) for m in _MOVES) if nb != nb0]
            if results:
                total += prob * max(_spawn_average_cached(nb) + gained for nb, gained in results)
            else:
                total += prob * (evaluate(nb0) - 10**7)
    return total / len(cells)


def _depth3(b):
    """One more ply, only when nearly full: weighted spawns, best reply via depth-2."""
    cells = _empty_cells(b)
    if not cells:
        return evaluate(b)
    total = 0.0
    for r, c in cells:
        for exp, prob in ((1, 1.0),):
            nb0 = _with_tile(b, r, c, exp)
            results = [(nb, g) for nb, g in (_move(nb0, m) for m in _MOVES) if nb != nb0]
            if results:
                total += prob * max(
                    (_depth2(nb) if sum(_cells(row).count(0) for row in nb) <= 6
                     else _spawn_average_cached(nb)) + gained
                    for nb, gained in results
                )
            else:
                total += prob * (evaluate(nb0) - 10**7)
    return total / len(cells)


def choose_move(board, legal):
    b = tuple(
        _pack(*[_LOG2[v] if v else 0 for v in row]) for row in board
    )
    best, best_key = legal[0], None
    for direction in legal:
        new_board, gained = _move(b, direction)
        empties = sum(_cells(row).count(0) for row in new_board)
        value = _depth3(new_board) if empties <= 3 else _depth2(new_board) if empties <= 6 else _spawn_average_cached(new_board)
        key = value + gained
        if best_key is None or key > best_key:
            best, best_key = direction, key
    return best
