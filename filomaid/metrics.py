"""Metricas da tripla.

D_geo: volume de Gram generalizado usando a **soma por pares**
       A_ij = sum_{h em O_i & O_j} <x_i,h, x_j,h>, com A_ii = ||X_i||^2.
       Com A pre-computado, o determinante 3x3 e O(1) por tripla.
D_ord: perfil ordinal (13 ordenamentos fracos) na intersecao comum dos tres.

O escore combinado e estatico (nao depende das outras candidatas):
    score = geo() + lam * ord()
para que a heap incremental continue valida apos novas candidatas surgirem.
"""
from __future__ import annotations

import itertools

import numpy as np

from .patterns import N_PATTERNS, PATTERN_TABLE, pattern_ids, score_from_counts


def _det3_sym(m00, m11, m22, m01, m02, m12):
    return (
        m00 * m11 * m22
        + 2.0 * m01 * m02 * m12
        - m00 * m12 * m12
        - m11 * m02 * m02
        - m22 * m01 * m01
    )


def geo_scores(store, table, triples: np.ndarray, cfg) -> np.ndarray:
    triples = np.asarray(triples, dtype=np.int64)
    if triples.size == 0:
        return np.empty(0, dtype=np.float64)
    i, j, k = triples[:, 0], triples[:, 1], triples[:, 2]
    aij = table.inner_batch(i, j)
    aik = table.inner_batch(i, k)
    ajk = table.inner_batch(j, k)
    m00 = store.norms[i]
    m11 = store.norms[j]
    m22 = store.norms[k]
    det = _det3_sym(m00, m11, m22, aij, aik, ajk)
    if cfg.geo_score == "volume":
        return np.sqrt(np.maximum(det, 0.0))
    return 0.5 * np.log(np.maximum(det, cfg.geo_eps))


def ordinal_counts(store, i: int, j: int, k: int) -> tuple[np.ndarray, int]:
    """Perfil ordinal (13 contagens) na interseccao comum O_i & O_j & O_k."""
    sa = store.support[i]
    sb = store.support[j]
    sc = store.support[k]
    hi, ia, ib = np.intersect1d(sa, sb, assume_unique=True, return_indices=True)
    if hi.size == 0:
        return np.zeros(N_PATTERNS, dtype=np.int64), 0
    common, iab, ic = np.intersect1d(hi, sc, assume_unique=True, return_indices=True)
    if common.size == 0:
        return np.zeros(N_PATTERNS, dtype=np.int64), 0
    ra = store.r[i][ia[iab]]
    rb = store.r[j][ib[iab]]
    rc = store.r[k][ic]
    ids = pattern_ids(ra, rb, rc)
    return np.bincount(ids, minlength=N_PATTERNS).astype(np.int64), int(common.size)


def ordinal_scores(store, triples: np.ndarray, cfg) -> np.ndarray:
    triples = np.asarray(triples, dtype=np.int64)
    if triples.size == 0:
        return np.empty(0, dtype=np.float64)
    out = np.empty(len(triples), dtype=np.float64)
    for t in range(len(triples)):
        i, j, k = int(triples[t, 0]), int(triples[t, 1]), int(triples[t, 2])
        counts, _total = ordinal_counts(store, i, j, k)
        out[t] = score_from_counts(counts, cfg.ordinal_scorer)
    return out


def _pattern_code_single(ra: float, rb: float, rc: float) -> int:
    s1 = int(ra > rb) - int(ra < rb)
    s2 = int(ra > rc) - int(ra < rc)
    s3 = int(rb > rc) - int(rb < rc)
    code = (s1 + 1) * 9 + (s2 + 1) * 3 + (s3 + 1)
    return int(PATTERN_TABLE[code])


