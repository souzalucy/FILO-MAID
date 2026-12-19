# FILO MAID — implementação híbrida Python/NumPy/Numba (alpha 1.1)

**Filogenia Integrada por Linguagem e Ontologia — Modelagem Assistida por
Inferência de Descrições**

Implementação da proposta [proposta-representacao-estruturada-esparsa.md](./proposta-representacao-estruturada-esparsa.md)
e do [plano de implementação](./plano-implementacao-representacao-estruturada-esparsa.md):
vetores estruturados e esparsos por homólogo, fusão aglomerativa de triplas,
`D_geo` por **soma por pares** e `D_ord` por perfil ordinal.

## Status

- Backend NumPy funcional (blocos densos executam em C via BLAS).
- **Numba instalado e integrado** (`backend="auto"` usa Numba quando disponível):
  avaliação ordinal em lote e enumeração de triângulos/incrementais em kernels
  `n_jit`. Existe fallback NumPy (`backend="numpy"`).
- `pair_storage = "auto"` escolhe entre tabela densa e esparsa conforme o
  orçamento de memória; `n`, `H`, `e` e a densidade são livres.
- **Interface de embeddings plugável**: `HashingEmbeddingProvider` (baseline
  offline), `CallableEmbeddingProvider` e `SentenceTransformerProvider`
  opcional; carga de registros `(espécie, homólogo, frase)` e CSV.
- **Estudo de sensibilidade** via `filomaid sensitivity` (λ, τ, φ, scorer,
  máscara e fusão) com comparação ao baseline.
- **Distribuições de estados e incerteza**: polimorfismo representado como
  distribuição discreta (vetores + pesos), com escore esperado, propagação na
  fusão e `coding-sensitivity` comparando `mean`, `missing` e `distribution`
  por correlação cofenética e ARI.
- **Modelos filogenéticos A/B**: CTMC com taxas derivadas dos embeddings
  (modelo A) e movimento browniano/OU sobre os embeddings (modelo B), com
  verossimilhança por poda de Felsenstein e perfil gaussiano.
- **Encoder geométrico próprio**: features textuais hashed + IDF + SVD,
  subespaços compartilhados por sujeito anatômico e restrições de
  ortogonalidade (exclusivo) ou simplex de distância máxima (contínuo).
- **Busca no espaço de árvores**: MCMC com NNI/SPR e parallel tempering
  (consenso/suporte) e máxima verossimilhança com multi-start, annealing,
  otimização de ramos e bootstrap opcional.
- **Frontend web** com upload de matriz/CSV de frases e visualização SVG da
  árvore (`python -m filomaid serve`), com seleção de modelo e configurações.
- 76 testes (paridade incremental × recálculo integral, backends NumPy/Numba,
  métricas, fusão, armazenamento denso/esparso, embeddings, sensibilidade,
  dados ausentes, polimorfismo, distribuições/incerteza, modelos A/B, encoder
  geométrico, busca filogenética, frontend/HTTP, CLI, NPZ).

## Versionamento

Versão atual: **1.1.0-alpha.1** (rótulo **alpha 1.1**). A fonte única é
[filomaid/version.py](./filomaid/version.py); a política de incremento,
automação e tags está em [VERSIONING.md](./VERSIONING.md), e o histórico de
mudanças em [CHANGELOG.md](./CHANGELOG.md). A versão é exibida no launcher, no
cabeçalho do frontend, em `GET /api/version` e em `GET /api/health`.

## Homólogos e frases por espécie

- [homologos_frases_para_embedding.md](./homologos_frases_para_embedding.md) —
  documento por espécie (29 táxons, 78 homólogos), com lista de ausentes.
- [homologos_frases_para_embedding.csv](./homologos_frases_para_embedding.csv) —
  formato longo para o embedder (`species,homologue,state,subject,predicate,phrase,note`).
- [homologos_frases_para_embedding.json](./homologos_frases_para_embedding.json) —
  mesma informação estruturada.
- [homologos_matriz_presenca.csv](./homologos_matriz_presenca.csv) — matriz
  espécie × homólogo (célula vazia = ausente; `0|1` = conflito).
