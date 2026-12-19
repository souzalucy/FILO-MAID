"""Interface plugavel de embeddings de frases.

O pipeline recebe, para cada componente (especie, homologo), o embedding de
uma frase. Esta camada transforma texto em vetores; o provedor e injetavel:

    provider = CallableEmbeddingProvider(minha_funcao)
    store, labels = store_from_phrase_records(records, provider)

Provider "hashing" e um baseline deterministico (nao semantico) para testes
e execucao offline. Para uso real, conecte um modelo via Callable ou
SentenceTransformerProvider.

Registros podem ter 3 elementos (especie, homologo, frase) ou 4 elementos
(especie, homologo, frase, peso). Varios registros para o mesmo par
(especie, homologo) sao polimorfismo; o parametro `polymorphism` decide:
  - "error": lanca erro;
  - "mean": media ponderada dos embeddings dos estados (vetor unico);
  - "missing": descarta o homologo;
  - "distribution" (alias "discrete"): guarda a distribuicao discreta de
    estados (vetores + pesos) no Store, para propagacao de incerteza.
"""
from __future__ import annotations

import csv
import hashlib
from typing import Callable, Iterable, Protocol, Sequence

import numpy as np


class EmbeddingProvider(Protocol):
    dim: int

    def embed(self, texts: Sequence[str]) -> np.ndarray: ...


class CallableEmbeddingProvider:
    """Adapta qualquer funcao `f(list[str]) -> ndarray (n, e)`."""

    def __init__(self, fn: Callable[[list[str]], np.ndarray]):
        self._fn = fn
        self.dim = None

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        arr = np.asarray(self._fn(list(texts)), dtype=np.float64)
        if arr.ndim != 2 or arr.shape[0] != len(texts):
            raise ValueError("provider deve devolver shape (len(texts), e)")
        if self.dim is None:
            self.dim = int(arr.shape[1])
        elif arr.shape[1] != self.dim:
            raise ValueError("dimensao de embedding inconsistente")
        return arr


class HashingEmbeddingProvider:
    """Feature hashing determinístico sobre tokens (baseline, nao semantico)."""

    def __init__(self, dim: int = 256, normalize: bool = True):
        if dim < 1:
            raise ValueError("dim deve ser >= 1")
        self.dim = int(dim)
        self.normalize = bool(normalize)

    def _token(self, token: str):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=16).digest()
        idx = int.from_bytes(digest[:8], "little") % self.dim
        sign = 1.0 if (digest[8] & 1) == 0 else -1.0
        return idx, sign

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float64)
        for row, text in enumerate(texts):
            for tok in str(text).lower().split():
                idx, sign = self._token(tok)
                out[row, idx] += sign
            if self.normalize:
                n = float(np.linalg.norm(out[row]))
                if n > 0:
                    out[row] /= n
        return out