def _distribution_score_moments(store, table, triples: np.ndarray, cfg):
    """D_geo e D_ord esperados sobre distribuicoes discretas de estados.

    Para cada tripla, todos os componentes com `state_dist` tem seu estado
    amostrado independentemente segundo os pesos; quando o numero de
    combinacoes e pequeno a expectativa e exata (produto cartesiano),
    senao usa `max_state_combinations` amostras deterministicas.
    Triplas sem componentes incertos caem no caso deterministico.
    """
    triples = np.asarray(triples, dtype=np.int64)
    K = len(triples)
    if K == 0:
        empty = np.empty(0, dtype=np.float64)
        return empty, empty, empty, empty, empty, empty
    geo_out = np.empty(K, dtype=np.float64)
    ord_out = np.empty(K, dtype=np.float64)
    score_out = np.empty(K, dtype=np.float64)
    geo_var_out = np.zeros(K, dtype=np.float64)
    ord_var_out = np.zeros(K, dtype=np.float64)
    score_var_out = np.zeros(K, dtype=np.float64)
    max_combos = int(cfg.max_state_combinations)

    for t in range(K):
        a, b, c = int(triples[t, 0]), int(triples[t, 1]), int(triples[t, 2])
        slots = (a, b, c)
        entries = []  # (p, h, slot, pos, vecs, weights, rvals, mu)
        for p, slot in enumerate(slots):
            for h, dist in store.state_dist[slot].items():
                vecs, weights, rvals = dist
                pos = store.position(slot, int(h))
                entries.append(
                    (p, int(h), slot, pos, vecs, weights, rvals, store.vectors[slot][pos])
                )

        base_norms = [float(store.norms[a]), float(store.norms[b]), float(store.norms[c])]
        base_pairs = {
            (0, 1): float(table.get(a, b)[1]),
            (0, 2): float(table.get(a, c)[1]),
            (1, 2): float(table.get(b, c)[1]),
        }
        base_counts, _ = ordinal_counts(store, a, b, c)

        if not entries:
            det = _det3_sym(
                base_norms[0],
                base_norms[1],
                base_norms[2],
                base_pairs[(0, 1)],
                base_pairs[(0, 2)],
                base_pairs[(1, 2)],
            )
            if cfg.geo_score == "volume":
                geo_out[t] = np.sqrt(max(det, 0.0))
            else:
                geo_out[t] = 0.5 * np.log(max(det, cfg.geo_eps))
            ord_out[t] = score_from_counts(base_counts, cfg.ordinal_scorer)
            score_out[t] = geo_out[t] + cfg.lam * ord_out[t]
            continue

        entry_by_key = {(e[0], e[1]): i for i, e in enumerate(entries)}
        norm_mean_sq = [float(np.dot(e[7], e[7])) for e in entries]

        pair_items: dict[tuple[int, int], list] = {}
        for p, q in ((0, 1), (0, 2), (1, 2)):
            hs = set()
            for e in entries:
                pp, h = e[0], e[1]
                if pp == p and ((store.masks[slots[q]] >> h) & 1):
                    hs.add(h)
                elif pp == q and ((store.masks[slots[p]] >> h) & 1):
                    hs.add(h)
            items = []
            for h in sorted(hs):
                pos_p = store.position(slots[p], h)
                pos_q = store.position(slots[q], h)
                mu_p = store.vectors[slots[p]][pos_p]
                mu_q = store.vectors[slots[q]][pos_q]
                items.append((h, mu_p, mu_q, float(np.dot(mu_p, mu_q))))
            pair_items[(p, q)] = items

        shared_uncertain = set()
        for e in entries:
            h = e[1]
            if all(((store.masks[slots[q]] >> h) & 1) for q in range(3)):
                shared_uncertain.add(h)
        ord_items = []
        for h in sorted(shared_uncertain):
            pos_list = tuple(store.position(slots[q], h) for q in range(3))
            base_r = [store.r[slots[q]][pos_list[q]] for q in range(3)]
            base_code = _pattern_code_single(base_r[0], base_r[1], base_r[2])
            ord_items.append((h, pos_list, base_code))

        state_sizes = [int(e[5].size) for e in entries]
        product = 1
        for k in state_sizes:
            product *= k
        exact = product <= max_combos
        if exact:
            combos = itertools.product(*[range(k) for k in state_sizes])
            n_draws = product
        else:
            combos = None
            n_draws = max_combos
            seed = (
                int(cfg.seed)
                + (a + 1) * 1000003
                + (b + 1) * 1000033
                + (c + 1) * 1000037
            ) & 0xFFFFFFFF
            rng = np.random.default_rng(seed)

        total_weight = 0.0
        geo_sum = 0.0
        ord_sum = 0.0
        geo_sq_sum = 0.0
        ord_sq_sum = 0.0
        score_sq_sum = 0.0
        for draw in range(n_draws):
            if exact:
                combo = next(combos)
                weight = 1.0
                for i, idx in enumerate(combo):
                    weight *= float(entries[i][5][idx])
                if weight <= 0:
                    continue
            else:
                combo = tuple(
                    int(rng.choice(state_sizes[i], p=entries[i][5]))
                    for i in range(len(entries))
                )
                weight = 1.0

            cur_norms = [base_norms[0], base_norms[1], base_norms[2]]
            for i, e in enumerate(entries):
                v = e[4][combo[i]]
                cur_norms[e[0]] += float(np.dot(v, v)) - norm_mean_sq[i]

            pair_vals = dict(base_pairs)
            for (p, q), items in pair_items.items():
                for h, mu_p, mu_q, base_dot in items:
                    idxp = entry_by_key.get((p, h))
                    idxq = entry_by_key.get((q, h))
                    vp = entries[idxp][4][combo[idxp]] if idxp is not None else mu_p
                    vq = entries[idxq][4][combo[idxq]] if idxq is not None else mu_q
                    pair_vals[(p, q)] += float(np.dot(vp, vq)) - base_dot

            counts = base_counts.copy()
            for h, pos_list, base_code in ord_items:
                rs = []
                for q in range(3):
                    idx = entry_by_key.get((q, h))
                    if idx is not None:
                        rs.append(entries[idx][6][combo[idx]])
                    else:
                        rs.append(store.r[slots[q]][pos_list[q]])
                actual_code = _pattern_code_single(rs[0], rs[1], rs[2])
                counts[base_code] -= 1
                counts[actual_code] += 1

            det = _det3_sym(
                cur_norms[0],
                cur_norms[1],
                cur_norms[2],
                pair_vals[(0, 1)],
                pair_vals[(0, 2)],
                pair_vals[(1, 2)],
            )
            if cfg.geo_score == "volume":
                geo = np.sqrt(max(det, 0.0))
            else:
                geo = 0.5 * np.log(max(det, cfg.geo_eps))
            ordinal = score_from_counts(counts, cfg.ordinal_scorer)
            score = geo + cfg.lam * ordinal
            geo_sum += weight * geo
            ord_sum += weight * ordinal
            geo_sq_sum += weight * geo * geo
            ord_sq_sum += weight * ordinal * ordinal
            score_sq_sum += weight * score * score
            total_weight += weight

        if total_weight <= 0:
            geo_out[t] = 0.0
            ord_out[t] = 0.0
            score_out[t] = 0.0
        else:
            geo_mean = geo_sum / total_weight
            ord_mean = ord_sum / total_weight
            score_mean = geo_mean + cfg.lam * ord_mean
            geo_out[t] = geo_mean
            ord_out[t] = ord_mean
            score_out[t] = score_mean
            geo_var_out[t] = max(
                geo_sq_sum / total_weight - geo_mean * geo_mean, 0.0
            )
            ord_var_out[t] = max(
                ord_sq_sum / total_weight - ord_mean * ord_mean, 0.0
            )
            score_var_out[t] = max(
                score_sq_sum / total_weight - score_mean * score_mean, 0.0
            )

    return (
        geo_out,
        ord_out,
        geo_var_out,
        ord_var_out,
        score_out,
        score_var_out,
    )


