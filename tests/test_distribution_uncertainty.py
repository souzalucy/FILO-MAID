from __future__ import annotations

import numpy as np
import pytest

from filomaid.config import Config
from filomaid.embeddings import (
    CallableEmbeddingProvider,
    HashingEmbeddingProvider,
    store_from_phrase_records,
)
from filomaid.fusion import fuse
from filomaid.metrics import (
    distribution_score_components,
    score_triples,
    score_triples_stats,
)
from filomaid.ordinal import prepare_ordinal
from filomaid.pairs import build_pair_table
from filomaid.sensitivity import (
    adjusted_rand_index,
    cluster_stability,
    coding_sensitivity,
    cophenetic_matrix,
)
from filomaid.store import SpeciesStore


def _provider_len():
    def fn(texts):
        return np.array(
            [[len(t), float(t.count("a")), 1.0] for t in texts],
            dtype=np.float64,
        )

    return CallableEmbeddingProvider(fn)


def _distribution_store():
    records = [
        ("A", 0, "a", 3),
        ("A", 0, "aaa", 1),
        ("A", 1, "bb"),
        ("B", 0, "aa"),
        ("B", 1, "bb"),
        ("C", 0, "aaaa"),
        ("C", 1, "bb"),
    ]
    return store_from_phrase_records(
        records, _provider_len(), polymorphism="distribution"
    )


def test_distribution_ingestion_with_weights():
    store, labels = _distribution_store()
    assert labels == {"A": 0, "B": 1, "C": 2}
    assert store.uncertain.tolist()[:3] == [True, False, False]
    vecs, weights, rvals = store.state_dist[0][0]
    assert vecs.shape == (2, 3)
    assert np.allclose(weights, [0.75, 0.25])
    assert rvals.shape == (2,)
    assert np.allclose(weights @ vecs, store.vectors[0][0])
    store.validate()


def test_prepare_ordinal_fills_state_r():
    store, _ = _distribution_store()
    cfg = Config(backend="numpy")
    reducer = prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    _vecs, weights, rvals = store.state_dist[0][0]
    assert np.all(np.isfinite(rvals))
    pos = store.position(0, 0)
    assert np.isclose(store.r[0][pos], float(np.dot(weights, rvals)))
    assert reducer is not None


def test_distribution_score_matches_explicit_state_expectation():
    store, _ = _distribution_store()
    cfg = Config(
        min_shared=2, min_pair_shared=2, pair_storage="dense", backend="numpy"
    )
    prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    table = build_pair_table(store, cfg)
    tri = np.array([[0, 1, 2]], dtype=np.int64)

    geo, ordinal = distribution_score_components(store, table, tri, cfg)
    expected = geo[0] + cfg.lam * ordinal[0]

    vecs, weights, rvals = store.state_dist[0][0]
    pos = store.position(0, 0)
    explicit_scores = []
    explicit_weights = []
    for s in range(vecs.shape[0]):
        supports = [store.support[i].copy() for i in range(3)]
        vectors = [store.vectors[i].copy() for i in range(3)]
        r_values = [store.r[i].copy() for i in range(3)]
        vectors[0][pos] = vecs[s]
        r_values[0][pos] = rvals[s]
        st_s = SpeciesStore.from_lists(supports, vectors, H=store.H, e=store.e)
        st_s.r = r_values
        table_s = build_pair_table(st_s, cfg)
        explicit_scores.append(float(score_triples(st_s, table_s, tri, cfg)[0]))
        explicit_weights.append(float(weights[s]))
        det_stats = score_triples_stats(st_s, table_s, tri, cfg)
        assert det_stats["score_var"][0] == 0.0
    explicit = sum(
        w * s for w, s in zip(explicit_weights, explicit_scores)
    )
    assert np.isclose(expected, explicit, rtol=1e-10, atol=1e-12)
    stats = score_triples_stats(store, table, tri, cfg)
    expected_var = sum(
        w * (s - explicit) ** 2 for w, s in zip(explicit_weights, explicit_scores)
    )
    assert np.isclose(stats["score_mean"][0], explicit, rtol=1e-10, atol=1e-12)
    assert np.isclose(stats["score_var"][0], expected_var, rtol=1e-8, atol=1e-10)
    assert np.isclose(stats["score_std"][0], np.sqrt(expected_var), rtol=1e-8, atol=1e-10)


