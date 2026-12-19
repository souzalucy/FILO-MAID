# Manual do usuário — FILO MAID alpha 1.1

**Filogenia Integrada por Linguagem e Ontologia — Modelagem Assistida por
Inferência de Descrições**

| Item | Conteúdo |
|---|---|
| Aplicativo | `filomaid.exe` — aplicativo Windows portátil, com janela de controle (launcher) e interface web local |
| Pacote de testers | `filomaid-windows.zip` (contém `filomaid.exe`, `LEIA-ME.txt`, os dois arquivos deste manual e a pasta `dados/`) |
| Versão coberta | **alpha 1.1** (versão interna `1.1.0-alpha.1`; este manual é o documento 1.1 correspondente) |
| Público | testers, pesquisadores e usuários que vão avaliar o aplicativo sem precisar programar |
| Dados de referência | 29 espécies, 78 homólogos, 1.433 registros de frases em formato longo, 13 caracteres com três estados |
| Interface | página web servida apenas em `127.0.0.1`, aberta no navegador padrão |
| Saídas | árvore em SVG, abas de logs e time-lapse, resumo, tabelas e download de um arquivo JSON |
| Requisitos | Windows de 64 bits, navegador moderno; não exige Python nem internet |

> **Escopo e honestidade técnica.** Este manual descreve o que o aplicativo faz nesta versão, com base na inspeção do código e em execuções com os dados de referência do projeto. Onde o comportamento é uma limitação, isso é dito de forma explícita. Nenhuma funcionalidade é apresentada como existente se não estiver implementada.

**Convenções usadas neste manual**

- Rótulos em **negrito** (por exemplo, **Gerar árvore**) são botões, campos, abas ou seções da interface.
- Texto em `código` (por exemplo, `dados/homologos_matriz_presenca.csv` ou `exclusive`) indica nomes de arquivos, colunas, opções e valores.
- "Execução de referência" significa uma execução feita pelo autor deste manual com os dados entregues, para exemplificar números e mensagens. O número exato pode variar com a máquina, a versão do pacote e os parâmetros; o que é garantido é o formato e o significado dos campos descritos.
- Seções numeradas como "veja 7.2" são referências internas a este manual.

> **Observação sobre o número de versão exibido na janela.** A janela do launcher exibe a versão interna `1.1.0-alpha.1`, que corresponde a esta distribuição **alpha 1.1**. O `LEIA-ME.txt` também usa o rótulo alpha 1.1. Os dois nomes se referem à mesma build de testers.

> **Novidades da alpha 1.1.** Esta versão inclui o frontend em rosa pastel com o logo do produto, favicons, correções de exibição dos grupos de opções e o sistema de versionamento (versão exibida na interface, no launcher e em /api/version; histórico em CHANGELOG.md).

## Sumário

1. Visão geral e a versão alpha 1.1
2. Requisitos, download e instalação
3. Estrutura do pacote entregue
4. Primeiro uso: do clique à primeira árvore
5. Tour da interface
6. Formatos de dados e metadados
7. Modelos, buscas e parâmetros
8. Abas “Logs da reconstrução” e “Time-lapse (5 s)”
9. Interpretação dos resultados
10. Exemplos e roteiros passo a passo
11. Solução de problemas e perguntas frequentes (FAQ)
12. Limitações conhecidas desta alpha
13. Glossário
14. Apêndices

## 1. Visão geral e a versão alpha 1.1

### 1.1 O que é o FILO MAID

O FILO MAID é um aplicativo para construir e explorar árvores filogenéticas a partir de uma tabela de espécies × homólogos (caracteres morfológicos descritos por texto). Cada homólogo tem estados discretos (por exemplo, `0`, `1`, `2`); cada estado possui uma descrição textual (frase). O aplicativo transforma essas descrições em vetores (embeddings), usa esses vetores para definir como os estados se relacionam e infere uma árvore por três caminhos diferentes:

1. **Modelo A — CTMC:** um modelo de substituição de estados em que as taxas de transição entre estados são derivadas da distância entre os embeddings dos estados.
2. **Modelo B — movimento browniano (BM) ou Ornstein–Uhlenbeck (OU):** os embeddings dos estados são tratados como traços contínuos que evoluem ao longo da árvore.
3. **Fusão aglomerativa (legado):** um algoritmo hierárquico de fusão de triplas, baseado em escores geométricos e ordinais, mantido para comparação e exploratório.

No caminho dos modelos A/B, a busca no espaço de árvores pode ser feita por **MCMC com parallel tempering** (com amostras, suporte de clados e consenso de maioria) ou por **máxima verossimilhança (ML) com simulated annealing, múltiplos reinícios e bootstrap opcional**. O caminho da fusão aglomerativa não usa verossimilhança e é determinístico dado o arquivo e os parâmetros.

A interface é uma página web local. O `filomaid.exe` inicia um servidor HTTP apenas em `127.0.0.1` (a sua máquina), abre o navegador padrão e mostra uma janela de controle com a URL. Seu CSV é lido pelo navegador e enviado somente para esse servidor local; não há envio para a internet.

### 1.2 O que você pode fazer nesta versão

- Carregar um CSV em **formato matriz** (primeira coluna = espécie; demais colunas = homólogos) ou em **formato longo** (`species,homologue,state,phrase[,weight]`).
- Para os modelos A/B, enviar **(opcionalmente)** um CSV de metadados que classifica a relação entre os estados de cada homólogo em `exclusive`, `ordered` ou `continuous`; sem arquivo enviado, usar as relações padrão do projeto.
- Escolher o método, a dimensão do embedding, a `seed`, a política de normas (`semantic`/`uniform`) e a dimensão das features textuais.
- Rodar **MCMC + parallel tempering** ou **ML + annealing + bootstrap** (para A/B) e **fusão aglomerativa** (legado).
- Ver a árvore em SVG com textos explicativos ao passar o mouse, transições de estados por ramo, detalhes da busca e uma tabela de fusões (no modo legado).
- Ler a aba **Logs da reconstrução**, detalhada passo a passo.
- Assistir à construção da árvore na aba **Time-lapse (5 s)**, quadro a quadro, com reprodução automática, pausa e reinício.
- Alternar entre a **Melhor árvore** e o **Consenso de maioria** (quando disponível), re-enraizar a árvore apenas para visualização e baixar o resultado completo em JSON.
- Trabalhar totalmente offline com os dados de exemplo entregues.

### 1.3 O que está sob teste nesta alpha 1.1

Esta é uma versão **alpha** voltada a testers. Os pontos que mais pedem avaliação são:

- a abertura do executável portátil e do launcher no Windows, incluindo o aviso do SmartScreen;
- o fluxo padrão (modelo A, CTMC, busca MCMC + parallel tempering, relações padrão) com a matriz de 29 espécies × 78 homólogos;
- a clareza dos modelos A/B, das relações de estado e das opções de busca;
- a utilidade e a fidelidade das abas **Logs da reconstrução** e **Time-lapse (5 s)**;
- a consistência entre a árvore exibida, o consenso, o re-enraizamento e o JSON baixado;
- o comportamento com formatos de entrada e metadados editados (incluindo erros de dados);
- os tempos de execução e o uso de memória nos dados de referência e em conjuntos menores.

### 1.4 O que o FILO MAID não é (resumo)

- Não é um substituto completo de um pipeline filogenético estatístico consolidado. Ele implementa modelos específicos descritos neste manual, com busca estocástica.
- MCMC e annealing **não garantem** encontrar o ótimo global exato; são buscas por amostragem em um espaço enorme de topologias.
- O encoder de texto é **leve** (features hash + IDF + SVD e geometria restrita por relação); ele **não é um transformer** nem um modelo semântico de linguagem.
- Para caracteres binários, a geometria é essencialmente uma reparametrização dos estados 0/1; o ganho da geometria aparece em caracteres com mais estados e na representação da similaridade entre descrições.
- A fusão aglomerativa é uma heurística legada; seus escores **não são verossimilhanças** e não devem ser comparados numericamente a `log-likelihood` dos modelos A/B.
- A versão alpha 1.1 não possui um botão de cancelar a execução, nem diagnóstico formal de convergência do MCMC, nem seleção automática de modelo por AIC/BIC. Veja a seção 12 para a lista completa de limitações.

### 1.5 Ficha técnica resumida

| Aspecto | Nesta alpha 1.1 |
|---|---|
| Sistema | Windows, executável portátil (PyInstaller onefile, Python 3.12, NumPy; sem Numba) |
| Servidor | HTTP local em `127.0.0.1`, porta livre escolhida automaticamente (ou `--port` via linha de comando) |
| Navegador | qualquer navegador moderno; o padrão do sistema é aberto automaticamente |
| Rede | não é necessária internet para o uso normal; nenhum dado é enviado para fora da máquina |
| Entrada | CSV matriz ou CSV longo; metadados de relação opcionais para A/B |
| Métodos | fusão aglomerativa; CTMC; BM; OU |
| Busca (A/B) | MCMC + parallel tempering ou ML + simulated annealing (com bootstrap opcional) |
| Relações de estado (A/B) | `exclusive` (58 no arquivo padrão), `ordered` (3), `continuous` (17) |
| Normas | `semantic` (derivadas do texto) ou `uniform` (geometria pura) |
| Dimensões | embedding: 4 a 2048, padrão 128; features textuais: 16 a 4096, padrão 512 |
| Saídas | tela (resumo, árvore, logs, time-lapse, tabelas) e JSON baixado |
| Persistência | não há histórico salvo no servidor; use **Baixar JSON** para guardar uma execução |
| Dados de exemplo | 29 espécies; 78 homólogos; 1.433 registros; 13 caracteres com 3 estados |

## 2. Requisitos, download e instalação

### 2.1 Requisitos

| Requisito | Situação |
|---|---|
| Sistema operacional | Windows de 64 bits (ambiente previsto para o executável) |
| Python | **não** é necessário; o Python está embutido no executável |
| Internet | **não** é necessária para abrir o app, rodar as análises ou gerar o JSON |
| Navegador | navegador moderno (Edge, Chrome, Firefox ou equivalente). O app usa recursos web atuais, como SVG e `fetch` |
| Espaço em disco | algumas dezenas de MB livres para a pasta extraída e para a área temporária do executável onefile |
| Permissão | permissão para executar um arquivo baixado da internet e para abrir uma conexão local (`127.0.0.1`) |
| Dados | os arquivos CSV que você vai analisar (os dados de referência já vêm no ZIP) |

> **Não execute o aplicativo de dentro do ZIP.** O Windows permite abrir arquivos compactados como se fossem pastas, mas o `filomaid.exe` precisa do `LEIA-ME.txt` e da pasta `dados/` ao lado dele, e o executável onefile precisa extrair seus componentes para uma pasta temporária. Extraia o ZIP inteiro primeiro.

### 2.2 Instalação passo a passo

1. Baixe o arquivo `filomaid-windows.zip`.
2. Clique com o botão direito no arquivo e escolha **Extrair tudo…** (ou use seu descompactador preferido). Extraia para uma pasta local, por exemplo `C:\FILO MAID\alpha1.0\`.
3. Confirme que a pasta extraída contém `filomaid.exe`, `LEIA-ME.txt`, os dois arquivos deste manual e a subpasta `dados\`. Não separe o executável, o LEIA-ME e a pasta `dados/`.
4. Dê um duplo clique em `filomaid.exe`.
5. Na primeira execução, o Windows pode exibir o aviso do **SmartScreen**, porque o executável não tem assinatura digital. Se você confia na origem do arquivo, clique em **Mais informações** e depois em **Executar assim mesmo**. Se não confia na origem, não execute.
6. Aguarde alguns segundos. O executável onefile é descompactado em uma pasta temporária na primeira abertura, o que pode demorar um pouco mais do que um programa instalado. Não há uma janela preta de console; o programa abre a janela de controle do filomaid.
7. O navegador padrão deve abrir automaticamente em um endereço parecido com `http://127.0.0.1:52143`. O número da porta é escolhido na hora e muda de uma execução para outra.
8. Se o navegador não abrir, use a janela do FILO MAID: o endereço aparece em um campo somente leitura e há o botão **Abrir no navegador**. Também é possível usar **Copiar link** e colar o endereço em outro navegador.

### 2.3 A janela de controle (launcher)

A janela do FILO MAID tem o título **FILO MAID**, exibe o texto `Servidor local ativo — versão …`, o endereço local, um indicador de status e os seguintes botões:

| Botão | O que faz |
|---|---|
| **Abrir no navegador** | Abre o endereço local da interface no navegador padrão. Use se o navegador não tiver aberto sozinho ou se você tiver fechado a aba por engano. |
| **Copiar link** | Copia o endereço local para a área de transferência. O status da janela confirma a cópia. |
| **Abrir pasta de dados** | Abre no Explorador de Arquivos a pasta `dados\` que está ao lado do executável. É o atalho para chegar aos CSVs de exemplo. Esse botão só aparece quando essa pasta existe. |
| **Encerrar** | Desliga o servidor local e fecha a janela. Use este botão (ou feche a janela) quando terminar. |

- Fechar o **navegador** não encerra o servidor. Para encerrar de verdade, use **Encerrar** ou feche a janela do filomaid.
- Se você fechar a janela de controle, o servidor é desligado e a página da interface deixa de responder. Se você só fechar a aba do navegador, o servidor continua ativo e você pode reabrir a interface com **Abrir no navegador**.
- A pasta `dados\` é apenas uma pasta comum: você pode abri-la, copiar arquivos e editá-los com um editor de texto. O aplicativo não grava resultados nela. Resultados só são guardados se você usar **Baixar JSON** na interface.

### 2.4 Como encerrar e como reabrir

1. Para encerrar: clique em **Encerrar** na janela do FILO MAID ou feche a janela pelo botão **X**. O servidor local é desligado.
2. Para reabrir: execute `filomaid.exe` novamente. A interface começa vazia (o histórico de execuções não é persistido).
3. Se a página ficou aberta em uma aba antiga e o servidor foi encerrado, recarregar a aba mostrará erro de conexão. Execute o aplicativo novamente e use o novo endereço exibido na janela.

### 2.5 O que acontece por trás da interface

- O `filomaid.exe` inicia um servidor HTTP local (biblioteca padrão do Python, `ThreadingHTTPServer`) em `127.0.0.1`, em uma porta livre.
- A interface é formada por arquivos estáticos embutidos no executável (`index.html`, `app.js`, `styles.css`). Não há dependência de CDN, fontes externas ou internet.
- Ao clicar em **Gerar árvore**, o navegador lê o CSV escolhido, envia o texto e as opções para `POST /api/tree` no servidor local. O backend executa a análise e devolve um JSON com árvore, resumo, logs, time-lapse etc.
- O botão **Enraizar no táxon (outgroup)** chama `POST /api/reroot`, que apenas reorienta a árvore e reanota as transições; **não** reexecuta a inferência.
- O servidor é local e sem autenticação. Não o exponha em rede (por exemplo, não use `--host 0.0.0.0`) a menos que você saiba o que está fazendo. O uso normal, pelo launcher, mantém o servidor restrito a `127.0.0.1`.

### 2.6 Uso pela linha de comando (avançado, opcional)

O executável também aceita as opções do launcher. O uso normal para testers é o duplo clique; a linha de comando serve para testes locais ou automatizados. Exemplo documentado no projeto:

```powershell
.\filomaid.exe --no-gui --no-browser --port 8765
```

- `--no-gui` inicia o servidor sem a janela de controle.
- `--no-browser` não abre o navegador automaticamente.
- `--port 8765` fixa a porta; sem `--port`, o padrão é `0` (uma porta livre).
- `--host` tem padrão `127.0.0.1`.
- Como o executável é compilado no modo janela (sem console), você pode não ver mensagens de saída nesse modo. Para verificar se o servidor está ativo, abra `http://127.0.0.1:8765/api/health` no navegador (a resposta esperada é um JSON com `ok` verdadeiro). Para encerrar um servidor iniciado sem janela, finalize o processo `filomaid.exe` pelo Gerenciador de Tarefas.

## 3. Estrutura do pacote entregue

### 3.1 Conteúdo do ZIP

O arquivo `filomaid-windows.zip` (aproximadamente 23 MB, conforme a build) contém a pasta `filomaid-windows/` com o executável, o `LEIA-ME.txt`, os dois arquivos deste manual e a pasta `dados/`. O script de build atual copia os manuais para o pacote quando eles estão presentes na raiz do projeto. Se a sua cópia do ZIP não trouxer os manuais, eles podem ter sido entregues separadamente — o aplicativo não depende deles para funcionar.

```text
filomaid-windows/
├── filomaid.exe
├── LEIA-ME.txt
├── MANUAL_USUARIO_ALPHA_1.1.html
├── MANUAL_USUARIO_ALPHA_1.1.md
└── dados/
    ├── homologos_matriz_presenca.csv
    ├── homologos_frases_para_embedding.csv
    ├── homologos_relacoes_estados.csv
    └── homologos_relacoes_estados_NOTES.md
```

| Item | Tamanho aproximado | Papel |
|---|---:|---|
| `filomaid.exe` | 23,1 MB | Aplicativo portátil: launcher + servidor local + backend e frontend embutidos |
| `LEIA-ME.txt` | 2,2 KB | Guia curto de abertura, novidades e primeiro teste (cópia de `LEIA-ME-TESTERS.txt`) |
| `MANUAL_USUARIO_ALPHA_1.1.html` | ~0,3 MB | Este manual em versão HTML autônoma, para abrir no navegador |
| `MANUAL_USUARIO_ALPHA_1.1.md` | ~0,2 MB | Este manual em Markdown, para consulta/edição |
| `dados/homologos_matriz_presenca.csv` | 4,6 KB | Matriz espécie × homólogo com os dados de referência |
| `dados/homologos_frases_para_embedding.csv` | 470 KB | Catálogo/observações em formato longo (frases, sujeitos, predicados, estados) |
| `dados/homologos_relacoes_estados.csv` | 1,4 KB | Metadados revisados das relações entre estados dos 78 homólogos |
| `dados/homologos_relacoes_estados_NOTES.md` | 17,7 KB | Justificativa da classificação de cada homólogo (documento de consulta) |

> **Conteúdo do pacote.** Não há instalador, arquivos de configuração adicionais, modelos de linguagem ou dependências externas na pasta entregue. O servidor e o frontend estão dentro do `filomaid.exe`; a pasta `dados/` traz os arquivos de exemplo e as notas; os arquivos do manual são documentação. O `LEIA-ME.txt` desta build remete ao manual completo na pasta do aplicativo.

### 3.2 Os quatro arquivos de dados de referência

Todos os arquivos entregues são **UTF-8 sem BOM** e usam vírgula como separador. Os textos das frases usam o travessão `—` (em dash) entre sujeito e predicado.

#### 3.2.1 `homologos_matriz_presenca.csv`

- Cabeçalho: `species,1,2,...,78` — 78 colunas de homólogos, identificadas por números inteiros de 1 a 78.
- Linhas de dados: 29 espécies.
- Células: estados `0`, `1` ou `2`; célula vazia significa componente ausente; células com `0|1` são polimorfismo.
- Totais verificados: 2.262 células (29 × 78); **831 células vazias**; **1.431 células não vazias**; **2 células polimórficas**.
- As duas células polimórficas são `"Gryposuchus croizati"`, homólogo 25, e `"Eothoracosaurus" mississippiensis`, homólogo 60. Ambas valem `0|1`.
- Das 78 colunas, 65 homólogos têm dois estados e **13 homólogos têm três estados** (ids 13, 19, 20, 23, 27, 41, 46, 54, 55, 56, 59, 63 e 68).

A matriz usa o **dicionário de frases embutido** no executável para transformar cada estado em texto. Esse dicionário corresponde ao arquivo `homologos_frases_para_embedding.csv` e cobre 169 pares (homólogo, estado) distintos. O arquivo em `dados/` serve para você consultar e como modelo; alterar a cópia externa não altera o dicionário embutido usado pela matriz (veja 6.2 e 11).

#### 3.2.2 `homologos_frases_para_embedding.csv`

- Cabeçalho: `species,homologue,state,subject,predicate,phrase,note`.
- **1.433 linhas de dados**, 29 espécies e 78 homólogos.
- O arquivo não tem coluna `weight`; todas as observações têm peso 1 por padrão.
- O estado é sempre um dos valores `0`, `1` ou `2`. O arquivo **não** usa células `0|1` na coluna `state`: o polimorfismo é representado por **duas linhas para o mesmo par (espécie, homólogo)**, uma para cada estado. Isso ocorre exatamente nos dois componentes citados na matriz (`"Eothoracosaurus" mississippiensis`, h60, estados 0 e 1; `"Gryposuchus croizati"`, h25, estados 0 e 1).
- Há 1.431 pares (espécie, homólogo) distintos e 169 pares (homólogo, estado) distintos, cada um com uma única frase no arquivo.
- A coluna `note` tem conteúdo em 5 linhas: notas sobre os dois conflitos polimórficos e uma nota de inclusão por similaridade no h15. A coluna `note` é apenas documental; o aplicativo não a utiliza nos cálculos.
- Esse arquivo é o **mesmo conjunto de observações** da matriz: para cada componente, os estados presentes são idênticos. Por isso, os dois arquivos podem ser usados indistintamente nos modelos A/B (desde que o CSV longo tenha a coluna `state`) e na fusão legada. Numa verificação feita para este manual, matriz e CSV longo produziram os mesmos resultados com os mesmos parâmetros e a mesma `seed` (veja 10.6).

#### 3.2.3 `homologos_relacoes_estados.csv`

- Cabeçalho: `homologue,relation,states`.
- **78 linhas de metadados**, ids 1 a 78, sem duplicatas.
- Contagens atuais: **58 `exclusive`**, **3 `ordered`** (h13, h20, h54) e **17 `continuous`** (h3, h5, h29, h30, h33, h35, h39, h40, h44, h50, h60, h61, h64, h65, h67, h74 e h77).
- A coluna `states` traz a ordem dos estados. Para `ordered`/`continuous`, a ordem reflete a progressão quantitativa crescente; em alguns casos a numeração original foi invertida (por exemplo, h13 usa `1|0|2`, h5 usa `1|0`).
- Esse arquivo é lido pelo backend quando você **não envia** um arquivo de metadados e mantém marcada a opção **usar as relações padrão do projeto**. A lógica completa de precedência está em 6.4.

#### 3.2.4 `homologos_relacoes_estados_NOTES.md`

Documento de consulta (não lido pelo aplicativo). Ele explica, homólogo por homólogo, por que cada relação foi escolhida, lista os 13 homólogos com três estados e registra ambiguidades de classificação. Consulte-o quando quiser entender por que um homólogo é `exclusive`, `ordered` ou `continuous` e quando quiser justificar uma alteração nos metadados.

### 3.3 Observações importantes sobre os nomes e a quantidade

- **"78 homólogos"** é o número de caracteres/colunas no catálogo de referência, com ids de 1 a 78. O homólogo 0 não existe nos dados.
- No caminho dos modelos A/B, o resumo mostra **`Homólogos (H) = 78`** porque o encoder trabalha com os 78 homólogos do catálogo.
- No caminho da **fusão legada**, o backend infere `H` como o maior id de homólogo observado mais 1 (para reservar o id 0). Com ids de 1 a 78, o resumo mostra **`Homólogos (H) = 79`**. Isso é uma convenção de implementação, não um homólogo extra; a árvore e os dados usam os 78 homólogos reais. O mesmo acontece se você enviar o CSV longo.
- O resumo dos modelos A/B também mostra **`Caracteres usados`**, que é o número de homólogos que efetivamente entram na verossimilhança depois de descartar caracteres sem variação ou com observações insuficientes. Com os dados de referência, esse número é 78.
- Se você criar seus próprios dados, os identificadores de homólogo podem ser outros inteiros; a convenção de `H` e a exigência de dimensão mínima continuam valendo (veja 6.2 e 11).

## 4. Primeiro uso: do clique à primeira árvore

Este roteiro usa os valores padrão e o arquivo de matriz entregue. É o teste mínimo recomendado para a alpha 1.1.

### 4.1 Antes de começar

