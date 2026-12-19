"""CLI minimo: `filomaid run` e `filomaid sizes`.

Tudo e parametrizado: tamanhos, densidade, politicas, memoria e backend de
armazenamento. O comando `sizes` imprime o plano de memoria/escolha.
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import Config
from .embeddings import (
    HashingEmbeddingProvider,
    load_phrase_csv,
    read_phrase_records_csv,
)
from .io import store_from_npz, write_json
from .ordinal import prepare_ordinal
from .pairs import build_pair_table
from .search import Pipeline
from .sensitivity import coding_sensitivity, grid_from_lists, sensitivity_grid
from .sizing import plan_sizes
from .store import SpeciesStore
from .synthetic import generate_dataset


def _cfg_from_args(args) -> Config:
    return Config(
        min_shared=args.min_shared,
        min_pair_shared=args.min_pair_shared,
        mask_policy=args.mask_policy,
        fusion=args.fusion,
        ordinal_reducer=args.ordinal_reducer,
        ordinal_iters=args.ordinal_iters,
        ordinal_scorer=args.ordinal_scorer,
        lam=args.lam,
        geo_score=args.geo_score,
        missing_policy=args.missing_policy,
        missing_penalty=args.missing_penalty,
        min_overlap=args.min_overlap,
        overlap_mode=args.overlap_mode,
        max_state_combinations=args.max_state_combinations,
        pair_storage=args.pair_storage,
        memory_budget_mb=args.memory_budget_mb,
        pair_block_rows=args.pair_block_rows,
        heap_cleanup_threshold=args.heap_cleanup_threshold,
        backend=args.backend,
        seed=args.seed,
        verbose=not getattr(args, "quiet", False),
    )


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--n", type=int, default=20)
    parser.add_argument("--H", type=int, default=12)
    parser.add_argument("--e", type=int, default=4)
    parser.add_argument("--min-shared", type=int, default=3)
    parser.add_argument("--min-pair-shared", type=int, default=3)
    parser.add_argument("--mask-policy", choices=["union", "intersection"], default="union")
    parser.add_argument("--fusion", choices=["centroid", "medoid"], default="centroid")
    parser.add_argument(
        "--ordinal-reducer", choices=["pca_axis", "centroid", "projection"], default="pca_axis"
    )
    parser.add_argument("--ordinal-iters", type=int, default=10)
    parser.add_argument(
        "--ordinal-scorer", choices=["dominance", "strict_fraction"], default="strict_fraction"
    )
    parser.add_argument("--lam", type=float, default=0.5)
    parser.add_argument("--geo-score", choices=["log_volume", "volume"], default="log_volume")
    parser.add_argument(
        "--missing-policy", choices=["available", "penalize"], default="available"
    )
    parser.add_argument("--missing-penalty", type=float, default=0.0)
    parser.add_argument("--min-overlap", type=float, default=0.0)
    parser.add_argument(
        "--overlap-mode",
        choices=["pair_jaccard_mean", "triple_jaccard"],
        default="pair_jaccard_mean",
    )
    parser.add_argument("--max-state-combinations", type=int, default=64)
    parser.add_argument("--pair-storage", choices=["auto", "dense", "sparse"], default="auto")
    parser.add_argument("--memory-budget-mb", type=float, default=2048.0)
    parser.add_argument("--pair-block-rows", type=int, default=512)
    parser.add_argument("--heap-cleanup-threshold", type=int, default=200_000)
    parser.add_argument("--backend", choices=["auto", "numpy", "numba"], default="auto")
    parser.add_argument("--seed", type=int, default=0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="filomaid")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="executa a pipeline")
    _add_common(run)
    run.add_argument("--input", default=None, help="NPZ com offsets, homol, X[, H]")
    run.add_argument("--density", type=float, default=0.3)
    run.add_argument("--core", type=int, default=3)
    run.add_argument("--min-support", type=int, default=0)
    run.add_argument(
        "--phrase-csv",
        default=None,
        help="CSV species,homologue,phrase; embeddings via provider hashing",
    )
    run.add_argument("--embed-dim", type=int, default=256)
    run.add_argument(
        "--polymorphism",
        choices=["error", "mean", "missing", "distribution", "discrete"],
        default="error",
        help="tratamento de multiplas frases para (especie, homologo) no phrase-csv",
    )
    run.add_argument("--max-rounds", type=int, default=None)
    run.add_argument("--out", default=None)
    run.add_argument("--quiet", action="store_true")

    sizes = sub.add_parser("sizes", help="plano de memoria para um tamanho")
    _add_common(sizes)
    sizes.add_argument("--density", type=float, default=0.3)
    sizes.add_argument("--core", type=int, default=3)
    sizes.add_argument("--components", type=int, default=None)
    sizes.add_argument("--quiet", action="store_true")

    senc = sub.add_parser("sensitivity", help="varre parametros de modelagem")
    senc.add_argument("--input", default=None)
    senc.add_argument("--n", type=int, default=20)
    senc.add_argument("--H", type=int, default=12)
    senc.add_argument("--e", type=int, default=4)
    senc.add_argument("--density", type=float, default=0.3)
    senc.add_argument("--core", type=int, default=3)
    senc.add_argument("--min-support", type=int, default=0)
    senc.add_argument("--seed", type=int, default=0)
    senc.add_argument("--lams", default="0.0,0.5,1.0")
    senc.add_argument("--tau-values", default="3")
    senc.add_argument("--reducers", default="pca_axis,centroid")
    senc.add_argument("--scorers", default="strict_fraction,dominance")
    senc.add_argument("--masks", default="union")
    senc.add_argument("--fusions", default="centroid")
    senc.add_argument("--pair-storage", choices=["auto", "dense", "sparse"], default="auto")
    senc.add_argument("--memory-budget-mb", type=float, default=2048.0)
    senc.add_argument("--backend", choices=["auto", "numpy", "numba"], default="auto")
    senc.add_argument("--out", default=None)
    senc.add_argument("--quiet", action="store_true")

    coding = sub.add_parser(
        "coding-sensitivity",
        help="compara codificacoes de polimorfismo e mede estabilidade do agrupamento",
    )
    coding.add_argument("--phrase-csv", required=True)
    coding.add_argument("--embed-dim", type=int, default=256)
    coding.add_argument("--codings", default="mean,missing,distribution")
    coding.add_argument("--min-shared", type=int, default=3)
    coding.add_argument("--min-pair-shared", type=int, default=3)
    coding.add_argument("--mask-policy", choices=["union", "intersection"], default="union")
    coding.add_argument("--fusion", choices=["centroid", "medoid"], default="centroid")
    coding.add_argument(
        "--ordinal-reducer", choices=["pca_axis", "centroid", "projection"], default="pca_axis"
    )
    coding.add_argument("--ordinal-iters", type=int, default=10)
    coding.add_argument(
        "--ordinal-scorer", choices=["dominance", "strict_fraction"], default="strict_fraction"
    )
    coding.add_argument("--lam", type=float, default=0.5)
    coding.add_argument("--geo-score", choices=["log_volume", "volume"], default="log_volume")
    coding.add_argument("--pair-storage", choices=["auto", "dense", "sparse"], default="auto")
    coding.add_argument("--memory-budget-mb", type=float, default=2048.0)
    coding.add_argument("--backend", choices=["auto", "numpy", "numba"], default="auto")
    coding.add_argument("--max-state-combinations", type=int, default=64)
    coding.add_argument("--seed", type=int, default=0)
    coding.add_argument("--max-rounds", type=int, default=None)
    coding.add_argument("--out", default=None)
    coding.add_argument("--quiet", action="store_true")

    web = sub.add_parser("serve", help="inicia o frontend web de visualizacao da arvore")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8000)
    return parser


def _run(args) -> int:
    cfg = _cfg_from_args(args)
    species_labels = None
    if args.phrase_csv:
        provider = HashingEmbeddingProvider(dim=args.embed_dim)
        store, label_to_id = load_phrase_csv(
            args.phrase_csv, provider, polymorphism=args.polymorphism
        )
        species_labels = {str(k): int(v) for k, v in label_to_id.items()}
        H, e = store.H, store.e
        n = int(store.next_id)
    elif args.input:
        store = store_from_npz(args.input)
        H, e = store.H, store.e
        n = int(store.next_id)
    else:
        supports, vectors = generate_dataset(
            args.n,
            args.H,
            args.e,
            density=args.density,
            core=args.core,
            min_support=args.min_support,
            seed=args.seed,
        )
        store = SpeciesStore.from_lists(supports, vectors, H=args.H, e=args.e)
        n, H, e = args.n, args.H, args.e
    initial_components = int(
        sum(int(store.support[int(i)].size) for i in store.alive_ids())
    )
    reducer = prepare_ordinal(store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters)
    table = build_pair_table(store, cfg)
    pipeline = Pipeline(store, reducer, cfg, table=table)
    result = pipeline.run(max_rounds=args.max_rounds)
    payload = {
        "input": {
            "n": int(n),
            "H": int(H),
            "e": int(e),
            "components": initial_components,
            "species_labels": species_labels,
            "sizes": plan_sizes(
                int(n), int(H), int(e), cfg, components=initial_components
            ).to_dict(),
        },
        "result": result.to_dict(),
    }
    if args.out:
        write_json(payload, args.out)
    if not args.quiet:
        print(json.dumps(payload, indent=2, ensure_ascii=False, default=str))
    return 0


def _sizes(args) -> int:
    cfg = _cfg_from_args(args)
    if args.components is not None:
        S = args.components
    else:
        expected = args.core + (args.H - args.core) * args.density
        S = int(round(args.n * expected))
    plan = plan_sizes(args.n, args.H, args.e, cfg, components=S)
    print(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False))
    return 0


def _csv_values(text: str, cast=str):
    return [cast(x.strip()) for x in text.split(",") if x.strip()]


def _sensitivity(args) -> int:
    base_cfg = Config(
        seed=args.seed,
        pair_storage=args.pair_storage,
        memory_budget_mb=args.memory_budget_mb,
        backend=args.backend,
    )
    if args.input:
        store = store_from_npz(args.input)
        alive = store.alive_ids()
        supports = [store.support[int(i)] for i in alive]
        vectors = [store.vectors[int(i)] for i in alive]
        H, e, n = store.H, store.e, len(supports)
    else:
        supports, vectors = generate_dataset(
            args.n,
            args.H,
            args.e,
            density=args.density,
            core=args.core,
            min_support=args.min_support,
            seed=args.seed,
        )
        H, e, n = args.H, args.e, args.n
    grid = grid_from_lists(
        lambdas=_csv_values(args.lams, float),
        taus=_csv_values(args.tau_values, int),
        reducers=_csv_values(args.reducers, str),
        scorers=_csv_values(args.scorers, str),
        masks=_csv_values(args.masks, str),
        fusions=_csv_values(args.fusions, str),
    )
    out = sensitivity_grid(supports, vectors, H, e, base_cfg, grid)
    payload = {
        "input": {"n": int(n), "H": int(H), "e": int(e)},
        "grid": grid,
        "sensitivity": out,
    }
    if args.out:
        write_json(payload, args.out)
    if not args.quiet:
        print(json.dumps(payload, indent=2, ensure_ascii=False, default=str))
    return 0


def _coding_sensitivity(args) -> int:
    records = read_phrase_records_csv(args.phrase_csv)
    provider = HashingEmbeddingProvider(dim=args.embed_dim)
    cfg = Config(
        min_shared=args.min_shared,
        min_pair_shared=args.min_pair_shared,
        mask_policy=args.mask_policy,
        fusion=args.fusion,
        ordinal_reducer=args.ordinal_reducer,
        ordinal_iters=args.ordinal_iters,
        ordinal_scorer=args.ordinal_scorer,
        lam=args.lam,
        geo_score=args.geo_score,
        pair_storage=args.pair_storage,
        memory_budget_mb=args.memory_budget_mb,
        backend=args.backend,
        max_state_combinations=args.max_state_combinations,
        seed=args.seed,
    )
    codings = _csv_values(args.codings, str)
    out = coding_sensitivity(
        records,
        provider,
        None,
        cfg,
        codings=codings,
        max_rounds=args.max_rounds,
    )
    payload = {
        "input": {
            "phrase_csv": args.phrase_csv,
            "codings": codings,
            "n_species": out.get("n_species"),
            "H": out.get("H"),
            "e": out.get("e"),
        },
        "coding_sensitivity": out,
    }
    if args.out:
        write_json(payload, args.out)
    if not args.quiet:
        print(json.dumps(payload, indent=2, ensure_ascii=False, default=str))
    return 0


def _serve(args) -> int:
    from .webapp import serve

    serve(args.host, args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "run":
        return _run(args)
    if args.command == "sizes":
        return _sizes(args)
    if args.command == "sensitivity":
        return _sensitivity(args)
    if args.command == "coding-sensitivity":
        return _coding_sensitivity(args)
    if args.command == "serve":
        return _serve(args)
    parser.print_help(sys.stderr)
    return 2
