"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in (the only file in /input) and writes
the answers to /output/<id>.out. Standard input/output are not used by
the grader, so the file channel is the real one; when no /input directory
exists the program falls back to stdin/stdout, which is also handy for
local runs. A file path may also be given on the command line
(`main.py in_file [out_file]`) for local testing.

Method: Dijkstra once per distinct query source, stopping as soon as
every target of that source is settled. Edges are packed into single
ints ((weight << 15) | node) so the inner loop touches one list item per
edge, distances use stamp arrays so a new source costs O(reached) rather
than O(N), and graphs whose largest weight is small use Dial's bucket
queue instead of a binary heap.
"""

import os
import sys
from heapq import heappush, heappop

_NODE_MASK = (1 << 15) - 1  # nodes are 0 .. N-1 and N <= 25000 < 2**15


def _dijkstra(src, targets, adj, dist, seen, mark, ans):
    """Binary-heap Dijkstra from src; fills ans for src's targets.

    Heap entries are single packed ints (distance << 15) | node, which
    beats (distance, node) tuples: one object per entry and the heap
    order is distance first, node second, exactly as with tuples.
    """
    dist[src] = 0
    seen[src] = mark
    heap = [src]  # distance 0 packs to just the node id
    push = heappush
    pop = heappop
    mask = _NODE_MASK
    remaining = len(targets)
    while heap:
        x = pop(heap)
        d = x >> 15
        u = x & mask
        if seen[u] != mark or dist[u] != d:
            continue
        if u in targets:
            for i in targets[u]:
                ans[i] = d
            remaining -= 1
            if remaining == 0:
                return
        for y in adj[u]:
            v = y & mask
            nd = d + (y >> 15)
            if seen[v] != mark or nd < dist[v]:
                dist[v] = nd
                seen[v] = mark
                push(heap, (nd << 15) | v)


def _dial(src, targets, adj, dist, seen, mark, max_w, ans):
    """Dial's bucket Dijkstra from src; correct for small max_w.

    Queued distances always lie within [cur, cur + max_w], so max_w + 1
    circular buckets suffice. Buckets are drained fully before cur moves
    on, so zero-weight edges settled at the current distance are handled
    inside the same bucket.
    """
    size = max_w + 1
    buckets = [[] for _ in range(size)]
    dist[src] = 0
    seen[src] = mark
    buckets[0].append(src)
    queued = 1
    cur = 0
    mask = _NODE_MASK
    remaining = len(targets)
    while queued:
        b = buckets[cur % size]
        while b:
            u = b.pop()
            queued -= 1
            if seen[u] != mark or dist[u] != cur:
                continue
            if u in targets:
                for i in targets[u]:
                    ans[i] = cur
                remaining -= 1
                if remaining == 0:
                    return
            for x in adj[u]:
                v = x & mask
                nd = cur + (x >> 15)
                if seen[v] != mark or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = mark
                    buckets[nd % size].append(v)
                    queued += 1
        cur += 1
        while queued and not buckets[cur % size]:
            cur += 1


def solve(data):
    """Solve one case given as bytes; return the answers as bytes."""
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    p = 3

    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        if w > max_w:
            max_w = w
        if u != v:  # a self-loop can never shorten a shortest path
            adj[u].append((w << 15) | v)

    ans = [-1] * q
    by_src = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[i] = 0
            continue
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [i]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [i]
            else:
                lst.append(i)

    if by_src:
        # Dial's pointer walks at most N * max_w steps; only use it when
        # that walk is short, otherwise the binary heap wins.
        use_dial = 0 < max_w <= 64 and max_w * n <= 200000
        if max_w == 0:
            use_dial = True
        dist = [0] * n
        seen = [0] * n
        mark = 0
        for src, targets in by_src.items():
            mark += 1
            if use_dial:
                _dial(src, targets, adj, dist, seen, mark, max_w, ans)
            else:
                _dijkstra(src, targets, adj, dist, seen, mark, ans)

    return ("\n".join(map(str, ans)) + "\n").encode()


def main(argv):
    if len(argv) > 1:
        with open(argv[1], "rb") as f:
            data = f.read()
        result = solve(data)
        if len(argv) > 2:
            with open(argv[2], "wb") as f:
                f.write(result)
        else:
            sys.stdout.buffer.write(result)
        return 0

    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
