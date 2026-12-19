from __future__ import annotations

import json
import csv
import shutil
import uuid
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from filomaid.candidates import build_adjacency, enumerate_triples
from filomaid.cli import main
from filomaid.config import Config
from filomaid.embeddings import (
    CallableEmbeddingProvider,
    HashingEmbeddingProvider,
    store_from_phrase_records,
)
from filomaid.metrics import ordinal_scores
from filomaid.numba_backend import NumbaOrdinal, NumbaTriangles, numba_available
from filomaid.pairs import build_pair_table
from filomaid.search import Pipeline
from filomaid.sensitivity import grid_from_lists, sensitivity_grid
from filomaid.synthetic import generate_dataset

from _util import fresh_store, make_store, prepare

requires_numba = pytest.mark.skipif(not numba_available(), reason="numba indisponivel")


@requires_numba
def test_numba_ordinal_matches_numpy():
    store, _, _ = make_store(n=7, H=10, e=4, seed=13, core=3, density=0.4)
    cfg = Config(min_shared=3, min_pair_shared=3, pair_storage="dense", backend="numpy")
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    tri = enumerate_triples(store, build_adjacency(store, table, cfg), cfg)
    assert len(tri) > 0
    backend = NumbaOrdinal(store)
    for scorer in ("strict_fraction", "dominance"):
        expected = ordinal_scores(
            store, tri, replace(cfg, ordinal_scorer=scorer)
        )
        got = backend.scores(tri, scorer)
        assert np.allclose(got, expected, rtol=1e-12, atol=1e-12)


@requires_numba
def test_numba_triangles_match_python():
    store, _, _ = make_store(n=8, H=10, e=4, seed=11, core=3, density=0.4)
    cfg = Config(min_shared=3, min_pair_shared=3, pair_storage="dense", backend="numpy")
    prepare(store, cfg)
    table = build_pair_table(store, cfg)
    adj = build_adjacency(store, table, cfg)
    expected = enumerate_triples(store, adj, cfg)
    backend = NumbaTriangles(store, adj, cfg)
    got = backend.triples_all(store, cfg)
    assert {tuple(map(int, t)) for t in got.tolist()} == {
        tuple(map(int, t)) for t in expected.tolist()
    }


@requires_numba
def test_numba_and_numpy_backends_agree():
    store, supports, vectors = make_store(
        n=8, H=10, e=4, seed=17, core=3, density=0.4
    )
    base = Config(
        backend="numpy",
        pair_storage="dense",
        min_shared=3,
        min_pair_shared=3,
        ordinal_scorer="dominance",
        lam=0.4,
    )
    cfg_np = base
    cfg_nb = replace(base, backend="numba")

    st_np = fresh_store(supports, vectors, H=10, e=4)
    r_np = prepare(st_np, cfg_np)
    res_np = Pipeline(st_np, r_np, cfg_np).run()

    st_nb = fresh_store(supports, vectors, H=10, e=4)
    r_nb = prepare(st_nb, cfg_nb)
    res_nb = Pipeline(st_nb, r_nb, cfg_nb).run()

    assert res_np.stats["ordinal_backend"] == "numpy"
    assert res_nb.stats["ordinal_backend"] == "numba"
    assert [e["triple"] for e in res_np.history] == [
        e["triple"] for e in res_nb.history
    ]
    assert [e["new_id"] for e in res_np.history] == [
        e["new_id"] for e in res_nb.history
    ]
    for a, b in zip(res_np.history, res_nb.history):
        assert np.isclose(a["score"], b["score"], rtol=1e-10, atol=1e-12)


def test_hashing_provider_is_deterministic_and_normalized():
    provider = HashingEmbeddingProvider(dim=16)
    texts = ["alpha beta", "", "Gamma delta"]
    a = provider.embed(texts)
    b = provider.embed(texts)
    assert a.shape == (3, 16)
    assert np.allclose(a, b)
    assert np.linalg.norm(a[0]) == pytest.approx(1.0)
    assert np.all(a[1] == 0.0)