1. Extraia o ZIP para uma pasta local e confirme a presença de `filomaid.exe`, `LEIA-ME.txt` e `dados\`.
2. Execute `filomaid.exe`.
3. Aguarde a janela de controle e o navegador. Se o navegador não abrir, use **Abrir no navegador**.
4. Na interface, confirme o título **FILO MAID** e o texto de apresentação da página. O formulário aparece com o método **A — CTMC com taxas dos embeddings** já selecionado.

### 4.2 Passo a passo

1. No campo **Arquivo CSV**, clique em **Escolher arquivo** (o texto pode variar conforme o navegador) e navegue até a pasta `dados\` que está ao lado do executável. Selecione `homologos_matriz_presenca.csv`. Se preferir, abra a pasta pelo botão **Abrir pasta de dados** da janela do FILO MAID e depois use o seletor de arquivos para navegar até ela.
2. Deixe o campo **Metadados de relação dos estados (opcional)** vazio e mantenha marcada a caixa **usar as relações padrão do projeto (`homologos_relacoes_estados.csv`) quando nenhum arquivo for enviado**.
3. Confira os valores padrão: método `A — CTMC`, dimensão do embedding `128`, `seed` `0`, busca `MCMC + parallel tempering`, `passos MCMC` `200`, `burn-in` `50`, `temperaturas` `2`, `beta mínimo` `0.25`, `troca a cada` `5`, `amostra a cada` `5`, probabilidades NNI/SPR `0.3`/`0.2`, comprimento inicial dos ramos `0.1`, `branch_sigma` `0.3` e desvio da prior `2.0`. A lista completa está em 7.7.
4. Clique em **Gerar árvore**.
5. O botão fica desabilitado e o status mostra `Lendo o arquivo e executando a inferência…`. Aguarde. Não há barra de progresso nem botão de cancelar: a próxima mudança ocorre quando a análise termina.
6. Ao final, o status deve mostrar algo como `Concluído: A — CTMC, MCMC + PT — log-likelihood -1234.58.` e os resultados aparecem. A aba **Árvore** é aberta automaticamente; as abas **Logs da reconstrução** e **Time-lapse (5 s)** ficam disponíveis ao lado.
7. Na parte superior dos resultados, verifique os cartões de resumo. Na execução de referência feita para este manual, os valores foram: `Espécies 29`, `Homólogos (H) 78`, `Embedding (e) 128`, `Caracteres usados 78`, `Modelo A — CTMC`, `Busca MCMC + PT`, `Log-likelihood -1234.58`, `Amostras MCMC 30` e `Passos (Fitch/Sankoff) 299`.
8. Explore a árvore: passe o mouse nos nós e nos rótulos de ramo; abra **Transições por ramo (parsimônia de Fitch/Sankoff)**; abra **Detalhes da busca e do modelo**; veja a seção 5.2 para o que cada item significa.
9. Experimente o seletor **Enraizar no táxon (outgroup)** com um táxon, por exemplo `Alligator mississipiensis`, e depois volte para **Raiz original**. A topologia não deve mudar; só a orientação exibida e as anotações de ramo são recalculadas.
10. Clique em **Baixar JSON**. O navegador salva um arquivo chamado `resultado-filomaid.json` (normalmente na pasta Downloads; o navegador pode acrescentar um sufixo se já existir um arquivo com esse nome). Esse arquivo contém o resultado completo da última execução e a árvore atualmente exibida.
11. Ao terminar, use **Encerrar** na janela do filomaid. Se quiser refazer depois, o JSON baixado é o seu registro; a interface não guarda histórico entre sessões.

### 4.3 O que conferir no primeiro teste

| O que conferir | Resultado esperado |
|---|---|
| Janela de controle | Título `FILO MAID`, URL local, botões **Abrir no navegador**, **Copiar link**, **Abrir pasta de dados** e **Encerrar** |
| Página inicial | Título `FILO MAID`; formulário com método `A — CTMC` selecionado; caixa de relações padrão marcada |
| Execução padrão | Status de conclusão; resumo com 29 espécies, H=78, e=128, modelo A, busca MCMC + PT, log-likelihood numérico; árvore desenhada |
| Aba **Árvore** | SVG com 29 rótulos de espécie, nós internos, tooltips; seção de transições e de detalhes da busca disponíveis |
| Aba **Logs da reconstrução** | Linhas iniciando por `[início]`, `[geometria]`, `[MCMC] configuração`, várias `[MCMC] passo ...`, `[MCMC] aceitação=...`, `[busca]`, `[suporte]` e `[consenso]` |
| Aba **Time-lapse (5 s)** | Quadro inicial, quadros de MCMC e quadro final; a reprodução começa ao abrir a aba e para no último quadro |
| **Baixar JSON** | Download de `resultado-filomaid.json` com `tree`, `labels`, `logs`, `timeline`, `result`, `consensus` etc. |
| Fechar e reabrir | Nova execução começa sem resultados anteriores; o histórico não é persistido |

> **Tempos de referência (ordem de grandeza).** Em um ambiente de desenvolvimento com o mesmo código, NumPy e sem Numba, a execução padrão completa (CTMC + MCMC 200 passos) levou cerca de 19 segundos; a fusão legada padrão, cerca de 1 segundo; a busca ML padrão (2 reinícios × 150 iterações), cerca de 34 segundos; e ML com bootstrap de 2 réplicas, cerca de 31 segundos. O seu tempo pode variar conforme CPU, disco, antivírus e primeira extração do executável. O executável onefile pode levar alguns segundos só para abrir.

## 5. Tour da interface

### 5.1 Organização geral

O cabeçalho da página exibe o nome **FILO MAID** e a pílula `representação esparsa por homólogos · alpha 1.1`. Abaixo dele, a página tem duas partes principais:

1. **Formulário** (parte de cima): arquivo CSV, método, codificação geométrica, opções do modelo e da busca. Grupos de opções irrelevantes para o método selecionado ficam ocultos.
2. **Resultados** (parte de baixo, visível após a primeira execução bem-sucedida): cartões de resumo, cartão da árvore com abas **Árvore**, **Logs da reconstrução** e **Time-lapse (5 s)**, e, no modo fusão, o cartão **Fusões selecionadas**.

As seções de configuração visíveis mudam assim que você troca o **método** ou a **estratégia**:

| Método selecionado | Seções visíveis |
|---|---|
| `A — CTMC com taxas dos embeddings` | Codificação geométrica, Modelo A, Busca no espaço de árvores |
| `B — Movimento browniano nos embeddings` | Codificação geométrica, Modelo B, Busca no espaço de árvores |
| `B — Ornstein–Uhlenbeck nos embeddings` | Codificação geométrica, Modelo B, Busca no espaço de árvores |
| `Fusão aglomerativa (legado)` | Fusão aglomerativa (legado); as seções de geometria, modelo A/B e busca ficam ocultas |

Dentro de **Busca no espaço de árvores**, os campos de MCMC aparecem quando a estratégia é `MCMC + parallel tempering`; os campos de ML aparecem quando a estratégia é `Máxima verossimilhança + simulated annealing`.

> **Campos ocultos não são usados no cálculo do método atual.** Trocar o método não apaga os valores digitados, mas o backend ignora as seções que não pertencem ao método. Para a fusão, os metadados de relação e as opções de busca não têm efeito.

### 5.2 Resultados: cartões de resumo

Os cartões (chips) no topo dos resultados dependem do caminho executado.

**Fusão legada** mostra: `Espécies`, `Homólogos (H)`, `Embedding (e)`, `Rodadas`, `Vivas`, `Backend`, `Polimorfismo`, `Stopped`. Quando a árvore recebe anotação de parsimônia, também aparece `Passos (Fitch/Sankoff)`.

- `Rodadas`: número de fusões executadas.
- `Vivas`: número de componentes (clusters/espécies) que restaram ao final.
- `Backend`: backend efetivamente usado no cálculo ordinal (`numpy` no executável desta alpha, que não inclui Numba).
- `Polimorfismo`: política escolhida na fusão (`distribution`, `mean`, `missing` ou `error`).
- `Stopped`: motivo de parada (`alive<3`, `max_rounds`, `no_candidates`, ou outro valor textual). Em uma execução completa com `max_rounds` vazio, o normal é `alive<3` (restou menos de uma tripla de componentes vivos).

**Modelos A/B** mostram: `Espécies`, `Homólogos (H)`, `Embedding (e)`, `Caracteres usados`, `Modelo`, `Busca`, `Log-likelihood`; além disso, `Amostras MCMC` (quando a busca é MCMC), `Reinícios ML` e `Bootstrap` (quando a busca é ML, inclusive `Bootstrap 0` se o bootstrap não foi pedido) e `Passos (Fitch/Sankoff)`.

- `Modelo` aparece abreviado: `A — CTMC`, `B — Brownian` ou `B — OU`.
- `Busca` aparece abreviada: `MCMC + PT` ou `ML + annealing`.
- `Log-likelihood`: log-verossimilhança da melhor árvore encontrada. É um número negativo em geral; quanto maior (menos negativo), melhor dentro do mesmo modelo, dados e configuração.
- `Caracteres usados`: homólogos que efetivamente entraram na verossimilhança. Não confunda com `Homólogos (H)`, que é o total do catálogo/encoder.
- `Passos (Fitch/Sankoff)`: número total de passos da anotação de parsimônia não ordenada na árvore exibida. Não é a verossimilhança do modelo.

### 5.3 Cartão da árvore e controles superiores

O título do cartão é **Árvore de fusões** no modo legado e **Árvore inferida** nos modelos A/B. No canto superior direito ficam:

| Controle | Função |
|---|---|
| **Árvore exibida** | Seletor com `Melhor árvore` e, quando o resultado traz consenso, `Consenso de maioria`. Trocar o item atualiza a árvore principal, o resumo e as anotações; **não** reexecuta a inferência. |
| **Enraizar no táxon (outgroup)** | Seletor com `Raiz original` e os nomes das espécies. Escolher uma espécie reorienta a árvore pela aresta que leva a ela; **não** reexecuta a inferência. Está disponível apenas para táxons terminais (folhas). |
| **Baixar JSON** | Baixa um arquivo `resultado-filomaid.json` com o resultado da última execução. |

**O seletor "Árvore exibida":**

- Só é habilitado quando existe consenso. No MCMC, o consenso de maioria é calculado a partir das amostras coletadas após o burn-in e está sempre presente. No ML, o consenso só existe se o bootstrap tiver sido solicitado (`bootstrap` maior que 0). Na fusão legada, não há consenso e o seletor fica desabilitado com apenas `Melhor árvore`.
- Trocar entre melhor árvore e consenso redefine o seletor de raiz para **Raiz original**, atualiza o resumo (inclusive os passos de parsimônia) e o status (`Exibindo a melhor árvore.` ou `Exibindo o consenso de maioria.`).
- O seletor **não** altera o time-lapse nem os logs: esses continuam mostrando os quadros/registros da busca.

**O seletor de raiz (outgroup):**

- É preenchido após a primeira execução bem-sucedida com os nomes das espécies na ordem em que aparecem nos dados.
- Escolher um táxon envia a árvore atualmente exibida e o id do táxon para o servidor local. O servidor cria uma nova raiz na aresta que leva ao táxon escolhido, dividindo o comprimento dessa aresta em duas metades e preservando os comprimentos das demais arestas. Suportes do novo nó e das duas novas arestas ficam sem valor.
- O status mostra `Re-enraizando a árvore…` e depois `Árvore enraizada em <nome>.`. Escolher **Raiz original** restaura a árvore antes do re-enraizamento e mostra `Raiz original restaurada.`
- Re-enraizar é **somente visual**: a topologia e a inferência não são refeitas. Nos modelos A/B, a raiz exibida não altera a verossimilhança (modelos reversíveis/estacionários). Na fusão legada, a pontuação de parsimônia (caracteres não ordenados) é invariante ao enraizamento.
- Se você mudar a **Árvore exibida** depois de ter enraizado, o re-enraizamento é desfeito e o seletor volta a **Raiz original**.
- O seletor aceita apenas táxons terminais. O envio direto de um nó interno ao servidor retornaria erro.

**O botão Baixar JSON:**

- Gera o arquivo no seu computador a partir do conteúdo que está na página, incluindo `tree` (a árvore atualmente exibida, com o enraizamento atual, se houver), `labels`, `logs`, `timeline` e `result`. No JSON de A/B também entram `consensus`, `model` e `search`; no JSON da fusão, esses três campos de topo não existem.
- O JSON **não** inclui o texto bruto do CSV nem o arquivo de metadados enviado. Guarde separadamente os arquivos de entrada se precisar reproduzir a execução.
- O nome do arquivo é fixo: `resultado-filomaid.json`. O navegador pode renomeá-lo para evitar sobrescrever um download anterior.
- O download reflete o estado atual da tela no momento do clique. Se você trocar de árvore ou enraizar de novo, baixe novamente para registrar a nova visualização.

### 5.4 Aba "Árvore"

A aba **Árvore** é a primeira a abrir após uma execução bem-sucedida. Ela contém:

1. uma linha de informação de parsimônia, com o formato `Anotação parsimônia (Fitch/Sankoff): N passo(s) em M caracteres.` (ou `Sem anotação de parsimônia para esta árvore.`);
2. o desenho SVG da árvore;
3. a observação `Ramos mostram até 3 transições; as demais ficam no tooltip e na tabela abaixo.`;
4. o bloco expansível **Transições por ramo (parsimônia de Fitch/Sankoff)**;
5. o bloco expansível **Detalhes da busca e do modelo** (oculto no modo fusão);
6. o cartão **Fusões selecionadas**, abaixo do cartão da árvore, apenas no modo fusão e apenas quando houve rodadas.

**Desenho da árvore (SVG):**

- As folhas (espécies) são desenhadas como círculos verdes e recebem o nome da espécie; os nós internos são círculos azuis. O desenho é esquemático: **o comprimento dos ramos não é usado como escala de distância visual**. Comprimentos de ramo e suportes aparecem nos tooltips e nos dados/JSON. Não há eixo de comprimento nem escala.
- As folhas são distribuídas horizontalmente e os nomes são inclinados; em árvores com muitas espécies o desenho pode ficar largo e a área tem rolagem. Não há botão de exportar a imagem em PNG/SVG.
- Passar o mouse sobre uma folha mostra o nome da espécie e, se existir, o comprimento do ramo (`ramo x.xxxx`).
- Passar o mouse sobre um nó interno mostra o comprimento do ramo, o suporte (quando existir), a rodada e o score ± desvio (no modo fusão) e os nomes dos filhos.
- Os rótulos de suporte aparecem ao lado dos nós internos (com 2 casas decimais); o tooltip traz o valor com 4 casas. Suportes existem nos modelos A/B (MCMC e bootstrap ML); a fusão não tem suportes.
- Nos ramos, até três transições são desenhadas no formato `h<homólogo>:<de>→<para>`; se houver mais, aparece `+N`. O tooltip de cada rótulo mostra as frases completas dos estados de origem e destino, quando disponíveis.
- O conteúdo do tooltip de um nó interno com suporte é a probabilidade/frequência do clado, não um valor de bootstrapping clássico de sítios (veja 9.4).

**Bloco "Transições por ramo (parsimônia de Fitch/Sankoff)":**

- A tabela tem as colunas **Ramo (→)**, **Homólogo**, **Transição** e **Transição morfológica**. Cada linha é uma mudança de estado inferida em um ramo; "Ramo (→)" é o rótulo do nó filho que recebe a transição; "Transição" mostra `<de>→<para>`; "Transição morfológica" mostra as frases dos estados de origem e destino.
- A anotação usa parsimônia de Sankoff/Fitch com custo 1 para qualquer mudança de estado (caracteres **não ordenados**). Células `0|1` são tratadas como conjunto de estados permitidos (polimorfismo); espécies sem estado para um homólogo são tratadas como dado faltante (wildcard). A relação `ordered`/`continuous` dos metadados **não** altera a anotação de parsimônia; ela é usada nos modelos A/B.
- Se não houver transições, a tabela mostra `Sem transições anotadas (dados de estado ausentes ou nenhum passo).`.
- O número de passos de parsimônia é uma anotação/validação da árvore, não o critério que gerou a topologia nos modelos A/B, e não é usado para escolher a fusão.

**Bloco "Detalhes da busca e do modelo" (A/B):**

- Mostra um JSON resumido com `model`, `search`, `log_likelihood`, `n_characters`, `search_stats`, `geometry`, `approximated_characters`. Em `geometry` entram a dimensão, a política de normas, a dimensão das features, o número de sujeitos e homólogos e o mapa de relações de todos os homólogos do catálogo.
- Em seguida, quando existe, mostra a tabela **Suporte de clados**, com o nome dos táxons do clado e a probabilidade/frequência. A tela mostra no máximo os 60 primeiros clados; o JSON baixado contém a lista completa em `result.support`, quando houver.
- Os clados são ordenados por suporte decrescente. A tabela não aparece se não houver suporte (por exemplo, ML sem bootstrap).
- No modo fusão, esse bloco fica oculto.

**Cartão "Fusões selecionadas" (somente fusão):**

- A tabela tem as colunas **Rodada**, **Tripla**, **Novo nó**, **Score (média)**, **Desvio**, **Geo**, **Ordinal** e **Sobreposição**. A tripla é mostrada com os nomes das espécies/clusters; o novo nó recebe um id (`#29`, `#30`, ...).
- `Score` é a média (expectativa) do escore da tripla considerando a distribuição dos estados; `Desvio` é o desvio-padrão correspondente; `Geo` e `Ordinal` são os componentes; `Sobreposição` é o overlap entre os suportes dos componentes. Entradas com estados determinísticos têm desvio zero. O JSON `result.history` contém também as variâncias e os desvios de `geo` e `ordinal` (`geo_std`, `ordinal_std` etc.).
- O cartão fica oculto nos modelos A/B (o histórico de fusões não se aplica) e também quando a fusão não executou nenhuma rodada.

### 5.5 Aba "Logs da reconstrução"

A aba mostra, em texto pré-formatado, os registros gerados pelo backend para a última execução. Eles são produzidos ao final da análise e exibidos de uma vez; **não há transmissão em tempo real** nem streaming durante o cálculo. O conteúdo e o formato das linhas são detalhados na seção 8.

- Se não houver logs, aparece `Sem logs de reconstrução para esta execução.` (não é esperado em execuções normais das rotas implementadas).
- Os logs fazem parte do JSON baixado na chave `logs`.
- Eles são a melhor forma de verificar quais parâmetros foram efetivamente usados (passos, burn-in, relações, número de caracteres etc.).

### 5.6 Aba "Time-lapse (5 s)"

A aba mostra a construção da árvore quadro a quadro, usando imagens SVG geradas a partir de instantâneos salvos durante a busca. A reprodução:

- **começa automaticamente ao abrir a aba**, se houver quadros, e avança **um quadro a cada 5 segundos**;
- **para no último quadro**;
- pode ser pausada/retomada com **Reproduzir/Pausar** e reiniciada com **Reiniciar**;
- é interrompida ao sair da aba; ao voltar, se a reprodução tinha terminado, ela recomeça do primeiro quadro; se estava pausada no meio, a aba volta a reproduzir a partir do quadro em que parou (o botão passa a mostrar **Pausar**);
- mostra uma legenda `Quadro i/N — <rótulo>` e, nos quadros de modelos A/B, o valor de `logL` com 2 casas; o quadro final recebe o sufixo `final`.

O conteúdo dos quadros e o comportamento exato dos botões estão na seção 8.2. O time-lapse é uma **reprodução de quadros salvos**, não uma animação em tempo real do cálculo.

### 5.7 Comportamento do botão "Gerar árvore" e mensagens de status

- Se nenhum arquivo foi selecionado, o status mostra `Escolha um arquivo CSV.` em vermelho e nada é enviado.
- Durante a requisição, o botão **Gerar árvore** fica desabilitado e o status mostra `Lendo o arquivo e executando a inferência…`.
- Em caso de erro de dados ou de validação, o status mostra `Erro: <tipo>: <mensagem>` em vermelho e o botão é reabilitado. Se já havia resultados de uma execução anterior, **eles continuam visíveis**; confie no status e/ou nos novos logs para não confundir resultados antigos com uma execução que falhou.
- Em caso de sucesso, os resultados anteriores são substituídos, o seletor de árvore volta para `Melhor árvore`, o seletor de raiz é repopulado e a aba **Árvore** é aberta. O status final:
  - fusão: `Concluído: N rodada(s) de fusão.`
  - A/B: `Concluído: <modelo abreviado>, <busca abreviada> — log-likelihood <valor>.`
- Não há botão de reset das opções para os padrões. Para limpar os resultados e começar de novo, recarregue a página no navegador; os arquivos escolhidos precisam ser selecionados novamente e, dependendo do navegador, alguns valores digitados podem ser preservados — confira e ajuste o formulário.
- Recarregar a página ou fechar o navegador **não** encerra o servidor local; use **Encerrar** na janela do FILO MAID para isso. Recarregar perde o resultado em tela; baixe o JSON antes se quiser guardá-lo.

## 6. Formatos de dados e metadados

### 6.1 Visão geral dos formatos aceitos

O aplicativo aceita dois formatos de CSV e decide qual usar pelo cabeçalho:

| Uso | Formato | Cabeçalho mínimo | Observações |
|---|---|---|---|
| Modelos A/B e fusão legada | **Matriz** | primeira coluna com a espécie; demais colunas com ids inteiros de homólogos | Os estados vêm nas células; textos de estado vêm do dicionário embutido |
| Fusão legada | **Longo** | `species,homologue,phrase` | `weight` é opcional; `state`, `subject`, `predicate` e `note` são ignorados nessa rota |
| Modelos A/B | **Longo** | `species,homologue,state,phrase` | `state` é obrigatório; `subject`, `predicate` e `weight` são opcionais; `phrase` é a descrição textual do estado |

**Como o formato é detectado.** Na fusão legada, o arquivo é tratado como **longo** se o cabeçalho contiver `species`, `homologue` e `phrase` (sem diferenciar maiúsculas de minúsculas); caso contrário, a primeira coluna é a espécie e as demais devem ser ids inteiros de homólogos (**matriz**). Nos modelos A/B, um arquivo com `species`, `homologue` e `state` ou `phrase` é tratado como longo, mas a coluna `state` é obrigatória: um CSV longo sem `state` gera erro nos modelos A/B, enquanto um CSV longo com `state` funciona também na fusão. Recomenda-se usar sempre o cabeçalho completo do formato longo (`species,homologue,state,subject,predicate,phrase,note`).

> **Codificação.** Grave seus CSVs em **UTF-8 sem BOM**. O arquivo é lido como texto UTF-8 pelo navegador. Um BOM no início do arquivo pode fazer o nome da primeira coluna não ser reconhecido, e caracteres acentuados em codificação diferente de UTF-8 podem aparecer trocados nas descrições. Os arquivos entregues estão em UTF-8 sem BOM.

> **Evite duplicar espécies na matriz.** Não há verificação de nomes de espécies repetidos. Duas linhas com o mesmo nome são tratadas como dois táxons diferentes. Use nomes únicos.

> **Ordem das espécies importa para reprodução.** Os ids internos das espécies seguem a ordem de primeira aparição no CSV (ou a ordem das linhas da matriz). Se você reordenar as linhas e mantiver a mesma `seed`, a busca estocástica pode produzir um resultado diferente. Para reproduzir uma execução, mantenha o mesmo arquivo, a mesma ordem, a mesma `seed` e as mesmas opções.

### 6.2 Formato matriz

No formato matriz, a primeira linha é o cabeçalho; a primeira coluna contém os nomes das espécies e as demais colunas contêm ids de homólogos. Cada linha de dados é uma espécie; cada célula é o estado observado naquela espécie para aquele homólogo.

Trecho real de `homologos_matriz_presenca.csv` (recorte com apenas cinco das 78 colunas de homólogos; as linhas e valores são os do arquivo):

```csv
species,1,3,5,13,54
Alligator mississipiensis,1,0,0,2,2
Crocodylus niloticus,1,0,0,0,2
Eogavialis africanum,,0,,,
Gavialis gangeticus,1,1,1,1,2
```

Regras e células especiais:

| Elemento | Significado |
|---|---|
| `0`, `1`, `2` | Estado observado. Na matriz de referência, o dicionário embutido tem estados 0/1/2 somente para os homólogos que possuem três estados; para os demais, apenas 0 e 1 existem |
| Célula vazia | Componente ausente para aquela espécie. Equivalentes aceitos: `NA`, `nan`, `none`, `?`, `-`, `ausente` (sem diferenciar maiúsculas/minúsculas) |
| Dois estados na mesma célula, separados por barra vertical | Polimorfismo: a espécie apresenta os dois estados. O caractere de separação é a barra vertical. O parser também aceita vírgula, mas nesse caso a célula precisa estar entre aspas no CSV |
| Cabeçalho de homólogo não inteiro | Erro de cabeçalho; use ids inteiros |
| Nome de espécie com vírgula ou aspas | É preciso usar as regras de aspas do CSV. Nos dados reais, `"""Aktiogavialis"" puertoricensis"` corresponde ao nome `"Aktiogavialis" puertoricensis` |
| Estado sem frase no dicionário | Erro: o estado precisa existir no dicionário embutido |

**Dicionário de frases embutido.** A matriz não traz textos; para cada par (homólogo, estado) observado, o backend busca a frase no dicionário embutido, que é uma cópia de `homologos_frases_para_embedding.csv` dentro do executável. Esse dicionário tem 169 pares (homólogo, estado) e cobre os 78 homólogos de referência. Consequências práticas:

- Você **não pode** acrescentar um estado novo (por exemplo, estado `3`) ou um homólogo novo (id 79) apenas editando a matriz; o dicionário embutido não os tem. Para dados novos, use o formato longo, que traz `state`, `phrase`, `subject` e `predicate` no próprio arquivo.
- Editar o arquivo `dados/homologos_frases_para_embedding.csv` na pasta extraída **não** altera o dicionário embutido que a rota da matriz usa. A cópia externa serve para consulta e como ponto de partida para você montar um CSV longo. Para usar frases diferentes, envie um CSV longo com a coluna `phrase`.
- A rota da matriz usa o catálogo completo embutido, com os 78 homólogos, para ajustar o encoder. Por isso, o resumo dos modelos A/B mostra `Homólogos (H) = 78` mesmo que sua matriz use apenas um subconjunto de colunas. Os caracteres efetivamente usados na verossimilhança aparecem em `Caracteres usados`.

**Polimorfismo na matriz.** Células com dois estados são tratadas como uma distribuição igualitária (peso 1/2 para cada estado) nos modelos A/B. Na fusão legada, o padrão `distribution` também usa uma distribuição discreta com pesos iguais; as opções `mean`, `missing` e `error` mudam esse comportamento (veja 6.5 e 7.6). Nos dados de referência, as duas células com essa condição são:

| Espécie | Homólogo | Célula |
|---|---:|---|
| `"Gryposuchus croizati"` | 25 | estados 0 e 1 |
| `"Eothoracosaurus" mississippiensis` | 60 | estados 0 e 1 |

O arquivo longo correspondente traz duas linhas para cada um desses componentes, com estados 0 e 1; por isso ele tem 1.433 linhas (1.431 componentes + 2 estados extras).

> **Diferença entre as rotas em linhas sem nenhum estado.** Nos modelos A/B, toda linha de espécie com nome é incluída como táxon, mesmo que não tenha nenhuma observação (ela entra com dados faltantes). Na fusão legada, uma espécie sem nenhum estado não gera registro e, portanto, não aparece na árvore. Se você montar uma matriz nova, preencha ao menos uma célula por espécie para evitar diferença entre as rotas.

**Peso na matriz.** Não há coluna de peso. Cada estado observado em uma célula polimórfica recebe peso igual (1/número de estados).

**Limite de dimensão.** Cada homólogo pode ter no máximo `dim` estados diferentes no catálogo usado pelo encoder; se você usar `embed_dim` menor que o número de estados de algum homólogo, a execução falha com erro de dimensão insuficiente. O mínimo da interface é 4 e os dados de referência têm no máximo 3 estados por homólogo.

### 6.3 Formato longo

O formato longo lista observações uma por linha. O cabeçalho do arquivo entregue é:

```csv
species,homologue,state,subject,predicate,phrase,note
```

Trecho real com três linhas do homólogo 13 (são linhas do arquivo; as linhas exibidas aqui não são consecutivas no arquivo original):

```csv
Alligator mississipiensis,13,2,"Osteoderms, quantity of dorsal osteoderms for line",eight dorsal osteoderms per line,"Osteoderms, quantity of dorsal osteoderms for line — eight dorsal osteoderms per line",
Crocodylus niloticus,13,0,"Osteoderms, quantity of dorsal osteoderms for line",six dorsal osteoderms per line,"Osteoderms, quantity of dorsal osteoderms for line — six dorsal osteoderms per line",
Gavialis gangeticus,13,1,"Osteoderms, quantity of dorsal osteoderms for line",four dorsal osteoderms per line,"Osteoderms, quantity of dorsal osteoderms for line — four dorsal osteoderms per line",
```

| Coluna | Obrigatória? | Uso |
|---|---|---|
| `species` | Sim | Nome da espécie. Linhas com o mesmo nome pertencem à mesma espécie |
| `homologue` | Sim | Id inteiro do homólogo |
| `state` | **Sim nos modelos A/B**; ignorada na fusão | Estado observado, por exemplo `0`, `1`, `2`. Pode conter vários estados separados por barra vertical em uma linha |
| `phrase` | Sim para a fusão; recomendada para A/B | Descrição textual do estado. É o texto usado nos embeddings/encoder |
| `subject` | Opcional (A/B) | Estrutura anatômica/sujeito que agrupa homólogos no encoder geométrico |
| `predicate` | Opcional (A/B) | Predicado que descreve o estado; compõe a geometria textual |
| `weight` | Opcional | Peso numérico da observação; deve ser finito e maior que zero. O arquivo entregue **não** tem essa coluna |
| `note` | Opcional | Texto de documentação. **Não é lido** pelo aplicativo |

**Leitura pela fusão legada.** A fusão usa `species`, `homologue` e `phrase`; a coluna `weight`, se existir, entra como peso do registro. As colunas `state`, `subject`, `predicate` e `note` são ignoradas nessa rota. Várias linhas para a mesma (espécie, homólogo) são polimorfismo e dependem da opção **polimorfismo** (padrão `distribution`). O agrupamento de pesos por frase, dentro de um mesmo componente, soma os pesos de linhas com a mesma frase.

