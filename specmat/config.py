"""Configuracao central da pipeline.

Nenhum parametro pressupoe um tamanho fixo de matriz: `n`, `H`, `e`,
`min_shared`, orcamento de memoria e politicas de fusao sao livres.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

PairStorage = Literal["auto", "dense", "sparse"]
MaskPolicy = Literal["union", "intersection"]
FusionPolicy = Literal["centroid", "medoid"]
GeoScore = Literal["log_volume", "volume"]
OrdinalScorer = Literal["dominance", "strict_fraction"]
OrdinalReducerName = Literal["pca_axis", "centroid", "projection"]
BackendName = Literal["auto", "numpy", "numba"]
MissingPolicy = Literal["available", "penalize"]
OverlapMode = Literal["pair_jaccard_mean", "triple_jaccard"]


@dataclass(frozen=True)
class Config:
    # Elegibilidade de triplas
    min_shared: int = 3            # minimo de homologos comuns aos tres
    min_pair_shared: int = 3       # filtro previo no grafo de pares

    # Fusao
    mask_policy: MaskPolicy = "union"
    fusion: FusionPolicy = "centroid"

    # Reducao ordinal x_{i,h} -> r_{i,h}
    ordinal_reducer: OrdinalReducerName = "pca_axis"
    ordinal_iters: int = 10

    # Escore (estatico: nao depende do conjunto de candidatas da rodada,
    # o que preserva a validade da heap incremental)
    ordinal_scorer: OrdinalScorer = "strict_fraction"
    lam: float = 0.5
    geo_score: GeoScore = "log_volume"
    geo_eps: float = 1e-12
    geo_transform: str = "pairwise_sum"  # fixo por decisao do projeto

    # Dados ausentes (ausencia de componentes) no escore
    missing_policy: MissingPolicy = "available"
    missing_penalty: float = 0.0
    min_overlap: float = 0.0
    overlap_mode: OverlapMode = "pair_jaccard_mean"
    max_state_combinations: int = 64

    # Escala / memoria (tudo configuravel)
    pair_storage: PairStorage = "auto"
    memory_budget_mb: float = 2048.0
    pair_block_rows: int = 512
    heap_cleanup_threshold: int = 200_000
    backend: BackendName = "auto"

    seed: int = 0
    verbose: bool = False

    def __post_init__(self) -> None:
        if self.min_shared < 1:
            raise ValueError("min_shared deve ser >= 1")
        if self.min_pair_shared < 1:
            raise ValueError("min_pair_shared deve ser >= 1")
        if self.min_pair_shared > self.min_shared:
            raise ValueError(
                "min_pair_shared nao pode exceder min_shared: um par de uma "
                "tripla valida compartilha pelo menos min_shared homologos"
            )
        if self.lam < 0:
            raise ValueError("lam deve ser >= 0")
        if self.memory_budget_mb <= 0:
            raise ValueError("memory_budget_mb deve ser > 0")
        if self.pair_storage not in ("auto", "dense", "sparse"):
            raise ValueError(f"pair_storage invalido: {self.pair_storage}")
        if self.mask_policy not in ("union", "intersection"):
            raise ValueError(f"mask_policy invalido: {self.mask_policy}")
        if self.fusion not in ("centroid", "medoid"):
            raise ValueError(f"fusion invalido: {self.fusion}")
        if self.ordinal_reducer not in ("pca_axis", "centroid", "projection"):
            raise ValueError(f"ordinal_reducer invalido: {self.ordinal_reducer}")
        if self.ordinal_scorer not in ("dominance", "strict_fraction"):
            raise ValueError(f"ordinal_scorer invalido: {self.ordinal_scorer}")
        if self.geo_score not in ("log_volume", "volume"):
            raise ValueError(f"geo_score invalido: {self.geo_score}")
        if self.geo_transform != "pairwise_sum":
            raise ValueError(
                "esta implementacao usa exclusivamente a soma por pares "
                "(geo_transform='pairwise_sum')"
            )
        if self.pair_block_rows < 1:
            raise ValueError("pair_block_rows deve ser >= 1")
        if self.backend not in ("auto", "numpy", "numba"):
            raise ValueError(f"backend invalido: {self.backend}")
        if self.missing_policy not in ("available", "penalize"):
            raise ValueError(f"missing_policy invalido: {self.missing_policy}")
        if self.missing_penalty < 0:
            raise ValueError("missing_penalty deve ser >= 0")
        if not (0.0 <= self.min_overlap <= 1.0):
            raise ValueError("min_overlap deve estar em [0, 1]")
        if self.overlap_mode not in ("pair_jaccard_mean", "triple_jaccard"):
            raise ValueError(f"overlap_mode invalido: {self.overlap_mode}")
        if self.max_state_combinations < 1:
            raise ValueError("max_state_combinations deve ser >= 1")

    def to_dict(self) -> dict:
        return asdict(self)
