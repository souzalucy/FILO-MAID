"""Backend HTTP (biblioteca padrao) do frontend de visualizacao da arvore."""
from __future__ import annotations

import csv
import io
import json
import mimetypes
import urllib.parse
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

from .config import Config
from .embeddings import HashingEmbeddingProvider, store_from_phrase_records
from .geometry import GeometricEncoder, parse_state_relations_csv
from .likelihood import (
    CTMCModel,
    ContinuousTraitModel,
    LikelihoodDataset,
)
from .ordinal import prepare_ordinal
from .pairs import build_pair_table
from .search import Pipeline
from .state_data import load_builtin_catalog, parse_character_csv
from .tree_search import (
    display_tree,
    run_mcmc,
    run_ml,
)
from .version import (
    APP_NAME,
    RELEASE_DATE,
    RELEASE_LABEL,
    VERSION,
    VERSION_PEP440,
)

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
PHRASE_DICTIONARY_PATH = ROOT / "homologos_frases_para_embedding.csv"
DEFAULT_RELATIONS_PATH = ROOT / "homologos_relacoes_estados.csv"


@lru_cache(maxsize=1)
def _builtin_catalog():
    return load_builtin_catalog(PHRASE_DICTIONARY_PATH)


@lru_cache(maxsize=1)
def _phrase_dictionary() -> dict[tuple[int, str], str]:
    if not PHRASE_DICTIONARY_PATH.exists():
        raise FileNotFoundError(
            "dicionario de frases ausente: homologos_frases_para_embedding.csv"
        )
    dictionary: dict[tuple[int, str], str] = {}
    with PHRASE_DICTIONARY_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            dictionary[(int(row["homologue"]), str(row["state"]).strip())] = row["phrase"]
    return dictionary


def _split_states(cell: str) -> list[str]:
    text = str(cell).strip()
    if not text or text.lower() in {"na", "nan", "none", "?", "-", "ausente"}:
        return []
    return [p.strip() for p in text.replace(",", "|").split("|") if p.strip()]


def _parse_matrix_csv_text(text: str):
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration as exc:
        raise ValueError("CSV vazio") from exc
    if len(header) < 2:
        raise ValueError("matriz deve ter uma coluna de especie e colunas de homologos")
    columns: list[int] = []
    for label in header[1:]:
        try:
            columns.append(int(str(label).strip()))
        except ValueError as exc:
            raise ValueError(
                f"cabecalho de homologo invalido: {label!r} (use inteiros)"
            ) from exc
    dictionary = _phrase_dictionary()
    records: list[tuple] = []
    missing: set[tuple[int, str]] = set()
    for row in reader:
        if not row or not any(str(cell).strip() for cell in row):
            continue
        species = str(row[0]).strip()
        if not species:
            continue
        for h, cell in zip(columns, row[1:]):
            for state in _split_states(cell):
                phrase = dictionary.get((int(h), state))
                if phrase is None:
                    missing.add((int(h), state))
                else:
                    records.append((species, int(h), phrase))
    if missing:
        sample = ", ".join(f"h{h}/estado {s}" for h, s in sorted(missing)[:8])
        raise ValueError(
            "estados sem frase no dicionario embutido: " + sample
        )
    if not records:
        raise ValueError("a matriz nao produziu nenhum componente presente")
    return records


def _parse_long_csv_text(text: str):
    reader = csv.DictReader(io.StringIO(text))
    raw_fields = reader.fieldnames or []
    lower_map = {str(f).strip().lower(): f for f in raw_fields}
    required = {"species", "homologue", "phrase"}
    if not required.issubset(lower_map):
        return None

    def cell(row, name):
        key = lower_map.get(name)
        return "" if key is None else str(row.get(key, ""))

    has_weight = "weight" in lower_map
    records: list[tuple] = []
    for row in reader:
        species = cell(row, "species").strip()
        homologue = cell(row, "homologue").strip()
        phrase = cell(row, "phrase")
        if not species or not homologue or not phrase:
            continue
        weight_text = cell(row, "weight").strip() if has_weight else ""
        if weight_text:
            records.append((species, int(homologue), phrase, float(weight_text)))
        else:
            records.append((species, int(homologue), phrase))
    if not records:
        raise ValueError("CSV longo sem registros validos")
    return records


def parse_csv_text(text: str) -> list[tuple]:
    """Detecta formato longo (species,homologue,phrase) ou matriz."""
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration as exc:
        raise ValueError("CSV vazio") from exc
    fields = {str(h).strip().lower() for h in header}
    if {"species", "homologue", "phrase"}.issubset(fields):
        records = _parse_long_csv_text(text)
        assert records is not None
        return records
    return _parse_matrix_csv_text(text)


