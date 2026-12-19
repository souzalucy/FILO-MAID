"""Estudo de sensibilidade de parametros de modelagem."""
from __future__ import annotations

import itertools
from dataclasses import replace

import numpy as np

from .ordinal import prepare_ordinal
from .pairs import build_pair_table
from .search import Pipeline
from .store import SpeciesStore


def _triple_seq(history: list[dict]) -> list[tuple[int, int, int]]:
    return [tuple(sorted(e["triple"])) for e in history]


def run_config(
    supports: list[np.ndarray],
    vectors: list[np.ndarray],
    H: int,
    e: int,
    cfg,
) -> dict:
    store = SpeciesStore.from_lists(
        [np.array(s, copy=True) for s in supports],
        [np.array(v, copy=True) for v in vectors],
        H=H,
        e=e,
    )
    reducer = prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    table = build_pair_table(store, cfg)
    result = Pipeline(store, reducer, cfg, table=table).run()
    return {
        "stopped": result.stopped,
        "rounds": int(result.stats["rounds"]),
        "alive": [int(x) for x in result.alive],
        "history": [
            {
                "triple": [int(x) for x in e_["triple"]],
                "new_id": int(e_["new_id"]),
                "score": float(e_["score"]),
                "score_var": float(e_.get("score_var", 0.0)),
                "score_std": float(e_.get("score_std", 0.0)),
            }
            for e_ in result.history
        ],
        "n_evaluations": int(result.stats["n_evaluations"]),
    }


def _compare(base_triples: list[tuple], other_triples: list[tuple]) -> dict:
    common = min(len(base_triples), len(other_triples))
    same_rounds = sum(
        1 for i in range(common) if base_triples[i] == other_triples[i]
    )
    base_set = set(base_triples)
    other_set = set(other_triples)
    union = base_set | other_set
    inter = base_set & other_set
    jaccard = (len(inter) / len(union)) if union else 1.0
    denom = len(base_triples) if base_triples else 1
    return {
        "same_triple_same_round": int(same_rounds),
        "agreement_rounds": float(same_rounds) / denom,
        "triple_set_jaccard": float(jaccard),
        "rounds_base": len(base_triples),
        "rounds_other": len(other_triples),
    }


def sensitivity_grid(
    supports: list[np.ndarray],
    vectors: list[np.ndarray],
    H: int,
    e: int,
    base_cfg,
    grid: dict[str, list],
) -> dict:
    """Roda o baseline e todas as combinacoes de `grid`.

    grid: {"lam": [0.0, 0.5, 1.0], "ordinal_scorer": [...], ...}
    """
    baseline_summary = run_config(supports, vectors, H, e, base_cfg)
    base_triples = _triple_seq(baseline_summary["history"])
    keys = list(grid)
    results = []
    for combo in itertools.product(*(grid[k] for k in keys)):
        delta = dict(zip(keys, combo))
        changes = dict(delta)
        if "min_shared" in changes and "min_pair_shared" not in changes:
            # tau unico: o filtro de pares acompanha o minimo de tripla
            changes["min_pair_shared"] = changes["min_shared"]
        cfg = replace(base_cfg, **changes)
        try:
            summary = run_config(supports, vectors, H, e, cfg)
            triples = _triple_seq(summary["history"])
            comparison = _compare(base_triples, triples)
            error = None
        except Exception as exc:  # uma combinacao invalida nao aborta o grid
            summary = None
            comparison = None
            error = f"{type(exc).__name__}: {exc}"
        results.append(
            {
                "params": changes,
                "summary": summary,
                "comparison": comparison,
                "error": error,
            }
        )
    return {
        "baseline": {
            "config": base_cfg.to_dict(),
            "summary": baseline_summary,
        },
        "variants": results,
    }


def grid_from_lists(
    lambdas: list[float],
    taus: list[int],
    reducers: list[str],
    scorers: list[str],
    masks: list[str],
    fusions: list[str],
) -> dict:
    return {
        "lam": list(lambdas),
        "min_shared": list(taus),
        "ordinal_reducer": list(reducers),
        "ordinal_scorer": list(scorers),
        "mask_policy": list(masks),
        "fusion": list(fusions),
    }


def cophenetic_matrix(n_species: int, history: list[dict]) -> np.ndarray:
    """Matriz de distancias cofeneticas por passo de fusao.

    Pares que se juntam no passo t recebem altura t; pares que permanecem
    em clusters diferentes no final recebem len(history) + 1.
    """
    n = int(n_species)
    dist = np.full((n, n), np.nan, dtype=np.float64)
    clusters: dict[int, set[int]] = {i: {i} for i in range(n)}
    for step, entry in enumerate(history, start=1):
        a, b, c = (int(x) for x in entry["triple"])
        r = int(entry["new_id"])
        merged = (
            clusters.pop(a, set())
            | clusters.pop(b, set())
            | clusters.pop(c, set())
        )
        for x in merged:
            row = dist[x]
            for y in merged:
                if x != y and np.isnan(row[y]):
                    row[y] = float(step)
        clusters[r] = merged
    fill = float(len(history) + 1)
    dist = np.where(np.isnan(dist), fill, dist)
    np.fill_diagonal(dist, 0.0)
    return dist