**Leitura pelos modelos A/B.** `state` é obrigatório; o backend acumula pesos por estado dentro de cada (espécie, homólogo), normaliza os pesos do componente e usa essa distribuição na verossimilhança. `subject`, `predicate` e `phrase` formam o catálogo de textos dos estados. `weight` é opcional e multiplica a contribuição de cada linha; sem ele, o peso é 1. O backend não usa `note`.

**Estado em uma única linha.** Uma linha com `state` contendo dois estados separados por barra vertical é dividida em dois estados, cada um com o peso informado; depois os pesos são normalizados por componente. A forma mais comum no arquivo entregue, porém, é uma linha por estado, como no exemplo do h13.

**Catálogo de um texto por estado.** Nos modelos A/B, `subject`, `predicate` e `phrase` são indexados por (homólogo, estado), não por espécie. Se o mesmo par (homólogo, estado) aparecer em várias linhas com o mesmo texto (é o caso do arquivo entregue), esse texto é usado para todas as espécies. Se você escrever textos diferentes para o mesmo estado em espécies diferentes, **prevalece o último lido** no arquivo, e a geometria do estado será a mesma para todas as espécies. Mantenha a mesma frase para o mesmo par (homólogo, estado).

**Fallback de subject/predicate.** Se `subject` e `predicate` estiverem vazios e a frase contiver o separador ` — ` (espaço, travessão, espaço), o backend separa a frase em sujeito e predicado. Se não houver `predicate`, usa a frase como predicado. Para obter a geometria pretendida, forneça `subject` e `predicate` explicitamente (o arquivo entregue já os traz).

**Peso.** Exemplos de uso: dar mais peso a uma observação bem documentada ou reduzir o peso de uma observação duvidosa. O valor deve ser finito e > 0; valor ausente ou vazio equivale a 1. Peso zero ou negativo gera erro na fusão; nos modelos A/B, os pesos são somados por estado e normalizados, e entradas com peso não positivo são descartadas na montagem do dataset. A coluna `weight` é opcional e pode ser omitida por completo.

**Comparação com a matriz.** Nos dados de referência, a matriz e o CSV longo representam exatamente as mesmas observações (mesmas espécies, mesmos estados por componente) e produzem os mesmos resultados com os mesmos parâmetros. O CSV longo tem a vantagem de trazer os textos e permitir estados/homólogos novos; a matriz é mais compacta, mas depende do dicionário embutido.

> **Erro comum:** usar o CSV longo entregue nos modelos A/B não é problema, pois ele tem `state`. Já um CSV longo seu com apenas `species,homologue,phrase` (sem `state`) funciona na fusão, mas nos modelos A/B gera `ValueError: modelos A/B exigem CSV longo com coluna state (ou use a matriz)`. Para usar A/B, acrescente a coluna `state`.

### 6.4 Metadados de relação dos estados (modelos A/B)

Os modelos A/B precisam saber como os estados de cada homólogo se relacionam geometricamente. O arquivo de metadados é um CSV com as colunas:

```csv
homologue,relation,states
```

- `homologue`: id inteiro do homólogo. Não pode aparecer repetido.
- `relation`: `exclusive`, `ordered` ou `continuous`. O backend também aceita aliases em português/inglês, sem diferenciar maiúsculas/minúsculas:
  - `exclusive`: `exclusive`, `exclusivo`, `discrete`, `discreto`, `unordered`, `nominal`;
  - `ordered`: `ordered`, `ordinal`, `ordenado`;
  - `continuous`: `continuous`, `continuo`, `contínuo`, `quantitative`, `quantitativo`.
- `states`: ordem dos estados, separada por barra vertical (o parser também aceita `;` ou `,`, mas a barra vertical é o padrão). O backend lê também colunas chamadas `order` ou `state_order`. Para `ordered` e `continuous`, a ordem altera a geometria e deve refletir a progressão quantitativa. Estados do catálogo que não estiverem listados são acrescentados ao final em ordem natural.

Trecho real de `homologos_relacoes_estados.csv` (linhas selecionadas, não contíguas):

```csv
homologue,relation,states
1,exclusive,0|1
5,continuous,1|0
13,ordered,1|0|2
20,ordered,0|1|2
44,continuous,1|0
54,ordered,0|1|2
78,exclusive,0|1
```

**Precedência das relações.** O backend aplica esta ordem:

1. **Arquivo enviado** no campo **Metadados de relação dos estados (opcional)**: é sempre usado, mesmo que a caixa de relações padrão esteja marcada. A caixa diz "quando nenhum arquivo for enviado". Homólogos que não aparecerem no arquivo enviado recebem a **relação padrão** escolhida no formulário.
2. **Sem arquivo enviado** e com a caixa **usar as relações padrão do projeto** marcada: o backend lê o arquivo padrão embutido (equivalente a `homologos_relacoes_estados.csv`, com os 78 homólogos e as contagens 58/3/17).
3. **Sem arquivo e com a caixa desmarcada**: todos os homólogos recebem a **relação padrão** escolhida no campo correspondente (`exclusive` por padrão).

> **Muito importante ao editar metadados.** Envie sempre o arquivo **completo** (os 78 homólogos) ou pelo menos com todas as linhas cujo comportamento você quer preservar. Se enviar um arquivo contendo apenas a linha `1,continuous,0|1`, os outros 77 homólogos não serão encontrados e cairão na relação padrão (`exclusive`, por default) — o que muita gente não espera. Editar o arquivo original e enviá-lo inteiro evita esse problema. Além disso, editar `dados/homologos_relacoes_estados.csv` e **não** enviá-lo não muda nada no app: o padrão usado é a cópia embutida no executável.

**Exemplo verificado: mudar a relação do homólogo 1 de `exclusive` para `continuous`.**

1. Abra o arquivo `homologos_relacoes_estados.csv` em um editor de texto (UTF-8 sem BOM).
2. Localize a linha:

```csv
1,exclusive,0|1
```

3. Troque-a por:

```csv
1,continuous,0|1
```

4. Salve o arquivo completo e envie-o no campo **Metadados de relação dos estados (opcional)**. (Você pode manter a caixa de relações padrão marcada; o arquivo enviado tem precedência.)
5. Escolha um método A/B e execute. A linha de geometria dos logs deve mudar de:

```text
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=17, exclusive=58, ordered=3
```

para:

```text
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=18, exclusive=57, ordered=3
```

Esse resultado foi observado numa execução de teste com o homólogo 1 alterado. A mudança altera a geometria do h1 (o estado 0 e o estado 1 passam de direções ortogonais para os dois vértices de um simplex de dois estados) e pode alterar a verossimilhança e a árvore; para comparar de forma válida, mantenha os demais parâmetros, o mesmo arquivo de dados e a mesma `seed`.

**Relações no arquivo padrão.**

| Relação | Quantidade | Homólogos (arquivo padrão) |
|---|---:|---|
| `exclusive` | 58 | demais ids |
| `ordered` | 3 | 13, 20 e 54 |
| `continuous` | 17 | 3, 5, 29, 30, 33, 35, 39, 40, 44, 50, 60, 61, 64, 65, 67, 74 e 77 |
| **Total** | **78** | — |

Os 13 homólogos com três estados são 13, 19, 20, 23, 27, 41, 46, 54, 55, 56, 59, 63 e 68. Desses, os `ordered` são apenas 13, 20 e 54; os demais são `exclusive`. O arquivo `homologos_relacoes_estados_NOTES.md` explica cada escolha e lista ambiguidades (por exemplo, a fronteira interpretativa entre `ordered` e `continuous`). Ele não é lido pelo app, mas é a referência para justificar seus metadados.

**Significado geométrico (resumo; detalhes em 7.1):**

| Relação | Geometria dos estados | Uso típico |
|---|---|---|
| `exclusive` | Direções ortogonais (eixos independentes) | Alternativas qualitativas, sem eixo quantitativo monotônico |
| `continuous` | Vértices de um simplex regular; distância máxima entre todos os pares | Dimensões quantitativas contínuas; estados como limiares/classe de uma mesma quantidade |
| `ordered` | Posições igualmente espaçadas em uma reta, extremos opostos | Caracteres merísticos/ordinais discretos com progressão monotônica |

> A relação só tem efeito nos modelos A/B. A fusão legada ignora o arquivo de metadados e a relação padrão (essas opções nem aparecem quando o método é fusão). A anotação de parsimônia da aba Árvore também usa caracteres não ordenados, independentemente da relação escolhida.

### 6.5 Dados ausentes, polimorfismo e pesos

Este quadro resume o comportamento das duas rotas:

| Situação na entrada | Fusão legada | Modelos A/B |
|---|---|---|
| Componente ausente (célula vazia ou sem linha) | Máscara 0; política `available` ou `penalize` | Dado faltante para aquela espécie naquele homólogo; sem penalidade própria |
| Componente com dois estados (na célula ou em duas linhas) | Depende da opção **polimorfismo**: `distribution` (padrão), `mean`, `missing` ou `error` | Distribuição de estados com pesos; pesos normalizados por componente |
| Linha com `state` contendo dois estados | Não se aplica à fusão (a coluna `state` é ignorada) | Os dois estados recebem o peso da linha; depois normalização |
| Coluna `weight` | Peso do registro/frase; valores da mesma frase no mesmo componente são somados | Peso do estado; valores do mesmo estado no mesmo componente são somados; normalização por componente |
| Homólogo constante (um único estado observado) | Continua fazendo parte dos embeddings e dos escores geométricos | Omitido da verossimilhança; não conta em `Caracteres usados` |
| Homólogo observado em menos de duas espécies | Pode fazer parte se os critérios de triplas permitirem | Omitido da verossimilhança |
| Homólogo sem nenhum estado com variação observada | Sem efeito especial na fusão | Omitido; se nenhum homólogo restar, a execução falha |

**Fusão legada — opções de polimorfismo:**

- `distribution` (padrão): guarda uma distribuição discreta de estados (vetores + pesos) e usa o **escore esperado**; a incerteza é propagada na fusão. É a opção mais informativa.
- `mean`: usa um vetor médio (ponderado) dos estados como valor intermediário; simplifica, mas perde a incerteza.
- `missing`: descarta o componente polimórfico.
- `error`: interrompe com erro se houver mais de uma frase para o mesmo (espécie, homólogo). Mensagem típica: `ValueError: componente polimorfico (especie, hid); use polymorphism='mean', 'missing' ou 'distribution'`.

**Modelos A/B.** Não há seletor de política de polimorfismo na interface; o backend usa sempre o tratamento por distribuição/pesos. No JSON dos modelos A/B, o campo `input.polymorphism` aparece como `distribution`. As folhas polimórficas usam os pesos normalizados; no modelo A, isso entra diretamente nas matrizes de folha; no modelo B, as combinações de estados são enumeradas até `max_state_combinations`.

**Filtro dos caracteres nos modelos A/B.** Um homólogo entra na verossimilhança se tiver observações em pelo menos duas espécies e pelo menos dois estados distintos observados. Caso contrário, é omitido silenciosamente (não é erro, desde que sobre algum caractere). Se **nenhum** homólogo passar no filtro, o backend responde com `nenhum homologo variavel com estados observados suficiente para os modelos A/B`. Com os dados de referência, os 78 homólogos passam e `Caracteres usados` é 78.

**Aproximações no modelo B.** Se o número total de combinações de estados polimórficos de um homólogo exceder `max_state_combinations`, o modelo usa o vetor médio para os componentes polimórficos e registra o id do homólogo em `approximated_characters` (visível em **Detalhes da busca e do modelo** e no JSON). Homólogos cujos vetores de estado não têm variação afim (posto zero) também são registrados nessa lista. Com os dados de referência, `approximated_characters` ficou vazio nas execuções de teste.

### 6.6 Regras de validação e erros de dados mais comuns

| Regra | Consequência se violada |
|---|---|
| O CSV não pode estar vazio | Erro `CSV vazio` |
| Matriz: pelo menos uma coluna de homólogo além da coluna de espécie | Erro `matriz deve ter uma coluna de especie e colunas de homologos` |
| Matriz: cabeçalho de homólogo inteiro | Erro `cabecalho de homologo invalido: '<valor>' (use inteiros)` |
| Matriz: todo estado usado tem frase no dicionário/catálogo embutido | Erro `estados sem frase no dicionario embutido: ...` (fusão) ou `estados sem frase no catalogo embutido: ...` (A/B) |
| Matriz: ao menos um componente presente | Erro `a matriz nao produziu nenhum componente presente` |
| Fusão: colunas `species`, `homologue`, `phrase` presentes | Sem `phrase`, o arquivo é interpretado como matriz |
| Longo A/B: coluna `state` | Erro `modelos A/B exigem CSV longo com coluna state (ou use a matriz)` |
| Longo: ao menos uma linha válida | Erro `CSV longo sem registros validos` |
| Metadados: colunas `homologue` e `relation` | Erro `metadados devem ter colunas homologue e relation` |
| Metadados: cada linha com os dois campos | Erro `linha de metadados sem homologue ou relation` |
| Metadados: homólogo não repetido | Erro `homologo repetido nos metadados: <id>` |
| Metadados: relação válida | Erro `relacao de estado invalida: '<valor>'; use exclusive, ordered ou continuous` |
| Metadados: `states` pode listar apenas os estados que existem no catálogo | Estados extras listados são ignorados; a geometria usa apenas os estados presentes no catálogo |
| Relação padrão escolhida se não houver arquivo | Deve ser uma das três relações |
| Configuração: `min_pair_shared` não pode exceder `min_shared` | Erro `min_pair_shared nao pode exceder min_shared: ...` |
| Dimensão do embedding suficiente para o número de estados | Erro `dimensao <d> insuficiente para <k> estados com relacao <relacao>; use dim >= numero de estados` |
| Política de normas: `semantic` ou `uniform` | Erro se outro valor (a interface só oferece os dois) |
| Backend: `auto`, `numpy` ou `numba` | Nesta alpha sem Numba, `auto` usa NumPy; `numba` explícito falha (veja 11) |
| `max_state_combinations` >= 1 | Erro de validação se menor |
| Peso: finito e > 0 | Erro `peso do registro deve ser finito e > 0` |

Os erros de dados são devolvidos ao navegador e exibidos no status com o prefixo `Erro:`. As mensagens exatas de alguns casos são mostradas na seção 11.

## 7. Modelos, buscas e parâmetros

Esta seção explica o que cada opção faz. Os valores padrão atuais da interface estão consolidados em 7.7.

### 7.1 Como o encoder geométrico transforma texto em vetores (modelos A/B)

O encoder é próprio, implementado em NumPy, e é ajustado uma vez por execução. Não é uma rede neural nem um transformer. O processo é:

1. **Features textuais com hash.** Os textos de sujeitos e predicados são convertidos em tokens: palavras (em minúsculas, com letras/números) e n-gramas de caracteres de tamanho 3, 4 e 5. Cada token é resumido por um hash determinístico (BLAKE2b) em uma posição de um vetor de dimensão `geometry_feature_dim` (padrão 512), com sinal positivo ou negativo.
2. **IDF.** É calculada a frequência documental dos tokens no corpus de textos únicos de sujeitos e predicados do catálogo; cada feature é multiplicada pelo IDF correspondente. Cada linha de features é então normalizada para norma 1.
3. **SVD.** Uma SVD econômica projeta as features em um espaço de dimensão `embed_dim` (padrão 128). O resultado é um vetor denso por texto. Na prática, se `geometry_feature_dim` for menor que `embed_dim`, o encoder usa internamente o máximo dos dois.
4. **Agrupamento por sujeito anatômico.** Homólogos que compartilham o mesmo `subject` formam um grupo e compartilham uma rotação ortonormal, ajustada por SVD da matriz de covariância cruzada entre a geometria canônica e as projeções textuais centradas. Homólogos com sujeitos diferentes têm grupos separados. No arquivo de referência há **78 sujeitos para 78 homólogos** (cada homólogo tem seu próprio sujeito), então não há compartilhamento entre homólogos diferentes nesse conjunto.
5. **Geometria canônica por relação.** Para cada homólogo com `k` estados, o encoder cria `k` vetores-alvo na dimensão `embed_dim`: `exclusive` usa eixos ortonormais (a matriz identidade de tamanho k); `continuous` usa os vértices de um simplex regular centrado, com todos os pares à mesma distância e normas unitárias; `ordered` usa posições igualmente espaçadas em uma reta, de -1 a 1, com os extremos em posições opostas. A tabela de 6.4 resume o significado.
6. **Âncora e magnitudes.** O texto do sujeito gera um vetor-âncora, normalizado para norma 1 e somado a todos os estados do grupo. As magnitudes dos deslocamentos dependem da política de normas:
   - `uniform`: escala 1 para todos os estados (geometria pura);
   - `semantic`: a escala de cada estado é derivada da norma do embedding textual do predicado, relativamente à mediana global das normas dos predicados, com recorte entre 0,5 e 2,0. Para `continuous`, usa-se uma escala comum ao homólogo (para preservar a equidistância dos vértices); para `exclusive`, cada estado pode ter sua escala semântica, preservando a ortogonalidade das direções. O vetor final é `âncora + alvo × escala`.

**O que isso implica:**

- A geometria é **rígida**: as relações entre estados de um homólogo são impostas (ortogonalidade, simplex ou reta), não aprendidas livremente dos dados. A redação das frases influencia a **orientação** do bloco vetorial (via rotação do grupo), a **âncora** do sujeito e, na política `semantic`, as **magnitudes**. Ela não cria novas direções além das impostas pela relação. Mesmo na política `uniform`, a orientação e a âncora continuam sendo derivadas do texto.
- Em `exclusive`, as direções dos estados são ortogonais; com normas uniformes, todos os estados ficam à mesma distância entre si. Com normas semânticas por estado, os ângulos entre as direções continuam ortogonais, mas as distâncias podem variar com as magnitudes.
- Em `continuous`, os estados formam um simplex regular e a escala semântica é comum ao homólogo; por isso todos os pares ficam equidistantes na geometria canônica.
- Em `ordered`, a disposição é uma reta com intervalos iguais. Para um número ímpar de estados, o estado central tem deslocamento zero (fica igual à âncora) e os extremos ficam em lados opostos. As magnitudes semânticas por estado podem alterar as distâncias observadas.
- Para caracteres binários (dois estados), a geometria é essencialmente uma **reparametrização** dos estados 0/1: duas direções fixas, cuja distância é determinada pela relação e pela escala. O texto afeta principalmente orientação, âncora e magnitude. O ganho da geometria aparece em caracteres com três ou mais estados e na forma como as descrições se agrupam.
- A âncora do sujeito é comum a todos os estados daquele homólogo e se cancela nas diferenças entre estados usadas pelas verossimilhanças; ela organiza o bloco vetorial, mas não funciona como um carácter filogenético adicional.
- Ajustar `embed_dim`, `geometry_feature_dim`, a política de normas ou os metadados de relação muda a geometria e, portanto, a verossimilhança. Valores de log-verossimilhança de execuções com essas opções diferentes **não são diretamente comparáveis** como se fossem o mesmo modelo.

> **Limite de dimensão.** Para cada homólogo, `embed_dim` deve ser maior ou igual ao número de estados `k` daquele homólogo. Com os dados de referência, `k` é 2 ou 3; o mínimo da interface (4) atende. Para dados com mais estados, aumente `embed_dim` antes de executar.

### 7.2 Modelo A — CTMC

O modelo A trata cada homólogo como um carácter discreto que evolui por um processo de substituição contínuo no tempo (CTMC, *continuous-time Markov chain*) ao longo dos ramos da árvore. Para um homólogo com `k` estados e vetores de estado `x_s`, a matriz de taxas `Q` é montada a partir das distâncias entre embeddings:

```text
q_st = exp( -||x_s - x_t||^2 / (2 * sigma^2) )    para s != t
q_ss = - sum_{t != s} q_st
```

No kernel `gaussian` (padrão, `sigma = 1.0`), estados com embeddings próximos têm taxa maior de troca; estados distantes têm taxa menor. No kernel `uniform`, todas as taxas entre pares distintos são iguais a 1. O cálculo da verossimilhança é feito por poda de Felsenstein, com as matrizes de transição `exp(Q × comprimento_do_ramo)` obtidas por autodecomposição da matriz `Q` (em cache por comprimento de ramo).

Detalhes que importam para interpretar os resultados:

- As taxas vêm da geometria dos embeddings; não são estimadas como parâmetros livres a partir dos dados. O que a busca faz é explorar topologias e comprimentos de ramo (e, no MCMC, amostrar a posteriori com uma prior de comprimentos).
- Folhas polimórficas usam os pesos da distribuição de estados; espécies sem observação para aquele homólogo entram como dado faltante (fator 1 em todos os estados).
- A raiz é tratada como reversível/estacionária, com frequências uniformes `1/k`. Por isso a verossimilhança não depende de onde a árvore está enraizada para exibição — o seletor de outgroup é apenas visual.
- Homólogos com menos de duas espécies observadas ou com apenas um estado distinto observado são omitidos, por não carregarem sinal de topologia na verossimilhança.
- O número de caracteres usados é informado no resumo e nos logs (`Caracteres usados`, `caracteres variáveis`); com os dados de referência, 78.

**Parâmetros visíveis:** `kernel` (`gaussian`/`uniform`) e `sigma` (padrão 1,0; mínimo 0,01). `sigma` só tem efeito no kernel `gaussian`.

### 7.3 Modelo B — movimento browniano (BM) e Ornstein–Uhlenbeck (OU)

O modelo B trata os vetores de estado como traços contínuos que evoluem ao longo da árvore. Antes do cálculo, cada homólogo é projetado no espaço afim efetivamente ocupado pelos seus estados (posto menor ou igual ao número de estados menos um). Essa projeção preserva distâncias relativas e evita que dimensões idênticas em todos os estados inflem a verossimilhança gaussiana.

**BM (movimento browniano).** Escolhe-se uma espécie de referência observada e modela-se a diferença `y_i = x_i - x_ref` com covariância `V × K_T`, em que `K_T` é a matriz de covariância entre as espécies induzida pela árvore pelo movimento browniano (derivada das distâncias de patristic). A variância escalar `V` é perfilada analiticamente (concentrada) para cada homólogo; o alvo é maximizar a verossimilhança gaussiana resultante. Se houver espécies polimórficas, a espécie de referência preferida é uma espécie determinística, quando existir.

**OU (Ornstein–Uhlenbeck).** Usa-se `K_ij = exp(-alpha × d_ij)`, em que `d_ij` é a distância entre as espécies na árvore e `alpha = ou_alpha` (padrão 0,1) é configurável na interface; a média é estimada por quadrados mínimos generalizados (GLS) e a variância é perfilada, também por homólogo.

Detalhes:

- Espécies ausentes para um homólogo saem da matriz de covariância daquele homólogo. Não há imputação.
- Polimorfismo é tratado como mistura sobre os vetores dos estados, com os pesos do componente. As combinações de estados das espécies polimórficas são enumeradas até `max_state_combinations` (padrão 64). Acima disso, o modelo usa o vetor médio dos estados para os componentes polimórficos e registra o homólogo em `approximated_characters`.
- Caracteres constantes (um único estado observado) e caracteres com menos de duas espécies observadas são omitidos antes do cálculo.
- Homólogos cujos vetores de estado, após a projeção, não têm variação afim (posto zero) também são registrados em `approximated_characters`.
- `ou_alpha` só tem efeito no modelo OU. No BM, o campo aparece na interface, mas é ignorado. Use valores > 0 (a interface exige, no mínimo, 0,001).
- As verossimilhanças de BM e OU são gaussianas e dependem da dimensão e da geometria; não compare numericamente BM, OU, CTMC e fusão como se fossem a mesma escala.

**Parâmetros visíveis:** `ou_alpha` (padrão 0,1) e `max_state_combinations` (padrão 64), além de `embed_dim`, `geometry_norm_policy`, `geometry_feature_dim` e metadados de relação na seção de geometria. A escolha BM vs OU é feita no campo **método**.

### 7.4 Busca MCMC + parallel tempering

A busca MCMC explora topologias binárias não enraizadas com comprimentos de ramo. Ela é estocástica e controlada pela `seed`. O fluxo implementado:

1. Gera-se uma árvore inicial aleatória (uma para cada temperatura) com comprimentos de ramo iguais a `initial_branch_length` (padrão 0,1).
2. A cada passo, para cada cadeia, propõe-se um movimento: **NNI**, **SPR** ou uma alteração de **comprimento de ramo**. As probabilidades são dadas pelos campos **prob. NNI** e **prob. SPR**; o restante vai para comprimento de ramo. Para árvores com menos de quatro espécies, apenas o movimento de comprimento é usado.
3. As temperaturas formam uma grade geométrica entre 1,0 (cadeia fria) e `beta mínimo` (padrão 0,25), com `temperaturas` valores (padrão 2). A cadeia fria é a que tem peso 1.
4. As propostas são aceitas/rejeitadas com o critério de Metropolis-Hastings, incluindo uma prior suave sobre comprimentos de ramo (log-normal centrada em `initial_branch_length`, com desvio `branch_prior_sd`, informado no campo **desvio da prior de comprimentos**) e o fator de temperatura da cadeia. A cada `troca a cada` passos (padrão 5), tenta-se trocar estados entre pares de cadeias.
5. Após o `burn-in` (padrão 50 passos), a cadeia fria é amostrada a cada `amostra a cada` passos (padrão 5). O total de amostras é `n_samples`; com 200 passos, burn-in 50 e amostra a cada 5, são 30 amostras.
6. A árvore de maior log-verossimilhança observada na cadeia fria é a **Melhor árvore**. As amostras coletadas geram as frequências de clados (`support`) e o **Consenso de maioria**, aceitando clados com frequência maior ou igual a 0,5 (limiar fixo nesta alpha).

O `burn-in` é limitado internamente a `n_steps - 1`. O RNG usa a `seed` informada com um deslocamento interno; a mesma `seed`, os mesmos dados e as mesmas opções produzem o mesmo resultado nesta versão.

**O que observar nos logs:** cada passo registrado no trace (frequência aproximada de `n_steps/100`; com 200 passos, cerca de 100 linhas de passo) mostra a log-verossimilhança da cadeia fria. Ao final, `[MCMC] aceitação=...; trocas=...` traz a taxa de aceitação das propostas e a taxa de aceitação das trocas de temperatura; `[suporte]` informa quantos clados foram amostrados e se há consenso. Uma taxa de trocas igual a 0,000 pode ocorrer em execuções curtas ou com temperaturas pouco separadas; ela é um resultado observado da cadeia, não um erro de execução. Para uma avaliação mais robusta, aumente o número de passos e/ou repita com outras seeds e compare.

**Limitações práticas.** MCMC é uma busca/amostragem aproximada em um espaço enorme de topologias; não há garantia de ótimo global exato nem diagnóstico de convergência (ESS, R-hat) na interface. Com 200 passos e 30 amostras, o suporte e o consenso devem ser lidos como um resumo exploratório daquela cadeia, não como uma probabilidade posterior definitiva. O suporte é composto pelas amostras após o burn-in, não por réplicas independentes adicionais.

