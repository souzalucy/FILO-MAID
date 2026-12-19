"""Padroes ordinais fracos de uma tripla (ordens de 3 elementos).

Sao 13 ordenamentos fracos: 6 estritos (sem empates), 6 com exatamente um
empate e 1 com os tres valores iguais. O codigo do padrao e derivado dos
sinais de (ra-rb, ra-rc, rb-rc), tres comparacoes por homologo.
"""
from __future__ import annotations

import numpy as np

N_PATTERNS = 13


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _build_tables() -> tuple[np.ndarray, np.ndarray]:
    signatures: set[tuple[int, int, int]] = set()
    for a in range(3):
        for b in range(3):
            for c in range(3):
                signatures.add((_sign(a - b), _sign(a - c), _sign(b - c)))

    ordered = sorted(signatures)
    if len(ordered) != N_PATTERNS:  # pragma: no cover - invariante matematico
        raise RuntimeError(f"esperados {N_PATTERNS} padroes, obtidos {len(ordered)}")

    sig_to_id = {sig: idx for idx, sig in enumerate(ordered)}
    table = np.full(27, -1, dtype=np.int8)
    for a in range(3):
        for b in range(3):
            for c in range(3):
                sig = (_sign(a - b), _sign(a - c), _sign(b - c))
                code = (_sign(a - b) + 1) * 9 + (_sign(a - c) + 1) * 3 + (_sign(b - c) + 1)
                table[code] = sig_to_id[sig]

    strict = np.array(
        [idx for idx, sig in enumerate(ordered) if all(v != 0 for v in sig)],
        dtype=np.int64,
    )
    return table, strict


PATTERN_TABLE, STRICT_IDS = _build_tables()
# Codigo 13 = sinais (0, 0, 0): todos os tres valores iguais.
EQUAL_ID = int(PATTERN_TABLE[13])


def pattern_ids(ra: np.ndarray, rb: np.ndarray, rc: np.ndarray) -> np.ndarray:
    """Ids dos padroes ordinais, um por homologo (componente-wise)."""
    sa = (ra > rb).astype(np.int64) - (ra < rb).astype(np.int64) + 1
    sb = (ra > rc).astype(np.int64) - (ra < rc).astype(np.int64) + 1
    sc = (rb > rc).astype(np.int64) - (rb < rc).astype(np.int64) + 1
    code = sa * 9 + sb * 3 + sc
    ids = PATTERN_TABLE[code]
    if np.any(ids < 0):  # pragma: no cover - somente se padrao nao transitorio
        raise ValueError("comparacoes ordinais nao formam ordenamento fraco")
    return ids.astype(np.int64)


def counts_from_patterns(ids: np.ndarray) -> np.ndarray:
    return np.bincount(ids, minlength=N_PATTERNS)


def score_from_counts(counts: np.ndarray, scorer: str) -> float:
    """Resume o perfil ordinal (13 contagens) em um escalar em [0, 1].

    - strict_fraction: fracao de homologos em que os tres valores sao
      estritamente ordenados;
    - dominance: fracao maxima concentrada em uma unica ordem estrita.
    """
    total = int(np.asarray(counts).sum())
    if total == 0:
        return 0.0
    strict = np.asarray(counts)[STRICT_IDS]
    if scorer == "strict_fraction":
        return float(strict.sum()) / total
    if scorer == "dominance":
        return float(strict.max()) / total
    raise ValueError(f"ordinal_scorer desconhecido: {scorer}")
