# Plano de Implementação — Representação Estruturada e Esparsa

**Documento complementar à proposta** [proposta-representacao-estruturada-esparsa.md](./proposta-representacao-estruturada-esparsa.md)

| | |
|---|---|
| Versão | 1.1 |
| Data | 14/12/2026 |
| Escopo | Escolha de linguagem, arquitetura de código, algoritmos, testes e roadmap para implementar a proposta |
| Status | Implementação inicial (Python/NumPy) em `filomaid/` |

---

> **Nota de status (14/12/2026).** A implementação está em [`filomaid/`](./FILO MAID) (testes em [`tests/`](./tests), uso no [`README.md`](./README.md)). A camada Python/NumPy cobre M1–M3 e M5 (CLI, NPZ, plano de memória, oráculo/paridade). Decisões aplicadas: **D1 = (a) soma por pares**; **escore estático** `geo + lam*ord` (sem normalização por rodada, para manter a heap incremental exata); **máscara única** `union`/`intersection`, default `union`. Redução ordinal (`pca_axis`, `centroid`, `projection`) e resumo ordinal (`strict_fraction`, `dominance`) são configuráveis. **Numba foi instalado e integrado** (kernels para `D_ord` em lote e enumeração de triângulos/incrementais; fallback `backend="numpy"`). Também foram adicionados a interface plugável de embeddings e o comando `sensitivity`; a construção da tabela esparsa de pares e um kernel C++ opcional permanecem como otimizações futuras.

---

## Sumário