def extract_state_data(text: str):
    """Extrai estados por (especie, homologo) e frases por (homologo, estado).

    Matriz: estados das celulas + dicionario embutido de frases.
    Formato longo: usa coluna `state` (se existir) e `phrase`.
    """
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        return {}, {}
    fields = {str(h).strip().lower() for h in header}
    state_sets: dict[str, dict[int, list[str]]] = {}
    phrase_map: dict[tuple[int, str], str] = {}

    if {"species", "homologue", "phrase"}.issubset(fields):
        drows = csv.DictReader(io.StringIO(text))
        lower_map = {
            str(f).strip().lower(): f for f in (drows.fieldnames or [])
        }
        if "state" not in lower_map:
            return {}, {}

        def cell(row, name):
            key = lower_map.get(name)
            return "" if key is None else str(row.get(key, ""))

        for row in drows:
            species = cell(row, "species").strip()
            homologue = cell(row, "homologue").strip()
            state_text = cell(row, "state").strip()
            phrase = cell(row, "phrase")
            if not species or not homologue or not state_text:
                continue
            hid = int(homologue)
            for state in _split_states(state_text) or [state_text]:
                bucket = state_sets.setdefault(species, {}).setdefault(hid, [])
                if state not in bucket:
                    bucket.append(state)
                phrase_map[(hid, state)] = phrase
        return state_sets, phrase_map

    # matriz
    columns: list[int] = []
    for label in header[1:]:
        try:
            columns.append(int(str(label).strip()))
        except ValueError:
            return {}, {}
    for row in reader:
        if not row or not any(str(c).strip() for c in row):
            continue
        species = str(row[0]).strip()
        if not species:
            continue
        for h, cell in zip(columns, row[1:]):
            states = _split_states(cell)
            if states:
                state_sets.setdefault(species, {})[int(h)] = states
    phrase_map = dict(_phrase_dictionary())
    return state_sets, phrase_map


def _state_sort_key(value):
    text = str(value)
    return (0, int(text), text) if text.lstrip("-").isdigit() else (1, 0, text)


def _choose_state(states) -> str:
    return sorted({str(s) for s in states}, key=_state_sort_key)[0]


def annotate_tree(tree: dict, state_sets: dict, phrase_map: dict) -> dict:
    """Anota ramos com transicoes inferidas por Sankoff/Fitch (nao ordenados).

    Espécies sem estado em um homologo sao tratadas como dado faltante
    (conjunto de todos os estados). Polymorfismo e tratado como conjunto
    de estados permitidos.
    """
    nodes = {
        int(n["id"]): {
            **n,
            "children": [int(x) for x in n.get("children", [])],
            "branch_labels": [],
        }
        for n in tree["nodes"]
    }
    roots = [int(x) for x in tree.get("roots", [])]
    parent: dict[int, int] = {}
    postorder: list[int] = []

    def visit(nid: int) -> None:
        for child in nodes[nid]["children"]:
            parent[child] = nid
            visit(child)
        postorder.append(nid)

    for root in roots:
        visit(root)

    observed_by_h: dict[int, set[str]] = {}
    for species, components in state_sets.items():
        for h, states in components.items():
            observed_by_h.setdefault(int(h), set()).update(str(s) for s in states)
    phrase_states: dict[int, set[str]] = {}
    for h, state in phrase_map:
        phrase_states.setdefault(int(h), set()).add(str(state))

    total_steps = 0
    scored_characters = 0
    for h in sorted(observed_by_h):
        all_states = sorted(
            phrase_states.get(h, set()) | observed_by_h[h], key=_state_sort_key
        )
        if not all_states:
            continue
        n_states = len(all_states)
        state_index = {state: idx for idx, state in enumerate(all_states)}
        inf = 10 ** 9
        costs: dict[int, np.ndarray] = {}
        leaf_allowed: dict[int, list[int]] = {}
        for nid in postorder:
            if nodes[nid]["children"]:
                continue
            species = nodes[nid].get("label")
            observed = state_sets.get(species, {}).get(h)
            if observed:
                allowed = [
                    state_index[str(s)] for s in observed if str(s) in state_index
                ]
            else:
                allowed = list(range(n_states))
            leaf_allowed[nid] = allowed or list(range(n_states))
        for nid in postorder:
            children = nodes[nid]["children"]
            if not children:
                cost = np.full(n_states, inf, dtype=np.int64)
                cost[leaf_allowed[nid]] = 0
                costs[nid] = cost
            else:
                total = np.zeros(n_states, dtype=np.int64)
                for child in children:
                    child_cost = costs[child]
                    contribution = np.empty(n_states, dtype=np.int64)
                    for s in range(n_states):
                        best = int(child_cost[s])
                        if n_states > 1:
                            other_min = int(np.min(np.delete(child_cost, s)))
                            best = min(best, other_min + 1)
                        contribution[s] = best
                    total += contribution
                costs[nid] = total
        final: dict[int, int] = {}
        for root in roots:
            root_cost = costs[root]
            final[root] = int(np.flatnonzero(root_cost == root_cost.min())[0])
        for nid in reversed(postorder):
            if nid not in parent:
                continue
            p = parent[nid]
            ps = final[p]
            child_cost = costs[nid]
            values = child_cost + 1
            values[ps] = child_cost[ps]
            best = int(values.min())
            ties = np.flatnonzero(values == best)
            if ps in ties:
                final[nid] = ps
            else:
                final[nid] = int(ties[0])
        for child, p in parent.items():
            if final[p] != final[child]:
                from_state = all_states[final[p]]
                to_state = all_states[final[child]]
                nodes[child]["branch_labels"].append(
                    {
                        "homologue": int(h),
                        "from": from_state,
                        "to": to_state,
                        "from_phrase": phrase_map.get((h, from_state), ""),
                        "to_phrase": phrase_map.get((h, to_state), ""),
                    }
                )
        total_steps += sum(int(costs[root].min()) for root in roots)
        scored_characters += 1

    return {
        "nodes": [nodes[i] for i in sorted(nodes)],
        "roots": roots,
        "max_round": int(tree.get("max_round", 0)),
        "parsimony_steps": int(total_steps) if scored_characters else None,
        "parsimony_characters": int(scored_characters),
    }


