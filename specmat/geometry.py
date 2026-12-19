"""Geometria de estados e encoder textual proprio.

O modulo implementa duas camadas:

1. leitura de metadados por homologo (`relation=exclusive|ordered|continuous`);
2. um encoder textual treinavel/ajustavel (features hashed + SVD) que projeta
   os estados em direcoes geometricamente restritas:

   - `exclusive`: direcoes ortonormais (produto interno zero entre estados);
   - `continuous`: vertices de um simplex regular (distancia maxima entre
     todos os pares, com direcoes de norma unitaria);
   - `ordered`: posicoes igualmente espacadas em uma reta, com extremos
     opostos.

O espaco de um sujeito anatomico e compartilhado pelos homologos que tem o
mesmo `subject`: a orientacao ortonormal e ajustada por grupo de sujeito.
As magnitudes podem ser semanticas (derivadas do texto) ou uniformes.
"""
from __future__ import annotations

import csv
import hashlib
import io
import math
import re
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np


RELATION_ALIASES = {
    "exclusive": "exclusive",
    "exclusivo": "exclusive",
    "discrete": "exclusive",
    "discreto": "exclusive",
    "unordered": "exclusive",
    "nominal": "exclusive",
    "ordered": "ordered",
    "ordinal": "ordered",
    "ordenado": "ordered",
    "continuous": "continuous",
    "continuo": "continuous",
    "contínuo": "continuous",
    "quantitative": "continuous",
    "quantitativo": "continuous",
}


@dataclass(frozen=True)
class StateRelation:
    homologue: int
    relation: str
    order: tuple[str, ...] = ()


def normalize_relation(value: str) -> str:
    key = str(value).strip().lower()
    if key not in RELATION_ALIASES:
        raise ValueError(
            f"relacao de estado invalida: {value!r}; use exclusive, ordered ou continuous"
        )
    return RELATION_ALIASES[key]


def _split_state_order(text: str) -> tuple[str, ...]:
    value = str(text).strip()
    if not value:
        return ()
    return tuple(
        part.strip()
        for part in re.split(r"[|;,]", value)
        if part.strip()
    )


def parse_state_relations_csv(text: str) -> dict[int, StateRelation]:
    """Le CSV com colunas `homologue,relation[,states]`.

    `states` (ou `order`/`state_order`) define a ordem dos estados para
    relacoes ordered/continuous. Homologos ausentes do arquivo devem receber
    o fallback escolhido pelo chamador.
    """
    if not text or not str(text).strip():
        return {}
    reader = csv.DictReader(io.StringIO(text))
    lower_map = {
        str(f).strip().lower(): f for f in (reader.fieldnames or [])
    }
    if "homologue" not in lower_map or "relation" not in lower_map:
        raise ValueError("metadados devem ter colunas homologue e relation")

    def cell(row, names):
        for name in names:
            key = lower_map.get(name)
            if key is not None and str(row.get(key, "")).strip():
                return str(row.get(key, "")).strip()
        return ""

    relations: dict[int, StateRelation] = {}
    for row in reader:
        h_text = cell(row, ("homologue",))
        relation_text = cell(row, ("relation",))
        if not h_text and not relation_text:
            continue
        if not h_text or not relation_text:
            raise ValueError("linha de metadados sem homologue ou relation")
        h = int(h_text)
        if h in relations:
            raise ValueError(f"homologo repetido nos metadados: {h}")
        order = _split_state_order(
            cell(row, ("states", "order", "state_order"))
        )
        relations[h] = StateRelation(
            homologue=h,
            relation=normalize_relation(relation_text),
            order=order,
        )
    return relations


def _state_sort_key(value: str):
    text = str(value)
    return (0, int(text), text) if text.lstrip("-").isdigit() else (1, 0, text)


def _tokenize(text: str) -> list[str]:
    value = str(text).lower()
    words = re.findall(r"[a-z0-9]+", value)
    tokens = list(words)
    padded = f" {value} "
    for n in (3, 4, 5):
        for i in range(max(0, len(padded) - n + 1)):
            gram = padded[i:i + n]
            if gram.strip():
                tokens.append(f"~{n}:{gram}")
    return tokens