def test_callable_provider_and_phrase_records():
    def fn(texts):
        return np.array(
            [[len(t), float(t.count("a")), 1.0] for t in texts], dtype=np.float64
        )

    provider = CallableEmbeddingProvider(fn)
    records = [
        ("spB", 1, "x y"),
        ("spA", 2, "aaa"),
        ("spA", 0, "a"),
        ("spB", 0, "zz"),
    ]
    store, labels = store_from_phrase_records(records, provider)
    assert labels == {"spB": 0, "spA": 1}
    assert store.H == 3
    assert store.e == 3
    assert store.support[0].tolist() == [0, 1]
    assert store.support[1].tolist() == [0, 2]
    # spA: h=0 "a" -> [1,1,1]; h=2 "aaa" -> [3,3,1]
    assert np.allclose(store.vectors[1][0], [1.0, 1.0, 1.0])
    assert np.allclose(store.vectors[1][1], [3.0, 3.0, 1.0])
    # spB: h=0 "zz" -> [2,0,1]; h=1 "x y" -> [3,0,1] (sem 'a')
    assert np.allclose(store.vectors[0][0], [2.0, 0.0, 1.0])
    assert np.allclose(store.vectors[0][1], [3.0, 0.0, 1.0])


def test_sensitivity_grid():
    supports, vectors = generate_dataset(6, 8, 3, density=0.5, core=3, seed=5)
    base = Config(
        backend="numpy", pair_storage="dense", min_shared=3, min_pair_shared=3
    )
    grid = grid_from_lists(
        lambdas=[0.0, 0.5],
        taus=[3],
        reducers=["pca_axis"],
        scorers=["strict_fraction"],
        masks=["union"],
        fusions=["centroid"],
    )
    out = sensitivity_grid(supports, vectors, 8, 3, base, grid)
    assert out["baseline"]["summary"]["rounds"] > 0
    assert len(out["variants"]) == 2
    for variant in out["variants"]:
        assert variant["error"] is None
        comp = variant["comparison"]
        assert 0.0 <= comp["agreement_rounds"] <= 1.0
        assert 0.0 <= comp["triple_set_jaccard"] <= 1.0


def test_cli_sensitivity_prints_json(capsys):
    code = main(
        [
            "sensitivity",
            "--n", "6",
            "--H", "8",
            "--e", "3",
            "--density", "0.5",
            "--core", "3",
            "--lams", "0.0,0.5",
            "--tau-values", "3",
            "--reducers", "pca_axis",
            "--scorers", "strict_fraction",
            "--masks", "union",
            "--fusions", "centroid",
            "--pair-storage", "dense",
            "--backend", "numpy",
            "--seed", "5",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["input"] == {"n": 6, "H": 8, "e": 3}
    assert len(payload["sensitivity"]["variants"]) == 2


def test_cli_run_with_phrase_csv(tmp_path=None):
    tmp = Path.cwd() / f"FILO MAID-test-{uuid.uuid4().hex}"
    tmp.mkdir()
    try:
        csvpath = tmp / "phrases.csv"
        with open(csvpath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["species", "homologue", "phrase"])
            for sp in range(6):
                for h in range(3):
                    writer.writerow(
                        [f"sp{sp}", h, f"species {sp} homologue {h} token{sp}_{h}"]
                    )
                for h in range(3, 8):
                    if (sp + h) % 2 == 0:
                        writer.writerow([f"sp{sp}", h, f"extra {sp} {h}"])
        out = tmp / "out.json"
        code = main(
            [
                "run",
                "--phrase-csv", str(csvpath),
                "--embed-dim", "16",
                "--min-shared", "3",
                "--min-pair-shared", "3",
                "--pair-storage", "dense",
                "--backend", "numpy",
                "--seed", "1",
                "--out", str(out),
                "--quiet",
            ]
        )
        assert code == 0
        payload = json.loads(out.read_text(encoding="utf-8"))
        assert payload["input"]["species_labels"]["sp0"] == 0
        assert payload["input"]["H"] == 8
        assert "history" in payload["result"]
        assert payload["result"]["stats"]["ordinal_backend"] == "numpy"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