def test_fusion_propagates_distribution():
    store, _ = _distribution_store()
    cfg = Config(
        min_shared=2,
        min_pair_shared=2,
        pair_storage="dense",
        backend="numpy",
    )
    reducer = prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    table = build_pair_table(store, cfg)
    a_vecs, a_weights, _ = store.state_dist[0][0]
    b_vec = store.vectors[1][store.position(1, 0)]
    c_vec = store.vectors[2][store.position(2, 0)]

    r = fuse(store, table, reducer, 0, 1, 2, cfg)
    assert store.uncertain[r]
    dist = store.state_dist[r][0]
    vecs, weights, rvals = dist
    expected_vecs = np.vstack(
        [(a_vecs[s] + b_vec + c_vec) / 3.0 for s in range(a_vecs.shape[0])]
    )
    assert np.allclose(vecs, expected_vecs)
    assert np.allclose(weights, a_weights)
    assert rvals.shape == (vecs.shape[0],)
    pos = store.position(r, 0)
    assert np.allclose(weights @ vecs, store.vectors[r][pos])
    store.validate()


def test_medoid_fusion_propagates_chosen_distribution():
    mapping = {
        "A0": np.array([1.0, 0.0]),
        "A1": np.array([-1.0, 0.0]),
        "B": np.array([0.0, 1.0]),
        "C": np.array([0.0, -1.0]),
    }

    def fn(texts):
        return np.vstack([mapping[t] for t in texts])

    provider = CallableEmbeddingProvider(fn)
    records = [
        ("A", 0, "A0"),
        ("A", 0, "A1"),
        ("B", 0, "B"),
        ("C", 0, "C"),
    ]
    store, _ = store_from_phrase_records(records, provider, polymorphism="distribution")
    cfg = Config(
        min_shared=1,
        min_pair_shared=1,
        fusion="medoid",
        pair_storage="dense",
        backend="numpy",
    )
    reducer = prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    table = build_pair_table(store, cfg)
    a_vecs, a_weights, _a_r = store.state_dist[0][0]
    r = fuse(store, table, reducer, 0, 1, 2, cfg)
    assert store.uncertain[r]
    vecs, weights, _r = store.state_dist[r][0]
    assert np.allclose(vecs, a_vecs)
    assert np.allclose(weights, a_weights)


def test_cophenetic_and_ari():
    history = [{"triple": [0, 1, 2], "new_id": 4}]
    mat = cophenetic_matrix(4, history)
    assert mat[0, 1] == 1.0 and mat[0, 2] == 1.0 and mat[1, 2] == 1.0
    assert mat[0, 3] == 2.0 and mat[1, 3] == 2.0
    assert adjusted_rand_index([0, 0, 1, 1], [1, 1, 0, 0]) == pytest.approx(1.0)
    assert adjusted_rand_index([0, 0, 1, 1], [0, 1, 0, 1]) == pytest.approx(-0.5)
    st = cluster_stability(4, history, history)
    assert st["cophenetic_pearson"] == pytest.approx(1.0)
    assert st["mean_ari_common_rounds"] == pytest.approx(1.0)


def test_coding_sensitivity_small():
    records = []
    for sp in range(6):
        for h in range(4):
            records.append((f"sp{sp}", h, f"sp{sp} h{h}"))
    records.append(("sp0", 0, "sp0 alt h0"))
    provider = HashingEmbeddingProvider(dim=8)
    cfg = Config(
        min_shared=3,
        min_pair_shared=3,
        pair_storage="dense",
        backend="numpy",
    )
    out = coding_sensitivity(
        records,
        provider,
        None,
        cfg,
        codings=("mean", "missing", "distribution"),
    )
    assert out["n_species"] == 6
    assert out["H"] == 4
    for coding in ("mean", "missing", "distribution"):
        assert "error" not in out["codings"][coding]
        assert out["codings"][coding]["rounds"] > 0
        for entry in out["codings"][coding]["history"]:
            assert "score_var" in entry and "score_std" in entry
            assert entry["score_var"] >= 0.0
    assert len(out["stability"]) == 3
    for pair in out["stability"]:
        assert -1.0 <= pair["cophenetic_pearson"] <= 1.0
        assert 0.0 <= pair["mean_ari_common_rounds"] <= 1.0
