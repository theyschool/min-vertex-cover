[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/theyschool/min-vertex-cover/rank.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/theyschool/min-vertex-cover/reward.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover — fast exact solver

Exact minimum vertex cover size for a batch of up to 64 undirected graphs
of up to 40 vertices, in pure Python (standard library only), built for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

`main.py` reads the batch from `$MAKEFUN_INPUT_DIR/<id>.in` (falling back to
`/input`) and writes one integer per graph to the matching file under
`$MAKEFUN_OUTPUT_DIR` (falling back to `/output`).

## Method

The cover size is `N` minus the size of a maximum independent set. Vertices
are held as bitmasks in Python integers, and each connected component is
solved apart, so disjoint unions stay cheap. Two greedy independent sets
seed the incumbent; then a branch-and-bound over the candidate mask uses a
greedy clique cover of the candidates as its bound — an independent set
takes at most one vertex from each clique, so a vertex coloured `c` by the
cover can only lead to a set of size `cur + c`. Branching goes in decreasing
colour order, taking a vertex drops it and its neighbours, and cover
classes that cannot beat the incumbent are never branched on. Sparse
components whose degrees vary are first relabelled by increasing degree,
which sharpens the cover; dense or near-regular components skip the remap.
Duplicate edges collapse naturally in the bitmasks.
