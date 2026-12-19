from __future__ import annotations

import numpy as np
import pytest

from filomaid.patterns import (
    N_PATTERNS,
    PATTERN_TABLE,
    STRICT_IDS,
    pattern_ids,
    score_from_counts,
)
from filomaid.store import mask_from_support

from _util import make_store


def test_pattern_tables():
    assert PATTERN_TABLE.shape == (27,)
    assert len(STRICT_IDS) == 6
    valid = set(PATTERN_TABLE.tolist())
    assert -1 in valid
    assert len(valid - {-1}) == N_PATTERNS


def test_strict_fraction_and_dominance():
    counts = np.zeros(N_PATTERNS, dtype=np.int64)
    counts[STRICT_IDS[0]] = 3
    counts[STRICT_IDS[1]] = 1
    assert score_from_counts(counts, "strict_fraction") == pytest.approx(1.0)
    assert score_from_counts(counts, "dominance") == pytest.approx(0.75)
    counts2 = np.zeros(N_PATTERNS, dtype=np.int64)
    assert score_from_counts(counts2, "strict_fraction") == 0.0
    counts3 = np.zeros(N_PATTERNS, dtype=np.int64)
    # padrao tudo igual: codigo de sinais (0,0,0) = 13
    counts3[PATTERN_TABLE[13]] = 5
    assert score_from_counts(counts3, "strict_fraction") == 0.0


def test_pattern_ids_are_symmetric_in_distinct_case():
    ra = np.array([0.1, 0.3, 0.2])
    rb = np.array([0.3, 0.2, 0.1])
    rc = np.array([0.2, 0.1, 0.3])
    ids = pattern_ids(ra, rb, rc)
    assert ids.shape == (3,)
    assert np.all(ids >= 0)
    # permutar os argumentos nao altera os escores simetricos
    ids2 = pattern_ids(rb, ra, rc)
    from filomaid.patterns import counts_from_patterns

    for scorer in ("strict_fraction", "dominance"):
        assert score_from_counts(
            counts_from_patterns(ids), scorer
        ) == pytest.approx(score_from_counts(counts_from_patterns(ids2), scorer))


def test_store_invariants_and_masks():
    store, supports, _ = make_store()
    store.validate()
    for i in np.flatnonzero(store.alive):
        i = int(i)
        assert store.masks[i] == mask_from_support(store.support[i], store.H)
        expected = sum(1 << int(h) for h in store.support[i])
        assert store.masks[i] == expected
        assert store.r[i].shape == store.support[i].shape


def test_store_add_species_capacity_and_validation():
    store, _, _ = make_store(n=3, H=6, e=3, seed=1)
    store.validate()
    store.deactivate(0)
    store.validate()
    assert store.n_alive() == 2
    assert not store.alive[0]
