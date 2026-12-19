from __future__ import annotations

import numpy as np

from filomaid.config import Config
from filomaid.pairs import build_pair_table

from _util import make_store


def _brute_pair(store, i, j):
    common, ia, ib = np.intersect1d(
        store.support[i], store.support[j], assume_unique=True, return_indices=True
    )
    inner = float(np.einsum("ij,ij->", store.vectors[i][ia], store.vectors[j][ib]))
    return int(common.size), inner


def test_pair_tables_match_bruteforce():
    store, _, _ = make_store(n=7, H=10, e=3, seed=5, core=2, density=0.5)
    for storage in ("dense", "sparse"):
        cfg = Config(pair_storage=storage, min_shared=2, min_pair_shared=2)
        table = build_pair_table(store, cfg)
        assert table.kind == storage
        alive = store.alive_ids()
        for a in range(len(alive)):
            for b in range(a + 1, len(alive)):
                i, j = int(alive[a]), int(alive[b])
                count, inner = _brute_pair(store, i, j)
                got_count, got_inner = table.get(i, j)
                assert got_count == count
                assert np.isclose(got_inner, np.float64(inner), rtol=1e-10, atol=1e-12)
                # simetria
                assert table.get(j, i)[0] == got_count
                assert np.isclose(table.get(j, i)[1], got_inner)


def test_pair_inner_batch_matches_scalar():
    store, _, _ = make_store(n=6, H=9, e=3, seed=2, core=2, density=0.5)
    cfg = Config(pair_storage="dense", min_shared=2, min_pair_shared=2)
    for storage in ("dense", "sparse"):
        cfg = Config(pair_storage=storage, min_shared=2, min_pair_shared=2)
        table = build_pair_table(store, cfg)
        alive = store.alive_ids()
        i = np.repeat(alive[:3], 2)
        j = np.array([alive[1], alive[2], alive[0], alive[2], alive[0], alive[1]])
        batch = table.inner_batch(i, j)
        for k in range(len(i)):
            assert np.isclose(batch[k], table.get(int(i[k]), int(j[k]))[1])
