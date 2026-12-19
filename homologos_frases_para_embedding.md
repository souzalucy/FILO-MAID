# Homólogos sujeito/predicado por espécie — frases para embedding

Fonte: seção 5.3, *Character codification: homologues proposition* (78 caracteres). Documento gerado por `scripts/gerar_homologos.py`.

## Convenções

- **Homólogo (h):** número do carácter, 1–78.
- **Estado:** código do predicado entre parênteses no texto (ex.: `[23(1)]` → estado 1).
- **Frase:** sujeito (título do carácter) + ` — ` + predicado do estado.
- **Presença:** só entram as espécies nominadas no estado. Espécie não nominada é considerada **ausente** nesse homólogo (máscara 0).
- As frases estão em inglês, como no texto de origem.

## Observações gerais

- Gavialis pachyrhynchus e mencionado no caracter 54 como nao codificado (alto numero de dados faltantes); nao entra na matriz dos 29 taxons.
- Thoracosaurus neocesariensis (sem aspas) e "Thoracosaurus neocesariensis" (com aspas) sao mantidos como OTUs distintos, como no texto.
- Grafias do texto unificadas: Melanochus niger -> Melanosuchus niger; Siquesiquesuchus venezuelensis -> Siquisiquesuchus venezuelensis. "Eogavialis andrewise" foi mantido como no texto.
- Se uma especie nao e nominada em um estado, ela e considerada ausente nesse homologo (mascara 0). A lista de ausentes por especie esta no fim de cada secao.

## Tratamento da ausência — sugestão

- **Não embedar a ausência como frase.** Ausência é uma máscara estrutural (0/1), não um predicado semântico. Se todas as espécies sem o homólogo recebessem o mesmo embedding de 'ausente', elas ficariam artificialmente similares — justamente o que se quer evitar.
- **Separe dois canais:** (i) máscara de presença P(i,h); (ii) embedding da frase presente. Compare duas espécies apenas nos homólogos com P=1 em ambas e normalize pela sobreposição. No `FILO MAID`, `D_geo` usa a soma por pares `h ∈ O_i ∩ O_j` e `D_ord` usa a interseção comum dos três; a máscara já impede que a ausência seja somada como similaridade.
- **Evite vetor zero como 'ausente' sem máscara.** O vetor zero tem norma nula, cosseno indefinido e distorce distâncias. Se o modelo exigir matriz densa, use um token `[AUSENTE]` explícito + máscara, e exclua-o da similaridade (ou trate presença/ausência em um canal binário separado).
- **Na inferência filogenética, classifique a ausência:** (a) ausência verdadeira/perda (pode ser informativa, ex. sinapomorfia) → estado discreto em um carácter de presença/ausência; (b) dado faltante/não observado → `?`; (c) inaplicável (ex.: carácter 28 em Melanosuchus) → `-`, distinto de ausente. O embedding mede similaridade de descrições; não substitui a matriz de estados.
- **Se houver distância/fusão:** use similaridade semântica apenas no compartilhado, com normalização pela sobreposição e/ou penalidade por baixa sobreposição (ex.: Jaccard das máscaras, mínimo de homólogos compartilhados). Não trate ausência como similaridade.
- **Resolva os conflitos antes da árvore:** h25 em Gryposuchus croizati (estados 0 e 1) e h60 em Eothoracosaurus (estados 0 e 1); h15 em Eothoracosaurus foi atribuído ao estado 0 por nota de similaridade. Decida entre polimorfismo, missing ou um estado por espécime.


## Resumo por espécie

| Espécie | Homólogos presentes | Homólogos ausentes | Registros (estado) |
|---|---:|---:|---:|
| "Aktiogavialis" puertoricensis | 18 | 60 | 18 |
| "Eothoracosaurus" mississippiensis | 57 | 21 | 58 |
| "Ocepesuchus" eoafricanus | 21 | 57 | 21 |
| "Thoracosaurus neocesariensis" | 31 | 47 | 31 |
| Alligator mississipiensis | 78 | 0 | 78 |
| Argochampsa krebsi | 55 | 23 | 55 |
| Crocodylus niloticus | 78 | 0 | 78 |
| Eogavialis africanum | 53 | 25 | 53 |
| Eogavialis andrewise | 32 | 46 | 32 |
| Eosuchus lerichei | 55 | 23 | 55 |
| Eosuchus minor | 66 | 12 | 66 |
| Gavialis bengawanicus | 63 | 15 | 63 |
| Gavialis browni | 47 | 31 | 47 |
| Gavialis gangeticus | 78 | 0 | 78 |
| Gavialis lewisi | 48 | 30 | 48 |
| Gryposuchus colombianus | 64 | 14 | 64 |
| Gryposuchus croizati | 45 | 33 | 46 |
| Gryposuchus jessei | 6 | 72 | 6 |
| Gryposuchus neogaeus | 35 | 43 | 35 |
| Gryposuchus sp. nov. | 46 | 32 | 46 |
| Hesperogavialis cruxenti | 4 | 74 | 4 |
| Ikanogavialis gameroi | 47 | 31 | 47 |
| Melanosuchus niger | 76 | 2 | 76 |
| Piscogavialis jugaliperforatus | 56 | 22 | 56 |
| Siquisiquesuchus venezuelensis | 40 | 38 | 40 |
| Thoracosaurus macrorhynchus | 59 | 19 | 59 |
| Thoracosaurus neocesariensis | 57 | 21 | 57 |
| Tomistoma schlegelii | 75 | 3 | 75 |
| UFAC "Hesperogavialis" | 41 | 37 | 41 |