def reroot_tree(tree: dict, root_id: int) -> dict:
    """Enraiza a arvore pela aresta que leva ao taxon `root_id` (outgroup).

    Preserva comprimentos de ramo e suportes das arestas existentes. A aresta
    selecionada e dividida em duas metades para a nova raiz.
    """
    nodes = {
        int(n["id"]): {
            **n,
            "children": [int(x) for x in n.get("children", [])],
            "branch_labels": [],
        }
        for n in tree["nodes"]
    }
    roots = [int(x) for x in tree.get("roots", [])]
    root_id = int(root_id)
    if root_id not in nodes:
        raise ValueError(f"taxon nao encontrado: {root_id}")
    if nodes[root_id]["children"]:
        raise ValueError("a raiz deve ser um taxon terminal (folha)")
    edge_length: dict[frozenset[int], float | None] = {}
    edge_support: dict[frozenset[int], float | None] = {}
    adj: dict[int, set[int]] = {nid: set() for nid in nodes}
    for nid, node in nodes.items():
        for child in node["children"]:
            adj[nid].add(child)
            adj[child].add(nid)
            key = frozenset((nid, child))
            edge_length[key] = nodes[child].get("branch_length")
            edge_support[key] = nodes[child].get("support")
    has_length = any(value is not None for value in edge_length.values())
    has_support = any(value is not None for value in edge_support.values())
    component: set[int] = set()
    stack = [root_id]
    while stack:
        current = stack.pop()
        if current in component:
            continue
        component.add(current)
        stack.extend(adj.get(current, ()))
    neighbors = list(adj[root_id])
    if not neighbors:
        return {
            "nodes": [nodes[i] for i in sorted(nodes)],
            "roots": roots,
            "max_round": int(tree.get("max_round", 0)),
        }
    neighbor = neighbors[0]
    selected_key = frozenset((root_id, neighbor))
    selected_length = edge_length.get(selected_key)
    adj[root_id].remove(neighbor)
    adj[neighbor].remove(root_id)
    new_root = max(nodes) + 1
    nodes[new_root] = {
        "id": new_root,
        "label": "root",
        "children": [root_id, neighbor],
        "round": 0,
        "score": None,
        "score_std": None,
        "branch_labels": [],
    }
    if has_length:
        nodes[new_root]["branch_length"] = None
    if has_support:
        nodes[new_root]["support"] = None

    def orient(nid: int, parent_id: int, is_new_edge: bool = False) -> None:
        children = [v for v in adj.get(nid, set()) if v != parent_id]
        nodes[nid]["children"] = children
        if is_new_edge:
            new_length = (
                None
                if selected_length is None
                else float(selected_length) / 2.0
            )
            if has_length:
                nodes[nid]["branch_length"] = new_length
            if has_support:
                nodes[nid]["support"] = None
        else:
            key = frozenset((nid, parent_id))
            if has_length:
                nodes[nid]["branch_length"] = edge_length.get(key)
            if has_support:
                nodes[nid]["support"] = edge_support.get(key)
        for child in children:
            orient(child, nid)

    for child in (root_id, neighbor):
        orient(child, new_root, is_new_edge=True)
    return {
        "nodes": [nodes[i] for i in sorted(nodes)],
        "roots": [new_root] + [r for r in roots if r not in component],
        "max_round": int(tree.get("max_round", 0)),
    }