**Parâmetros visíveis:** `estratégia = MCMC`, `passos MCMC`, `burn-in`, `temperaturas`, `beta mínimo`, `troca a cada`, `amostra a cada`, `prob. NNI`, `prob. SPR`, além de `comprimento inicial dos ramos`, `branch_sigma` e `desvio da prior de comprimentos`.

### 7.5 Busca ML + simulated annealing + bootstrap

A busca por máxima verossimilhança (ML) procura uma árvore de alta verossimilhança por múltiplos reinícios e resfriamento simulado (simulated annealing). O fluxo implementado:

1. Executa-se `reinícios` (padrão 2) buscas independentes. Cada reinício começa com uma árvore aleatória (o backend não reutiliza a melhor árvore de um reinício no seguinte) com comprimentos iniciais iguais a `initial_branch_length`.
2. Em cada iteração, a temperatura decai geometricamente de `temperatura inicial` (padrão 0,5) até `temperatura final` (padrão 0,001) ao longo das `iterações por reinício` (padrão 150). Propõe-se um movimento NNI, SPR ou de comprimento de ramo; a aceitação usa o critério de Metropolis com a verossimilhança (mais a prior de ramos) e a temperatura corrente. As probabilidades NNI/SPR do ML **não** estão expostas na interface; esta versão usa 0,35 para NNI, 0,25 para SPR e 0,40 para comprimento de ramo, com o mesmo `branch_sigma` da busca.
3. Ao final das iterações, se `varreduras de ramo` > 0, cada comprimento de ramo é otimizado por busca coordenada com os fatores 0,5, 0,75, 1,25 e 2,0, repetida pelo número de varreduras (padrão 1). Aceitam-se apenas melhorias no critério (verossimilhança + prior).
4. O melhor resultado entre os reinícios é a **Melhor árvore**; `log-likelihood` e `search_stats` são reportados no resumo, nos logs e no JSON.
5. **Bootstrap opcional.** Se `bootstrap` for maior que 0, para cada réplica o backend reamostra **caracteres (homólogos)** com reposição (contagens multinomiais sobre os caracteres usados, com probabilidades iguais), roda uma busca ML sobre os dados reamostrados com `reinícios bootstrap` e `iterações bootstrap`, e usa as árvores resultantes para calcular o suporte de clados e o consenso de maioria (limiar 0,5). A melhor árvore principal não é refeita; o bootstrap é uma etapa adicional.

Detalhes importantes:

- As árvores de bootstrap individuais não são exibidas na interface nem incluídas no JSON; o resultado traz o suporte agregado e o consenso. O JSON não permite inspecionar cada réplica.
- No bootstrap, as varreduras de ramo são 0 nesta alpha (o backend não expõe esse ajuste na interface), então as árvores de bootstrap não passam pela otimização coordenada de ramos. Elas usam os mesmos parâmetros de annealing e movimentos da busca ML.
- O bootstrap reamostra **homólogos/caracteres**, não sítios de sequência, pois a unidade de dados do app é o homólogo. Isso é uma aproximação não paramétrica própria deste contexto.
- Sem bootstrap (`bootstrap = 0`, padrão), não há suporte nem consenso de maioria; o seletor **Árvore exibida** fica desabilitado. O resumo ainda mostra `Bootstrap 0`.
- O ML é uma busca heurística: não há garantia de ótimo global exato. Aumentar reinícios/iterações e usar bootstrap pode melhorar a exploração, mas aumenta o tempo de forma aproximadamente proporcional.
- Como no MCMC, a `seed` controla a busca; o mesmo conjunto de dados, parâmetros e `seed` reproduz o resultado nesta versão.

**Parâmetros visíveis:** `estratégia = ML`, `reinícios`, `iterações por reinício`, `temperatura inicial`, `temperatura final`, `varreduras de ramo`, `bootstrap (replicatas)`, `reinícios bootstrap`, `iterações bootstrap`, além de `initial_branch_length`, `branch_sigma` e `branch_prior_sd`.

### 7.6 Fusão aglomerativa (legado)

A fusão aglomerativa é o caminho mais antigo do projeto. Ela não usa verossimilhança: constrói uma hierarquia por fusões sucessivas de triplas de componentes (espécies ou clusters já formados), escolhendo a cada rodada a tripla de maior escore.

**Fluxo:**

1. As frases dos componentes são transformadas em embeddings pelo provedor de **feature hashing** (tokens em minúsculas separados por espaço, com hash e sinal; vetor normalizado). A dimensão é `embed_dim` (padrão 128). Esse provedor é determinístico e **não semântico**; é diferente do encoder geométrico dos modelos A/B.
2. Componentes polimórficos são tratados conforme a opção **polimorfismo** (padrão `distribution`).
3. Monta-se a tabela de pares com base em `min_pair_shared` e o grafo de candidatos. Triplas de componentes são elegíveis se compartilharem pelo menos `min_shared` homólogos; pares usam `min_pair_shared`.
4. Para cada tripla elegível calcula-se um escore estático `score = geo + lambda × ordinal`. `geo` é o escore geométrico da tripla (por padrão `log_volume` do volume da tripla, via soma por pares das matrizes de Gram); `ordinal` é o escore ordinal calculado após reduzir cada vetor de estado a um escalar por homólogo (`ordinal_reducer`: `pca_axis`, `centroid` ou `projection`) e pontuar os padrões ordinais (`ordinal_scorer`: `strict_fraction` ou `dominance`). `lambda` (padrão 0,5) pondera o componente ordinal.
5. As triplas ficam em uma fila de prioridade; a cada rodada retira-se a tripla válida de maior escore, funde-se as três em um novo nó (id novo) e atualiza-se o conjunto de componentes vivos e os candidatos que incluem o novo nó. O representante fundido é `centroid` (média dos observados) ou `medoid` (membro representativo); a máscara pode ser `union` (preserva cobertura) ou `intersection` (núcleo comum).
6. O processo para quando `alive < 3` (não há mais tripla possível), quando atinge `max_rounds` (se preenchido) ou quando não há candidatos (`no_candidates`).

**Escore e incerteza.** O escore de uma tripla é a expectativa sobre a distribuição de estados dos componentes; `score_std` (e os desvios de `geo` e `ordinal`) aparecem nos logs e no JSON `result.history`. Componentes determinísticos têm desvio zero. Na tabela **Fusões selecionadas** aparecem a média, o desvio e os componentes; o JSON traz também as variâncias. O escore é usado apenas para ordenar as fusões nesta rota; não é uma verossimilhança e não deve ser comparado numericamente a log-verossimilhanças dos modelos A/B.

**Opções de dados ausentes (avançadas):**

- `missing_policy = available` (padrão): usa apenas os homólogos compartilhados; ausências não penalizam.
- `missing_policy = penalize`: subtrai `missing_penalty × (1 - overlap)` do escore; `overlap` está em [0,1]. `min_overlap` descarta triplas com sobreposição abaixo do limiar; `overlap_mode` escolhe `pair_jaccard_mean` (média das Jaccards dos três pares) ou `triple_jaccard`.
- `min_shared` e `min_pair_shared` filtram a elegibilidade; com dados muito esparsos, valores altos podem resultar em `no_candidates` antes de a árvore ser completada. Os padrões são 3 e 3.
- `max_state_combinations` (64 por padrão, campo do Modelo B) também é passado ao backend da fusão; em situações com muitas combinações de estados polimórficos, o backend pode usar amostragem determinística em vez de enumeração exata. Nos dados de referência, não há excesso de combinações.

**Armazenamento e backend.** `pair_storage` (`auto`, `dense` ou `sparse`) e o orçamento de memória interno (2.048 MB, não exposto na interface) controlam a tabela de pares. `backend` (`auto`, `numpy`, `numba`) escolhe os kernels ordinais e a enumeração de triângulos; o executável desta alpha **não inclui Numba**, então `auto` cai para NumPy (`Backend: numpy` no resumo). Selecionar explicitamente `numba` nesta build gera erro (`backend='numba' solicitado, mas numba nao esta instalado`).

**Saída.** A árvore é uma hierarquia de nós com três filhos por fusão (clusters ternários), raiz no último cluster (ou uma floresta, se a busca parar antes de uma árvore única). O JSON `result` contém `history` (uma entrada por rodada, com tripla, novo id, escore, desvios, geo, ordinal, overlap e número de vivos), `alive`, `stopped`, `stats` e `config`. O webapp acrescenta a anotação de parsimônia de Fitch/Sankoff, os logs e o time-lapse.

**No pacote e nos dados de referência:** a fusão padrão executou 14 rodadas, terminou com `alive` = 1 e `stopped = alive<3`, gerou 16 quadros de time-lapse e 17 linhas de log. O resumo exibiu `Homólogos (H) = 79` (convenção descrita em 3.3), `Backend = numpy` e `Polimorfismo = distribution`. A anotação de parsimônia do resultado de referência teve 454 passos em 78 caracteres.

**Limitações da fusão.** Ela é uma heurística de agrupamento, não um modelo evolutivo; não fornece suporte de clados, consenso, bootstrap nem amostragem. A anotação de parsimônia serve como visualização/validação e não altera as fusões. O provedor de embeddings é o baseline de hashing, limitado; os metadados de relação e as opções de modelo A/B são ignorados. A topologia tem nós ternários (três filhos por fusão), o que é diferente das árvores binárias dos modelos A/B. O `stopped` informa o motivo da parada; se você limitar `max_rounds`, a árvore pode ficar incompleta.

### 7.7 Tabela consolidada dos valores padrão atuais

Os valores abaixo são os que a interface web carrega ao abrir a página. Eles foram conferidos no `frontend/index.html` e no envio de opções do `frontend/app.js`.

| Grupo | Campo (id no formulário) | Padrão | Observações |
|---|---|---:|---|
| Comum | método (`model`) | `ctmc` | A — CTMC com taxas dos embeddings |
| Comum | dimensão do embedding (`embed_dim`) | 128 | Mínimo 4, máximo 2048 na interface; deve ser ≥ número de estados por homólogo |
| Comum | `seed` | 0 | Controla as buscas estocásticas; reproduz com a mesma seed nesta versão |
| Geometria | arquivo de metadados (`relations-file`) | vazio | Opcional; se enviado, tem precedência |
| Geometria | relação padrão (`default_relation`) | `exclusive` | Usada para homólogos ausentes dos metadados ou quando não há metadados |
| Geometria | normas dos predicados (`geometry_norm_policy`) | `semantic` | Alternativa: `uniform` |
| Geometria | dimensão das features textuais (`geometry_feature_dim`) | 512 | Mínimo 16, máximo 4096 |
| Geometria | usar relações padrão (`use_default_relations`) | marcado | Só se aplica quando nenhum arquivo é enviado |
| Modelo A | kernel (`ctmc_kernel`) | `gaussian` | Alternativa: `uniform` |
| Modelo A | sigma (`ctmc_sigma`) | 1.0 | Mínimo 0.01; só afeta o kernel gaussiano |
| Modelo B | `ou_alpha` | 0.1 | Só afeta o modelo OU; mínimo 0.001 |
| Modelo B | `max_state_combinations` | 64 | Combinações exatas de polimorfismo no modelo B |
| Busca | estratégia (`search`) | `mcmc` | Alternativa: `ml` |
| Busca | comprimento inicial dos ramos (`initial_branch_length`) | 0.1 | Também é o centro da prior log-normal de ramos |
| Busca | passo de proposta de ramo (`branch_sigma`) | 0.3 | Proposta de comprimento no MCMC e no ML; padrão 0,3 |
| Busca | desvio da prior de comprimentos (`branch_prior_sd`) | 2.0 | |
| MCMC | passos (`mcmc_steps`) | 200 | |
| MCMC | burn-in (`mcmc_burnin`) | 50 | Limitado a passos - 1 pelo backend |
| MCMC | temperaturas (`mcmc_temps`) | 2 | |
| MCMC | beta mínimo (`mcmc_temp_min`) | 0.25 | |
| MCMC | troca a cada (`mcmc_swap_every`) | 5 | |
| MCMC | amostra a cada (`mcmc_sample_every`) | 5 | |
| MCMC | prob. NNI (`mcmc_nni_prob`) | 0.3 | |
| MCMC | prob. SPR (`mcmc_spr_prob`) | 0.2 | |
| ML | reinícios (`ml_restarts`) | 2 | |
| ML | iterações por reinício (`ml_iterations`) | 150 | |
| ML | temperatura inicial (`ml_temperature_start`) | 0.5 | |
| ML | temperatura final (`ml_temperature_end`) | 0.001 | |
| ML | varreduras de ramo (`ml_branch_sweeps`) | 1 | |
| ML | bootstrap — replicatas (`bootstrap_replicates`) | 0 | 0 = sem suporte/consenso |
| ML | reinícios bootstrap (`bootstrap_restarts`) | 1 | |
| ML | iterações bootstrap (`bootstrap_iterations`) | 60 | |
| Fusão | polimorfismo (`polymorphism`) | `distribution` | Alternativas: `mean`, `missing`, `error` |
| Fusão | `min_shared` | 3 | |
| Fusão | `min_pair_shared` | 3 | Não pode exceder `min_shared` |
| Fusão | máscara (`mask_policy`) | `union` | Alternativa: `intersection` |
| Fusão | fusão (`fusion`) | `centroid` | Alternativa: `medoid` |
| Fusão | redução ordinal (`ordinal_reducer`) | `pca_axis` | Alternativas: `centroid`, `projection` |
| Fusão | scorer ordinal (`ordinal_scorer`) | `strict_fraction` | Alternativa: `dominance` |
| Fusão | lambda (`lam`) | 0.5 | Peso do componente ordinal |
| Fusão | `max_rounds` | vazio | Vazio = todos os rounds possíveis |
| Fusão | backend (`backend`) | `auto` | Nesta build sem Numba, `auto` = NumPy |
| Fusão | `pair_storage` | `auto` | Alternativas: `dense`, `sparse` |
| Fusão (avançado) | `missing_policy` | `available` | Alternativa: `penalize` |
| Fusão (avançado) | `missing_penalty` | 0 | |
| Fusão (avançado) | `min_overlap` | 0 | Intervalo [0, 1] |
| Fusão (avançado) | `overlap_mode` | `pair_jaccard_mean` | Alternativa: `triple_jaccard` |

Valores internos que **não** aparecem na interface, mas afetam o comportamento nesta build:

| Item | Valor fixo/atual | Onde afeta |
|---|---|---|
| Limiar do consenso de maioria | 0.5 | MCMC e consenso de bootstrap do ML |
| Número máximo de quadros do time-lapse | 12 (parâmetro `timeline_max_frames`) | MCMC e ML; o ML pode gerar mais de 12 quadros por causa dos quadros de início/melhor local de cada reinício |
| Probabilidades NNI/SPR do ML | 0.35 / 0.25 | Busca ML; a interface não expõe esses campos |
| Varreduras de ramo no bootstrap | 0 | Árvores de bootstrap do ML |
| Iterações da redução ordinal | 10 | `pca_axis`/`centroid`/`projection` na fusão |
| Escore geométrico | `log_volume` | Fusão; `volume` existe no backend, mas não na interface |
| Transformação geométrica | `pairwise_sum` | Fusão (fixa) |
| Orçamento de memória | 2048 MB | Escolha automática da tabela de pares |
| Bloco de linhas da tabela de pares | 512 | Cálculo dos blocos na fusão |
| Limpeza da heap | 200000 | Pipeline da fusão |
| Normalização do provedor de hashing | ligada | Embeddings da fusão |
| N-gramas de caracteres no encoder | 3, 4 e 5 | Features textuais A/B |
| Custo da parsimônia | 1 (não ordenada) | Anotação de exibição (Fitch/Sankoff) da árvore |

### 7.8 Como escolher o método e a busca

| Objetivo | Caminho sugerido | Por quê |
|---|---|---|
| Explorar rapidamente uma hierarquia sem assumir um modelo evolutivo | Fusão legada | Rápida no conjunto de referência, determinística e com tabela de fusões; mas é heurística e sem suporte |
| Inferir evolução de caracteres discretos com taxas derivadas das descrições | Modelo A (CTMC) | Modela transições entre estados com quantidades derivadas dos embeddings; inclui polimorfismo e dados faltantes |
| Tratar os embeddings como traços contínuos | Modelo B (BM ou OU) | Usa verossimilhança gaussiana; OU permite retorno à média (atração) via `ou_alpha` |
| Obter uma árvore pontual com suporte por bootstrap | ML + annealing + bootstrap maior que 0 | Gera melhor árvore, suporte e consenso; aumente bootstrap e reinícios para ir além de um teste de fumaça |
| Explorar a incerteza de topologia via amostras | MCMC + PT | Gera amostras após burn-in, suporte e consenso; aumente passos para maior estabilidade |
| Teste rápido de interface | Reduza passos/iterações e deixe bootstrap em 0 | Evita esperas longas; lembre-se de que resultados com poucos passos não são conclusivos |

**Recomendações práticas de reprodução:**

- Guarde a versão do pacote (alpha 1.1), os arquivos de dados, o arquivo de metadados (se usado), todos os valores do formulário e a `seed`. Baixe o JSON de cada execução.
- Para comparar duas configurações (por exemplo, mudar uma relação), use **os mesmos** dados, ordem das linhas, demais parâmetros e `seed`. Se for buscar suporte, use mais amostras/replicatas do que o teste de fumaça.
- Não compare log-verossimilhanças entre A, B (BM/OU) e fusão, nem entre execuções com dimensões, features ou relações diferentes, como se fossem um teste formal de seleção de modelo. O app não implementa AIC/BIC nem teste de hipóteses.
- Mudar a seed muda a busca, mesmo com dados e opções idênticos; os resultados podem divergir. Isso é esperado em buscas estocásticas.
- O tempo de execução cresce com o número de espécies, de caracteres, a dimensão dos embeddings e o número de passos/reinícios/replicatas. Para os dados de referência, veja as ordens de grandeza em 4.3.

## 8. Abas “Logs da reconstrução” e “Time-lapse (5 s)”

As duas abas ficam dentro do cartão da árvore e só aparecem depois de uma execução bem-sucedida. Ambas consultam dados salvos no resultado da última execução; não são transmissões em tempo real.

### 8.1 Aba "Logs da reconstrução"

Os logs são uma lista de linhas de texto gerada pelo backend ao final da análise. A interface as exibe em fonte monoespaçada, com quebras preservadas. Os mesmos textos estão em `logs` no JSON baixado. Formato geral:

- linhas entre colchetes identificam a etapa (`[início]`, `[geometria]`, `[MCMC]`, `[ML]`, `[rodada N]`, `[fim]`, `[avaliações]`, `[busca]`, `[suporte]`, `[consenso]`);
- não há data/hora por linha; o tempo total aparece no `[fim]` da fusão;
- os logs refletem os valores efetivamente usados (por exemplo, a contagem de relações depois de aplicar o arquivo de metadados).

#### 8.1.1 Logs da fusão legada

Linhas produzidas:

| Linha | Conteúdo |
|---|---|
| `[início]` | Número de espécies, `H`, `e`, número de registros, backend e `pair_storage` **solicitados** |
| `[rodada N]` | Nomes e ids dos três componentes fundidos, id do novo nó, número de vivos, `score ± desvio`, `geo ± desvio`, `ordinal ± desvio` e `overlap` |
| `[fim]` | Rodadas, vivas, motivo de parada e tempo total em segundos |
| `[avaliações]` | Número de triplas avaliadas e o campo `evaluations_reused` (aparece como `—` nesta versão) |

Exemplo real de execução de referência com a matriz (fusão padrão):

```text
[início] 29 espécies; H=79; e=128; 1433 registro(s); backend=auto; pair_storage=auto
[rodada 1] fusão de Eogavialis africanum [id 7] + Gryposuchus sp. nov. [id 19] + Melanosuchus niger [id 22] -> nó 29 (27 vivas); score=5.3942 ± 0.0000; geo=5.3487 ± 0.0000; ordinal=0.0909 ± 0.0000; overlap=0.594
[rodada 2] fusão de Eosuchus lerichei [id 9] + Gryposuchus neogaeus [id 18] + cluster 29 [id 29] -> nó 30 (25 vivas); score=5.4058 ± 0.0000; geo=5.1558 ± 0.0000; ordinal=0.5000 ± 0.0000; overlap=0.556
...
[rodada 14] fusão de Hesperogavialis cruxenti [id 20] + cluster 40 [id 40] + cluster 41 [id 41] -> nó 42 (1 vivas); score=3.3931 ± 0.0006; geo=2.8931 ± 0.0006; ordinal=1.0000 ± 0.0000; overlap=0.368
[fim] rodadas=14; vivas=1; parada=alive<3; tempo=0.277s
[avaliações] 4804 triplas avaliadas; evaluations_reused=—
```

Leitura:

- `H=79` é a convenção de ids descrita em 3.3; `1433` é o número de registros de frase processados (não o número de espécies).
- `backend=auto` e `pair_storage=auto` são os valores **pedidos**; o backend efetivo pode ser `numpy` (este executável) e o armazenamento escolhido pode ser `dense`. O resumo da página mostra o backend efetivo em `Backend` e o JSON traz `stats.ordinal_backend` e `stats.pair_storage`.
- O `score` de cada fusão é maior no início e tende a cair quando restam clusters grandes, pois o número de homólogos compartilhados diminui. Isso não é um erro.
- `cluster N` é um nó interno formado em rodada anterior; `[id N]` é seu id.
- `[avaliações]` usa `stats.n_evaluations`; como o campo `evaluations_reused` não é preenchido nesta versão, ele é exibido como `—`.

Se a fusão for interrompida por `max_rounds` ou `no_candidates`, o motivo aparece em `parada=` e o resumo mostra o valor em `Stopped`; pode restar mais de um componente vivo (floresta).

#### 8.1.2 Logs dos modelos A/B — MCMC

Linhas produzidas:

| Linha | Conteúdo |
|---|---|
| `[início]` | Modelo (`ctmc`, `bm` ou `ou`), busca (`mcmc`), número de espécies, número de caracteres variáveis e `dim` |
| `[geometria]` | Número de homólogos, número de sujeitos e contagem por relação (por exemplo, `continuous=17, exclusive=58, ordered=3`) |
| `[MCMC] configuração` | `passos`, `burn-in`, `temperaturas` e `amostras` (o número de amostras coletadas na cadeia fria) |
| `[MCMC] passo <n>` | Log-verossimilhança da cadeia fria naquele passo; o trace é registrado aproximadamente a cada `n_steps/100` passos |
| `[MCMC] aceitação` | Taxa de aceitação das propostas e taxa de aceitação das trocas de temperatura (`trocas`) |
| `[busca]` | Melhor log-verossimilhança encontrada |
| `[suporte]` | Número de clados amostrados e se há consenso de maioria |
| `[consenso]` | Número de nós e raízes do consenso, quando existir |

Exemplo real de execução de referência (CTMC + MCMC padrão, matriz):

```text
[início] modelo=ctmc; busca=mcmc; 29 espécies; 78 caracteres variáveis; dim=128
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=17, exclusive=58, ordered=3
[MCMC] configuração: passos=200; burn-in=50; temperaturas=2; amostras=30
[MCMC] passo 0: log-verossimilhança da cadeia fria=-1578.6469
[MCMC] passo 2: log-verossimilhança da cadeia fria=-1578.6469
[MCMC] passo 4: log-verossimilhança da cadeia fria=-1575.3649
...
[MCMC] passo 196: log-verossimilhança da cadeia fria=-1237.1811
[MCMC] passo 198: log-verossimilhança da cadeia fria=-1234.7928
[MCMC] aceitação=0.675; trocas=0.000
[busca] melhor log-verossimilhança=-1234.5788
[suporte] 71 clados amostrados; consenso de maioria=sim
[consenso] 53 nós; raízes=[29]
```

Leitura:

- Com 200 passos, o trace tem passos a cada `max(1, 200 // 100) = 2`, gerando cerca de 100 linhas de passo (0, 2, 4, ..., 198). O total de linhas do exemplo foi 107.
- `[MCMC] configuração: ... amostras=30` confirma a conta: primeira amostra no passo 50 (burn-in) e depois a cada 5 passos até 195; 30 amostras.
- `[MCMC] passo 0` é a árvore inicial, cuja log-verossimilhança é baixa; a cadeia fria tende a melhorar ao longo dos passos, mas pode piorar em passos intermediários. O valor que importa para a melhor árvore é o `[busca]`.
- `aceitação` é a proporção de propostas aceitas em todas as cadeias; `trocas` é a proporção de trocas de temperatura aceitas. `trocas=0.000` pode acontecer (veja 7.4).
- `[suporte]` e `[consenso]` só existem quando há amostras de suporte; no MCMC sempre há consenso calculado a partir das amostras pós-burn-in. O resumo da página também mostra `Amostras MCMC`.

Para BM/OU, as linhas `[início]`, `[geometria]`, `[MCMC]`, `[busca]`, `[suporte]` e `[consenso]` são as mesmas, mudando o valor de `modelo`. Um teste de fumaça com 10 passos (BM e OU, 2 temperaturas) produziu, no ambiente de desenvolvimento, `[início] modelo=bm; ...` e `[início] modelo=ou; ...`, com `78 caracteres variáveis`, `dim=128` e consenso presente (duas amostras).

#### 8.1.3 Logs dos modelos A/B — ML

Linhas produzidas:

| Linha | Conteúdo |
|---|---|
| `[início]` e `[geometria]` | iguais às do MCMC, com `busca=ml` |
| `[ML] configuração` | `reinícios`, `iterações`, `varreduras de ramo` e `bootstrap` |
| `[ML] ML reinício R · início` | Log-verossimilhança da árvore inicial do reinício R |
| `[ML] ML reinício R · iteração N` | Log-verossimilhança em instantâneos de iteração (não todas as iterações) |
| `[ML] ML reinício R · melhor local` | Melhor log-verossimilhança do reinício R após as iterações/varreduras |
| `[ML] Resultado final (ML)` | Melhor log-verossimilhança global entre os reinícios |
| `[busca]`, `[suporte]`, `[consenso]` | Melhor log-verossimilhança, clados de bootstrap e consenso; sem bootstrap, `[suporte] sem amostras de bootstrap/consenso` |

Exemplo real de execução de referência (CTMC + ML padrão, sem bootstrap, matriz):

```text
[início] modelo=ctmc; busca=ml; 29 espécies; 78 caracteres variáveis; dim=128
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=17, exclusive=58, ordered=3
[ML] configuração: reinícios=2; iterações=150; varreduras de ramo=1; bootstrap=0
[ML] ML reinício 1 · início: log-verossimilhança=-1692.4306
[ML] ML reinício 1 · iteração 25: log-verossimilhança=-1493.1866
...
[ML] ML reinício 1 · melhor local: log-verossimilhança=-1096.9556
[ML] ML reinício 2 · início: log-verossimilhança=-1642.5984
...
[ML] ML reinício 2 · melhor local: log-verossimilhança=-1142.5310
[ML] Resultado final (ML): log-verossimilhança=-1096.9556
[busca] melhor log-verossimilhança=-1096.9556
[suporte] sem amostras de bootstrap/consenso
```

Quando o bootstrap é solicitado, acrescentam-se linhas de suporte/consenso. Exemplo real de ML com `bootstrap=2` (execução de referência, as linhas de reinício/interação são as mesmas do exemplo sem bootstrap):

