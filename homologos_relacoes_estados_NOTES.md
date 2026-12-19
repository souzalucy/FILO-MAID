# Notas de classificação — `homologos_relacoes_estados.csv`

Arquivo auxiliar da revisão dos metadados de relação dos estados dos 78
homólogos do catálogo `homologos_frases_para_embedding.csv` (mesmos ids de
`homologos_matriz_presenca.csv`).

## Critérios adotados

- `exclusive`: alternativas qualitativas (forma, presença/ausência, posição ou
  orientação discreta), sem eixo quantitativo monotônico.
- `ordered`: caracteres merísticos/ordinais discretos, com sequência explícita
  de contagens ou faixas (osteodermos por linha, alvéolos pré-maxilares,
  extensão da sínfise por número de alvéolos).
- `continuous`: dimensões quantitativas contínuas (tamanho, comprimento,
  largura, extensão relativa, ângulo, robustez) em que os estados são limiares
  ou classes de uma mesma quantidade; `states` apresenta a ordem crescente da
  quantidade (do menor para o maior), inclusive quando isso inverte a
  numeração original.

A ordem em `states` para `exclusive` é a numérica/natural do catálogo.
Para `ordered`/`continuous`, a ordem reflete a progressão quantitativa
crescente inferida da descrição. Nos casos em que o estado 0 é o maior e o
estado 1 é o menor, a lista foi invertida (ex.: `1|0`).

## Classificação por homólogo