def _opt_int(options: dict, name: str, default: int) -> int:
    value = options.get(name, default)
    return default if value in (None, "") else int(value)


def _opt_float(options: dict, name: str, default: float) -> float:
    value = options.get(name, default)
    return default if value in (None, "") else float(value)


def _opt_bool(options: dict, name: str, default: bool) -> bool:
    value = options.get(name, default)
    if isinstance(value, bool):
        return value
    if value is None or value == "":
        return default
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on", "sim"}
    return bool(value)


def _opt_optional_int(options: dict, name: str):
    value = options.get(name)
    return None if value in (None, "") else int(value)


def build_tree_payload(
    csv_text: str,
    options: dict | None = None,
    relations_csv: str = "",
) -> dict:
    options = dict(options or {})
    model_name = str(options.get("model", "fusion")).strip().lower()
    if model_name in ("ctmc", "bm", "ou"):
        return _build_likelihood_payload(
            csv_text,
            options,
            relations_csv,
            model_name,
        )
    if model_name != "fusion":
        raise ValueError(
            "model invalido; use fusion, ctmc, bm ou ou"
        )
    return _build_fusion_payload(csv_text, options)


def _build_fusion_payload(csv_text: str, options: dict) -> dict:
    records = parse_csv_text(csv_text)
    embed_dim = _opt_int(options, "embed_dim", 128)
    polymorphism = str(options.get("polymorphism", "distribution"))
    provider = HashingEmbeddingProvider(dim=embed_dim)
    store, label_to_id = store_from_phrase_records(
        records, provider, polymorphism=polymorphism
    )
    cfg = Config(
        min_shared=_opt_int(options, "min_shared", 3),
        min_pair_shared=_opt_int(options, "min_pair_shared", 3),
        mask_policy=str(options.get("mask_policy", "union")),
        fusion=str(options.get("fusion", "centroid")),
        ordinal_reducer=str(options.get("ordinal_reducer", "pca_axis")),
        ordinal_iters=_opt_int(options, "ordinal_iters", 10),
        ordinal_scorer=str(options.get("ordinal_scorer", "strict_fraction")),
        lam=_opt_float(options, "lam", 0.5),
        geo_score=str(options.get("geo_score", "log_volume")),
        missing_policy=str(options.get("missing_policy", "available")),
        missing_penalty=_opt_float(options, "missing_penalty", 0.0),
        min_overlap=_opt_float(options, "min_overlap", 0.0),
        overlap_mode=str(options.get("overlap_mode", "pair_jaccard_mean")),
        max_state_combinations=_opt_int(options, "max_state_combinations", 64),
        pair_storage=str(options.get("pair_storage", "auto")),
        memory_budget_mb=_opt_float(options, "memory_budget_mb", 2048.0),
        pair_block_rows=_opt_int(options, "pair_block_rows", 512),
        heap_cleanup_threshold=_opt_int(options, "heap_cleanup_threshold", 200_000),
        backend=str(options.get("backend", "auto")),
        seed=_opt_int(options, "seed", 0),
    )
    max_rounds = _opt_optional_int(options, "max_rounds")
    reducer = prepare_ordinal(
        store, method=cfg.ordinal_reducer, iters=cfg.ordinal_iters
    )
    table = build_pair_table(store, cfg)
    result = Pipeline(store, reducer, cfg, table=table).run(max_rounds=max_rounds)
    labels = [None] * len(label_to_id)
    for label, index in label_to_id.items():
        labels[int(index)] = str(label)
    tree = _build_tree(labels, result.history, result.alive)
    state_sets, phrase_map = extract_state_data(csv_text)
    tree = annotate_tree(tree, state_sets, phrase_map)
    logs = _fusion_logs(
        labels,
        result.history,
        result.stats,
        result.stopped,
        H=int(store.H),
        e=int(store.e),
        n_records=len(records),
        n_alive=len(result.alive),
        backend=str(cfg.backend),
        pair_storage=str(cfg.pair_storage),
    )
    timeline = _fusion_timeline(labels, result.history, tree)
    return {
        "ok": True,
        "version": VERSION,
        "release": RELEASE_LABEL,
        "input": {
            "n_species": len(labels),
            "H": int(store.H),
            "e": int(store.e),
            "n_records": len(records),
            "polymorphism": polymorphism,
        },
        "labels": labels,
        "tree": tree,
        "logs": logs,
        "timeline": timeline,
        "result": result.to_dict(),
    }