```text
[ML] configuração: reinícios=2; iterações=150; varreduras de ramo=1; bootstrap=2
...
[busca] melhor log-verossimilhança=-1096.9556
[suporte] 52 clados amostrados; consenso de maioria=sim
[consenso] 56 nós; raízes=[29]
```

Leitura:

- O ML não registra todas as iterações; os instantâneos de iteração nos logs são os mesmos usados no time-lapse. Com 150 iterações e 2 reinícios, aparecem instantâneos a cada 25 iterações (mais início e melhor local).
- `[ML] ML reinício ... · melhor local` pode ser melhor que os instantâneos; ele inclui as varreduras de ramo.
- Com `bootstrap=0`, não há `[consenso]` e o seletor de árvore fica desabilitado. Com bootstrap maior que 0, o suporte é calculado só a partir das árvores de bootstrap, não da melhor árvore.
- O número de clados no suporte depende das réplicas; com 2 réplicas, as frequências são múltiplas de 0,5; com B réplicas, múltiplas de 1/B.
- O tempo total não é registrado nos logs de A/B; o `[fim]` com tempo existe apenas na fusão.

### 8.2 Aba "Time-lapse (5 s)"

A aba reproduz a construção da árvore usando quadros (frames) que o backend salva durante a busca. Cada quadro contém uma árvore no formato de exibição e uma legenda; quadros dos modelos A/B também possuem um valor de log-verossimilhança. O intervalo é fixo em **5 segundos** por quadro (constante do frontend). A aba mostra:

- botões **Reproduzir/Pausar** e **Reiniciar**;
- uma legenda `Quadro i/N — <rótulo>` (acrescida de `· logL <valor>` nos quadros A/B com log-verossimilhança e de `· final` no quadro final);
- o desenho SVG do quadro.

**Comportamento dos botões e da aba:**

1. Ao abrir a aba pela primeira vez depois de uma execução, o quadro 1 é desenhado e a reprodução **começa automaticamente**; o botão mostra **Pausar**. O primeiro avanço ocorre após 5 segundos.
2. **Pausar** interrompe a contagem; **Reproduzir** retoma do quadro atual. Se a reprodução já tiver chegado ao último quadro, o botão volta a mostrar **Reproduzir** e um novo clique **reinicia do quadro 1**.
3. **Reiniciar** para a reprodução atual, volta ao quadro 1 e começa a reproduzir imediatamente.
4. Ao **sair da aba**, a reprodução é interrompida. Ao voltar, se o índice estava no último quadro, ele é reiniciado no primeiro e a reprodução recomeça; se estava no meio (inclusive pausado manualmente), a reprodução continua do mesmo quadro automaticamente.
5. O **Pausar** manual não perde o quadro; a legenda continua indicando a posição. O botão **Reiniciar** funciona mesmo durante a reprodução.
6. A reprodução para no último quadro e não fica em loop. O botão muda para **Reproduzir** quando para.

**Quadros por método:**

| Método/busca | Composição dos quadros | Exemplo de referência |
|---|---|---|
| Fusão legada | Quadro inicial ("Início — componentes isolados"), **um quadro por rodada** de fusão e quadro final ("Resultado final") | 14 rodadas → 16 quadros |
| A/B — MCMC | Quadro "Início (árvore inicial)", quadros `MCMC passo <n>` coletados após o burn-in em intervalos regulares (limitados por `timeline_max_frames`, padrão 12) e quadro final "Resultado final (melhor árvore)" | 12 quadros (passos 50, 65, ..., 185 + início + final) |
| A/B — ML | Por reinício: quadro de início, instantâneos de iteração (estratégia de amostragem própria), quadro de melhor local; ao final, quadro "Resultado final (ML)" | 15 quadros (2 reinícios × 7 + final) |
| A/B — ML com bootstrap | O time-lapse mostra a busca principal (mesma composição acima); as buscas de bootstrap **não** geram quadros | — |

O parâmetro interno `timeline_max_frames` (padrão 12) é usado para amostrar os quadros do MCMC e limitar os instantâneos do ML, mas a quantidade efetiva do ML pode ultrapassar 12 porque cada reinício ganha quadros de início e melhor local. O time-lapse da fusão inclui todas as rodadas, independentemente desse limite.

**O que muda entre quadros:**

- Na fusão, os quadros intermediários mostram uma **floresta**: as espécies ainda não fundidas aparecem como componentes separados e os clusters já formados aparecem como subárvores. Aos poucos, os componentes diminuem até restar a árvore final. O último quadro é a árvore final com as anotações de transição; os quadros intermediários não têm as anotações de parsimônia nem rótulos de transição.
- Nos modelos A/B, os quadros mostram topologias binárias não enraizadas em diferentes momentos da busca (início, passos/itereções, melhor local) e, no quadro final, a melhor árvore anotada. O quadro final é o mesmo `display` da aba **Árvore** (com suporte, transições e parsimônia, quando houver); os quadros intermediários não têm a anotação de parsimônia nem os suportes finais.
- O seletor **Árvore exibida** (melhor/consenso) e o **enraizamento** **não** alteram os quadros do time-lapse. O time-lapse é montado a partir do resultado da busca e permanece com a árvore final original (sem re-enraizamento e sem troca para consenso). Se quiser ver o consenso ou a árvore re-enraizada, use a aba **Árvore**.
- Os tooltips funcionam nos quadros como na árvore principal (nome/branch length nas folhas; branch length/support/score nos nós internos, quando presentes). Nos quadros intermediários de fusão, os nós não têm comprimento de ramo nem suporte.

**Exemplos reais de legendas (execuções de referência):**

```text
Quadro 1/16 — Início — componentes isolados
Quadro 2/16 — Rodada 1 — fusão de Eogavialis africanum, Gryposuchus sp. nov., Melanosuchus niger
...
Quadro 16/16 — Resultado final · final
```

```text
Quadro 1/12 — Início (árvore inicial) · logL -1579.80
Quadro 2/12 — MCMC passo 50 · logL -1450.57
...
Quadro 12/12 — Resultado final (melhor árvore) · logL -1234.58 · final
```

```text
Quadro 1/15 — ML reinício 1 · início · logL -1692.43
Quadro 2/15 — ML reinício 1 · iteração 25 · logL -1493.19
...
Quadro 14/15 — ML reinício 2 · melhor local · logL -1142.53
Quadro 15/15 — Resultado final (ML) · logL -1096.96 · final
```

**Uso prático do time-lapse:**

- Use **Pausar** para inspecionar um quadro e os tooltips; a legenda informa a posição e o logL.
- Use **Reiniciar** para rever o processo desde o início.
- Em execuções com muitas rodadas de fusão, o tempo total de reprodução pode ser longo (5 segundos por quadro; 14 rodadas = 16 quadros ≈ 80 segundos para percorrer tudo). Você pode pausar ou sair da aba a qualquer momento.
- O time-lapse não substitui os logs para verificar parâmetros: ele mostra a evolução visual; os logs guardam os valores de configuração, passos e suporte.
- O JSON baixado também contém `timeline`, com a árvore de cada quadro (útil para análise programática). Nesse caso, o arquivo pode ficar grande, pois repete os nós de cada quadro.

## 9. Interpretação dos resultados

### 9.1 Resumo, modelo e busca

O primeiro lugar para conferir se a execução é a que você pediu são os cartões de resumo e as primeiras linhas dos logs. Verifique se o **método**, a **busca**, o **modelo** e os números de **espécies/homólogos** batem com a configuração desejada. Em seguida, observe `Log-likelihood` (A/B) ou `Rodadas`/`Vivas`/`Stopped` (fusão).

| Campo | Onde aparece | Como interpretar |
|---|---|---|
| `Espécies` | Resumo | Número de táxons terminais na árvore. Nos dados de referência, 29 |
| `Homólogos (H)` | Resumo | A/B: número de homólogos do catálogo do encoder (78 com os dados de referência). Fusão: maior id + 1 (79 com os dados de referência) |
| `Embedding (e)` | Resumo | Dimensão dos vetores. A/B: `embed_dim` do encoder; fusão: dimensão do provedor de hashing |
| `Caracteres usados` | Resumo A/B | Homólogos que efetivamente entraram na verossimilhança após os filtros; com os dados de referência, 78 |
| `Modelo` / `Busca` | Resumo A/B | Abreviados: `A — CTMC`, `B — Brownian`, `B — OU`; `MCMC + PT` ou `ML + annealing` |
| `Log-likelihood` | Resumo A/B | Maior log-verossimilhança encontrada entre as árvores candidatas; maior é melhor somente dentro de comparações válidas (veja 9.5) |
| `Amostras MCMC` | Resumo A/B (MCMC) | Número de amostras da cadeia fria após o burn-in |
| `Reinícios ML` / `Bootstrap` | Resumo A/B (ML) | Número de reinícios da busca ML e de réplicas de bootstrap configuradas |
| `Rodadas`, `Vivas`, `Stopped` | Resumo fusão | Rodadas de fusão executadas, componentes vivos ao final e motivo da parada |
| `Backend` | Resumo fusão | Backend ordinal efetivo (`numpy` neste executável) |
| `Passos (Fitch/Sankoff)` | Resumo em todos | Anotação de parsimônia não ordenada; não é o critério de inferência nos modelos A/B e não é usado para escolher fusões |

O resumo é um retrato da execução; a interpretação biológica/estatística depende do método, dos dados e das limitações descritas na seção 12.

### 9.2 Anatomia da árvore e das anotações

- **Folhas:** são as espécies. O rótulo é o nome de espécie do CSV. Círculos verdes; o tooltip mostra o nome e, em A/B, o comprimento do ramo.
- **Nós internos:** representam agrupamentos/clados inferidos. Círculos azuis; o tooltip mostra comprimento do ramo, suporte (quando existente), rodada e score ± desvio (fusão) e os nomes dos filhos. Rotinas internas de A/B usam rótulos como `nó 29`; a fusão usa `cluster 29`; o consenso usa `consenso 29`; a raiz criada pelo re-enraizamento pode ser `root`.
- **Ramos:** são as linhas do desenho. O desenho é esquemático e não é proporcional ao comprimento dos ramos. O comprimento real de cada ramo, quando disponível, está no tooltip (e no JSON).
- **Rótulos de transição:** `hN: a→b` indicam que o homólogo N mudou do estado a para o estado b naquele ramo, segundo a anotação de parsimônia. Até três transições aparecem no desenho; o restante é indicado por `+N` e pode ser visto no tooltip ou na tabela **Transições por ramo**.
- **Suporte:** número entre 0 e 1 exibido com 2 casas ao lado de nós internos; representa a frequência do clado nas amostras (MCMC) ou nas árvores de bootstrap (ML). Só existe em A/B e depende da busca/configuração.
- **Parser da árvore (parsimônia):** a anotação atribui estados aos nós internos por máxima parsimônia com custo 1 para qualquer mudança (caracteres não ordenados). Células polimórficas são conjuntos permitidos; ausências são wildcard. Empates são resolvidos de forma determinística pela ordem dos estados. Não é uma reconstrução ancestral probabilística; serve para visualizar mudanças coerentes com a topologia exibida. A relação `ordered`/`continuous` dos metadados não é usada nessa anotação.
- **Enraizamento:** a árvore de busca dos modelos A/B é não enraizada; a raiz exibida é uma escolha de apresentação. O re-enraizamento na interface escolhe um táxon terminal e cria uma nova raiz na aresta correspondente. Ele não refaz a inferência e não muda a log-verossimilhança nos modelos reversíveis/estacionários; na fusão, a pontuação de parsimônia não ordenada é invariante ao enraizamento.
- **Nós ausentes de comprimento:** no consenso e na árvore da fusão os nós normalmente não têm comprimento de ramo; o campo pode ser nulo e não aparecer no tooltip. No re-enraizamento, o novo nó e as duas arestas criadas ficam sem comprimento/suporte.
- **Floresta:** se a fusão parar antes de restar uma única árvore (por exemplo, `max_rounds` ou `no_candidates`), a aba desenha vários componentes-raiz lado a lado. O resumo mostra `Vivas` maior que 1 e o motivo em `Stopped`.

### 9.3 Melhor árvore versus consenso de maioria

| Aspecto | Melhor árvore | Consenso de maioria |
|---|---|---|
| Origem | Árvore de maior log-verossimilhança encontrada (A/B) ou última árvore da fusão | Resumo dos clados frequentes nas amostras posteriores ao burn-in (MCMC) ou nas árvores de bootstrap (ML) |
| Topologia | Binária em A/B; ternária (três filhos por fusão) na fusão | Pode ter politomias; só inclui clados com suporte maior ou igual a 0,5 |
| Comprimentos de ramo | Presentes em A/B (estimados/explorados na busca) | Ausentes |
| Suporte | Presente em A/B quando há amostras/bootstrap; na fusão, não há suporte | Presente nos clados aceitos (e no nó raiz/base) |
| Anotações de parsimônia | Presentes | Presentes (o backend anota o consenso) |
| Quando está disponível | Sempre (é a árvore principal) | MCMC: sempre; ML: somente com bootstrap > 0; fusão: nunca |
| Uso típico | Interpretação da melhor hipótese pontual | Visualizar incerteza de clados e politomias; não é uma árvore binária resolvida |

O consenso de maioria **não** é um intervalo de credibilidade nem uma árvore binária “média”. Ele mostra somente os agrupamentos que aparecem com frequência mínima de 0,5; por isso, nós com dois ou mais filhos podem aparecer (politomias). A árvore de consenso não tem comprimentos de ramo e não deve ser usada para calcular distâncias ou taxas. O seletor **Árvore exibida** troca a árvore principal; o time-lapse continua mostrando os quadros da busca original.

No caso de ML sem bootstrap, não há consenso e o seletor fica desabilitado. No caso de ML com bootstrap, o suporte da melhor árvore e o consenso vêm das réplicas de bootstrap, não da busca principal. No MCMC, o suporte e o consenso vêm das amostras coletadas após o burn-in.

### 9.4 Suporte, consenso, bootstrap e MCMC

- **MCMC:** o suporte de um clado é a fração das amostras pós-burn-in que contêm aquele clado (separação bipartição). Com 30 amostras, os valores são múltiplos de 1/30 (arredondados na tela); a resolução do suporte depende do número de amostras. O consenso aceita clados com frequência maior ou igual a 0,5 (limiar fixo). A melhor árvore é a árvore de maior log-verossimilhança observada na cadeia fria (a partir do burn-in e também considerando a árvore inicial, se ela nunca for superada); o suporte impresso nos nós dela pode ser inferior a 1 porque a melhor árvore não é necessariamente a mais frequente.
- **ML com bootstrap:** o suporte é a fração das árvores de bootstrap que contêm o clado. Com 2 réplicas (teste de fumaça), os valores são 0, 0,5 ou 1; com B réplicas, múltiplos de 1/B. As árvores de bootstrap não são exibidas individualmente. Elas usam reamostragem de caracteres (homólogos), não de sítios, e não passam por varredura de ramo nesta alpha.
- **Consenso:** é construído com os clados de suporte maior ou igual a 0,5, aceitando apenas clados compatíveis entre si; por isso pode conter politomias. A presença de um clado no consenso não é uma probabilidade posterior; é uma regra de maioria simples.
- **Tabela de suporte:** a aba de detalhes mostra até 60 clados, ordenados por suporte decrescente; o JSON `result.support` tem a lista completa (quando houver). Clados triviais (de uma divisão ou de quase todas as espécies) não são exibidos como suporte em nós internos.
- **Limitações estatísticas:** não há diagnóstico de convergência do MCMC (ESS, R-hat), nem intervalos de confiança para comprimentos de ramo, nem teste de hipóteses. O suporte é uma frequência empírica das amostras/réplicas obtidas com a configuração escolhida. Aumentar passos, amostras, reinícios ou réplicas tende a melhorar a estabilidade, mas não elimina as limitações da busca. Em particular, o bootstrap de 2 réplicas serve para verificar a tela, não para conclusões científicas.
- **Leitura prática:** clados com suporte alto nas amostras são os mais recorrentes naquela busca; clados com suporte baixo ou ausentes não foram recuperados com frequência. Compare execuções com configurações diferentes com cautela e registre a configuração e o esforço de busca.

**Exemplo ilustrativo de cautela.** Nos dados de referência, com o modelo A (CTMC), dados e dimensão iguais, a execução padrão de MCMC (200 passos, 2 temperaturas, burn-in 50) encontrou melhor log-verossimilhança `-1234.5788`; a execução padrão de ML (2 reinícios × 150 iterações, varredura de ramo) encontrou `-1096.9556`. As buscas são diferentes (a MCMC inclui prior de ramos e faz 200 passos por cadeia; a ML explora 2 × 150 iterações com annealing e otimiza ramos), então isso não é um teste formal de qual busca é melhor. O exemplo mostra, porém, que uma busca MCMC curta pode estar longe de árvores de maior verossimilhança e que o valor da melhor árvore não deve ser tratado como ótimo global exato.

### 9.5 Log-verossimilhança e limites de comparação

- **Dentro da mesma configuração:** para o mesmo modelo, dados, dimensão, features, relações e filtros, uma log-verossimilhança maior (menos negativa) indica uma árvore melhor segundo o modelo. A diferença absoluta depende do número de caracteres e da escala; não há um valor de corte para “boa” ou “ruim”.
- **Entre métodos:** CTMC, BM, OU e fusão usam critérios diferentes. A fusão não tem log-verossimilhança; seus escores `geo + lambda * ordinal` não são comparáveis aos valores de A/B.
- **Entre dimensões/geometrias:** `embed_dim`, `geometry_feature_dim`, a política de normas e as relações alteram a geometria e, portanto, a verossimilhança. Comparar valores como se fossem o mesmo modelo é enganoso. O aplicativo não calcula AIC/BIC nem faz seleção formal de modelo.
- **Conjuntos de caracteres filtrados:** `Caracteres usados` pode mudar se você alterar os dados; a log-verossimilhança total soma contribuições de caracteres e esses números não são comparáveis entre conjuntos diferentes sem cuidado.
- **Raiz:** nos modelos A/B a verossimilhança é independente da raiz exibida; re-enraizar não a recalcula nem a altera. Na fusão, a parsimônia não ordenada é invariante ao enraizamento.
- **Busca:** o `log-likelihood` da melhor árvore depende do esforço de busca e da `seed`. Valores diferentes entre execuções com a mesma configuração, mas seeds diferentes, são esperados. A mesma configuração e seed deve reproduzir o resultado nesta versão; versões diferentes do pacote podem alterar o gerador ou detalhes numéricos.
- **Números de referência com os dados entregues:** no modelo A, MCMC padrão levou a `-1234.58` e ML padrão a `-1096.96`; no modelo A, ML com bootstrap 2 também reportou `-1096.96` de melhor árvore. Esses números servem para conferir a execução de referência, não como metas científicas.

### 9.6 Escores da fusão legada

- **Score:** na fusão, cada tripla tem `score = geo + lambda * ordinal`. `geo` é o escore geométrico; `ordinal` é o escore do componente ordinal; `lambda` (padrão 0,5) controla o peso. O valor mostrado na tabela **Fusões selecionadas** é a média (expectativa) do escore sobre a distribuição de estados; `Desvio` é o desvio-padrão correspondente. Na tabela aparecem também `Geo`, `Ordinal` e `Sobreposição`; o JSON traz as variâncias e os desvios de `geo` e `ordinal`.
- **Ordem das fusões:** o algoritmo escolhe a cada rodada a tripla válida de maior escore; a tabela lista as fusões na ordem em que ocorreram. É normal que os escores não sejam monotônicos ao longo das rodadas, pois as triplas mudam e os clusters compartilham menos homólogos. Uma fusão com score menor que a anterior não é erro; é a melhor tripla disponível naquele momento.
- **`Vivas` e `Stopped`:** com 29 espécies, cada fusão reduz o número de componentes em 2 (três componentes viram um). Em 14 rodadas, 29 → 1. Se a parada for `max_rounds` ou `no_candidates`, pode restar mais de um componente e a árvore virar uma floresta. O motivo é o campo `Stopped`/`result.stopped`.
- **Overlap:** indica quanto os componentes compartilham de homólogos; é a base de penalidades opcionais (`missing_policy=penalize`). Com `min_overlap` > 0, triplas com sobreposição baixa são descartadas. No exemplo de referência, a primeira fusão teve overlap 0,594 e o log mostrou um valor.
- **Comparação:** o score da fusão não é uma verossimilhança, não tem o mesmo significado de um `log-likelihood` e não deve ser usado para “escolher o melhor modelo” entre fusão e A/B. Use a fusão como exploração hierárquica descritiva; para inferência baseada em modelo, use A/B com as ressalvas deste manual.
- **`H=79`:** o resumo da fusão mostra 79 por causa da convenção de ids (maior id + 1). Isso não altera os 78 homólogos usados. Nos modelos A/B, o campo equivalente é o tamanho do catálogo do encoder (78 nos dados de referência); em ambos os casos, não confunda `H` com “caracteres usados na verossimilhança”.

### 9.7 O que o JSON baixado contém

O botão **Baixar JSON** salva o objeto retornado por `/api/tree` (ou a árvore atualizada por `/api/reroot`), sem o texto CSV. Estrutura geral:

```json
{
  "ok": true,
  "model": "ctmc",
  "search": "mcmc",
  "input": {
    "n_species": 29,
    "H": 78,
    "e": 128,
    "n_records": 1433,
    "polymorphism": "distribution"
  },
  "labels": ["\"Aktiogavialis\" puertoricensis", "..."],
  "tree": {
    "nodes": [],
    "roots": [29],
    "parsimony_steps": 299,
    "parsimony_characters": 78
  },
  "consensus": {"nodes": [], "roots": [29]},
  "logs": ["[início] ...", "..."],
  "timeline": [
    {"label": "Início (árvore inicial)", "log_likelihood": -1579.8009755136673, "final": false}
  ],
  "result": {
    "model": "ctmc",
    "search": "mcmc",
    "stats": {
      "log_likelihood": -1234.5787679575317,
      "n_characters": 78,
      "search_stats": {"n_samples": 30}
    },
    "support": [{"clade": [], "probability": 1.0, "clade_labels": []}],
    "newick": "((...));"
  }
}
```

O trecho acima é um **recorte ilustrativo** da execução de referência com os dados padrão; `...` e estruturas vazias indicam omissões. O JSON real é válido e contém os objetos completos.

| Chave/objeto | Conteúdo |
|---|---|
| `ok` | `true` quando a execução terminou com sucesso |
| `model` / `search` | Presentes no topo apenas nos modelos A/B (`ctmc`, `bm`, `ou`; `mcmc`, `ml`). A fusão não tem esses campos no topo |
| `input` | `n_species`, `H`, `e`, `n_records`, `polymorphism` (A/B informa `distribution`) |
| `labels` | Lista de nomes de espécies; o índice é o id do táxon; usado nos nós/estruturas |
| `tree` | Árvore em formato de exibição: `nodes`, `roots`, `max_round`; com anotação de parsimônia (`parsimony_steps`, `parsimony_characters`) e `branch_labels` em cada nó. Reflete a árvore exibida no momento do download, incluindo re-enraizamento, se houver |
| `consensus` | Objeto de exibição do consenso (apenas A/B; pode ser `null` no ML sem bootstrap). Permanece o consenso original mesmo se você alternar a árvore exibida |
| `logs` | Lista de linhas da aba de logs |
| `timeline` | Lista de quadros: `label`, `tree`, `final`, `log_likelihood`, `step`, `restart` (conforme o método) |
| `result` | Resultado bruto do backend. Em A/B: `model`, `search`, `stats`, `history` (vazio), `alive`, `newick`, `support`, `trace`, `reconstructed_trees`. Na fusão: `history`, `alive`, `stopped`, `stats`, `config` |
| `result.stats` (A/B) | `log_likelihood`, `n_characters`, `n_species`, `dim`, `search_stats`, `geometry` (inclui o mapa de relações), `approximated_characters`; campos como `rounds=0` e `stopped="likelihood"` são preenchidos para compatibilidade |
| `result.stats.search_stats` | Estatísticas da busca: MCMC (`n_steps`, `burnin`, `n_temps`, `temp_min`, `n_samples`, `nni_prob`, `spr_prob`, `acceptance_rate`, `swap_acceptance_rate`, `best_log_likelihood`, `support_threshold`) ou ML (`restarts`, `iterations`, `temperature_start`, `temperature_end`, `bootstrap_replicates`, `branch_sweeps`, `best_log_likelihood`) |
| `result.support` (A/B) | Lista de clados com `clade` (ids), `probability` e `clade_labels` (nomes), quando houver suporte; pode estar vazia |
| `result.newick` (A/B) | Representação Newick da melhor árvore principal (sem anotações de parsimônia). A fusão não fornece Newick |
| `result.trace` (A/B) | MCMC: lista de `{step, log_likelihood}` da cadeia fria; ML: lista `{restart, log_likelihood}` por reinício |
| `result.history` (fusão) | Uma entrada por rodada: `round`, `triple`, `new_id`, `score`, `score_std`, `score_var`, `geo`, `geo_std`, `geo_var`, `ordinal`, `ordinal_std`, `ordinal_var`, `overlap`, `n_alive_after` |
| `result.stats` (fusão) | `rounds`, `initial_candidates`, `n_evaluations`, `heap_peak`, `heap_compactions`, `pair_storage`, `ordinal_backend`, `n_rejected_overlap`, `elapsed_s` |
| `result.config` (fusão) | Configuração resolvida do pipeline (inclui defaults não expostos e `seed`) |
| `result.stopped` (fusão) | Motivo de parada (`alive<3`, `max_rounds`, `no_candidates`, ...) |

**Observações sobre o JSON:**

- O JSON não contém o CSV de entrada nem o CSV de metadados; para reproduzir, guarde-os separadamente. O campo `labels` e o objeto `tree` permitem reconstruir a árvore e associar os ids aos nomes.
- As chaves de topo e de `result` variam entre fusão e A/B (por exemplo, `consensus`, `model`, `search`, `newick` não existem na fusão). Scripts devem verificar a presença antes de acessar.
- O JSON pode ficar grande com o time-lapse, pois cada quadro repete a árvore.
- `tree` pode ter sido re-enraizado e/ou trocado para consenso no momento do download; `timeline` e `consensus` originais não mudam com essas ações. Se precisar do estado exato da tela, baixe depois de fazer as alterações desejadas.
- O campo `result.stats.geometry.relations` é um mapa de todos os homólogos do encoder (por exemplo, `"1": "exclusive"`, ..., `"78": "exclusive"`), refletindo o arquivo de metadados efetivamente aplicado.
- O JSON é um bom registro de auditoria, mas não substitui a documentação dos dados nem uma análise estatística formal.

## 10. Exemplos e roteiros passo a passo

Os roteiros abaixo usam os arquivos reais entregues e os valores padrão da interface, exceto quando indicado. Os números citados como "referência" foram observados em execuções de teste com os dados de referência e o ambiente de desenvolvimento descrito em 4.3; o seu resultado pode variar com a versão, a máquina e os parâmetros.

### 10.1 Roteiro A — fluxo padrão completo (A — CTMC + MCMC)

**Objetivo:** reproduzir o primeiro teste mínimo e verificar resumo, árvore, logs, time-lapse, re-enraizamento e download.

