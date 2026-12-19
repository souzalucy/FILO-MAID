from __future__ import annotations

import itertools

import numpy as np
import pytest

from filomaid.candidates import build_adjacency, enumerate_triples
from filomaid.config import Config
from filomaid.metrics import geo_scores, ordinal_counts, ordinal_scores, score_triples
from filomaid.pairs import build_pair_table

from _util import brute_ordinal_score, make_store, prepare


def _brute_triples(store, cfg):
    out = []
    for i, j, k in itertools.combinations(store.alive_ids().tolist(), 3):
        if (store.masks[i] & store.masks[j] & store.masks[k]).bit_count() < cfg.min_shared:
            continue
        ok = True
        for a, b in ((i, j), (i, k), (j, k)):
            if (store.masks[a] & store.masks[b]).bit_count() < cfg.min_pair_shared:
                ok = False
                break
        if ok:
            out.append((i, j, k))
    return set(out)


def _naive_inner(store, i, j):
    common, ia, ib = np.intersect1d(
        store.support[i], store.support[j], assume_unique=True, return_indices=True
    )
    return float(np.einsum("ij,ij->", store.vectors[i][ia], store.vectors[j][ib]))


@pytest.mark.parametrize("storage", ["dense", "sparse"])
def test_candidates_match_bruteforce(storage):
    store, _, _ = make_store(n=8, H=10, e=4, seed=11, core=3, density=0.4)
    cfg = Config(pair_storage=storage, min_shared=3, min_pair_shared=3)
    table = build_pair_table(store, cfg)
    adj = build_adjacency(store, table, cfg)
    tri = enumerate_triples(store, adj, cfg)
    got = {tuple(map(int, t)) for t in tri}
    assert got == _brute_triples(store, cfg)


@pytest.mark.parametrize("storage", ["dense", "sparse"])
def test_geo_matches_direct_determinant(storage):
    store, _, _ = make_store(n=7, H=10, e=4, seed=12, core=3, density=0.4)
    cfg = Config(
        pair_storage=storage,
        min_shared=3,
        min_pair_shared=3,
        geo_score="log_volume",
        geo_eps=1e-12,
    )
    reducer = prepare(store, cfg)
    assert reducer is not None
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    if len(tri) == 0:
        pytest.skip("sem triplas candidatas")
    scores = geo_scores(store, table, tri, cfg)
    for t, s in zip(tri, scores):
        i, j, k = map(int, t)
        m00 = store.norms[i]
        m11 = store.norms[j]
        m22 = store.norms[k]
        m01 = _naive_inner(store, i, j)
        m02 = _naive_inner(store, i, k)
        m12 = _naive_inner(store, j, k)
        M = np.array([[m00, m01, m02], [m01, m11, m12], [m02, m12, m22]])
        det = float(np.linalg.det(M))
        expected = 0.5 * np.log(max(det, 1e-12))
        assert np.isclose(s, expected, rtol=1e-8, atol=1e-9)


@pytest.mark.parametrize("storage", ["dense", "sparse"])
def test_ordinal_counts_and_scores_match_bruteforce(storage):
    store, _, _ = make_store(n=7, H=10, e=4, seed=13, core=3, density=0.4)
    cfg = Config(pair_storage=storage, min_shared=3, min_pair_shared=3)
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    if len(tri) == 0:
        pytest.skip("sem triplas candidatas")
    for scorer in ("strict_fraction", "dominance"):
        cfg_s = Config(pair_storage=storage, min_shared=3, min_pair_shared=3, ordinal_scorer=scorer)
        scores = ordinal_scores(store, tri, cfg_s)
        for t, s in zip(tri, scores):
            i, j, k = map(int, t)
            counts, total = ordinal_counts(store, i, j, k)
            assert total == counts.sum()
            assert total == int((store.masks[i] & store.masks[j] & store.masks[k]).bit_count())
            expected = brute_ordinal_score(store, i, j, k, scorer)
            assert np.isclose(s, expected, atol=1e-12)


def test_clean_triples_scores_are_finite():
    store, _, _ = make_store(n=7, H=10, e=4, seed=14, core=3, density=0.4)
    cfg = Config(pair_storage="dense", min_shared=3, min_pair_shared=3)
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    if len(tri):
        scores = score_triples(store, table, tri, cfg)
        assert np.all(np.isfinite(scores))


def test_empty_metric_calls():
    store, _, _ = make_store(n=3, H=5, e=2, seed=4, core=1, density=0.5)
    cfg = Config()
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    empty = np.empty((0, 3), dtype=np.int64)
    assert geo_scores(store, table, empty, cfg).size == 0
    assert ordinal_scores(store, empty, cfg).size == 0
    assert score_triples(store, table, empty, cfg).size == 0