1. [Recomendação de linguagem](#1-recomendação-de-linguagem)
2. [Premissas e decisões em aberto](#2-premissas-e-decisões-em-aberto)
3. [Arquitetura de módulos](#3-arquitetura-de-módulos)
4. [Modelo de dados e memória](#4-modelo-de-dados-e-memória)
5. [Algoritmos](#5-algoritmos)
6. [Desempenho e paralelismo](#6-desempenho-e-paralelismo)
7. [Núcleo nativo em C++](#7-núcleo-nativo-em-c)
8. [Testes e validação](#8-testes-e-validação)
9. [Roadmap e marcos](#9-roadmap-e-marcos)
10. [Riscos e mitigação](#10-riscos-e-mitigação)
11. [Estrutura do repositório](#11-estrutura-do-repositório)
12. [Próximos passos](#12-próximos-passos)

---

## 1. Recomendação de linguagem

> **Resposta curta:** **Python** como camada de orquestração e prototipagem; **Numba** para os primeiros laços quentes; **C++17** (via pybind11) se e quando o profiling exigir. Se for obrigatório escolher uma única linguagem para tudo: **Python** para entregar a primeira versão validada, **C++** para produção em escala. **C** e **Go** não são recomendados para o núcleo.

### 1.1 O que o problema exige da linguagem

- **Blocos numéricos densos** por homólogo: \(G^{(h)} = X_h X_h^{\mathsf T}\), com \(X_h \in \mathbb{R}^{m_h\times e}\). BLAS resolve bem.
- **Laços combinatórios irregulares**: enumeração de triplas candidatas, interseções de listas ordenadas de homólogos, avaliação de métricas com \(|R|\) variável. É aqui que o custo explode.
- **Estruturas esparsas e controle de memória**: \(S\) componentes de e dimensões, bitsets de máscara, matriz de pares, heap; o pico de memória precisa ser previsível (ver §10.6 da proposta).
- **Integração com o ecossistema de embeddings** (Python) e com o pipeline existente.
- **Paralelismo** por homólogo e por tripla candidata.

### 1.2 Matriz de decisão

| Critério | Python | C++ | C | Go |
|---|---|---|---|---|
| Prototipagem e validação | ✓✓✓ | ✓ | ✓ | ✓✓ |
| Desempenho em laços combinatórios | ✓ (✓✓ com Numba/Cython) | ✓✓✓ | ✓✓✓ | ✓✓ |
| Controle de memória | ✓✓ (NumPy) | ✓✓✓ | ✓✓✓ | ✓✓ (GC) |
| Ecossistema numérico/BLAS/GPU | ✓✓✓ | ✓✓✓ | ✓ | ✓ |
| Integração com geração de embeddings | ✓✓✓ | ✓✓ (via pybind11) | ✓ | ✓✓ |
| Paralelismo | ✓✓ (GIL; NumPy libera) | ✓✓✓ (OpenMP) | ✓✓ | ✓✓✓ (goroutines) |
| Segurança e manutenção | ✓✓✓ | ✓✓ | ✓ | ✓✓✓ |
| Custo de desenvolvimento | baixo no início, alto se todo o laço for Python | médio/alto | alto | médio |

### 1.3 Argumentos, por linguagem

- **Python puro não escala no laço quente.** Cada tripla candidata pode significar dezenas de operações com \(|R|\) variável; com \(10^6\) a \(10^8\) candidatas, o overhead por iteração domina. Além disso, um objeto Python por tripla na heap custa dezenas a centenas de bytes, contra ~32 bytes em arranjo nativo. **Mas** NumPy resolve os blocos \(G^{(h)}\) via BLAS e Numba compila laços com overhead próximo de C++. Python continua sendo a melhor cola para I/O, embeddings, configuração e testes.
- **C++** é a escolha natural para o núcleo: controle de layout (CSR em `std::vector`/arrays), Eigen para álgebra, OpenMP para paralelizar por homólogo ou por tripla, pybind11 para expor ao Python. É o que evita a "segunda reescrita" e dá controle de pico de memória. Custo: iteração mais lenta, build system, testes em C++.
- **C** entrega desempenho comparável ao C++ sem ganho de expressividade e com custo de desenvolvimento/segurança maior (liberação de memória manual, sem templates/containers). Só se justifica em ambiente embarcado ou restrição externa forte.
- **Go** tem boa concorrência (goroutines) e produtividade, mas o ecossistema numérico é fraco (gonum; BLAS via cgo), não há equivalente ao Eigen e o GC adiciona imprevisibilidade. É razoável para CLI/serviço/orquestração, não para o núcleo numérico. Se o restante do sistema já for Go e a escala for moderada, pode ser a linguagem de orquestração — mas o laço de candidatas continua pedindo kernel nativo.
- **Rust** (fora do conjunto avaliado) seria uma alternativa moderna ao C++; não muda a conclusão C++ para o núcleo.

### 1.4 Onde cada linguagem entra

| Camada | Linguagem alvo |
|---|---|
| I/O, validação, CLI, configuração, logging | Python |
| Redução ordinal \(\varphi_h\) (fit e transform) | Python/NumPy, com fallback nativo |
| Representação CSR, índice invertido, bitsets | Python (fase 1) → C++ (fase final) |
| Laços de candidatas, métricas, heap, fusão | **Núcleo nativo** (Numba ou C++) |
| Testes de paridade, sensibilidade, benchmarks | Python (pytest, Hypothesis) |
| Rodagem em escala | binário nativo com orquestração Python |

**Estratégia recomendada:** fase 1 em Python+NumPy (com testes e oráculo); identificar o gargalo; portar os kernels K1–K5 da §6.3 para Numba; se o perfil ainda exigir, portar os mesmos kernels para C++17 atrás de um backend comum. O contrato de API não muda entre backends.

---

## 2. Premissas e decisões em aberto

Algumas decisões de modelagem precisam ser fechadas **antes** de codificar, porque mudam a API e o custo:

| # | Decisão | Opções | Recomendação | Impacto |
|---|---|---|---|---|
| D1 | \(D_{\text{geo}}\) | (a) soma por par na interseção de cada par; (b) volume de Gram restrito à interseção comum \(R=O_a\cap O_b\cap O_c\) | **(a) — decisão do projeto**: soma por pares, com \(A_{ij}\) memoizado (custo O(1) por tripla). A ressalva geométrica da §9.2 da proposta permanece | Métrica e custo (ver §5.3) |
| D2 | Escore ordinal | (a) perfil dos 13 padrões ordinais fracos de \((r_a,r_b,r_c)\); (b) uma função escalar explícita desse perfil | Implementado: `strict_fraction` (default) e `dominance`, com o perfil de 13 padrões preservado | Resultado das fusões |
| D3 | Máscara na fusão | união, interseção ou híbrida | Implementado máscara única: `union` (default) ou `intersection`; duas máscaras ficam como evolução | Suporte e custo futuros |
| D4 | Escalarização \(D_{\text{geo}}/D_{\text{ord}}\) | z-scores, ranks, lexicográfico, Borda; \(\lambda\) | Implementado escore estático `geo + lam*ord` (sem normalização por rodada, para preservar a heap incremental) | Resultado das fusões |
| D5 | Escala e hardware | valores de \(n, H, e, s_i\), \(\rho\); CPU/GPU | levantar com o dataset real antes de escolher o backend | Orçamento e projeto |
| D6 | Entrada/saída | CSV/Parquet/NPZ; Newick/JSON/CSV | Parquet + NPZ de embeddings; histórico de fusões em CSV + dendrograma | Integração |

D1–D4 estão fechadas na primeira implementação, com as opções relevantes expostas via configuração; a validação de sensibilidade de \(\lambda\), \(\tau\) e \(\varphi\) segue recomendada.

---

## 3. Arquitetura de módulos

```
filomaid/                       # nome de trabalho
├── config.py                  # dataclass Config + carga de YAML validada
├── representation.py          # CSR esparso, máscaras, bitsets, invariantes
├── index.py                   # índice invertido h → espécies; m_h; pair counts
├── ordinal.py                 # redução φ_h (fit/transform) e r_ih
├── candidates.py              # filtro τ, grafo de pares, listagem de triângulos
├── metrics.py                 # D_geo, D_ord, normalização, escalarização
├── fusion.py                  # medoide/centroide por homólogo; políticas de máscara
├── search.py                  # heap, avaliação lazy, laço de rodadas, versionamento
├── backend.py                 # enumeração nativa (Numba) + kernel C++ opcional
├── diagnostics.py             # ρ, histograma de m_h, pico de memória, latência
├── cli.py                     # `filomaid run|validate|bench`
└── _core/                     # C++ (fase final)
    ├── CMakeLists.txt
    ├── store.hpp / store.cpp
    ├── candidates.cpp
    ├── metrics.cpp
    ├── heap.cpp
    └── bindings.cpp           # pybind11
```

### 3.1 API principal (rascunho)

```python
from dataclasses import dataclass
from typing import Literal, Protocol
import numpy as np

@dataclass(frozen=True)
class Config:
    min_shared: int = 3                 # τ: mínimo de homólogos em comum na tripla
    min_pair_shared: int = 3            # filtro prévio no grafo de pares
    mask_policy: Literal["union", "intersection", "hybrid"] = "hybrid"
    fusion: Literal["centroid", "medoid"] = "centroid"
    geo_variant: Literal["common_support", "pairwise_sum"] = "common_support"
    normalize_geo: Literal["logdet_per_dim", "cosine_mean"] = "logdet_per_dim"
    ordinal_reducer: Literal["pca_axis", "archetype", "centroid", "cluster"] = "pca_axis"
    ordinal_k: int = 2
    ord_scorer: str = "strict_fraction" # D2 — definir
    lam: float = 0.5
    score_norm: Literal["rank", "zscore"] = "rank"
    reg: float = 1e-9
    seed: int = 0

@dataclass
class Store:
    """CSR esparso: componentes observados por espécie."""
    n: int
    H: int
    e: int
    offsets: np.ndarray        # int64 (n+1,)
    homol: np.ndarray          # int32 (S,), ordenado por espécie
    X: np.ndarray              # float32/64 (S, e)
    sp_owner: np.ndarray       # int32 (S,), espécie dona do componente
    r: np.ndarray              # float64 (S,), ordinal após φ
    norm2: np.ndarray          # float32 (S,), ||x||² (opcional)
    capacity: int              # n + ceil(n/2) ids estáveis
    # derivados: bitset (n, ceil(H/64)) uint64

class Backend(Protocol):
    def pair_stats(self, st: Store) -> tuple[np.ndarray, np.ndarray]: ...
    def candidate_triples(self, st: Store, cfg: Config) -> np.ndarray: ...
    def eval_triples(self, st: Store, tri: np.ndarray, cfg: Config) -> np.ndarray: ...
    def fuse(self, st: Store, a: int, b: int, c: int, cfg: Config) -> int: ...
```

O `Backend` é a fronteira de migração: `NumpyBackend` (fase 1), `NumbaBackend` (fase 2), `CppBackend` (fase 3), todos com a mesma semântica — o teste de paridade roda permutando os backends.

---

## 4. Modelo de dados e memória

### 4.1 Espécie como lista esparsa

```python
class Store:
    def support(self, i: int) -> np.ndarray:          # ids de homólogos ordenados
        return self.homol[self.offsets[i]:self.offsets[i+1]]

    def has(self, i: int, h: int) -> bool:            # via bitset, O(1)
        return bool(self.bitset[i, h >> 6] & (1 << (h & 63)))

    def component_positions(self, i: int) -> np.ndarray:
        return np.arange(self.offsets[i], self.offsets[i+1])
```

Invariantes (checadas em teste e em `validate`):

- `homol` estritamente crescente dentro de cada fatia;
- `offsets[0]=0`, `offsets[n]=S`, `len(X)=S`;
- bitset consistente com `support`;
- `r` definido para todo componente após a etapa ordinal.

### 4.2 Índice invertido

```python
def build_inverted(st: Store) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # counting sort por homólogo; devolve offsets_h (H+1,), species (S,), comp_pos (S,)
    counts = np.bincount(st.homol, minlength=st.H)
    offsets_h = np.concatenate(([0], np.cumsum(counts)))
    order = np.argsort(st.homol, kind="stable")     # posições dos componentes em X
    species = st.sp_owner[order]                    # espécie dona de cada posição
    return offsets_h, species, order
```

Na representação estável, cada componente conhece sua espécie (`sp_owner[S]`), o que evita remapeamentos; espécies removidas por fusão ficam marcadas como inativas.

### 4.3 Orçamento de memória

| Estrutura | Tamanho |
|---|---|
| Componentes \(X\) | \(S\cdot e\cdot 4\) (float32) ou \(8\) (float64) bytes |
| CSR | offsets \(8(n+1)\) + ids \(4S\) |
| Bitsets | \(8n\lceil H/64\rceil\) |
| Matriz de pares (\(S_{ij}\) e contagens) | \(m^2\cdot 12\) bytes (ou esparsa) |
| Cache de Gram por homólogo (opcional) | \(8\sum_h m_h^2\) bytes |
| Heap de candidatas | \(K\cdot \text{sizeof(entry)}\) |
| Histórico de fusões | \(O(n)\times\) campos |

**Regra de guarda:** antes de rodar, estimar \(S\cdot e\cdot 4 + 12m^2 + 8\sum_h m_h^2 + 48K\) e comparar com `memory_budget_mb`. Se estourar, nesta ordem: desligar o cache de Gram; trocar a matriz de pares para CSR esparsa; limitar a heap (top-\(K\) ou melhor tripla por par); processar embeddings em blocos/float16.

### 4.4 Heap

- Fase 1: `heapq` do Python, entradas `(-score, a, b, c)` — simples, mas pesado em memória e lento.
- Fase final: heap binário nativo sobre arranjos structs (`score: float64, a/b/c: int32`), com `array`-based `push/pop` e poda de entradas mortas; limitação opcional a top-\(K\).
- Entradas de triplas com espécies removidas ou versões antigas são descartadas **na extração** (lazy deletion), nunca varrendo a heap por rodada.

---

## 5. Algoritmos

### 5.1 Construção e índice

```python
def prepare(raw, cfg) -> Store:
    st = build_csr(raw)                       # offsets, homol, X (float64 para acumulação)
    st.bitset = build_bitsets(st)             # (n, ceil(H/64))
    st.inv = build_inverted(st)               # h → (espécie, posição do componente)
    st.norm2 = (st.X.astype(np.float64) ** 2).sum(axis=1)
    st.r = fit_transform_ordinal(st, cfg)     # φ_h ajustado nos dados observados
    st = filter_homologues(st, cfg)           # opcional: remove homólogos sem valor global
    return st
```

### 5.2 Estatísticas de pares e candidatas (filtro \(\tau\))

```python
def pair_stats(st: Store, backend):
    # C[i,j] = |O_i ∩ O_j|;  A[i,j] = Σ_{h∈O_i∩O_j} <x_i,h, x_j,h>
    # itera por homólogo: C[idx,idx] += 1; A[idx,idx] += X_h @ X_h.T
    ...
```

```python
def candidate_triples(st: Store, cfg) -> np.ndarray:
    # 1) arestas do grafo de pares: C[i,j] >= min_pair_shared
    # 2) para cada aresta (i,j), i<j:
    #      N = adj[i] & adj[j] & {k > j}
    #      para cada k em N: se popcount(bitset[i] & bitset[j] & bitset[k]) >= min_shared:
    #          emite (i,j,k)
    # 3) retorna array (K,3) — cada triângulo uma única vez
    ...
```

Custo: contagens \(O\!\left(\sum_h m_h^2\right)\); a listagem de triângulos é proporcional ao número de triângulos candidatos **após** o filtro (na pior caso denso, \(O(m^3)\), inevitável).

> **Nota de implementação:** o filtro de arestas exige `min_pair_shared ≤ min_shared`; se \(C_{ij}\) e \(C_{ik}\) são altos mas \(C_{jk}\) não, a tripla é verificada e descartada pela interseção dos três (bitset). Bitset de H bits (ex.: \(H=10^4\) → 157 palavras de 64 bits) é muito mais rápido que merge de listas para essa verificação.

### 5.3 Métricas

**\(D_{\text{geo}}\) (variante recomendada, sobre \(R=O_a\cap O_b\cap O_c\)).** A interseção devolve posições alinhadas dos componentes, não só ids:

```python
def intersect_positions(a: np.ndarray, b: np.ndarray, c: np.ndarray):
    """a,b,c são ids ordenados; devolve três arrays de posições alinhadas."""
    ia = ib = ic = 0
    pa, pb, pc = [], [], []
    while ia < len(a) and ib < len(b) and ic < len(c):
        v = min(a[ia], b[ib], c[ic])
        if a[ia] == b[ib] == c[ic] == v:
            pa.append(ia); pb.append(ib); pc.append(ic)
            ia += 1; ib += 1; ic += 1
        else:
            if a[ia] == v: ia += 1
            if b[ib] == v: ib += 1
            if c[ic] == v: ic += 1
    return pa, pb, pc
```

```python
def geo_common_support(st, pos_a, pos_b, pos_c, cfg) -> float:
    if len(pos_a) < cfg.min_shared:
        return -np.inf
    xa, xb, xc = st.X[pos_a], st.X[pos_b], st.X[pos_c]   # |R| × e
    M = np.array([
        [st.norm2[pos_a].sum(), np.einsum("ij,ij->", xa, xb), np.einsum("ij,ij->", xa, xc)],
        [np.einsum("ij,ij->", xb, xa), st.norm2[pos_b].sum(), np.einsum("ij,ij->", xb, xc)],
        [np.einsum("ij,ij->", xc, xa), np.einsum("ij,ij->", xc, xb), st.norm2[pos_c].sum()],
    ], dtype=np.float64)
    M += cfg.reg * np.eye(3)
    try:
        L = np.linalg.cholesky(M)
    except np.linalg.LinAlgError:
        return -np.inf
    logdet = 2.0 * np.log(np.diag(L)).sum()
    return logdet / (st.e * len(pos_a))   # normalização por dimensão
```

Cuidados:

- **Amostra/posição**: `norm2` deve ser float64 na acumulação; `X` pode ser float32.
- **Cache opcional por homólogo**: se \(\sum_h m_h^2\) couber no orçamento, pré-computar \(G^{(h)}\) e trocar o cálculo por \(O(|R|)\) leituras (a métrica usa só os pares em \(R\)).
- **Variante "pairwise_sum" (D1-a)**: usa \(A_{ij}\) já acumulado e é \(O(1)\) por tripla, mas não tem a interpretação de volume em um espaço comum — só deve ser usada se a decisão de modelagem for essa.
- **Cholesky 3×3** com regularização em vez de `det` direto: evita cancelamento e garante volume não negativo.

**\(D_{\text{ord}}\).** Para cada \(h \in R\), classificam-se os 13 ordenamentos fracos possíveis de \((r_{a,h}, r_{b,h}, r_{c,h})\):

```python
WEAK_ORDERS = 13  # 0..5: ordens estritas; 6..11: um empate; 12: tudo igual

def ord_profile(st, pos_a, pos_b, pos_c) -> np.ndarray:
    ra, rb, rc = st.r[pos_a], st.r[pos_b], st.r[pos_c]
    counts = np.zeros(WEAK_ORDERS, dtype=np.int64)
    for x, y, z in zip(ra, rb, rc):
        counts[code_weak_order(x, y, z)] += 1
    return counts

def ord_score(profile: np.ndarray, scorer: str) -> float:
    n = int(profile.sum())
    if n == 0:
        return 0.0
    if scorer == "strict_fraction":       # exemplo; definição é decisão D2
        return profile[:6].sum() / n      # apenas as ordens estritas
    raise NotImplementedError(scorer)
```

O **escore exato é decisão D2**: a implementação deve manter o perfil (13 contagens) separado da função que o resume, para permitir trocar sem mexer na métrica geométrica. A redução \(\varphi_h\) e o ajuste por homólogo ficam em `ordinal.py`; `r` é recalculado apenas para componentes novos (fusão) ou na preparação.

### 5.4 Escalarização e heap

```python
def combine(geo: np.ndarray, ord_: np.ndarray, lam: float) -> np.ndarray:
    # rank ou z-score por rodada, robusto a outliers; NaN/∞ → -inf
    g = rank_normalize(geo)
    o = rank_normalize(ord_)
    return g + lam * o
```

- Triplas com `D_geo = -inf` (suporte insuficiente ou Gram singular) são descartadas.
- **Desempate determinístico:** ordenar por `(-score, a, b, c)` com ids estáveis; nunca depender da ordem de inserção na heap. Necessário para reprodutibilidade (inclusive com paralelismo — usar redução determinística ou ordenar resultados).

### 5.5 Fusão e atualização incremental

```python
def fuse(st, a, b, c, cfg) -> int:
    r = st.new_species_id()                      # id estável, append em todos os arrays
    R = merge_mask(st, a, b, c, cfg.mask_policy) # cobertura: união; core: interseção
    for h in R:
        obs = [st.pos(i, h) for i in (a, b, c) if st.has(i, h)]
        if cfg.fusion == "centroid":
            x = st.X[obs].mean(axis=0)
        else:
            x = medoid(st.X[obs], st.norm2[obs])
        st.append_component(r, h, x)              # mantém ordenação por h
    st.r_new = ordinal.transform_for_species(st, r)   # φ_{h}(x) para cada h
    st.rebuild_bitset_row(r)
    return r
```

- `merge_mask`: união (cobertura) e interseção (core) são mantidas em campos distintos se a política híbrida for escolhida; as métricas usam a core.
- O novo componente **não** altera \(D\): continua \(\mathbb{R}^{H\times e}\) com máscara.
- Atualização das estatísticas de pares após a fusão: marcar \(a,b,c\) inativos; calcular a linha/coluna de \(r\) contra as espécies ativas (iterando por homólogo em \(O_r\)); as estatísticas entre espécies remanescentes não mudam.

```python
def run(st, cfg, backend):
    alive = np.zeros(st.capacity, dtype=bool)
    alive[:st.n] = True
    tri = backend.candidate_triples(st, cfg)
    heap = build_heap(backend.eval_triples(st, tri, cfg))
    history = []
    while alive.sum() >= 3:
        while True:
            score, a, b, c = heap.pop()
            if alive[a] and alive[b] and alive[c]:
                break
        r = backend.fuse(st, a, b, c, cfg)
        alive[[a, b, c]] = False
        if memory_budget_exceeded(st):
            raise BudgetExceeded(...)
        push_affected(backend, st, r, alive, heap, cfg)  # triplas (r,u,v) com suporte ≥ τ
        history.append((a, b, c, r, score))
        if should_stop(history, st, cfg):
            break
    return history
```

Checklist de corretude da incrementalização:

1. Somente triplas que contêm \(a,b,c\) ou o novo \(r\) mudam; as demais permanecem válidas (as representações das outras espécies não mudaram).
2. Entradas com espécies inativas são descartadas na extração.
3. \(r\) recebe triplas novas com todos os pares de ativos \((u,v)\) — com poda pelo filtro de suporte.
4. Nenhuma entrada antiga de \(r\) existe (id novo).
5. Após fusão, `alive.sum()` cai 2; encerra quando \(<3\) ou por orçamento.

---

## 6. Desempenho e paralelismo

### 6.1 Onde o tempo vai (previsão)

| Etapa | Custo | Comentário |
|---|---|---|
| Contagem de pares / produto interno por homólogo | \(O\!\left(e\sum_h m_h^2\right)\) | Matmul por bloco; BLAS resolve em NumPy; Numba/C++ para acumulação |
| Listagem de triângulos | \(O(\text{candidatas}+\text{arestas})\) | Bitsets; pior caso \(O(m^3)\) |
| Avaliação de triplas | \(O(e\vert R\vert)\) por tripla, ou \(O(\vert R\vert)\) com cache | Laço quente principal; candidato natural a kernel nativo |
| Heap | \(O(\log n)\) por operação | Nativo para \(K\) grande |
| Fusão | \(O(e\vert O_r\vert)+O(\text{linha de pares})\) | Limitado por \(|O_r|\) |

### 6.2 Estratégia de otimização, nesta ordem

1. **Medir** com dataset sintético realista (distribuição de \(m_h\), \(\rho\), \(|R|\)); instrumentar tempo/memória por etapa.
2. **Filtro \(\tau\) e bitsets** antes de qualquer otimização micro.
3. **Vetorizar por homólogo** (NumPy) e **compilar os laços irregulares** (Numba ou C++).
4. **Paralelizar** por homólogo (matmuls/blocos) e por tripla na avaliação (threads/OpenMP), com divisão dinâmica; cuidado com determinismo na ordem de soma — acumular em float64 e ordenar o resultado.
5. **Avaliação lazy**: prioridade por proxy barato; recalcular exato só ao extrair (requer limitante superior válido; se não houver, avaliar todas e apenas vetorizar).
6. **Cachear \(G^{(h)}\)** se memória permitir; senão calcular sob demanda.
7. **GPU** apenas se os BLAS por homólogo dominarem o perfil; a enumeração de triângulos e a heap continuam no CPU.

### 6.3 Kernels candidatos a Numba/C++ (K1–K5)

- **K1** — acumulação de contagens e \(A_{ij}\) por homólogo.
- **K2** — verificação de interseção por bitset e listagem de triângulos.
- **K3** — avaliação de triplas: interseção, Gram, perfil ordinal.
- **K4** — heap binário nativo com lazy deletion.
- **K5** — atualização de índice/linha de pares/fusão.

Regra prática: começar com NumPy onde há blocos regulares; usar Numba em K2, K3, K4 (laços irregulares); considerar C++ se o pacote precisar de distribuição binária, paralelismo fino ou GPU.

---

## 7. Núcleo nativo em C++

Se o profiling justificar o port (fase M4):

```cpp
// store.hpp
struct Store {
    int32_t n, H, e;
    std::vector<int64_t> offsets;       // n+1
    std::vector<int32_t> homol;         // S, ordenado por espécie
    std::vector<float>   X;             // S*e
    std::vector<uint64_t> bits;         // n * words(H)
    // invariantes verificados no load
};

// bindings.cpp (pybind11)
py::array_t<float> eval_triples(const Store& st,
                                const py::array_t<int32_t>& tri,  // K×3
                                const Config& cfg);
py::array_t<int32_t> candidate_triples(const Store& st, const Config& cfg);
std::vector<int32_t> run_rounds(Store& st, const Config& cfg);
```

Diretrizes:

- **Eigen** (`MatrixXf`/`MatrixXd` mapeados sobre `X` sem cópia) para \(X_h X_h^{\mathsf T}\) e Cholesky 3×3.
- **OpenMP** em `#pragma omp parallel for schedule(dynamic)` sobre homólogos ou blocos de triplas; cada thread acumula em buffers privados e o resultado é reduzido de forma determinística (ou a decisão final é tomada por ordenação total dos scores).
- **Bitsets** implementados à mão (`uint64_t` words + `__builtin_popcountll`) para interseção de máscaras.
- **Heap** própria com arrays (sem `std::priority_queue` de objetos) e lazy deletion.
- **Build**: CMake + pybind11 + scikit-build-core (wheel). Testes em C++ (Catch2/GoogleTest) para K1–K5 e paridade com `NumpyBackend` via pytest no lado Python.
- **Determinismo**: float64 para acumulação; soma por tripla em ordem fixa; desempate por ids; resultados paralelos ordenados antes de atualizar a heap.

---

## 8. Testes e validação

### 8.1 Oráculo e paridade

- **Oráculo**: implementação densa/ingênua (Python puro ou NumPy direto) que materializa tudo e recalcula todas as triplas em cada rodada — só para \(n\le 10\), \(H\le 20\), \(e\) pequeno.
- **Paridade incremental \(\times\) oráculo**: para cada rodada, a tripla vencedora, o score e o histórico de fusões devem coincidir (dentro de tolerância numérica); repetir com todas as combinações de política de máscara, `min_shared`, fusão centroid/medoid.
- **Paridade entre backends**: NumPy vs Numba vs C++ com o mesmo dataset e seed → mesma saída bit a bit (ou tolerância declarada).

### 8.2 Testes unitários e de propriedades

- Invariantes CSR, bitsets, índice invertido, `r` alinhado a `X`.
- Interseção de 3 listas: comparações contra força bruta, inclusive listas vazias/um elemento.
- `geo_common_support`: igual ao cálculo denso projetado em \(R\) via NumPy; volume ≥ 0; posto < 3 → `-inf` (ou valor regularizado documentado).
- Perfil ordinal: contagens somam \(|R|\); simetria sob permutação de \((a,b,c)\) quando o scorer for simétrico.
- Fusão: dimensão \(e\) preservada; máscaras conforme política; medoide escolhe um componente observado; centroide é a média dos presentes.
- Heap: extração sempre devolve a maior entrada ativa; lazy deletion não altera o máximo.
- Propriedades com Hypothesis: máscaras aleatórias, \(S\) aleatório; paridade de `eval` e `fuse`.

### 8.3 Testes numéricos e de integração

- Datasets sintéticos com \(\rho\) controlado (denso, esparso, quase degenerado) e casos com Gram singular.
- Regressão de performance com seeds fixos: tempo, pico de memória, \(K\) candidatas, número de avaliações exatas.
- Golden tests: histórico de fusões e dendrograma esperados para datasets pequenos.
- Testes de sensibilidade de \(\lambda\), \(\tau\), \(\varphi\) (ver §10.4–10.5 da proposta) como scripts, não como testes unitários.

---

## 9. Roadmap e marcos

| Marco | Conteúdo | Entregável | Critério de saída | Estimativa |
|---|---|---|---|---|
| **M0** | Fechar D1–D6; config schema; contrato de dados | `config.py`, ADR, dataset sintético | Especificação revisada e aprovada | 2–3 dias |
| **M1** | CSR, bitsets, índice invertido, I/O, oráculo | pacote mínimo + `prepare` | Paridade com oráculo em \(n\le 10\) | ~1 semana |
| **M2** | Contagem de pares, filtro \(\tau\), triângulos, \(D_{\text{geo}}\), \(D_{\text{ord}}\), escalarização | `metrics.py`, `candidates.py` | Testes de métrica; K candidatas medida | ~2 semanas |
| **M3** | Heap, fusão, máscaras, laço incremental, diagnósticos | `search.py`, `fusion.py` | Paridade incremental × oráculo; log por rodada | ~2 semanas |
| **M4** | Profiling; kernels Numba/C++; paralelismo; heap nativa; cache/lazy | backend otimizado | Tempo/memória dentro do orçamento em dados reais | ~2–3 semanas |
| **M5** | CLI, config, logging, orçamento, CI, documentação; empacotamento | release | Execução completa no dataset real com relatório de custo | ~1 semana |

Estimativas indicativas para um desenvolvedor com experiência em Python/C++ (excluem a geração dos embeddings e a validação biológica dos resultados). A ordem é deliberada: **corretude antes de desempenho** — M1–M3 produzem um experimento confiável; M4 só otimiza.

---

## 10. Riscos e mitigação

| Risco | Mitigação |
|---|---|
| Ambiguidade de D1/D2 muda o resultado | Fechar em M0; API configurável; sensibilidade documentada |
| Custo \(O(m^3)\) de candidatas no caso denso | Filtro \(\tau\), bitsets, lazy; monitorar \(K\) e o budget; aceitar que no denso o custo é o previsto |
| Heap grande demais | Top-\(K\) / melhor por par; heap nativa; limpar entradas mortas |
| Memória da matriz de pares em \(n\) grande | CSR esparsa como fallback; verificar orçamento antes de rodar |
| Deriva de esparsidade (união cresce \(s_i\)) | Política híbrida com core; monitorar \(\rho\) e \(s_i\) por rodada |
| Não determinismo com paralelismo | Ordem fixa de soma, ids estáveis, desempate explícito, reduzir resultados ordenados |
| Instabilidade numérica do volume | Cholesky com regularização, float64, `-inf` para posto deficiente, testes com quase-singular |
| Dependência de embeddings/formatos | Validar alinhamento homólogo↔espécie na carga; formato Parquet/NPZ versionado |

---

## 11. Estrutura do repositório

```
repo/
├── pyproject.toml
├── README.md
├── configs/
│   └── default.yaml
├── src/filomaid/
│   ├── config.py          representation.py   index.py
│   ├── ordinal.py         candidates.py       metrics.py
│   ├── fusion.py          search.py           backend.py
│   ├── diagnostics.py     cli.py              _core/ (C++)
├── tests/
│   ├── test_representation.py   test_candidates.py
│   ├── test_metrics.py          test_fusion.py
│   ├── test_parity.py           test_properties.py
├── benchmarks/
│   ├── gen_synthetic.py
│   └── bench_rounds.py
└── docs/
    ├── plano-implementacao.md
    └── decisoes.md (ADRs)
```

Comandos-alvo:

```bash
# preparação/validação dos dados
python -m filomaid validate --config configs/default.yaml --input data/

# execução completa
python -m filomaid run --config configs/default.yaml --out results/

# benchmark/paridade
python -m filomaid bench --config configs/default.yaml --backend numpy,numba
pytest -q
```

---

## 12. Próximos passos

1. **Confirmar premissas**: valores de \(n, H, e\), distribuição de \(s_i\)/\(\rho\), orçamento de memória e CPU/GPU disponível (D5).
2. **Fechar D1–D4** em uma reunião curta de modelagem: variante de \(D_{\text{geo}}\), escore ordinal, política de máscara e escalarização.
3. **Congelar o contrato de dados** (colunas e formatos de entrada e saída).
4. **Implementar M1**: CSR + índice + oráculo + primeiro dataset sintético; essa é a base para todo o resto.
5. Só então iniciar M2 (métricas/candidatas) e M3 (incremental), reservando M4 para otimização guiada por profiling.