1. Extraia o ZIP, execute `filomaid.exe` e abra a interface (se o navegador não abrir, use **Abrir no navegador**).
2. Em **Arquivo CSV**, selecione `dados/homologos_matriz_presenca.csv`. Não selecione arquivo de metadados; mantenha a caixa de relações padrão marcada.
3. Confirme: método `A — CTMC com taxas dos embeddings`, dimensão `128`, `seed` `0`, busca `MCMC + parallel tempering`, passos `200`, burn-in `50`, temperaturas `2`, beta mínimo `0.25`, troca `5`, amostra `5`, NNI `0.3`, SPR `0.2`, ramo inicial `0.1`, `branch_sigma` `0.3`, prior `2.0`.
4. Clique em **Gerar árvore**. Aguarde (no ambiente de desenvolvimento, cerca de 19 segundos). O status passa por `Lendo o arquivo e executando a inferência…` e termina com `Concluído: A — CTMC, MCMC + PT — log-likelihood -1234.58.` (esse valor é o da execução de referência).
5. Confira os cartões: `Espécies 29`, `Homólogos (H) 78`, `Embedding (e) 128`, `Caracteres usados 78`, `Modelo A — CTMC`, `Busca MCMC + PT`, `Log-likelihood -1234.58`, `Amostras MCMC 30`, `Passos (Fitch/Sankoff) 299`.
6. Na aba **Árvore**, passe o mouse em algumas folhas e nós internos; abra **Transições por ramo (parsimônia de Fitch/Sankoff)** e confirme a presença de transições; abra **Detalhes da busca e do modelo** e observe o JSON (`search_stats` com `n_samples: 30`) e a tabela de suporte (no ensaio de referência, 71 clados amostrados; a tela mostra até 60).
7. Clique na aba **Logs da reconstrução**. O conteúdo deve ser compatível com o exemplo de 8.1.2: `[início]` com `78 caracteres variáveis`, `[geometria]` com `continuous=17, exclusive=58, ordered=3`, `[MCMC] configuração: passos=200; burn-in=50; temperaturas=2; amostras=30`, cerca de 100 linhas `[MCMC] passo`, `[MCMC] aceitação`, `[busca]`, `[suporte] 71 clados...` e `[consenso] 53 nós`.
8. Clique na aba **Time-lapse (5 s)**. A reprodução começa sozinha no quadro 1 e avança a cada 5 segundos; no ensaio de referência são 12 quadros, com legendas como `Quadro 1/12 — Início (árvore inicial) · logL -1579.80` e `Quadro 12/12 — Resultado final (melhor árvore) · logL -1234.58 · final`. Experimente **Pausar**, **Reproduzir** e **Reiniciar**.
9. Volte à aba **Árvore** e use **Enraizar no táxon (outgroup)** com `Alligator mississipiensis`. Deve aparecer `Árvore enraizada em Alligator mississipiensis.`; a topologia não deve mudar e a log-verossimilhança não é recalculada. Volte para **Raiz original**. Observe que o seletor de árvore e o seletor de raiz podem ser redefinidos ao trocar a árvore exibida.
10. Clique em **Baixar JSON** e abra o arquivo `resultado-filomaid.json` em um editor de texto. Confirme `model: "ctmc"`, `search: "mcmc"`, `labels` com 29 espécies, `logs`, `timeline`, `tree`, `consensus` e `result.stats.log_likelihood`.
11. Use **Encerrar** na janela do FILO MAID ao terminar.

**Critérios de verificação do Roteiro A:**

| Item | Critério |
|---|---|
| Launcher | Abre; botões presentes; URL local exibida; navegador abre ou botão funciona |
| Execução | Sem erro no status; conclusão com log-likelihood numérico; botão reabilitado |
| Resumo | 29 espécies; H=78; e=128; caracteres usados=78; modelo A; MCMC |
| Aba Árvore | SVG com 29 folhas; tooltips funcionando; parsimônia e detalhes da busca disponíveis |
| Logs | Linhas `[início]`, `[geometria]`, `[MCMC] configuração`, `[MCMC] passo ...`, `[MCMC] aceitação`, `[busca]`, `[suporte]`, `[consenso]` |
| Time-lapse | Auto-reprodução ao abrir a aba; 12 quadros no ensaio de referência; botões funcionam; para no último quadro |
| Re-enraizamento | Status de sucesso; árvore reorientada; raiz original restaurada; sem reexecução da inferência |
| JSON | Arquivo baixado; contém as chaves esperadas; reflete a árvore exibida |

### 10.2 Roteiro B — fusão aglomerativa (legado)

**Objetivo:** verificar o caminho legado, seus escores, a tabela de fusões, o time-lapse longo e as diferenças de JSON.

1. Na interface, mude o **método** para `Fusão aglomerativa (legado)`. As seções de geometria, modelo A/B e busca ficam ocultas; aparece **Fusão aglomerativa (legado)**.
2. Selecione a matriz `dados/homologos_matriz_presenca.csv`.
3. Mantenha os padrões: polimorfismo `distribution`, `min_shared` `3`, `min_pair_shared` `3`, máscara `union`, fusão `centroid`, redução ordinal `pca_axis`, scorer `strict_fraction`, lambda `0.5`, `max_rounds` vazio, backend `auto`, `pair_storage` `auto`, dados ausentes `available`, penalidade `0`, `min_overlap` `0`, `overlap_mode` `pair_jaccard_mean`.
4. Clique em **Gerar árvore**. No ensaio de referência, o processo levou cerca de 1 segundo e o status mostrou `Concluído: 14 rodada(s) de fusão.`.
5. Confira os cartões: `Espécies 29`, `Homólogos (H) 79`, `Embedding (e) 128`, `Rodadas 14`, `Vivas 1`, `Backend numpy`, `Polimorfismo distribution`, `Stopped alive<3`, `Passos (Fitch/Sankoff) 454`. O título do cartão é **Árvore de fusões**.
6. Abra a aba **Árvore** e o bloco **Transições por ramo**. A árvore tem nós com três filhos; os rótulos de transição aparecem. O seletor **Árvore exibida** está desabilitado (não há consenso) e **Detalhes da busca e do modelo** não aparece.
7. Veja o cartão **Fusões selecionadas**: 14 linhas; a primeira deve ser `Rodada 1`, tripla `Eogavialis africanum / Gryposuchus sp. nov. / Melanosuchus niger`, novo nó `#29`, `Score 5.3942`, `Desvio 0.0000`, `Geo 5.3487`, `Ordinal 0.0909`, `Sobreposição 0.594`. A última linha (rodada 14) termina com `nó 42`, 1 componente vivo.
8. Abra **Logs da reconstrução** e compare com 8.1.1. No ensaio de referência, o log teve 17 linhas, incluindo `[início] ... H=79 ... backend=auto; pair_storage=auto`, 14 linhas `[rodada ...]`, `[fim] ... parada=alive<3; tempo=0.277s` e `[avaliações] 4804 triplas avaliadas; evaluations_reused=—`.
9. Abra **Time-lapse (5 s)**. No ensaio de referência são 16 quadros (início + 14 rodadas + final); o primeiro é `Início — componentes isolados` e o último é `Resultado final · final`. Como cada quadro dura 5 segundos, percorrer tudo leva cerca de 80 segundos; use **Pausar**/`Reproduzir`/`Reiniciar`.
10. Baixe o JSON. Confirme que, ao contrário do fluxo A/B, **não** existem as chaves de topo `model`, `search` e `consensus`; existem `logs`, `timeline`, `labels`, `tree`, `input` e `result`. Em `result`, devem estar `history` (14 entradas), `alive` (1), `stopped` (`alive<3`), `stats` e `config`.

**Critérios de verificação do Roteiro B:**

| Item | Critério |
|---|---|
| Formulário | Seções de geometria/busca ocultas; seção de fusão visível |
| Consistência de H | Resumo mostra H=79; logs e JSON usam a convenção maior id + 1 |
| Consenso | Seletor de árvore desabilitado; sem detalhes de busca/suporte |
| Tabela de fusões | 14 linhas; colunas de score/desvio/geo/ordinal/sobreposição presentes |
| Time-lapse | 16 quadros no ensaio de referência; reprodução, pausa e reinício funcionam |
| Backend | Resumo `Backend numpy`; logs pedem `backend=auto` (sem Numba nesta build) |
| JSON | Sem `model`/`search`/`consensus` no topo; `result.history` presente |

### 10.3 Roteiro C — mudança de relação exclusive → continuous

**Objetivo:** alterar um metadado, enviá-lo e confirmar que a geometria efetiva mudou, sem cair no erro de enviar um arquivo incompleto.

1. Faça uma cópia de `dados/homologos_relacoes_estados.csv` (por exemplo, `relacoes_h1_continuous.csv`).
2. Abra a cópia em um editor de texto UTF-8 sem BOM e altere **somente** a linha do homólogo 1:

```csv
homologue,relation,states
...
1,continuous,0|1
...
```

3. Salve o arquivo completo (ele deve continuar com 78 linhas de dados e o cabeçalho).
4. Na interface, escolha método `A — CTMC` (ou B) e busca `MCMC + parallel tempering`, com os demais parâmetros que você quiser comparar. Use a mesma `seed` e os mesmos dados de uma execução anterior.
5. Selecione a matriz (ou o CSV longo) e envie `relacoes_h1_continuous.csv` no campo **Metadados de relação dos estados (opcional)**. A caixa de relações padrão pode ficar marcada; o arquivo enviado tem precedência.
6. Clique em **Gerar árvore** e abra **Logs da reconstrução**. A linha `[geometria]` deve mudar de:

```text
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=17, exclusive=58, ordered=3
```

para:

```text
[geometria] 78 homólogos; 78 sujeitos; relações=continuous=18, exclusive=57, ordered=3
```

7. Abra **Detalhes da busca e do modelo** e confirme, no JSON, que `geometry.relations["1"]` é `continuous`. Baixe o JSON para guardar a configuração.
8. Observação de controle: se você enviar um arquivo com apenas a linha do h1 (sem as demais), o log mostrará `relações=exclusive=78`, porque os outros 77 homólogos cairão na relação padrão. Se isso aparecer, o arquivo enviado estava incompleto ou sem cabeçalho correto.
9. Comparação: com os mesmos dados, parâmetros e `seed`, a mudança de relação pode alterar a log-verossimilhança e a árvore. Não trate a diferença como “melhora” automaticamente; é outra geometria. Para isolar o efeito, mude apenas a relação do h1.

**Critérios de verificação do Roteiro C:**

| Item | Critério |
|---|---|
| Precedência | Arquivo enviado é usado mesmo com a caixa padrão marcada |
| Contagem de relações | `continuous=18, exclusive=57, ordered=3` no log |
| Detalhes | `relations["1"] == "continuous"` |
| Erro de arquivo parcial | Log com `relations` todos `exclusive` (78) quando só h1 é enviado |
| Método | A fusão legada ignora totalmente esse arquivo de metadados (a opção nem aparece) |

> **Dica de comparação.** Se o objetivo for comparar o efeito da relação, rode duas vezes com os mesmos dados, `seed` e opções — uma com o arquivo padrão e outra com o editado — e guarde os dois JSONs. Não reutilize o resultado de uma execução anterior como se tivesse sido recalculado com o novo arquivo: a tela só muda quando você clica em **Gerar árvore**.

### 10.4 Roteiro D — ML + bootstrap

**Objetivo:** verificar a busca ML, o seletor de consenso e o efeito do bootstrap.

1. Escolha método `A — CTMC com taxas dos embeddings`. Em **Busca no espaço de árvores**, mude a estratégia para `Máxima verossimilhança + simulated annealing`.
2. Mantenha os padrões de ML: reinícios `2`, iterações `150`, temperatura inicial `0.5`, final `0.001`, varreduras de ramo `1`, **bootstrap (replicatas)** `0` inicialmente; reinícios bootstrap `1` e iterações bootstrap `60` podem ficar como estão. Selecione a matriz e as relações padrão.
3. Para o teste com bootstrap, mude **bootstrap (replicatas)** para `2` (teste de fumaça) e clique em **Gerar árvore**. No ambiente de desenvolvimento, isso levou cerca de meio minuto.
4. Confira os cartões: `Modelo A — CTMC`, `Busca ML + annealing`, `Log-likelihood -1096.96`, `Reinícios ML 2`, `Bootstrap 2`, `Passos (Fitch/Sankoff) 307` (valores de referência). O status termina com `Concluído: A — CTMC, ML + annealing — log-likelihood -1096.96.`.
5. Abra **Logs da reconstrução** e compare com 8.1.3: `[ML] configuração: reinícios=2; iterações=150; varreduras de ramo=1; bootstrap=2`, linhas de reinício/iteração/melhor local, `[busca] melhor log-verossimilhança=-1096.9556`, `[suporte] 52 clados amostrados; consenso de maioria=sim`, `[consenso] 56 nós; raízes=[29]`.
6. O seletor **Árvore exibida** agora está habilitado com `Melhor árvore` e `Consenso de maioria`. Troque para `Consenso de maioria`: a árvore muda, podem aparecer politomias, os comprimentos de ramo não aparecem nos tooltips e os suportes dos clados aceitos são exibidos. Troque de volta para `Melhor árvore`.
7. Abra o time-lapse: no ensaio de referência, são 15 quadros (2 reinícios × 7 + final), com legendas `ML reinício 1 · início`, `ML reinício 1 · iteração 25`, ..., `Resultado final (ML) · final`. O bootstrap não gera quadros extras.
8. Baixe o JSON e confirme `consensus` presente, `result.support` com 52 itens (no ensaio de referência) e `result.stats.search_stats.bootstrap_replicates` igual a 2. As probabilidades de suporte, com 2 réplicas, só podem ser 0, 0,5 ou 1.
9. Teste o caso sem bootstrap: mude **bootstrap (replicatas)** para `0`, clique em **Gerar árvore** e aguarde (no ensaio de referência, cerca de 34 segundos). O resumo mostra `Bootstrap 0`; o seletor de árvore fica desabilitado; os logs terminam com `[suporte] sem amostras de bootstrap/consenso`; o JSON não tem consenso (`consensus: null`).

> **Importante:** `bootstrap = 2` serve para verificar a interface e o fluxo, não para conclusões sobre suporte. Com apenas duas réplicas, a resolução do suporte é grosseira (0 / 0,5 / 1). Para uma análise de suporte, aumente o número de réplicas e avalie o tempo (cada réplica roda uma busca ML com os parâmetros de bootstrap). A busca ML principal e as réplicas usam a mesma `seed` para reprodutibilidade.

**Critérios de verificação do Roteiro D:**

| Item | Critério |
|---|---|
| Estratégia ML | Campos de ML aparecem; campos de MCMC somem |
| Logs | Linhas `[ML] configuração`, reinícios/iterações/melhor local; `[busca]`; suporte/consenso |
| Bootstrap 2 | Seletor `Consenso de maioria` habilitado; suporte e consenso presentes; log `[consenso]` |
| Bootstrap 0 | Seletor desabilitado; log sem suporte/consenso; `consensus` nulo no JSON |
| Time-lapse | Quadros de início/iterações/melhor local por reinício + final; bootstrap não animado |

### 10.5 Roteiro E — teste de fumaça do modelo B (BM e OU)

**Objetivo:** confirmar que os modelos B executam e que o seletor de método altera o modelo, sem esperar uma análise longa.

1. Escolha método `B — Movimento browniano nos embeddings`. Observe que as seções **Modelo B — traço contínuo nos embeddings** e as opções de geometria ficam visíveis; `ou_alpha` aparece, mas não é usado pelo BM.
2. Para um teste rápido, na busca MCMC altere **passos MCMC** para `10` e **burn-in** para `2`; mantenha as demais opções (temperaturas 2, etc.) e a matriz. Clique em **Gerar árvore**.
3. Verifique no resumo o rótulo `Modelo B — Brownian`; nos logs, a primeira linha deve iniciar com `[início] modelo=bm; busca=mcmc; ...` e informar `78 caracteres variáveis` e `dim=128`. O `consenso de maioria` deve estar disponível (com 10 passos e 2 temperaturas, são 2 amostras; no ensaio de fumaça houve 27 clados amostrados e consenso).
4. Abra **Detalhes da busca e do modelo** e note `approximated_characters` vazio no ensaio de referência; se houver ids na lista, significa que o modelo B usou aproximação (por exemplo, por excesso de combinações de polimorfismo) — consulte 7.3.
5. Agora escolha `B — Ornstein–Uhlenbeck nos embeddings`, ajuste `ou_alpha` se quiser (padrão 0,1) e repita a execução. O resumo deve mostrar `Modelo B — OU`; os logs, `[início] modelo=ou; ...`. O campo `ou_alpha` agora tem efeito.
6. Restaure os valores padrão de passos/burn-in (200/50) antes de outros testes. Lembre-se: os valores de log-verossimilhança de BM, OU e CTMC não são comparáveis entre si nem aos escores da fusão.

**Critérios de verificação do Roteiro E:**

| Item | Critério |
|---|---|
| BM | Resumo `B — Brownian`; log `modelo=bm`; execução conclui sem erro |
| OU | Resumo `B — OU`; log `modelo=ou`; `ou_alpha` aceito |
| Geometria | Campos de geometria visíveis; `ou_alpha`/`max_state_combinations` no grupo B |
| Modelo | `approximated_characters` visível nos detalhes/JSON |

### 10.6 Roteiro F — o mesmo dado em matriz e em formato longo

**Objetivo:** mostrar que os dois arquivos entregues representam o mesmo conjunto de observações e que o CSV longo serve aos modelos A/B porque tem `state`.

1. Rode o Roteiro A (ou um teste curto) com a matriz e guarde o `log-likelihood` e/ou o JSON.
2. Repita com o arquivo `dados/homologos_frases_para_embedding.csv`, com o mesmo método, as mesmas opções, a mesma `seed` e o mesmo arquivo de metadados (ou a caixa padrão marcada).
3. Verifique nos logs `[início]`: `78 caracteres variáveis` e `dim=128` (com os dados de referência). No JSON, `input` deve mostrar `n_species: 29`, `H: 78`, `e: 128`, `n_records: 1433`.
4. O resultado (log-verossimilhança, árvore, suporte, consenso, time-lapse) deve coincidir com o da matriz para os mesmos parâmetros e `seed`, pois as observações são as mesmas. Numa verificação feita para este manual, um teste com 5 passos de MCMC (modelo A) produziu exatamente a mesma log-verossimilhança (`-1575.3649`) com os dois arquivos, e a fusão padrão produziu exatamente o mesmo histórico de fusões.
5. Na fusão legada, use os dois arquivos e confirme `H=79`, `14 rodadas` e o mesmo histórico; o CSV longo é lido pelas colunas `species,homologue,phrase` nessa rota.
6. Se você editar as frases no CSV longo, os modelos A/B usarão os novos textos (desde que o arquivo seja enviado como CSV longo); a matriz continuará usando o dicionário embutido.

**Critérios de verificação do Roteiro F:**

| Item | Critério |
|---|---|
| Detecção | O CSV longo é reconhecido pelo cabeçalho `species,homologue,phrase` |
| A/B | Exige `state`; o arquivo entregue tem `state` e funciona |
| Observações | 1.431 componentes, 1.433 linhas, 2 componentes polimórficos |
| Equivalência | Mesmos resultados com mesmos parâmetros/seed no ensaio de 5 passos e na fusão |

### 10.7 Roteiro G — provas de erro e robustez

Estas provas usam cópias dos arquivos; não altere os originais sem guardar uma cópia. As mensagens exatas dependem do ponto em que o erro é detectado.

| Prova | Como fazer | Resultado esperado |
|---|---|---|
| Sem arquivo | Clique em **Gerar árvore** sem selecionar CSV | Status `Escolha um arquivo CSV.` em vermelho; nada é executado |
| CSV longo sem state em A/B | Copie o CSV longo, remova a coluna `state` e envie-o com método A | Status de erro com `ValueError: modelos A/B exigem CSV longo com coluna state (ou use a matriz)` |
| Estado inexistente na matriz | Copie a matriz, troque uma célula do h1 (que só tem 0/1) por `3` e envie com método A | Erro `estados sem frase no catalogo embutido: h1/estado 3` |
| Relação inválida | Copie o arquivo de relações, troque `exclusive` por `quadratic` em uma linha e envie-o completo | Erro `ValueError: relacao de estado invalida: 'quadratic'; use exclusive, ordered ou continuous` |
| Homólogo repetido | Copie o arquivo de relações e duplique, por exemplo, a linha do h1 | Erro `ValueError: homologo repetido nos metadados: 1` |
| Metadados incompletos | Envie um arquivo de relações contendo apenas cabeçalho e a linha do h1 | Log da geometria com todos os 78 homólogos em `exclusive` (relação padrão), não com 58/3/17 |
| `min_pair_shared` > `min_shared` | Método fusão; ajuste `min_shared` para 2 e `min_pair_shared` para 3; execute | Erro `ValueError: min_pair_shared nao pode exceder min_shared: ...` |
| Backend numba | Método fusão; escolha `backend = numba`; execute | Erro `ImportError: backend='numba' solicitado, mas numba nao esta instalado` |
| Polimorfismo? | Método fusão; com um arquivo com duas frases para o mesmo componente, escolha `polimorfismo = error` | Erro `ValueError: componente polimorfico ...; use polymorphism='mean', 'missing' ou 'distribution'` |
| Dimensão insuficiente | Use um CSV longo com um homólogo de 5 estados e `embed_dim = 4` | Erro de dimensão insuficiente (`dimensao 4 insuficiente para 5 estados ...`) |

Depois de cada prova, corrija o arquivo/opção e execute novamente; o status deve voltar ao normal. Lembre-se de que, em caso de erro, os resultados anteriores podem continuar visíveis: confira o status e o log.

### 10.8 Resultados de referência consolidados

Valores observados em execuções de teste com os arquivos entregues, em ambiente de desenvolvimento (NumPy, sem Numba). Use como referência de sanidade, não como garantia de que seu tempo/valor será idêntico em outra build ou máquina. Todos os testes abaixo usaram `seed = 0`.

| Cenário | Configuração principal | Resultado observado |
|---|---|---|
| A — CTMC + MCMC padrão, matriz | 200 passos, burn-in 50, 2 temperaturas, 128 dimensões, relações padrão | 29 espécies; H=78; 78 caracteres; logL `-1234.5788`; 30 amostras; aceitação 0,675; trocas 0,000; 71 clados no suporte; consenso com 53 nós; parsimônia 299 passos/78 caracteres; time-lapse com 12 quadros; 107 linhas de log; ~19 s |
| A — CTMC + ML padrão, sem bootstrap | 2 reinícios, 150 iterações, varredura de ramo 1, bootstrap 0 | logL `-1096.9556`; sem suporte/consenso; parsimônia 307 passos/78 caracteres; time-lapse com 15 quadros; 20 linhas de log; ~34 s |
| A — CTMC + ML com bootstrap 2 | Mesmo acima, bootstrap 2, reinícios bootstrap 1, iterações bootstrap 60 | logL `-1096.9556` (mesma melhor árvore); 52 clados no suporte; consenso com 56 nós; parsimônia 307; time-lapse com 15 quadros; 21 linhas de log; ~31 s |
| A — CTMC + MCMC de 5 passos, relações editadas (h1 contínuo) | 5 passos, burn-in 1, 2 temperaturas, seed 0 | `[geometria]` com `continuous=18, exclusive=57, ordered=3`; logL de 5 passos `-1576.2118` (não comparável ao padrão de 200 passos) |
| A — CTMC + MCMC de 5 passos, matriz vs. CSV longo | 5 passos, burn-in 1, seed 0 | logL `-1575.3649` idêntico nos dois arquivos |
| Fusão legada padrão, matriz ou CSV longo | defaults de fusão | 14 rodadas; alive 1; `stopped=alive<3`; H=79; pair_storage dense; ordinal_backend numpy; 4.804 triplas avaliadas; parsimônia 454/78; time-lapse 16 quadros; 17 linhas de log; ~1 s |
| B — BM + MCMC de 10 passos (fumaça) | 10 passos, burn-in 2, seed 0 | Executa; log `modelo=bm`; 2 amostras; 27 clados no suporte; consenso presente; logL `-1655.6800` (não comparável ao CTMC) |
| B — OU + MCMC de 10 passos (fumaça) | 10 passos, burn-in 2, seed 0, ou_alpha 0,1 | Executa; log `modelo=ou`; 2 amostras; 27 clados no suporte; consenso presente; logL `-1862.5237` (não comparável ao CTMC) |

> **Nota sobre tempos:** os tempos são de execução no ambiente de desenvolvimento, sem a primeira extração do executável. O tempo do ML com bootstrap 2 e o do ML sem bootstrap ficaram próximos (31 s vs. 34 s) por variação de máquina; não trate a diferença como uma propriedade do algoritmo. O primeiro clique no executável deve incluir o tempo de descompressão do onefile.

## 11. Solução de problemas e perguntas frequentes (FAQ)

### 11.1 Abertura, navegador e ambiente

**O Windows mostrou um aviso azul dizendo que o app não é reconhecido. É seguro?**
O executável não tem assinatura digital; por isso o SmartScreen pode exibi-lo. Se você baixou o ZIP de uma fonte confiável, use **Mais informações** e **Executar assim mesmo**. Se não confia na origem, não execute. Esse comportamento é esperado nesta alpha (veja 2.2).

**O app demora alguns segundos para abrir. É normal?**
Sim. O executável é um onefile do PyInstaller: na primeira abertura ele descompacta os componentes em uma pasta temporária. Depois que a janela aparece, o cálculo começa quando você clica em **Gerar árvore**. A demora de abertura não é o tempo da análise.

**O navegador não abriu. O que faço?**
Use o botão **Abrir no navegador** na janela do FILO MAID ou **Copiar link** e cole o endereço em um navegador moderno. O endereço muda de execução para execução (porta livre). Se a página estiver em branco, tente recarregar ou outro navegador e confirme que a janela do FILO MAID continua aberta.

**Posso fechar a janela do FILO MAID enquanto uso a interface?**
Não. Fechar a janela (ou clicar em **Encerrar**) desliga o servidor local; a interface deixa de responder. Você pode fechar a **aba do navegador** e reabrir com **Abrir no navegador**, desde que a janela do FILO MAID permaneça aberta. Recarregar a página perde os resultados em tela.

**A janela mostra “versão 1.1.0-alpha.1”. É a alpha 1.1?**
Sim. `1.1.0-alpha.1` é a versão interna do pacote Python e aparece na janela; o pacote de testers, o `LEIA-ME.txt` e este manual usam o rótulo curto **alpha 1.1**. Ao relatar um problema, você pode mencionar os dois rótulos.

**Preciso de internet ou de instalar algo?**
Não para o uso normal. O executável já contém o Python, o backend e o frontend; a pasta `dados/` traz os arquivos de exemplo. A interface é local e não há chamadas a CDNs, fontes externas ou serviços de terceiros. O servidor escuta apenas em `127.0.0.1`.

**Meus dados são enviados para algum servidor externo?**
Não. O navegador envia o texto do CSV apenas para o servidor local do FILO MAID em `127.0.0.1`. Não há telemetria nem envio pela internet no fluxo da interface.

