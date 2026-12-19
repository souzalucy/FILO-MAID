"""Busca filogenetica (MCMC/parallel tempering e ML/annealing/bootstrap)."""
from __future__ import annotations

import math
import time
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

from .tree import PhyloTree


@dataclass
class TreeSearchOutcome:
    tree: PhyloTree
    log_likelihood: float
    search: str
    support: dict[frozenset[int], float] = field(default_factory=dict)
    consensus: dict | None = None
    trace: list[dict] = field(default_factory=list)
    timeline: list[dict] = field(default_factory=list)
    stats: dict = field(default_factory=dict)


def support_from_trees(
    trees: list[PhyloTree],
    root: int = 0,
) -> dict[frozenset[int], float]:
    counts: Counter = Counter()
    for tree in trees:
        for clade in tree.clades(root=root):
            counts[clade] += 1
    if not trees:
        return {}
    total = float(len(trees))
    return {clade: count / total for clade, count in counts.items()}


def _clades_compatible(a: frozenset[int], b: frozenset[int]) -> bool:
    return a.isdisjoint(b) or a.issubset(b) or b.issubset(a)


def consensus_tree_display(
    support: dict[frozenset[int], float],
    n_species: int,
    labels: list[str],
    threshold: float = 0.5,
) -> dict:
    """Consenso de maioria simples (clados com suporte >= threshold).

    A arvore retornada e um dicionario de exibicao com politomias permitidas.
    """
    all_leaves = set(range(n_species))
    if n_species <= 1:
        return {
            "nodes": [
                {
                    "id": 0,
                    "label": labels[0] if labels else "0",
                    "children": [],
                    "branch_length": None,
                    "support": None,
                }
            ],
            "roots": [0],
            "max_round": 0,
        }
    base = frozenset(all_leaves - {0})
    accepted: list[frozenset[int]] = [base]
    for clade, freq in sorted(
        support.items(),
        key=lambda item: (-item[1], -len(item[0]), sorted(item[0])),
    ):
        if freq < threshold:
            continue
        if len(clade) <= 1 or len(clade) >= n_species - 1:
            continue
        if all(_clades_compatible(clade, other) for other in accepted):
            accepted.append(clade)
    # base e a raiz; clados aceitos sao organizados por inclusao minima.
    accepted_set = set(accepted)
    parent: dict[frozenset[int], frozenset[int] | None] = {}
    for clade in accepted:
        if clade == base:
            parent[clade] = None
            continue
        containers = [
            other
            for other in accepted
            if other != clade and clade < other
        ]
        parent[clade] = min(containers, key=len)
    internal_ids: dict[frozenset[int], int] = {}
    next_id = n_species
    # base e a raiz; demais ids em ordem deterministica.
    internal_ids[base] = next_id
    next_id += 1
    for clade in sorted(
        accepted,
        key=lambda item: (-len(item), sorted(item)),
    ):
        if clade == base:
            continue
        internal_ids[clade] = next_id
        next_id += 1
    children: dict[int, list[int]] = {
        internal_ids[c]: [] for c in accepted
    }
    # folhas
    for leaf in range(1, n_species):
        containing = [c for c in accepted if leaf in c]
        owner = min(containing, key=len)
        children[internal_ids[owner]].append(leaf)
    children[internal_ids[base]].append(0)
    # clados filhos
    for clade in accepted:
        p = parent[clade]
        if p is not None:
            children[internal_ids[p]].append(internal_ids[clade])
    nodes = []
    for leaf in range(n_species):
        nodes.append(
            {
                "id": leaf,
                "label": labels[leaf] if leaf < len(labels) else str(leaf),
                "children": [],
                "branch_length": None,
                "support": None,
            }
        )
    for clade in accepted:
        node_id = internal_ids[clade]
        kids = sorted(
            children[node_id],
            key=lambda x: (
                min(x if x < n_species else children[x]) if x >= n_species else x
            ),
        )
        nodes.append(
            {
                "id": node_id,
                "label": f"consenso {node_id}",
                "children": kids,
                "branch_length": None,
                "support": 1.0 if clade == base else float(support.get(clade, 0.0)),
            }
        )
    root_id = internal_ids[base]
    return {
        "nodes": sorted(nodes, key=lambda node: node["id"]),
        "roots": [root_id],
        "max_round": 0,
    }