## Espécies

### "Aktiogavialis" puertoricensis

**Homólogos presentes:** 18/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 48, 49, 50, 51, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 72, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### "Eothoracosaurus" mississippiensis

**Homólogos presentes:** 57/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 19, 38, 64, 65, 66, 73, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 9 | 1 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet uniformly tapered |
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 15 | 0 | Mandibular fenestrae, relation between surangular-angular suture — suture passes ventrally to the posterior margin of the mandibular fenestrae |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 0 | Surangular, posterior portion, relation of contact with retroarticular process — posterior process of surangular reaches the lateroposterior end of the retroarticular process |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |

**Observações:**

- h15: Incluido no estado 0 por similaridade explicita no texto; a chamada fenestra mandibular esta danificada nesse taxon.
- h60: O texto lista o taxon nos estados 0 e 1; conflito a resolver.

---

### "Ocepesuchus" eoafricanus

**Homólogos presentes:** 21/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 38, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 0 | Rostrum, frontal, anterior process, suture morphology with nasal — frontal forms a broad sutural complex with the nasal |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 1 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae elliptical, longer than wide |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |

---

### "Thoracosaurus neocesariensis"

**Homólogos presentes:** 31/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 26, 30, 37, 38, 40, 42, 44, 45, 47, 48, 49, 50, 51, 58, 64, 65, 66, 71, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |

---

### Alligator mississipiensis

**Homólogos presentes:** 78/78. **Ausentes (não nominados):** nenhum.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 1 | Atlas, atlantal rib, morphology of articular facet — anterior portion tapered |
| 2 | 0 | Axis, hypapophysis, morphology — hypapophysis composed of a single structure |
| 3 | 0 | Axis, axial rib, tuberculum — tuberculum narrow, with tapered dorsal tip |
| 4 | 0 | Axis, basis of neural arch, morphology — basis of neural arch continuous, without lateral process |
| 5 | 0 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — prominent hypapophysis |
| 6 | 0 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges abruptly and is markedly convex |
| 7 | 0 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert on a common tendon/scar |
| 8 | 0 | Coronoid, superior margin — superior margin almost horizontal |
| 9 | 0 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet ample and directed anteriorly |
| 10 | 0 | Iliac, anterior process, size — anterior process not detached from anterior margin |
| 11 | 0 | Iliac, blade of dorsal margin — dorsal blade rounded with a dorsal notch |
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 13 | 2 | Osteoderms, quantity of dorsal osteoderms for line — eight dorsal osteoderms per line |
| 14 | 0 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin smooth, without anterior process |
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 0 | Surangular, posterior region of adductor fossa, suture with articular, localization — surangular-articular suture located on a plane surface |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 0 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for no more than four or five alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 0 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus beside the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 0 | Rostrum, frontal, anterior process, suture morphology with nasal — frontal forms a broad sutural complex with the nasal |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 0 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal convex or plane dorsally, surpassing the postorbital bar and preventing lateral exposition of its basis |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 0 | Skull roof, variations on the planar axis — skull roof with ventral variation |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 38 | 0 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented medially |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 1 | Skull roof, positioning of the parietal-supraoccipital suture — supraoccipital exposed dorsally on the skull table, with the suture not reaching the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 0 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — external ear valve musculature rims parallel |
| 53 | 0 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus bowed |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 1 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae concavo-convex |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 0 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wide and concavo-convex |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 0 | Ectopterygoid, participation on the postorbital bar — ectopterygoid contacts only the ventral region of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 0 | Quadrate, relation of positioning between the hemicondyles in dorsal view — anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 0 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process anteroposteriorly oriented relative to the median line |
| 77 | 0 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar anteroposteriorly expanded |
| 78 | 0 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded anteroposteriorly |

---

### Argochampsa krebsi

**Homólogos presentes:** 55/78. **Ausentes (não nominados):** 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 28, 38, 65, 74, 75, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 0 | Atlas, atlantal rib, morphology of articular facet — anterior final portion broad |
| 4 | 1 | Axis, basis of neural arch, morphology — basis of neural arch with lateral process (diapophysis) |
| 6 | 1 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges smoothly and is more linear |
| 20 | 1 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for six to eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 1 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae elliptical, longer than wide |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 0 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae W-shaped, with the maxillae sending an anterior process between the premaxillae |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 1 | Palatine, anterior process, format of the suture within maxillae — posterior process of the maxillae within the medial portion, forming a W-shaped suture |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 0 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum smooth |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### Crocodylus niloticus