**Funciona no macOS ou Linux?**
O pacote de testers é um executável Windows. O projeto Python pode ser executado em outros sistemas por quem tem o código-fonte, mas isso não faz parte do pacote entregue nem deste roteiro de testes.

### 11.2 Arquivos, formatos e metadados

**Qual arquivo devo usar no primeiro teste?**
`dados/homologos_matriz_presenca.csv`, com os padrões e método A (CTMC) + MCMC. É o teste descrito em 4.2 e 10.1. O CSV longo `dados/homologos_frases_para_embedding.csv` também funciona nos modelos A/B porque tem a coluna `state`.

**O seletor de arquivos não mostra meu CSV. Por quê?**
O campo aceita `.csv` e `text/csv`. Confirme que o arquivo tem extensão `.csv` e que você navegou até a pasta correta. Se você editou em um programa que mudou a extensão, renomeie para `.csv`. O botão **Abrir pasta de dados** na janela do FILO MAID abre a pasta de exemplos.

**Posso editar os arquivos em `dados/`?**
Sim, são arquivos comuns; guarde uma cópia antes. Mas lembre-se: o aplicativo não lê a cópia externa do dicionário de frases embutido para a rota da matriz, nem a cópia externa das relações padrão. Para usar suas frases em modelos A/B, envie um CSV longo; para usar suas relações, envie o CSV de metadados. O app não grava nada em `dados/`.

**Por que o CSV longo tem 1.433 linhas se há 29 × 78 = 2.262 células e 831 vazias?**
As 2.262 células incluem 831 vazias, restando 1.431 componentes observados. Dois desses componentes são polimórficos e aparecem em duas linhas cada (um para cada estado), totalizando 1.433 linhas de observação. O CSV longo não usa `0|1` na coluna `state`; usa uma linha por estado.

**Por que a fusão mostra H=79 e os modelos A/B mostram H=78?**
No caminho A/B, `H` é o número de homólogos no catálogo do encoder (78). Na fusão legada, o backend infere `H` como o maior id de homólogo + 1 para reservar o índice 0; com ids de 1 a 78, isso dá 79. É uma convenção de implementação, não um homólogo extra. Os dados têm 78 homólogos. Veja 3.3.

**Posso acrescentar um homólogo ou estado novo usando a matriz?**
Não. A matriz depende do dicionário embutido (78 homólogos; estados 0/1/2 conforme o homólogo). Para dados novos, use o CSV longo, que traz `species,homologue,state,phrase,subject,predicate` no próprio arquivo; ajuste a dimensão do embedding se o número de estados por homólogo for maior. Para metadados, use um CSV de relação compatível.

**Posso mudar as frases do dicionário embutido?**
Para a rota da matriz, não diretamente: a cópia usada está dentro do executável. Para usar frases novas, monte um CSV longo com a coluna `phrase` e envie-o. Para a fusão, as frases vêm do CSV enviado (se for longo) ou do dicionário embutido (se for matriz). Editar `dados/homologos_frases_para_embedding.csv` não altera o dicionário interno.

**Por que meu CSV longo sem `state` funciona na fusão mas dá erro em A/B?**
Porque a fusão só precisa de `species,homologue,phrase` (e `weight` opcional), enquanto os modelos A/B precisam de estados discretos para as folhas e para os metadados de relação. Acrescente a coluna `state`; o erro exato é `ValueError: modelos A/B exigem CSV longo com coluna state (ou use a matriz)`.

**Enviei o arquivo de relações editado, mas os resultados não mudaram. Por quê?**
Verifique: (a) você clicou em **Gerar árvore** depois de enviar o arquivo? A tela não recalcula sozinha. (b) O arquivo foi realmente selecionado no campo de metadados? (c) A linha de `[geometria]` nos logs mudou? (d) O método é A ou B? A fusão legada ignora as relações. (e) O arquivo contém todas as linhas que você queria mudar (não apenas uma)? Um arquivo só com a linha do h1 deixa os outros 77 em `exclusive`. 

**Por que a caixa “usar as relações padrão” não tem efeito quando envio um arquivo?**
Porque o arquivo enviado tem precedência; a caixa só se aplica quando nenhum arquivo é enviado. Para usar o arquivo padrão, deixe o campo de metadados vazio e a caixa marcada.

**Posso usar um arquivo de relações com apenas alguns homólogos?**
Sim, mas os homólogos ausentes recebem a **relação padrão** escolhida no formulário (`exclusive`, por default), não as relações do arquivo padrão. Se você quer manter as relações padrão dos demais, envie o arquivo completo editado.

**O que é a coluna `note` do CSV longo? Ela é usada?**
É documental. O backend ignora `note` nos cálculos e na geometria. Ela descreve conflitos ou observações, como os dois componentes polimórficos. A coluna `states` dos metadados também não é uma nota: ela define a ordem dos estados para ordered/continuous.

**Posso usar o Excel para editar os arquivos?**
É possível, mas cuidado: o Excel pode alterar aspas, acentos e a codificação, e ao salvar como “CSV UTF-8” pode incluir BOM. O aplicativo espera UTF-8 sem BOM e o formato CSV descrito. Prefira um editor de texto que permita escolher UTF-8 sem BOM; sempre guarde uma cópia e confira o cabeçalho.

**Meu arquivo tem nomes de espécies com vírgula ou aspas. Como fazer?**
Use as regras de CSV: campos com vírgula ou aspas devem estar entre aspas duplas, e aspas internas são escritas em dobro. Os dados reais usam, por exemplo, `"""Aktiogavialis"" puertoricensis"` para o nome `"Aktiogavialis" puertoricensis`. Verifique o arquivo em um leitor de CSV se tiver dúvida.

**Posso repetir a mesma espécie em linhas diferentes da matriz?**
Não é recomendado: o app não verifica duplicidade e trata cada linha como um táxon separado. Use nomes únicos. No CSV longo, várias linhas para a mesma espécie são normais e representam observações de homólogos diferentes ou polimorfismo.

### 11.3 Resultados, árvore e suporte

**Por que o seletor “Consenso de maioria” está desabilitado?**
Na fusão legada nunca há consenso. No ML, o consenso só existe se o bootstrap for maior que 0. No MCMC, o consenso é calculado a partir das amostras pós-burn-in e normalmente está disponível. Verifique o resumo (`Bootstrap 0`) e os logs (`[suporte]`).

**Por que não aparece “Detalhes da busca e do modelo” na fusão?**
Esse bloco é específico dos modelos A/B (log-verossimilhança, estatísticas da busca, geometria e suporte). Na fusão não há busca por verossimilhança nem suporte; os detalhes estão na tabela de fusões e nos logs.

**Por que a árvore não tem comprimentos de ramo proporcionais ao desenho?**
O SVG é esquemático (um cladograma): a posição visual não codifica o comprimento do ramo. Os comprimentos reais aparecem nos tooltips (com 4 casas) e no JSON; no consenso e na fusão não há comprimentos de ramo.

**O seletor de outgroup muda a topologia ou a verossimilhança?**
Não. Ele reorienta a árvore para visualização (cria uma nova raiz na aresta do táxon escolhido). Nos modelos A/B, a raiz não altera a verossimilhança; na fusão, a parsimônia não ordenada é invariante. A contagem de passos de parsimônia não deve mudar (embora as transições e a orientação possam mudar de posição). O seletor só aceita táxons terminais.

**Por que meu enraizamento foi desfeito?**
Ao trocar a **Árvore exibida** (melhor/consenso), o seletor de raiz volta para **Raiz original**, pois a árvore base muda. Re-enraize novamente se desejar. Recarregar a página também perde o enraizamento e os resultados em tela.

**Por que o time-lapse não mostra o consenso nem a árvore re-enraizada?**
Porque os quadros do time-lapse são salvos durante a busca e representam a evolução da árvore principal (melhor árvore), não as alterações posteriores de visualização. O time-lapse também não roda as buscas de bootstrap do ML.

**Por que o time-lapse tem 15 quadros no ML se o padrão de quadros é 12?**
O limite de 12 é usado para amostrar quadros do MCMC e orientar os instantâneos do ML, mas o ML acrescenta quadros de início e melhor local por reinício e um quadro final. Com 2 reinícios, o exemplo de referência gerou 15 quadros. Na fusão, todos os rounds geram quadro, independentemente do limite. 

**Por que o suporte de clados só assume valores como 0,5 ou 1 no ML com bootstrap 2?**
Porque o suporte é a fração das réplicas de bootstrap que contêm o clado. Com 2 réplicas, só há 0, 0,5 e 1. Com B réplicas, os valores são múltiplos de 1/B. No MCMC, com 30 amostras, são múltiplos de 1/30 (arredondados na tela). Aumente o número de amostras/replicatas para uma resolução maior.

**Por que a log-verossimilhança do ML foi maior que a do MCMC padrão?**
As duas buscas exploram o espaço de árvores de formas diferentes e com esforços diferentes. No ensaio de referência, o MCMC padrão (200 passos) encontrou `-1234.58` e o ML padrão encontrou `-1096.96` para o mesmo modelo/dados/dimensão. Isso ilustra que uma busca curta pode não alcançar árvores melhores; não é uma comparação formal entre “MCMC vs. ML” nem prova de que um é sempre superior. Aumentar passos/reinícios e comparar várias seeds é mais informativo (veja 7.4, 7.5 e 9.4).

**Por que a busca MCMC mostra `trocas=0.000`?**
`trocas` é a taxa de aceitação das trocas de temperatura. Com poucos passos, temperaturas pouco separadas ou uma cadeia que não propõe trocas vantajosas, o valor pode ser 0. Não é um erro de execução; é um resultado da configuração. Se você precisar avaliar o efeito do parallel tempering, aumente o número de passos e/ou separe mais as temperaturas (`beta mínimo`) e acompanhe essa estatística. 

**O que significa `approximated_characters`?**
É a lista de homólogos em que o modelo B usou uma aproximação (por exemplo, vetor médio em vez de enumerar todas as combinações de estados polimórficos, ou caracteres sem variação afim). Se a lista não estiver vazia, aumente `max_state_combinations` ou reduza a complexidade dos polimorfismos, conforme o caso. O campo aparece nos **Detalhes da busca e do modelo** e no JSON.

**Posso comparar o resultado de uma execução com o de outra?**
Só com cuidado. Para comparar, mantenha os mesmos dados, ordem das espécies, parâmetros e `seed`; variações de seed, modelo, dimensão, features, relações ou subconjunto de caracteres produzem outro problema. Log-verossimilhanças de modelos diferentes (CTMC, BM, OU, fusão) não são comparáveis. O app não tem teste formal de seleção de modelo.

**Por que a árvore muda ao rodar duas vezes com a mesma configuração?**
Se a `seed` for a mesma, os dados e as opções forem os mesmos e a versão for a mesma, a execução deve ser reproduzível nesta build. As causas mais comuns de diferença são: seed diferente, arquivo/ordem de linhas diferente, opções ocultas alteradas no formulário (por exemplo, dimensão, relações), mudança de método/busca, arquivo de metadados diferente ou versão diferente do app. Verifique os logs (`[início]` e configuração) para confirmar o que foi realmente usado.

**Não vejo a árvore em imagem para exportar. Posso salvar o SVG?**
Não há botão de exportação de imagem/Newick na interface. Você pode salvar o JSON com **Baixar JSON**; nos modelos A/B, `result.newick` contém a árvore em Newick. O SVG está na página e pode ser inspecionado com as ferramentas do navegador, mas isso não é uma funcionalidade oferecida pelo app.

### 11.4 Desempenho, execução e mensagens de erro

**A execução está demorando muito e não há barra de progresso. Posso cancelar?**
Não há botão de cancelar nem progresso durante o cálculo. O status fica em “Lendo o arquivo e executando a inferência…” até o fim; o botão **Gerar árvore** fica desabilitado. Aguarde ou feche a janela/processo se precisar interromper. Reduza passos/itereções, use bootstrap 0, dimensões menores ou dados menores para testes rápidos. Fechar a aba do navegador não encerra o servidor, que pode continuar processando o pedido já iniciado.

**Mudei o método no formulário depois de gerar a árvore. Os resultados mudam sozinhos?**
Não. O formulário só é aplicado quando você clica em **Gerar árvore**. Alterar método/busca/opções não recalcula os resultados exibidos; eles continuam sendo os da última execução bem-sucedida até você gerar novamente. Confira sempre o status e os logs.

**A segunda execução falhou, mas a árvore anterior continua na tela. É um bug?**
Não. Em caso de erro, o status mostra a mensagem e os resultados da execução anterior permanecem visíveis. Confie no status de erro e nos novos logs; para evitar confusão, corrija o arquivo/opção e execute novamente. Se precisar, baixe o JSON antes de tentar outra configuração. 

**A página perdeu os resultados ao recarregar. Onde estão?**
Os resultados vivem apenas na página aberta; não há persistência no servidor nem no navegador. Recarregar ou fechar a aba perde a exibição. Baixe o JSON antes. O servidor continua ativo após recarregar; você pode executar de novo.

**Por que o resumo da fusão mostra `Backend numpy` se eu deixei `backend=auto`?**
Porque o executável não inclui Numba: `auto` usa NumPy. Se você escolher explicitamente `numba`, a execução falha com `ImportError: backend='numba' solicitado, mas numba nao esta instalado`. Use `auto` (ou `numpy`) nesta alpha.

**Por que o log da fusão mostra `backend=auto; pair_storage=auto` mas o resumo/JSON mostram valores diferentes?**
O log `[início]` registra os valores **solicitados**; o resumo (`Backend`) e o JSON (`stats.ordinal_backend`, `stats.pair_storage`) registram o que foi efetivamente usado (`numpy`, `dense`, etc.). As duas informações são úteis: a primeira diz o que você pediu, a segunda o que o backend escolheu.

**Mensagens de erro comuns e como resolver:**

| Mensagem (após o prefixo `Erro: `) | Causa provável | Solução |
|---|---|---|
| `Escolha um arquivo CSV.` | Nenhum arquivo selecionado | Selecione um CSV `.csv` |
| `ValueError: CSV vazio` | Arquivo sem conteúdo/cabeçalho | Verifique o arquivo e a codificação |
| `ValueError: cabecalho de homologo invalido: '<valor>' (use inteiros)` | Cabeçalho da matriz com coluna não inteira | Use ids inteiros de homólogos ou mude para formato longo |
| `ValueError: estados sem frase no dicionario embutido: ...` | Matriz com estado que não existe no dicionário (rota fusão) | Use um estado do dicionário ou um CSV longo |
| `ValueError: estados sem frase no catalogo embutido: ...` | Matriz com estado que não existe no catálogo (modelos A/B) | Use um estado do dicionário ou um CSV longo |
| `ValueError: modelos A/B exigem CSV longo com coluna state (ou use a matriz)` | CSV longo sem `state` enviado para A/B | Acrescente `state` ou use a matriz |
| `ValueError: metadados devem ter colunas homologue e relation` ou `ValueError: linha de metadados sem homologue ou relation` | Metadados com cabeçalho/linha malformada | Corrija o cabeçalho/linha |
| `ValueError: homologo repetido nos metadados: N` | Mesmo homólogo em duas linhas | Remova a duplicata |
| `ValueError: relacao de estado invalida: '<valor>'; use exclusive, ordered ou continuous` | Relação com grafia inválida | Corrija para uma das três (ou alias aceito) |
| `ValueError: min_pair_shared nao pode exceder min_shared: ...` | Filtros da fusão incoerentes | Ajuste para `min_pair_shared <= min_shared` |
| `ValueError: dimensao ... insuficiente para ... estados ...` | `embed_dim` menor que o número de estados de algum homólogo | Aumente a dimensão do embedding |
| `ValueError: componente polimorfico ...; use polymorphism='mean', 'missing' ou 'distribution'` | Fusão com `polimorfismo=error` e componente com mais de uma frase | Troque a política de polimorfismo ou corrija os dados |
| `ValueError: nenhum homologo variavel com estados observados suficiente para os modelos A/B` | Todos os homólogos foram filtrados (poucas espécies/estados) | Verifique os estados e o formato; use dados com variação |
| `ImportError: backend='numba' solicitado, mas numba nao esta instalado` | Backend Numba explícito nesta build sem Numba | Use `auto` ou `numpy` |
| Erro de conexão / falha de `fetch` (mensagem do navegador) | Janela/servidor do FILO MAID fechado ou porta mudou | Reabra o app, use a URL atual e tente novamente |

**Por que a fusão terminou com `Stopped: no_candidates` ou com mais de uma árvore?**
Porque não havia mais nenhuma tripla elegível (por exemplo, os filtros `min_shared`/`min_pair_shared` são altos para dados muito esparsos) ou você definiu `max_rounds`. O resultado pode ser uma floresta (várias raízes). Reduza os filtros/limite ou verifique os dados; não é necessariamente um erro de execução.

**Posso usar `max_rounds` para acelerar?**
Sim. Preenchê-lo limita o número de fusões e o processo para com `max_rounds`. A árvore resultante pode ser incompleta (floresta) e não deve ser interpretada como uma hierarquia completa. Deixe em branco para executar todas as rodadas.

**Onde está o arquivo JSON baixado?**
Normalmente na pasta **Downloads** do navegador, com o nome `resultado-filomaid.json` (o navegador pode acrescentar um sufixo). A interface não informa o caminho exato; use a pasta de downloads configurada no seu navegador. Se nada foi baixado, verifique se havia um resultado na tela (o botão só funciona após uma execução) e se o navegador não bloqueou o download.

**Por que o JSON não contém meu CSV?**
Por escolha de implementação, o JSON guarda o resultado da inferência (árvore, logs, time-lapse, estatísticas), não o texto bruto dos arquivos de entrada. Guarde separadamente o CSV e o arquivo de metadados para reproduzir. O JSON inclui `labels`, `input` e a geometria/relações usadas, o que ajuda a auditar.

**O que fazer se a página ou a janela travar?**
Se o cálculo estiver apenas demorando, o status não avança e o botão fica desabilitado; aguarde. Se o app estiver realmente travado, feche a janela pelo X (ou encerre o processo `filomaid.exe` no Gerenciador de Tarefas) e abra novamente. Não feche a janela no meio de uma execução se quiser o resultado; não há recuperação automática de uma execução interrompida.

### 11.5 Interpretação e escopo

**Os valores de suporte são probabilidades posteriores?**
Não da forma como um MCMC bayesiano formal faria. No MCMC do app, são frequências de clados nas amostras após o burn-in; no ML com bootstrap, são frequências nas réplicas de bootstrap (reamostragem de caracteres). Leia os números como medidas de recorrência na busca/réplicas obtidas, com as limitações de amostragem e de busca. O consenso é uma regra de maioria (limiar 0,5), não uma árvore de credibilidade.

**Posso usar o resultado em uma publicação?**
Esta é uma alpha de testes; a adequação científica dos modelos, o esforço de busca e o suporte devem ser avaliados por você e pelo projeto. O manual documenta o comportamento do aplicativo, não valida cientificamente os resultados. Para qualquer uso formal, registre versão, dados, metadados, parâmetros, seed e logs, e considere análises complementares.

**Há limite de tamanho dos dados?**
Não há um número fixo nos formatos, mas o custo cresce com espécies, homólogos, dimensão, número de triplas e passos/reinícios. Esta alpha foi testada principalmente com os dados de referência (29 espécies, 78 homólogos); conjuntos muito maiores podem ficar lentos ou consumir bastante memória. Use um teste pequeno primeiro.

### 11.6 Cuidados ao mudar o número de espécies/homólogos
- A relação padrão embutida tem 78 homólogos; para novos ids, os homólogos sem metadados caem na relação padrão.
- A matriz embutida não tem frases para estados/homólogos novos; use o CSV longo.
- Ajuste `embed_dim` se algum homólogo tiver mais estados que a dimensão.
- O resumo `H` dos modelos A/B refletirá o catálogo do encoder (na matriz, o catálogo embutido completo de 78); em CSV longo, refletirá os homólogos presentes no arquivo.
- Não use o seletor de outgroup com um táxon que não exista na árvore; ele lista apenas as espécies do resultado.

## 12. Limitações conhecidas desta alpha

Esta seção reúne as limitações que afetam a interpretação dos resultados. Algumas já foram mencionadas nas seções anteriores; aqui elas estão consolidadas para orientar o teste e o relato de problemas.

### 12.1 Executável, empacotamento e servidor

- O executável **não é assinado digitalmente**; o SmartScreen pode alertar. A assinatura é um item fora do escopo desta alpha.
- O formato **onefile** do PyInstaller descompacta componentes em uma pasta temporária e pode demorar alguns segundos na abertura; ele não é um instalador e não cria atalhos nem associações.
- **Numba não está incluído no executável.** O backend `auto` usa NumPy; a opção explícita `numba` na fusão falha. O resumo `Backend` mostra `numpy`.
- O servidor local não tem autenticação e não deve ser exposto em rede; o launcher normal o mantém em `127.0.0.1`. Não há suporte a multiusuário ou controle de acesso.
- Não há atualização automática, licenciamento, telemetria ou canal de suporte dentro do app.
- O pacote de testers não inclui o código-fonte, os scripts de build nem o ambiente Python; inclui apenas o executável, o LEIA-ME, os dois arquivos deste manual e a pasta `dados/`.

### 12.2 Interface e persistência

- **Não há persistência de execuções.** Resultados, logs, time-lapse e a seleção de arquivos vivem apenas na página aberta. Recarregar, fechar a aba ou encerrar o app perde a exibição. O único registro persistente é o JSON baixado por **Baixar JSON**.
- Os logs e o time-lapse são gerados **após** a análise terminar; não há transmissão em tempo real, barra de progresso ou estimativa de tempo durante o cálculo.
- **Não há botão de cancelar** uma execução em andamento. O botão **Gerar árvore** fica desabilitado; fechar a janela encerra o servidor, mas não há recuperação de uma execução interrompida.
- Se uma execução subsequente falhar, os resultados da execução anterior permanecem na tela; o status mostra o erro. Não há botão de limpar resultados nem de resetar o formulário para os padrões (recarregar a página limpa a exibição, mas o navegador pode preservar alguns valores digitados).
- Em um erro, o status exibe o tipo e a mensagem do servidor; não há ajuda contextual por campo nem validação amigável de todos os formatos antes do envio.
- **Não há botão para exportar a árvore em PNG/SVG** nem para baixar Newick pela interface. O JSON inclui `newick` nos modelos A/B; a fusão não fornece Newick. O desenho SVG é esquemático: os comprimentos de ramo não são usados como escala visual, e o suporte/score aparecem em tooltips e tabelas.
- A tabela **Suporte de clados** na interface mostra no máximo 60 clados; o JSON tem a lista completa. A visualização de uma árvore com muitas espécies pode exigir rolagem horizontal e os rótulos inclinados podem dificultar a leitura.
- O seletor de outgroup só aceita táxons terminais (folhas); não é possível escolher um nó interno como raiz. O re-enraizamento é apenas visual e pode ser desfeito ao trocar a árvore exibida ou recarregar.
- O time-lapse usa intervalo fixo de 5 segundos por quadro; não há controle de velocidade nem de avanço/retrocesso quadro a quadro. O time-lapse não reflete a troca para consenso nem o re-enraizamento, e não anima as buscas de bootstrap.

### 12.3 Dados, formatos e validação

- A rota da **matriz** depende do dicionário de frases embutido. Não é possível adicionar homólogos ou estados novos pela matriz; para isso, use o CSV longo. Editar `dados/homologos_frases_para_embedding.csv` não altera o dicionário interno usado pela matriz.
- A rota A/B com CSV longo **exige a coluna `state`**; o app não infere estados a partir da frase. O CSV longo entregue tem essa coluna, mas arquivos próprios precisam incluí-la.
- A **coluna `note`** é ignorada nos cálculos; ela é documental. O app não valida se as notas estão coerentes com os estados.
- **Não há verificação de nomes de espécies duplicados**; duas linhas com o mesmo nome viram dois táxons. A ordem das espécies/homólogos pode influenciar a busca estocástica; para reproduzir, preserve a ordem.
- **BOM e codificação:** CSVs em UTF-8 sem BOM são o formato esperado; BOM pode quebrar o reconhecimento do cabeçalho, e outra codificação pode corromper acentos e frases. O app não tenta adivinhar a codificação nem converter.
- **Metadados de relação:** só se aplicam aos modelos A/B. O arquivo enviado tem precedência sobre o padrão, e homólogos ausentes caem na relação padrão, não no arquivo padrão. A classificação das relações é fornecida/edita por você; o app **não infere** a relação (`exclusive`/`ordered`/`continuous`) a partir dos dados.
- **Um único texto por (homólogo, estado) no A/B:** o catálogo indexa por (homólogo, estado); se o mesmo par tiver frases diferentes em linhas diferentes, prevalece a última lida. Para a fusão, cada registro mantém a própria frase e o tratamento de polimorfismo é escolhido no formulário.
- A matriz usa pesos iguais para estados de uma célula polimórfica e o CSV longo não tem coluna `weight` no arquivo entregue; pesos personalizados só entram se você acrescentar a coluna em um CSV longo próprio.
- **Sem imputação:** dados ausentes não são preenchidos. Nos modelos A/B, caracteres com menos de duas espécies ou um único estado observado são omitidos; na fusão, a política de ausentes é limitada a `available`/`penalize` com penalidade e filtros de overlap definidos no formulário.
- Polimorfismos com muitas combinações podem ser aproximados no modelo B (`approximated_characters`), e o limite é `max_state_combinations`. A fusão pode usar amostragem determinística em excesso de combinações; isso não é exibido como um aviso detalhado na tela, mas pode constar nos dados.
- Não há validação contra esquemas externos, ontologias ou bancos de dados; o app confia no conteúdo dos CSVs.

### 12.4 Encoder geométrico e suposições

- O encoder é **leve e determinístico**: features textuais com hash (palavras e n-gramas de caracteres 3–5), IDF e SVD. Ele **não é um transformer** nem um modelo de linguagem semântico; a similaridade depende do vocabulário e da redação.
- A interface **não oferece** escolha de provedor externo de embeddings (por exemplo, um modelo de frases via API). O projeto prevê provedores plugáveis na biblioteca, mas o fluxo web desta alpha usa o encoder geométrico próprio nos modelos A/B e o baseline de hashing na fusão.
- A geometria é **rígida** por relação: em `exclusive`, os deslocamentos dos estados são ortogonais; em `continuous`, formam um simplex regular; em `ordered`, posições igualmente espaçadas em uma reta. As direções/ângulos não são aprendidos livremente dos dados. Em `exclusive` e `continuous`, com escala uniforme/comum, as distâncias entre pares de estados do mesmo homólogo são equidistantes; em `ordered`, as distâncias são graduadas. Com a política `semantic`, magnitudes variam conforme o texto (exceto a escala comum em `continuous`), o que pode alterar distâncias mantendo a geometria canônica.
- A **redação** influencia a orientação do bloco, a âncora do sujeito e as magnitudes. Frases diferentes para o mesmo estado (no A/B, a última prevalece) podem mudar os resultados; a âncora comum cancela nas diferenças usadas pela verossimilhança e não é um carácter adicional.
- Para caracteres binários, a geometria é essencialmente uma **reparametrização** 0/1; o ganho informativo maior está em caracteres com três ou mais estados e na representação da similaridade entre descrições. A utilidade semântica do encoder não foi validada contra embeddings de referência neste manual.
- O agrupamento por `subject` compartilha rotação entre homólogos do mesmo sujeito. Nos dados de referência há 78 sujeitos para 78 homólogos, ou seja, não há compartilhamento entre homólogos diferentes. Com dados novos, sujeitos escritos de forma diferente não são reconhecidos como iguais.
- `embed_dim` deve ser maior ou igual ao número de estados de cada homólogo; a interface permite 4–2048. Aumentar dimensões/features pode aumentar o tempo e não garante melhora biológica.