- [homologos_relacoes_estados.csv](./homologos_relacoes_estados.csv) —
  metadados revisados dos 78 homólogos (58 `exclusive`, 3 `ordered`, 17
  `continuous`) a partir das descrições do catálogo; notas de classificação em
  [homologos_relacoes_estados_NOTES.md](./homologos_relacoes_estados_NOTES.md).
- [scripts/gerar_homologos.py](./scripts/gerar_homologos.py) — gerador reproduzível.

## Frontend web

```bash
python -m filomaid serve --host 127.0.0.1 --port 8000
```

Abra `http://127.0.0.1:8000`. A página aceita:

- **matriz** CSV: primeira coluna = espécie; demais colunas = homólogos;
  células com estados (`0`, `1`, `0|1`) e vazio para ausência. Exemplo:
  `homologos_matriz_presenca.csv`; as frases dos estados vêm do dicionário
  embutido `homologos_frases_para_embedding.csv`;
- **formato longo**: `species,homologue,phrase[,weight]` (ex.:
  `homologos_frases_para_embedding.csv`).

Opções da interface:

- **método**: modelo A (CTMC), modelo B (BM ou OU) ou fusão aglomerativa
  legada; dimensão do embedding e `seed`;
- **geometria**: arquivo de relações de estados (`homologue,relation,states`),
  opção “usar metadados padrão do projeto” (marcada por padrão) quando nenhum
  arquivo é enviado, relação padrão, política de normas (`semantic`/`uniform`)
  e dimensão das features textuais;
- **modelo A**: kernel (`gaussian`/`uniform`) e `sigma`;
- **modelo B**: `ou_alpha` e limite de combinações de polimorfismo;
- **busca**: estratégia (`mcmc` ou `ml`), comprimento inicial dos ramos,
  `branch_sigma`, prior dos ramos, parâmetros do MCMC (passos, burn-in,
  temperaturas, trocas, amostragem, probabilidades de NNI/SPR) e do ML
  (reinícios, iterações, temperaturas, varreduras de ramo e bootstrap);
- **fusão legada**: polimorfismo, `min_shared`, `min_pair_shared`, máscara,
  fusão, redução/scorer ordinal, λ, `max_rounds`, backend, armazenamento de
  pares e dados ausentes.

O resultado mostra a árvore em SVG (com tooltips de comprimentos de ramo,
suporte e score ± desvio), resumo, tabela de fusões (quando aplicável),
transições por ramo, detalhes da busca/suporte e, quando houver MCMC/bootstrap,
o seletor entre “Melhor árvore” e “Consenso de maioria”. O JSON completo pode
ser baixado. Arquivos: [frontend/index.html](./frontend/index.html),
[frontend/app.js](./frontend/app.js), [frontend/styles.css](./frontend/styles.css)
e [filomaid/webapp.py](./filomaid/webapp.py).

O frontend usa identidade visual própria em tons pastéis de rosa e exibe a
ilustração do produto como logo no cabeçalho, com favicons derivados em
`frontend/assets/`.

Na área de resultado há três abas de visualização:

- **Árvore** — a visualização atual (melhor árvore/consenso, raiz visual,
  suporte, comprimentos de ramo e transições);
- **Logs da reconstrução** — histórico textual detalhado do backend: na fusão,
  início, cada rodada (tripla, novo nó, score, desvio, geo, ordinal, overlap,
  vivas) e fim; nos modelos A/B, configuração, geometria, passos/iterações,
  log-verossimilhança, suporte e consenso;
- **Time-lapse (5 s)** — reprodução quadro a quadro a cada 5 segundos, com
  “Reproduzir/Pausar” e “Reiniciar”. Na fusão, os quadros mostram os
  componentes isolados, cada rodada e o resultado final; nos modelos A/B,
  mostram a árvore inicial, os passos do MCMC ou as iterações/reinícios do ML
  e o resultado final.

### Enraizamento e transições morfológicas

- A interface tem o seletor **Enraizar no táxon (outgroup)**, preenchido após
  a primeira execução. Trocar a raiz chama `POST /api/reroot` e **não**
  reexecuta a pipeline; a árvore é reorientada pela aresta do táxon escolhido.