class SentenceTransformerProvider:
    """Provider real, carregado sob demanda (requer sentence-transformers)."""

    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        device: str | None = None,
        batch_size: int = 64,
        normalize_embeddings: bool = True,
    ):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - depende do ambiente
            raise ImportError(
                "instale sentence-transformers para usar este provider"
            ) from exc
        self.model = SentenceTransformer(model_name, device=device)
        self.dim = int(self.model.get_sentence_embedding_dimension())
        self.batch_size = int(batch_size)
        self.normalize_embeddings = bool(normalize_embeddings)

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        arr = self.model.encode(
            list(texts),
            batch_size=self.batch_size,
            normalize_embeddings=self.normalize_embeddings,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return np.asarray(arr, dtype=np.float64)


def _normalize_polymorphism(polymorphism: str) -> str:
    if polymorphism == "discrete":
        return "distribution"
    return polymorphism


def store_from_phrase_records(
    records: Iterable[tuple],
    provider: EmbeddingProvider,
    H: int | None = None,
    batch_size: int = 256,
    polymorphism: str = "error",
):
    """Constroi (store, label_to_id) a partir de registros de frases.

    A ordem das especies e a de primeira aparicao nos registros. Homologos
    podem vir em qualquer ordem; sao ordenados por especie.
    """
    from .store import SpeciesStore

    polymorphism = _normalize_polymorphism(polymorphism)
    if polymorphism not in ("error", "mean", "missing", "distribution"):
        raise ValueError(f"polymorphism invalido: {polymorphism}")

    labels: list = []
    label_to_id: dict = {}
    grouped: dict[int, dict[int, list[tuple[str, float]]]] = {}
    for rec in records:
        if len(rec) == 3:
            species, homologue, phrase = rec
            weight = 1.0
        elif len(rec) == 4:
            species, homologue, phrase, weight = rec
            weight = float(weight)
        else:
            raise ValueError("registro deve ser (especie, homologo, frase[, peso])")
        if not np.isfinite(weight) or weight <= 0:
            raise ValueError("peso do registro deve ser finito e > 0")
        if species not in label_to_id:
            label_to_id[species] = len(labels)
            labels.append(species)
        sid = label_to_id[species]
        hid = int(homologue)
        if hid < 0:
            raise ValueError("homologo deve ser >= 0")
        comp = grouped.setdefault(sid, {})
        comp.setdefault(hid, []).append((str(phrase), weight))

    n = len(labels)
    if n == 0:
        raise ValueError("nenhum registro fornecido")
    all_h = [h for comp in grouped.values() for h in comp]
    H_inferred = (max(all_h) + 1) if all_h else 1
    if H is None:
        H = H_inferred
    elif H < H_inferred:
        raise ValueError("H menor que o maior id de homologo observado")

    e_known = getattr(provider, "dim", None)
    supports: list[np.ndarray] = []
    vectors: list[np.ndarray | None] = []
    pending_dists: dict[int, dict[int, tuple[np.ndarray, np.ndarray]]] = {}
    for sid in range(n):
        comp = grouped.get(sid, {})
        work: list[tuple[int, list[str], np.ndarray]] = []
        for hid in sorted(comp):
            agg: dict[str, float] = {}
            order: list[str] = []
            for phrase, weight in comp[hid]:
                if phrase not in agg:
                    agg[phrase] = 0.0
                    order.append(phrase)
                agg[phrase] += weight
            weights = np.asarray([agg[p] for p in order], dtype=np.float64)
            if len(order) > 1:
                if polymorphism == "error":
                    raise ValueError(
                        f"componente polimorfico ({labels[sid]}, {hid}); "
                        "use polymorphism='mean', 'missing' ou 'distribution'"
                    )
                if polymorphism == "missing":
                    continue
            work.append((hid, order, weights))
        if not work:
            supports.append(np.empty(0, dtype=np.int64))
            vectors.append(None)
            continue
        phrase_list: list[str] = []
        seen: set[str] = set()
        for _hid, phrases, _weights in work:
            for p in phrases:
                if p not in seen:
                    seen.add(p)
                    phrase_list.append(p)
        emb: dict[str, np.ndarray] = {}
        for start in range(0, len(phrase_list), batch_size):
            chunk = phrase_list[start:start + batch_size]
            arr = np.asarray(provider.embed(chunk), dtype=np.float64)
            if arr.ndim != 2 or arr.shape[0] != len(chunk):
                raise ValueError("provider deve devolver shape (len(texts), e)")
            if e_known is None:
                e_known = int(arr.shape[1])
            elif int(arr.shape[1]) != int(e_known):
                raise ValueError("dimensao de embedding inconsistente")
            for p, row in zip(chunk, arr):
                emb[p] = row
        hs: list[int] = []
        rows: list[np.ndarray] = []
        for hid, phrases, weights in work:
            if len(phrases) == 1:
                x = np.asarray(emb[phrases[0]], dtype=np.float64)
            else:
                vecs = np.vstack([emb[p] for p in phrases])
                w = weights / weights.sum()
                x = w @ vecs
                if polymorphism == "distribution":
                    pending_dists.setdefault(sid, {})[hid] = (vecs, w)
            hs.append(hid)
            rows.append(np.asarray(x, dtype=np.float64))
        supports.append(np.asarray(hs, dtype=np.int64))
        vectors.append(np.vstack(rows))
    if e_known is None:
        raise ValueError("provider nao produziu embeddings")
    e = int(e_known)
    vectors = [
        v if v is not None else np.zeros((0, e), dtype=np.float64)
        for v in vectors
    ]
    store = SpeciesStore.from_lists(supports, vectors, H=int(H), e=e)
    for sid, entries in pending_dists.items():
        for hid, (vecs, weights) in entries.items():
            store.set_state_distribution(sid, hid, vecs, weights)
    return store, label_to_id


def read_phrase_records_csv(path: str) -> list[tuple]:
    """Le CSV com cabecalho `species,homologue,phrase` (weight opcional)."""
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"species", "homologue", "phrase"}
        fields = set(reader.fieldnames or [])
        if not required.issubset(fields):
            raise ValueError("CSV deve ter colunas species,homologue,phrase")
        has_weight = "weight" in fields
        records: list[tuple] = []
        for row in reader:
            if has_weight and row.get("weight", "").strip() != "":
                records.append(
                    (
                        row["species"],
                        int(row["homologue"]),
                        row["phrase"],
                        float(row["weight"]),
                    )
                )
            else:
                records.append(
                    (row["species"], int(row["homologue"]), row["phrase"])
                )
    return records


def load_phrase_csv(
    path: str,
    provider: EmbeddingProvider,
    H: int | None = None,
    batch_size: int = 256,
    polymorphism: str = "error",
):
    """CSV com cabecalho `species,homologue,phrase`."""
    records = read_phrase_records_csv(path)
    return store_from_phrase_records(
        records,
        provider,
        H=H,
        batch_size=batch_size,
        polymorphism=polymorphism,
    )