def _build_likelihood_payload(
    csv_text: str,
    options: dict,
    relations_csv: str,
    model_name: str,
) -> dict:
    relations_text = relations_csv or str(options.get("relations_csv", ""))
    if relations_text.strip():
        relations = parse_state_relations_csv(relations_text)
    elif (
        _opt_bool(options, "use_default_relations", True)
        and DEFAULT_RELATIONS_PATH.exists()
    ):
        relations = parse_state_relations_csv(
            DEFAULT_RELATIONS_PATH.read_text(encoding="utf-8")
        )
    else:
        relations = {}
    input_data = parse_character_csv(
        csv_text,
        builtin_catalog=_builtin_catalog(),
    )
    dim = _opt_int(options, "embed_dim", 128)
    encoder = GeometricEncoder(
        input_data.catalog,
        dim=dim,
        relations=relations,
        norm_policy=str(options.get("geometry_norm_policy", "semantic")),
        default_relation=str(options.get("default_relation", "exclusive")),
        feature_dim=_opt_int(options, "geometry_feature_dim", 512),
    ).fit()
    dataset = LikelihoodDataset.from_input(input_data, encoder)
    labels = list(input_data.labels)
    n_species = len(labels)
    if model_name == "ctmc":
        model = CTMCModel(
            dataset,
            kernel=str(options.get("ctmc_kernel", "gaussian")),
            sigma=_opt_float(options, "ctmc_sigma", 1.0),
        )
    else:
        model = ContinuousTraitModel(
            dataset,
            process="bm" if model_name == "bm" else "ou",
            ou_alpha=_opt_float(options, "ou_alpha", 0.1),
            max_state_combinations=_opt_int(
                options, "max_state_combinations", 64
            ),
        )
    search = str(options.get("search", "mcmc")).strip().lower()
    seed = _opt_int(options, "seed", 0)
    initial_length = _opt_float(options, "initial_branch_length", 0.1)
    branch_sigma = _opt_float(options, "branch_sigma", 0.3)
    if search == "mcmc":
        outcome = run_mcmc(
            model,
            n_species,
            labels,
            n_steps=_opt_int(options, "mcmc_steps", 400),
            burnin=_opt_int(options, "mcmc_burnin", 100),
            n_temps=_opt_int(options, "mcmc_temps", 2),
            temp_min=_opt_float(options, "mcmc_temp_min", 0.25),
            swap_every=_opt_int(options, "mcmc_swap_every", 5),
            sample_every=_opt_int(options, "mcmc_sample_every", 5),
            nni_prob=_opt_float(options, "mcmc_nni_prob", 0.3),
            spr_prob=_opt_float(options, "mcmc_spr_prob", 0.2),
            branch_sigma=branch_sigma,
            initial_length=initial_length,
            branch_prior_sd=_opt_float(options, "branch_prior_sd", 2.0),
            seed=seed,
            consensus_threshold=_opt_float(options, "consensus_threshold", 0.5),
            timeline_max_frames=_opt_int(options, "timeline_max_frames", 12),
        )
    elif search == "ml":
        outcome = run_ml(
            model,
            n_species,
            labels,
            restarts=_opt_int(options, "ml_restarts", 2),
            iterations=_opt_int(options, "ml_iterations", 150),
            temperature_start=_opt_float(options, "ml_temperature_start", 0.5),
            temperature_end=_opt_float(options, "ml_temperature_end", 0.001),
            nni_prob=_opt_float(options, "ml_nni_prob", 0.35),
            spr_prob=_opt_float(options, "ml_spr_prob", 0.25),
            branch_sigma=branch_sigma,
            initial_length=initial_length,
            branch_prior_sd=_opt_float(options, "branch_prior_sd", 2.0),
            branch_sweeps=_opt_int(options, "ml_branch_sweeps", 1),
            seed=seed,
            bootstrap_replicates=_opt_int(options, "bootstrap_replicates", 0),
            bootstrap_restarts=_opt_int(options, "bootstrap_restarts", 1),
            bootstrap_iterations=_opt_int(options, "bootstrap_iterations", 60),
            bootstrap_branch_sweeps=_opt_int(
                options, "bootstrap_branch_sweeps", 0
            ),
            timeline_max_frames=_opt_int(options, "timeline_max_frames", 12),
        )
    else:
        raise ValueError("search deve ser mcmc ou ml")

    display = display_tree(
        outcome.tree,
        labels,
        outcome.support if outcome.support else None,
    )
    state_sets, phrase_map = extract_state_data(csv_text)
    display = annotate_tree(display, state_sets, phrase_map)
    consensus = outcome.consensus
    if consensus is not None:
        consensus = annotate_tree(consensus, state_sets, phrase_map)
    support_list = [
        {
            "clade": sorted(int(x) for x in clade),
            "probability": float(freq),
            "clade_labels": [labels[i] for i in sorted(clade)],
        }
        for clade, freq in sorted(
            outcome.support.items(),
            key=lambda item: (-item[1], sorted(item[0])),
        )
    ]
    logs = _likelihood_logs(
        outcome, dataset, encoder, model_name, search, labels
    )
    timeline = _likelihood_timeline(outcome, labels)
    timeline[-1]["tree"] = display
    n_records = sum(
        len(bucket)
        for components in input_data.observations.values()
        for bucket in components.values()
    )
    stats = {
        "model": model_name,
        "search": search,
        "log_likelihood": float(outcome.log_likelihood),
        "n_characters": int(dataset.n_characters),
        "n_species": int(n_species),
        "dim": int(dataset.dim),
        "rounds": 0,
        "ordinal_backend": "—",
        "stopped": "likelihood",
        "search_stats": outcome.stats,
        "geometry": encoder.summary(),
        "approximated_characters": list(
            getattr(model, "approximated_characters", [])
        ),
    }
    result = {
        "model": model_name,
        "search": search,
        "stats": stats,
        "history": [],
        "alive": list(display["roots"]),
        "newick": outcome.tree.newick(labels),
        "support": support_list,
        "trace": outcome.trace,
        "reconstructed_trees": outcome.stats,
    }
    return {
        "ok": True,
        "version": VERSION,
        "release": RELEASE_LABEL,
        "model": model_name,
        "search": search,
        "input": {
            "n_species": n_species,
            "H": len(encoder.state_order),
            "e": int(encoder.dim),
            "n_records": int(n_records),
            "polymorphism": "distribution",
        },
        "labels": labels,
        "tree": display,
        "consensus": consensus,
        "logs": logs,
        "timeline": timeline,
        "result": result,
    }


