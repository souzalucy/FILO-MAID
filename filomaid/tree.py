"""Arvore filogenetica binaria nao enraizada e movimentos NNI/SPR."""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np


class PhyloTree:
    """Arvore binaria nao enraizada com comprimentos de ramo.

    Folhas usam ids 0..n-1. Para n >= 3, nos internos usam ids n..2n-3
    (total n-2 nos internos, grau 3). As arestas carregam comprimentos
    positivos. O id 0 e usado como raiz canonica apenas nas representacoes
    internas de busca (a verossimilhanca e reversivel).
    """

    def __init__(self, n: int, adj: dict[int, dict[int, float]]):
        self.n = int(n)
        if self.n < 1:
            raise ValueError("n deve ser >= 1")
        if self.n == 1:
            self.adj = {0: {}}
        else:
            self.adj = {
                int(u): {int(v): float(length) for v, length in nbrs.items()}
                for u, nbrs in adj.items()
            }
        self._validate()

    @classmethod
    def random_tree(
        cls,
        n: int,
        rng: np.random.Generator | None = None,
        initial_length: float = 0.1,
    ) -> "PhyloTree":
        if initial_length <= 0:
            raise ValueError("initial_length deve ser > 0")
        rng = rng if rng is not None else np.random.default_rng(0)
        if n == 1:
            return cls(1, {0: {}})
        if n == 2:
            return cls(
                2,
                {
                    0: {1: float(initial_length)},
                    1: {0: float(initial_length)},
                },
            )
        adj: dict[int, dict[int, float]] = {
            i: {} for i in range(2 * n - 2)
        }
        center = n
        for leaf in (0, 1, 2):
            adj[leaf][center] = float(initial_length)
            adj[center][leaf] = float(initial_length)
        for leaf in range(3, n):
            edges = [(u, v) for u in adj for v in adj[u] if u < v]
            u, v = edges[int(rng.integers(len(edges)))]
            old = adj[u].pop(v)
            adj[v].pop(u)
            new_internal = n + leaf - 2
            adj[new_internal] = {}
            adj[u][new_internal] = old / 2.0
            adj[new_internal][u] = old / 2.0
            adj[v][new_internal] = old / 2.0
            adj[new_internal][v] = old / 2.0
            adj[leaf][new_internal] = float(initial_length)
            adj[new_internal][leaf] = float(initial_length)
        return cls(n, adj)

    def copy(self) -> "PhyloTree":
        return PhyloTree(
            self.n,
            {u: dict(nbrs) for u, nbrs in self.adj.items()},
        )

    def _validate(self) -> None:
        if self.n == 1:
            if set(self.adj) != {0} or self.adj[0]:
                raise ValueError("arvore de 1 folha invalida")
            return
        if self.n == 2:
            if set(self.adj) != {0, 1}:
                raise ValueError("arvore de 2 folhas deve ter nos 0 e 1")
            for u, nbrs in self.adj.items():
                if set(nbrs) != ({1} if u == 0 else {0}):
                    raise ValueError("arvore de 2 folhas invalida")
            for u, nbrs in self.adj.items():
                for v, length in nbrs.items():
                    if not math.isclose(
                        length, self.adj[v][u], rel_tol=1e-12, abs_tol=1e-12
                    ):
                        raise ValueError("comprimentos de ramo assimetricos")
                    if not math.isfinite(length) or length <= 0:
                        raise ValueError("comprimento de ramo deve ser finito e > 0")
            return
        nodes = set(range(2 * self.n - 2))
        if set(self.adj) != nodes:
            raise ValueError("conjunto de nos invalido")
        for u, nbrs in self.adj.items():
            expected_degree = 1 if u < self.n else 3
            if len(nbrs) != expected_degree:
                raise ValueError(
                    f"no {u} com grau {len(nbrs)}; esperado {expected_degree}"
                )
            for v, length in nbrs.items():
                if v not in nodes:
                    raise ValueError(f"aresta para no inexistente: {u}-{v}")
                if u not in self.adj[v]:
                    raise ValueError(f"aresta assimetrica: {u}-{v}")
                if not math.isclose(
                    length, self.adj[v][u], rel_tol=1e-12, abs_tol=1e-12
                ):
                    raise ValueError(f"comprimento assimetrico em {u}-{v}")
                if not math.isfinite(length) or length <= 0:
                    raise ValueError(
                        f"comprimento invalido em {u}-{v}: {length}"
                    )

    def edges(self) -> list[tuple[int, int]]:
        return [
            (u, v)
            for u in sorted(self.adj)
            for v in self.adj[u]
            if u < v
        ]

    def total_length(self) -> float:
        return 0.5 * sum(
            length for nbrs in self.adj.values() for length in nbrs.values()
        )

    def leaf_distances(self) -> np.ndarray:
        out = np.zeros((self.n, self.n), dtype=np.float64)
        if self.n == 1:
            return out
        for leaf in range(self.n):
            stack = [(leaf, -1, 0.0)]
            while stack:
                node, parent, dist = stack.pop()
                if node < self.n:
                    out[leaf, node] = dist
                for neighbor, length in self.adj[node].items():
                    if neighbor != parent:
                        stack.append((neighbor, node, dist + length))
        return out

    def orient(self, root: int) -> tuple[list[int], dict[int, int], list[int]]:
        if root not in self.adj:
            raise ValueError(f"no inexistente: {root}")
        parent: dict[int, int] = {root: -1}
        preorder: list[int] = []
        stack = [root]
        while stack:
            node = stack.pop()
            preorder.append(node)
            for neighbor in self.adj[node]:
                if neighbor == parent[node]:
                    continue
                parent[neighbor] = node
                stack.append(neighbor)
        postorder = list(reversed(preorder))
        return preorder, parent, postorder

    def _internal_edges(self) -> list[tuple[int, int]]:
        if self.n < 4:
            return []
        return [
            (u, v)
            for u, v in self.edges()
            if u >= self.n and v >= self.n
        ]

    @staticmethod
    def _nni_swap(
        adj: dict[int, dict[int, float]],
        u: int,
        v: int,
        alternative: int,
    ) -> None:
        u_other = [x for x in adj[u] if x != v]
        v_other = [x for x in adj[v] if x != u]
        if len(u_other) != 2 or len(v_other) != 2:
            raise ValueError("NNI exige aresta entre dois nos internos")
        a = u_other[0]
        c = v_other[alternative % 2]
        l_ua = adj[u].pop(a)
        adj[a].pop(u)
        l_vc = adj[v].pop(c)
        adj[c].pop(v)
        adj[u][c] = l_vc
        adj[c][u] = l_vc
        adj[v][a] = l_ua
        adj[a][v] = l_ua

    def nni_proposal(
        self,
        rng: np.random.Generator,
    ) -> tuple["PhyloTree", dict]:
        edges = self._internal_edges()
        if not edges:
            return self.copy(), {"move": "nni", "edge": None, "alternative": None}
        u, v = edges[int(rng.integers(len(edges)))]
        alternative = int(rng.integers(2))
        adj = {a: dict(b) for a, b in self.adj.items()}
        self._nni_swap(adj, u, v, alternative)
        return PhyloTree(self.n, adj), {
            "move": "nni",
            "edge": (u, v),
            "alternative": alternative,
        }

    def spr_proposal(
        self,
        rng: np.random.Generator,
    ) -> tuple["PhyloTree", dict]:
        if self.n < 4:
            return self.copy(), {"move": "spr", "cut": None, "target": None}
        edges = [(u, v) for u, v in self.edges() if u != 0 and v != 0]
        cut_u, cut_v = edges[int(rng.integers(len(edges)))]
        root_side = {0}
        stack = [0]
        cut_set = {frozenset((cut_u, cut_v))}
        while stack:
            node = stack.pop()
            for neighbor in self.adj[node]:
                if frozenset((node, neighbor)) in cut_set or neighbor in root_side:
                    continue
                root_side.add(neighbor)
                stack.append(neighbor)
        if cut_u in root_side:
            proximal, distal = cut_u, cut_v
        else:
            proximal, distal = cut_v, cut_u
        cut_length = self.adj[proximal][distal]
        detached = set(self.adj) - root_side
        if proximal >= self.n:
            prox_others = [x for x in self.adj[proximal] if x != distal]
            if len(prox_others) != 2:
                return self.copy(), {"move": "spr", "cut": None, "target": None}
            p, s = prox_others
            suppress_length = self.adj[proximal][p] + self.adj[proximal][s]
            rest_nodes = root_side
            rest_adj: dict[int, dict[int, float]] = {
                node: {} for node in rest_nodes if node != proximal
            }
            for node in rest_nodes:
                if node == proximal:
                    continue
                for neighbor, length in self.adj[node].items():
                    if neighbor in rest_adj:
                        rest_adj[node][neighbor] = length
            rest_adj[p][s] = suppress_length
            rest_adj[s][p] = suppress_length
            target_edges = [
                (u, v)
                for u in rest_adj
                for v in rest_adj[u]
                if u < v
            ]
            if not target_edges:
                return self.copy(), {"move": "spr", "cut": None, "target": None}
            a, b = target_edges[int(rng.integers(len(target_edges)))]
            target_length = rest_adj[a][b]
            new_adj = {node: dict(nbrs) for node, nbrs in self.adj.items()}
            for neighbor in list(new_adj[proximal]):
                if neighbor in (distal, p, s):
                    del new_adj[neighbor][proximal]
            new_adj[proximal] = {}
            new_adj[p].pop(proximal, None)
            new_adj[s].pop(proximal, None)
            new_adj[p][s] = suppress_length
            new_adj[s][p] = suppress_length
            new_adj[a].pop(b, None)
            new_adj[b].pop(a, None)
            new_adj[a][proximal] = target_length / 2.0
            new_adj[b][proximal] = target_length / 2.0
            new_adj[distal][proximal] = cut_length
            new_adj[proximal] = {
                a: target_length / 2.0,
                b: target_length / 2.0,
                distal: cut_length,
            }
            return PhyloTree(self.n, new_adj), {
                "move": "spr",
                "cut": (proximal, distal),
                "target": (a, b),
            }
        return self.copy(), {"move": "spr", "cut": None, "target": None}

    def branch_length_proposal(
        self,
        rng: np.random.Generator,
        sigma: float = 0.35,
    ) -> tuple["PhyloTree", dict]:
        edges = self.edges()
        if not edges:
            return self.copy(), {"move": "length", "edge": None}
        u, v = edges[int(rng.integers(len(edges)))]
        adj = {a: dict(b) for a, b in self.adj.items()}
        old = adj[u][v]
        factor = float(math.exp(float(rng.normal(0.0, sigma))))
        new_length = float(np.clip(old * factor, 1e-5, 1e4))
        adj[u][v] = new_length
        adj[v][u] = new_length
        return PhyloTree(self.n, adj), {
            "move": "length",
            "edge": (u, v),
            "old": old,
            "new": new_length,
        }

    def newick(self, labels: list[str] | None = None) -> str:
        if self.n == 1:
            return (labels[0] if labels else "0") + ";"
        if self.n == 2:
            a = labels[0] if labels else "0"
            b = labels[1] if labels else "1"
            length = self.adj[0][1]
            return f"({a}:{length:.6g},{b}:{length:.6g});"
        root = self.n
        _, parent, _ = self.orient(root)

        def label(node: int) -> str:
            if node < self.n:
                return labels[node] if labels else str(node)
            return ""

        def rec(node: int, parent_node: int, edge_length: float) -> str:
            children = [c for c in self.adj[node] if c != parent_node]
            if not children:
                text = label(node)
            else:
                text = "(" + ",".join(
                    rec(child, node, self.adj[node][child])
                    for child in children
                ) + ")"
                text += label(node)
            if parent_node != -1:
                text += f":{edge_length:.6g}"
            return text

        return rec(root, -1, 0.0) + ";"

    def clades(self, root: int = 0) -> list[frozenset[int]]:
        if root not in self.adj or root >= self.n:
            raise ValueError("clades() espera uma folha como raiz")
        _, parent, postorder = self.orient(root)
        leaves_below: dict[int, set[int]] = {}
        for node in postorder:
            if node < self.n:
                leaves_below[node] = {node}
            else:
                leaves_below[node] = set()
                for child in self.adj[node]:
                    if parent.get(child) == node:
                        leaves_below[node] |= leaves_below[child]
        clades: list[frozenset[int]] = []
        for node, leaves in leaves_below.items():
            if node == root or node < self.n:
                continue
            if 1 < len(leaves) < self.n - 1:
                clades.append(frozenset(leaves))
        return clades

    def split_key_for_edge(
        self,
        edge: tuple[int, int],
        root: int = 0,
    ) -> frozenset[int]:
        u, v = edge
        root_side: set[int] = set()
        stack = [root]
        avoid = {frozenset((u, v))}
        while stack:
            node = stack.pop()
            if node in root_side:
                continue
            root_side.add(node)
            for neighbor in self.adj[node]:
                if frozenset((node, neighbor)) in avoid:
                    continue
                stack.append(neighbor)
        other = set(self.adj) - root_side
        leaves = frozenset(x for x in other if x < self.n)
        if not leaves:
            leaves = frozenset(x for x in root_side if x < self.n)
        return leaves