| Homólogo | Sujeito | Estados | Relação | Justificativa |
|---:|---|---|---|---|
| 1 | Atlas, atlantal rib, morphology of articular facet | 0\|1 | exclusive | Forma discreta da faceta (ampla vs. afunilada), sem gradiente quantitativo monotônico. |
| 2 | Axis, hypapophysis, morphology | 0\|1 | exclusive | Hypapophysis única vs. bifurcada: alternativas qualitativas. |
| 3 | Axis, axial rib, tuberculum | 0\|1 | continuous | Tuberculum estreito/afilado vs. grande/largo indica gradiente de tamanho, ordenado do menor ao maior. |
| 4 | Axis, basis of neural arch, morphology | 0\|1 | exclusive | Presença/ausência de processo lateral (diapófise): qualitativo. |
| 5 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size | 1\|0 | continuous | Tamanho da hypapophysis de muito incipiente (1) a proeminente (0): gradiente contínuo crescente. |
| 6 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus | 0\|1 | exclusive | Formato da crista (abrupta/convexa vs. suave/linear): alternativas de forma. |
| 7 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae | 0\|1 | exclusive | Inserção muscular em tendão comum vs. dois tendões independentes: qualitativo. |
| 8 | Coronoid, superior margin | 0\|1 | exclusive | Margem superior horizontal vs. fortemente curvada: forma discreta. |
| 9 | Scapulocoracoid, anterior facet of the glenoid fossa | 0\|1 | exclusive | Forma/orientação da faceta (ampla e anterior vs. uniformemente afunilada): qualitativo. |
| 10 | Iliac, anterior process, size | 0\|1 | exclusive | Processo destacado ou não da margem anterior: condição topográfica discreta, não uma quantidade. |
| 11 | Iliac, blade of dorsal margin | 0\|1 | exclusive | Presença de entalhe dorsal vs. margem arredondada lisa: qualitativo. |
| 12 | Osteoderm, dorsal osteoderms, dorsal feature | 0\|1 | exclusive | Osteodermo plano vs. com quilha destacada: presença/ausência de projeção. |
| 13 | Osteoderms, quantity of dorsal osteoderms for line | 1\|0\|2 | ordered | Contagem de osteodermos por linha (4, 6 e 8) com progressão monotônica crescente (4→6→8). |
| 14 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin | 0\|1 | exclusive | Presença/ausência de processo anterior: qualitativo. |
| 15 | Mandibular fenestrae, relation between surangular-angular suture | 0\|1 | exclusive | Relação da sutura com a margem posterior da fenestra: posições alternativas. |
| 16 | Surangular, lateromedial portion, relation between the dentary alveoli | 0\|1 | exclusive | Extensão do contato em relação aos alvéolos dentários: alternativa topográfica. |
| 17 | Surangular, posterior region of adductor fossa, suture with articular, localization | 0\|1 | exclusive | Localização da sutura (superfície plana vs. entre paredes): alternativa discreta. |
| 18 | Surangular, posterior portion, relation of contact with retroarticular process | 0\|1 | exclusive | Contato com o processo retroarticular em posições alternativas: qualitativo. |
| 19 | Coronoid, relation between coronoid and the foramen intermandibularis medius | 0\|1\|2 | exclusive | Relação do coronóide com o forame (rodeado, obliterado ou metade posterior): alternativas qualitativas. |
| 20 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli | 0\|1\|2 | ordered | Extensão da sínfise em faixas de número de alvéolos (≤4–5, 6–8, >8): ordinal crescente. |
| 21 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary | 0\|1 | exclusive | Homodontia vs. 4º alvéolo maior que o 3º: condição discreta de heterodontia, não nível de quantidade. |
| 22 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third | 0\|1 | exclusive | Posição do 4º alvéolo em relação à margem medial do 3º: alternativa posicional discreta. |
| 23 | Dentary, alveolus, positioning of the second alveolus in relation to the first | 0\|1\|2 | exclusive | Posições discretas alternativas do 2º alvéolo em relação ao 1º. |
| 24 | Rostrum, external naris, format | 0\|1 | exclusive | Forma da narina (comprimida vs. circular/subcircular): alternativa de forma. |
| 25 | Rostrum, premaxillae, configuration of anterior margin | 0\|1 | exclusive | Ápice arredondado vs. processo anterior: qualitativo (há polimorfismo registrado nos dados). |
| 26 | Rostrum, contact between nasal and premaxillae | 0\|1 | exclusive | Padrão de contato entre nasal e pré-maxila: qualitativo. |
| 27 | Rostrum, dorsal view, maxillae, posterior process | 0\|1\|2 | exclusive | Posição do processo posterior da maxila em relação a lacrimal e nasais: alternativas topográficas. |
| 28 | Rostrum, frontal, anterior process, suture morphology with nasal | 0\|1 | exclusive | Sutura ampla complexa vs. contato simples em cunha: qualitativo. |
| 29 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal | 0\|1 | continuous | Comprimento relativo do processo frontal (não excede vs. excede o pré-frontal): gradiente contínuo crescente. |
| 30 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal | 0\|1 | continuous | Comprimento relativo do processo frontal (não excede vs. excede o jugal): gradiente contínuo crescente. |
| 31 | Orbit, margin elevation | 0\|1 | exclusive | Margem posterior elevada vs. órbita telescopada: configuração discreta. |
| 32 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal | 0\|1 | exclusive | Forma/posição da lâmina ascendente do jugal: alternativas qualitativas. |
| 33 | Orbit, width of the interorbital space | 0\|1 | continuous | Largura do espaço interorbital (semelhante aos nasais vs. grande): gradiente contínuo crescente. |
| 34 | Skull roof, variations on the planar axis | 0\|1 | exclusive | Variação ventral vs. teto plano: condição de forma discreta. |
| 35 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit | 0\|1 | continuous | Ângulo entre a margem posterior da órbita e a margem anterolateral do crânio (<90° vs. ≥90°): gradiente angular contínuo crescente. |
| 36 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae | 0\|1 | exclusive | Sutura exposta dorsalmente vs. entrando na fenestra supratemporal: alternativa posicional. |
| 37 | Skull roof, frontal-parietal suture, format | 0\|1 | exclusive | Sutura concavo-convexa vs. linear: forma discreta. |
| 38 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion | 0\|1 | exclusive | Orientação medial vs. ventral: alternativa discreta de orientação. |
| 39 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae | 0\|1 | continuous | Largura relativa da barra interfenestral (estreita vs. larga): gradiente contínuo crescente. |
| 40 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one | 0\|1 | continuous | Largura relativa da margem posterior vs. lateral (menor vs. maior): gradiente contínuo crescente. |
| 41 | Skull roof, supratemporal fenestrae, format | 0\|1\|2 | exclusive | Forma da fenestra (subcircular, elíptica, quadrada): alternativas de forma. |
| 42 | Skull roof, lateral margins at the level of postorbital-squamosal suture | 0\|1 | exclusive | Margens comprimidas medialmente vs. lineares/paralelas: forma discreta. |
| 43 | Skull roof, squamosal, lateral margin above the recessus oticus externus | 0\|1 | exclusive | Processo ventral que reduz a exposição do recesso vs. margem linear: qualitativo. |
| 44 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process | 1\|0 | continuous | Comprimento relativo do prong do esquamosal (menor/igual vs. maior que o processo anterior): gradiente crescente. |
| 45 | Skull roof, squamosal, squamosal prongs, orientation | 0\|1 | exclusive | Orientação póstero-lateral vs. posterior: alternativa discreta. |
| 46 | Skull roof, positioning of the parietal-supraoccipital suture | 0\|1\|2 | exclusive | Três arranjos topográficos discretos da exposição da sutura. |
| 47 | Postorbital bar, slope relationship with skull roof | 0\|1 | exclusive | Barra inclinada lateralmente vs. vertical/obscurecida em vista dorsal: configuração discreta. |
| 48 | Postorbital bar, contact relation with the margin of the jugal | 0\|1 | exclusive | Contato na porção medial vs. nivelado à região dorsal do jugal: posição discreta. |
| 49 | Postorbital bar, postorbital, ventral process contact with other bones | 0\|1 | exclusive | Conjunto de contatos ósseos (com ou sem quadratojugal): alternativa discreta. |
| 50 | Postorbital bar, size and format relation | 0\|1 | continuous | Barra delgada vs. maciça: gradiente contínuo de robustez crescente. |
| 51 | Postorbital bar, lateral margin configuration | 0\|1 | exclusive | Margem reta vs. projeção lateral em plataforma: qualitativo. |
| 52 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature | 0\|1 | exclusive | Rimos paralelos vs. flaring anterior: forma discreta. |
| 53 | Recessus oticus externus, configuration of the posterior margin | 0\|1 | exclusive | Margem posterior curva vs. quase reta: forma discreta. |
| 54 | Rostrum, premaxillae, number of alveoli | 0\|1\|2 | ordered | Contagem de alvéolos pré-maxilares (3, 4 e 5) com progressão monotônica crescente. |
| 55 | Rostrum, premaxillae, format of the ventral posterior process | 0\|1\|2 | exclusive | Forma do processo posterior (em W, concavo-convexo, em cunha): alternativas de forma. |
| 56 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli | 0\|1\|2 | exclusive | Padrão dos diastemas entre os três primeiros alvéolos; os estados 1 e 2 são padrões alternativos, não monotônicos. |
| 57 | Suborbital fenestrae, lateral margin format | 0\|1 | exclusive | Margem angular (~90°) vs. arqueada: forma discreta. |
| 58 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae | 0\|1 | exclusive | Processo da maxila penetra ou apenas margeia a palatina: alternativa topográfica. |
| 59 | Palatine, anterior process, format of the suture within maxillae | 0\|1\|2 | exclusive | Forma da sutura (ampla concavo-convexa, em W, em cunha): alternativas de forma. |
| 60 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion | 1\|0 | continuous | Largura relativa da porção anterior vs. medial (semelhante/menor vs. maior): gradiente contínuo crescente. |
| 61 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion | 1\|0 | continuous | Largura relativa da porção posterior vs. medial (semelhante/menor vs. maior): gradiente contínuo crescente. |
| 62 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae | 0\|1 | exclusive | Porção lateral visível em vista ventral vs. verticalizada: alternativa posicional. |
| 63 | Pterygoid, format of the region anterior to the choana | 0\|1\|2 | exclusive | Concavidade contínua, duas cavidades ou região plana: alternativas de forma. |
| 64 | Pterygoid, posterior process, size and general format of posterior portion | 1\|0 | continuous | Processo posterior pequeno/linear vs. grande/concavo-convexo: gradiente de tamanho crescente. |
| 65 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange | 0\|1 | continuous | Extensão do processo posterior (não atinge vs. atinge a margem da flange): gradiente contínuo crescente. |
| 66 | Ectopterygoid, participation on the postorbital bar | 0\|1 | exclusive | Contato apenas ventral vs. processo dorsal: presença/ausência de processo. |
| 67 | Quadrate, foramen aereum, size | 1\|0 | continuous | Tamanho do forame aéreo, de pequeno/obliterado (1) a grande (0): gradiente contínuo crescente. |
| 68 | Quadrate, relation of positioning between the hemicondyles in dorsal view | 0\|1\|2 | exclusive | Relação de posicionamento dos hemocôndilos em três arranjos discretos. |
| 69 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view | 0\|1 | exclusive | Hemicôndilo medial horizontal vs. fletido ventralmente: alternativa discreta. |
| 70 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view | 0\|1 | exclusive | Exoccipital inclinado (sutura visível dorsalmente) vs. vertical (não visível): configuração qualitativa. |
| 71 | Exoccipital, relation with the basioccipital tubera | 0\|1 | exclusive | Termina dorsalmente vs. processo ventral que participa do tubérculo basioccipital: qualitativo. |
| 72 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum | 0\|1 | exclusive | Forame ventral vs. ventrolateral ao rostro do basisfenoide: alternativa posicional discreta. |
| 73 | Braincase, morphology of the lateral portion of basisphenoid rostrum | 0\|1 | exclusive | Superfície lisa vs. com sulco: qualitativo. |
| 74 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital | 0\|1 | continuous | Porção fina vs. grande anteroposteriormente: gradiente contínuo de tamanho crescente. |
| 75 | Braincase, external wall, prootic exposure | 0\|1 | exclusive | Exposição obscurecida vs. grande: condição de exposição tratada como qualitativa, sem gradiente quantitativo explícito. |
| 76 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line | 0\|1 | exclusive | Processo capitado anteroposterior vs. lateral: alternativa discreta de orientação. |
| 77 | Braincase, prefrontal pillar, dorsal margin format | 1\|0 | continuous | Margem dorsal estreita vs. expandida anteroposteriormente: gradiente contínuo de expansão crescente. |
| 78 | Braincase, prefrontal pillar, medial process format | 0\|1 | exclusive | Processo medial expandido anteroposteriormente vs. dorsoventralmente: alternativa de forma/orientação. |