def display_tree(
    tree: PhyloTree,
    labels: list[str],
    support: dict[frozenset[int], float] | None = None,
    root_node: int | None = None,
) -> dict:
    """Converte PhyloTree para o formato de exibicao do frontend."""
    n = tree.n
    if n == 1:
        return {
            "nodes": [
                {
                    "id": 0,
                    "label": labels[0] if labels else "0",
                    "children": [],
                    "branch_length": None,
                    "support": None,
                }
            ],
            "roots": [0],
            "max_round": 0,
        }
    if n == 2:
        root = 2
        half = tree.adj[0][1] / 2.0
        return {
            "nodes": [
                {
                    "id": 0,
                    "label": labels[0] if labels else "0",
                    "children": [],
                    "branch_length": half,
                    "support": None,
                },
                {
                    "id": 1,
                    "label": labels[1] if labels else "1",
                    "children": [],
                    "branch_length": half,
                    "support": None,
                },
                {
                    "id": root,
                    "label": "raiz",
                    "children": [0, 1],
                    "branch_length": None,
                    "support": None,
                },
            ],
            "roots": [root],
            "max_round": 0,
        }
    root = n if root_node is None else int(root_node)
    _, parent, _ = tree.orient(root)
    nodes = []
    for node in sorted(tree.adj):
        children = [
            int(neighbor)
            for neighbor in tree.adj[node]
            if neighbor != parent.get(node)
        ]
        branch_length = (
            None
            if node == root
            else float(tree.adj[node][parent[node]])
        )
        node_support = None
        if (
            support is not None
            and node != root
            and node >= tree.n
            and parent.get(node) is not None
        ):
            key = tree.split_key_for_edge(
                (node, parent[node]), root=0
            )
            if 1 < len(key) < n - 1:
                node_support = float(support.get(key, 0.0))
        nodes.append(
            {
                "id": int(node),
                "label": labels[node] if node < n else f"nó {node}",
                "children": children,
                "branch_length": branch_length,
                "support": node_support,
                "round": 0,
                "score": None,
                "score_std": None,
            }
        )
    return {
        "nodes": nodes,
        "roots": [root],
        "max_round": 0,
    }


def _log_branch_prior(
    tree: PhyloTree,
    prior_mean: float,
    prior_sd: float,
) -> float:
    if prior_sd <= 0:
        return 0.0
    total = 0.0
    for nbrs in tree.adj.values():
        for length in nbrs.values():
            if length <= 0:
                return -float("inf")
            z = (math.log(length) - prior_mean) / prior_sd
            total -= 0.5 * z * z
    return 0.5 * total  # cada aresta contada duas vezes


def _choose_move(
    tree: PhyloTree,
    rng: np.random.Generator,
    nni_prob: float,
    spr_prob: float,
    branch_prob: float,
) -> str:
    if tree.n < 4:
        return "length"
    draw = float(rng.random())
    if draw < nni_prob:
        return "nni"
    if draw < nni_prob + spr_prob:
        return "spr"
    return "length"


def _propose(
    tree: PhyloTree,
    rng: np.random.Generator,
    move: str,
    branch_sigma: float,
) -> tuple[PhyloTree, dict]:
    if move == "nni":
        return tree.nni_proposal(rng)
    if move == "spr":
        return tree.spr_proposal(rng)
    return tree.branch_length_proposal(rng, sigma=branch_sigma)


