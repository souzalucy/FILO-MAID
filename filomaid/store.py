"""Armazenamento estruturado e esparso por homologos.

Cada especie viva ocupa um slot (id estavel) com:
  support[slot]  -> ids de homologos ordenados (int64)
  vectors[slot]  -> matriz (s_i, e) float64 alinhada a support
  r[slot]        -> escalares ordinais (s_i,) apos a reducao phi_h
  masks[slot]    -> homologue mask como inteiro Python (bit h = presente)
  state_dist[slot]-> dict h -> (vetores dos estados (k,e), pesos (k,), r dos estados (k,))
                     para componentes com distribuicao discreta de estados

Nada aqui depende de n, H ou e fixos; a capacidade e derivada de n.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .sizing import capacity_for


def mask_from_support(support: np.ndarray, H: int) -> int:
    """Converte uma lista ordenada de ids em bitmask (int Python)."""
    bits = np.zeros(H, dtype=np.uint8)
    bits[np.asarray(support, dtype=np.int64)] = 1
    return int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")


class CapacityError(RuntimeError):
    pass


@dataclass
class SpeciesStore:
    H: int
    e: int
    capacity: int
    support: list[np.ndarray | None] = field(default_factory=list)
    vectors: list[np.ndarray | None] = field(default_factory=list)
    r: list[np.ndarray | None] = field(default_factory=list)
    masks: list[int] = field(default_factory=list)
    alive: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=bool))
    norms: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=np.float64))
    state_dist: list[dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]] = field(
        default_factory=list
    )
    uncertain: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=bool))
    next_id: int = 0

    # ------------------------------------------------------------------ build
    @classmethod
    def from_lists(
        cls,
        supports: list[np.ndarray],
        vectors: list[np.ndarray],
        H: int | None = None,
        e: int | None = None,
        capacity: int | None = None,
    ) -> "SpeciesStore":
        n = len(supports)
        if n == 0 or n != len(vectors):
            raise ValueError("supports e vectors devem ter o mesmo tamanho nao nulo")
        sup0 = np.asarray(supports[0])
        e0 = int(np.asarray(vectors[0]).shape[1]) if n else 0
        if e is not None and e0 != e:
            raise ValueError("dimensao e dos vetores nao confere")
        if H is None:
            max_h = max(
                (int(np.asarray(s).max()) if np.asarray(s).size else -1)
                for s in supports
            )
            H = max_h + 1 if max_h >= 0 else 1
        cap = capacity_for(n) if capacity is None else int(capacity)
        obj = cls(
            H=int(H),
            e=int(e0 if e is None else e),
            capacity=cap,
            support=[None] * cap,
            vectors=[None] * cap,
            r=[None] * cap,
            masks=[0] * cap,
            alive=np.zeros(cap, dtype=bool),
            norms=np.zeros(cap, dtype=np.float64),
            state_dist=[{} for _ in range(cap)],
            uncertain=np.zeros(cap, dtype=bool),
            next_id=0,
        )
        for s, v in zip(supports, vectors):
            obj.add_species(s, v)
        return obj

    # --------------------------------------------------------------- mutacoes
    def add_species(
        self,
        support: np.ndarray,
        vectors: np.ndarray,
        r_values: np.ndarray | None = None,
        mask: int | None = None,
        state_dist: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] | None = None,
    ) -> int:
        slot = self.next_id
        if slot >= self.capacity:
            raise CapacityError(
                f"capacidade esgotada ({self.capacity}); aumente capacity_for"
            )
        s = np.asarray(support, dtype=np.int64)
        v = np.asarray(vectors, dtype=np.float64)
        if s.ndim != 1:
            raise ValueError("support deve ser 1-D")
        if s.size > 1 and np.any(s[1:] <= s[:-1]):
            raise ValueError("support deve ser estritamente crescente")
        if s.size and (s[0] < 0 or s[-1] >= self.H):
            raise ValueError("id de homologo fora de [0, H)")
        if v.shape != (s.size, self.e):
            raise ValueError(f"vectors deve ter shape ({s.size}, {self.e}), obtido {v.shape}")
        self.support[slot] = s
        self.vectors[slot] = v
        if r_values is None:
            self.r[slot] = np.zeros(s.size, dtype=np.float64)
        else:
            rv = np.asarray(r_values, dtype=np.float64)
            if rv.shape != (s.size,):
                raise ValueError("r_values deve ter shape (s_i,)")
            self.r[slot] = rv
        self.masks[slot] = (
            mask_from_support(s, self.H) if mask is None else int(mask)
        )
        self.norms[slot] = float(np.einsum("ij,ij->", v, v))
        self.alive[slot] = True
        self.state_dist[slot] = {}
        self.uncertain[slot] = False
        if state_dist:
            for h, value in state_dist.items():
                if len(value) == 2:
                    vecs, weights = value
                    rvals = None
                else:
                    vecs, weights, rvals = value
                self.set_state_distribution(slot, h, vecs, weights, rvals)
        self.next_id = slot + 1
        return slot

    def position(self, slot: int, h: int) -> int:
        """Posicao do homologo h no support do slot (-1 se ausente)."""
        s = self.support[int(slot)]
        if s is None:
            return -1
        idx = int(np.searchsorted(s, int(h)))
        if idx < s.size and int(s[idx]) == int(h):
            return idx
        return -1

    def set_state_distribution(
        self,
        slot: int,
        h: int,
        state_vectors: np.ndarray,
        weights: np.ndarray,
        state_r: np.ndarray | None = None,
    ) -> None:
        """Registra uma distribuicao discreta de estados para (slot, h).

        A media ponderada dos vetores de estado deve ser igual ao vetor
        armazenado em vectors[slot][posicao(h)]. Os pesos sao normalizados.
        """
        slot, h = int(slot), int(h)
        if not self.alive[slot]:
            raise ValueError("slot inativo")
        pos = self.position(slot, h)
        if pos < 0:
            raise ValueError(f"homologo {h} ausente do slot {slot}")
        vecs = np.asarray(state_vectors, dtype=np.float64)
        w = np.asarray(weights, dtype=np.float64)
        if vecs.ndim != 2 or vecs.shape[1] != self.e or vecs.shape[0] < 1:
            raise ValueError("state_vectors deve ter shape (k, e) com k >= 1")
        if w.shape != (vecs.shape[0],):
            raise ValueError("weights deve ter shape (k,)")
        if not np.all(np.isfinite(w)) or np.any(w < 0):
            raise ValueError("pesos devem ser finitos e >= 0")
        total = float(w.sum())
        if total <= 0:
            raise ValueError("soma dos pesos deve ser > 0")
        w = w / total
        if state_r is None:
            rvals = np.zeros(vecs.shape[0], dtype=np.float64)
        else:
            rvals = np.asarray(state_r, dtype=np.float64)
            if rvals.shape != (vecs.shape[0],):
                raise ValueError("state_r deve ter shape (k,)")
        mean = w @ vecs
        if not np.allclose(
            mean, self.vectors[slot][pos], rtol=1e-10, atol=1e-12
        ):
            raise ValueError(
                "media ponderada da distribuicao difere do vetor do componente"
            )
        self.state_dist[slot][h] = (vecs.copy(), w, rvals.copy())
        self.uncertain[slot] = True

    def deactivate(self, slot: int, free: bool = True) -> None:
        slot = int(slot)
        self.alive[slot] = False
        if free:
            self.support[slot] = None
            self.vectors[slot] = None
            self.r[slot] = None
            self.masks[slot] = 0
            self.norms[slot] = 0.0
            self.state_dist[slot] = {}
            self.uncertain[slot] = False

    # --------------------------------------------------------------- consultas
    def alive_ids(self) -> np.ndarray:
        return np.flatnonzero(self.alive)

    def alive_bits(self) -> int:
        bits = 0
        for i in np.flatnonzero(self.alive):
            bits |= 1 << int(i)
        return bits

    def n_alive(self) -> int:
        return int(self.alive.sum())

    # ----------------------------------------------------------- validacao
    def validate(self, check_masks: bool = True) -> None:
        if len(self.support) != self.capacity:
            raise AssertionError("listas de slots com comprimento incorreto")
        for i in np.flatnonzero(self.alive):
            i = int(i)
            s = self.support[i]
            v = self.vectors[i]
            r = self.r[i]
            if s is None or v is None or r is None:
                raise AssertionError(f"slot vivo {i} com dado ausente")
            if s.size > 1 and np.any(s[1:] <= s[:-1]):
                raise AssertionError(f"support do slot {i} nao ordenado")
            if v.shape != (s.size, self.e):
                raise AssertionError(f"vectors do slot {i} com shape invalido")
            if r.shape != (s.size,):
                raise AssertionError(f"r do slot {i} com shape invalido")
            if np.any(s < 0) or (s.size and s[-1] >= self.H):
                raise AssertionError(f"homologo fora de faixa no slot {i}")
            expected_norm = float(np.einsum("ij,ij->", v, v))
            if not np.isclose(self.norms[i], expected_norm, rtol=1e-10, atol=1e-12):
                raise AssertionError(f"norma inconsistente no slot {i}")
            if check_masks:
                expected = mask_from_support(s, self.H)
                if self.masks[i] != expected:
                    raise AssertionError(f"mascara inconsistente no slot {i}")
            if bool(self.uncertain[i]) != bool(self.state_dist[i]):
                raise AssertionError(f"flag uncertain inconsistente no slot {i}")
            for h, (vecs, weights, rvals) in self.state_dist[i].items():
                if s.size == 0 or int(h) not in set(s.tolist()):
                    raise AssertionError(f"distribuicao para h={h} ausente do support")
                if vecs.ndim != 2 or vecs.shape[1] != self.e:
                    raise AssertionError(f"vetores de estado invalidos em h={h}")
                if weights.shape != (vecs.shape[0],) or not np.isclose(weights.sum(), 1.0):
                    raise AssertionError(f"pesos invalidos em slot {i}, h={h}")
                if rvals.shape != (vecs.shape[0],):
                    raise AssertionError(f"r dos estados invalido em slot {i}, h={h}")
                pos = self.position(i, int(h))
                if not np.allclose(
                    weights @ vecs, self.vectors[i][pos], rtol=1e-10, atol=1e-12
                ):
                    raise AssertionError(f"media da distribuicao inconsistente em h={h}")
