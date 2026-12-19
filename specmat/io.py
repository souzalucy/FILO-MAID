"""Entrada/saida simples: carga de CSR em NPZ e escrita de resultados."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .store import SpeciesStore


def store_from_npz(path: str | Path, capacity: int | None = None) -> SpeciesStore:
    """Carrega NPZ com arrays `offsets` (n+1,), `homol` (S,), `X` (S,e) e `H`."""
    z = np.load(path)
    offsets = np.asarray(z["offsets"], dtype=np.int64)
    homol = np.asarray(z["homol"], dtype=np.int64)
    X = np.asarray(z["X"], dtype=np.float64)
    if X.ndim != 2:
        raise ValueError("X deve ser (S, e)")
    n = int(offsets.size) - 1
    if n < 1 or int(offsets[-1]) != homol.size or homol.size != X.shape[0]:
        raise ValueError("offsets/homol/X inconsistentes")
    if "H" in z.files:
        H = int(z["H"])
    elif homol.size:
        H = int(homol.max()) + 1
    else:
        H = 1
    supports = []
    vectors = []
    for i in range(n):
        a, b = int(offsets[i]), int(offsets[i + 1])
        supports.append(homol[a:b].astype(np.int64))
        vectors.append(X[a:b].astype(np.float64))
    return SpeciesStore.from_lists(supports, vectors, H=H, e=int(X.shape[1]), capacity=capacity)


def write_json(payload: dict, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