def run_mcmc(
    model,
    n_species: int,
    labels: list[str],
    *,
    n_steps: int = 600,
    burnin: int = 150,
    n_temps: int = 2,
    temp_min: float = 0.25,
    swap_every: int = 5,
    sample_every: int = 5,
    nni_prob: float = 0.3,
    spr_prob: float = 0.2,
    branch_sigma: float = 0.3,
    initial_length: float = 0.1,
    branch_prior_sd: float = 2.0,
    initial_tree: PhyloTree | None = None,
    seed: int = 0,
    consensus_threshold: float = 0.5,
    timeline_max_frames: int = 12,
) -> TreeSearchOutcome:
    rng = np.random.default_rng(int(seed) + 101)
    n_steps = int(n_steps)
    burnin = max(0, min(int(burnin), n_steps - 1))
    n_temps = max(1, int(n_temps))
    priors = (
        np.linspace(1.0, 1.0, n_temps)
        if n_temps == 1
        else np.geomspace(1.0, float(temp_min), n_temps)
    )
    prior_mean = math.log(max(float(initial_length), 1e-8))
    if initial_tree is not None:
        base_tree = initial_tree.copy()
        trees = [base_tree.copy() for _ in range(n_temps)]
    else:
        trees = [
            PhyloTree.random_tree(
                n_species,
                rng=rng,
                initial_length=initial_length,
            )
            for _ in range(n_temps)
        ]
    log_likes = [float(model.log_likelihood(t)) for t in trees]
    log_priors = [
        _log_branch_prior(t, prior_mean, branch_prior_sd) for t in trees
    ]
    samples: list[PhyloTree] = []
    trace: list[dict] = []
    accepted = 0
    proposed = 0
    swaps_attempted = 0
    swaps_accepted = 0
    best_tree = trees[0].copy()
    best_logl = log_likes[0]
    trace_every = max(1, n_steps // 100)
    cold = int(np.argmax(priors))
    timeline: list[dict] = []
    if timeline_max_frames > 0:
        timeline.append(
            {
                "tree": trees[cold].copy(),
                "log_likelihood": float(log_likes[cold]),
                "label": "Início (árvore inicial)",
                "step": 0,
                "final": False,
            }
        )
    frame_interval = max(
        1,
        max(1, n_steps - burnin) // max(1, timeline_max_frames - 2),
    ) if timeline_max_frames > 2 else max(1, n_steps - burnin)
    frame_cap = max(1, timeline_max_frames - 1)
    for step in range(n_steps):
        for chain in range(n_temps):
            tree = trees[chain]
            move = _choose_move(
                tree, rng, nni_prob, spr_prob, 1.0 - nni_prob - spr_prob
            )
            candidate, _ = _propose(
                tree, rng, move, branch_sigma
            )
            candidate_logl = float(model.log_likelihood(candidate))
            candidate_prior = _log_branch_prior(
                candidate, prior_mean, branch_prior_sd
            )
            log_alpha = (
                priors[chain] * (candidate_logl - log_likes[chain])
                + (candidate_prior - log_priors[chain])
            )
            proposed += 1
            if math.log(max(float(rng.random()), 1e-300)) < log_alpha:
                trees[chain] = candidate
                log_likes[chain] = candidate_logl
                log_priors[chain] = candidate_prior
                accepted += 1
        if step % max(1, swap_every) == 0 and n_temps > 1:
            order = list(range(n_temps))
            rng.shuffle(order)
            for i in range(0, n_temps - 1, 2):
                a = order[i]
                b = order[i + 1]
                if priors[a] < priors[b]:
                    a, b = b, a
                swaps_attempted += 1
                delta = (priors[a] - priors[b]) * (
                    log_likes[b] - log_likes[a]
                )
                if math.log(max(float(rng.random()), 1e-300)) < delta:
                    trees[a], trees[b] = trees[b], trees[a]
                    log_likes[a], log_likes[b] = log_likes[b], log_likes[a]
                    log_priors[a], log_priors[b] = log_priors[b], log_priors[a]
                    swaps_accepted += 1
        cold = int(np.argmax(priors))
        if step >= burnin:
            if step == burnin or (step - burnin) % max(1, sample_every) == 0:
                samples.append(trees[cold].copy())
            if log_likes[cold] > best_logl:
                best_logl = log_likes[cold]
                best_tree = trees[cold].copy()
            if (
                timeline_max_frames > 0
                and len(timeline) < frame_cap
                and (step == burnin or (step - burnin) % frame_interval == 0)
            ):
                timeline.append(
                    {
                        "tree": trees[cold].copy(),
                        "log_likelihood": float(log_likes[cold]),
                        "label": f"MCMC passo {step}",
                        "step": step,
                        "final": False,
                    }
                )
        if step % trace_every == 0:
            trace.append(
                {
                    "step": step,
                    "log_likelihood": float(log_likes[cold]),
                }
            )
    if not samples:
        samples.append(best_tree.copy())
    support = support_from_trees(samples, root=0)
    consensus = consensus_tree_display(
        support, n_species, labels, threshold=consensus_threshold
    )
    if timeline_max_frames > 0:
        timeline.append(
            {
                "tree": best_tree.copy(),
                "log_likelihood": float(best_logl),
                "label": "Resultado final (melhor árvore)",
                "step": n_steps,
                "final": True,
            }
        )
    stats = {
        "model_search": "mcmc",
        "n_steps": n_steps,
        "burnin": burnin,
        "n_temps": n_temps,
        "temp_min": float(temp_min),
        "n_samples": len(samples),
        "nni_prob": nni_prob,
        "spr_prob": spr_prob,
        "acceptance_rate": accepted / proposed if proposed else 0.0,
        "swap_acceptance_rate": (
            swaps_accepted / swaps_attempted
            if swaps_attempted
            else 0.0
        ),
        "best_log_likelihood": float(best_logl),
        "support_threshold": float(consensus_threshold),
    }
    return TreeSearchOutcome(
        tree=best_tree,
        log_likelihood=float(best_logl),
        search="mcmc",
        support=support,
        consensus=consensus,
        trace=trace,
        timeline=timeline,
        stats=stats,
    )


def optimize_branch_lengths(
    model,
    tree: PhyloTree,
    *,
    rng: np.random.Generator | None = None,
    sweeps: int = 1,
    factors: tuple[float, ...] = (0.5, 0.75, 1.25, 2.0),
    prior_mean: float = 0.0,
    prior_sd: float | None = None,
    initial_length: float = 0.1,
) -> tuple[PhyloTree, float, float]:
    """Busca coordenada simples nos comprimentos de ramo."""
    best = tree.copy()
    best_logl = float(model.log_likelihood(best))
    if prior_sd is not None:
        prior_mean = math.log(max(float(initial_length), 1e-8))
    best_prior = _log_branch_prior(best, prior_mean, prior_sd or 0.0)
    if sweeps <= 0:
        return best, best_logl, best_prior
    for _ in range(int(sweeps)):
        improved = False
        for u, v in best.edges():
            current = best.adj[u][v]
            local_best = best_logl
            local_prior = best_prior
            local_length = current
            for factor in factors:
                candidate_length = float(
                    np.clip(current * float(factor), 1e-5, 1e4)
                )
                if math.isclose(candidate_length, current, rel_tol=1e-12):
                    continue
                candidate = best.copy()
                candidate.adj[u][v] = candidate_length
                candidate.adj[v][u] = candidate_length
                candidate_logl = float(model.log_likelihood(candidate))
                candidate_prior = _log_branch_prior(
                    candidate, prior_mean, prior_sd or 0.0
                )
                if candidate_logl + candidate_prior > local_best + local_prior:
                    local_best = candidate_logl
                    local_prior = candidate_prior
                    local_length = candidate_length
            if not math.isclose(local_length, current, rel_tol=1e-12):
                best.adj[u][v] = local_length
                best.adj[v][u] = local_length
                best_logl = local_best
                best_prior = local_prior
                improved = True
        if not improved:
            break
    return best, float(best_logl), float(best_prior)


def _ml_core(
    model,
    n_species: int,
    rng: np.random.Generator,
    *,
    restarts: int,
    iterations: int,
    temperature_start: float,
    temperature_end: float,
    nni_prob: float,
    spr_prob: float,
    branch_sigma: float,
    initial_length: float,
    branch_prior_sd: float,
    branch_sweeps: int,
    initial_tree: PhyloTree | None = None,
    snapshots: list[dict] | None = None,
    snapshot_stride: int = 1,
    snapshot_limit: int = 0,
) -> tuple[PhyloTree, float, list[dict]]:
    prior_mean = math.log(max(float(initial_length), 1e-8))
    best_tree: PhyloTree | None = None
    best_logl = -float("inf")
    trace: list[dict] = []
    for restart in range(max(1, int(restarts))):
        if restart == 0 and initial_tree is not None:
            tree = initial_tree.copy()
        else:
            tree = PhyloTree.random_tree(
                n_species, rng=rng, initial_length=initial_length
            )
        logl = float(model.log_likelihood(tree))
        prior = _log_branch_prior(tree, prior_mean, branch_prior_sd)
        local_best = tree.copy()
        local_best_logl = logl
        local_snapshots = 0
        if snapshots is not None:
            snapshots.append(
                {
                    "tree": tree.copy(),
                    "log_likelihood": float(logl),
                    "label": f"ML reinício {restart + 1} · início",
                    "restart": restart,
                    "step": 0,
                    "final": False,
                }
            )
            local_snapshots += 1
        for iteration in range(max(0, int(iterations))):
            if iterations <= 1:
                temperature = float(temperature_start)
            else:
                fraction = iteration / (iterations - 1)
                temperature = float(
                    temperature_start
                    * (temperature_end / temperature_start) ** fraction
                )
            move = _choose_move(
                tree, rng, nni_prob, spr_prob, 1.0 - nni_prob - spr_prob
            )
            candidate, _ = _propose(tree, rng, move, branch_sigma)
            candidate_logl = float(model.log_likelihood(candidate))
            candidate_prior = _log_branch_prior(
                candidate, prior_mean, branch_prior_sd
            )
            current_score = logl + prior
            candidate_score = candidate_logl + candidate_prior
            delta = candidate_score - current_score
            if delta >= 0 or math.log(
                max(float(rng.random()), 1e-300)
            ) < delta / max(temperature, 1e-12):
                tree = candidate
                logl = candidate_logl
                prior = candidate_prior
                if candidate_logl > local_best_logl:
                    local_best = candidate.copy()
                    local_best_logl = candidate_logl
            if (
                snapshots is not None
                and local_snapshots < max(1, int(snapshot_limit))
                and (iteration + 1) % max(1, int(snapshot_stride)) == 0
            ):
                snapshots.append(
                    {
                        "tree": tree.copy(),
                        "log_likelihood": float(logl),
                        "label": (
                            f"ML reinício {restart + 1} · iteração {iteration + 1}"
                        ),
                        "restart": restart,
                        "step": iteration + 1,
                        "final": False,
                    }
                )
                local_snapshots += 1
        if branch_sweeps > 0:
            local_best, local_best_logl, _ = optimize_branch_lengths(
                model,
                local_best,
                sweeps=branch_sweeps,
                prior_mean=prior_mean,
                prior_sd=branch_prior_sd,
                initial_length=initial_length,
            )
        if snapshots is not None:
            snapshots.append(
                {
                    "tree": local_best.copy(),
                    "log_likelihood": float(local_best_logl),
                    "label": f"ML reinício {restart + 1} · melhor local",
                    "restart": restart,
                    "step": int(iterations),
                    "final": False,
                }
            )
        trace.append(
            {
                "restart": restart,
                "log_likelihood": float(local_best_logl),
            }
        )
        if local_best_logl > best_logl:
            best_logl = local_best_logl
            best_tree = local_best.copy()
    assert best_tree is not None
    if snapshots is not None:
        snapshots.append(
            {
                "tree": best_tree.copy(),
                "log_likelihood": float(best_logl),
                "label": "Resultado final (ML)",
                "restart": None,
                "step": None,
                "final": True,
            }
        )
    return best_tree, float(best_logl), trace


def run_ml(
    model,
    n_species: int,
    labels: list[str],
    *,
    restarts: int = 3,
    iterations: int = 250,
    temperature_start: float = 0.5,
    temperature_end: float = 0.001,
    nni_prob: float = 0.35,
    spr_prob: float = 0.25,
    branch_sigma: float = 0.35,
    initial_length: float = 0.1,
    branch_prior_sd: float = 2.0,
    branch_sweeps: int = 1,
    initial_tree: PhyloTree | None = None,
    seed: int = 0,
    bootstrap_replicates: int = 0,
    bootstrap_restarts: int = 1,
    bootstrap_iterations: int = 100,
    bootstrap_branch_sweeps: int = 0,
    timeline_max_frames: int = 12,
) -> TreeSearchOutcome:
    rng = np.random.default_rng(int(seed) + 202)
    snapshots: list[dict] | None = [] if timeline_max_frames > 0 else None
    snapshot_limit = max(
        1, int(timeline_max_frames) // max(1, int(restarts))
    ) if timeline_max_frames > 0 else 0
    snapshot_stride = max(
        1, int(iterations) // max(1, snapshot_limit)
    ) if snapshot_limit else 1
    tree, logl, trace = _ml_core(
        model,
        n_species,
        rng,
        restarts=restarts,
        iterations=iterations,
        temperature_start=temperature_start,
        temperature_end=temperature_end,
        nni_prob=nni_prob,
        spr_prob=spr_prob,
        branch_sigma=branch_sigma,
        initial_length=initial_length,
        branch_prior_sd=branch_prior_sd,
        branch_sweeps=branch_sweeps,
        initial_tree=initial_tree,
        snapshots=snapshots,
        snapshot_stride=snapshot_stride,
        snapshot_limit=snapshot_limit,
    )
    support: dict[frozenset[int], float] = {}
    consensus = None
    bootstrap_trees: list[PhyloTree] = []
    if bootstrap_replicates and bootstrap_replicates > 0:
        n_char = len(model.dataset.characters)
        for _ in range(int(bootstrap_replicates)):
            counts = rng.multinomial(n_char, np.full(n_char, 1.0 / n_char))
            boot_model = model.clone_with_weights(counts.astype(np.float64))
            boot_tree, _, _ = _ml_core(
                boot_model,
                n_species,
                rng,
                restarts=bootstrap_restarts,
                iterations=bootstrap_iterations,
                temperature_start=temperature_start,
                temperature_end=temperature_end,
                nni_prob=nni_prob,
                spr_prob=spr_prob,
                branch_sigma=branch_sigma,
                initial_length=initial_length,
                branch_prior_sd=branch_prior_sd,
                branch_sweeps=bootstrap_branch_sweeps,
            )
            bootstrap_trees.append(boot_tree)
        support = support_from_trees(bootstrap_trees, root=0)
        consensus = consensus_tree_display(
            support, n_species, labels, threshold=0.5
        )
    stats = {
        "model_search": "ml",
        "restarts": int(restarts),
        "iterations": int(iterations),
        "temperature_start": float(temperature_start),
        "temperature_end": float(temperature_end),
        "bootstrap_replicates": int(bootstrap_replicates),
        "branch_sweeps": int(branch_sweeps),
        "best_log_likelihood": float(logl),
    }
    return TreeSearchOutcome(
        tree=tree,
        log_likelihood=float(logl),
        search="ml",
        support=support,
        consensus=consensus,
        trace=trace,
        timeline=list(snapshots or []),
        stats=stats,
    )
