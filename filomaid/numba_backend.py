"""Estado Python-side para os kernels Numba (listas tipadas e bitsets)."""
from __future__ import annotations

import numpy as np

from ._numba_kernels import (
    NUMBA_AVAILABLE,
    enumerate_triangles_kernel,
    ordinal_scores_kernel,
)
from .patterns import PATTERN_TABLE, STRICT_IDS

_SCORER_CODES = {"strict_fraction": 0, "dominance": 1}


def numba_available() -> bool:
    return bool(NUMBA_AVAILABLE)


def _row_from_int(value: int, nwords: int, dtype) -> np.ndarray:
    if value == 0:
        return np.zeros(nwords, dtype=dtype)
    raw = int(value).to_bytes(nwords * 8, "little")
    return np.frombuffer(raw, dtype=np.uint64).astype(np.uint64, copy=True)


class NumbaOrdinal:
    """Espelha supports/r em listas tipadas para o kernel ordinal."""

    def __init__(self, store):
        from numba.typed import List

        self.hs = List()
        self.rs = List()
        for i in range(store.next_id):
            if store.alive[i] and store.support[i] is not None:
                self.hs.append(np.ascontiguousarray(store.support[i], dtype=np.int64))
                self.rs.append(np.ascontiguousarray(store.r[i], dtype=np.float64))
            else:
                self.hs.append(np.empty(0, dtype=np.int64))
                self.rs.append(np.empty(0, dtype=np.float64))

    def release(self, ids) -> None:
        for x in ids:
            i = int(x)
            self.hs[i] = np.empty(0, dtype=np.int64)
            self.rs[i] = np.empty(0, dtype=np.float64)

    def add_species(self, store, new_id: int) -> None:
        if len(self.hs) != new_id:
            raise RuntimeError("lista tipada fora de sincronia com os ids")
        self.hs.append(np.ascontiguousarray(store.support[new_id], dtype=np.int64))
        self.rs.append(np.ascontiguousarray(store.r[new_id], dtype=np.float64))

    def scores(self, triples: np.ndarray, scorer: str) -> np.ndarray:
        triples = np.ascontiguousarray(triples, dtype=np.int64)
        if triples.size == 0:
            return np.empty(0, dtype=np.float64)
        code = _SCORER_CODES[scorer]
        return ordinal_scores_kernel(
            triples, self.hs, self.rs, PATTERN_TABLE, STRICT_IDS, code
        )


class NumbaTriangles:
    """Adjacencia e mascaras de homologos como bitsets uint64 para Numba."""

    def __init__(self, store, adj_ints, cfg):
        cap = int(store.capacity)
        self.W = (cap + 63) // 64
        self.Wh = (int(store.H) + 63) // 64
        self.adj = np.zeros((cap, self.W), dtype=np.uint64)
        for i, val in enumerate(adj_ints):
            if val:
                self.adj[i] = _row_from_int(val, self.W, np.uint64)
        self.hom = np.zeros((cap, self.Wh), dtype=np.uint64)
        for i in range(store.next_id):
            if store.alive[i] and store.masks[i]:
                self.hom[i] = _row_from_int(store.masks[i], self.Wh, np.uint64)
        self._alive = store.alive

    def after_fusion(self, store, table, r: int, cfg) -> None:
        r = int(r)
        self.hom[r] = _row_from_int(store.masks[r], self.Wh, np.uint64)
        self.adj[r].fill(0)
        wr = r >> 6
        br = r & 63
        bit_r = np.uint64(1 << br)
        for jj in store.alive_ids():
            j = int(jj)
            if j == r:
                continue
            count, _ = table.get(r, j)
            if count >= cfg.min_pair_shared:
                self.adj[j, wr] = np.uint64(self.adj[j, wr] | bit_r)
                wj = j >> 6
                bj = j & 63
                self.adj[r, wj] = np.uint64(
                    self.adj[r, wj] | np.uint64(1 << bj)
                )

    def _enumerate(self, store, cfg, r: int) -> np.ndarray:
        dummy = np.empty((0, 3), dtype=np.int64)
        count = int(
            enumerate_triangles_kernel(
                self.adj,
                self.hom,
                store.alive,
                cfg.min_shared,
                r,
                dummy,
                0,
            )
        )
        out = np.empty((count, 3), dtype=np.int64)
        if count:
            enumerate_triangles_kernel(
                self.adj,
                self.hom,
                store.alive,
                cfg.min_shared,
                r,
                out,
                1,
            )
        return out

    def triples_all(self, store, cfg) -> np.ndarray:
        return self._enumerate(store, cfg, -1)

    def triples_new(self, store, r: int, cfg) -> np.ndarray:
        return self._enumerate(store, cfg, int(r))