- Cada ramo recebe as transições inferidas por **parsimônia de Sankoff/Fitch**
  para estados não ordenados: `hN: a→b` (homólogo e mudança de estado), com
  as frases morfológicas completas no tooltip e na tabela “Transições por
  ramo”.
- Estados vazios são tratados como **dado faltante** (wildcard); `0|1` é
  tratado como polimorfismo (conjunto de estados permitidos). O número total
  de passos aparece no resumo (`parsimony_steps`).
- A pontuação de parsimônia é invariante ao enraizamento (estados não
  ordenados); o enraizamento altera a orientação exibida, não a topologia.
- **Atenção:** na fusão aglomerativa a topologia continua sendo gerada por
  embeddings e a parsimônia é usada para validação/anotação. Nos modelos A/B
  (abaixo) a topologia é inferida por verossimilhança; ambos os percursos
  ainda são buscas estocásticas (MCMC/annealing), não enumeração exata de
  todas as topologias.

## Modelos filogenéticos A e B

Os modelos A/B usam os estados discretos e os embeddings descritos por
sujeito/predicado, mas preservam os pesos de polimorfismo já implementados.
Eles aceitam a matriz (`species,1,2,...`) ou o CSV longo com coluna `state`
(`species,homologue,state,phrase[,weight]`; `subject`/`predicate` opcionais).

### Encoder geométrico

[filomaid/geometry.py](./filomaid/geometry.py) ajusta um encoder linear próprio
a partir do texto:

1. features hashed (palavras + n-gramas de caracteres) com IDF calculada no
   corpus de sujeitos/predicados;
2. SVD econômica para a dimensão `embed_dim`;
3. agrupamento por `subject`: homologos com o mesmo sujeito compartilham o
   bloco/rotação ortonormal;
4. geometria por homólogo:
   - `exclusive`: direções ortonormais (predicados ortogonais);
   - `continuous`: vértices de um simplex regular (distância máxima entre
     pares, direções de norma unitária);
   - `ordered`: posições uniformes em uma reta, com extremos opostos;
5. âncora do sujeito somada aos predicados; as magnitudes podem ser
   `uniform` ou `semantic` (derivadas das normas dos embeddings textuais).
   Em `continuous`, a escala semântica é comum ao homólogo para preservar a
   equidistância; em `exclusive`, a ortogonalidade é preservada mesmo com
   magnitudes semânticas por estado.

O arquivo de metadados tem o formato:

```csv
homologue,relation,states
1,exclusive,0|1
13,ordered,1|0|2
20,ordered,0|1|2
```

Sem arquivo, se a opção “usar metadados padrão do projeto” estiver marcada, o
backend carrega [homologos_relacoes_estados.csv](./homologos_relacoes_estados.csv);
se não houver arquivo, todos os homologos usam `default_relation` (padrão
`exclusive`). Para caracteres contínuos, a lista `states` define a ordem quando
usada com `ordered`. O arquivo de notas
[homologos_relacoes_estados_NOTES.md](./homologos_relacoes_estados_NOTES.md)
documenta a justificativa de cada classificação.

Observação importante: com ortogonalidade/simplex exatos, as **direções**
entre estados de um mesmo homólogo ficam igualmente separadas; a redação
entra na orientação do bloco, na âncora do sujeito e (na política `semantic`)
nas magnitudes. Para caracteres binários, o embedding é principalmente uma
reparametrização do estado 0/1; o ganho geométrico aparece em caracteres
multistate e na modelagem da similaridade entre descrições.
Nas verossimilhanças por homólogo, a âncora do sujeito é comum a todos os
estados daquele homólogo e cancela nas diferenças entre estados; ela organiza
o bloco vetorial, mas não funciona como um carácter filogenético adicional.

### Modelo A — CTMC

Para cada homólogo \(h\), as taxas entre estados vêm da geometria dos
embeddings:

\[
q_{st} = \exp\!\left(-\lVert x_s-x_t\rVert^2/(2\sigma^2)\right),
\qquad
q_{ss} = -\sum_{t\ne s} q_{st}
\]

