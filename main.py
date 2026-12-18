# Draft notes
# Input: one file in MAKEFUN_INPUT_DIR (fallback /input) holding several
# mazes separated by one empty line; output the same base name as .out
# in MAKEFUN_OUTPUT_DIR (fallback /output), one answer line per maze.
# Moves are 4-directional through non-wall cells, never off the edge
# or wrapping; answer is fewest moves S->E, or -1 if unreachable.
# Scoring is fastest CPU among entries passing every hidden test.
# Keep each maze flat with stride C+1 (up/down +-stride, left/right
# +-1). Translate in C: '.'/'E'->0 open, newline/'#'->35 wall, 'S'->2;
# pad a wall row top and bottom so no bounds checks are needed.
# A wall-free maze is answered by Manhattan distance after a C-speed
# count of '#', skipping the search for open grids.
# Probe outward from E for up to 5000 claimed cells first: a small
# enclosed region around E then proves -1 (or a short path) cheaply;
# S needs no probe, its small region exhausts fast in the main search.
# Then mark E's frozen frontier 2, convert the grid to a list of ints
# (indexing beat bytearray by ~20% locally), and BFS level by level
# from S reusing two frontier lists. First contact with a marked cell
# gives dist-from-S + its known dist-from-E, since an expanded E-side
# cell would already have claimed any neighbour S can stand on.
import os

TABLE = bytes.maketrans(b".\nSE", b"\x00#\x02\x00")


def solve(chunk):
    nl = chunk.find(b"\n")
    width = len(chunk) if nl < 0 else nl
    stride = width + 1
    s = chunk.find(b"S")
    e = chunk.find(b"E")
    if chunk.count(b"#") == 0:
        return abs(s // stride - e // stride) + abs(s % stride - e % stride)
    pad = b"#" * stride
    grid = bytearray(pad)
    grid += chunk.translate(TABLE)
    grid.append(35)
    grid += pad
    start = s + stride
    grid[e + stride] = 35
    front = [e + stride]
    nxt = []
    db = 0
    claimed = 0
    while front and claimed < 5000:
        append = nxt.append
        db += 1
        for p in front:
            n = p - 1
            v = grid[n]
            if v != 35:
                if v:
                    return db
                grid[n] = 35
                append(n)
            n = p + 1
            v = grid[n]
            if v != 35:
                if v:
                    return db
                grid[n] = 35
                append(n)
            n = p - stride
            v = grid[n]
            if v != 35:
                if v:
                    return db
                grid[n] = 35
                append(n)
            n = p + stride
            v = grid[n]
            if v != 35:
                if v:
                    return db
                grid[n] = 35
                append(n)
        claimed += len(nxt)
        front, nxt = nxt, front
        nxt.clear()
    if not front:
        return -1
    for p in front:
        grid[p] = 2
    g = list(grid)
    g[start] = 35
    front = [start]
    nxt = []
    d = 0
    while front:
        append = nxt.append
        d += 1
        for p in front:
            n = p - 1
            v = g[n]
            if v != 35:
                if v:
                    return d + db
                g[n] = 35
                append(n)
            n = p + 1
            v = g[n]
            if v != 35:
                if v:
                    return d + db
                g[n] = 35
                append(n)
            n = p - stride
            v = g[n]
            if v != 35:
                if v:
                    return d + db
                g[n] = 35
                append(n)
            n = p + stride
            v = g[n]
            if v != 35:
                if v:
                    return d + db
                g[n] = 35
                append(n)
        front, nxt = nxt, front
        nxt.clear()
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


main()
