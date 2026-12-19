"""Kernels Numba para os lacos quentes.

Compilados apenas quando Numba esta disponivel. As funcoes Python-side que
preparam os dados ficam em `numba_backend.py`.
"""
from __future__ import annotations

import numpy as np

try:  # pragma: no cover - depende do ambiente
    from numba import njit

    NUMBA_AVAILABLE = True
except Exception:  # pragma: no cover
    NUMBA_AVAILABLE = False


if NUMBA_AVAILABLE:

    @njit(cache=True)
    def _ctz64(x):
        """Indice do bit menos significativo de um uint64 nao nulo."""
        if x == 0:
            return 64
        n = 0
        if (x & np.uint64(0xFFFFFFFF)) == 0:
            n += 32
            x = x >> np.uint64(32)
        if (x & np.uint64(0xFFFF)) == 0:
            n += 16
            x = x >> np.uint64(16)
        if (x & np.uint64(0xFF)) == 0:
            n += 8
            x = x >> np.uint64(8)
        if (x & np.uint64(0xF)) == 0:
            n += 4
            x = x >> np.uint64(4)
        if (x & np.uint64(0x3)) == 0:
            n += 2
            x = x >> np.uint64(2)
        if (x & np.uint64(0x1)) == 0:
            n += 1
        return n

    @njit(cache=True)
    def _popcount64(x):
        x = x - ((x >> np.uint64(1)) & np.uint64(0x5555555555555555))
        x = (x & np.uint64(0x3333333333333333)) + (
            (x >> np.uint64(2)) & np.uint64(0x3333333333333333)
        )
        x = (x + (x >> np.uint64(4))) & np.uint64(0x0F0F0F0F0F0F0F0F)
        return np.int64(
            (x * np.uint64(0x0101010101010101)) >> np.uint64(56)
        )

    @njit(cache=True)
    def _common_at_least(hom, i, j, k, need):
        total = 0
        for w in range(hom.shape[1]):
            total += _popcount64(hom[i, w] & hom[j, w] & hom[k, w])
            if total >= need:
                return True
        return False

    @njit(cache=True)
    def ordinal_scores_kernel(tri, hs, rs, pattern_table, strict_ids, scorer_code):
        """D_ord em lote: hs/rs sao listas tipadas de arrays (ids de homologo
        e escalares ordinais), indexadas pelo id da especie.

        scorer_code: 0 = strict_fraction, 1 = dominance.
        """
        out = np.empty(tri.shape[0], dtype=np.float64)
        n_strict = strict_ids.shape[0]
        for t in range(tri.shape[0]):
            a = tri[t, 0]
            b = tri[t, 1]
            c = tri[t, 2]
            ha = hs[a]
            hb = hs[b]
            hc = hs[c]
            ra_arr = rs[a]
            rb_arr = rs[b]
            rc_arr = rs[c]
            la = ha.shape[0]
            lb = hb.shape[0]
            lc = hc.shape[0]
            ia = 0
            ib = 0
            ic = 0
            total = 0
            counts = np.zeros(13, dtype=np.int64)
            while ia < la and ib < lb and ic < lc:
                va = ha[ia]
                vb = hb[ib]
                vc = hc[ic]
                if va == vb and vb == vc:
                    ra = ra_arr[ia]
                    rb = rb_arr[ib]
                    rc = rc_arr[ic]
                    s1 = 0
                    if ra > rb:
                        s1 = 1
                    elif ra < rb:
                        s1 = -1
                    s2 = 0
                    if ra > rc:
                        s2 = 1
                    elif ra < rc:
                        s2 = -1
                    s3 = 0
                    if rb > rc:
                        s3 = 1
                    elif rb < rc:
                        s3 = -1
                    code = (s1 + 1) * 9 + (s2 + 1) * 3 + (s3 + 1)
                    pid = int(pattern_table[code])
                    counts[pid] += 1
                    total += 1
                    ia += 1
                    ib += 1
                    ic += 1
                else:
                    m = va
                    if vb < m:
                        m = vb
                    if vc < m:
                        m = vc
                    if va == m:
                        ia += 1
                    if vb == m:
                        ib += 1
                    if vc == m:
                        ic += 1
            if total == 0:
                out[t] = 0.0
            else:
                if scorer_code == 0:
                    s = np.int64(0)
                    for q in range(n_strict):
                        s += counts[strict_ids[q]]
                    out[t] = np.float64(s) / np.float64(total)
                else:
                    mx = np.int64(0)
                    for q in range(n_strict):
                        v = counts[strict_ids[q]]
                        if v > mx:
                            mx = v
                    out[t] = np.float64(mx) / np.float64(total)
        return out

    @njit(cache=True)
    def enumerate_triangles_kernel(adj, hom, alive, min_shared, r, out, mode):
        """Lista triangulos validos com bitmasks uint64.

        adj: (capacidade, W) vizinhanca de pares com count >= min_pair_shared.
        hom: (capacidade, Wh) mascaras de homologos.
        r < 0  : todas as triplas i<j<k;
        r >= 0 : apenas triplas que contem r ((u, v, r), u<v).
        mode 0 conta, mode 1 preenche `out` (K,3).
        """
        cap = adj.shape[0]
        W = adj.shape[1]
        total = 0
        if r < 0:
            for i in range(cap):
                if not alive[i]:
                    continue
                for wi in range(W):
                    bits = adj[i, wi]
                    while bits != 0:
                        b = _ctz64(bits)
                        bits = bits & (bits - np.uint64(1))
                        j = wi * 64 + b
                        if j <= i or j >= cap or not alive[j]:
                            continue
                        for wj in range(W):
                            bits2 = adj[i, wj] & adj[j, wj]
                            while bits2 != 0:
                                b2 = _ctz64(bits2)
                                bits2 = bits2 & (bits2 - np.uint64(1))
                                k = wj * 64 + b2
                                if k <= j or k >= cap or not alive[k]:
                                    continue
                                if _common_at_least(hom, i, j, k, min_shared):
                                    if mode == 1:
                                        out[total, 0] = i
                                        out[total, 1] = j
                                        out[total, 2] = k
                                    total += 1
        else:
            for wi in range(W):
                bits = adj[r, wi]
                while bits != 0:
                    b = _ctz64(bits)
                    bits = bits & (bits - np.uint64(1))
                    u = wi * 64 + b
                    if u >= cap or u == r or not alive[u]:
                        continue
                    for wv in range(W):
                        bits2 = adj[r, wv]
                        while bits2 != 0:
                            b2 = _ctz64(bits2)
                            bits2 = bits2 & (bits2 - np.uint64(1))
                            v = wv * 64 + b2
                            if v <= u or v == r or v >= cap or not alive[v]:
                                continue
                            uw = v >> 6
                            ub = v & 63
                            if ((adj[u, uw] >> np.uint64(ub)) & np.uint64(1)) == 0:
                                continue
                            if _common_at_least(hom, u, v, r, min_shared):
                                if mode == 1:
                                    out[total, 0] = u
                                    out[total, 1] = v
                                    out[total, 2] = r
                                total += 1
        return total

else:  # pragma: no cover
    ordinal_scores_kernel = None
    enumerate_triangles_kernel = None