**Homólogos presentes:** 78/78. **Ausentes (não nominados):** nenhum.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 1 | Atlas, atlantal rib, morphology of articular facet — anterior portion tapered |
| 2 | 0 | Axis, hypapophysis, morphology — hypapophysis composed of a single structure |
| 3 | 0 | Axis, axial rib, tuberculum — tuberculum narrow, with tapered dorsal tip |
| 4 | 0 | Axis, basis of neural arch, morphology — basis of neural arch continuous, without lateral process |
| 5 | 0 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — prominent hypapophysis |
| 6 | 0 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges abruptly and is markedly convex |
| 7 | 0 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert on a common tendon/scar |
| 8 | 0 | Coronoid, superior margin — superior margin almost horizontal |
| 9 | 0 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet ample and directed anteriorly |
| 10 | 0 | Iliac, anterior process, size — anterior process not detached from anterior margin |
| 11 | 0 | Iliac, blade of dorsal margin — dorsal blade rounded with a dorsal notch |
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 13 | 0 | Osteoderms, quantity of dorsal osteoderms for line — six dorsal osteoderms per line |
| 14 | 0 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin smooth, without anterior process |
| 15 | 0 | Mandibular fenestrae, relation between surangular-angular suture — suture passes ventrally to the posterior margin of the mandibular fenestrae |
| 16 | 1 | Surangular, lateromedial portion, relation between the dentary alveoli — lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth |
| 17 | 0 | Surangular, posterior region of adductor fossa, suture with articular, localization — surangular-articular suture located on a plane surface |
| 18 | 0 | Surangular, posterior portion, relation of contact with retroarticular process — posterior process of surangular reaches the lateroposterior end of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 0 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for no more than four or five alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 0 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus beside the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 0 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal convex or plane dorsally, surpassing the postorbital bar and preventing lateral exposition of its basis |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 0 | Skull roof, variations on the planar axis — skull roof with ventral variation |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 0 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented medially |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 1 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae elliptical, longer than wide |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 1 | Skull roof, positioning of the parietal-supraoccipital suture — supraoccipital exposed dorsally on the skull table, with the suture not reaching the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 0 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — external ear valve musculature rims parallel |
| 53 | 0 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus bowed |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 1 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae concavo-convex |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 0 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wide and concavo-convex |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 0 | Quadrate, relation of positioning between the hemicondyles in dorsal view — anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 0 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum smooth |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 0 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process anteroposteriorly oriented relative to the median line |
| 77 | 0 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar anteroposteriorly expanded |
| 78 | 0 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded anteroposteriorly |

---

### Eogavialis africanum

**Homólogos presentes:** 53/78. **Ausentes (não nominados):** 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 19, 30, 31, 38, 42, 54, 55, 58, 60, 61, 62, 63, 64, 66.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 2 | 1 | Axis, hypapophysis, morphology — bifurcate hypapophysis |
| 3 | 0 | Axis, axial rib, tuberculum — tuberculum narrow, with tapered dorsal tip |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 15 | 0 | Mandibular fenestrae, relation between surangular-angular suture — suture passes ventrally to the posterior margin of the mandibular fenestrae |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 0 | Surangular, posterior region of adductor fossa, suture with articular, localization — surangular-articular suture located on a plane surface |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 56 | 1 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the second and third alveoli greater than between the first and second |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |
| 78 | 1 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded dorsoventrally |

---

### Eogavialis andrewise

**Homólogos presentes:** 32/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 31, 38, 48, 50, 51, 52, 53, 57, 58, 60, 61, 62, 63, 64, 65, 66, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 0 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae W-shaped, with the maxillae sending an anterior process between the premaxillae |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 0 | Quadrate, relation of positioning between the hemicondyles in dorsal view — anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |

---

### Eosuchus lerichei

**Homólogos presentes:** 55/78. **Ausentes (não nominados):** 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 38, 73, 74, 75, 76, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 4 | 0 | Axis, basis of neural arch, morphology — basis of neural arch continuous, without lateral process |
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 0 | Rostrum, frontal, anterior process, suture morphology with nasal — frontal forms a broad sutural complex with the nasal |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 0 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae W-shaped, with the maxillae sending an anterior process between the premaxillae |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 1 | Palatine, anterior process, format of the suture within maxillae — posterior process of the maxillae within the medial portion, forming a W-shaped suture |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 0 | Quadrate, foramen aereum, size — foramen aereum comparatively large |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 0 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — anterior foramen to the palatine ramus of cranial nerve VII ventral to the basisphenoid rostrum |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |

