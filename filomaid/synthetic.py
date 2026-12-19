"""Gerador de datasets sinteticos parametrizado por tamanho e densidade."""
from __future__ import annotations

import numpy as np


def generate_dataset(
    n: int,
    H: int,
    e: int,
    density: float = 0.3,
    core: int = 0,
    min_support: int = 0,
    seed: int = 0,
) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Gera n especies com suportes e embeddings aleatorios.

    Args:
        n, H, e: numero de especies, homologos e dimensao do embedding.
        density: probabilidade de presenca de um homologo fora do core.
        core: primeiros `core` homologos presentes em todas as especies.
        min_support: garantia de componentes minimos por especie.
        seed: semente deterministica.
    """
    if n < 1 or H < 1 or e < 1:
        raise ValueError("n, H e e devem ser >= 1")
    if not (0.0 <= density <= 1.0):
        raise ValueError("density deve estar em [0, 1]")
    if core < 0 or core > H:
        raise ValueError("core deve estar em [0, H]")
    if min_support < 0 or min_support > H:
        raise ValueError("min_support deve estar em [0, H]")

    rng = np.random.default_rng(seed)
    supports: list[np.ndarray] = []
    vectors: list[np.ndarray] = []
    for _ in range(n):
        mask = rng.random(H) < density
        if core:
            mask[:core] = True
        h = np.flatnonzero(mask).astype(np.int64)
        if h.size < min_support:
            pool = np.setdiff1d(np.arange(H, dtype=np.int64), h, assume_unique=True)
            need = min_support - h.size
            if pool.size < need:
                raise ValueError("min_support impossivel para o H informado")
            extra = rng.choice(pool, size=need, replace=False)
            h = np.sort(np.concatenate([h, extra]))
        supports.append(h)
        vectors.append(rng.normal(size=(h.size, e)).astype(np.float64))
    return supports, vectors