def adjusted_rand_index(labels_a, labels_b) -> float:
    """Indice de Rand ajustado entre duas particoes dos mesmos elementos."""
    a = np.asarray(labels_a)
    b = np.asarray(labels_b)
    n = int(a.size)
    if n < 2:
        return 1.0
    _, a_idx = np.unique(a, return_inverse=True)
    _, b_idx = np.unique(b, return_inverse=True)
    table = np.zeros((int(a_idx.max()) + 1, int(b_idx.max()) + 1), dtype=np.int64)
    np.add.at(table, (a_idx, b_idx), 1)

    def comb2(x):
        return x * (x - 1) / 2.0

    sum_cells = float(comb2(table).sum())
    sum_rows = float(comb2(table.sum(axis=1)).sum())
    sum_cols = float(comb2(table.sum(axis=0)).sum())
    total = float(comb2(n))
    if total == 0:
        return 1.0
    expected = sum_rows * sum_cols / total
    max_index = 0.5 * (sum_rows + sum_cols)
    denom = max_index - expected
    if denom == 0:
        return 1.0 if np.isclose(sum_cells, expected) else 0.0
    return float((sum_cells - expected) / denom)


def _partition_at_round(n_species: int, history: list[dict], steps: int) -> np.ndarray:
    clusters: dict[int, set[int]] = {i: {i} for i in range(int(n_species))}
    for entry in history[:steps]:
        a, b, c = (int(x) for x in entry["triple"])
        merged = (
            clusters.pop(a, set())
            | clusters.pop(b, set())
            | clusters.pop(c, set())
        )
        clusters[int(entry["new_id"])] = merged
    labels = np.empty(int(n_species), dtype=np.int64)
    for label, members in enumerate(clusters.values()):
        for leaf in members:
            labels[leaf] = label
    return labels


def cluster_stability(
    n_species: int, history_a: list[dict], history_b: list[dict]
) -> dict:
    """Estabilidade de agrupamento entre duas hierarquias de fusao."""
    n = int(n_species)
    ca = cophenetic_matrix(n, history_a)
    cb = cophenetic_matrix(n, history_b)
    if n < 2:
        corr = 1.0
    else:
        iu = np.triu_indices(n, k=1)
        xa = ca[iu]
        xb = cb[iu]
        if np.std(xa) == 0 or np.std(xb) == 0:
            corr = 1.0 if np.allclose(xa, xb) else 0.0
        else:
            corr = float(np.corrcoef(xa, xb)[0, 1])
    common = min(len(history_a), len(history_b))
    aris = []
    for steps in range(1, common + 1):
        la = _partition_at_round(n, history_a, steps)
        lb = _partition_at_round(n, history_b, steps)
        aris.append(adjusted_rand_index(la, lb))
    mean_ari = float(np.mean(aris)) if aris else 1.0
    same_rounds = sum(
        1
        for i in range(common)
        if sorted(history_a[i]["triple"]) == sorted(history_b[i]["triple"])
    )
    return {
        "cophenetic_pearson": corr,
        "mean_ari_common_rounds": mean_ari,
        "common_rounds": int(common),
        "same_triple_same_round": int(same_rounds),
    }


def coding_sensitivity(
    records,
    provider,
    H: int | None,
    base_cfg,
    codings=("mean", "missing", "distribution"),
    max_rounds: int | None = None,
) -> dict:
    """Roda a pipeline sob alternativas de codificacao do polimorfismo.

    Cada coding e aplicado na ingestao (`store_from_phrase_records`):
    mean, missing, distribution (alias discrete). A estabilidade e comparada
    por correlacao cofenetica e ARI por rodada comum.
    """
    from .embeddings import store_from_phrase_records

    records = list(records)
    results: dict[str, dict] = {}
    n_species = None
    H_used = None
    e_used = None
    for coding in codings:
        coding = str(coding)
        try:
            store, labels = store_from_phrase_records(
                records, provider, H=H, polymorphism=coding
            )
            n_species = len(labels)
            H_used = int(store.H)
            e_used = int(store.e)
            reducer = prepare_ordinal(
                store, method=base_cfg.ordinal_reducer, iters=base_cfg.ordinal_iters
            )
            table = build_pair_table(store, base_cfg)
            result = Pipeline(store, reducer, base_cfg, table=table).run(
                max_rounds=max_rounds
            )
            results[coding] = {
                "n_species": int(len(labels)),
                "H": int(store.H),
                "e": int(store.e),
                "stopped": result.stopped,
                "rounds": int(len(result.history)),
                "alive": [int(x) for x in result.alive],
                "history": [
                    {
                        "triple": [int(x) for x in e_["triple"]],
                        "new_id": int(e_["new_id"]),
                        "score": float(e_["score"]),
                        "score_var": float(e_.get("score_var", 0.0)),
                        "score_std": float(e_.get("score_std", 0.0)),
                    }
                    for e_ in result.history
                ],
                "stats": result.stats,
            }
        except Exception as exc:  # um coding invalido nao aborta o estudo
            results[coding] = {"error": f"{type(exc).__name__}: {exc}"}

    valid = [k for k, v in results.items() if "error" not in v]
    stability = []
    for i in range(len(valid)):
        for j in range(i + 1, len(valid)):
            ka, kb = valid[i], valid[j]
            if results[ka]["n_species"] != results[kb]["n_species"]:
                continue
            stability.append(
                {
                    "a": ka,
                    "b": kb,
                    **cluster_stability(
                        results[ka]["n_species"],
                        results[ka]["history"],
                        results[kb]["history"],
                    ),
                }
            )
    return {
        "codings": results,
        "stability": stability,
        "n_species": n_species,
        "H": H_used,
        "e": e_used,
    }