---

### Eosuchus minor

**Homólogos presentes:** 66/78. **Ausentes (não nominados):** 1, 3, 5, 6, 19, 24, 25, 38, 55, 56, 75, 77.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 2 | 1 | Axis, hypapophysis, morphology — bifurcate hypapophysis |
| 4 | 1 | Axis, basis of neural arch, morphology — basis of neural arch with lateral process (diapophysis) |
| 7 | 1 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert distinctly on two independent tendons/scars |
| 8 | 1 | Coronoid, superior margin — superior margin strongly curved anteriorly |
| 9 | 1 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet uniformly tapered |
| 10 | 1 | Iliac, anterior process, size — anterior process prominently detached from anterior margin |
| 11 | 1 | Iliac, blade of dorsal margin — dorsal blade margin rounded and smooth |
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 13 | 1 | Osteoderms, quantity of dorsal osteoderms for line — four dorsal osteoderms per line |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 0 | Skull roof, positioning of the parietal-supraoccipital suture — parietal-supraoccipital suture exposed posteriorly in occipital view |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 1 | Palatine, anterior process, format of the suture within maxillae — posterior process of the maxillae within the medial portion, forming a W-shaped suture |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 0 | Quadrate, foramen aereum, size — foramen aereum comparatively large |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 0 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — anterior foramen to the palatine ramus of cranial nerve VII ventral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 76 | 0 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process anteroposteriorly oriented relative to the median line |
| 78 | 1 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded dorsoventrally |

---

### Gavialis bengawanicus

**Homólogos presentes:** 63/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 16 | 1 | Surangular, lateromedial portion, relation between the dentary alveoli — lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 0 | Surangular, posterior portion, relation of contact with retroarticular process — posterior process of surangular reaches the lateroposterior end of the retroarticular process |
| 19 | 1 | Coronoid, relation between coronoid and the foramen intermandibularis medius — foramen intermandibularis medius totally obliterated by the coronoid |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 2 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 1 | Palatine, anterior process, format of the suture within maxillae — posterior process of the maxillae within the medial portion, forming a W-shaped suture |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 1 | Pterygoid, format of the region anterior to the choana — two cavities anterior to the choana, separated by an elevation on the suture of the pterygoids |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### Gavialis browni

**Homólogos presentes:** 47/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 54, 55, 56, 65, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### Gavialis gangeticus

**Homólogos presentes:** 78/78. **Ausentes (não nominados):** nenhum.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 1 | Atlas, atlantal rib, morphology of articular facet — anterior portion tapered |
| 2 | 1 | Axis, hypapophysis, morphology — bifurcate hypapophysis |
| 3 | 1 | Axis, axial rib, tuberculum — tuberculum large, with broad dorsal tip |
| 4 | 1 | Axis, basis of neural arch, morphology — basis of neural arch with lateral process (diapophysis) |
| 5 | 1 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — very incipient hypapophysis |
| 6 | 1 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges smoothly and is more linear |
| 7 | 1 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert distinctly on two independent tendons/scars |
| 8 | 1 | Coronoid, superior margin — superior margin strongly curved anteriorly |
| 9 | 1 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet uniformly tapered |
| 10 | 1 | Iliac, anterior process, size — anterior process prominently detached from anterior margin |
| 11 | 1 | Iliac, blade of dorsal margin — dorsal blade margin rounded and smooth |
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 13 | 1 | Osteoderms, quantity of dorsal osteoderms for line — four dorsal osteoderms per line |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 16 | 1 | Surangular, lateromedial portion, relation between the dentary alveoli — lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 2 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 1 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |
| 78 | 1 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded dorsoventrally |

---

### Gavialis lewisi

**Homólogos presentes:** 48/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 54, 55, 56, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 1 | Pterygoid, format of the region anterior to the choana — two cavities anterior to the choana, separated by an elevation on the suture of the pterygoids |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### Gryposuchus colombianus

**Homólogos presentes:** 64/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 15, 38, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 8 | 0 | Coronoid, superior margin — superior margin almost horizontal |
| 9 | 1 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet uniformly tapered |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 2 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first |
| 24 | 0 | Rostrum, external naris, format — external naris compressed anteroposteriorly, wider than long |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 0 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 1 | Rostrum, premaxillae, number of alveoli — four premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 0 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral margin of the palatine visible in ventral view, at a different level relative to the medial portion |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 1 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid portion located ventrally to the basioccipital large anteroposteriorly |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |

---

### Gryposuchus croizati

**Homólogos presentes:** 45/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 27, 29, 30, 38, 46, 47, 49, 58, 66, 72, 73, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 2 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 0 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 1 | Rostrum, premaxillae, number of alveoli — four premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 0 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral margin of the palatine visible in ventral view, at a different level relative to the medial portion |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 1 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid small, forming a linear posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |

**Observações:**

