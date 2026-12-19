"""Gera o documento de homologos sujeito/predicado por especie.

Fonte: secao 5.3 "Character codification: homologues proposition".
Saidas na raiz do projeto:
  - homologos_frases_para_embedding.md
  - homologos_frases_para_embedding.csv
  - homologos_frases_para_embedding.json
  - homologos_matriz_presenca.csv
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

# Codigos curtos -> nomes. Mantidos como no texto, com duas normalizacoes
# explicitas (Melanochus -> Melanosuchus; Siquesiquesuchus -> Siquisiquesuchus).
SPECIES = {
    "ALL": "Alligator mississipiensis",
    "MEL": "Melanosuchus niger",
    "CRO": "Crocodylus niloticus",
    "TOM": "Tomistoma schlegelii",
    "ARG": "Argochampsa krebsi",
    "TMA": "Thoracosaurus macrorhynchus",
    "TNE": "Thoracosaurus neocesariensis",
    "TNQ": '"Thoracosaurus neocesariensis"',
    "EOT": '"Eothoracosaurus" mississippiensis',
    "EMI": "Eosuchus minor",
    "ELE": "Eosuchus lerichei",
    "EAF": "Eogavialis africanum",
    "EAN": "Eogavialis andrewise",
    "GAG": "Gavialis gangeticus",
    "GAB": "Gavialis bengawanicus",
    "GBR": "Gavialis browni",
    "GAL": "Gavialis lewisi",
    "GRJ": "Gryposuchus jessei",
    "GRC": "Gryposuchus colombianus",
    "GRZ": "Gryposuchus croizati",
    "GRN": "Gryposuchus neogaeus",
    "GRS": "Gryposuchus sp. nov.",
    "PIJ": "Piscogavialis jugaliperforatus",
    "IKG": "Ikanogavialis gameroi",
    "SIQ": "Siquisiquesuchus venezuelensis",
    "HEC": "Hesperogavialis cruxenti",
    "UFA": 'UFAC "Hesperogavialis"',
    "AKT": '"Aktiogavialis" puertoricensis',
    "OCE": '"Ocepesuchus" eoafricanus',
}

# (codigo_especie, homologo) -> observacao.
NOTES = {
    ("GRZ", 25): (
        "O texto atribui a especie aos dois estados: estado 0 no especime "
        "MCN-URU-2002-77 e estado 1 no especime MCZ-77-72v. Tratar como "
        "polimorfismo ou resolver por especime."
    ),
    ("EOT", 15): (
        "Incluido no estado 0 por similaridade explicita no texto; a "
        "chamada fenestra mandibular esta danificada nesse taxon."
    ),
    ("EOT", 60): (
        "O texto lista o taxon nos estados 0 e 1; conflito a resolver."
    ),
    ("MEL", 28): (
        "Inaplicavel no texto: o pre-frontal contacta medialmente e impede "
        "o contato entre frontal e nasal; nenhum estado foi atribuido."
    ),
}

EXTRA_NOTES = [
    "Gavialis pachyrhynchus e mencionado no caracter 54 como nao codificado "
    "(alto numero de dados faltantes); nao entra na matriz dos 29 taxons.",
    'Thoracosaurus neocesariensis (sem aspas) e "Thoracosaurus neocesariensis" '
    "(com aspas) sao mantidos como OTUs distintos, como no texto.",
    "Grafias do texto unificadas: Melanochus niger -> Melanosuchus niger; "
    "Siquesiquesuchus venezuelensis -> Siquisiquesuchus venezuelensis. "
    '"Eogavialis andrewise" foi mantido como no texto.',
    "Se uma especie nao e nominada em um estado, ela e considerada ausente "
    "nesse homologo (mascara 0). A lista de ausentes por especie esta no fim "
    "de cada secao.",
]

# Cada caracter: (sujeito, {estado: (predicado, [codigos de especie])}).
CHARACTERS: dict[int, tuple[str, dict[str, tuple[str, list[str]]]]] = {
    1: (
        "Atlas, atlantal rib, morphology of articular facet",
        {
            "0": ("anterior final portion broad", ["ARG"]),
            "1": ("anterior portion tapered", ["ALL", "MEL", "CRO", "TOM", "GAG"]),
        },
    ),
    2: (
        "Axis, hypapophysis, morphology",
        {
            "0": (
                "hypapophysis composed of a single structure",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "bifurcate hypapophysis",
                ["TMA", "TNE", "EMI", "EAF", "GAG"],
            ),
        },
    ),
    3: (
        "Axis, axial rib, tuberculum",
        {
            "0": (
                "tuberculum narrow, with tapered dorsal tip",
                ["ALL", "MEL", "CRO", "TOM", "EAF"],
            ),
            "1": (
                "tuberculum large, with broad dorsal tip",
                ["GAG"],
            ),
        },
    ),
    4: (
        "Axis, basis of neural arch, morphology",
        {
            "0": (
                "basis of neural arch continuous, without lateral process",
                ["ALL", "MEL", "CRO", "TOM", "ELE"],
            ),
            "1": (
                "basis of neural arch with lateral process (diapophysis)",
                ["TMA", "TNE", "EMI", "ARG", "GAG"],
            ),
        },
    ),
    5: (
        "Vertebrae, third cervical vertebrae (first postaxial), hypapophysis, size",
        {
            "0": [
                "prominent hypapophysis",
                ["ALL", "MEL", "CRO", "TOM"],
            ],
            "1": (
                "very incipient hypapophysis",
                ["TMA", "TNE", "GAG"],
            ),
        },
    ),
    6: (
        "Humerus, deltopectoral crest, format in relation with the proximal portion of the humerus",
        {
            "0": (
                "crest emerges abruptly and is markedly convex",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "crest emerges smoothly and is more linear",
                ["TMA", "TNE", "ARG", "GAG"],
            ),
        },
    ),
    7: (
        "Humerus, deltopectoral crest, dorsal view, muscular scars for musculus teres major and musculus dorsalis scapulae",
        {
            "0": (
                "muscles insert on a common tendon/scar",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "muscles insert distinctly on two independent tendons/scars",
                ["TMA", "TNE", "EMI", "GAG"],
            ),
        },
    ),
    8: (
        "Coronoid, superior margin",
        {
            "0": (
                "superior margin almost horizontal",
                ["ALL", "CRO", "GRC"],
            ),
            "1": (
                "superior margin strongly curved anteriorly",
                ["MEL", "TOM", "EMI", "SIQ", "GAG"],
            ),
        },
    ),
    9: (
        "Scapulocoracoid, anterior facet of the glenoid fossa",
        {
            "0": (
                "anterior facet ample and directed anteriorly",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "anterior facet uniformly tapered",
                ["EOT", "EMI", "GRC", "GAG"],
            ),
        },
    ),
    10: (
        "Iliac, anterior process, size",
        {
            "0": (
                "anterior process not detached from anterior margin",
                ["ALL", "MEL", "CRO", "TOM", "PIJ"],
            ),
            "1": (
                "anterior process prominently detached from anterior margin",
                ["TMA", "TNE", "EMI", "GAG"],
            ),
        },
    ),
    11: (
        "Iliac, blade of dorsal margin",
        {
            "0": (
                "dorsal blade rounded with a dorsal notch",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "dorsal blade margin rounded and smooth",
                ["EMI", "GAG"],
            ),
        },
    ),
    12: (
        "Osteoderm, dorsal osteoderms, dorsal feature",
        {
            "0": (
                "osteoderm flat, without dorsal projection",
                ["EOT", "TMA", "TNE", "TNQ", "EMI", "ELE"],
            ),
            "1": (
                "osteoderm with a keel detached dorsally",
                ["ALL", "MEL", "CRO", "TOM", "GAB", "GAG"],
            ),
        },
    ),
    13: (
        "Osteoderms, quantity of dorsal osteoderms for line",
        {
            "0": ("six dorsal osteoderms per line", ["CRO", "TOM"]),
            "1": ("four dorsal osteoderms per line", ["EMI", "GAG"]),
            "2": ("eight dorsal osteoderms per line", ["ALL"]),
        },
    ),
    14: (
        "Osteoderm, mid line dorsal osteoderms, morphology of anterior margin",
        {
            "0": (
                "anterior margin smooth, without anterior process",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "anterior margin with an anterior process",
                ["EOT", "TMA", "TNE", "EMI", "EAF", "GRC", "GAG"],
            ),
        },
    ),
    15: (
        "Mandibular fenestrae, relation between surangular-angular suture",
        {
            "0": (
                "suture passes ventrally to the posterior margin of the mandibular fenestrae",
                ["CRO", "TOM", "EAF", "EOT"],
            ),
            "1": (
                "suture linear and contacts the posterior margin of the mandibular fenestrae",
                ["ALL", "MEL", "EMI", "GRN", "GAB", "GAG"],
            ),
        },
    ),
    16: (
        "Surangular, lateromedial portion, relation between the dentary alveoli",
        {
            "0": (
                "anterior portion of lateromedial face of surangular ends before the last dentary teeth",
                ["ALL", "MEL", "EOT", "EMI", "EAF", "GRC", "GRZ", "IKG", "SIQ"],
            ),
            "1": (
                "lateral portion of surangular sends an anterior process that exceeds at least the last dentary tooth",
                ["CRO", "TOM", "PIJ", "GAB", "GAG"],
            ),
        },
    ),
    17: (
        "Surangular, posterior region of adductor fossa, suture with articular, localization",
        {
            "0": (
                "surangular-articular suture located on a plane surface",
                ["ALL", "MEL", "CRO", "EAF"],
            ),
            "1": (
                "suture located between the wall formed by the articular and the internal face of the articular fossa",
                ["TOM", "EOT", "TMA", "EMI", "GRC", "GRN", "IKG", "GAB", "GAG"],
            ),
        },
    ),
    18: (
        "Surangular, posterior portion, relation of contact with retroarticular process",
        {
            "0": (
                "posterior process of surangular reaches the lateroposterior end of the retroarticular process",
                ["MEL", "CRO", "TOM", "EOT", "GAB"],
            ),
            "1": (
                "contact does not occur; surangular ends around the lateromedial portion of the retroarticular process",
                ["ALL", "TMA", "EMI", "EAF", "GRC", "GRN", "SIQ", "GAG"],
            ),
        },
    ),
    19: (
        "Coronoid, relation between coronoid and the foramen intermandibularis medius",
        {
            "0": (
                "foramen intermandibularis medius entirely surrounded by the coronoid",
                ["MEL"],
            ),
            "1": (
                "foramen intermandibularis medius totally obliterated by the coronoid",
                ["GAB"],
            ),
            "2": (
                "coronoid suture bounds the posterior half of the foramen intermandibularis medius",
                ["ALL", "CRO", "TOM", "GRC", "SIQ", "GAG"],
            ),
        },
    ),
    20: (
        "Mandibular symphysis, extension of dentary symphysis based on number of dentary alveoli",
        {
            "0": (
                "mandibular symphysis extends for no more than four or five alveoli",
                ["ALL", "MEL", "CRO"],
            ),
            "1": (
                "mandibular symphysis extends for six to eight alveoli",
                ["ARG"],
            ),
            "2": (
                "mandibular symphysis extends for more than eight alveoli",
                [
                    "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "EAF",
                    "GRC", "GRZ", "PIJ", "IKG", "SIQ", "HEC", "GAB", "GAG",
                ],
            ),
        },
    ),
    21: (
        "Dentary, alveolus, relation of size between the third and fourth alveolus of dentary",
        {
            "0": (
                "homodont dentition; all first dentary alveoli have the same size",
                ["EOT", "TNE", "EMI", "ELE", "ARG", "PIJ", "IKG"],
            ),
            "1": (
                "fourth dentary alveolus larger than the third",
                [
                    "ALL", "MEL", "CRO", "TOM", "TMA", "EAF",
                    "GRC", "GRZ", "SIQ", "GAB", "GAG",
                ],
            ),
        },
    ),
    22: (
        "Dentary, alveolus, positioning of the fourth alveolus in relation to the third",
        {
            "0": (
                "medial margin of the fourth alveolus does not surpass the medial margin of the third",
                [
                    "ALL", "MEL", "CRO", "TOM", "EOT", "TNE", "EMI",
                    "ELE", "ARG", "EAF",
                ],
            ),
            "1": (
                "fourth alveolus surpasses the medial margin of the third, being more dorsal and medially detached",
                ["GRC", "GRZ", "PIJ", "IKG", "SIQ", "GAB", "GAG"],
            ),
        },
    ),
    23: (
        "Dentary, alveolus, positioning of the second alveolus in relation to the first",
        {
            "0": ("second dentary alveolus beside the first", ["ALL", "MEL", "CRO"]),
            "1": (
                "second dentary alveolus immediately behind the first",
                ["TOM", "EOT", "TNE", "EMI", "ELE", "ARG", "EAF", "IKG", "SIQ"],
            ),
            "2": (
                "second dentary alveolus detached laterally, with its medial margin at the same level as the lateral margin of the first",
                ["GRC", "GRZ", "PIJ", "GAB", "GAG"],
            ),
        },
    ),
    24: (
        "Rostrum, external naris, format",
        {
            "0": (
                "external naris compressed anteroposteriorly, wider than long",
                ["GRJ", "GRC", "GRS"],
            ),
            "1": (
                "external naris circular to subcircular",
                [
                    "ALL", "MEL", "CRO", "TOM", "EOT", "TNE", "TMA", "TNQ",
                    "ELE", "ARG", "EAF", "EAN", "GRZ", "GRN", "PIJ", "SIQ",
                    "GAB", "GAG",
                ],
            ),
        },
    ),
    25: (
        "Rostrum, premaxillae, configuration of anterior margin",
        {
            "0": (
                "anterior tip of premaxillae rounded",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TNQ", "ELE", "ARG", "GRZ", "GRS"],
            ),
            "1": (
                "anterior tip of premaxillae with an anterior process",
                ["EAF", "EAN", "GRJ", "GRC", "GRZ", "GRN", "PIJ", "SIQ", "GAB", "GAG"],
            ),
        },
    ),
    26: (
        "Rostrum, contact between nasal and premaxillae",
        {
            "0": (
                "posterior process of premaxillae contacts the anterior process of the nasal",
                [
                    "ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI",
                    "ELE", "ARG", "EAF", "EAN", "GRJ", "GRC", "GRZ", "GRN",
                    "GRS", "PIJ", "IKG", "SIQ",
                ],
            ),
            "1": (
                "anterior process of the nasal is short and does not reach the premaxillae; both maxillae meet medially in dorsal view",
                ["HEC", "UFA", "GAL", "GAB", "GBR", "GAG"],
            ),
        },
    ),
    27: (
        "Rostrum, dorsal view, maxillae, posterior process",
        {
            "0": (
                "posterior process of maxillae located within the anterior portion of the lacrimal",
                ["MEL", "TOM"],
            ),
            "1": (
                "posterior process of maxillae borders the anterior portion of the nasal and lacrimal",
                [
                    "ALL", "CRO", "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE",
                    "ARG", "OCE", "EAF", "EAN", "PIJ", "IKG", "SIQ", "UFA",
                ],
            ),
            "2": (
                "posterior process of maxillae penetrates between the lacrimal and nasals, reducing their anterior contact",
                ["GRC", "GRS", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    28: (
        "Rostrum, frontal, anterior process, suture morphology with nasal",
        {
            "0": (
                "frontal forms a broad sutural complex with the nasal",
                ["ALL", "ELE", "OCE"],
            ),
            "1": (
                "simple contact, with a wedge-shaped anterior process of the frontal within the nasals",
                [
                    "CRO", "EOT", "TMA", "TNE", "TNQ", "EMI", "EAF", "EAN",
                    "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "UFA", "GAB",
                    "GBR", "GAL", "GAG",
                ],
            ),
        },
    ),
    29: (
        "Rostrum, frontal anterior process, length in relation with the anterior process of prefrontal",
        {
            "0": (
                "anterior process of the frontal does not exceed the anterior process of the prefrontal",
                [
                    "ALL", "MEL", "CRO", "EOT", "TNE", "EMI", "ELE", "ARG",
                    "OCE", "EAF", "EAN", "GRC", "GRS", "UFA",
                ],
            ),
            "1": (
                "anterior process of the frontal exceeds anteriorly the anterior process of the prefrontal",
                ["TOM", "TNQ", "PIJ", "IKG", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    30: (
        "Rostrum, frontal anterior process, length in relation with the anterior process of jugal",
        {
            "0": (
                "anterior process of the frontal does not exceed the anterior process of the jugal",
                ["ALL", "MEL", "CRO", "TOM", "TNE", "EMI", "ELE", "GRC", "GRS", "UFA"],
            ),
            "1": (
                "anterior process of the frontal exceeds anteriorly the anterior process of the jugal",
                ["EOT", "ARG", "OCE", "EAN", "PIJ", "IKG", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    31: (
        "Orbit, margin elevation",
        {
            "0": (
                "only the posterior margin of the orbit is elevated",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "OCE", "PIJ"],
            ),
            "1": (
                "orbit telescoped",
                ["GRC", "GRZ", "GRN", "GRS", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    32: (
        "Orbit, lateral margin, morphology in lateral view of the ascending lamina of jugal",
        {
            "0": (
                "ascending lamina of the jugal convex or plane dorsally, surpassing the postorbital bar and preventing lateral exposition of its basis",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "ascending lamina of the jugal more posteriorly restricted, not overhanging the postorbital bar, which has a prominent ventral notch",
                [
                    "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "OCE",
                    "EAF", "EAN", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG",
                    "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG",
                ],
            ),
        },
    ),
    33: (
        "Orbit, width of the interorbital space",
        {
            "0": (
                "interorbital space similar in width to the maximum width of the nasals",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "EMI", "ELE", "ARG", "OCE", "EAF", "EAN", "PIJ", "IKG", "SIQ"],
            ),
            "1": (
                "interorbital space large, similar to the minimum width of the rostrum and larger than the maximum width of the nasals",
                ["TNE", "TNQ", "GRC", "GRZ", "GRN", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    34: (
        "Skull roof, variations on the planar axis",
        {
            "0": ("skull roof with ventral variation", ["ALL", "MEL", "CRO", "TOM"]),
            "1": (
                "skull roof plane",
                [
                    "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "OCE",
                    "EAF", "EAN", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG",
                    "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG",
                ],
            ),
        },
    ),
    35: (
        "Skull roof, postorbital, anterior process of the lateral portion that composes the lateroposterior margin of the orbit",
        {
            "0": (
                "lateral portion of the postorbital with an anterolateral process; angle less than 90 degrees between the posterior margin of the orbit and the anterolateral margin of the skull roof",
                ["GRC", "GRZ", "GRN", "GRS", "UFA"],
            ),
            "1": (
                "posterior margin of the orbit at 90 degrees or more with the anterolateral margin of the skull roof",
                [
                    "ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ",
                    "EMI", "ELE", "ARG", "OCE", "EAF", "EAN", "PIJ", "IKG",
                    "SIQ", "GAB", "GBR", "GAL", "GAG",
                ],
            ),
        },
    ),
    36: (
        "Skull roof, frontal-parietal suture, relation with supratemporal fenestrae",
        {
            "0": (
                "frontal-parietal suture entirely exposed dorsally on the skull roof",
                ["ALL", "MEL", "CRO", "TOM", "EMI", "ELE", "PIJ", "IKG"],
            ),
            "1": (
                "frontal-parietal suture entering entirely or modestly on the supratemporal fenestrae",
                ["EOT", "TMA", "TNE", "TNQ", "ARG", "OCE", "EAF", "EAN", "GRC", "GRZ", "GRN", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    37: (
        "Skull roof, frontal-parietal suture, format",
        {
            "0": (
                "frontal-parietal suture concavo-convex",
                ["ALL", "TOM", "EMI", "ELE", "ARG", "OCE", "EAF", "EAN", "GRS", "PIJ"],
            ),
            "1": (
                "frontal-parietal suture linear",
                ["MEL", "CRO", "EOT", "TMA", "TNE", "AKT", "GRC", "GRZ", "GRN", "IKG", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    38: (
        "Skull roof, squamosal-postorbital suture, orientation of the suture in ventral portion",
        {
            "0": ("squamosal-postorbital suture oriented medially", ["ALL", "MEL", "CRO", "TOM"]),
            "1": (
                "squamosal-postorbital suture oriented ventrally",
                ["GRN", "GRS", "PIJ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    39: (
        "Skull roof, interfenestral bar formed by parietal, width in relation with the lateral margin of the supratemporal fenestrae",
        {
            "0": (
                "interfenestral bar narrow relative to the lateral margin of the supratemporal fenestrae",
                ["ALL", "MEL", "CRO", "TOM", "TNE", "EMI", "ELE", "ARG", "OCE", "GRZ", "GRS"],
            ),
            "1": (
                "interfenestral bar wide relative to the lateral margin of the supratemporal fenestrae",
                ["EOT", "TMA", "TNQ", "EAF", "EAN", "AKT", "GRC", "GRN", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    40: (
        "Skull roof, margins of supratemporal fenestrae, width of the posterior margin in relation with the lateral one",
        {
            "0": (
                "posterior margin of the supratemporal fenestrae thinner than the lateral margin",
                ["EAF", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA"],
            ),
            "1": (
                "posterior margin of the supratemporal fenestrae larger than the lateral margin",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "ARG", "OCE", "EAN", "AKT", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    41: (
        "Skull roof, supratemporal fenestrae, format",
        {
            "0": (
                "supratemporal fenestrae subcircular, with margins equidistant",
                ["ALL", "TOM", "EOT", "EMI", "ELE", "EAF", "EAN", "AKT", "PIJ", "GAB", "GAL"],
            ),
            "1": (
                "supratemporal fenestrae elliptical, longer than wide",
                ["MEL", "CRO", "ARG", "OCE"],
            ),
            "2": (
                "supratemporal fenestrae square-shaped, wider than long",
                ["TMA", "TNE", "TNQ", "GRC", "GRZ", "GRN", "GRS", "IKG", "SIQ", "UFA", "GBR", "GAG"],
            ),
        },
    ),
    42: (
        "Skull roof, lateral margins at the level of postorbital-squamosal suture",
        {
            "0": (
                "lateral margins of the skull roof medially compressed",
                ["TNE", "GRC", "GRZ", "GRS", "PIJ", "IKG", "SIQ", "UFA"],
            ),
            "1": (
                "lateral margins of the skull roof linear, parallel or directed anteromedially",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "EMI", "ELE", "ARG", "OCE", "EAN", "AKT", "GRN", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    43: (
        "Skull roof, squamosal, lateral margin above the recessus oticus externus",
        {
            "0": (
                "squamosal with a ventral process that partially reduces the exposition of the recessus oticus externus",
                ["GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "UFA"],
            ),
            "1": (
                "squamosal with a linear margin on its ventral portion",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "OCE", "EAF", "EAN", "AKT", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    44: (
        "Skull roof, squamosal, extension of the posterior process (squamosal prongs) in relation to the anterior process",
        {
            "0": (
                "squamosal prong long, longer than the anterior process of the squamosal",
                ["ARG", "EAF", "EAN", "GRC", "GRZ", "GRS", "PIJ", "IKG", "SIQ"],
            ),
            "1": (
                "squamosal prong smaller or at most the same length as the anterior process",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "OCE", "AKT", "GRN", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    45: (
        "Skull roof, squamosal, squamosal prongs, orientation",
        {
            "0": (
                "squamosal prongs posterolaterally oriented",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "ARG", "OCE", "EAF", "EAN", "IKG"],
            ),
            "1": (
                "squamosal prongs posteriorly oriented",
                ["AKT", "GRC", "GRZ", "GRN", "GRS", "PIJ", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    46: (
        "Skull roof, positioning of the parietal-supraoccipital suture",
        {
            "0": (
                "parietal-supraoccipital suture exposed posteriorly in occipital view",
                ["MEL", "EMI", "IKG"],
            ),
            "1": (
                "supraoccipital exposed dorsally on the skull table, with the suture not reaching the posterior margin of the skull roof",
                ["ALL", "CRO", "PIJ"],
            ),
            "2": (
                "anterior process of the supraoccipital penetrates the posterior portion of the parietal; the suture is exposed on the posterior margin of the skull roof",
                ["TOM", "EOT", "TMA", "TNE", "TNQ", "ELE", "ARG", "OCE", "EAF", "EAN", "AKT", "GRC", "GRN", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    47: (
        "Postorbital bar, slope relationship with skull roof",
        {
            "0": (
                "postorbital bar slopes laterally, with the ventral portion more lateral than the dorsal portion",
                ["ALL", "MEL", "CRO", "TOM", "EMI", "ELE", "ARG", "OCE", "PIJ", "IKG"],
            ),
            "1": (
                "postorbital bar vertical, obscured by the skull roof in dorsal view",
                ["EOT", "TMA", "TNE", "EAF", "EAN", "AKT", "GRC", "GRN", "GRS", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    48: (
        "Postorbital bar, contact relation with the margin of the jugal",
        {
            "0": (
                "postorbital bar contacts the medial portion of the jugal",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "EAF", "PIJ", "IKG"],
            ),
            "1": (
                "postorbital bar contacts and is flush with the dorsal region of the jugal",
                ["ARG", "GRC", "GRZ", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    49: (
        "Postorbital bar, postorbital, ventral process contact with other bones",
        {
            "0": (
                "ventral process of the postorbital contacts the jugal ventrally and both the squamosal and quadratojugal posteriorly",
                ["MEL", "EOT", "TMA", "TNE", "EMI", "ELE", "EAF", "EAN", "GRC"],
            ),
            "1": (
                "ventral process of the postorbital contacts the jugal ventrally and the squamosal posteriorly",
                ["ALL", "CRO", "TOM", "ARG", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    50: (
        "Postorbital bar, size and format relation",
        {
            "0": (
                "postorbital bar slender, with circular to subcircular transection",
                ["ALL", "MEL", "CRO", "TOM", "EMI", "ELE", "ARG", "PIJ", "GAL"],
            ),
            "1": (
                "postorbital bar massive, with anteroposteriorly elongated transection",
                ["EOT", "TMA", "TNE", "EAF", "GRC", "GRZ", "GRS", "IKG", "UFA", "GAB", "GBR", "GAG"],
            ),
        },
    ),
    51: (
        "Postorbital bar, lateral margin configuration",
        {
            "0": (
                "lateral margin straight, without ornamentation or with only small tuberosity",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "EMI", "ELE", "ARG", "PIJ", "IKG", "SIQ"],
            ),
            "1": (
                "lateral margin with a platform-like lateral projection",
                ["EAF", "GRC", "GRZ", "GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    52: (
        "Recessus oticus externus, ventral and dorsal rims of squamosal groove for external ear valve musculature",
        {
            "0": ("external ear valve musculature rims parallel", ["ALL", "MEL", "CRO", "TOM"]),
            "1": (
                "ventral and dorsal rims of the squamosal groove flare anteriorly",
                ["EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "EAF", "AKT", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    53: (
        "Recessus oticus externus, configuration of the posterior margin",
        {
            "0": ("posterior margin of the recessus oticus externus bowed", ["ALL", "MEL", "CRO", "TOM"]),
            "1": (
                "posterior margin of the recessus oticus externus smooth, almost straight",
                ["EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "EAF", "AKT", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    54: (
        "Rostrum, premaxillae, number of alveoli",
        {
            "0": ("three premaxillary alveoli", ["GRS"]),
            "1": ("four premaxillary alveoli", ["GRJ", "GRC", "GRZ", "GRN", "PIJ"]),
            "2": (
                "five premaxillary alveoli",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TNQ", "EMI", "ELE", "ARG", "EAN", "GAB", "GAG"],
            ),
        },
    ),
    55: (
        "Rostrum, premaxillae, format of the ventral posterior process",
        {
            "0": (
                "posterior process of the premaxillae W-shaped, with the maxillae sending an anterior process between the premaxillae",
                ["TOM", "ELE", "ARG", "EAN"],
            ),
            "1": ("posterior process of the premaxillae concavo-convex", ["ALL", "MEL", "CRO"]),
            "2": (
                "posterior process of the premaxillae wedge-shaped",
                ["EOT", "TMA", "TNE", "TNQ", "GRJ", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GAG"],
            ),
        },
    ),
    56: (
        "Rostrum, premaxillae, interalveolar space variation between the first three alveoli",
        {
            "0": (
                "no differentiation between the interalveolar spaces of the first three premaxillary alveoli",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ", "ELE", "ARG", "GRZ", "PIJ"],
            ),
            "1": (
                "diastema between the second and third alveoli greater than between the first and second",
                ["EAF"],
            ),
            "2": (
                "diastema between the first and second alveoli greater than between the second and third",
                ["EAN", "GRJ", "GRC", "GRN", "GRS", "GAB", "GAG"],
            ),
        },
    ),
    57: (
        "Suborbital fenestrae, lateral margin format",
        {
            "0": (
                "lateral margin of the suborbital fenestrae with an angular edge (~90 degrees), formed by the retreat of the ectopterygoid",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TNE", "TNQ", "GRS", "GBR"],
            ),
            "1": (
                "lateral margin of the suborbital fenestrae bowed, forming a tenuous internal concavity",
                ["TMA", "EMI", "ELE", "ARG", "EAF", "GRC", "GRZ", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GAL", "GAG"],
            ),
        },
    ),
    58: (
        "Palatine, portion delimited between the suborbital fenestrae, anterior portion, relation of contact with maxillae",
        {
            "0": (
                "posterior process of the maxillae penetrates the anterior portion between the suborbital fenestrae of the palatines, forming a medial notch on the palatine sutures",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "EMI", "ELE", "ARG", "GRC", "PIJ", "IKG", "HEC"],
            ),
            "1": (
                "posterior process of the maxillae only borders the palatine, keeping the palatine sutures straight",
                ["GRS", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    59: (
        "Palatine, anterior process, format of the suture within maxillae",
        {
            "0": ("palatine anterior process wide and concavo-convex", ["ALL", "MEL", "CRO"]),
            "1": (
                "posterior process of the maxillae within the medial portion, forming a W-shaped suture",
                ["TMA", "EMI", "ELE", "ARG", "GAB"],
            ),
            "2": (
                "palatine anterior process wedge-shaped",
                ["TOM", "EOT", "TNE", "TNQ", "EAF", "EAN", "GRC", "GRZ", "GRS", "PIJ", "IKG", "SIQ", "HEC", "UFA", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    60: (
        "Interfenestral bar between the suborbital fenestrae, anterior portion that composes the medioanterior margin of the suborbital fenestrae, proportions with the medial portion",
        {
            "0": (
                "anterior portion of the interfenestral bar wider than its medial portion",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNQ", "GRC", "GRZ", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GAL"],
            ),
            "1": (
                "anterior portion of the interfenestral bar similar in width to or thinner than its medial portion",
                ["EOT", "EMI", "ELE", "ARG", "GBR", "GAG"],
            ),
        },
    ),
    61: (
        "Interfenestral bar between the suborbital fenestrae, posterior portion that composes the medioposterior margin of the suborbital fenestrae, proportions with the medial portion",
        {
            "0": (
                "posterior portion of the interfenestral bar wider than its medial portion",
                ["ALL", "MEL", "CRO", "TOM", "TNQ", "GRC", "GRZ", "GRS", "PIJ", "SIQ", "UFA", "GAB", "GAL"],
            ),
            "1": (
                "posterior portion of the interfenestral bar similar in width to or thinner than its medial portion",
                ["EOT", "TMA", "EMI", "ELE", "ARG", "IKG", "GBR", "GAG"],
            ),
        },
    ),
    62: (
        "Interfenestral bar between the suborbital fenestrae, positioning of the lateral portion of the palatine that composes the medial wall of the suborbital fenestrae",
        {
            "0": (
                "lateral margin of the palatine visible in ventral view, at a different level relative to the medial portion",
                ["GRC", "GRZ", "GRS", "UFA"],
            ),
            "1": (
                "lateral portion of the palatine verticalized and not visible in ventral view",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNQ", "EMI", "ELE", "ARG", "PIJ", "IKG", "SIQ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    63: (
        "Pterygoid, format of the region anterior to the choana",
        {
            "0": (
                "pterygoid with a continuous concavity anterior to the choana",
                ["ALL", "EOT", "TMA", "TNQ", "EMI", "ELE", "ARG", "GRZ", "GRS", "UFA"],
            ),
            "1": (
                "two cavities anterior to the choana, separated by an elevation on the suture of the pterygoids",
                ["GAB", "GAL"],
            ),
            "2": (
                "pterygoid portion anterior to the choana planar",
                ["MEL", "CRO", "TOM", "GRC", "PIJ", "IKG", "SIQ", "GBR", "GAG"],
            ),
        },
    ),
    64: (
        "Pterygoid, posterior process, size and general format of posterior portion",
        {
            "0": (
                "posterior process of the pterygoid large, forming a concavo-convex posterior margin",
                ["ALL", "MEL", "CRO", "TOM", "TMA", "EMI", "ELE", "ARG", "PIJ"],
            ),
            "1": (
                "posterior process of the pterygoid small, forming a linear posterior margin",
                ["GRC", "GRZ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    65: (
        "Ectopterygoid, extension of the posterior process in relation with the pterygoid flange",
        {
            "0": (
                "posterior process of the ectopterygoid does not reach the posterior margin of the pterygoid flange",
                ["TNE", "PIJ"],
            ),
            "1": (
                "posterior process of the ectopterygoid long, reaching the posterior margin of the pterygoid flange",
                ["ALL", "MEL", "CRO", "TOM", "TMA", "EMI", "ELE", "EAF", "GRC", "GRZ", "IKG", "GAB", "GAL", "GAG"],
            ),
        },
    ),
    66: (
        "Ectopterygoid, participation on the postorbital bar",
        {
            "0": (
                "ectopterygoid contacts only the ventral region of the postorbital bar",
                ["ALL", "MEL", "IKG"],
            ),
            "1": (
                "ectopterygoid sends a dorsal process that compounds the internal face of the postorbital bar",
                ["CRO", "TOM", "TMA", "TNE", "EMI", "ELE", "ARG", "GRC", "GRS", "PIJ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    67: (
        "Quadrate, foramen aereum, size",
        {
            "0": ("foramen aereum comparatively large", ["EMI", "ELE"]),
            "1": (
                "foramen aereum small or quadrate obliterates it",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ", "ARG", "EAF", "EAN", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    68: (
        "Quadrate, relation of positioning between the hemicondyles in dorsal view",
        {
            "0": (
                "anteroposterior notch between the hemicondyles, with the lateral hemicondyle larger than the medial",
                ["ALL", "MEL", "CRO", "TOM", "EAN"],
            ),
            "1": (
                "medial hemicondyle larger than the lateral",
                ["TNQ", "EMI", "ELE", "ARG", "GRC", "GRZ", "GRN", "GRS", "PIJ", "SIQ", "UFA", "GBR", "GAL"],
            ),
            "2": (
                "margin between the hemicondyles linear or convex",
                ["EOT", "TMA", "TNE", "EAF", "IKG", "GAB", "GAG"],
            ),
        },
    ),
    69: (
        "Quadrate, medial hemicondyle, orientation in relation with the lateral hemicondyle in occipital view",
        {
            "0": (
                "medial hemicondyle horizontally oriented relative to the lateral hemicondyle",
                ["ALL", "MEL", "CRO", "EOT", "TMA", "TNE", "TNQ", "IKG"],
            ),
            "1": (
                "medial hemicondyle ventrally flexed relative to the lateral hemicondyle",
                ["TOM", "EMI", "ELE", "ARG", "EAF", "EAN", "GRC", "GRZ", "GRN", "GRS", "PIJ", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    70: (
        "Exoccipital, visibility of the exoccipital-squamosal suture on dorsal view",
        {
            "0": (
                "exoccipital inclined posteriorly, exposing the exoccipital-squamosal suture dorsally",
                ["AKT", "GRC", "GRZ", "GRN", "GRS", "UFA"],
            ),
            "1": (
                "exoccipital vertical, with the exoccipital-squamosal suture not accessible in dorsal view",
                ["ALL", "MEL", "CRO", "TOM", "EOT", "TMA", "TNE", "TNQ", "EMI", "ELE", "ARG", "EAF", "EAN", "PIJ", "IKG", "SIQ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    71: (
        "Exoccipital, relation with the basioccipital tubera",
        {
            "0": (
                "exoccipital terminates dorsally to the basioccipital tubera",
                ["ALL", "MEL", "CRO", "EOT", "TMA", "TNE", "OCE"],
            ),
            "1": (
                "exoccipital with a ventral process that participates in the basioccipital tubera",
                ["TOM", "EMI", "ELE", "ARG", "EAF", "EAN", "AKT", "GRC", "GRZ", "GRN", "GRS", "PIJ", "IKG", "SIQ", "UFA", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    72: (
        "Braincase, anterior foramen to the palatine ramus of cranial nerve VII, relation with the basisphenoid rostrum",
        {
            "0": (
                "anterior foramen to the palatine ramus of cranial nerve VII ventral to the basisphenoid rostrum",
                ["EMI", "ELE"],
            ),
            "1": (
                "palatine ramus of cranial nerve VII ventrolateral to the basisphenoid rostrum",
                ["ALL", "MEL", "CRO", "EOT", "TMA", "TNE", "ARG", "EAF", "GRC", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    73: (
        "Braincase, morphology of the lateral portion of basisphenoid rostrum",
        {
            "0": (
                "lateral portion of the basisphenoid rostrum smooth",
                ["CRO", "TOM", "ARG"],
            ),
            "1": (
                "lateral portion of the basisphenoid rostrum with a groove",
                ["ALL", "MEL", "TMA", "TNE", "EMI", "EAF", "AKT", "GRC", "PIJ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    74: (
        "Braincase, basisphenoid, size of the portion located ventrally to basioccipital",
        {
            "0": (
                "basisphenoid thin in the portion located ventrally to the basioccipital",
                ["ALL", "MEL", "CRO", "EOT", "TMA", "TNE", "EMI", "AKT", "GRZ", "SIQ"],
            ),
            "1": (
                "basisphenoid portion located ventrally to the basioccipital large anteroposteriorly",
                ["EAF", "GRC", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    75: (
        "Braincase, external wall, prootic exposure",
        {
            "0": (
                "prootic obscured by the quadrate and laterosphenoid on the external wall",
                ["ALL", "MEL", "CRO", "AKT", "GRC", "GRN", "PIJ"],
            ),
            "1": (
                "prootic exposure large",
                ["TOM", "TNE", "EAF", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    76: (
        "Braincase, laterosphenoid, orientation of the capitate process in relation with the median line",
        {
            "0": (
                "capitate process anteroposteriorly oriented relative to the median line",
                ["ALL", "MEL", "CRO", "TOM", "EMI"],
            ),
            "1": (
                "capitate process laterally oriented relative to the median line",
                ["TMA", "TNE", "ARG", "EAF", "AKT", "GRC", "PIJ", "GAB", "GBR", "GAL", "GAG"],
            ),
        },
    ),
    77: (
        "Braincase, prefrontal pillar, dorsal margin format",
        {
            "0": (
                "dorsal margin of the prefrontal pillar anteroposteriorly expanded",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "dorsal margin of the prefrontal pillar narrow, without expansion",
                ["TMA", "TNE", "ELE", "EAF", "GRC", "GAG"],
            ),
        },
    ),
    78: (
        "Braincase, prefrontal pillar, medial process format",
        {
            "0": (
                "medial process of the prefrontal pillar expanded anteroposteriorly",
                ["ALL", "MEL", "CRO", "TOM"],
            ),
            "1": (
                "medial process of the prefrontal pillar expanded dorsoventrally",
                ["EMI", "EAF", "GAG"],
            ),
        },
    ),
}


def _list_text(values: list[int]) -> str:
    return ", ".join(str(v) for v in values) if values else "nenhum"


def main() -> None:
    assert len(CHARACTERS) == 78, len(CHARACTERS)
    # Caracter 5 foi definido com lista no lugar de tupla; normaliza.
    normalized: dict[int, tuple[str, dict[str, tuple[str, list[str]]]]] = {}
    for h, (subject, states) in CHARACTERS.items():
        fixed = {}
        for state, value in states.items():
            if isinstance(value, list):
                phrase, codes = value[0], value[1]
            else:
                phrase, codes = value
            fixed[state] = (phrase, codes)
        normalized[h] = (subject, fixed)

    used_codes = {code for _, (_, states) in normalized.items() for _, codes in states.values() for code in codes}
    unknown = used_codes - set(SPECIES)
    if unknown:
        raise SystemExit(f"codigos de especie desconhecidos: {sorted(unknown)}")
    missing = set(SPECIES) - used_codes
    if missing:
        raise SystemExit(f"especies sem nenhuma ocorrencia: {sorted(missing)}")

    per_species: dict[str, list[tuple[int, str, str, str]]] = defaultdict(list)
    for h in sorted(normalized):
        subject, states = normalized[h]
        for state in sorted(states):
            predicate, codes = states[state]
            for code in codes:
                per_species[code].append((h, state, subject, predicate))

    ordered_codes = sorted(SPECIES, key=lambda c: SPECIES[c].lower())
    root = Path(__file__).resolve().parent.parent

    # ---------------------------------------------------------- CSV longo
    csv_path = root / "homologos_frases_para_embedding.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            ["species", "homologue", "state", "subject", "predicate", "phrase", "note"]
        )
        for code in ordered_codes:
            name = SPECIES[code]
            entries = sorted(per_species.get(code, []), key=lambda e: (e[0], e[1]))
            for h, state, subject, predicate in entries:
                note = NOTES.get((code, h), "")
                writer.writerow(
                    [
                        name,
                        h,
                        state,
                        subject,
                        predicate,
                        f"{subject} — {predicate}",
                        note,
                    ]
                )

    # --------------------------------------------------------- matriz presenca
    matrix_path = root / "homologos_matriz_presenca.csv"
    with matrix_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["species"] + [str(h) for h in range(1, 79)])
        for code in ordered_codes:
            by_h: dict[int, list[str]] = defaultdict(list)
            for h, state, _s, _p in per_species.get(code, []):
                by_h[h].append(state)
            row = [SPECIES[code]]
            row.extend("|".join(sorted(by_h[h])) if h in by_h else "" for h in range(1, 79))
            writer.writerow(row)

    # ---------------------------------------------------------------- JSON
    payload = {
        "source": "Secao 5.3 - Character codification: homologues proposition",
        "conventions": {
            "homologue": "numero do caracter (1..78)",
            "state": "codigo do predicado entre parenteses no texto, ex. [23(1)] -> 1",
            "phrase": "sujeito (titulo do caracter) + ' — ' + predicado do estado",
            "absence": "especie nao nominada no estado = ausente (mascara 0)",
            "scoring": "os escores do texto permanecem como no original; quando ausente, nao ha phrase",
        },
        "species": [
            {
                "name": SPECIES[code],
                "homologues": [
                    {
                        "homologue": h,
                        "state": int(state),
                        "subject": subject,
                        "predicate": predicate,
                        "phrase": f"{subject} — {predicate}",
                        "note": NOTES.get((code, h), ""),
                    }
                    for h, state, subject, predicate in sorted(
                        per_species.get(code, []), key=lambda e: (e[0], e[1])
                    )
                ],
            }
            for code in ordered_codes
        ],
        "notes": EXTRA_NOTES,
    }
    json_path = root / "homologos_frases_para_embedding.json"
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ---------------------------------------------------------------- Markdown
    lines: list[str] = []
    add = lines.append
    add("# Homólogos sujeito/predicado por espécie — frases para embedding\n")
    add(
        "Fonte: seção 5.3, *Character codification: homologues proposition* "
        "(78 caracteres). Documento gerado por `scripts/gerar_homologos.py`.\n"
    )
    add("## Convenções\n")
    add(
        "- **Homólogo (h):** número do carácter, 1–78.\n"
        "- **Estado:** código do predicado entre parênteses no texto "
        "(ex.: `[23(1)]` → estado 1).\n"
        "- **Frase:** sujeito (título do carácter) + ` — ` + predicado do estado.\n"
        "- **Presença:** só entram as espécies nominadas no estado. Espécie não "
        "nominada é considerada **ausente** nesse homólogo (máscara 0).\n"
        "- As frases estão em inglês, como no texto de origem.\n"
    )
    add("## Observações gerais\n")
    for note in EXTRA_NOTES:
        add(f"- {note}")
    add("")

    add("## Tratamento da ausência — sugestão\n")
    add(
        "- **Não embedar a ausência como frase.** Ausência é uma máscara "
        "estrutural (0/1), não um predicado semântico. Se todas as espécies "
        "sem o homólogo recebessem o mesmo embedding de 'ausente', elas "
        "ficariam artificialmente similares — justamente o que se quer evitar.\n"
        "- **Separe dois canais:** (i) máscara de presença P(i,h); (ii) "
        "embedding da frase presente. Compare duas espécies apenas nos "
        "homólogos com P=1 em ambas e normalize pela sobreposição. No "
        "`FILO MAID`, `D_geo` usa a soma por pares `h ∈ O_i ∩ O_j` e `D_ord` "
        "usa a interseção comum dos três; a máscara já impede que a ausência "
        "seja somada como similaridade.\n"
        "- **Evite vetor zero como 'ausente' sem máscara.** O vetor zero tem "
        "norma nula, cosseno indefinido e distorce distâncias. Se o modelo "
        "exigir matriz densa, use um token `[AUSENTE]` explícito + máscara, "
        "e exclua-o da similaridade (ou trate presença/ausência em um canal "
        "binário separado).\n"
        "- **Na inferência filogenética, classifique a ausência:** (a) "
        "ausência verdadeira/perda (pode ser informativa, ex. sinapomorfia) "
        "→ estado discreto em um carácter de presença/ausência; (b) dado "
        "faltante/não observado → `?`; (c) inaplicável (ex.: carácter 28 em "
        "Melanosuchus) → `-`, distinto de ausente. O embedding mede "
        "similaridade de descrições; não substitui a matriz de estados.\n"
        "- **Se houver distância/fusão:** use similaridade semântica apenas "
        "no compartilhado, com normalização pela sobreposição e/ou "
        "penalidade por baixa sobreposição (ex.: Jaccard das máscaras, "
        "mínimo de homólogos compartilhados). Não trate ausência como "
        "similaridade.\n"
        "- **Resolva os conflitos antes da árvore:** h25 em Gryposuchus "
        "croizati (estados 0 e 1) e h60 em Eothoracosaurus (estados 0 e 1); "
        "h15 em Eothoracosaurus foi atribuído ao estado 0 por nota de "
        "similaridade. Decida entre polimorfismo, missing ou um estado por "
        "espécime.\n"
    )
    add("")

    add("## Resumo por espécie\n")
    add("| Espécie | Homólogos presentes | Homólogos ausentes | Registros (estado) |")
    add("|---|---:|---:|---:|")
    for code in ordered_codes:
        name = SPECIES[code]
        entries = per_species.get(code, [])
        present = sorted({e[0] for e in entries})
        absent = [h for h in range(1, 79) if h not in set(present)]
        add(
            f"| {name} | {len(present)} | {len(absent)} | {len(entries)} |"
        )
    add("")

    add("## Espécies\n")
    for code in ordered_codes:
        name = SPECIES[code]
        entries = sorted(per_species.get(code, []), key=lambda e: (e[0], e[1]))
        present_h = sorted({e[0] for e in entries})
        present_set = set(present_h)
        absent = [h for h in range(1, 79) if h not in present_set]
        add(f"### {name}\n")
        add(
            f"**Homólogos presentes:** {len(present_h)}/78. "
            f"**Ausentes (não nominados):** {_list_text(absent)}.\n"
        )
        if entries:
            add("| Homólogo | Estado | Frase sujeito/predicado |")
            add("|---:|---:|---|")
            for h, state, subject, predicate in entries:
                add(f"| {h} | {state} | {subject} — {predicate} |")
            add("")
        else:
            add("Nenhum homólogo presente.\n")
        notes_here = sorted(
            [(h, NOTES[(code, h)]) for (c, h) in NOTES if c == code],
            key=lambda x: x[0],
        )
        if notes_here:
            add("**Observações:**\n")
            for h, note in notes_here:
                add(f"- h{h}: {note}")
            add("")
        add("---\n")

    md_path = root / "homologos_frases_para_embedding.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(
        json.dumps(
            {
                "species": len(SPECIES),
                "characters": len(normalized),
                "state_entries": sum(len(v) for v in per_species.values()),
                "present_pairs": sum(
                    1 for code in SPECIES for e in per_species.get(code, [])
                ),
                "files": [
                    md_path.name,
                    csv_path.name,
                    json_path.name,
                    matrix_path.name,
                ],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