def _build_tree(labels: list[str], history: list[dict], alive: list[int]) -> dict:
    nodes: dict[int, dict] = {
        i: {
            "id": i,
            "label": labels[i],
            "children": [],
            "round": 0,
            "score": None,
            "score_std": None,
        }
        for i in range(len(labels))
    }
    for step, entry in enumerate(history, start=1):
        new_id = int(entry["new_id"])
        nodes[new_id] = {
            "id": new_id,
            "label": f"cluster {new_id}",
            "children": [int(x) for x in entry["triple"]],
            "round": int(entry.get("round", step)),
            "score": entry.get("score"),
            "score_std": entry.get("score_std"),
        }
    max_round = max((n["round"] for n in nodes.values()), default=0)
    return {
        "nodes": [nodes[i] for i in sorted(nodes)],
        "roots": [int(x) for x in alive],
        "max_round": int(max_round),
    }


def _label_for(node_id: int, labels: list[str]) -> str:
    if 0 <= node_id < len(labels):
        return labels[node_id]
    return f"cluster {node_id}"


def _fusion_logs(
    labels: list[str],
    history: list[dict],
    stats: dict,
    stopped: str,
    *,
    H: int,
    e: int,
    n_records: int,
    n_alive: int,
    backend: str,
    pair_storage: str,
) -> list[str]:
    lines = [
        (
            f"[início] {len(labels)} espécies; H={H}; e={e}; "
            f"{n_records} registro(s); backend={backend}; pair_storage={pair_storage}"
        )
    ]
    if not history:
        lines.append("[fusão] nenhuma rodada executada")
    for entry in history:
        triple = [int(x) for x in entry.get("triple", [])]
        names = " + ".join(
            f"{_label_for(x, labels)} [id {x}]" for x in triple
        )
        lines.append(
            (
                f"[rodada {entry.get('round')}] fusão de {names} "
                f"-> nó {entry.get('new_id')} ({entry.get('n_alive_after')} vivas); "
                f"score={float(entry.get('score', 0.0)):.4f} ± "
                f"{float(entry.get('score_std', 0.0)):.4f}; "
                f"geo={float(entry.get('geo', 0.0)):.4f} ± "
                f"{float(entry.get('geo_std', 0.0)):.4f}; "
                f"ordinal={float(entry.get('ordinal', 0.0)):.4f} ± "
                f"{float(entry.get('ordinal_std', 0.0)):.4f}; "
                f"overlap={float(entry.get('overlap', 0.0)):.3f}"
            )
        )
    lines.append(
        (
            f"[fim] rodadas={stats.get('rounds', len(history))}; "
            f"vivas={n_alive}; parada={stopped or 'concluída'}; "
            f"tempo={float(stats.get('elapsed_s', 0.0)):.3f}s"
        )
    )
    if stats.get("n_evaluations") is not None:
        lines.append(
            f"[avaliações] {stats.get('n_evaluations')} triplas avaliadas; "
            f"evaluations_reused={stats.get('evaluations_reused', '—')}"
        )
    return lines