(ou todas as taxas iguais no kernel `uniform`). A verossimilhança é calculada
por poda de Felsenstein; folhas polimórficas usam os pesos da distribuição de
estados, e ausências são tratadas como dado faltante. A raiz é tratada como
reversível/estacionária (uniforme), portanto a verossimilhança não depende da
posição exibida da raiz.

### Modelo B — BM ou OU

Os vetores de estado são tratados como traços contínuos:

- **BM**: para cada homólogo, escolhe-se uma espécie de referência observada e
  modela-se a diferença \(x_i-x_r\) com covariância \(V\,K_T\); a variância
  \(V\) é perfilada analiticamente;
- **OU**: usa-se \(K_{ij}=\exp(-\alpha d_{ij})\) com média estimada por GLS e
  variância perfilada; `ou_alpha` é configurável na interface.

Ausências saem da matriz de covariância do homólogo. Polimorfismo é tratado
como mistura sobre os vetores dos estados (com os pesos do Store): as
combinações são enumeradas até `max_state_combinations`; acima disso o modelo
usa o vetor médio e registra o homólogo em `approximated_characters`.
Caracteres constantes (um único estado observado) são omitidos por não
carregarem sinal de topologia.

No modelo B, cada homólogo é projetado no espaço afim efetivamente ocupado
pelos seus estados (posto ≤ número de estados − 1). Isso evita que dimensões
do embedding idênticas em todos os estados inflem artificialmente a
verossimilhança gaussiana com a variância perfilada; a projeção é uma
transformação afim, então preserva as distâncias e a geometria relativa dos
estados.

### Busca e validação

[filomaid/tree_search.py](./filomaid/tree_search.py) implementa:

- **MCMC**: árvore binária não enraizada com comprimentos de ramo, propostas
  NNI, SPR e ramo; **parallel tempering** com \(n\) temperaturas; coleta da
cadeia fria após burn-in; suporte de clados e consenso de maioria
(`run_mcmc`);
- **ML**: múltiplos reinícios, *simulated annealing*, otimização coordenada de
  comprimentos de ramo e **bootstrap opcional** por reamostragem de homólogos
(`run_ml`).

O JSON retorna `result.stats` com log-verossimilhança, caracteres usados,
estatísticas da busca, resumo da geometria, `support` (lista de clados) e,
quando disponível, `consensus`. O frontend exibe a melhor árvore e pode trocar
para o consenso; o seletor de raiz continua sendo apenas visual, pois os
modelos A/B são reversíveis/estacionários.

**Limites práticos:** MCMC/annealing são buscas estocásticas globais, não
garantem o ótimo exato (o espaço de topologias é enorme); o bootstrap do ML
reamostra caracteres e é opcional (padrão 0); o encoder é leve (não é um
transformer) e pode ser trocado por um provider semântico se desejado.

## Executável Windows

O aplicativo empacotado para testers está em:

- `dist\filomaid-windows.zip` — pacote portátil contendo `filomaid.exe`, o
  `LEIA-ME.txt`, `VERSION.txt` e a pasta `dados\`;
- `dist\filomaid-windows-1.1.0-alpha.1.zip` — cópia versionada do pacote;
- `dist\filomaid-windows\filomaid.exe` — executável avulso;
- `dist\filomaid.exe` — cópia do executável onefile;
- `dist\filomaid-1.1.0-alpha.1.exe` — cópia versionada do executável.

Esta distribuição corresponde à versão **alpha 1.1**. O pacote inclui o manual
completo em [MANUAL_USUARIO_ALPHA_1.1.html](./MANUAL_USUARIO_ALPHA_1.1.html) e
[MANUAL_USUARIO_ALPHA_1.1.md](./MANUAL_USUARIO_ALPHA_1.1.md) (além do
`LEIA-ME.txt`).

O executável é um **launcher desktop** ([filomaid/launcher.py](./filomaid/launcher.py)):
inicia o servidor local em `127.0.0.1` em uma porta livre, abre uma janela com
a URL (botões “Abrir no navegador”, “Copiar link”, “Abrir pasta de dados” e
“Encerrar”) e abre o navegador padrão automaticamente. Não é necessário ter
Python instalado. A versão foi gerada com PyInstaller onefile, Python 3.12 e
NumPy, sem Numba, com `frontend/` e os CSVs padrão embutidos.

Reconstrução:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_windows_exe.ps1
```

