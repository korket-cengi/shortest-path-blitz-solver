# Shortest Path Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/korket-cengi/shortest-path-blitz-solver/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/korket-cengi/shortest-path-blitz-solver/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast Python 3.13 solver for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) on make.fun: given a directed graph with non-negative integer edge weights and many shortest-path queries, answer every query exactly — and as fast as possible.

## How it runs

The grader runs `python3 -P -s main.py` with the case in `/input/<id>.in` (the only file in `/input`) and expects the answers in `/output/<id>.out`. `main.py` reads that file and writes that output. With no `/input` directory present it falls back to stdin/stdout, and a file path can also be given on the command line (`main.py in_file [out_file]`) for local runs. Standard library only, no network, deterministic.

## Method

- **One Dijkstra per distinct query source**, never one per query. Queries are grouped by source; repeated pairs are answered from the same search.
- **Early stop**: a search ends as soon as every target of its source is settled.
- **Packed edges**: each edge is one int, `(weight << 15) | node`, so the inner loop touches a single list item per edge. Self-loops are dropped at build time (they can never shorten a path).
- **Packed heap entries**: heap items are single ints `(distance << 15) | node` instead of tuples.
- **Stamp arrays** for distances, so a new source costs O(reached) instead of O(N).
- **Dial's bucket queue** when the largest weight is small (max weight ≤ 64 and `max_w * N ≤ 200,000`): queued distances span at most `max_w + 1` values, so that many circular buckets replace the heap. On a synthetic weights-0/1/2 graph (12,345 nodes, 35,249 edges, 3 sources) Dial measured 2.11× faster than the heap.
- Exact integers throughout — answers can pass 2^53, so no floats anywhere. `s == t` answers `0` without a search; unreachable targets answer `-1`.

## Correctness and speed (measured locally, Python 3.12)

- All 4 public examples reproduce the reference outputs byte-for-byte, including the practice test (13,003 nodes, 27,207 edges, 10,000 queries from 3 sources).
- 300 random small graphs (weights 0, 1, 2, 3, 10, 64, 65, 1000, 10^12; self-loops, parallel edges, zero-weight cycles, unreachable targets) match a straightforward per-query Dijkstra oracle, plus 15 hand-made edge cases and 50 direct Dial-vs-heap agreement trials.
- Practice test: **~80 ms CPU** in-process (parse ~15 ms, adjacency build ~9 ms, search ~50 ms, output ~2 ms), vs ~92 s for the naive per-query oracle — about a **1000× speedup**. Other synthetic hidden-test shapes: sparse random 15k/30k/2 sources ~79 ms (naive ~156 s), long chain 20k/3 sources ~101 ms (naive ~100 s).