def _fusion_timeline(
    labels: list[str],
    history: list[dict],
    final_tree: dict,
) -> list[dict]:
    nodes: dict[int, dict] = {
        i: {
            "id": i,
            "label": labels[i],
            "children": [],
            "round": 0,
            "score": None,
            "score_std": None,
        }
        for i in range(len(labels))
    }
    alive = set(range(len(labels)))
    frames: list[dict] = [
        {
            "label": "Início — componentes isolados",
            "final": False,
            "tree": {
                "nodes": [nodes[i] for i in sorted(nodes)],
                "roots": sorted(alive),
                "max_round": 0,
            },
        }
    ]
    for entry in history:
        triple = [int(x) for x in entry.get("triple", [])]
        new_id = int(entry.get("new_id"))
        nodes[new_id] = {
            "id": new_id,
            "label": f"cluster {new_id}",
            "children": triple,
            "round": int(entry.get("round", 0)),
            "score": entry.get("score"),
            "score_std": entry.get("score_std"),
        }
        alive.difference_update(triple)
        alive.add(new_id)
        frames.append(
            {
                "label": (
                    f"Rodada {entry.get('round')} — fusão de "
                    + ", ".join(_label_for(x, labels) for x in triple)
                ),
                "final": False,
                "score": entry.get("score"),
                "tree": {
                    "nodes": [nodes[i] for i in sorted(nodes)],
                    "roots": sorted(alive),
                    "max_round": int(entry.get("round", 0)),
                },
            }
        )
    frames.append(
        {
            "label": "Resultado final",
            "final": True,
            "tree": final_tree,
        }
    )
    return frames


def _likelihood_logs(
    outcome,
    dataset,
    encoder,
    model_name: str,
    search: str,
    labels: list[str],
) -> list[str]:
    summary = encoder.summary()
    counts: dict[str, int] = {}
    for relation in summary.get("relations", {}).values():
        counts[relation] = counts.get(relation, 0) + 1
    lines = [
        (
            f"[início] modelo={model_name}; busca={search}; "
            f"{len(labels)} espécies; {dataset.n_characters} caracteres variáveis; "
            f"dim={dataset.dim}"
        ),
        (
            f"[geometria] {summary.get('n_homologues')} homólogos; "
            f"{summary.get('n_subjects')} sujeitos; relações="
            + ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
        ),
    ]
    if search == "mcmc":
        stats = outcome.stats
        lines.append(
            (
                f"[MCMC] configuração: passos={stats.get('n_steps')}; "
                f"burn-in={stats.get('burnin')}; temperaturas={stats.get('n_temps')}; "
                f"amostras={stats.get('n_samples')}"
            )
        )
        for item in outcome.trace:
            lines.append(
                (
                    f"[MCMC] passo {item.get('step')}: "
                    f"log-verossimilhança da cadeia fria="
                    f"{float(item.get('log_likelihood', 0.0)):.4f}"
                )
            )
        lines.append(
            (
                f"[MCMC] aceitação={float(stats.get('acceptance_rate', 0.0)):.3f}; "
                f"trocas={float(stats.get('swap_acceptance_rate', 0.0)):.3f}"
            )
        )
    else:
        stats = outcome.stats
        lines.append(
            (
                f"[ML] configuração: reinícios={stats.get('restarts')}; "
                f"iterações={stats.get('iterations')}; "
                f"varreduras de ramo={stats.get('branch_sweeps')}; "
                f"bootstrap={stats.get('bootstrap_replicates')}"
            )
        )
        for snap in outcome.timeline:
            lines.append(
                (
                    f"[ML] {snap.get('label', 'estado')}: "
                    f"log-verossimilhança="
                    f"{float(snap.get('log_likelihood', 0.0)):.4f}"
                )
            )
    lines.append(
        (
            f"[busca] melhor log-verossimilhança="
            f"{float(outcome.log_likelihood):.4f}"
        )
    )
    if outcome.support:
        lines.append(
            (
                f"[suporte] {len(outcome.support)} clados amostrados; "
                f"consenso de maioria="
                f"{'sim' if outcome.consensus else 'não'}"
            )
        )
    else:
        lines.append(
            "[suporte] sem amostras de bootstrap/consenso"
        )
    if outcome.consensus:
        lines.append(
            (
                f"[consenso] {len(outcome.consensus.get('nodes', []))} nós; "
                f"raízes={outcome.consensus.get('roots')}"
            )
        )
    return lines


