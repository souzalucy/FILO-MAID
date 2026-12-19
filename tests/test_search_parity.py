from __future__ import annotations

import numpy as np
import pytest

from filomaid.candidates import build_adjacency, enumerate_triples
from filomaid.config import Config
from filomaid.fusion import fuse
from filomaid.metrics import score_triples, tie_key
from filomaid.pairs import build_pair_table
from filomaid.search import Pipeline

from _util import fresh_store, make_store, prepare


def naive_run(store, reducer, cfg, max_rounds=None):
    """Recalcula tudo (tabela de pares, candidatas e scores) a cada rodada."""
    history = []
    rounds = 0
    while store.n_alive() >= 3:
        if max_rounds is not None and rounds >= max_rounds:
            break
        table = build_pair_table(store, cfg)
        adj = build_adjacency(store, table, cfg)
        tri = enumerate_triples(store, adj, cfg)
        if len(tri) == 0:
            break
        scores = score_triples(store, table, tri, cfg)
        best = min(
            range(len(tri)),
            key=lambda t: tie_key(float(scores[t]), *map(int, tri[t])),
        )
        a, b, c = map(int, tri[best])
        r = fuse(store, table, reducer, a, b, c, cfg)
        history.append(
            {
                "round": rounds + 1,
                "triple": [a, b, c],
                "new_id": int(r),
                "score": float(scores[best]),
            }
        )
        rounds += 1
    return history, [int(x) for x in store.alive_ids()]


@pytest.mark.parametrize("storage", ["dense", "sparse"])
@pytest.mark.parametrize("mask_policy", ["union", "intersection"])
@pytest.mark.parametrize("fusion", ["centroid", "medoid"])
def test_incremental_matches_naive(storage, mask_policy, fusion):
    store, supports, vectors = make_store(
        n=8, H=10, e=4, seed=7, core=3, density=0.4
    )
    cfg = Config(
        pair_storage=storage,
        mask_policy=mask_policy,
        fusion=fusion,
        min_shared=3,
        min_pair_shared=3,
        ordinal_scorer="dominance",
        lam=0.3,
    )
    prepared = prepare(store, cfg)
    naive_hist, naive_alive = naive_run(store, prepared, cfg)

    store2 = fresh_store(supports, vectors, H=10, e=4)
    reducer2 = prepare(store2, cfg)
    pipeline = Pipeline(store2, reducer2, cfg)
    result = pipeline.run()

    assert result.stopped == "alive<3"
    assert result.alive == naive_alive
    assert [e["round"] for e in result.history] == [e["round"] for e in naive_hist]
    assert [e["triple"] for e in result.history] == [e["triple"] for e in naive_hist]
    assert [e["new_id"] for e in result.history] == [e["new_id"] for e in naive_hist]
    for got, expected in zip(result.history, naive_hist):
        assert np.isclose(got["score"], expected["score"], rtol=1e-10, atol=1e-12)
    store2.validate()


@pytest.mark.parametrize("storage", ["dense", "sparse"])
def test_initial_heap_contains_best_candidate(storage):
    store, _, _ = make_store(n=7, H=9, e=3, seed=31, core=3, density=0.4)
    cfg = Config(
        pair_storage=storage,
        min_shared=3,
        min_pair_shared=3,
        ordinal_scorer="strict_fraction",
        lam=0.5,
    )
    reducer = prepare(store, cfg)
    pipeline = Pipeline(store, reducer, cfg)
    table = pipeline.table
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    scores = score_triples(store, table, tri, cfg)
    best_idx = min(range(len(tri)), key=lambda t: tie_key(float(scores[t]), *map(int, tri[t])))
    popped = pipeline._pop_valid()
    assert popped is not None
    a, b, c, score = popped
    assert (a, b, c) == tuple(map(int, tri[best_idx]))
    assert np.isclose(score, scores[best_idx], rtol=1e-10, atol=1e-12)


def test_max_rounds_and_no_candidates_stop_reasons():
    store, _, _ = make_store(n=8, H=9, e=3, seed=32, core=3, density=0.4)
    cfg = Config(pair_storage="dense", min_shared=3, min_pair_shared=3)
    reducer = prepare(store, cfg)
    res = Pipeline(store, reducer, cfg).run(max_rounds=1)
    assert res.stopped == "max_rounds"
    assert len(res.history) == 1

    # min_shared alto demais -> nenhuma candidata
    store2, _, _ = make_store(n=6, H=4, e=2, seed=33, core=1, density=0.0)
    cfg2 = Config(pair_storage="dense", min_shared=4, min_pair_shared=4)
    # so 1 homologo compartilhado; nao ha triplas validas
    reducer2 = prepare(store2, cfg2)
    res2 = Pipeline(store2, reducer2, cfg2).run()
    assert res2.stopped == "no_candidates"
    assert res2.history == []