- h25: O texto atribui a especie aos dois estados: estado 0 no especime MCN-URU-2002-77 e estado 1 no especime MCZ-77-72v. Tratar como polimorfismo ou resolver por especime.

---

### Gryposuchus jessei

**Homólogos presentes:** 6/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 24 | 0 | Rostrum, external naris, format — external naris compressed anteroposteriorly, wider than long |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 54 | 1 | Rostrum, premaxillae, number of alveoli — four premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |

---

### Gryposuchus neogaeus

**Homólogos presentes:** 35/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 19, 20, 21, 22, 23, 27, 29, 30, 48, 49, 50, 51, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 72, 73, 74, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 0 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 1 | Rostrum, premaxillae, number of alveoli — four premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |

---

### Gryposuchus sp. nov.

**Homólogos presentes:** 46/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 64, 65, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 24 | 0 | Rostrum, external naris, format — external naris compressed anteroposteriorly, wider than long |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 2 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 0 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 0 | Rostrum, premaxillae, number of alveoli — three premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 2 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — diastema between the first and second alveoli greater than between the second and third |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 0 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral margin of the palatine visible in ventral view, at a different level relative to the medial portion |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |

---

### Hesperogavialis cruxenti

**Homólogos presentes:** 4/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |

---

### Ikanogavialis gameroi

**Homólogos presentes:** 47/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 24, 25, 38, 49, 54, 56, 64, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 0 | Skull roof, positioning of the parietal-supraoccipital suture — parietal-supraoccipital suture exposed posteriorly in occipital view |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 0 | Ectopterygoid, participation on the postorbital bar — ectopterygoid contacts only the ventral region of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |

---

### Melanosuchus niger

**Homólogos presentes:** 76/78. **Ausentes (não nominados):** 13, 28.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 1 | Atlas, atlantal rib, morphology of articular facet — anterior portion tapered |
| 2 | 0 | Axis, hypapophysis, morphology — hypapophysis composed of a single structure |
| 3 | 0 | Axis, axial rib, tuberculum — tuberculum narrow, with tapered dorsal tip |
| 4 | 0 | Axis, basis of neural arch, morphology — basis of neural arch continuous, without lateral process |
| 5 | 0 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — prominent hypapophysis |
| 6 | 0 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges abruptly and is markedly convex |
| 7 | 0 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert on a common tendon/scar |
| 8 | 1 | Coronoid, superior margin — superior margin strongly curved anteriorly |
| 9 | 0 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet ample and directed anteriorly |
| 10 | 0 | Iliac, anterior process, size — anterior process not detached from anterior margin |
| 11 | 0 | Iliac, blade of dorsal margin — dorsal blade rounded with a dorsal notch |
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 14 | 0 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin smooth, without anterior process |
| 15 | 1 | Mandibular fenestrae, relation between surangular-angular suture — suture linear and contacts the posterior margin of the mandibular fenestrae |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 17 | 0 | Surangular, posterior region of adductor fossa, suture with articular, localization — surangular-articular suture located on a plane surface |
| 18 | 0 | Surangular, posterior portion, relation of contact with retroarticular process — posterior process of surangular reaches the lateroposterior end of the retroarticular process |
| 19 | 0 | Coronoid, relation between coronoid and the foramen intermandibularis medius — foramen intermandibularis medius entirely surrounded by the coronoid |
| 20 | 0 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for no more than four or five alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 0 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus beside the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 0 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae located within the anterior portion of the lacrimal |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 0 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal convex or plane dorsally, surpassing the postorbital bar and preventing lateral exposition of its basis |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 0 | Skull roof, variations on the planar axis — skull roof with ventral variation |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 0 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented medially |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 1 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae elliptical, longer than wide |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 0 | Skull roof, positioning of the parietal-supraoccipital suture — parietal-supraoccipital suture exposed posteriorly in occipital view |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 0 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — external ear valve musculature rims parallel |
| 53 | 0 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus bowed |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 1 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae concavo-convex |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 0 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wide and concavo-convex |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 0 | Ectopterygoid, participation on the postorbital bar — ectopterygoid contacts only the ventral region of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 0 | Quadrate, relation of positioning between the hemicondyles in dorsal view — anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 0 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process anteroposteriorly oriented relative to the median line |
| 77 | 0 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar anteroposteriorly expanded |
| 78 | 0 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded anteroposteriorly |

**Observações:**

- h28: Inaplicavel no texto: o pre-frontal contacta medialmente e impede o contato entre frontal e nasal; nenhum estado foi atribuido.

---

### Piscogavialis jugaliperforatus

