"""Check that the classic pair of look-alike graphs for k-clique sits on ONE layer of the clique slice.

The pair is the Cai-Furer-Immerman construction over the complete graph K_k, in the variant without
edge vertices: a vertex is (u, S) with u a base vertex and S an even-size set of the base edges at u;
(u, S) and (w, T) are joined when u != w and  [uw in S] == [uw in T]  (flipped on one "twisted" edge).

Claims checked here, for k = 3 and k = 4:
  1. plain and twisted graph have the same number of vertices and of edges (so: the same layer);
  2. the plain graph contains a k-clique, the twisted one does not;
  3. the (k-2)-dimensional folklore Weisfeiler-Leman refinement cannot tell them apart
     (for k = 3 this is colour refinement on vertices), and the (k-1)-dimensional one can.

Run: python3 check_same_layer_pair.py     (about a second; no input, no network)
"""
import itertools
from collections import Counter


def cfi_pair_graph(k, twisted):
    base_edges = list(itertools.combinations(range(k), 2))
    twist = {e: 0 for e in base_edges}
    if twisted:
        twist[base_edges[0]] = 1
    verts = []
    for u in range(k):
        at_u = [e for e in base_edges if u in e]
        for r in range(0, len(at_u) + 1, 2):
            for s in itertools.combinations(at_u, r):
                verts.append((u, frozenset(s)))
    adj = [[False] * len(verts) for _ in verts]
    for i, (u, s) in enumerate(verts):
        for j, (w, t) in enumerate(verts):
            if u == w:
                continue
            e = (min(u, w), max(u, w))
            if ((e in s) == (e in t)) != bool(twist[e]):
                adj[i][j] = True
    return adj


def edge_count(adj):
    return sum(row.count(True) for row in adj) // 2


def has_clique(adj, k):
    n = len(adj)
    return any(all(adj[a][b] for a, b in itertools.combinations(c, 2)) for c in itertools.combinations(range(n), k))


def atomic_type(adj, tup):
    return tuple((tup[i] == tup[j], adj[tup[i]][tup[j]]) for i in range(len(tup)) for j in range(i + 1, len(tup))) or (0,)


def fwl_histograms(graphs, dim, max_rounds=50):
    """Folklore WL of dimension dim on several graphs at once, with shared colour names.

    dim = 1 is colour refinement. Returns one colour histogram per graph at the stable colouring.
    """
    n_list = [len(g) for g in graphs]
    tuples = [list(itertools.product(range(n), repeat=dim)) for n in n_list]
    names = {}
    col = []
    for g, ts in zip(graphs, tuples):
        col.append({t: names.setdefault(atomic_type(g, t), len(names)) for t in ts})
    for _ in range(max_rounds):
        names = {}
        new = []
        for gi, (g, ts) in enumerate(zip(graphs, tuples)):
            cur = col[gi]
            nxt = {}
            for t in ts:
                if dim == 1:
                    sig = tuple(sorted(cur[(w,)] for w in range(n_list[gi]) if g[t[0]][w]))
                else:
                    sig = tuple(sorted(
                        tuple(cur[t[:i] + (w,) + t[i + 1:]] for i in range(dim)) for w in range(n_list[gi])
                    ))
                nxt[t] = names.setdefault((cur[t], sig), len(names))
            new.append(nxt)
        stable = all(len(set(a.values())) == len(set(b.values())) for a, b in zip(col, new))
        col = new
        if stable:
            break
    return [Counter(c.values()) for c in col]


def main():
    for k in (3, 4):
        plain, twisted = cfi_pair_graph(k, False), cfi_pair_graph(k, True)
        v0, v1 = len(plain), len(twisted)
        e0, e1 = edge_count(plain), edge_count(twisted)
        c0, c1 = has_clique(plain, k), has_clique(twisted, k)
        low = fwl_histograms([plain, twisted], k - 2)
        high = fwl_histograms([plain, twisted], k - 1)
        print(f"k = {k}: vertices {v0} and {v1}; edges {e0} and {e1}; "
              f"{k}-clique in plain graph: {c0}, in twisted graph: {c1}")
        print(f"        told apart by WL of dimension {k - 2}: {low[0] != low[1]}; "
              f"by dimension {k - 1}: {high[0] != high[1]}")
        assert v0 == v1 and e0 == e1 and c0 and not c1
        assert low[0] == low[1] and high[0] != high[1]
    print("all claims hold for k = 3 and k = 4")


if __name__ == "__main__":
    main()
