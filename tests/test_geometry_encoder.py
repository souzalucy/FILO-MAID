import numpy as np
import pytest

from filomaid.geometry import (
    GeometricEncoder,
    StateRelation,
    normalize_relation,
    parse_state_relations_csv,
)


def _catalog():
    subjects = {
        1: "Skull roof, bone A",
        2: "Skull roof, bone B",
        3: "Skull roof, bone B",
        4: "Jaw, bone C",
    }
    states = {
        1: ("0", "1", "2"),
        2: ("0", "1", "2"),
        3: ("0", "1", "2"),
        4: ("0", "1"),
    }
    catalog = {}
    for h, values in states.items():
        for state in values:
            subject = subjects[h]
            predicate = f"predicate {h}-{state} distinct wording"
            catalog[(h, state)] = {
                "subject": subject,
                "predicate": predicate,
                "phrase": f"{subject} — {predicate}",
            }
    return catalog


def _relations():
    return {
        1: StateRelation(1, "exclusive", ("0", "1", "2")),
        2: StateRelation(2, "continuous", ("0", "1", "2")),
        3: StateRelation(3, "ordered", ("0", "1", "2")),
        4: StateRelation(4, "exclusive", ("0", "1")),
    }


def test_parse_relations_and_aliases():
    text = (
        "homologue,relation,states\n"
        "1,exclusive,0|1\n"
        "2,ordinal,0|1|2\n"
        "3,quantitative,2;1;0\n"
    )
    relations = parse_state_relations_csv(text)
    assert relations[1].relation == "exclusive"
    assert relations[2].relation == "ordered"
    assert relations[2].order == ("0", "1", "2")
    assert relations[3].relation == "continuous"
    assert relations[3].order == ("2", "1", "0")
    assert normalize_relation("nominal") == "exclusive"
    with pytest.raises(ValueError):
        normalize_relation("continua")


def test_encoder_exclusive_orthogonal_and_continuous_simplex():
    catalog = _catalog()
    encoder = GeometricEncoder(
        catalog,
        dim=8,
        relations=_relations(),
        norm_policy="uniform",
    ).fit()
    anchor1 = encoder.subject_anchors["Skull roof, bone A"]
    dev1 = np.vstack([
        encoder.vector(1, state) - anchor1 for state in ("0", "1", "2")
    ])
    assert np.allclose(dev1 @ dev1.T, np.eye(3), atol=1e-9)

    anchor2 = encoder.subject_anchors["Skull roof, bone B"]
    dev2 = np.vstack([
        encoder.vector(2, state) - anchor2 for state in ("0", "1", "2")
    ])
    distances = np.linalg.norm(dev2[:, None, :] - dev2[None, :, :], axis=2)
    off_diagonal = distances[~np.eye(3, dtype=bool)]
    assert np.allclose(off_diagonal, off_diagonal[0], atol=1e-9)
    assert np.allclose(off_diagonal, np.sqrt(3.0), atol=1e-9)


def test_encoder_shared_subject_and_ordered_develop():
    encoder = GeometricEncoder(
        _catalog(),
        dim=8,
        relations=_relations(),
        norm_policy="uniform",
    ).fit()
    # Homologos 2 e 3 compartilham o sujeito; o bloco/rotacao e o mesmo.
    assert encoder.subject_groups["Skull roof, bone B"] == [2, 3]
    assert encoder.group_rotations["Skull roof, bone B"].shape == (8, 8)
    assert not np.allclose(
        encoder.subject_anchors["Skull roof, bone A"],
        encoder.subject_anchors["Skull roof, bone B"],
    )
    anchor = encoder.subject_anchors["Skull roof, bone B"]
    ordered = np.vstack([
        encoder.vector(3, state) - anchor for state in ("0", "1", "2")
    ])
    # reta: estados extremos em sentidos opostos e extremos com maior norma.
    assert np.allclose(ordered[0] + ordered[2], 0.0, atol=1e-9)
    assert np.linalg.norm(ordered[0]) > np.linalg.norm(ordered[1])


def test_encoder_semantic_norms_preserve_orthogonality():
    encoder = GeometricEncoder(
        _catalog(),
        dim=8,
        relations=_relations(),
        norm_policy="semantic",
    ).fit()
    anchor = encoder.subject_anchors["Skull roof, bone A"]
    dev = np.vstack([
        encoder.vector(1, state) - anchor for state in ("0", "1", "2")
    ])
    off = dev @ dev.T - np.diag(np.diag(dev @ dev.T))
    assert np.allclose(off, 0.0, atol=1e-9)
    assert np.all(np.linalg.norm(dev, axis=1) > 0)