## Resumo

- 78 homólogos classificados, sem duplicatas, ids 1..78.
- `exclusive`: 58; `ordered`: 3 (13, 20, 54); `continuous`: 17
  (3, 5, 29, 30, 33, 35, 39, 40, 44, 50, 60, 61, 64, 65, 67, 74, 77).
- 13 homólogos com 3 estados: 13, 19, 20, 23, 27, 41, 46, 54, 55, 56, 59,
  63 e 68.
- Todos os estados observados no catálogo foram incluídos em `states`; para
  os caracteres `ordered`/`continuous`, a ordem foi ajustada à progressão
  quantitativa crescente, o que inverteu a numeração em 13, 5, 44, 60, 61,
  64, 67 e 77.

## Ambiguidades relevantes

1. O `README.md` (linhas 146–150) usa `13,continuous,0|1|2` e
   `20,ordered,0|1|2` como exemplo ilustrativo, enquanto os critérios desta
   revisão pedem contagens de osteodermos como `ordered`. Seguiu-se o critério
   recebido (`13,ordered`); a linha é apenas exemplo no README e não é lida
   pelo código.
2. A fronteira `ordered` × `continuous` é interpretativa: adotei `ordered`
   para contagens/faixas merísticas discretas e `continuous` para dimensões
   contínuas expressas como limiares (tamanho, largura, comprimento, extensão,
   ângulo). Se o projeto preferir tratar todos os caracteres quantitativos
   como `continuous` (ou todos os binários quantitativos como `ordered`), os
   homólogos 3, 5, 29, 30, 33, 35, 39, 40, 44, 50, 60, 61, 64, 65, 67, 74 e 77
   são os candidatos a reclassificação.
3. Polimorfismo/notas do catálogo: o homólogo 25 tem o mesmo táxon em 0 e 1
   (dois espécimes), e o 60 tem o táxon listado em 0 e 1; essas notas foram
   preservadas sem alteração no catálogo e não afetam a relação do homólogo.
4. O homólogo 15 tem nota de inclusão por similaridade no estado 0 e o
   homólogo 68 tem descrições de posicionamento; ambos permanecem
   `exclusive`.
