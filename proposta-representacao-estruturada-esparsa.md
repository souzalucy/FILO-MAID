# Proposta: Representação Estruturada e Esparsa para os Vetores de Espécies

**Documento técnico — fusão aglomerativa de triplas com homólogos e embeddings**

| | |
|---|---|
| Versão | 1.1 |
| Data | 14/12/2026 |
| Escopo | Vetores de espécies em representação estruturada e esparsa por homólogos, com \(D=H\cdot e\), e análise de custo e complexidade |
| Status | Proposta para validação |

---

## Sumário

1. [Resumo executivo](#1-resumo-executivo)
2. [Motivação](#2-motivação)
3. [Representação proposta](#3-representação-proposta)
4. [Diagrama das etapas](#4-diagrama-das-etapas)
5. [Etapas em detalhe](#5-etapas-em-detalhe)
6. [Justificativa](#6-justificativa)
7. [Complexidade (Big-O)](#7-complexidade-big-o)
8. [Implicações para a pipeline](#8-implicações-para-a-pipeline)
9. [Limitações e pontos de atenção](#9-limitações-e-pontos-de-atenção)
10. [Recomendações para lidar com as limitações](#10-recomendações-para-lidar-com-as-limitações)
11. [Conclusão](#11-conclusão)

---

## 1. Resumo executivo

Cada espécie é representada por um vetor \(X_i\) no espaço estruturado de dimensão \(D=H\cdot e\), organizado como uma **lista estruturada e esparsa de componentes por homólogo**:

\[
X_i=(x_{i,1},x_{i,2},\dots,x_{i,H}),\qquad x_{i,h}\in\mathbb{R}^{e}\ \text{ou ausente},
\]

em que cada componente é o embedding da frase sujeito/predicado daquele homólogo naquela espécie.

Três consequências centrais:

1. **A dimensão é \(D=H\cdot e\)** (\(H\) homólogos, \(e\) dimensões por componente) e pode ser grande. A esparsidade \((s_i \ll H)\) é o que mantém o custo praticável.
2. **O Big-O em \(n\) não muda**: a estrutura altera a constante e os fatores de esparsidade, não a ordem assintótica. Continua \(O(n^4 D)\) na versão ingênua e \(O(n^3(D+\log n))\) na incremental.
3. **A métrica ordinal só é definida após uma redução explícita** de cada \(x_{i,h}\in\mathbb{R}^{e}\) a um escalar ou estado ordinal por homólogo; "maior/menor" entre embeddings não tem significado.

O ganho real é de **constante e de viabilidade prática**: no pior caso denso o custo por comparação é \(O(D)\), mas na forma esparsa cai para \(O(e\cdot|O_i\cap O_j|)\); e a atualização incremental evita recomputar \(O(n^3)\) triplas por rodada.

---

## 2. Motivação

### 2.1 Problema

- \(n\) espécies representadas por vetores de dimensão \(D=H\cdot e\).
- A cada rodada, avaliam-se triplas \((a,b,c)\) por duas famílias de métricas: geométrica (volume de Gram generalizado) e ordinal (comparações maior/menor/igual componente a componente).
- A melhor tripla é fundida, reduzindo o número de espécies; o processo se repete até restar um representante.

### 2.2 Por que não basta um vetor denso de dimensão \(D\)

- **Perda de estrutura biológica.** Um vetor denso de comprimento \(D\) alinha posições sem dizer a qual homólogo cada bloco de \(e\) coordenadas pertence; a correspondência entre homólogos das diferentes espécies se perde.
- **Perda de granularidade semântica.** Cada frase sujeito/predicado tem embedding próprio; concatenar todos os embeddings em um único bloco denso mistura sinais de homólogos distintos.
- **Dados ausentes não naturais.** Espécies sem certo homólogo precisam de imputação artificial para preencher a coordenada fixa.

### 2.3 O que a representação preserva

- A **identidade do homólogo** como eixo explícito.
- O **embedding completo** da frase em cada componente (\(e\) dimensões), sem compressão a uma dimensão menor.
- A **ausência** como estado de primeira classe, sem imputação obrigatória.

A dimensão \(D=H\cdot e\) é o preço da fidelidade: exige tratamento esparso e incremental para ser viável.

---

## 3. Representação proposta

### 3.1 Definição

\[
X_i=(x_{i,1},x_{i,2},\dots,x_{i,H}),\qquad
x_{i,h}\in\mathbb{R}^{e}\ \text{ou ausente }(\bot).
\]

Na prática, cada espécie é armazenada como um **mapa esparso** \(h \mapsto x_{i,h}\), acompanhado da máscara

\[
O_i=\{h : x_{i,h}\neq\bot\},\qquad s_i=|O_i|.
\]

### 3.2 Notação

| Símbolo | Significado |
|---|---|
| \(n\) | número de espécies/vetores |
| \(H\) | número de caracteres/homólogos (comprimento lógico do vetor) |
| \(e\) | dimensão do embedding por componente |
| \(D=H\cdot e\) | dimensão do espaço estruturado (equivalente denso) |
| \(s_i\) | número de homólogos observados na espécie \(i\) |
| \(S=\sum_i s_i\) | total de componentes observados |
| \(m_h\) | número de espécies com o homólogo \(h\) observado |
| \(O_i\cap O_j\) | homólogos compartilhados entre \(i\) e \(j\) |
| \(G^{(h)}_{ij}\) | produto interno do homólogo \(h\) entre \(i\) e \(j\) |

### 3.3 Primeira consequência estrutural

O produto interno é a soma **restrita aos homólogos compartilhados**:

\[
\langle X_i,X_j\rangle
=
\sum_{h\in O_i\cap O_j}\langle x_{i,h},x_{j,h}\rangle
=
\sum_{h\in O_i\cap O_j} G^{(h)}_{ij}.
\]

- Custo: \(O\!\left(e\,|O_i\cap O_j|\right)\).
- No pior caso denso (\(|O_i\cap O_j|=H\)): \(O(H e)=O(D)\).
- Na prática, \(|O_i\cap O_j|\ll H\), o que é a fonte real de economia.

---

## 4. Diagrama das etapas

### 4.1 Fluxo completo

```mermaid
flowchart TD
    IN(["Entrada<br/>n espécies · H homólogos · embedding e"]) --> E0

    E0["E0 · Estruturar<br/>X_i = mapa h → x_i,h + máscara O_i"] --> E1

    E1["E1 · Pré-computar produtos internos<br/>G por homólogo, apenas pares com h em comum"] --> E2

    E2["E2 · Reduzir componente a ordinal<br/>r_i,h = φ(x_i,h) em R (ou classe)"] --> E3

    E3["E3 · Avaliar triplas<br/>D_geo = volume de Gram<br/>D_ord = perfil ordinal"] --> E4

    E4{"Tripla válida?<br/>interseção suficiente"} -- não --> E4b["Descartar / penalizar"]
    E4 -- sim --> E5

    E5["E5 · Selecionar a melhor tripla"] --> E6

    E6["E6 · Fundir preservando H × e<br/>medoide ou centroide + máscara"] --> E7

    E7["E7 · Atualizar heap<br/>somente O(m²) triplas afetadas"] --> LOOP{"Restam triplas?"}

    LOOP -- sim --> E3
    LOOP -- não --> OUT(["Saída<br/>árvore/dendrograma de fusões"])

    E4b --> E5
```

### 4.2 Ciclo de uma rodada

```mermaid
flowchart LR
    A["Heap de triplas"] --> B["Extrair melhor"]
    B --> C["Avaliar D_geo + D_ord"]
    C --> D["Fundir a, b, c → r"]
    D --> E["Remover 3 · inserir 1"]
    E --> F["Reavaliar triplas<br/>que tocam a, b, c, r"]
    F --> A
```

### 4.3 Etapas em uma linha cada

| Etapa | O que faz | Custo dominante |
|---|---|---|
| E0 | Estrutura \(X_i\) como mapa homólogo → embedding, com máscara \(O_i\) | \(O(eS)\) |
| E1 | Pré-computa \(G^{(h)}_{ij}\) para pares que compartilham \(h\) | \(O\!\left(e\sum_h m_h^2\right)\) |
| E2 | Reduz \(x_{i,h}\in\mathbb{R}^e\) a escalar/estado ordinal \(r_{i,h}\) | \(O(e)\) por componente |
| E3 | Avalia triplas com as duas métricas | \(O\!\left(m^3 + e\sum_h \binom{m_h}{3}\right)\) |
| E4 | Aplica a política de validade da tripla | \(O(1)\) |
| E5 | Seleciona a melhor tripla da heap | \(O(\log n)\) |
| E6 | Funde preservando \(H\times e\) e a máscara | \(O(D)\) |
| E7 | Reavalia apenas as triplas afetadas | \(O\!\left(m^2(D+\log n)\right)\) |

---

## 5. Etapas em detalhe

### 5.1 E0 — Estruturação e máscara

Armazenamento:

- Vetores: \(S\) componentes de \(e\) dimensões → \(O(eS)\) floats.
- Máscaras: \(O(S)\) bits (ou um bitset de \(H\) por espécie).

Invariante mantida até o fim: **toda componente é identificada pelo homólogo \(h\)**, e a ausência é explícita. Nenhuma etapa imputa valores sem decisão consciente.

### 5.2 E1 — Produtos internos por homólogo

Para cada homólogo \(h\) e cada par \((i,j)\) com \(h\in O_i\cap O_j\), calcula-se

\[
G^{(h)}_{ij}=\langle x_{i,h},x_{j,h}\rangle .
\]

Custo total **uma vez por rodada**:

\[
O\!\left(e\sum_h m_h^2\right)
\;\le\; O(eSm)\;\le\; O(eHm^2).
\]

Justificativa da cota: há \(m_h\) espécies com o homólogo \(h\), logo \(m_h^2\) pares; e \(\sum_h m_h = S\), \(\sum_h m_h^2 \le m\sum_h m_h = mS \le Hm^2\) (pois \(S\le Hm\)).

**Vantagem decisiva:** memoizados os pares, o produto interno estruturado de uma tripla passa a ser uma soma de leituras, e não \(e\cdot H\) operações de ponto flutuante.

### 5.3 E2 — Redução ordinal

Cada componente é um vetor \(x_{i,h}\in\mathbb{R}^{e}\). **Não existe ordem canônica em \(\mathbb{R}^{e}\)**, então a parte ordinal exige uma redução explícita:

\[
r_{i,h}=\varphi_h(x_{i,h})\in\mathbb{R}\quad\text{(ou um estado discreto } c_{i,h}\text{).}
\]

Opções de \(\varphi_h\):

| Redução | Fórmula / ideia | Comentário |
|---|---|---|
| Projeção em eixo de referência | \(r=\langle x, u_h\rangle\) | simples; sensível à escolha de \(u_h\) |
| Cosseno com arquétipo | \(r=\cos(x,a_h)\) | limitado a \([-1,1]\); robusto a norma |
| Distância a centroide | \(r=-\lVert x-\mu_h\rVert\) | interpretável como "tipicidade" |
| Clusterização em estados | \(c=\arg\min_k \lVert x-\mu^{(k)}_h\rVert\) | ordinal discreto; requer \(K\) calibrado |

Custo de geração: \(O(e)\) por componente, \(O(eS)\) no total por rodada.

Depois da redução, a comparação ordinal por homólogo é \(O(1)\).

### 5.4 E3 — As duas métricas

**D_geo — volume de Gram generalizado.** Para a tripla \((a,b,c)\), monta-se

\[
M=\begin{pmatrix}
\langle a,a\rangle & \langle a,b\rangle & \langle a,c\rangle\\
\langle b,a\rangle & \langle b,b\rangle & \langle b,c\rangle\\
\langle c,a\rangle & \langle c,b\rangle & \langle c,c\rangle
\end{pmatrix},
\qquad
D_{\text{geo}}=\sqrt{\det M}.
\]

- Com os produtos internos já memoizados, o determinante é \(O(1)\).
- Sem memoização, cada produto custa \(O\!\left(e\,|O_i\cap O_j|\right)\), e são 6 produtos.
- Interpretação: volume do paralelepípedo gerado pelas três espécies no espaço estruturado.

**D_ord — perfil ordinal.** Restrito à interseção comum \(O_a\cap O_b\cap O_c\), compara-se \(r_{a,h},r_{b,h},r_{c,h}\):

\[
D_{\text{ord}}(a,b,c)=\#\{h\in O_a\cap O_b\cap O_c : \text{padrão ordinal de }(r_{a,h},r_{b,h},r_{c,h})\}.
\]

- Custo: \(O(1)\) por homólogo após a redução.
- Custo por tripla: \(O\!\left(e\cdot|O_a\cap O_b\cap O_c|\right)\) já contando a geração dos escalares; no pior caso denso, \(O(He)=O(D)\).

### 5.5 E4 — Validade da tripla

Com dados esparsos surgem casos que o vetor denso não tinha:

- \(|O_a\cap O_b\cap O_c|\) pequeno ou vazio → Gram degenerado (posto \(<3\)) e perfil ordinal vazio.
- Homólogos presentes em uns e ausentes em outros.

Política recomendada (configurável, decidida **antes** da rodada):

1. Exigir \(|O_a\cap O_b\cap O_c|\ge \tau\) (ex.: \(\tau=3\)).
2. Abaixo de \(\tau\), penalizar \(D_{\text{geo}}\) por um fator \(\gamma^{| \cdot |}\) em vez de descartar.
3. Registrar a fração de homólogos compartilhados como diagnóstico.

### 5.6 E5 — Seleção da melhor tripla

Heap por chave de prioridade combinando \(D_{\text{geo}}\) e \(D_{\text{ord}}\). Extração em \(O(\log n)\).

### 5.7 E6 — Fusão preservando a estrutura

**Regra de ouro: a fusão não pode aumentar \(D\).** O representante \(r\) continua com formato \(H\times e\) e máscara:

\[
O_r = O_a\cup O_b\cup O_c \quad(\text{ou } \cap,\ \text{configurável}),
\]

e, para cada \(h\in O_r\), escolhe-se o representante do homólogo:

- **Medoide:** manter o \(x_{i,h}\) mais "central" entre os observados — custo \(O(e)\) por homólogo (no máximo 3 candidatos).
- **Centroide:** média dos observados presentes — custo \(O(e)\) por homólogo.

Custo da fusão: \(O(e\,|O_r|)\le O(D)\).

> **Alerta:** concatenar ou empilhar vetores para "aumentar a dimensão" faz \(D\) crescer a cada fusão e degrada a complexidade (potencialmente para \(O(n^5 H e)\) ou pior, dependendo do alinhamento). A fusão deve ser **conservadora na dimensão**.

### 5.8 E7 — Atualização incremental

A fusão remove 3 espécies e insere 1, com \(m\) passando a \(m-2\). Apenas as triplas que envolvem os vetores removidos ou o novo representante mudam:

\[
\#\text{triplas afetadas}=O(m^2).
\]

Cada uma custa \(O(D)\) para reavaliar e \(O(\log n)\) para atualizar na heap. Logo, por rodada:

\[
O\!\left(m^2(D+\log n)\right).
\]

---

## 6. Justificativa

### 6.1 Por que a representação estruturada é fiel ao domínio

- Homólogos são **posições alinhadas** entre espécies; tratá-los como eixos explícitos é a única forma de comparar "o mesmo caractere" entre espécies.
- O embedding da frase é preservado integralmente (\(e\) dimensões por componente), em vez de ser comprimido a uma dimensão menor.
- Dados ausentes deixam de exigir imputação e passam a ser **ausência estrutural**.

### 6.2 Por que a esparsidade é indispensável na prática

\[
D=H\cdot e.
\]

Com \(H=10^4\) e \(e=128\), \(D=1{,}28\times 10^6\). Usar \(D\) como custo em todas as comparações é proibitivo; é a interseção de homólogos observados que torna o custo praticável na prática.

O que salva o custo é a **interseção de homólogos observados**:

- Custo por par: \(O(e\,|O_i\cap O_j|)\), não \(O(D)\).
- Se a fração média compartilhada é \(\rho=|O_i\cap O_j|/H\), o custo prático é \(\rho D\), que pode ser ordens de grandeza menor que \(D\).

Além disso, os produtos internos memoizados por homólogo eliminam recomputação: a tripla vira soma de leituras.

### 6.3 Por que o Big-O em \(n\) não muda

A estrutura muda **o custo de cada operação**, não **quantas operações existem**:

- O número de triplas segue cúbico: \(\binom{m}{3}=O(m^3)\).
- O número de rodadas segue linear: \(\sim n/2\).
- A fusão continua removendo 3 e inserindo 1.

Portanto \(\sum_m m^3 = O(n^4)\) na versão ingênua, e \(O(n^3)\) na incremental — multiplicados pelo custo por operação \(D\) (ou \(\rho D\), na forma esparsa).

### 6.4 Por que a versão incremental é obrigatória

- A versão ingênua recalcula todas as triplas a cada rodada: \(O(n^4 D)\).
- A incremental recalcula apenas \(O(m^2)\) por rodada: \(O(n^3(D+\log n))\).
- Para \(n\) grande, a diferença é de um fator \(n\), que é decisivo na prática.

### 6.5 Por que a redução ordinal é um pré-requisito lógico

Sem \(\varphi_h\), o predicado "maior/menor/igual" entre \(x_{i,h}\in\mathbb{R}^{e}\) **não está definido** — qualquer comparação componente a componente seria arbitrária e dependente da base escolhida. A redução:

- torna a métrica ordinal bem definida;
- é barata (\(O(e)\) por componente, uma vez);
- permite calibrar o significado de "maior" com arquétipos/centroides por homólogo.

---

## 7. Complexidade (Big-O)

### 7.1 Comparação de duas espécies

\[
O\!\left(e\,|O_i\cap O_j|\right)\ \le\ O(He)=O(D).
\]

### 7.2 Avaliação de uma tripla

| Componente | Custo |
|---|---|
| Produtos internos (se memoizados) | \(O(1)\) por leitura |
| Produtos internos (se não memoizados) | \(O(e\,|O_i\cap O_j|)\), 6 produtos |
| Determinante \(3\times 3\) | \(O(1)\) |
| Redução ordinal | \(O(e)\) por componente |
| Comparação ordinal | \(O(1)\) por homólogo |
| **Total (pior caso denso)** | \(O(D)\) |

### 7.3 Versão ingênua — por rodada

\[
\binom{m}{3}\cdot O(D)=O(m^3D).
\]

### 7.4 Versão ingênua — acumulada

\[
\sum_{m=n,\,n-2,\,\dots} O(m^3D)
=O\!\left(D\sum_{k=0}^{n/2}(n-2k)^3\right)
=O(n^4D)
=\boxed{O(n^4He)}.
\]

### 7.5 Versão incremental — acumulada

Por rodada: \(O\!\left(m^2(D+\log n)\right)\).

\[
\sum_{m=n,\,n-2,\,\dots} O\!\left(m^2(D+\log n)\right)
=O\!\left((D+\log n)\sum_{k=0}^{n/2}(n-2k)^2\right)
=O\!\left(n^3(D+\log n)\right)
\]

\[
\boxed{O\!\left(n^3(He+\log n)\right)}
\]

Com \(D=He\):

\[
\boxed{O\!\left(n^3(D+\log n)\right)}
\]

### 7.6 Versão esparsa com \(m_h\)

Numa rodada com \(m\) espécies:

**Pré-computação dos produtos internos por homólogo:**

\[
O\!\left(e\sum_h m_h^2\right)\le O(eSm)\le O(eHm^2).
\]

**Avaliação das triplas:**

- Enumeração: \(O(m^3)\).
- Trabalho por homólogo apenas nas triplas com \(h\) compartilhado: \(e\sum_h\binom{m_h}{3}\).

\[
O\!\left(m^3+e\sum_h\binom{m_h}{3}\right)
\le O\!\left(m^3+eH\binom{m}{3}\right)
=O(m^3He).
\]

Somando as rodadas, o pior caso continua \(O(n^4He)\).

**Leitura prática:** se \(m_h\ll m\), o termo \(\sum_h\binom{m_h}{3}\) domina e o custo cai muito — mas o Big-O em \(n\) no pior caso é o mesmo.

### 7.7 Memória

| Item | Espaço |
|---|---|
| Dados (\(S\) componentes de \(e\) dims) | \(O(eS)\) |
| Máscaras | \(O(S)\) |
| Produtos internos por homólogo (por rodada) | \(\sum_h m_h^2 \le mS\) |
| Heap com todas as triplas | \(\binom{n}{3}=O(n^3)\) |
| Heap com melhor tripla por par | \(O(n^2)\) |

### 7.8 Tabela-resumo

| Estratégia | Tempo no pior caso | Memória |
|---|---:|---:|
| Recalcular todas as triplas a cada rodada, armazenando-as | \(O(n^4He)\) | \(O(n^3)\) |
| Recalcular todas as triplas, sem armazenar | \(O(n^4He)\) | \(O(n^2+eS+\sum_h m_h^2)\) |
| **Atualização incremental + heap** | \(\mathbf{O(n^3(He+\log n))}\) | \(O(n^3)\) pior caso |
| Com \(D=He\) fixo — ingênuo | \(O(n^4)\) | \(O(n^3)\) |
| Com \(D=He\) fixo — incremental | \(O(n^3\log n)\) | \(O(n^3)\) |
| Versão esparsa (por rodada) | \(O\!\left(m^3+e\sum_h \binom{m_h}{3}\right)\) | \(O(eS)\) para dados |

### 7.9 Leitura das cotas

- O termo dominante no incremental é \(n^3D\); o \(\log n\) é subdominante para \(D\) moderado.
- A esparsidade troca \(D\) por um fator efetivo \(\rho D\); é a única alavanca real de escala.
- A memoização dos produtos internos transforma o custo por tripla de \(O(eH)\) em \(O(\text{compartilhados})\), pré-computado uma vez por rodada.

---

## 8. Implicações para a pipeline

| Componente | Ajuste necessário |
|---|---|
| \(D_{\text{geo}}\) | Usar o produto interno estruturado \(\sum_{h}\langle x_{i,h},x_{j,h}\rangle\) restrito a \(O_i\cap O_j\). Com memoização, o volume de Gram custa \(O(1)\) por tripla; sem memoização, \(O(He)\). |
| \(D_{\text{ord}}\) | **Só é válida após a redução** \(x_{i,h}\mapsto r_{i,h}\). Sem ela, comparações entre embeddings não têm significado. Custo após a redução: \(O(1)\) por homólogo; geração: \(O(e)\) por componente. |
| Fusão | Medoide ou centroide, **preservando** o formato \(H\times e\) e a máscara \(O_i\). Concatenar vetores aumenta \(D\) e piora o Big-O. |
| Seleção de triplas | Heap com atualização incremental; reavaliar apenas \(O(m^2)\) triplas por rodada. |
| Validade | Política explícita para triplas com interseção insuficiente (descartar ou penalizar). |
| Monitoramento | Registrar \(|O_i\cap O_j|\), \(\rho\), \(m_h\) e o custo efetivo por rodada para validar as cotas na prática. |

---

## 9. Limitações e pontos de atenção

1. **\(D=He\) pode ser proibitivo.** Se \(H\) e \(e\) forem grandes, o pior caso denso é inviável; a viabilidade depende de \(\rho\ll 1\). O documento não afirma ganho assintótico, apenas ganho de constante/fator de esparsidade.
2. **O produto interno restrito não é um produto interno.** A forma \(\sum_{h\in O_i\cap O_j}\) não é definida positiva sobre suportes diferentes; é uma **similaridade** que depende do suporte. Recomenda-se normalizar (cosseno por interseção) ou registrar \(|O_i\cap O_j|\), para não premiar pares com pouca sobreposição.
3. **Critério de seleção combinado.** O peso relativo entre \(D_{\text{geo}}\) e \(D_{\text{ord}}\) afeta o resultado; deve ser explicitado e testado por sensibilidade.
4. **Escolha de \(\varphi_h\).** A redução ordinal define o que é "maior"; arquétipos, centroides e estados discretos produzem resultados diferentes e precisam de validação.
5. **Fusão com união de máscaras** faz \(s_i\) crescer ao longo das rodadas; com interseção, pode esvaziar. Ambas as políticas têm efeitos a longo prazo e devem ser medidas.
6. **A nota \(\sum_h m_h^2\le mS\)** vale por rodada; a memória efetiva é a do maior estágio, não do pior caso global.

---

## 10. Recomendações para lidar com as limitações

Esta seção responde, uma a uma, às limitações da §9. O princípio transversal: cada limitação deve ser tratada no nível em que surge (representação, métrica, busca, validação), e nenhuma decisão pode depender de materializar o vetor denso de dimensão \(D\).

### 10.1 Dimensão grande e viabilidade (limitação 1)

**Nunca materializar \(D\).** O armazenamento é sempre esparso por homólogo — por espécie, uma lista de pares \((h, x_{i,h})\). Toda operação percorre apenas \(O_i\) ou \(O_i\cap O_j\).

**Medir antes de decidir.** Antes de cada rodada, calcular a taxa de sobreposição

\[
\rho=\frac{\text{média de }|O_i\cap O_j|}{H}
\]

e o custo previsto

\[
\hat C_{\text{rodada}}\approx m^3+e\sum_h\binom{m_h}{3},
\]

comparando com o custo medido e com um orçamento fixado. Se \(\hat C\) estourar, acionar as alavancas abaixo.

**Alavancas, em ordem de custo/benefício:**

1. **Filtro por suporte (mais barato e mais eficaz).** Manter um índice invertido \(h\mapsto\{i:h\in O_i\}\). Só considerar triplas com pelo menos \(\tau\) homólogos em comum, enumerando-as por contagem de coocorrência em vez de percorrer todas as \(\binom{m}{3}\). Para \(\tau\ge 2\), o universo de candidatas já cai drasticamente.
2. **Avaliação lazy na heap.** Priorizar com um proxy barato (Jaccard do suporte ou distância dos perfis ordinais) e calcular o \(D_{\text{geo}}\) exato apenas para a tripla prestes a ser extraída. Limitantes superiores por prefixo permitem descartar sem avaliar.
3. **Poda de homólogos.** Manter na máscara de comparação apenas os \(K\) homólogos mais informativos (maior variância entre espécies ou maior \(m_h\)); os demais continuam armazenados, mas saem do custo de comparação.
4. **Aproximação controlada.** Se \(e\) for grande, reduzir \(x_{i,h}\) por PCA ou quantização por homólogo antes do produto interno. A aproximação fica restrita a \(G^{(h)}_{ij}\); registrar o erro.

**Paralelismo.** A soma \(\sum_h\) é aditiva: calcular \(G^{(h)}\) em blocos (multiplicação \(m_h\times e\) por \(e\times m_h\)) e acumular. É o ponto natural para GPU.

**Parada.** Interromper quando o ganho da melhor tripla ficar abaixo de \(\varepsilon\) ou quando o orçamento de tempo for atingido.

### 10.2 Produto interno restrito e comparabilidade (limitação 2)

**Definir \(D_{\text{geo}}\) sobre a interseção comum da tripla.** Em vez de somar contribuições de suportes diferentes, projetar as três espécies no suporte comum \(R=O_a\cap O_b\cap O_c\) e calcular o volume em \(\mathbb{R}^{e|R|}\). Dentro de \(R\), a matriz de Gram é genuinamente semidefinida positiva e o volume é um objeto geométrico legítimo. É a mesma decisão já assumida para \(D_{\text{ord}}\).

**Normalizar para comparar triplas de suportes diferentes.** Duas opções:

- volume por dimensão: \(\widetilde D_{\text{geo}}=\frac{1}{e|R|}\log\det M\); ou
- média de cossenos por homólogo: \(\frac{1}{|R|}\sum_{h\in R}\cos(x_{a,h},x_{b,h})\).

Ambas reduzem o viés a favor de triplas com suporte grande. Registrar \(|R|\) junto à chave de ordenação.

**Política de suporte mínimo.** Exigir \(|R|\ge\tau\) (sugestão: \(\tau=3\), mínimo para um volume 3-D não degenerado) e penalizar \(D_{\text{geo}}\) por \(\gamma^{|R|}\), ou descartar. Nunca comparar volumes não normalizados de triplas com \(|R|\) distintos.

**Não premiar sobreposição pequena.** Incluir a similaridade de suporte (Jaccard de \(O_a,O_b,O_c\)) como critério de desempate.

**Sanidade numérica.** Acumular \(G_{ij}\) em float64; calcular o volume por Cholesky \(3\times3\) com regularização \(\lambda I\) em vez de \(\det\) direto (evita cancelamento); tratar \(\det\approx 0\) como posto deficiente.

### 10.3 Critério combinado (limitação 3)

- **Escalarização explícita e registrada.** \(S=z(D_{\text{geo}})+\lambda\,z(D_{\text{ord}})\), com as duas métricas normalizadas por rodada (min–max ou rank) e \(\lambda\) em arquivo de configuração.
- **Alternativas robustas:** lexicográfico (\(D_{\text{geo}}\) primário, \(D_{\text{ord}}\) desempate) ou agregação por ranks (Borda) — imunes a incompatibilidade de escala.
- **Sensibilidade.** Rodar \(\lambda\in\{0,0.25,0.5,0.75,1\}\) em subconjunto e medir: taxa de concordância das triplas vencedoras, estabilidade do dendrograma (correlação cofenética) e resultado final.
- **Congelar antes da execução final**, escolhendo por validação externa (rótulos, holdout) ou por robustez.

### 10.4 Escolha de \(\varphi_h\) (limitação 4)

- **Hiperparâmetro por homólogo, ajustado uma vez e congelado.** Registrar a versão usada.
- **Preferir reduções lineares/afins** (projeção em eixo ou distância a centroide): assim \(r\) do representante fundido por centroide é a média dos \(r\) dos observados — consistência entre fusão e ordinal. Reduções não lineares (cosseno, cluster) podem quebrar isso; se usadas, reatribuir o perfil ordinal do medoide.
- **Calibração:** eixo = 1º componente principal dos embeddings do homólogo; arquétipos = centroides de \(k=2/3\) clusters ou protótipos textuais; estados discretos ordinais por distância.
- **Validação:** concordância entre \(\varphi\) alternativos (Kendall tau nas ordens) e estabilidade das fusões; homólogos instáveis recebem peso menor ou ficam fora de \(D_{\text{ord}}\).

### 10.5 Máscara na fusão (limitação 5)

- **Arquitetura de duas máscaras.** A **máscara de cobertura** (união) preserva o que foi observado; a **máscara de comparação** (core) é a usada em \(D_{\text{geo}}\)/\(D_{\text{ord}}\). A união evita perda de dados; a interseção evita comparar suportes inflados por fusões.
- **Regra prática:** armazenar com união; comparar pela interseção dos três; se \(|R|<\tau\), cair para a política alternativa (manter união e penalizar \(\gamma^{|R|}\)) em vez de esvaziar.
- **Controlar o crescimento de \(s_i\):** teto por espécie; remover da máscara de comparação homólogos raros globalmente (\(m_h<k\)) ou de baixa variância; nunca remover dados da cobertura.
- **Diagnóstico por rodada:** média/p95 de \(s_i\), \(\rho\), histograma de \(|R|\); alarme se \(\rho\) crescer monotonicamente (sinal de que a esparsidade está se perdendo).

### 10.6 Memória (limitação 6)

- **Não armazenar \(G^{(h)}\) por rodada.** Iterar homólogo a homólogo, calcular o bloco \(G^{(h)}\) (\(m_h\times m_h\)), acumular na matriz agregada

  \[
  S_{ij}=\sum_{h\in O_i\cap O_j}G^{(h)}_{ij}
  \]

  e descartar o bloco. O tempo mantém \(O\!\left(e\sum_h m_h^2\right)\); a memória cai para \(O(m^2+eS)\).
- **Ordinal sob demanda:** manter apenas \(r_{i,h}\) (já é \(O(S)\)) e contar as comparações por tripla no momento da avaliação; não pré-materializar perfis.
- **Heap limitada:** guardar apenas a melhor tripla por par/espécie ou o top-\(K\); as triplas são da rodada corrente e são liberadas após a fusão. Pico de memória = rodada atual, não histórico.
- **Se \(m^3\) ainda for grande:** lazy evaluation com limitante superior por bloco de homólogos; recomputar sob demanda em vez de enumerar.
- **Guardas:** monitor de pico de memória, aborto controlado, compressão float32/16 quando a precisão permitir.

### 10.7 Validação transversal (recomendada para todas as limitações)

- **Paridade incremental \(\times\) recálculo integral** em dados sintéticos aleatórios, para cada combinação de política de máscara e \(\tau\); repetir após cada fusão.
- **Invariantes:** volume \(\ge 0\); \(\det\approx 0\) quando o posto é \(<3\); simetria; a fusão preserva \(D\); \(S_{ij}=S_{ji}\); \(O_r\) e \(r\) coerentes.
- **Baseline:** rodar a versão ingênua em \(n\) pequeno e comparar saídas e custos medidos com as cotas previstas.
- **Log de decisões:** \(\lambda\), \(\tau\), \(\gamma\), política de máscara, versão de \(\varphi\), \(\varepsilon\) de parada, semente.

### 10.8 Priorização

| Prioridade | Ação | Limitações atendidas |
|---|---|---|
| 1 | Filtro \(\tau\) + interseção comum + normalização do volume | 1, 2 |
| 2 | Duas máscaras + métricas de suporte | 1, 5 |
| 3 | Streaming de \(G^{(h)}\to S\) + heap limitada | 6 |
| 4 | Escalarização e sensibilidade de \(\lambda\), \(\varphi\) | 3, 4 |
| 5 | Lazy evaluation e poda de homólogos (se necessário) | 1, 6 |
| 6 | Paridade e invariantes como suíte de testes | todas |

---

## 11. Conclusão

A representação por homólogos **não melhora o Big-O em \(n\)**: permanece \(O(n^4He)\) na versão ingênua e \(O(n^3(He+\log n))\) na incremental. O que ela muda é:

- a **fidelidade estrutural** do modelo biológico;
- a **constante efetiva** do custo, via esparsidade por homólogo;
- a possibilidade de **atualização incremental** barata, que torna o problema tratável na prática.

As três decisões críticas são: (i) memoizar os produtos internos por homólogo, (ii) definir explicitamente a redução ordinal antes de usar \(D_{\text{ord}}\), e (iii) manter a fusão conservadora na dimensão. Sem (ii), a métrica ordinal perde significado; sem (iii), o custo piora de ordem; sem (i), a esparsidade não se converte em economia.

---

*Documento gerado a partir da especificação da representação estruturada e esparsa (seções 1–7 do texto-base), com análise de complexidade consolidada.*
