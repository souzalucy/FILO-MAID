from __future__ import annotations

import json
import shutil
import uuid
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from filomaid.cli import main
from filomaid.config import Config
from filomaid.io import store_from_npz
from filomaid.sizing import capacity_for, choose_pair_storage, plan_sizes
from filomaid.store import SpeciesStore


@contextmanager
def _workspace_tmp():
    path = Path.cwd() / f"FILO MAID-test-{uuid.uuid4().hex}"
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def test_capacity_for():
    assert capacity_for(1) == 1 + 0 + 1
    assert capacity_for(2) == 2 + 0 + 1
    assert capacity_for(5) == 5 + 2 + 1
    # numero maximo de fusões e (n-1)//2, logo ids necessarios = n + (n-1)//2
    for n in range(1, 50):
        assert capacity_for(n) >= n + (n - 1) // 2


def test_pair_storage_auto_and_forced():
    small = Config(memory_budget_mb=1024.0)
    assert choose_pair_storage(100, small) == "dense"
    tiny_budget = Config(memory_budget_mb=1.0)
    assert choose_pair_storage(1500, tiny_budget) == "sparse"
    forced = Config(memory_budget_mb=0.001, pair_storage="dense")
    assert choose_pair_storage(1500, forced) == "dense"


def test_plan_sizes_consistency():
    cfg = Config(memory_budget_mb=1024.0)
    plan = plan_sizes(10, H=100, e=8, cfg=cfg, components=500)
    assert plan.capacity == capacity_for(10)
    assert plan.vector_bytes == 500 * 8 * 8
    assert plan.mask_bytes == 10 * ((100 + 7) // 8)
    assert plan.dense_pair_bytes == plan.capacity ** 2 * 12
    assert plan.pair_storage in ("dense", "sparse")


def test_npz_roundtrip():
    supports = [np.array([0, 2]), np.array([1, 2, 3])]
    vectors = [np.ones((2, 2)), np.full((3, 2), 2.0)]
    H, e = 4, 2
    offsets = np.array([0, 2, 5], dtype=np.int64)
    homol = np.concatenate(supports)
    X = np.concatenate(vectors, axis=0)
    with _workspace_tmp() as tmp:
        path = tmp / "data.npz"
        np.savez(path, offsets=offsets, homol=homol, X=X, H=H)
        store = store_from_npz(path)
        assert store.H == H
        assert store.e == e
        assert store.capacity >= 2
        assert store.support[0].tolist() == [0, 2]
        assert store.support[1].tolist() == [1, 2, 3]
        assert np.allclose(store.vectors[1], np.full((3, 2), 2.0))


def test_cli_run_writes_json(capsys):
    with _workspace_tmp() as tmp:
        out = tmp / "out.json"
        code = main(
            [
                "run",
                "--n", "6",
                "--H", "8",
                "--e", "3",
                "--density", "0.5",
                "--core", "3",
                "--min-shared", "3",
                "--min-pair-shared", "3",
                "--pair-storage", "dense",
                "--seed", "1",
                "--out", str(out),
                "--quiet",
            ]
        )
        assert code == 0
        assert out.exists()
        payload = json.loads(out.read_text(encoding="utf-8"))
        assert payload["input"]["n"] == 6
        assert payload["input"]["H"] == 8
        assert payload["input"]["e"] == 3
        assert "history" in payload["result"]
        assert payload["result"]["stats"]["pair_storage"] == "dense"


def test_cli_sizes_prints_plan(capsys):
    code = main(
        [
            "sizes",
            "--n", "100",
            "--H", "50",
            "--e", "8",
            "--components", "1000",
            "--memory-budget-mb", "0.2",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["n"] == 100
    assert payload["components"] == 1000
    assert payload["pair_storage"] == "sparse"