**Homólogos presentes:** 56/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 17, 18, 19, 49, 72, 74, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 10 | 0 | Iliac, anterior process, size — anterior process not detached from anterior margin |
| 16 | 1 | Surangular, lateromedial portion, relation between the dentary alveoli — lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 2 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal exceeds anteriorly the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 1 | Skull roof, positioning of the parietal-supraoccipital suture — supraoccipital exposed dorsally on the skull table, with the suture not reaching the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 54 | 1 | Rostrum, premaxillae, number of alveoli — four premaxillary alveoli |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 0 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid does not reach the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 75 | 0 | Braincase, external wall, prootic exposure — prootic obscured by the quadrate and laterosphenoid on the external wall |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |

---

### Siquisiquesuchus venezuelensis

**Homólogos presentes:** 40/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 17, 28, 29, 30, 36, 37, 38, 43, 46, 48, 49, 50, 54, 56, 58, 64, 65, 66, 72, 73, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 8 | 1 | Coronoid, superior margin — superior margin strongly curved anteriorly |
| 16 | 0 | Surangular, lateromedial portion, relation between the dentary alveoli — anterior portion of lateromedial face of surangular ends before the last dentary teeth |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 1 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 1 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae with an anterior process |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 44 | 0 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong long, longer than the anterior process of the squamosal |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |

---

### Thoracosaurus macrorhynchus

**Homólogos presentes:** 59/78. **Ausentes (não nominados):** 1, 3, 8, 9, 11, 13, 15, 16, 19, 22, 23, 25, 29, 30, 38, 42, 54, 75, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 2 | 1 | Axis, hypapophysis, morphology — bifurcate hypapophysis |
| 4 | 1 | Axis, basis of neural arch, morphology — basis of neural arch with lateral process (diapophysis) |
| 5 | 1 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — very incipient hypapophysis |
| 6 | 1 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges smoothly and is more linear |
| 7 | 1 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert distinctly on two independent tendons/scars |
| 10 | 1 | Iliac, anterior process, size — anterior process prominently detached from anterior margin |
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 1 | Surangular, posterior portion, relation of contact with retroarticular process — contact does not occur; surangular ends around the lateromedial portion of the retroarticular process |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 1 | Palatine, anterior process, format of the suture within maxillae — posterior process of the maxillae within the medial portion, forming a W-shaped suture |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 1 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar similar in width to or thinner than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |

---

### Thoracosaurus neocesariensis

**Homólogos presentes:** 57/78. **Ausentes (não nominados):** 1, 3, 8, 9, 11, 13, 15, 16, 17, 18, 19, 25, 38, 54, 58, 60, 61, 62, 63, 64, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 2 | 1 | Axis, hypapophysis, morphology — bifurcate hypapophysis |
| 4 | 1 | Axis, basis of neural arch, morphology — basis of neural arch with lateral process (diapophysis) |
| 5 | 1 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — very incipient hypapophysis |
| 6 | 1 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges smoothly and is more linear |
| 7 | 1 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert distinctly on two independent tendons/scars |
| 10 | 1 | Iliac, anterior process, size — anterior process prominently detached from anterior margin |
| 12 | 0 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm flat, without dorsal projection |
| 14 | 1 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin with an anterior process |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 0 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — homodont dentition; all first dentary alveoli have the same size |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 0 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 65 | 0 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid does not reach the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 2 | Quadrate, relation of positioning between the hemicondyles in dorsal view — margin between the hemicondyles linear or convex |
| 69 | 0 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle horizontally oriented relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 0 | Exoccipital, relation with the basioccipital tubera — exoccipital terminates dorsally to the basioccipital tubera |
| 72 | 1 | Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum — palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum |
| 73 | 1 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum with a groove |
| 74 | 0 | Braincase, basisphenoid, size of the portion located ventrally to basioccipital — basisphenoid thin in the portion located ventrally to the basioccipital |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 1 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process laterally oriented relative to the median line |
| 77 | 1 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar narrow, without expansion |

---

### Tomistoma schlegelii