O script lê a versão de `filomaid/version.py`, cria um venv temporário com
PyInstaller/NumPy, gera o `.exe`, monta a pasta `dist\filomaid-windows\` com
`LEIA-ME.txt`, `VERSION.txt` e `dados\`, compacta o ZIP e cria as cópias
versionadas.
Para testar o executável em modo servidor sem janela:

```powershell
.\dist\filomaid.exe --no-gui --no-browser --port 8765
```

Os arquivos entregues aos testers incluem `homologos_matriz_presenca.csv`,
`homologos_frases_para_embedding.csv`, `homologos_relacoes_estados.csv` e as
notas de classificação.

## Uso

```bash
# executar em dados sintéticos
python -m filomaid run --n 8 --H 10 --e 4 --density 0.4 --core 3 \
  --min-shared 3 --min-pair-shared 3 --pair-storage auto --backend auto \
  --out result.json

# existente: CSV com frases (embeddings por feature hashing; uso de exemplo)
python -m filomaid run --phrase-csv phrases.csv --embed-dim 256 \
  --min-shared 3 --pair-storage dense --out result.json

# plano de memória para um tamanho (sem executar)
python -m filomaid sizes --n 1000 --H 500 --e 128 --density 0.3 --core 3

# estudo de sensibilidade
python -m filomaid sensitivity --n 15 --H 12 --e 4 --density 0.4 --core 3 \
  --lams 0.0,0.5,1.0 --tau-values 2,3,4 \
  --reducers pca_axis,centroid --scorers strict_fraction,dominance \
  --masks union,intersection --fusions centroid,medoid \
  --pair-storage dense --backend auto --out sensitivity.json

# alternativas de codificacao do polimorfismo + estabilidade do agrupamento
python -m filomaid coding-sensitivity --phrase-csv homologos_frases_para_embedding.csv \
  --embed-dim 256 --codings mean,missing,distribution \
  --pair-storage dense --backend auto --out coding-sensitivity.json

# testes
python -m pytest
```

`run` aceita:

- `--input data.npz` com os arrays `offsets` `(n+1,)`, `homol` `(S,)`
  (ids ordenados por espécie), `X` `(S, e)` e opcionalmente `H`;
- `--phrase-csv phrases.csv` com colunas `species,homologue,phrase`; os
  embeddings são gerados pelo provider `hashing` (dimensão = `--embed-dim`);
- ou dados sintéticos (`--n`, `--H`, `--e`, `--density`, `--core`,
  `--min-support`, `--seed`).

O JSON de saída traz o histórico de fusões, ids vivos, estatísticas
(`ordinal_backend`, `pair_storage`, `n_evaluations`, tempo), o plano de
memória e, se houver, o mapa `species_labels`.

## Embeddings plugáveis

O pipeline recebe `x_{i,h}` prontos; a geração a partir de texto fica em
`filomaid.embeddings`:

```python
from filomaid.embeddings import (
    HashingEmbeddingProvider,
    CallableEmbeddingProvider,
    store_from_phrase_records,
)

# baseline offline determinístico (não semântico)
provider = HashingEmbeddingProvider(dim=256)

# ou qualquer modelo: f(list[str]) -> ndarray (n, e)
# provider = CallableEmbeddingProvider(minha_funcao)
# provider = SentenceTransformerProvider("modelo-multilingue")  # opcional

