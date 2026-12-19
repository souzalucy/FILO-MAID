"""Estatisticas de pares: contagens e produtos internos por homologo.

Duas representacoes com o mesmo contrato:
  DensePairTable  : duas matrizes capacity x capacity (rapido; O(capacity^2));
  SparsePairTable : dicionarios por linha (so pares observados; memoria leve,
                    porem com overhead Python no laco de construcao).

A escolha e feita por `choose_pair_storage` (sizing) a partir do orcamento
de memoria, salvo quando `pair_storage` e explicito.

Com a opcao "soma por pares", a metrica geometrica de uma tripla usa
diretamente A_ij (produto interno estruturado) e as normas das especies.
"""
from __future__ import annotations

from typing import Protocol

import numpy as np

from .config import Config
from .sizing import choose_pair_storage


class PairTable(Protocol):
    kind: str

    def get(self, i: int, j: int) -> tuple[int, float]: ...
    def set(self, i: int, j: int, count: int, inner: float) -> None: ...
    def drop(self, ids) -> None: ...
    def inner_batch(self, a: np.ndarray, b: np.ndarray) -> np.ndarray: ...


class DensePairTable:
    kind = "dense"

    def __init__(self, capacity: int):
        self.capacity = int(capacity)
        self.count = np.zeros((self.capacity, self.capacity), dtype=np.int32)
        self.inner = np.zeros((self.capacity, self.capacity), dtype=np.float64)

    def get(self, i: int, j: int) -> tuple[int, float]:
        return int(self.count[i, j]), float(self.inner[i, j])

    def set(self, i: int, j: int, count: int, inner: float) -> None:
        self.count[i, j] = self.count[j, i] = int(count)
        self.inner[i, j] = self.inner[j, i] = float(inner)

    def drop(self, ids) -> None:
        # Filas/colunas ficam no buffer; ids mortos sao filtrados por `alive`.
        return None

    def inner_batch(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return np.asarray(self.inner[np.asarray(a), np.asarray(b)], dtype=np.float64)


class SparsePairTable:
    kind = "sparse"

    def __init__(self, capacity: int):
        self.capacity = int(capacity)
        # rows[i][j] = [count, inner] com i < j
        self.rows: list[dict[int, list]] = [dict() for _ in range(self.capacity)]

    @staticmethod
    def _order(i: int, j: int) -> tuple[int, int]:
        return (i, j) if i < j else (j, i)

    def get(self, i: int, j: int) -> tuple[int, float]:
        if i == j:
            return 0, 0.0
        a, b = self._order(int(i), int(j))
        entry = self.rows[a].get(b)
        if entry is None:
            return 0, 0.0
        return int(entry[0]), float(entry[1])

    def set(self, i: int, j: int, count: int, inner: float) -> None:
        if i == j:
            return
        a, b = self._order(int(i), int(j))
        if count == 0:
            self.rows[a].pop(b, None)
        else:
            self.rows[a][b] = [int(count), float(inner)]

    def add(self, i: int, j: int, dcount: int, dinner: float) -> None:
        """Soma incremental (usado na construcao bloco a bloco)."""
        if i == j:
            return
        a, b = self._order(int(i), int(j))
        entry = self.rows[a].get(b)
        if entry is None:
            self.rows[a][b] = [int(dcount), float(dinner)]
        else:
            entry[0] += int(dcount)
            entry[1] += float(dinner)

    def drop(self, ids) -> None:
        dead = {int(x) for x in ids}
        for d in dead:
            self.rows[d].clear()
        for i, row in enumerate(self.rows):
            if i in dead or not row:
                continue
            for d in dead:
                row.pop(d, None)

    def inner_batch(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        out = np.empty(len(a), dtype=np.float64)
        for k in range(len(a)):
            out[k] = self.get(int(a[k]), int(b[k]))[1]
        return out


def _alive_flat(store, alive: np.ndarray):
    """Concatena suportes/vetores das especies vivas (arrays planos)."""
    if alive.size == 0:
        return np.empty(0, dtype=np.int64), np.empty((0, store.e)), np.empty(0, dtype=np.int64)
    supports = [store.support[int(i)] for i in alive]
    vectors = [store.vectors[int(i)] for i in alive]
    lengths = np.array([s.size for s in supports], dtype=np.int64)
    flat_h = np.concatenate(supports) if supports else np.empty(0, dtype=np.int64)
    flat_X = (
        np.concatenate(vectors, axis=0)
        if vectors
        else np.empty((0, store.e), dtype=np.float64)
    )
    flat_sp = np.repeat(alive.astype(np.int64), lengths)
    return flat_h, flat_X, flat_sp


def _h_blocks(flat_h: np.ndarray, flat_X: np.ndarray, flat_sp: np.ndarray, H: int):
    order = np.argsort(flat_h, kind="stable")
    counts = np.bincount(flat_h, minlength=H)
    bounds = np.concatenate(([0], np.cumsum(counts)))
    return order, counts, bounds


def _build_dense(store, table: DensePairTable, cfg: Config) -> None:
    alive = store.alive_ids()
    flat_h, flat_X, flat_sp = _alive_flat(store, alive)
    if flat_h.size == 0:
        return
    order, counts, bounds = _h_blocks(flat_h, flat_X, flat_sp, store.H)
    block = int(cfg.pair_block_rows)
    for h in np.flatnonzero(counts >= 2):
        lo, hi = int(bounds[h]), int(bounds[h + 1])
        rows = order[lo:hi]
        idx = flat_sp[rows]
        Xh = flat_X[rows]
        m = idx.size
        for a in range(0, m, block):
            b = min(m, a + block)
            G = Xh[a:b] @ Xh.T
            sub = idx[a:b]
            table.count[np.ix_(sub, idx)] += 1
            table.inner[np.ix_(sub, idx)] += G


def _build_sparse(store, table: SparsePairTable, cfg: Config) -> None:
    alive = store.alive_ids()
    flat_h, flat_X, flat_sp = _alive_flat(store, alive)
    if flat_h.size == 0:
        return
    order, counts, bounds = _h_blocks(flat_h, flat_X, flat_sp, store.H)
    block = int(cfg.pair_block_rows)
    for h in np.flatnonzero(counts >= 2):
        lo, hi = int(bounds[h]), int(bounds[h + 1])
        rows = order[lo:hi]
        idx = flat_sp[rows]
        Xh = flat_X[rows]
        m = idx.size
        for a in range(0, m, block):
            b = min(m, a + block)
            G = Xh[a:b] @ Xh.T
            for r in range(a, b):
                i = int(idx[r])
                gr = G[r - a]
                for t in range(r + 1, m):
                    j = int(idx[t])
                    table.add(i, j, 1, float(gr[t]))


def build_pair_table(store, cfg: Config) -> PairTable:
    """Constroi a tabela de pares das especies vivas no estado atual."""
    storage = choose_pair_storage(store.capacity, cfg)
    if storage == "dense":
        table = DensePairTable(store.capacity)
        _build_dense(store, table, cfg)
    else:
        table = SparsePairTable(store.capacity)
        _build_sparse(store, table, cfg)
    return table


def set_pairs_for_new_species(store, table: PairTable, new_id: int) -> None:
    """Calcula a linha/coluna do novo representante contra as especies vivas."""
    s_new = store.support[new_id]
    V_new = store.vectors[new_id]
    for jj in store.alive_ids():
        j = int(jj)
        if j == new_id:
            continue
        common, ia, ib = np.intersect1d(
            s_new, store.support[j], assume_unique=True, return_indices=True
        )
        if common.size:
            inner = float(
                np.einsum("ij,ij->", V_new[ia], store.vectors[j][ib])
            )
            table.set(new_id, j, int(common.size), inner)