**Homólogos presentes:** 75/78. **Ausentes (não nominados):** 28, 72, 74.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 1 | 1 | Atlas, atlantal rib, morphology of articular facet — anterior portion tapered |
| 2 | 0 | Axis, hypapophysis, morphology — hypapophysis composed of a single structure |
| 3 | 0 | Axis, axial rib, tuberculum — tuberculum narrow, with tapered dorsal tip |
| 4 | 0 | Axis, basis of neural arch, morphology — basis of neural arch continuous, without lateral process |
| 5 | 0 | Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size — prominent hypapophysis |
| 6 | 0 | Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus — crest emerges abruptly and is markedly convex |
| 7 | 0 | Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae — muscles insert on a common tendon/scar |
| 8 | 1 | Coronoid, superior margin — superior margin strongly curved anteriorly |
| 9 | 0 | Scapulocoracoid, anterior facet of the glenoid fossa — anterior facet ample and directed anteriorly |
| 10 | 0 | Iliac, anterior process, size — anterior process not detached from anterior margin |
| 11 | 0 | Iliac, blade of dorsal margin — dorsal blade rounded with a dorsal notch |
| 12 | 1 | Osteoderm, dorsal osteoderms, dorsal feature — osteoderm with a keel detached dorsally |
| 13 | 0 | Osteoderms, quantity of dorsal osteoderms for line — six dorsal osteoderms per line |
| 14 | 0 | Osteoderm, mid line dorsal osteoderms, morphology of anterior margin — anterior margin smooth, without anterior process |
| 15 | 0 | Mandibular fenestrae, relation between surangular-angular suture — suture passes ventrally to the posterior margin of the mandibular fenestrae |
| 16 | 1 | Surangular, lateromedial portion, relation between the dentary alveoli — lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth |
| 17 | 1 | Surangular, posterior region of adductor fossa, suture with articular, localization — suture located between the wall formed by the articular and the internal face of the articular fossa |
| 18 | 0 | Surangular, posterior portion, relation of contact with retroarticular process — posterior process of surangular reaches the lateroposterior end of the retroarticular process |
| 19 | 2 | Coronoid, relation between coronoid and the foramen intermandibularis medius — coronoid suture bounds the posterior half of the foramen intermandibularis medius |
| 20 | 2 | Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli — mandibular symphysis extends for more than eight alveoli |
| 21 | 1 | Dentary, alveolus, relation of size between the third and fourth alveolus of dentary — fourth dentary alveolus larger than the third |
| 22 | 0 | Dentary, alveolus, positioning of the fourth alveolus in relation to the third — medial margin of the fourth alveolus does not surpass the medial margin of the third |
| 23 | 1 | Dentary, alveolus, positioning of the second alveolus in relation to the first — second dentary alveolus immediately behind the first |
| 24 | 1 | Rostrum, external naris, format — external naris circular to subcircular |
| 25 | 0 | Rostrum, premaxillae, configuration of anterior margin — anterior tip of premaxillae rounded |
| 26 | 0 | Rostrum, contact between nasal and premaxillae — posterior process of premaxillae contacts the anterior process of the nasal |
| 27 | 0 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae located within the anterior portion of the lacrimal |
| 29 | 1 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 0 | Orbit, margin elevation — only the posterior margin of the orbit is elevated |
| 32 | 0 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal convex or plane dorsally, surpassing the postorbital bar and preventing lateral exposition of its basis |
| 33 | 0 | Orbit, width of the interorbital space — interorbital space similar in width to the maximum width of the nasals |
| 34 | 0 | Skull roof, variations on the planar axis — skull roof with ventral variation |
| 35 | 1 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof |
| 36 | 0 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entirely exposed dorsally on the skull roof |
| 37 | 0 | Skull roof, frontal-parietal suture, format — frontal-parietal suture concavo-convex |
| 38 | 0 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented medially |
| 39 | 0 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae |
| 40 | 1 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae larger than the lateral margin |
| 41 | 0 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae subcircular, with margins equidistant |
| 42 | 1 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof linear, parallel or directed anteromedially |
| 43 | 1 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a linear margin on its ventral portion |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 0 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posterolaterally oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 0 | Postorbital bar, slope relationship with skull roof — postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion |
| 48 | 0 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts the medial portion of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 0 | Postorbital bar, size and format relation — postorbital bar slender, with circular to subcircular transection |
| 51 | 0 | Postorbital bar, lateral margin configuration — lateral margin straight, without ornamentation or with only small tuberosity |
| 52 | 0 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — external ear valve musculature rims parallel |
| 53 | 0 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus bowed |
| 54 | 2 | Rostrum, premaxillae, number of alveoli — five premaxillary alveoli |
| 55 | 0 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae W-shaped, with the maxillae sending an anterior process between the premaxillae |
| 56 | 0 | Rostrum, premaxillae, interalveolar space variation between the first three alveoli — no differentiation between the interalveolar spaces of the first three premaxillary alveoli |
| 57 | 0 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid |
| 58 | 0 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 1 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral portion of the palatine verticalized and not visible in ventral view |
| 63 | 2 | Pterygoid, format of the region anterior to the choana — pterygoid portion anterior to the choana planar |
| 64 | 0 | Pterygoid, posterior process, size and general format of posterior portion — posterior process of the pterygoid large, forming a concavo-convex posterior margin |
| 65 | 1 | Ectopterygoid, extension of the posterior process in relation with the pterygoid flange — posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange |
| 66 | 1 | Ectopterygoid, participation on the postorbital bar — ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 0 | Quadrate, relation of positioning between the hemicondyles in dorsal view — anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 1 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |
| 73 | 0 | Braincase, morphology of the lateral portion of basisphenoid rostrum — lateral portion of the basisphenoid rostrum smooth |
| 75 | 1 | Braincase, external wall, prootic exposure — prootic exposure large |
| 76 | 0 | Braincase, laterosphenoid, orientation of the capitate process in relation with the median line — capitate process anteroposteriorly oriented relative to the median line |
| 77 | 0 | Braincase, prefrontal pillar, dorsal margin format — dorsal margin of the prefrontal pillar anteroposteriorly expanded |
| 78 | 0 | Braincase, prefrontal pillar, medial process format — medial process of the prefrontal pillar expanded anteroposteriorly |