store, label_to_id = store_from_phrase_records(
    [("sp1", 0, "frase sujeito/predicado"), ("sp1", 1, "outra frase"), ...],
    provider,
)
```

Formato CSV: `species,homologue,phrase`. O provedor SentenceTransformer é
carregado sob demanda (`pip install sentence-transformers`). Um modelo via
API pode ser adaptado com `CallableEmbeddingProvider`.

## Dados ausentes e polimorfismo

- **Ausente** (espécie sem o homólogo) permanece com máscara 0; o padrão
  `missing_policy="available"` usa apenas os homólogos compartilhados.
- `missing_policy="penalize"` subtrai `missing_penalty × (1 − overlap)` do
  escore (`overlap` em [0,1]); `min_overlap > 0` descarta triplas com
  sobreposição abaixo do limiar. `overlap_mode` escolhe
  `pair_jaccard_mean` (média das três Jaccards de pares) ou `triple_jaccard`.
- No `run`, os controles correspondentes são `--missing-policy`,
  `--missing-penalty`, `--min-overlap` e `--overlap-mode`.
- **Polimorfismo na entrada de frases:** `store_from_phrase_records` /
  `load_phrase_csv` aceitam `polymorphism`:
  - `"distribution"` (alias `"discrete"`): guarda a distribuição discreta de
    estados (vetores + pesos) no `Store`; o escore é a **expectativa** sobre
    os estados e a distribuição é propagada na fusão (centroide combina
    distribuições; medoide propaga a do membro escolhido);
  - `"mean"`: média dos embeddings das frases do mesmo (espécie, homólogo),
    usada como valor intermediário;
  - `"missing"`: descarta o homólogo;
  - `"error"`: lança erro (default).
- A CLI expõe `--polymorphism {error,mean,missing,distribution,discrete}` no `run` com
  `--phrase-csv`.
- Registros podem trazer um quarto campo `peso` (ou coluna `weight` no CSV);
  sem ele, os estados têm peso igual. No modo `distribution` os pesos são
  normalizados por (espécie, homólogo).
- O escore distribucional usa enumeração exata quando o número de
  combinações é ≤ `max_state_combinations`; acima disso usa amostragem
  determinística (`seed`).

Exemplo com o CSV de homólogos gerado (IDs 1..78; `H` é inferido como 79):

```python
from filomaid.embeddings import HashingEmbeddingProvider, load_phrase_csv

