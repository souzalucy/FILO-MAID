"""Leitura de matriz/CSV de estados para os modelos filogeneticos A e B."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path

Catalog = dict[tuple[int, str], dict[str, str]]


def _split_states(cell: str) -> list[str]:
    text = str(cell).strip()
    if not text or text.lower() in {"na", "nan", "none", "?", "-", "ausente"}:
        return []
    return [p.strip() for p in text.replace(",", "|").split("|") if p.strip()]


def parse_phrase_catalog_csv_text(text: str) -> Catalog:
    """Le o catalogo longo com colunas species,homologue,state,subject,predicate,phrase."""
    reader = csv.DictReader(io.StringIO(text))
    lower_map = {
        str(f).strip().lower(): f for f in (reader.fieldnames or [])
    }
    if not {"homologue", "state"}.issubset(lower_map):
        raise ValueError("catalogo deve ter colunas homologue e state")

    def cell(row, name, default=""):
        key = lower_map.get(name)
        return default if key is None else str(row.get(key, default))

    catalog: Catalog = {}
    for row in reader:
        h_text = cell(row, "homologue").strip()
        state = cell(row, "state").strip()
        if not h_text or not state:
            continue
        h = int(h_text)
        phrase = cell(row, "phrase").strip()
        subject = cell(row, "subject").strip()
        predicate = cell(row, "predicate").strip()
        if not subject and not predicate and " — " in phrase:
            subject, predicate = [part.strip() for part in phrase.split(" — ", 1)]
        if not phrase:
            phrase = f"{subject} — {predicate}" if subject and predicate else (subject or predicate)
        catalog[(h, state)] = {
            "subject": subject,
            "predicate": predicate or phrase,
            "phrase": phrase or predicate,
        }
    if not catalog:
        raise ValueError("catalogo de frases vazio")
    return catalog


def load_builtin_catalog(path: str | Path) -> Catalog:
    return parse_phrase_catalog_csv_text(
        Path(path).read_text(encoding="utf-8")
    )


@dataclass
class CharacterInput:
    labels: list[str]
    observations: dict[int, dict[int, dict[str, float]]] = field(default_factory=dict)
    catalog: Catalog = field(default_factory=dict)

    def states_for(self, h: int) -> list[str]:
        return sorted(
            state for (homologue, state) in self.catalog if homologue == int(h)
        )


def parse_character_csv(
    text: str,
    builtin_catalog: Catalog | None = None,
) -> CharacterInput:
    """Detecta formato longo (com coluna state) ou matriz.

    Formato longo: `species,homologue,state,phrase` (subject/predicate/weight
    opcionais). Formato matriz: primeira coluna especie, demais colunas ids
    de homologo; estados nas celulas (`0`, `1`, `0|1`).
    """
    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration as exc:
        raise ValueError("CSV vazio") from exc
    fields = {str(h).strip().lower() for h in header}
    if {"species", "homologue"}.issubset(fields) and (
        "state" in fields or "phrase" in fields
    ):
        return _parse_long(text)
    return _parse_matrix(text, builtin_catalog)


def _parse_long(text: str) -> CharacterInput:
    reader = csv.DictReader(io.StringIO(text))
    lower_map = {
        str(f).strip().lower(): f for f in (reader.fieldnames or [])
    }
    if "state" not in lower_map:
        raise ValueError(
            "modelos A/B exigem CSV longo com coluna state (ou use a matriz)"
        )
    has_weight = "weight" in lower_map

    def cell(row, name):
        key = lower_map.get(name)
        return "" if key is None else str(row.get(key, ""))

    labels: list[str] = []
    label_to_id: dict[str, int] = {}
    observations: dict[int, dict[int, dict[str, float]]] = {}
    catalog: Catalog = {}
    for row in reader:
        species = cell(row, "species").strip()
        h_text = cell(row, "homologue").strip()
        state_text = cell(row, "state").strip()
        phrase = cell(row, "phrase").strip()
        if not species or not h_text or not state_text:
            continue
        if species not in label_to_id:
            label_to_id[species] = len(labels)
            labels.append(species)
        sid = label_to_id[species]
        h = int(h_text)
        weight = float(cell(row, "weight")) if has_weight and cell(row, "weight").strip() else 1.0
        states = _split_states(state_text) or [state_text]
        subject = cell(row, "subject").strip()
        predicate = cell(row, "predicate").strip()
        if not subject and not predicate and " — " in phrase:
            subject, predicate = [part.strip() for part in phrase.split(" — ", 1)]
        if not predicate:
            predicate = phrase
        if not phrase:
            phrase = f"{subject} — {predicate}" if subject and predicate else predicate
        for state in states:
            bucket = observations.setdefault(sid, {}).setdefault(h, {})
            bucket[state] = bucket.get(state, 0.0) + weight
            catalog[(h, state)] = {
                "subject": subject,
                "predicate": predicate,
                "phrase": phrase,
            }
    if not labels:
        raise ValueError("CSV longo sem registros validos")
    return CharacterInput(labels=labels, observations=observations, catalog=catalog)


def _parse_matrix(
    text: str,
    builtin_catalog: Catalog | None,
) -> CharacterInput:
    if builtin_catalog is None:
        raise ValueError("matriz exige catalogo embutido de frases")
    reader = csv.reader(io.StringIO(text))
    header = next(reader)
    if len(header) < 2:
        raise ValueError("matriz deve ter especie e homologos")
    columns: list[int] = []
    for label in header[1:]:
        try:
            columns.append(int(str(label).strip()))
        except ValueError as exc:
            raise ValueError(f"cabecalho de homologo invalido: {label!r}") from exc
    labels: list[str] = []
    observations: dict[int, dict[int, dict[str, float]]] = {}
    missing: set[tuple[int, str]] = set()
    for row in reader:
        if not row or not any(str(c).strip() for c in row):
            continue
        species = str(row[0]).strip()
        if not species:
            continue
        sid = len(labels)
        labels.append(species)
        for h, cell in zip(columns, row[1:]):
            states = _split_states(cell)
            if not states:
                continue
            weight = 1.0 / len(states)
            bucket = observations.setdefault(sid, {}).setdefault(int(h), {})
            for state in states:
                if (int(h), state) not in builtin_catalog:
                    missing.add((int(h), state))
                    continue
                bucket[state] = bucket.get(state, 0.0) + weight
    if missing:
        sample = ", ".join(f"h{h}/estado {s}" for h, s in sorted(missing)[:8])
        raise ValueError("estados sem frase no catalogo embutido: " + sample)
    if not labels:
        raise ValueError("matriz sem especies")
    return CharacterInput(
        labels=labels,
        observations=observations,
        catalog=dict(builtin_catalog),
    )