---

### UFAC "Hesperogavialis"

**Homólogos presentes:** 41/78. **Ausentes (não nominados):** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 54, 56, 64, 65, 66, 72, 73, 74, 75, 76, 77, 78.

| Homólogo | Estado | Frase sujeito/predicado |
|---:|---:|---|
| 26 | 1 | Rostrum, contact between nasal and premaxillae — anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view |
| 27 | 1 | Rostrum, dorsal view, maxillae, posterior process — posterior process of maxillae borders the anterior portion of the nasal and lacrimal |
| 28 | 1 | Rostrum, frontal, anterior process, suture morphology with nasal — simple contact, with a wedge-shaped anterior process of the frontal within the nasals |
| 29 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal — anterior process of the frontal does not exceed the anterior process of the prefrontal |
| 30 | 0 | Rostrum, frontal anterior process, length in relation with the anterior process of jugal — anterior process of the frontal does not exceed the anterior process of the jugal |
| 31 | 1 | Orbit, margin elevation — orbit telescoped |
| 32 | 1 | Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal — ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch |
| 33 | 1 | Orbit, width of the interorbital space — interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals |
| 34 | 1 | Skull roof, variations on the planar axis — skull roof plane |
| 35 | 0 | Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit — lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof |
| 36 | 1 | Skull roof, frontal-parietal suture, relation with supratemporal fenestrae — frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae |
| 37 | 1 | Skull roof, frontal-parietal suture, format — frontal-parietal suture linear |
| 38 | 1 | Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion — squamosal-postorbital suture oriented ventrally |
| 39 | 1 | Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae — interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae |
| 40 | 0 | Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one — posterior margin of the supratemporal fenestrae thinner than the lateral margin |
| 41 | 2 | Skull roof, supratemporal fenestrae, format — supratemporal fenestrae square-shaped, wider than long |
| 42 | 0 | Skull roof, lateral margins at the level of postorbital-squamosal suture — lateral margins of the skull roof medially compressed |
| 43 | 0 | Skull roof, squamosal, lateral margin above the recessus oticus externus — squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus |
| 44 | 1 | Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process — squamosal prong smaller or at most the same length as the anterior process |
| 45 | 1 | Skull roof, squamosal, squamosal prongs, orientation — squamosal prongs posteriorly oriented |
| 46 | 2 | Skull roof, positioning of the parietal-supraoccipital suture — anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof |
| 47 | 1 | Postorbital bar, slope relationship with skull roof — postorbital bar vertical, obscured by the skull roof in dorsal view |
| 48 | 1 | Postorbital bar, contact relation with the margin of the jugal — postorbital bar contacts and is flush with the dorsal region of the jugal |
| 49 | 1 | Postorbital bar, postorbital, ventral process contact with other bones — ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly |
| 50 | 1 | Postorbital bar, size and format relation — postorbital bar massive, with anteroposteriorly elongated transection |
| 51 | 1 | Postorbital bar, lateral margin configuration — lateral margin with a platform-like lateral projection |
| 52 | 1 | Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature — ventral and dorsal rims of the squamosal groove flare anteriorly |
| 53 | 1 | Recessus oticus externus, configuration of the posterior margin — posterior margin of the recessus oticus externus smooth, almost straight |
| 55 | 2 | Rostrum, premaxillae, format of the ventral posterior process — posterior process of the premaxillae wedge-shaped |
| 57 | 1 | Suborbital fenestrae, lateral margin format — lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity |
| 58 | 1 | Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae — posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight |
| 59 | 2 | Palatine, anterior process, format of the suture within maxillae — palatine anterior process wedge-shaped |
| 60 | 0 | Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion — anterior portion of the interfenestral bar wider than its medial portion |
| 61 | 0 | Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion — posterior portion of the interfenestral bar wider than its medial portion |
| 62 | 0 | Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae — lateral margin of the palatine visible in ventral view, at a different level relative to the medial portion |
| 63 | 0 | Pterygoid, format of the region anterior to the choana — pterygoid with a continuous concavity anterior to the choana |
| 67 | 1 | Quadrate, foramen aereum, size — foramen aereum small or quadrate obliterates it |
| 68 | 1 | Quadrate, relation of positioning between the hemicondyles in dorsal view — medial hemicondyle larger than the lateral |
| 69 | 1 | Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view — medial hemicondyle ventrally flexed relative to the lateral hemicondyle |
| 70 | 0 | Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view — exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally |
| 71 | 1 | Exoccipital, relation with the basioccipital tubera — exoccipital with a ventral process that participates in the basioccipital tubera |

---