provider = HashingEmbeddingProvider(dim=256)
store, labels = load_phrase_csv(
    "homologos_frases_para_embedding.csv", provider, polymorphism="distribution"
)
```

O valor intermediário é um centroide no espaço dos embeddings; para reduções
ordinais lineares ele corresponde à média dos valores ordinais dos estados.
Use-o para polimorfismo real; conflitos (ex.: h25 de *Gryposuchus croizati* e
h60 de *Eothoracosaurus*) devem ser resolvidos antes da árvore.
O modo `distribution` é a alternativa mais rigorosa: mantém os estados
discretos com pesos e calcula o escore esperado, em vez de colapsar tudo em
um único vetor.

## Estudo de sensibilidade

`sensitivity` roda o baseline (defaults atuais) e o produto cartesiano das
listas passadas, comparando cada variante com o baseline por:

- `agreement_rounds`: fração de rodadas com a mesma tripla escolhida;
- `triple_set_jaccard`: Jaccard entre os conjuntos de triplas fundidas;
- `same_triple_same_round`, `rounds_base`, `rounds_other`;
- histórico de triplas e score de cada variante;
- `error` quando uma combinação é inválida.

Os defaults atuais são mantidos até a análise dos resultados.

### Estabilidade entre codificações

`coding-sensitivity` roda a pipeline com `mean`, `missing` e `distribution`
(ou o conjunto passado em `--codings`) sobre o mesmo CSV e compara os
agrupamentos:

- `cophenetic_pearson`: correlação de Pearson entre as matrizes de distância
  cofenética das duas hierarquias de fusão;
- `mean_ari_common_rounds`: ARI médio entre as partições nas rodadas comuns;
- `same_triple_same_round`, `common_rounds`, `rounds`, `stopped`, `alive`.

Um exemplo executado no CSV de homólogos está em
`resultados/coding-sensitivity-homologos.json`.

## Variância dos escores

Para triplas com estados incertos, `distribution_score_components` agora
calcula também os segundos momentos. A função `score_triples_stats` e o
histórico da pipeline expõem:

- `score_var`, `score_std`: variância/desvio do escore combinado
  `geo + lam*ordinal` sobre os estados;
- `geo_var`, `geo_std` e `ordinal_var`, `ordinal_std`: os mesmos momentos
  para cada componente;
- triplas determinísticas têm variância 0.

O `run` grava esses campos no histórico de cada fusão selecionada; a
expectativa (`score`) continua sendo usada para ordenar a heap.

## Configuração principal (`filomaid.config.Config`)

| Campo | Default | Efeito |
|---|---|---|
| `min_shared` | 3 | mínimo de homólogos comuns aos três |
| `min_pair_shared` | 3 | filtro de arestas no grafo de pares |
| `mask_policy` | `union` | máscara do representante fundido: `union` ou `intersection` |
| `fusion` | `centroid` | `centroid` (média dos observados) ou `medoid` |
| `ordinal_reducer` | `pca_axis` | `pca_axis`, `centroid` ou `projection` |
| `ordinal_scorer` | `strict_fraction` | `strict_fraction` ou `dominance` |
| `lam` | 0.5 | peso de `D_ord` no escore |
| `geo_score` | `log_volume` | `log_volume` ou `volume` |
| `pair_storage` | `auto` | `dense`, `sparse` ou `auto` |
| `memory_budget_mb` | 2048 | base da escolha automática |
| `pair_block_rows` | 512 | chunk do cálculo dos blocos `G^(h)` |
| `backend` | `auto` | `numpy`, `numba` ou `auto` (Numba se instalado) |
| `missing_policy` | `available` | `available` (só compartilhados) ou `penalize` |
| `missing_penalty` | 0.0 | peso β em `score -= β·(1-overlap)` |
| `min_overlap` | 0.0 | descarta triplas com sobreposição < limiar |
| `overlap_mode` | `pair_jaccard_mean` | `pair_jaccard_mean` ou `triple_jaccard` |
| `max_state_combinations` | 64 | máximo de combinações exatas de estados por tripla; acima disso, amostragem determinística |

## Decisões e observações

- **`D_geo` = soma por pares.** A matriz de Gram da tripla usa
  `A_ij = Σ_{h∈O_i∩O_j} <x_i,h, x_j,h>` e a diagonal `A_ii = ||X_i||²`.
  Com `A` pré-computado, o determinante 3×3 é O(1) por tripla.
  O volume é convertido em escore aditivo (`log_volume` ou `volume`).
- **Escore estático.** `score = geo + lam * ord` não depende das outras
  candidatas; por isso a heap incremental continua válida quando novas
  triplas entram. (Normalização por ranks a cada rodada invalidaria os
  escores antigos.)
- **`D_ord`.** Cada componente é reduzido a um escalar por homólogo
  (`OrdinalReducer`, ajustado uma vez e congelado). O perfil ordinal usa os
  13 ordenamentos fracos; a escolha do resumo escalar é configurável.
- **Máscara.** `union` preserva cobertura; `intersection` usa o núcleo comum.
  A arquitetura de duas máscaras (cobertura × comparação) do plano pode ser
  adicionada sobre a mesma API.
- **Dimensionamento.** `capacity = n + (n-1)//2`; a tabela de pares é
  `capacity²` (densa) ou só pares observados (esparsa). `sizes` estima
  vetores, máscaras e tabela antes de rodar.
- **Numba.** Kernels para `D_ord` e enumeração de triângulos; a heap usa
  `heapq` (C). A construção da tabela esparsa de pares ainda é Python.

## Limites conhecidos do backend atual

- Tabela esparsa é construída com laços Python (correta, porém lenta em
  dados grandes); tabela densa usa BLAS.
- `build_pair_table` concatena os vetores vivos em arrays planos durante a
  construção (pico de memória adicional de até ~2× os embeddings).
- `D_geo` por soma por pares não é um produto interno bem definido entre
  suportes distintos (a diagonal pode não encerrar um volume geométrico
  legítimo). A alternativa por interseção comum está em §10.2 da proposta.
- `HashingEmbeddingProvider` é apenas um baseline offline, não semântico;
  embeddings reais exigem um provider (Callable/SentenceTransformer) e dados
  de frases.