class HashedTfidfFeatures:
    """Features textuais hashed com IDF ajustada no corpus."""

    def __init__(self, feature_dim: int = 512, char_ngrams: bool = True):
        if feature_dim < 8:
            raise ValueError("feature_dim deve ser >= 8")
        self.feature_dim = int(feature_dim)
        self.char_ngrams = bool(char_ngrams)
        self.idf: np.ndarray | None = None
        self._fitted = False

    def _tokens(self, text: str) -> list[str]:
        if self.char_ngrams:
            return _tokenize(text)
        return re.findall(r"[a-z0-9]+", str(text).lower())

    def _hash(self, token: str) -> tuple[int, float]:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=16).digest()
        index = int.from_bytes(digest[:8], "little") % self.feature_dim
        sign = 1.0 if (digest[8] & 1) == 0 else -1.0
        return index, sign

    def fit(self, texts: Sequence[str]) -> "HashedTfidfFeatures":
        df = np.zeros(self.feature_dim, dtype=np.float64)
        for text in texts:
            indices = {self._hash(tok)[0] for tok in self._tokens(text)}
            for index in indices:
                df[index] += 1.0
        n_docs = max(1, len(texts))
        self.idf = np.log((1.0 + n_docs) / (1.0 + df)) + 1.0
        self._fitted = True
        return self

    def transform(self, texts: Sequence[str]) -> np.ndarray:
        if not self._fitted or self.idf is None:
            raise RuntimeError("HashedTfidfFeatures precisa ser ajustado antes")
        out = np.zeros((len(texts), self.feature_dim), dtype=np.float64)
        for row, text in enumerate(texts):
            tokens = self._tokens(text)
            counts: dict[int, float] = {}
            for token in tokens:
                index, sign = self._hash(token)
                counts[index] = counts.get(index, 0.0) + sign
            for index, value in counts.items():
                out[row, index] = value * self.idf[index]
            norm = float(np.linalg.norm(out[row]))
            if norm > 0:
                out[row] /= norm
        return out


class PhraseFeatureEncoder:
    """Encoder linear ajustado por SVD sobre features textuais hashed."""

    def __init__(
        self,
        dim: int,
        feature_dim: int = 512,
        char_ngrams: bool = True,
    ):
        if dim < 1:
            raise ValueError("dim deve ser >= 1")
        self.dim = int(dim)
        self.features = HashedTfidfFeatures(
            feature_dim=max(feature_dim, self.dim),
            char_ngrams=char_ngrams,
        )
        self.components: np.ndarray | None = None
        self._fitted = False

    def fit(self, texts: Sequence[str]) -> "PhraseFeatureEncoder":
        unique = sorted({str(t) for t in texts})
        if not unique:
            raise ValueError("nenhum texto para ajustar o encoder")
        self.features.fit(unique)
        matrix = self.features.transform(unique)
        # SVD economica: X = U S Vt; projetamos em U*S.
        _, singular, vt = np.linalg.svd(matrix, full_matrices=False)
        rank = min(self.dim, vt.shape[0])
        self.components = vt[:rank].T
        self._rank = rank
        self._fitted = True
        return self

    def transform(self, texts: Sequence[str]) -> np.ndarray:
        if not self._fitted or self.components is None:
            raise RuntimeError("PhraseFeatureEncoder precisa ser ajustado antes")
        matrix = self.features.transform(texts)
        projected = matrix @ self.components
        out = np.zeros((len(texts), self.dim), dtype=np.float64)
        out[:, :projected.shape[1]] = projected
        return out


