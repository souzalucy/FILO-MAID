"""Dados e modelos de verossimilhanca filogenetica baseados em embeddings.

Modelo A: CTMC sobre estados discretos, com taxas derivadas da geometria
dos embeddings.
Modelo B: movimento browniano (BM) ou Ornstein-Uhlenbeck (OU) sobre os
vetores de estado, com verossimilhanca gaussiana e variancia por homologo
perfilada analiticamente.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .geometry import GeometricEncoder
from .state_data import CharacterInput
from .tree import PhyloTree


@dataclass
class Character:
    homologue: int
    states: list[str]
    state_vectors: np.ndarray  # k x e
    observed: dict[int, tuple[np.ndarray, np.ndarray]]
    relation: str


class LikelihoodDataset:
    def __init__(
        self,
        labels: list[str],
        characters: list[Character],
        dim: int,
    ):
        self.labels = list(labels)
        self.characters = list(characters)
        self.dim = int(dim)

    @property
    def n_species(self) -> int:
        return len(self.labels)

    @property
    def n_characters(self) -> int:
        return len(self.characters)

    @classmethod
    def from_input(
        cls,
        data: CharacterInput,
        encoder: GeometricEncoder,
        min_observed_species: int = 2,
    ) -> "LikelihoodDataset":
        n_species = len(data.labels)
        observations = data.observations
        all_h = sorted(
            {
                h
                for comp in observations.values()
                for h in comp
            }
        )
        characters: list[Character] = []
        for h in all_h:
            states = encoder.state_order.get(h)
            if states is None:
                states = sorted(
                    state
                    for (homologue, state) in data.catalog
                    if homologue == h
                )
            if not states:
                continue
            state_vectors = np.vstack(
                [encoder.vector(h, state) for state in states]
            )
            index = {state: i for i, state in enumerate(states)}
            observed: dict[int, tuple[np.ndarray, np.ndarray]] = {}
            observed_states: set[str] = set()
            for sid in range(n_species):
                bucket = observations.get(sid, {}).get(h)
                if not bucket:
                    continue
                entries = [(s, float(w)) for s, w in bucket.items() if w > 0 and s in index]
                if not entries:
                    continue
                indices = np.asarray(
                    [index[s] for s, _ in entries], dtype=np.int64
                )
                weights = np.asarray([w for _, w in entries], dtype=np.float64)
                total = float(weights.sum())
                if total <= 0:
                    continue
                weights /= total
                observed[sid] = (indices, weights)
                observed_states.update(s for s, _ in entries)
            # Caracteres sem sinal de topologia (estado unico observado ou
            # menos de duas especies observadas) sao omitidos dos modelos.
            if len(observed) < min_observed_species or len(observed_states) < 2:
                continue
            characters.append(
                Character(
                    homologue=h,
                    states=list(states),
                    state_vectors=state_vectors,
                    observed=observed,
                    relation=encoder.relation_by_h.get(h, "exclusive"),
                )
            )
        if not characters:
            raise ValueError(
                "nenhum homologo variavel com estados observados suficiente "
                "para os modelos A/B"
            )
        return cls(
            labels=list(data.labels),
            characters=characters,
            dim=int(encoder.dim),
        )


def _logsumexp(values: np.ndarray) -> float:
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return -float("inf")
    maximum = float(finite.max())
    return maximum + math.log(
        float(np.exp(finite - maximum).sum())
    )


def _profile_bm_loglik(K: np.ndarray, y: np.ndarray) -> float:
    """Perfil de variancia para y_i ~ N(0, V K), com e dimensoes."""
    m2, e = y.shape
    if m2 < 1 or e < 1:
        return 0.0
    if np.any(~np.isfinite(K)) or np.any(~np.isfinite(y)):
        return -float("inf")
    jitter = 1e-10 * max(1.0, float(np.mean(np.diag(K))))
    K = K + np.eye(m2) * jitter
    sign, logdet = np.linalg.slogdet(K)
    if sign <= 0 or not np.isfinite(logdet):
        return -float("inf")
    try:
        solved = np.linalg.solve(K, y)
    except np.linalg.LinAlgError:
        return -float("inf")
    Q = float(np.sum(y * solved))
    total = m2 * e
    V = Q / total
    if not np.isfinite(V) or V <= 1e-300:
        return -float("inf")
    constant = total * math.log(2.0 * math.pi)
    return -0.5 * (
        constant + e * float(logdet) + total * math.log(V) + total
    )


def _profile_ou_loglik(K: np.ndarray, X: np.ndarray) -> float:
    """Perfil de variancia e media para X_i ~ N(mu, V K), e dimensoes."""
    m, e = X.shape
    if m < 2 or e < 1:
        return 0.0
    if np.any(~np.isfinite(K)) or np.any(~np.isfinite(X)):
        return -float("inf")
    jitter = 1e-10 * max(1.0, float(np.mean(np.diag(K))))
    K = K + np.eye(m) * jitter
    sign, logdet = np.linalg.slogdet(K)
    if sign <= 0 or not np.isfinite(logdet):
        return -float("inf")
    ones = np.ones(m, dtype=np.float64)
    try:
        w = np.linalg.solve(K, ones)
        denom = float(ones @ w)
        if denom <= 0:
            return -float("inf")
        weights = w / denom
        mu = weights @ X
        residual = X - mu[None, :]
        solved = np.linalg.solve(K, residual)
    except np.linalg.LinAlgError:
        return -float("inf")
    Q = float(np.sum(residual * solved))
    total = m * e
    V = Q / total
    if not np.isfinite(V) or V <= 1e-300:
        return -float("inf")
    constant = total * math.log(2.0 * math.pi)
    return -0.5 * (
        constant + e * float(logdet) + total * math.log(V) + total
    )


def _affine_coordinates(vectors: np.ndarray) -> np.ndarray:
    """Projeta os estados no espaco afim que eles efetivamente ocupam.

    Sem essa reducao, dimensoes do embedding que sao identicas em todos os
    estados (variancia zero) inflariam a verossimilhanca gaussiana com a
    variancia perfilada, especialmente no modelo B.
    """
    centered = vectors - vectors.mean(axis=0, keepdims=True)
    if centered.shape[1] == 0:
        return np.zeros((vectors.shape[0], 0), dtype=np.float64)
    _, singular, vt = np.linalg.svd(centered, full_matrices=False)
    if singular.size == 0:
        return np.zeros((vectors.shape[0], 0), dtype=np.float64)
    tolerance = max(centered.shape) * np.finfo(np.float64).eps * singular[0]
    tolerance = max(tolerance, 1e-12)
    rank = int(np.sum(singular > tolerance))
    if rank == 0:
        return np.zeros((vectors.shape[0], 0), dtype=np.float64)
    basis = vt[:rank]
    return centered @ basis.T


class CTMCModel:
    """Modelo A: CTMC de estados com Q_h derivada dos embeddings."""

    name = "ctmc"

    def __init__(
        self,
        dataset: LikelihoodDataset,
        kernel: str = "gaussian",
        sigma: float = 1.0,
        character_weights: np.ndarray | None = None,
        stationary: str = "uniform",
    ):
        if kernel not in ("gaussian", "uniform"):
            raise ValueError("kernel CTMC deve ser gaussian ou uniform")
        if sigma <= 0:
            raise ValueError("sigma do CTMC deve ser > 0")
        self.dataset = dataset
        self.kernel = kernel
        self.sigma = float(sigma)
        self.stationary = stationary
        weights = (
            np.ones(len(dataset.characters), dtype=np.float64)
            if character_weights is None
            else np.asarray(character_weights, dtype=np.float64)
        )
        if weights.shape != (len(dataset.characters),):
            raise ValueError("character_weights com tamanho invalido")
        self.character_weights = weights
        self._leaf_matrices: list[np.ndarray] = []
        self._groups: list[dict] = []
        self._prepare()

    def _build_q(self, vectors: np.ndarray) -> np.ndarray:
        k = vectors.shape[0]
        if k < 2:
            return np.zeros((1, 1), dtype=np.float64)
        diff = vectors[:, None, :] - vectors[None, :, :]
        dist2 = np.sum(diff * diff, axis=2)
        if self.kernel == "gaussian":
            rates = np.exp(-dist2 / (2.0 * self.sigma * self.sigma))
        else:
            rates = np.ones((k, k), dtype=np.float64)
        np.fill_diagonal(rates, 0.0)
        q = rates.copy()
        np.fill_diagonal(q, -q.sum(axis=1))
        return q

    def _prepare(self) -> None:
        n = self.dataset.n_species
        groups: dict[tuple, dict] = {}
        for char_index, char in enumerate(self.dataset.characters):
            k = len(char.states)
            leaf = np.ones((n, k), dtype=np.float64)
            for sid, (indices, weights) in char.observed.items():
                leaf[sid, :] = 0.0
                leaf[sid, indices] = weights
            self._leaf_matrices.append(leaf)
            q = self._build_q(char.state_vectors)
            eigvals, eigvecs = np.linalg.eigh(q)
            eigvals = np.minimum(eigvals, 0.0)
            key = (k, tuple(np.round(q, 12).ravel()))
            if key not in groups:
                groups[key] = {
                    "k": k,
                    "eigvals": eigvals,
                    "eigvecs": eigvecs,
                    "indices": [],
                }
            groups[key]["indices"].append(char_index)
        self._groups = []
        for group in groups.values():
            indices = np.asarray(group["indices"], dtype=np.int64)
            stacked = np.stack([self._leaf_matrices[i] for i in indices], axis=0)
            self._groups.append(
                {
                    "k": group["k"],
                    "eigvals": group["eigvals"],
                    "eigvecs": group["eigvecs"],
                    "indices": indices,
                    "leaf_stack": stacked,
                }
            )

    def _transition_cache(
        self,
        group: dict,
        lengths: np.ndarray,
    ) -> dict[float, np.ndarray]:
        cache: dict[float, np.ndarray] = {}
        eigvals = group["eigvals"]
        eigvecs = group["eigvecs"]
        for length in np.unique(lengths):
            key = float(length)
            if key in cache:
                continue
            factors = np.exp(eigvals * key)
            cache[key] = (eigvecs * factors[None, :]) @ eigvecs.T
        return cache

    def log_likelihood(self, tree: PhyloTree) -> float:
        n = self.dataset.n_species
        if tree.n != n:
            raise ValueError("arvore e dados com numeros de especies diferentes")
        if n == 1:
            root = 0
        elif n == 2:
            root = 0
        else:
            root = n
        _, parent, postorder = tree.orient(root)
        children: dict[int, list[int]] = {node: [] for node in tree.adj}
        lengths: list[float] = []
        for node, parent_node in parent.items():
            if parent_node != -1:
                children[parent_node].append(node)
                lengths.append(tree.adj[node][parent_node])
        all_lengths = np.asarray(lengths, dtype=np.float64)
        total = 0.0
        for group in self._groups:
            k = group["k"]
            indices = group["indices"]
            clv = np.ones(
                (len(indices), len(tree.adj), k), dtype=np.float64
            )
            for node in range(n):
                clv[:, node, :] = group["leaf_stack"][:, node, :]
            transition = self._transition_cache(group, all_lengths)
            for node in postorder:
                for child in children[node]:
                    P = transition[float(tree.adj[node][child])]
                    message = clv[:, child, :] @ P.T
                    clv[:, node, :] *= message
            pi = np.full(k, 1.0 / k, dtype=np.float64)
            likelihoods = clv[:, root, :] @ pi
            logs = np.log(np.maximum(likelihoods, 1e-300))
            weights = self.character_weights[indices]
            total += float(np.sum(weights * logs))
        return total

    def clone_with_weights(self, weights: np.ndarray) -> "CTMCModel":
        return CTMCModel(
            self.dataset,
            kernel=self.kernel,
            sigma=self.sigma,
            character_weights=weights,
            stationary=self.stationary,
        )


class ContinuousTraitModel:
    """Modelo B: BM ou OU sobre os vetores de estado dos embeddings."""

    name = "continuous"

    def __init__(
        self,
        dataset: LikelihoodDataset,
        process: str = "bm",
        ou_alpha: float = 0.1,
        character_weights: np.ndarray | None = None,
        max_state_combinations: int = 64,
    ):
        if process not in ("bm", "ou"):
            raise ValueError("process deve ser bm ou ou")
        if process == "ou" and ou_alpha <= 0:
            raise ValueError("ou_alpha deve ser > 0")
        self.dataset = dataset
        self.process = process
        self.ou_alpha = float(ou_alpha)
        self.max_state_combinations = int(max_state_combinations)
        weights = (
            np.ones(len(dataset.characters), dtype=np.float64)
            if character_weights is None
            else np.asarray(character_weights, dtype=np.float64)
        )
        if weights.shape != (len(dataset.characters),):
            raise ValueError("character_weights com tamanho invalido")
        self.character_weights = weights
        self._specs: list[dict] = []
        self.approximated_characters: list[int] = []
        self._prepare()

    def _prepare(self) -> None:
        for char_index, char in enumerate(self.dataset.characters):
            observed_sids = sorted(char.observed)
            if len(observed_sids) < 2:
                continue
            reduced = _affine_coordinates(char.state_vectors)
            if reduced.shape[1] == 0:
                self.approximated_characters.append(char.homologue)
                continue
            options: dict[int, list[tuple[np.ndarray, float]]] = {}
            total_combos = 1
            for sid in observed_sids:
                indices, weights = char.observed[sid]
                choices = [
                    (reduced[int(idx)].copy(), float(weight))
                    for idx, weight in zip(indices, weights)
                ]
                options[sid] = choices
                total_combos *= len(choices)
            approximated = False
            if total_combos > self.max_state_combinations:
                approximated = True
                for sid in observed_sids:
                    choices = options[sid]
                    mean = sum(
                        vector * weight for vector, weight in choices
                    )
                    options[sid] = [(mean, 1.0)]
                total_combos = 1
                self.approximated_characters.append(char.homologue)

            if self.process == "bm":
                deterministic = [
                    sid for sid in observed_sids
                    if len(options[sid]) == 1
                ]
                reference = deterministic[0] if deterministic else observed_sids[0]
                order = [reference] + [
                    sid for sid in observed_sids if sid != reference
                ]
            else:
                order = list(observed_sids)

            # Gera as combinacoes de estados (mistura) para as especies
            # observadas; cada combinacao recebe o produto dos pesos.
            combinations: list[tuple[list[int], float]] = [([], 1.0)]
            for sid in order:
                next_combinations: list[tuple[list[int], float]] = []
                for chosen, log_weight in combinations:
                    for choice_index, (_, weight) in enumerate(options[sid]):
                        next_combinations.append(
                            (
                                chosen + [choice_index],
                                log_weight + math.log(max(weight, 1e-300)),
                            )
                        )
                combinations = next_combinations
            traits = []
            log_weights = []
            for chosen, log_weight in combinations:
                rows = [
                    options[sid][choice][0]
                    for sid, choice in zip(order, chosen)
                ]
                traits.append(np.vstack(rows))
                log_weights.append(log_weight)
            self._specs.append(
                {
                    "char_index": char_index,
                    "order": order,
                    "traits": np.stack(traits, axis=0),
                    "log_weights": np.asarray(log_weights, dtype=np.float64),
                    "approximated": approximated,
                }
            )

    def log_likelihood(self, tree: PhyloTree) -> float:
        n = self.dataset.n_species
        if tree.n != n:
            raise ValueError("arvore e dados com numeros de especies diferentes")
        distances = tree.leaf_distances()
        total = 0.0
        for spec in self._specs:
            char_index = spec["char_index"]
            order = spec["order"]
            traits = spec["traits"]
            combinations = traits.shape[0]
            if self.process == "bm":
                if len(order) < 2:
                    continue
                reference = order[0]
                others = order[1:]
                sub = distances[np.ix_(others, others)]
                d_ref = distances[reference, others]
                # Cov(y_i,y_j) com y_i = x_i - x_ref.
                K = 0.5 * (
                    d_ref[:, None] + d_ref[None, :] - sub
                )
                y = traits[:, 1:, :] - traits[:, :1, :]
                log_likelihoods = np.empty(combinations, dtype=np.float64)
                for index in range(combinations):
                    log_likelihoods[index] = _profile_bm_loglik(
                        K, y[index]
                    )
            else:
                if len(order) < 2:
                    continue
                K = np.exp(-self.ou_alpha * distances[np.ix_(order, order)])
                log_likelihoods = np.empty(combinations, dtype=np.float64)
                for index in range(combinations):
                    log_likelihoods[index] = _profile_ou_loglik(
                        K, traits[index]
                    )
            logs = spec["log_weights"] + log_likelihoods
            char_logl = _logsumexp(logs)
            total += float(self.character_weights[char_index] * char_logl)
        return total

    def clone_with_weights(
        self,
        weights: np.ndarray,
    ) -> "ContinuousTraitModel":
        return ContinuousTraitModel(
            self.dataset,
            process=self.process,
            ou_alpha=self.ou_alpha,
            character_weights=weights,
            max_state_combinations=self.max_state_combinations,
        )
