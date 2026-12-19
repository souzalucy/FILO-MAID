from __future__ import annotations

import numpy as np

from filomaid.config import Config
from filomaid.ordinal import prepare_ordinal
from filomaid.store import SpeciesStore
from filomaid.synthetic import generate_dataset


def make_store(n=8, H=10, e=4, seed=3, core=3, density=0.4):
    supports, vectors = generate_dataset(
        n, H, e, density=density, core=core, seed=seed
    )
    store = SpeciesStore.from_lists(supports, vectors, H=H, e=e)
    return store, supports, vectors


def fresh_store(supports, vectors, H, e):
    return SpeciesStore.from_lists(
        [np.array(s, copy=True) for s in supports],
        [np.array(v, copy=True) for v in vectors],
        H=H,
        e=e,
    )


def prepare(store, cfg: Config):
    return prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)


def brute_ordinal_score(store, i, j, k, scorer):
    """Implementacao independente (conjuntos Python) do perfil ordinal."""
    ri = dict(zip(store.support[i].tolist(), store.r[i].tolist()))
    rj = dict(zip(store.support[j].tolist(), store.r[j].tolist()))
    rk = dict(zip(store.support[k].tolist(), store.r[k].tolist()))
    common = set(ri) & set(rj) & set(rk)
    if not common:
        return 0.0
    patterns = []
    for h in common:
        a, b, c = ri[h], rj[h], rk[h]
        patterns.append(
            (
                (a > b) - (a < b),
                (a > c) - (a < c),
                (b > c) - (b < c),
            )
        )
    strict = sum(1 for p in patterns if all(v != 0 for v in p))
    if scorer == "strict_fraction":
        return strict / len(patterns)
    from collections import Counter

    if strict == 0:
        return 0.0
    counts = Counter(p for p in patterns if all(v != 0 for v in p))
    return max(counts.values()) / len(patterns)