def _likelihood_timeline(outcome, labels: list[str]) -> list[dict]:
    frames: list[dict] = []
    for index, snap in enumerate(outcome.timeline or []):
        final = bool(snap.get("final"))
        tree = display_tree(
            snap["tree"],
            labels,
            outcome.support if final and outcome.support else None,
        )
        frames.append(
            {
                "label": snap.get("label", f"Quadro {index + 1}"),
                "tree": tree,
                "log_likelihood": snap.get("log_likelihood"),
                "step": snap.get("step"),
                "restart": snap.get("restart"),
                "final": final,
            }
        )
    if not frames:
        frames.append(
            {
                "label": "Resultado final",
                "tree": display_tree(
                    outcome.tree,
                    labels,
                    outcome.support if outcome.support else None,
                ),
                "log_likelihood": float(outcome.log_likelihood),
                "step": None,
                "restart": None,
                "final": True,
            }
        )
    return frames


class _Handler(BaseHTTPRequestHandler):
    server_version = "filomaid-web/1.0"

    def _send_json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _serve_file(self, rel: str) -> None:
        target = (FRONTEND_DIR / rel).resolve()
        try:
            target.relative_to(FRONTEND_DIR.resolve())
        except ValueError:
            self.send_error(404)
            return
        if not target.is_file():
            self.send_error(404)
            return
        data = target.read_bytes()
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in (
            "application/javascript",
            "application/json",
        ):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/health":
            self._send_json(
                200,
                {"ok": True, "version": VERSION, "release": RELEASE_LABEL},
            )
            return
        if path == "/api/version":
            self._send_json(
                200,
                {
                    "ok": True,
                    "name": APP_NAME,
                    "version": VERSION,
                    "version_pep440": VERSION_PEP440,
                    "release": RELEASE_LABEL,
                    "release_date": RELEASE_DATE,
                },
            )
            return
        if path == "/":
            self._serve_file("index.html")
            return
        self._serve_file(path.lstrip("/"))

    def do_POST(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path not in ("/api/tree", "/api/reroot"):
            self._send_json(404, {"ok": False, "error": "endpoint nao encontrado"})
            return
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            self._send_json(400, {"ok": False, "error": "corpo vazio"})
            return
        try:
            body = self.rfile.read(length)
            request = json.loads(body.decode("utf-8"))
            csv_text = request.get("csv_text")
            if not isinstance(csv_text, str) or not csv_text.strip():
                raise ValueError("csv_text ausente")
            if path == "/api/tree":
                payload = build_tree_payload(
                    csv_text,
                    request.get("options") or {},
                    request.get("relations_csv") or "",
                )
            else:
                tree = request.get("tree")
                root_id = request.get("root_id")
                if not isinstance(tree, dict) or root_id is None:
                    raise ValueError("tree e root_id sao obrigatorios")
                rooted = reroot_tree(tree, int(root_id))
                if csv_text:
                    state_sets, phrase_map = extract_state_data(csv_text)
                    rooted = annotate_tree(rooted, state_sets, phrase_map)
                payload = {"ok": True, "tree": rooted}
        except Exception as exc:  # erros de dados viram JSON 400
            self._send_json(
                400, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
            )
            return
        self._send_json(200, payload)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return None


def build_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, int(port)), _Handler)


def serve(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = build_server(host, port)
    print(f"FILO MAID em http://{host}:{server.server_address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":  # pragma: no cover
    serve()
