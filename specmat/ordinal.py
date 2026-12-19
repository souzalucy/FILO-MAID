"""Reducao ordinal: x_{i,h} em R^e -> r_{i,h} em R.

Metodos disponiveis:
  pca_axis   : projecao no primeiro componente principal dos embeddings do
               homologo (ajustado uma vez nos dados iniciais);
  centroid   : -(distancia ao centroide do homologo);
  projection : projecao na direcao da media do homologo (centrada).

O redutor e ajustado uma vez e congelado; vetores criados por fusao sao
transformados com os mesmos parametros, preservando o significado de
"maior/menor" ao longo das rodadas.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _first_pc(Xc: np.ndarray, iters: int) -> np.ndarray:
    """Primeiro componente principal por iteracao de potencia (deterministico)."""
    e = Xc.shape[1]
    v = np.ones(e, dtype=np.float64)
    v /= np.linalg.norm(v)
    for _ in range(max(1, int(iters))):
        w = Xc.T @ (Xc @ v)
        nw = float(np.linalg.norm(w))
        if nw <= 1e-15:
            return np.zeros(e, dtype=np.float64)
        v = w / nw
    imax = int(np.argmax(np.abs(v)))
    if v[imax] < 0:
        v = -v
    return v


@dataclass
class OrdinalReducer:
    method: str
    means: dict[int, np.ndarray]
    axes: dict[int, np.ndarray]
    H: int
    e: int

    # ---------------------------------------------------------------- fit
    @classmethod
    def fit(cls, store, method: str = "pca_axis", iters: int = 10) -> "OrdinalReducer":
        alive = store.alive_ids()
        if alive.size == 0:
            raise ValueError("nao ha especies vivas para ajustar a reducao ordinal")
        supports = [store.support[int(i)] for i in alive]
        vectors = [store.vectors[int(i)] for i in alive]
        flat_h = np.concatenate(supports) if supports else np.empty(0, dtype=np.int64)
        if flat_h.size == 0:
            raise ValueError("nao ha componentes observados")
        flat_X = np.concatenate(vectors, axis=0)
        order = np.argsort(flat_h, kind="stable")
        counts = np.bincount(flat_h, minlength=store.H)
        bounds = np.concatenate(([0], np.cumsum(counts)))
        means: dict[int, np.ndarray] = {}
        axes: dict[int, np.ndarray] = {}
        for h in np.flatnonzero(counts):
            rows = order[int(bounds[h]):int(bounds[h + 1])]
            X = flat_X[rows]
            mean = X.mean(axis=0)
            means[int(h)] = mean
            if method == "centroid":
                continue
            if method == "pca_axis":
                axes[int(h)] = _first_pc(X - mean, iters)
            elif method == "projection":
                nrm = float(np.linalg.norm(mean))
                if nrm > 0:
                    axes[int(h)] = mean / nrm
                else:
                    axes[int(h)] = np.ones(store.e, dtype=np.float64) / np.sqrt(store.e)
            else:
                raise ValueError(f"ordinal_reducer desconhecido: {method}")
        return cls(method=method, means=means, axes=axes, H=int(store.H), e=int(store.e))

    # ---------------------------------------------------------- transform
    def transform(self, support: np.ndarray, vectors: np.ndarray) -> np.ndarray:
        s = np.asarray(support, dtype=np.int64)
        v = np.asarray(vectors, dtype=np.float64)
        if s.size == 0:
            return np.zeros(0, dtype=np.float64)
        missing = [int(h) for h in s if int(h) not in self.means]
        if missing:
            raise KeyError(f"homologos sem parametros ordinais: {missing[:5]}")
        means = np.stack([self.means[int(h)] for h in s])
        if self.method == "centroid":
            return -np.linalg.norm(v - means, axis=1)
        axes = np.stack([self.axes[int(h)] for h in s])
        return np.einsum("ij,ij->i", v - means, axes)


def prepare_ordinal(store, method: str = "pca_axis", iters: int = 10) -> OrdinalReducer:
    """Ajusta o redutor nos dados atuais e preenche store.r dos vivos."""
    reducer = OrdinalReducer.fit(store, method=method, iters=iters)
    for i in store.alive_ids():
        i = int(i)
        store.r[i] = reducer.transform(store.support[i], store.vectors[i])
        for h, dist in list(store.state_dist[i].items()):
            vecs, weights, _old_r = dist
            support = np.full(vecs.shape[0], int(h), dtype=np.int64)
            rvals = reducer.transform(support, vecs)
            store.state_dist[i][int(h)] = (vecs, weights, rvals)
            pos = store.position(i, int(h))
            store.r[i][pos] = float(np.dot(weights, rvals))
    return reducer
