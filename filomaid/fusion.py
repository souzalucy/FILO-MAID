"""Fusao de uma tripla preservando o formato estruturado H x e.

A fusao nunca aumenta a dimensao: o representante continua com componentes
x_{r,h} em R^e e mascara de homologos. O suporte do representante e a uniao
ou a interseccao dos suportes dos tres, conforme cfg.mask_policy; em cada
homologo o vetor e o centroide (media dos observados) ou o medoide.

Depois de criar o representante, a tabela de pares recebe a linha/coluna
nova contra todas as especies vivas, e os tres ids antigos sao desativados.
"""
from __future__ import annotations

import itertools

import numpy as np

from .pairs import set_pairs_for_new_species


def _positions_in_support(support: np.ndarray, U: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Posicoes de cada h em U dentro de `support` (ordenado) e mascara de presenca."""
    m = support.size
    if m == 0:
        return np.zeros(U.size, dtype=np.int64), np.zeros(U.size, dtype=bool)
    idx = np.searchsorted(support, U)
    clipped = np.minimum(idx, m - 1)
    ok = (idx < m) & (support[clipped] == U)
    return clipped, ok


def _centroid_vectors(store, ids, U: np.ndarray) -> np.ndarray:
    out = np.zeros((U.size, store.e), dtype=np.float64)
    cnt = np.zeros(U.size, dtype=np.float64)
    for sp in ids:
        support = store.support[sp]
        V = store.vectors[sp]
        idx, ok = _positions_in_support(support, U)
        if ok.any():
            out[ok] += V[idx[ok]]
            cnt[ok] += 1.0
    if np.any(cnt == 0):
        raise ValueError("homologo no suporte fundido sem nenhum observado")
    out /= cnt[:, None]
    return out


def _medoid_vectors(store, ids, U: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    for sp in ids:
        support = store.support[sp]
        idx, ok = _positions_in_support(support, U)
        rows.append((store.vectors[sp], idx, ok))
    present = np.stack([r[2] for r in rows])  # (3, |U|)
    if not np.all(present.any(axis=0)):
        raise ValueError("homologo no suporte fundido sem nenhum observado")
    costs = np.zeros((len(ids), U.size), dtype=np.float64)
    for p in range(len(ids)):
        for q in range(p + 1, len(ids)):
            both = rows[p][2] & rows[q][2]
            if not both.any():
                continue
            Vp = rows[p][0][rows[p][1][both]]
            Vq = rows[q][0][rows[q][1][both]]
            d = np.linalg.norm(Vp - Vq, axis=1)
            costs[p, both] += d
            costs[q, both] += d
    masked = np.where(present, costs, np.inf)
    choice = np.argmin(masked, axis=0)
    out = np.zeros((U.size, store.e), dtype=np.float64)
    for p in range(len(ids)):
        sel = choice == p
        if sel.any():
            out[sel] = rows[p][0][rows[p][1][sel]]
    return out, choice


def _component_states(store, slot: int, h: int):
    dist = store.state_dist[slot].get(int(h))
    if dist is None:
        pos = store.position(slot, int(h))
        return (
            store.vectors[slot][pos:pos + 1],
            np.ones(1, dtype=np.float64),
            store.r[slot][pos:pos + 1],
        )
    return dist


def _centroid_state_distribution(store, ids, h, reducer, cfg, new_id):
    """Distribuicao do centroide de componentes com estados incertos."""
    members = []
    for sp in ids:
        if (store.masks[sp] >> int(h)) & 1:
            members.append(_component_states(store, sp, int(h)))
    if all(m[0].shape[0] == 1 for m in members):
        return None
    total_states = 1
    for _vecs, weights, _r in members:
        total_states *= int(weights.size)
    if total_states <= cfg.max_state_combinations:
        vecs_list = []
        weights_list = []
        for combo in itertools.product(*[range(m[1].size) for m in members]):
            vec = np.mean(
                [members[i][0][combo[i]] for i in range(len(members))], axis=0
            )
            weight = 1.0
            for i, idx in enumerate(combo):
                weight *= float(members[i][1][idx])
            vecs_list.append(vec)
            weights_list.append(weight)
        vecs = np.vstack(vecs_list)
        weights = np.asarray(weights_list, dtype=np.float64)
    else:
        rng = np.random.default_rng(
            int(cfg.seed) + 1009 * (int(new_id) + 1) + int(h)
        )
        vecs_list = []
        for _ in range(cfg.max_state_combinations):
            picked = []
            for member_vecs, member_weights, _r in members:
                j = int(rng.choice(member_vecs.shape[0], p=member_weights))
                picked.append(member_vecs[j])
            vecs_list.append(np.mean(picked, axis=0))
        vecs = np.vstack(vecs_list)
        weights = np.full(
            vecs.shape[0], 1.0 / vecs.shape[0], dtype=np.float64
        )
    weights = weights / weights.sum()
    support = np.full(vecs.shape[0], int(h), dtype=np.int64)
    rvals = reducer.transform(support, vecs)
    return vecs, weights, rvals


def _medoid_state_distribution(store, chosen_slot: int, h: int):
    dist = store.state_dist[chosen_slot].get(int(h))
    if dist is None:
        return None
    vecs, weights, rvals = dist
    return vecs.copy(), weights.copy(), rvals.copy()


def fuse(store, table, reducer, a: int, b: int, c: int, cfg) -> int:
    a, b, c = int(a), int(b), int(c)
    ids = (a, b, c)
    sa, sb, sc = (store.support[x] for x in ids)

    if cfg.mask_policy == "union":
        U = np.union1d(np.union1d(sa, sb), sc)
        mask = store.masks[a] | store.masks[b] | store.masks[c]
    else:
        U = np.intersect1d(np.intersect1d(sa, sb), sc)
        mask = store.masks[a] & store.masks[b] & store.masks[c]
    if U.size == 0:
        raise ValueError("fusao produziria suporte vazio")

    if cfg.fusion == "centroid":
        new_vectors = _centroid_vectors(store, ids, U)
        choice = None
    else:
        new_vectors, choice = _medoid_vectors(store, ids, U)
    new_r = reducer.transform(U, new_vectors)

    new_dist = {}
    if cfg.fusion == "centroid":
        for h in U:
            dist = _centroid_state_distribution(
                store, ids, int(h), reducer, cfg, store.next_id
            )
            if dist is not None:
                new_dist[int(h)] = dist
    else:
        for j, h in enumerate(U):
            chosen = ids[int(choice[j])]
            dist = _medoid_state_distribution(store, chosen, int(h))
            if dist is not None:
                new_dist[int(h)] = dist

    r = store.add_species(
        U, new_vectors, r_values=new_r, mask=mask, state_dist=new_dist
    )
    for h, (_vecs, weights, rvals) in new_dist.items():
        pos = store.position(r, int(h))
        store.r[r][pos] = float(np.dot(weights, rvals))
    for x in ids:
        store.deactivate(x)
    table.drop(ids)
    set_pairs_for_new_species(store, table, r)
    return r
