from __future__ import annotations

import numpy as np

from filomaid.candidates import build_adjacency, enumerate_triples
from filomaid.config import Config
from filomaid.fusion import fuse
from filomaid.metrics import score_triples
from filomaid.pairs import build_pair_table

from _util import make_store, prepare


def test_centroid_fusion_union():
    supports = [
        np.array([0, 1]),
        np.array([0, 1, 2]),
        np.array([0, 2]),
    ]
    vectors = [
        np.array([[1.0, 0.0], [0.0, 1.0]]),
        np.array([[3.0, 0.0], [0.0, 3.0], [5.0, 5.0]]),
        np.array([[5.0, 0.0], [7.0, 7.0]]),
    ]
    from filomaid.store import SpeciesStore
    from filomaid.ordinal import prepare_ordinal

    store = SpeciesStore.from_lists(supports, vectors, H=3, e=2)
    cfg = Config(
        mask_policy="union",
        fusion="centroid",
        min_shared=1,
        min_pair_shared=1,
        pair_storage="dense",
    )
    reducer = prepare_ordinal(store, method="pca_axis", iters=3)
    table = build_pair_table(store, cfg)
    r = fuse(store, table, reducer, 0, 1, 2, cfg)
    assert store.support[r].tolist() == [0, 1, 2]
    expected = np.array([[3.0, 0.0], [0.0, 2.0], [6.0, 6.0]])
    assert np.allclose(store.vectors[r], expected)
    assert store.alive[0] == store.alive[1] == store.alive[2] == False
    assert store.alive[r]
    assert store.n_alive() == 1
    assert store.masks[r] == 0b111
    assert np.isclose(store.norms[r], float(np.sum(expected ** 2)))
    # r do representante e a transformacao do redutor
    assert np.allclose(store.r[r], reducer.transform(store.support[r], store.vectors[r]))


def test_intersection_mask_fusion():
    supports = [
        np.array([0, 1]),
        np.array([0, 1, 2]),
        np.array([0, 1, 2, 3]),
    ]
    vectors = [
        np.array([[1.0, 0.0], [0.0, 1.0]]),
        np.array([[3.0, 0.0], [0.0, 3.0], [5.0, 5.0]]),
        np.array([[5.0, 0.0], [7.0, 7.0], [9.0, 0.0], [2.0, 2.0]]),
    ]
    from filomaid.store import SpeciesStore
    from filomaid.ordinal import prepare_ordinal

    store = SpeciesStore.from_lists(supports, vectors, H=4, e=2)
    cfg = Config(
        mask_policy="intersection",
        fusion="centroid",
        min_shared=1,
        min_pair_shared=1,
        pair_storage="dense",
    )
    reducer = prepare_ordinal(store, method="centroid", iters=3)
    table = build_pair_table(store, cfg)
    r = fuse(store, table, reducer, 0, 1, 2, cfg)
    assert store.support[r].tolist() == [0, 1]
    expected = np.array([[3.0, 0.0], [7.0 / 3.0, 11.0 / 3.0]])
    assert np.allclose(store.vectors[r], expected)
    assert store.masks[r] == 0b11


def test_medoid_fusion():
    from filomaid.store import SpeciesStore
    from filomaid.ordinal import prepare_ordinal

    supports = [np.array([0]), np.array([0]), np.array([0])]
    vectors = [
        np.array([[0.0, 0.0]]),
        np.array([[1.0, 0.0]]),
        np.array([[10.0, 0.0]]),
    ]
    store = SpeciesStore.from_lists(supports, vectors, H=1, e=2)
    cfg = Config(
        mask_policy="union",
        fusion="medoid",
        min_shared=1,
        min_pair_shared=1,
        pair_storage="dense",
    )
    reducer = prepare_ordinal(store, method="centroid", iters=2)
    table = build_pair_table(store, cfg)
    r = fuse(store, table, reducer, 0, 1, 2, cfg)
    # distancias: 0-1=1, 0-2=10, 1-2=9 -> medoide = 1
    assert np.allclose(store.vectors[r], np.array([[1.0, 0.0]]))


def test_fuse_updates_pair_table_for_new_species():
    store, _, _ = make_store(n=5, H=8, e=3, seed=21, core=3, density=0.5)
    cfg = Config(min_shared=3, min_pair_shared=3, pair_storage="dense")
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    assert len(tri) > 0
    a, b, c = map(int, tri[0])
    r = fuse(store, table, prepare(store, cfg), a, b, c, cfg)
    for j in store.alive_ids():
        j = int(j)
        if j == r:
            continue
        common = np.intersect1d(store.support[r], store.support[j], assume_unique=True)
        count, inner = table.get(r, j)
        assert count == int(common.size)
        # inner pela definicao
        common, ia, ib = np.intersect1d(
            store.support[r], store.support[j], assume_unique=True, return_indices=True
        )
        expected = float(np.einsum("ij,ij->", store.vectors[r][ia], store.vectors[j][ib]))
        assert np.isclose(inner, expected, rtol=1e-10, atol=1e-12)


def test_scores_stable_for_untouched_alive_species():
    store, _, _ = make_store(n=6, H=8, e=3, seed=22, core=3, density=0.5)
    cfg = Config(min_shared=3, min_pair_shared=3, pair_storage="dense")
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    last = tri[-1]
    s_before = score_triples(store, table, last[None, :], cfg)[0]
    a, b, c = map(int, tri[0])
    fuse(store, table, prepare(store, cfg), a, b, c, cfg)
    if not (store.alive[last[0]] and store.alive[last[1]] and store.alive[last[2]]):
        # escolha outra tripla viva
        tri2 = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
        if len(tri2) == 0:
            return
        last = tri2[0]
        s_before = score_triples(store, table, last[None, :], cfg)[0]
    # reconstroi a tabela do zero para comparar
    fresh_table = build_pair_table(store, cfg)
    s_after = score_triples(store, fresh_table, last[None, :], cfg)[0]
    assert np.isclose(s_before, s_after, rtol=1e-10, atol=1e-12)