def distribution_score_components(store, table, triples: np.ndarray, cfg):
    geo, ordinal, _gv, _ov, _sc, _sv = _distribution_score_moments(
        store, table, triples, cfg
    )
    return geo, ordinal


def distribution_score_stats(store, table, triples: np.ndarray, cfg) -> dict:
    geo, ordinal, geo_var, ord_var, score_mean, score_var = (
        _distribution_score_moments(store, table, triples, cfg)
    )
    return {
        "geo_mean": geo,
        "geo_var": geo_var,
        "geo_std": np.sqrt(geo_var),
        "ordinal_mean": ordinal,
        "ordinal_var": ord_var,
        "ordinal_std": np.sqrt(ord_var),
        "score_mean": score_mean,
        "score_var": score_var,
        "score_std": np.sqrt(score_var),
    }


def score_components(store, table, triples: np.ndarray, cfg) -> tuple[np.ndarray, np.ndarray]:
    return geo_scores(store, table, triples, cfg), ordinal_scores(store, triples, cfg)


def support_overlap_scores(store, triples: np.ndarray, cfg) -> np.ndarray:
    """Sobreposicao de suporte por tripla, em [0, 1].

    - pair_jaccard_mean: media das tres Jaccards |O_i & O_j| / |O_i | O_j|;
    - triple_jaccard: |O_a & O_b & O_c| / |O_a | O_b | O_c|.
    """
    triples = np.asarray(triples, dtype=np.int64)
    if triples.size == 0:
        return np.empty(0, dtype=np.float64)
    out = np.empty(len(triples), dtype=np.float64)
    masks = store.masks
    mode = cfg.overlap_mode
    for t in range(len(triples)):
        a, b, c = int(triples[t, 0]), int(triples[t, 1]), int(triples[t, 2])
        ma, mb, mc = masks[a], masks[b], masks[c]
        sa, sb, sc = ma.bit_count(), mb.bit_count(), mc.bit_count()
        nab = (ma & mb).bit_count()
        nac = (ma & mc).bit_count()
        nbc = (mb & mc).bit_count()
        if mode == "triple_jaccard":
            nabc = (ma & mb & mc).bit_count()
            union = sa + sb + sc - nab - nac - nbc + nabc
            out[t] = (nabc / union) if union > 0 else 0.0
        else:
            uab = sa + sb - nab
            uac = sa + sc - nac
            ubc = sb + sc - nbc
            jab = (nab / uab) if uab > 0 else 0.0
            jac = (nac / uac) if uac > 0 else 0.0
            jbc = (nbc / ubc) if ubc > 0 else 0.0
            out[t] = (jab + jac + jbc) / 3.0
    return out