def _canonical_geometry(relation: str, k: int, dim: int) -> np.ndarray:
    if k < 1:
        raise ValueError("homologo sem estados")
    if dim < k:
        raise ValueError(
            f"dimensao {dim} insuficiente para {k} estados com relacao {relation}; "
            "use dim >= numero de estados"
        )
    target = np.zeros((k, dim), dtype=np.float64)
    if relation == "exclusive":
        target[:, :k] = np.eye(k, dtype=np.float64)
        return target
    if relation == "continuous":
        # Simplex regular centrado: Gram diag 1, fora da diagonal -1/(k-1).
        centered = np.eye(k) - np.ones((k, k)) / k
        if k > 1:
            centered *= math.sqrt(k / (k - 1.0))
        target[:, :k] = centered
        return target
    # ordered: reta com extremos opostos e espacamento uniforme.
    if k == 1:
        target[0, 0] = 0.0
        return target
    positions = np.linspace(-1.0, 1.0, k)
    target[:, 0] = positions
    return target


class GeometricEncoder:
    """Encoder ajustavel com subspacos por sujeito e geometria por relacao.

    Parametros
    ----------
    catalog : dict[(homologue, state)] -> dict com `subject`, `predicate`, `phrase`
    dim : dimensao de saida por homologo (deve ser >= numero maximo de estados)
    relations : dict[homologue] -> StateRelation
    norm_policy : "semantic" (magnitudes derivadas do texto) ou "uniform"
    default_relation : relacao usada quando o homologo nao esta nos metadados
    feature_dim : dimensao das features textuais hashed
    """

    def __init__(
        self,
        catalog: dict[tuple[int, str], dict[str, str]],
        dim: int,
        relations: dict[int, StateRelation] | None = None,
        norm_policy: str = "semantic",
        default_relation: str = "exclusive",
        feature_dim: int = 512,
        char_ngrams: bool = True,
    ):
        if norm_policy not in ("semantic", "uniform"):
            raise ValueError("norm_policy deve ser semantic ou uniform")
        self.catalog = dict(catalog)
        self.dim = int(dim)
        self.relations = dict(relations or {})
        self.norm_policy = norm_policy
        self.default_relation = normalize_relation(default_relation)
        self.feature_dim = int(feature_dim)
        self.char_ngrams = bool(char_ngrams)
        self.feature_encoder = PhraseFeatureEncoder(
            dim=self.dim,
            feature_dim=self.feature_dim,
            char_ngrams=self.char_ngrams,
        )
        self.state_vectors: dict[tuple[int, str], np.ndarray] = {}
        self.state_order: dict[int, list[str]] = {}
        self.subject_groups: dict[str, list[int]] = {}
        self.subject_anchors: dict[str, np.ndarray] = {}
        self.group_rotations: dict[str, np.ndarray] = {}
        self.relation_by_h: dict[int, str] = {}
        self.state_scales: dict[tuple[int, str], float] = {}
        self._fitted = False

    def _homologue_states(self) -> dict[int, list[str]]:
        grouped: dict[int, list[str]] = {}
        for h, state in self.catalog:
            grouped.setdefault(int(h), []).append(str(state))
        return grouped

    def _relation_for(self, h: int) -> StateRelation:
        rel = self.relations.get(h)
        if rel is None:
            return StateRelation(h, self.default_relation, ())
        return rel

    def _order_states(self, h: int, states: list[str]) -> list[str]:
        relation = self._relation_for(h)
        desired: list[str] = []
        for state in relation.order:
            if state in states and state not in desired:
                desired.append(state)
        missing = [s for s in sorted(states, key=_state_sort_key) if s not in desired]
        return desired + missing

    def fit(self) -> "GeometricEncoder":
        by_h = self._homologue_states()
        if not by_h:
            raise ValueError("catalogo de estados vazio")
        for h, states in by_h.items():
            ordered = self._order_states(h, states)
            self.state_order[h] = ordered
            self.relation_by_h[h] = self._relation_for(h).relation

        subject_texts: dict[str, str] = {}
        predicate_texts: set[str] = set()
        for (h, state), entry in self.catalog.items():
            subject = str(entry.get("subject", "") or "")
            predicate = str(entry.get("predicate", "") or entry.get("phrase", "") or "")
            if not subject:
                subject = f"homologue {h}"
            subject_texts.setdefault(subject, subject)
            predicate_texts.add(predicate)
        all_texts = sorted(set(subject_texts) | predicate_texts)
        self.feature_encoder.fit(all_texts)

        raw_cache: dict[str, np.ndarray] = {}
        def raw(text: str) -> np.ndarray:
            if text not in raw_cache:
                raw_cache[text] = self.feature_encoder.transform([text])[0]
            return raw_cache[text]

        # Agrupa homologos por sujeito anatomico.
        groups: dict[str, list[int]] = {}
        for h in sorted(by_h):
            first_state = self.state_order[h][0]
            entry = self.catalog[(h, first_state)]
            subject = str(entry.get("subject", "") or "") or f"homologue {h}"
            groups.setdefault(subject, []).append(h)
        self.subject_groups = groups

        # Normas semânticas globais (normalizadas por mediana).
        all_pred_norms = []
        for predicate in predicate_texts:
            n = float(np.linalg.norm(raw(predicate)))
            if n > 0:
                all_pred_norms.append(n)
        global_norm = float(np.median(all_pred_norms)) if all_pred_norms else 1.0
        if global_norm <= 0:
            global_norm = 1.0

        for subject, homologues in groups.items():
            anchor = raw(subject)
            anchor_norm = float(np.linalg.norm(anchor))
            if anchor_norm > 0:
                anchor = anchor / anchor_norm
            self.subject_anchors[subject] = anchor

            canonical: dict[int, np.ndarray] = {}
            raw_states: dict[int, np.ndarray] = {}
            canonical_centered = []
            raw_centered = []
            for h in homologues:
                ordered = self.state_order[h]
                relation = self.relation_by_h[h]
                k = len(ordered)
                target = _canonical_geometry(relation, k, self.dim)
                canonical[h] = target
                predicates = [
                    str(self.catalog[(h, s)].get("predicate", "") or self.catalog[(h, s)].get("phrase", "") or "")
                    for s in ordered
                ]
                z = self.feature_encoder.transform(predicates)
                raw_states[h] = z
                canonical_centered.append(target - target.mean(axis=0))
                raw_centered.append(z - z.mean(axis=0))
            b_stack = np.vstack(canonical_centered)
            z_stack = np.vstack(raw_centered)
            cross = b_stack.T @ z_stack
            u, _, vt = np.linalg.svd(cross, full_matrices=True)
            rotation = u @ vt
            self.group_rotations[subject] = rotation

            for h in homologues:
                ordered = self.state_order[h]
                relation = self.relation_by_h[h]
                z = raw_states[h]
                target = canonical[h] @ rotation
                norms = np.linalg.norm(z, axis=1)
                mean_norm = float(np.mean(norms)) if norms.size else 0.0
                for index, state in enumerate(ordered):
                    if self.norm_policy == "uniform":
                        scale = 1.0
                    elif relation == "continuous":
                        # Direcoes de distancia maxima: escala comum por homologo.
                        scale = float(np.clip(mean_norm / global_norm, 0.5, 2.0)) if mean_norm > 0 else 1.0
                    else:
                        raw_scale = (
                            float(norms[index]) / global_norm
                            if mean_norm > 0
                            else 1.0
                        )
                        scale = float(np.clip(raw_scale, 0.5, 2.0))
                    self.state_scales[(h, state)] = scale
                    self.state_vectors[(h, state)] = (
                        anchor + target[index] * scale
                    )
        self._fitted = True
        return self

    def vector(self, h: int, state: str) -> np.ndarray:
        if not self._fitted:
            raise RuntimeError("GeometricEncoder precisa ser ajustado antes")
        key = (int(h), str(state))
        if key not in self.state_vectors:
            raise KeyError(f"estado sem vetor: {key}")
        return self.state_vectors[key]

    def summary(self) -> dict:
        return {
            "dim": self.dim,
            "norm_policy": self.norm_policy,
            "feature_dim": self.feature_dim,
            "n_subjects": len(self.subject_groups),
            "n_homologues": len(self.state_order),
            "relations": {
                str(h): self.relation_by_h[h] for h in sorted(self.relation_by_h)
            },
        }
