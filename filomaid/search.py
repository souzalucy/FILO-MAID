"""Laco de rodadas com heap incremental.

Propriedade central: o escore de uma tripla e estatico (depende apenas das
tres especies). Assim, apenas triplas que contem os ids removidos ou o novo
representante precisam ser (re)avaliadas; entradas antigas com ids mortos sao
descartadas na extracao (lazy deletion).
"""
from __future__ import annotations

import heapq
import time
from dataclasses import dataclass, field

import numpy as np

from .candidates import build_adjacency, enumerate_new_triples, enumerate_triples
from .config import Config
from .fusion import fuse
from .metrics import (
    apply_missing_policy,
    distribution_score_components,
    geo_scores,
    ordinal_scores,
    score_triples_stats,
    support_overlap_scores,
)
from .numba_backend import NumbaOrdinal, NumbaTriangles, numba_available
from .pairs import build_pair_table


@dataclass
class RunResult:
    history: list[dict]
    alive: list[int]
    stopped: str
    stats: dict
    config: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "history": self.history,
            "alive": self.alive,
            "stopped": self.stopped,
            "stats": self.stats,
            "config": self.config,
        }


class Pipeline:
    def __init__(self, store, reducer, cfg: Config, table=None):
        self.store = store
        self.reducer = reducer
        self.cfg = cfg
        self.table = table if table is not None else build_pair_table(store, cfg)
        self.adj = build_adjacency(store, self.table, cfg)
        self.alive_bits = store.alive_bits()
        self.heap: list[tuple[float, int, int, int]] = []
        self.history: list[dict] = []
        self.ordinal_backend = None
        self.triangle_backend = None
        self.backend_name = "numpy"
        if cfg.backend in ("auto", "numba"):
            if numba_available():
                self.ordinal_backend = NumbaOrdinal(store)
                self.triangle_backend = NumbaTriangles(store, self.adj, cfg)
                self.backend_name = "numba"
            elif cfg.backend == "numba":
                raise ImportError(
                    "backend='numba' solicitado, mas numba nao esta instalado"
                )
        self.stats = {
            "rounds": 0,
            "initial_candidates": 0,
            "n_evaluations": 0,
            "heap_peak": 0,
            "heap_compactions": 0,
            "pair_storage": self.table.kind,
            "ordinal_backend": self.backend_name,
            "n_rejected_overlap": 0,
            "elapsed_s": 0.0,
        }
        if self.triangle_backend is not None:
            initial = self.triangle_backend.triples_all(store, cfg)
        else:
            initial = enumerate_triples(
                store, self.adj, cfg, alive_bits=self.alive_bits
            )
        self._push_triples(initial)
        self.stats["initial_candidates"] = int(self.stats["n_evaluations"])

    # ------------------------------------------------------------- heap
    def _push_triples(self, triples: np.ndarray) -> None:
        if triples.size == 0:
            return
        n_candidates = int(len(triples))
        geo, ordinal = self._score_components(triples)
        scores = geo + self.cfg.lam * ordinal
        scores = apply_missing_policy(self.store, triples, scores, self.cfg)
        if not np.all(np.isfinite(scores)):
            keep = np.isfinite(scores)
            self.stats["n_rejected_overlap"] += int((~keep).sum())
            scores = scores[keep]
            triples = triples[keep]
        self.stats["n_evaluations"] += n_candidates
        if triples.size == 0:
            return
        for s, t in zip(scores, triples):
            heapq.heappush(
                self.heap, (-float(s), int(t[0]), int(t[1]), int(t[2]))
            )
        self.stats["heap_peak"] = max(self.stats["heap_peak"], len(self.heap))

    def _pop_valid(self):
        store = self.store
        while self.heap:
            neg, a, b, c = heapq.heappop(self.heap)
            if store.alive[a] and store.alive[b] and store.alive[c]:
                return a, b, c, -neg
        return None

    def _compact_heap_if_needed(self) -> None:
        if len(self.heap) <= self.cfg.heap_cleanup_threshold:
            return
        alive = self.store.alive
        self.heap = [
            e for e in self.heap if alive[e[1]] and alive[e[2]] and alive[e[3]]
        ]
        heapq.heapify(self.heap)
        self.stats["heap_compactions"] += 1

    # ------------------------------------------------------- adjacencia
    def _update_adjacency_after_fusion(self, r: int, removed: tuple[int, int, int]) -> None:
        adj = self.adj
        cfg = self.cfg
        dead_bits = 0
        for x in removed:
            adj[int(x)] = 0
            dead_bits |= 1 << int(x)
        adj_r = 0
        for jj in self.store.alive_ids():
            j = int(jj)
            if j == r:
                continue
            aj = adj[j] & ~dead_bits
            count, _ = self.table.get(r, j)
            if count >= cfg.min_pair_shared:
                aj |= 1 << r
                adj_r |= 1 << j
            adj[j] = aj
        adj[r] = adj_r

    def _score_components(self, triples: np.ndarray):
        triples = np.asarray(triples, dtype=np.int64)
        if triples.size == 0:
            return np.empty(0, dtype=np.float64), np.empty(0, dtype=np.float64)
        uncertain = self.store.uncertain[triples].any(axis=1)
        geo = np.empty(len(triples), dtype=np.float64)
        ordinal = np.empty(len(triples), dtype=np.float64)
        deterministic = ~uncertain
        if deterministic.any():
            dt = triples[deterministic]
            geo[deterministic] = geo_scores(self.store, self.table, dt, self.cfg)
            if self.ordinal_backend is not None:
                ordinal[deterministic] = self.ordinal_backend.scores(
                    dt, self.cfg.ordinal_scorer
                )
            else:
                ordinal[deterministic] = ordinal_scores(self.store, dt, self.cfg)
        if uncertain.any():
            g, o = distribution_score_components(
                self.store, self.table, triples[uncertain], self.cfg
            )
            geo[uncertain] = g
            ordinal[uncertain] = o
        return geo, ordinal

    # -------------------------------------------------------------- run
    def run(self, max_rounds: int | None = None) -> RunResult:
        t0 = time.perf_counter()
        stopped = ""
        while True:
            if self.store.n_alive() < 3:
                stopped = "alive<3"
                break
            if max_rounds is not None and self.stats["rounds"] >= max_rounds:
                stopped = "max_rounds"
                break
            item = self._pop_valid()
            if item is None:
                stopped = "no_candidates"
                break
            a, b, c, score = item
            tri = np.array([[a, b, c]], dtype=np.int64)
            geo, ordinal = self._score_components(tri)
            overlap = support_overlap_scores(self.store, tri, self.cfg)[0]
            score_stats = score_triples_stats(
                self.store, self.table, tri, self.cfg
            )
            r = fuse(self.store, self.table, self.reducer, a, b, c, self.cfg)
            self.alive_bits &= ~((1 << a) | (1 << b) | (1 << c))
            self.alive_bits |= 1 << r
            self._update_adjacency_after_fusion(r, (a, b, c))
            if self.ordinal_backend is not None:
                self.ordinal_backend.release((a, b, c))
                self.ordinal_backend.add_species(self.store, r)
            if self.triangle_backend is not None:
                self.triangle_backend.after_fusion(
                    self.store, self.table, r, self.cfg
                )
                new_triples = self.triangle_backend.triples_new(
                    self.store, r, self.cfg
                )
            else:
                new_triples = enumerate_new_triples(
                    self.store, self.adj, r, self.cfg, alive_bits=self.alive_bits
                )
            self._push_triples(new_triples)
            self.stats["rounds"] += 1
            self.history.append(
                {
                    "round": int(self.stats["rounds"]),
                    "triple": [a, b, c],
                    "new_id": int(r),
                    "score": float(score),
                    "score_var": float(score_stats["score_var"][0]),
                    "score_std": float(score_stats["score_std"][0]),
                    "geo_var": float(score_stats["geo_var"][0]),
                    "geo_std": float(score_stats["geo_std"][0]),
                    "ordinal_var": float(score_stats["ordinal_var"][0]),
                    "ordinal_std": float(score_stats["ordinal_std"][0]),
                    "geo": float(geo[0]),
                    "ordinal": float(ordinal[0]),
                    "overlap": float(overlap),
                    "n_alive_after": int(self.store.n_alive()),
                }
            )
            self._compact_heap_if_needed()
        self.stats["elapsed_s"] = time.perf_counter() - t0
        return RunResult(
            history=self.history,
            alive=[int(x) for x in self.store.alive_ids()],
            stopped=stopped,
            stats=self.stats,
            config=self.cfg.to_dict(),
        )
