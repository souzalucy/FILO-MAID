"""Enumeracao de triplas candidatas com filtro de suporte.

O grafo de pares liga i-j quando |O_i & O_j| >= min_pair_shared.
A enumeracao percorre triangulos (i<j<k) e verifica |O_i & O_j & O_k| >=
min_shared. A verificacao usa os bitmasks int Python (bit_count), O(H/word)
em C. Candidatas sao geradas incrementalmente para o novo representante.
"""
from __future__ import annotations

import numpy as np


def bits_to_list(bits: int) -> list[int]:
    out: list[int] = []
    while bits:
        lsb = bits & -bits
        out.append(lsb.bit_length() - 1)
        bits ^= lsb
    return out


def build_adjacency(store, table, cfg) -> list[int]:
    """Lista de bitmasks de vizinhos (pares com count >= min_pair_shared)."""
    capacity = store.capacity
    adj = [0] * capacity
    alive = store.alive
    threshold = cfg.min_pair_shared
    if table.kind == "dense":
        for ii in store.alive_ids():
            i = int(ii)
            row = (table.count[i] >= threshold) & alive
            row[i] = False
            adj[i] = int.from_bytes(
                np.packbits(row.astype(np.uint8), bitorder="little").tobytes(),
                "little",
            )
    else:
        for ii in store.alive_ids():
            i = int(ii)
            for j, stat in table.rows[i].items():
                j = int(j)
                if stat[0] >= threshold and alive[j]:
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
    return adj


def _alive_bits(store) -> int:
    return store.alive_bits()


def enumerate_triples(store, adj: list[int], cfg, alive_ids=None, alive_bits=None) -> np.ndarray:
    if alive_ids is None:
        alive_ids = store.alive_ids()
    if alive_bits is None:
        alive_bits = _alive_bits(store)
    masks = store.masks
    min_shared = cfg.min_shared
    out: list[tuple[int, int, int]] = []
    for ii in alive_ids:
        i = int(ii)
        ni = adj[i] & alive_bits & ~((1 << (i + 1)) - 1)  # j > i
        while ni:
            lsb = ni & -ni
            j = lsb.bit_length() - 1
            ni ^= lsb
            common = adj[i] & adj[j] & alive_bits & ~((1 << (j + 1)) - 1)
            while common:
                lsb2 = common & -common
                k = lsb2.bit_length() - 1
                common ^= lsb2
                if (masks[i] & masks[j] & masks[k]).bit_count() >= min_shared:
                    out.append((i, j, k))
    if not out:
        return np.empty((0, 3), dtype=np.int64)
    return np.asarray(out, dtype=np.int64)


def enumerate_new_triples(store, adj: list[int], r: int, cfg, alive_bits=None) -> np.ndarray:
    """Novas triplas contendo o id `r` (novo representante, maior id)."""
    r = int(r)
    if alive_bits is None:
        alive_bits = _alive_bits(store)
    nbrs = bits_to_list(adj[r] & alive_bits & ~(1 << r))
    masks = store.masks
    min_shared = cfg.min_shared
    out: list[tuple[int, int, int]] = []
    for a in range(len(nbrs)):
        u = nbrs[a]
        for b in range(a + 1, len(nbrs)):
            v = nbrs[b]
            if not ((adj[u] >> v) & 1):
                continue
            if (masks[r] & masks[u] & masks[v]).bit_count() >= min_shared:
                out.append((u, v, r))
    if not out:
        return np.empty((0, 3), dtype=np.int64)
    return np.asarray(out, dtype=np.int64)
