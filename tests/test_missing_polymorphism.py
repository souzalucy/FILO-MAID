from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from filomaid.config import Config
from filomaid.embeddings import CallableEmbeddingProvider, store_from_phrase_records
from filomaid.metrics import support_overlap_scores, score_triples
from filomaid.numba_backend import numba_available
from filomaid.search import Pipeline
from filomaid.synthetic import generate_dataset
from filomaid.store import SpeciesStore

from _util import fresh_store, prepare


def _provider():
    def fn(texts):
        return np.array(
            [[len(t), float(t.count("a")), 1.0] for t in texts], dtype=np.float64
        )

    return CallableEmbeddingProvider(fn)


def _records():
    return [
        ("spA", 0, "a"),
        ("spA", 0, "aaa"),
        ("spA", 1, "b"),
        ("spB", 0, "zz"),
    ]


def test_polymorphism_mean_creates_intermediate_vector():
    store, labels = store_from_phrase_records(
        _records(), _provider(), polymorphism="mean"
    )
    assert labels == {"spA": 0, "spB": 1}
    assert store.support[0].tolist() == [0, 1]
    # media de [1,1,1] ("a") e [3,3,1] ("aaa") = [2,2,1]
    assert np.allclose(store.vectors[0][0], [2.0, 2.0, 1.0])
    assert np.allclose(store.vectors[0][1], [1.0, 0.0, 1.0])
    assert np.allclose(store.vectors[1][0], [2.0, 0.0, 1.0])
    store.validate()


def test_polymorphism_missing_and_error():
    records = _records()
    store, _ = store_from_phrase_records(
        records, _provider(), polymorphism="missing"
    )
    assert store.support[0].tolist() == [1]
    assert store.support[1].tolist() == [0]
    with pytest.raises(ValueError):
        store_from_phrase_records(records, _provider(), polymorphism="error")


def _missing_store() -> SpeciesStore:
    supports = [
        np.array([0, 1, 2]),
        np.array([0, 1, 3]),
        np.array([0, 1]),
    ]
    rng = np.random.default_rng(0)
    vectors = [rng.normal(size=(len(s), 2)) for s in supports]
    return SpeciesStore.from_lists(supports, vectors, H=4, e=2)


def test_support_overlap_modes_hand_computed():
    store = _missing_store()
    tri = np.array([[0, 1, 2]], dtype=np.int64)
    cfg = Config(min_shared=2, min_pair_shared=2, backend="numpy")
    pair_mean = support_overlap_scores(store, tri, cfg)[0]
    assert pair_mean == pytest.approx((0.5 + 2.0 / 3.0 + 2.0 / 3.0) / 3.0)
    cfg3 = replace(cfg, overlap_mode="triple_jaccard")
    assert support_overlap_scores(store, tri, cfg3)[0] == pytest.approx(2.0 / 4.0)


def test_missing_penalty_and_min_overlap():
    store = _missing_store()
    cfg = Config(
        min_shared=2,
        min_pair_shared=2,
        backend="numpy",
        pair_storage="dense",
    )
    prepare(store, cfg)
    from filomaid.pairs import build_pair_table

    table = build_pair_table(store, cfg)
    tri = np.array([[0, 1, 2]], dtype=np.int64)
    base = score_triples(store, table, tri, cfg)
    overlap = support_overlap_scores(store, tri, cfg)[0]

    pen_cfg = replace(cfg, missing_policy="penalize", missing_penalty=0.7)
    penalized = score_triples(store, table, tri, pen_cfg)
    assert penalized[0] == pytest.approx(base[0] - 0.7 * (1.0 - overlap))

    filt_cfg = replace(cfg, min_overlap=0.7)
    filtered = score_triples(store, table, tri, filt_cfg)
    assert np.isneginf(filtered[0])

    pass_cfg = replace(cfg, min_overlap=0.5)
    passed = score_triples(store, table, tri, pass_cfg)
    assert np.isclose(passed[0], base[0])


def test_pipeline_min_overlap_filters():
    supports = [
        np.array([0, 1, 2]),
        np.array([0, 1, 2]),
        np.array([0, 1, 2]),
        np.array([0, 1, 2, 3]),
    ]
    rng = np.random.default_rng(1)
    vectors = [rng.normal(size=(len(s), 2)) for s in supports]
    store = SpeciesStore.from_lists(supports, vectors, H=4, e=2)
    cfg = Config(
        min_shared=3,
        min_pair_shared=3,
        min_overlap=1.0,
        backend="numpy",
        pair_storage="dense",
    )
    reducer = prepare(store, cfg)
    result = Pipeline(store, reducer, cfg).run()
    assert [e["triple"] for e in result.history] == [[0, 1, 2]]
    assert result.stopped == "alive<3"
    assert result.stats["n_rejected_overlap"] > 0


@pytest.mark.skipif(not numba_available(), reason="numba indisponivel")
def test_numba_and_numpy_agree_with_missing_penalty():
    supports, vectors = generate_dataset(
        8, 10, 4, density=0.4, core=3, seed=11
    )
    base = Config(
        backend="numpy",
        pair_storage="dense",
        min_shared=3,
        min_pair_shared=3,
        missing_policy="penalize",
        missing_penalty=0.6,
        overlap_mode="pair_jaccard_mean",
        ordinal_scorer="dominance",
        lam=0.3,
    )
    cfg_nb = replace(base, backend="numba")

    st_np = fresh_store(supports, vectors, H=10, e=4)
    res_np = Pipeline(st_np, prepare(st_np, base), base).run()
    st_nb = fresh_store(supports, vectors, H=10, e=4)
    res_nb = Pipeline(st_nb, prepare(st_nb, cfg_nb), cfg_nb).run()

    assert [e["triple"] for e in res_np.history] == [
        e["triple"] for e in res_nb.history
    ]
    assert [e["new_id"] for e in res_np.history] == [
        e["new_id"] for e in res_nb.history
    ]
    for a, b in zip(res_np.history, res_nb.history):
        assert np.isclose(a["score"], b["score"], rtol=1e-10, atol=1e-12)