def apply_missing_policy(store, triples: np.ndarray, scores: np.ndarray, cfg) -> np.ndarray:
    """Aplica penalidade de baixa sobreposicao e/ou filtro minimo de sobreposicao.

    missing_policy="available": o escore fica como esta (comparacoes apenas
    nos homologos compartilhados). "penalize": subtrai
    missing_penalty * (1 - overlap). min_overlap > 0 transforma em -inf as
    triplas com sobreposicao abaixo do limiar (o chamador as descarta).
    """
    scores = np.asarray(scores, dtype=np.float64).copy()
    needs_overlap = (cfg.min_overlap > 0.0) or (
        cfg.missing_policy == "penalize" and cfg.missing_penalty > 0.0
    )
    if not needs_overlap:
        return scores
    overlap = support_overlap_scores(store, triples, cfg)
    if cfg.missing_policy == "penalize":
        scores -= cfg.missing_penalty * (1.0 - overlap)
    if cfg.min_overlap > 0.0:
        scores = np.where(overlap >= cfg.min_overlap, scores, -np.inf)
    return scores


def score_triples(store, table, triples: np.ndarray, cfg) -> np.ndarray:
    triples = np.asarray(triples, dtype=np.int64)
    if triples.size == 0:
        return np.empty(0, dtype=np.float64)
    uncertain = store.uncertain[triples].any(axis=1)
    geo = np.empty(len(triples), dtype=np.float64)
    ordinal = np.empty(len(triples), dtype=np.float64)
    if (~uncertain).any():
        g, o = score_components(store, table, triples[~uncertain], cfg)
        geo[~uncertain] = g
        ordinal[~uncertain] = o
    if uncertain.any():
        g, o = distribution_score_components(
            store, table, triples[uncertain], cfg
        )
        geo[uncertain] = g
        ordinal[uncertain] = o
    scores = geo + cfg.lam * ordinal
    return apply_missing_policy(store, triples, scores, cfg)


def score_triples_stats(store, table, triples: np.ndarray, cfg) -> dict:
    """Media, variancia e desvio dos escores (por tripla).

    Triplas deterministicas tem variancia 0; triplas com distribuicoes de
    estados usam os momentos da expectativa sobre os estados.
    """
    triples = np.asarray(triples, dtype=np.int64)
    keys = (
        "score_mean",
        "score_var",
        "score_std",
        "geo_mean",
        "geo_var",
        "geo_std",
        "ordinal_mean",
        "ordinal_var",
        "ordinal_std",
    )
    if triples.size == 0:
        return {k: np.empty(0, dtype=np.float64) for k in keys}
    K = len(triples)
    out = {k: np.zeros(K, dtype=np.float64) for k in keys}
    uncertain = store.uncertain[triples].any(axis=1)
    deterministic = ~uncertain
    if deterministic.any():
        g, o = score_components(store, table, triples[deterministic], cfg)
        out["geo_mean"][deterministic] = g
        out["ordinal_mean"][deterministic] = o
        out["score_mean"][deterministic] = g + cfg.lam * o
    if uncertain.any():
        stats = distribution_score_stats(
            store, table, triples[uncertain], cfg
        )
        for k in keys:
            out[k][uncertain] = stats[k]
    out["score_mean"] = apply_missing_policy(
        store, triples, out["score_mean"], cfg
    )
    out["score_std"] = np.sqrt(np.maximum(out["score_var"], 0.0))
    out["geo_std"] = np.sqrt(np.maximum(out["geo_var"], 0.0))
    out["ordinal_std"] = np.sqrt(np.maximum(out["ordinal_var"], 0.0))
    return out


def tie_key(score: float, a: int, b: int, c: int) -> tuple:
    """Chave de selecao: maior score; desempate deterministico (a,b,c)."""
    return (-float(score), int(a), int(b), int(c))
