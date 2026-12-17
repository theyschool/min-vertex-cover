"""Exact minimum vertex cover sizes for a batch of graphs (N <= 40).

The minimum cover size is N minus the size of a maximum independent set.
Adjacency is kept as bitmasks in Python integers.  Each connected component
is solved apart (a disjoint union would otherwise defeat the bound below),
and a component's maximum independent set is found by branch and bound:

* a greedy clique cover of the candidate vertices bounds how many of them
  any independent set can still take -- at most one vertex per clique;
* vertices are branched on in decreasing clique-cover colour, taking a
  vertex drops it and its neighbours from the candidates;
* two greedy independent sets seed the incumbent before the search.

Vertices are relabelled by increasing degree when the component is sparse
enough and its degrees vary enough for that order to sharpen the cover;
dense or near-regular components keep their labels and skip the remap.
Duplicate edges collapse naturally in the bitmasks.
"""

import os


def alpha(n, adj):
    """Size of a maximum independent set of the graph given by bitmasks."""
    if n <= 2:
        return n if n < 2 or not adj[0] else 1
    degs = [a.bit_count() for a in adj]
    if sum(degs) <= 14 * n and max(degs) - min(degs) >= 3:
        order = sorted(range(n), key=degs.__getitem__)
        pos = [0] * n
        for i, v in enumerate(order):
            pos[v] = i
        relabelled = [0] * n
        for i, v in enumerate(order):
            m = adj[v]
            nm = 0
            while m:
                lsb = m & -m
                nm |= 1 << pos[lsb.bit_length() - 1]
                m ^= lsb
            relabelled[i] = nm
        adj = relabelled

    # Greedy independent sets, scanning the labels both ways, seed `best`.
    best = 0
    for labels in (range(n), range(n - 1, -1, -1)):
        blocked = 0
        taken = 0
        for v in labels:
            if not (blocked >> v) & 1:
                taken += 1
                blocked |= adj[v] | (1 << v)
        if taken > best:
            best = taken

    def expand(candidates, cur):
        nonlocal best
        # Greedy clique cover: colour classes are cliques, built by
        # repeatedly extending a clique with a common neighbour of its
        # members.  A vertex coloured c can only join an independent set
        # of size cur + c or less, so classes at or below the incumbent
        # gap are not even recorded for branching.
        verts = []
        colour = 0
        rest = candidates
        limit = (best - cur) << 6
        while rest:
            colour += 64
            avail = rest
            keep = colour > limit
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                if keep:
                    verts.append(colour | v)
                rest &= ~lsb
                avail &= adj[v]
        for i in range(len(verts) - 1, -1, -1):
            packed = verts[i]
            if cur + (packed >> 6) <= best:
                return
            v = packed & 63
            bit = 1 << v
            smaller = candidates & ~(bit | adj[v])
            if smaller:
                expand(smaller, cur + 1)
            elif cur + 1 > best:
                best = cur + 1
            candidates &= ~bit

    expand((1 << n) - 1, 0)
    return best


def cover_size(n, adj):
    """Minimum vertex cover size, summing over connected components."""
    full = (1 << n) - 1
    # Expand the component of vertex 0; the common case is one component.
    comp = frontier = 1
    while frontier:
        neighbours = 0
        m = frontier
        while m:
            lsb = m & -m
            neighbours |= adj[lsb.bit_length() - 1]
            m ^= lsb
        frontier = neighbours & ~comp
        comp |= frontier
    if comp == full:
        return n - alpha(n, adj)

    independent = 0
    remaining = full
    while remaining:
        seed = remaining & -remaining
        comp = frontier = seed
        while frontier:
            neighbours = 0
            m = frontier
            while m:
                lsb = m & -m
                neighbours |= adj[lsb.bit_length() - 1]
                m ^= lsb
            frontier = neighbours & remaining & ~comp
            comp |= frontier
        remaining &= ~comp
        if comp == seed:  # isolated vertex: always in the independent set
            independent += 1
            continue
        verts = []
        m = comp
        while m:
            lsb = m & -m
            verts.append(lsb.bit_length() - 1)
            m ^= lsb
        pos = [0] * n
        for i, v in enumerate(verts):
            pos[v] = i
        sub = [0] * len(verts)
        for i, v in enumerate(verts):
            m = adj[v] & comp
            nm = 0
            while m:
                lsb = m & -m
                nm |= 1 << pos[lsb.bit_length() - 1]
                m ^= lsb
            sub[i] = nm
        independent += alpha(len(verts), sub)
    return n - independent


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    name = next((f for f in names if f.endswith(".in")), names[0])
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = list(map(int, fh.read().split()))
    answers = []
    i = 1
    for _ in range(data[0]):
        n, m = data[i], data[i + 1]
        i += 2
        adj = [0] * n
        chunk = data[i:i + 2 * m]
        i += 2 * m
        for u, v in zip(chunk[0::2], chunk[1::2]):
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