### 12.5 Modelos, buscas e inferência

- MCMC e simulated annealing são **buscas heurísticas**; não garantem o ótimo global exato e podem ficar presas em regiões de baixa verossimilhança. O espaço de topologias cresce muito rápido com o número de espécies.
- Não há diagnóstico formal de convergência (ESS, R-hat, autocorrelação) na interface; o trace do MCMC é uma amostragem esparsa da cadeia fria. O suporte e o consenso do MCMC são frequências empíricas de amostras pós-burn-in, não uma probabilidade posterior rigorosa.
- O parallel tempering pode ter taxa de troca baixa ou zero em configurações curtas. O app mostra a taxa, mas não ajusta automaticamente temperaturas/step para melhorá-la.
- O ML usa resfriamento simulado e reinícios, com probabilidades NNI/SPR não ajustáveis na interface; não há garantia de ótimo global. As varreduras de ramo otimizam comprimentos por busca coordenada simples.
- O bootstrap do ML reamostra **caracteres (homólogos)**, não sítios, e as árvores de bootstrap não passam por varredura de ramo nesta alpha; as réplicas individuais não são mostradas. Com poucas réplicas, o suporte é grosseiro; o valor padrão é 0 (sem suporte).
- Não há **seleção de modelo** (AIC/BIC, testes de razão de verossimilhança), relógio molecular, taxa variável entre sítios/partições, modelos de substituição de DNA/proteínas, estimativa de erro de medição ou hierarquia bayesiana completa. Os dados são tratados como estados/homólogos e descrições, não como alinhamentos de sequência.
- As log-verossimilhanças de CTMC, BM e OU não são diretamente comparáveis entre si, nem entre execuções com modelos, dimensões, features, relações ou filtros de caracteres diferentes. A fusão não tem verossimilhança; seus escores não são comparáveis aos valores de A/B. O manual não apresenta um teste formal de qual método é “correto”.
- Dados ausentes e caracteres sem variação alteram o conjunto efetivamente usado; os valores de log-verossimilhança e os suportes dependem desse conjunto. Compare execuções com o mesmo conjunto e a mesma configuração.
- A `seed` controla as buscas estocásticas; a mesma `seed` reproduz o resultado nesta versão, mas não garante que o resultado seja o ótimo nem que versões futuras se comportem igual.

### 12.6 Fusão aglomerativa legada

- É uma **heurística de agrupamento hierárquico**, não um modelo evolutivo. Não fornece verossimilhança, suporte de clados, consenso, bootstrap, amostragem ou intervalos.
- Os escores (`geo + lambda × ordinal`) são critérios internos de escolha de triplas; **não são verossimilhanças** e não devem ser comparados aos resultados dos modelos A/B.
- A árvore resultante é ternária (três filhos por fusão) e pode terminar como floresta se `max_rounds`/`no_candidates` interromperem o processo. A parsimônia é apenas anotação.
- A fusão usa o provedor de **feature hashing** (baseline não semântico), não o encoder geométrico restrito; os metadados de relação e as opções A/B são ignorados. O executável não tem Numba; o backend efetivo é NumPy.
- O resumo mostra `H = maior id + 1` (79 nos dados de referência), uma convenção de índices que pode confundir com a quantidade real de homólogos (78).
- Com dados grandes, o número de triplas candidatas e o uso de memória podem crescer; `pair_storage`, `min_shared`/`min_pair_shared` e o orçamento de memória influenciam o desempenho. Esta alpha não expõe um planejamento de memória na interface.

### 12.7 Escopo desta versão

- Esta alpha foi preparada e testada principalmente com os dados de referência de 29 espécies e 78 homólogos (1.433 registros). Outros conjuntos são aceitos pelos formatos, mas o desempenho e a estabilidade não foram validados por este manual em larga escala.
- A validação científica dos modelos para uma pergunta biológica específica está fora do escopo do manual e do pacote de testers; o manual documenta o comportamento do software.
- Os logs, tempos e valores de referência foram obtidos em um ambiente de desenvolvimento (NumPy, sem Numba). O executável Windows usa a mesma lógica, mas tempos e detalhes numéricos podem variar com a build, a máquina e o ambiente.
- O operador deve revisar os dados, as relações e as opções antes de interpretar resultados; o app não corrige conflitos taxonômicos, notas de catálogo ou classificações questionáveis (por exemplo, as duas células polimórficas dos dados de referência).

## 13. Glossário

### 13.1 Dados e formato

- **Espécie / táxon:** linha da matriz ou nome em `species`; unidade terminal da árvore.
- **Homólogo:** coluna/carácter do catálogo, identificado por um inteiro; nos dados de referência, 1 a 78.
- **Estado:** valor discreto de um homólogo (por exemplo, `0`, `1`, `2`).
- **Matriz:** formato em que cada linha é uma espécie, cada coluna é um homólogo e cada célula contém o estado (ou vazio).
- **Formato longo:** CSV com uma observação por linha (`species,homologue,state,phrase[,weight]`), com colunas adicionais de sujeito/predicado/nota.
- **Polimorfismo:** mesma espécie com mais de um estado para o mesmo homólogo; na matriz aparece como `0|1`; no CSV longo, como linhas múltiplas.
- **Dado faltante / wildcard:** ausência de observação (célula vazia ou linha ausente); nos modelos A/B entra como faltante na verossimilhança; na parsimônia é tratado como conjunto de todos os estados.
- **subject:** estrutura anatômica que agrupa homólogos para o encoder geométrico (coluna opcional no formato longo; vem do dicionário na matriz).
- **predicate:** descrição do estado dentro do sujeito, usada na geometria; opcional no CSV longo.
- **phrase:** descrição textual do estado, base do embedding/encoder.
- **weight:** peso opcional da observação; deve ser finito e > 0; não existe no arquivo entregue.
- **note:** campo documental ignorado pelo app.
- **H:** número de homólogos; na fusão legada é calculado como maior id + 1; nos modelos A/B é o tamanho do catálogo do encoder.
- **e / dim:** dimensão dos vetores (embedding).

### 13.2 Encoder e geometria

- **Embedding:** vetor numérico que representa um texto/estado.
- **Feature hashing:** truque que mapeia tokens em posições fixas de um vetor; usado no baseline da fusão.
- **IDF:** ponderação que reduz o peso de tokens muito frequentes no corpus.
- **SVD:** decomposição matricial usada para projetar as features em dimensão menor.
- **Encoder geométrico:** procedimento próprio do FILO MAID que combina features hashed + IDF + SVD com geometria canônica por relação e âncoras por sujeito.
- **Relação `exclusive`:** estados em direções ortogonais; típica de alternativas qualitativas.
- **Relação `ordered`:** estados em posições igualmente espaçadas em uma reta; típica de caracteres ordinais/merísticos.
- **Relação `continuous`:** estados nos vértices de um simplex regular (distância máxima entre pares); típica de traços quantitativos contínuos.
- **Política `semantic`:** magnitudes derivadas do texto (com recorte); **`uniform`:** magnitudes iguais (escala 1), mantendo orientação/âncora derivadas do texto.
- **Âncora:** vetor do sujeito somado a todos os estados do grupo; comum e cancelado nas diferenças entre estados.
- **Rotação de grupo:** transformação ortonormal compartilhada por homólogos do mesmo sujeito.

### 13.3 Modelos e verossimilhança

- **CTMC:** processo de Markov em tempo contínuo; modelo A, com matriz de taxas Q derivada dos embeddings.
- **Q / taxas:** matriz de taxas de transição entre estados; `q_st` para s≠t e diagonal negativa.
- **Kernel gaussiano / uniforme:** forma de calcular as taxas no CTMC (`exp(-distância²/(2σ²))` ou taxas iguais).
- **Poda de Felsenstein:** algoritmo para calcular a verossimilhança de uma árvore percorrendo-a das folhas para a raiz.
- **Log-verossimilhança:** logaritmo da verossimilhança da árvore; maior (menos negativo) é melhor dentro de comparações válidas.
- **BM (movimento browniano):** modelo B de traço contínuo em que a covariância depende das distâncias na árvore; variância perfilada.
- **OU (Ornstein–Uhlenbeck):** modelo B com covariância `exp(-alpha × distância)` e média estimada por GLS; `ou_alpha` controla a intensidade da atração.
- **Perfilação:** estimativa analítica de um parâmetro (por exemplo, variância) que é “concentrada” na verossimilhança, em vez de amostrada.
- **max_state_combinations:** limite de combinações de estados polimórficos enumeradas no modelo B; acima disso, usa-se aproximação.
- **approximated_characters:** homólogos em que o modelo B usou aproximação (por exemplo, vetor médio).
- **Caracteres usados:** homólogos efetivamente incluídos na verossimilhança após filtros de observações/estados.

### 13.4 Busca, suporte e estatística

- **MCMC:** Markov chain Monte Carlo; amostragem de árvores/parâmetros segundo a posteriori (com prior), usada para explorar incerteza.
- **Parallel tempering (PT):** MCMC com várias cadeias em temperaturas diferentes, com trocas periódicas; ajuda a escapar de ótimos locais.
- **Temperatura / beta:** fator que “aquece” a distribuição; beta=1 é a cadeia fria; `beta mínimo` é a menor temperatura da grade.
- **Burn-in:** passos iniciais descartados antes de coletar amostras.
- **Amostra:** árvore da cadeia fria coletada após o burn-in; usada para suporte/consenso.
- **NNI (nearest-neighbor interchange):** movimento local que troca subárvores vizinhas.
- **SPR (subtree prune and regraft):** movimento que poda uma subárvore e a reconecta em outro lugar.
- **Prior de ramos:** penalidade suave sobre comprimentos (log-normal) usada no MCMC e no annealing.
- **Simulated annealing:** busca com temperatura decrescente que aceita pioras ocasionalmente no início para explorar.
- **ML:** máxima verossimilhança; busca por árvores de maior verossimilhança.
- **Reinício:** nova busca independente no ML; a melhor entre elas é a melhor árvore.
- **Varredura de ramo:** etapa de otimização coordenada dos comprimentos de ramo no ML.
- **Bootstrap:** reamostragem (aqui, de caracteres/homólogos) para obter suporte; só no ML quando solicitado.
- **Clado:** grupo formado por uma espécie e todos os seus descendentes (ou, aqui, um subconjunto de táxons correspondente a uma bipartição).
- **Suporte:** frequência de um clado nas amostras (MCMC) ou nas réplicas de bootstrap (ML).
- **Consenso de maioria:** árvore que aceita clados com suporte ≥ 0,5, podendo ter politomias; não tem comprimentos de ramo.
- **Parsimônia de Fitch/Sankoff:** método de anotar mudanças de estado em uma árvore com custo mínimo; aqui, caracteres não ordenados, custo 1.
- **Passo:** uma mudança de estado inferida por parsimônia; o total aparece no resumo.
- **Topologia:** estrutura de agrupamentos da árvore, independente dos comprimentos e da raiz exibida.
- **Nó interno / folha:** ancestral inferido / táxon terminal.
- **Árvore binária / ternária:** nó com dois / três filhos; modelos A/B têm topologias binárias; a fusão tem nós ternários.
- **Newick:** formato textual de árvore; disponível em `result.newick` nos modelos A/B e não na fusão.
- **Outgroup / re-enraizamento:** escolha de um táxon para orientar a raiz; aqui é apenas visual.

### 13.5 Fusão legada e interface

- **Fusão legada:** caminho aglomerativo hierárquico baseado em escores, sem verossimilhança.
- **Rodada:** uma fusão de três componentes em um novo nó.
- **Tripla:** conjunto de três componentes fundidos em uma rodada.
- **Vivas:** componentes ainda vivos ao final; cada fusão reduz o número de vivas em 2.
- **Score:** escore combinado da tripla na fusão (`geo + lambda × ordinal`), expectativa sobre distribuições; não é verossimilhança.
- **Geo / ordinal:** componentes geométrico e ordinal do score.
- **Lambda:** peso do componente ordinal no score.
- **Overlap:** medida de compartilhamento de homólogos entre componentes; usada em penalidades/filtros opcionais.
- **min_shared / min_pair_shared:** mínimos de homólogos compartilhados para elegibilidade de triplas/pares.
- **Máscara union / intersection:** como o representante fundido combina os suportes dos componentes.
- **Centroid / medoid:** representante fundido por média dos observados ou por membro representativo.
- **pair_storage:** tabela de pares densa, esparsa ou automática.
- **Backend:** implementação dos kernels ordinais/triângulos (`numpy` no exe; `numba` não incluído).
- **Stopped:** motivo de parada da fusão (`alive<3`, `max_rounds`, `no_candidates`).
- **Launcher:** janela Tkinter que inicia o servidor local e abre o navegador.
- **Servidor local:** servidor HTTP em `127.0.0.1` que serve a interface e executa as APIs.
- **Logs:** linhas de texto geradas pelo backend e exibidas na aba homônima.
- **Time-lapse:** reprodução dos quadros salvos da construção da árvore (5 s por quadro).
- **Seed:** semente do gerador aleatório; controla a busca estocástica.
- **JSON:** arquivo de resultado baixado; contém árvore, logs, time-lapse, estatísticas etc.
- **Alpha 1.1:** designação curta desta distribuição de testes; a versão interna exibida na janela é `1.1.0-alpha.1`.

## 14. Apêndices

### 14.1 Apêndice A — checklist de aceite sugerida para testers

Use esta lista como roteiro de teste. Marque cada item como OK, falha ou observação; guarde o JSON e os logs dos casos que falharem.

| # | Área | Procedimento | Critério de aprovação | Resultado |
|---:|---|---|---|---|
| 1 | Abertura | Extrair o ZIP em pasta local, executar `filomaid.exe`, lidar com o SmartScreen | Janela do FILO MAID aparece; URL local exibida; navegador abre ou **Abrir no navegador** funciona | |
| 2 | Launcher | Testar **Copiar link**, **Abrir pasta de dados** e **Encerrar** | Link copiado; pasta `dados` aberta; servidor encerrado ao encerrar | |
| 3 | Fluxo padrão | Roteiro A (matriz, A — CTMC, MCMC, padrões) | Conclui sem erro; resumo com 29 espécies, H=78, e=128, 78 caracteres e log-likelihood; árvore SVG com 29 folhas | |
| 4 | Aba Árvore | Hover em folhas/nós; expandir transições e detalhes da busca | Tooltips corretos; transições presentes; detalhes com `geometry` e `search_stats`; tabela de suporte coerente | |
| 5 | Logs MCMC | Conferir início, geometria, configuração, passos, aceitação, busca, suporte | Valores batem com os parâmetros do formulário; relações 58/3/17; amostras=30 com os padrões | |
| 6 | Time-lapse MCMC | Abrir a aba; pausar, reproduzir, reiniciar; aguardar o final | Reprodução inicia ao abrir; intervalo de 5 s; para no último quadro; botões funcionam | |
| 7 | Outgroup | Escolher `Alligator mississipiensis` e voltar a **Raiz original** | Status de sucesso; topologia inalterada; logL inalterado; raiz restaurada | |
| 8 | Melhor/consenso | No MCMC, alternar **Árvore exibida**; tentar baixar JSON depois | Consenso exibido com politomias/suporte; seletor de raiz redefinido; JSON reflete a árvore atual | |
| 9 | JSON | Baixar e inspecionar o JSON do MCMC | Contém `model`, `search`, `input`, `labels`, `tree`, `consensus`, `logs`, `timeline`, `result`; `result.newick` presente | |
| 10 | Fusão legada | Roteiro B | 14 rodadas no ensaio de referência; H=79; sem consenso; tabela de fusões; 16 quadros no time-lapse | |
| 11 | Relação | Roteiro C (h1 exclusive→continuous) | Log com `continuous=18, exclusive=57, ordered=3`; arquivo incompleto cai em `exclusive=78` | |
| 12 | ML/bootstrap | Roteiro D (bootstrap 2 e 0) | Com 2: consenso habilitado, suporte/consenso nos logs; com 0: sem consenso e seletor desabilitado | |
| 13 | Modelo B | Roteiro E (BM e OU com passos reduzidos) | Ambos executam; rótulos e logs mudam para `bm`/`ou`; `ou_alpha` disponível | |
| 14 | Dois formatos | Roteiro F (matriz vs. CSV longo) | Mesmos resultados com mesmos parâmetros/seed; `n_records=1433`; CSV longo aceito em A/B | |
| 15 | Erros | Roteiro G (pelo menos: sem arquivo, longo sem state, relação inválida, numba, min_pair) | Mensagens claras; app continua utilizável após o erro; resultados antigos não são confundidos com sucesso | |
| 16 | Persistência | Recarregar a página; fechar a aba; reabrir pelo launcher | Resultados perdidos ao recarregar; servidor continua se a janela permanecer; fecha com **Encerrar** | |
| 17 | Versão | Conferir a versão na janela e o rótulo alpha 1.1 | Janela mostra `1.1.0-alpha.1`; manual/pacote usam alpha 1.1; relato registra os rótulos | |

**Como reportar um problema (sugestão):**

- Informe a versão do pacote (alpha 1.1) e, se possível, a string interna exibida na janela (`1.1.0-alpha.1`), o Windows e o navegador.
- Diga exatamente quais arquivos foram enviados (matriz, CSV longo, metadados, versões editadas) e anexe cópias ou descreva as alterações.
- Liste os valores do formulário: método, busca, dimensão, seed, metadados, passos, burn-in, bootstrap etc.
- Escreva os passos para reproduzir, o resultado esperado e o resultado observado.
- Anexe o JSON baixado, copie o conteúdo da aba **Logs da reconstrução** e, se possível, uma captura de tela (incluindo o status).
- Se o erro for de dados, informe a linha/coluna/célula e a mensagem exibida no status.

Modelo curto de relato:

```text
Versão: alpha 1.1 (janela: 1.1.0-alpha.1)
Arquivo(s): homologos_matriz_presenca.csv; relações padrão
Opções: método A; busca MCMC; passos 200; burn-in 50; seed 0; embed_dim 128
Passos: ...
Esperado: ...
Obtido: ...
Logs: (colar)
Anexos: resultado-filomaid.json; captura de tela
```

### 14.2 Apêndice B — testes pela API HTTP local (opcional)

Para testers técnicos, a interface usa uma API HTTP simples no servidor local. Os endpoints são:

| Método | Caminho | Corpo/uso | Resposta |
|---|---|---|---|
| GET | `/api/health` | — | JSON `{"ok": true}` |
| GET | `/` | — | Página da interface (`index.html`) |
| GET | `/app.js`, `/styles.css` | — | Arquivos estáticos do frontend |
| POST | `/api/tree` | JSON com `csv_text`, `relations_csv` (opcional) e `options` | Objeto de resultado usado pela interface (árvore, logs, timeline, result etc.) |
| POST | `/api/reroot` | JSON com `csv_text`, `tree` e `root_id` | `{"ok": true, "tree": ...}` |

- Em caso de erro, os endpoints POST devolvem HTTP 400 com `{"ok": false, "error": "<Tipo>: <mensagem>"}`. O frontend transforma isso em `Erro: ...`.
- O endpoint `/api/health` é útil para confirmar que o servidor subiu (por exemplo, ao executar `filomaid.exe --no-gui --no-browser --port 8765`).
- O servidor não tem autenticação e escuta em `127.0.0.1` por padrão. Não o exponha em rede; testes pela API devem ser feitos na mesma máquina.
- A interface envia explicitamente todas as opções do formulário. Se você chamar a API diretamente e omitir chaves, o backend aplica **defaults internos que podem diferir dos defaults da interface** (por exemplo, o webapp usa 400 passos MCMC se `mcmc_steps` não for enviado, enquanto o formulário envia 200). Para reproduzir uma execução da interface via API, envie as mesmas opções ou use o JSON/logs da própria interface como referência.
- Exemplo de verificação de saúde (servidor iniciado em `--no-gui --no-browser --port 8765`):

```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/health
```

- Exemplo de chamada curta de `/api/tree` com a matriz e modelo A/MCMC de 5 passos:

```powershell
$body = @{
  csv_text = Get-Content -Raw -Encoding UTF8 .\dados\homologos_matriz_presenca.csv
  relations_csv = ""
  options = @{ model = "ctmc"; search = "mcmc"; mcmc_steps = 5; mcmc_burnin = 1; seed = 0 }
} | ConvertTo-Json -Depth 6
Invoke-RestMethod -Uri http://127.0.0.1:8765/api/tree -Method Post `
  -ContentType "application/json" -Body $body
```

O exemplo acima é uma chamada curta de fumaça; ele não reproduz necessariamente os valores padrão da interface se outros campos forem omitidos (veja o aviso anterior).

### 14.3 Apêndice C — rastreabilidade, verificação e reconstrução do pacote

**Arquivos inspecionados para elaborar este manual:**

| Arquivo | Papel principal |
|---|---|
| `frontend/index.html` | Estrutura do formulário, grupos de opções, abas e controles de resultado |
| `frontend/app.js` | Montagem das opções enviadas, renderização da árvore, abas, time-lapse, re-enraizamento, download |
| `frontend/styles.css` | Estilos da interface |
| `filomaid/webapp.py` | Servidor HTTP, parsers de CSV, orquestração, anotação de parsimônia, re-enraizamento, logs e time-lapse |
| `filomaid/launcher.py` | Janela Tkinter, servidor local em thread, botões, abertura do navegador, encerramento |
| `filomaid/__init__.py` | Versão interna do pacote (`1.1.0-alpha.1`) |
| `filomaid/geometry.py` | Parser de metadados, encoder geométrico (features, IDF, SVD, sujeitos, relações, normas) |
| `filomaid/likelihood.py` | Dataset de caracteres, modelo A (CTMC) e modelo B (BM/OU), filtros e verossimilhanças |
| `filomaid/tree_search.py` | MCMC com PT, ML com annealing, bootstrap, suporte, consenso, conversão para exibição, Newick |
| `filomaid/state_data.py` | Parsers de matriz/longo para A/B, catálogo de frases e observações |
| `filomaid/config.py` | Configuração e validação da fusão legada |
| `filomaid/embeddings.py` | Provedor de hashing, leitura de registros de frases, polimorfismo |
| `filomaid/search.py` | Laço de fusão com heap incremental |
| `filomaid/numba_backend.py` | Integração opcional com Numba (não incluída no executável) |
| `README.md`, `LEIA-ME-TESTERS.txt` | Documentação de projeto e guia curto de testers |
| `homologos_*` (CSVs e NOTES) | Dados, metadados e justificativas de classificação |
| `scripts/build_windows_exe.ps1`, `dist/filomaid-windows.zip` | Script de build e pacote de testers |

Os arquivos acima foram apenas inspecionados para elaborar o manual; este trabalho não os modificou.

**Contagens verificadas nos arquivos de dados entregues:**

| Verificação | Resultado |
|---|---|
| `homologos_relacoes_estados.csv`: linhas de dados | 78, ids 1..78, sem duplicatas |
| Relações | 58 `exclusive`, 3 `ordered` (13, 20, 54), 17 `continuous` |
| Homólogos com 3 estados | 13 (13, 19, 20, 23, 27, 41, 46, 54, 55, 56, 59, 63, 68) |
| `homologos_matriz_presenca.csv`: espécies / colunas de homólogos | 29 / 78 |
| Matriz: células vazias / não vazias / polimórficas | 831 / 1.431 / 2 |
| Células polimórficas | `"Gryposuchus croizati"`, h25; `"Eothoracosaurus" mississippiensis`, h60 |
| `homologos_frases_para_embedding.csv`: linhas / espécies / homólogos | 1.433 / 29 / 78 |
| CSV longo: componentes (espécie, homólogo) / pares (homólogo, estado) | 1.431 / 169 |
| CSV longo: homólogos com 2 / 3 estados | 65 / 13 |
| CSV longo: linhas com `note` preenchida | 5 |

**Empacotamento.** O pacote de testers contém `filomaid.exe`, `LEIA-ME.txt`, a pasta `dados/` (4 arquivos) e os dois arquivos deste manual. O script de build atual copia os manuais para a pasta do pacote quando eles estão presentes; a montagem do ZIP é responsabilidade da equipe de build. O executável desta edição identifica-se internamente como versão `1.1.0-alpha.1`.

**Verificações de comportamento nos dados de referência:**

- Com 5 passos de MCMC (modelo A), matriz e CSV longo produziram a mesma log-verossimilhança (`-1575.3649`) e os mesmos rótulos.
- A fusão padrão com matriz e com CSV longo produziu o mesmo histórico de fusões (14 rodadas, início `[7, 19, 22]`).
- A edição do h1 para `continuous` (arquivo completo) foi refletida no log como `continuous=18, exclusive=57, ordered=3`; o envio de apenas a linha do h1 resultou em `exclusive=78`.
- O backend `auto` sem Numba reportou `Backend numpy`; o backend explícito `numba` falhou com a mensagem registrada em 11.4.
- O CSV longo sem `state` em A/B, a matriz com estado inexistente, a relação inválida, `min_pair_shared > min_shared` e o backend numba produziram os erros listados em 10.7/11.4.
- Os valores completos das execuções de referência estão em 10.8.

**SHA-256 dos arquivos de dados** (para identificar os dados usados nesta edição; o executável e o ZIP podem ser remontados/recompilados e por isso não têm hash listado aqui):

```text
2BEB9FF89006B7480CAC255FE6E49CB46FB26C7B4D1A694BDD8568665D06F1B1  homologos_matriz_presenca.csv
B20E3F1054D86296969640BAB22F0C8D68519853EC2166E41832B5C7F88BDDA3  homologos_frases_para_embedding.csv
4BBBA95FBFB143219EA4F4A5AFD55263E22E59E120D80842014A38ED7CF769E9  homologos_relacoes_estados.csv
37CCD1E7A065A82C6F6FD6531A701569E0C010A095E6A5C7DD6950EF85707C77  homologos_relacoes_estados_NOTES.md
```

**Reconstrução do pacote (para a equipe do projeto):** o script `scripts/build_windows_exe.ps1` usa um Python 3.12 local configurado no próprio script, cria/usa um ambiente virtual temporário, instala PyInstaller e NumPy, gera um executável `--onefile --windowed` chamado `FILO MAID` com `run_filomaid.py`, exclui o módulo `numba`, embute `frontend/`, `homologos_frases_para_embedding.csv` e `homologos_relacoes_estados.csv`, monta a pasta `dist/filomaid-windows/` com `LEIA-ME.txt`, `dados/` (matriz, CSV longo, relações e notas), copia os dois arquivos do manual quando presentes e compacta `dist/filomaid-windows.zip`. Comando documentado no projeto:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_windows_exe.ps1
```

O pacote entregue aos testers não contém o código-fonte nem o script de build; ele é apenas para consulta e reconstrução pela equipe.

**Data de elaboração deste manual:** 19/12/2026.
