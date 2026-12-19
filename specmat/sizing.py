"""Dimensionamento: planos de memoria e escolha adaptativa de armazenamento.

Tudo e derivado de (n, H, e, S) em tempo de execucao; nenhum tamanho e fixo.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .config import Config


def capacity_for(n: int) -> int:
    """Capacidade de slots de especie: n inicial + um id por fusao.

    Cada fusao consome 3 e cria 1; o numero maximo de fusões e (n-1)//2,
    logo capacity = n + (n-1)//2 arredondado para cima e suficiente.
    """
    n = max(int(n), 1)
    return n + (n - 1) // 2 + 1


def choose_pair_storage(capacity: int, cfg: Config) -> str:
    """Escolhe 'dense' ou 'sparse' (ou respeita a escolha explicita)."""
    if cfg.pair_storage != "auto":
        return cfg.pair_storage
    dense_bytes = capacity * capacity * (4 + 8)  # count int32 + inner float64
    budget_bytes = cfg.memory_budget_mb * (1024 ** 2)
    return "dense" if dense_bytes <= 0.5 * budget_bytes else "sparse"


@dataclass(frozen=True)
class SizePlan:
    n: int
    H: int
    e: int
    capacity: int
    components: int
    vector_bytes: int
    mask_bytes: int
    dense_pair_bytes: int
    pair_storage: str
    memory_budget_mb: float

    def to_dict(self) -> dict:
        return asdict(self)


def plan_sizes(
    n: int,
    H: int,
    e: int,
    cfg: Config,
    components: int | None = None,
) -> SizePlan:
    """Estimativa de memoria para um dataset com n especies e S componentes.

    Se `components` nao for informado, assume o pior caso denso S = n*H.
    As mascaras sao bitsets de H bits por especie. Se o plano dense de pares
    couber em metade do orcamento, escolhe dense; caso contrario, sparse.
    """
    capacity = capacity_for(n)
    S = n * H if components is None else int(components)
    vector_bytes = S * e * 8
    mask_bytes = n * ((H + 7) // 8)
    dense_pair_bytes = capacity * capacity * 12
    storage = choose_pair_storage(capacity, cfg)
    return SizePlan(
        n=n,
        H=H,
        e=e,
        capacity=capacity,
        components=S,
        vector_bytes=vector_bytes,
        mask_bytes=mask_bytes,
        dense_pair_bytes=dense_pair_bytes,
        pair_storage=storage,
        memory_budget_mb=cfg.memory_budget_mb,
    )
