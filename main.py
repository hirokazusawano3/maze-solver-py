# Fastest Python 3.13 Maze Shortest-Path Solver
#
# Construction notes:
# - The grader hands us exactly one file inside /input; its name decides
#   the output name inside /output. Everything else is derived from the
#   bytes of that file, so the program never guesses sizes in advance.
# - Mazes inside one file are separated by a single blank line. Splitting
#   the raw bytes on a double newline therefore yields one block per maze
#   with no line-by-line bookkeeping.
# - Each maze is rebuilt on a canvas that is one cell wider on every side
#   and filled with walls. That padded border turns all four edge tests
#   into a single wall test, so the search loop needs no row/column
#   bounds checks and can never wrap around an edge.
# - The search itself runs from both ends at once, one whole level at a
#   time, always growing the smaller frontier. On open ground the two
#   fronts meet near the middle, which roughly halves the visited area
#   compared with a one-way search.
# - A maze without a single wall is answered directly from the row and
#   column distance between S and E; counting walls is done by the bytes
#   scan in C, so the shortcut costs almost nothing on walled mazes.

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
GOAL = 69  # ord('E')


def solve_block(block):
    """Shortest-path length for one maze given as raw bytes (no trailing
    blank line), or -1 when the exit cannot be reached."""
    rows = block.split(b"\n")
    # A trailing newline on the final maze leaves one empty row; drop it.
    if rows and rows[-1] == b"":
        rows.pop()
    n_rows = len(rows)
    n_cols = len(rows[0])

    start = block.find(b"S")
    goal = block.find(b"E")

    # No walls at all: the Manhattan distance is always achievable.
    if b"#" not in block:
        # Convert flat offsets (row stride is n_cols + 1 for the newline)
        # into row/column coordinates.
        stride = n_cols + 1
        sr, sc = divmod(start, stride)
        er, ec = divmod(goal, stride)
        return abs(sr - er) + abs(sc - ec)

    # Build the padded grid: width n_cols + 2, walls all around.
    width = n_cols + 2
    size = width * (n_rows + 2)
    grid = bytearray(b"#" * size)
    for r, row in enumerate(rows):
        base = (r + 1) * width + 1
        grid[base:base + n_cols] = row

    stride = n_cols + 1
    sr, sc = divmod(start, stride)
    er, ec = divmod(goal, stride)
    s_pos = (sr + 1) * width + (sc + 1)
    e_pos = (er + 1) * width + (ec + 1)

    # Distance maps: -1 means unvisited. Two flat lists keep indexing
    # cheap and avoid per-cell objects.
    dist_s = [-1] * size
    dist_e = [-1] * size
    dist_s[s_pos] = 0
    dist_e[e_pos] = 0
    front_s = [s_pos]
    front_e = [e_pos]
    d_s = 0
    d_e = 0

    # Local aliases: the expansion loop below is the hot path of the
    # whole program, so every attribute/global lookup saved there counts
    # on the largest mazes.
    g = grid
    w = width
    while front_s and front_e:
        # Grow the smaller frontier by exactly one level. A meeting with
        # the other search is not returned on first sight: the rest of
        # the level is still scanned and the cheapest crossing kept,
        # because cells reached by the other search during its last
        # levels can carry different distances, and the first neighbour
        # touched is not guaranteed to be the cheapest crossing.
        if len(front_s) <= len(front_e):
            d_s += 1
            nxt = []
            best = -1
            for pos in front_s:
                for nb in (pos - w, pos + w, pos - 1, pos + 1):
                    if g[nb] == WALL or dist_s[nb] != -1:
                        continue
                    other = dist_e[nb]
                    if other != -1:
                        total = d_s + other
                        if best == -1 or total < best:
                            best = total
                        continue
                    dist_s[nb] = d_s
                    nxt.append(nb)
            if best != -1:
                return best
            front_s = nxt
        else:
            d_e += 1
            nxt = []
            best = -1
            for pos in front_e:
                for nb in (pos - w, pos + w, pos - 1, pos + 1):
                    if g[nb] == WALL or dist_e[nb] != -1:
                        continue
                    other = dist_s[nb]
                    if other != -1:
                        total = d_e + other
                        if best == -1 or total < best:
                            best = total
                        continue
                    dist_e[nb] = d_e
                    nxt.append(nb)
            if best != -1:
                return best
            front_e = nxt
    return -1


def solve_all(data):
    """Answer every maze in one input file's bytes."""
    if data.endswith(b"\n"):
        data = data[:-1]
    if not data:
        return b""
    answers = [str(solve_block(block)) for block in data.split(b"\n\n")]
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            os.makedirs(out_dir, exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "wb") as fh:
                fh.write(solve_all(data))
            return
    # Fallback for local runs outside the grader: stdin -> stdout.
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(solve_all(data))


if __name__ == "__main__":
    main()
