import numpy as np

from filomaid.geometry import GeometricEncoder, StateRelation
from filomaid.likelihood import (
    CTMCModel,
    Character,
    ContinuousTraitModel,
    LikelihoodDataset,
    _affine_coordinates,
)
from filomaid.state_data import CharacterInput
from filomaid.tree import PhyloTree
from filomaid.tree_search import (
    consensus_tree_display,
    display_tree,
    run_mcmc,
    run_ml,
)


def _input():
    labels = ["sp0", "sp1", "sp2", "sp3"]
    catalog = {}
    subjects = {1: "Skull, bone A", 2: "Skull, bone B", 3: "Rostrum, bone C", 4: "Jaw, bone D"}
    state_sets = {1: ("0", "1"), 2: ("0", "1"), 3: ("0", "1", "2"), 4: ("0", "1")}
    for h, states in state_sets.items():
        for state in states:
            catalog[(h, state)] = {
                "subject": subjects[h],
                "predicate": f"predicate {h}-{state}",
                "phrase": f"{subjects[h]} — predicate {h}-{state}",
            }
    observations = {
        0: {1: {"0": 1.0}, 2: {"1": 1.0}, 3: {"0": 1.0}, 4: {"0": 1.0}},
        1: {1: {"1": 1.0}, 2: {"0": 1.0}, 3: {"1": 1.0}, 4: {"0": 0.5, "1": 0.5}},
        2: {1: {"0": 1.0}, 2: {"1": 1.0}, 3: {"2": 1.0}, 4: {"1": 1.0}},
        3: {1: {"1": 1.0}, 2: {"0": 1.0}, 3: {"0": 1.0}, 4: {"1": 1.0}},
    }
    relations = {
        1: StateRelation(1, "exclusive", ("0", "1")),
        2: StateRelation(2, "exclusive", ("0", "1")),
        3: StateRelation(3, "continuous", ("0", "1", "2")),
        4: StateRelation(4, "exclusive", ("0", "1")),
    }
    return CharacterInput(
        labels=labels,
        observations=observations,
        catalog=catalog,
    ), relations


def _dataset():
    data, relations = _input()
    encoder = GeometricEncoder(
        data.catalog,
        dim=6,
        relations=relations,
        norm_policy="uniform",
    ).fit()
    return LikelihoodDataset.from_input(data, encoder), data.labels, encoder


def test_dataset_and_models_finite():
    dataset, labels, _ = _dataset()
    assert dataset.n_species == 4
    assert dataset.n_characters == 4
    tree = PhyloTree.random_tree(4, rng=np.random.default_rng(2), initial_length=0.1)
    ctmc = CTMCModel(dataset, kernel="gaussian", sigma=1.0)
    bm = ContinuousTraitModel(dataset, process="bm")
    ou = ContinuousTraitModel(dataset, process="ou", ou_alpha=0.2)
    for model in (ctmc, bm, ou):
        value = model.log_likelihood(tree)
        assert np.isfinite(value)
    # A combinacao polimorfica (0|1 com pesos) deve ter sido resolvida.
    assert bm.approximated_characters == []
    assert ou.approximated_characters == []


def test_tree_moves_and_display_have_branch_lengths():
    dataset, labels, _ = _dataset()
    tree = PhyloTree.random_tree(4, rng=np.random.default_rng(3), initial_length=0.1)
    nni, info = tree.nni_proposal(np.random.default_rng(4))
    assert nni.n == 4 and info["move"] == "nni"
    spr, info = tree.spr_proposal(np.random.default_rng(5))
    assert spr.n == 4 and info["move"] == "spr"
    display = display_tree(tree, labels, support={})
    assert len(display["nodes"]) == 6
    assert any(
        node.get("branch_length") is not None for node in display["nodes"]
    )


def test_mcmc_and_ml_search_small():
    dataset, labels, _ = _dataset()
    model = CTMCModel(dataset)
    mcmc = run_mcmc(
        model,
        4,
        labels,
        n_steps=12,
        burnin=3,
        n_temps=2,
        sample_every=2,
        seed=7,
    )
    assert mcmc.tree.n == 4
    assert mcmc.stats["model_search"] == "mcmc"
    assert mcmc.stats["n_samples"] >= 1
    assert mcmc.support
    assert mcmc.consensus is not None
    assert mcmc.consensus["roots"]

    ml = run_ml(
        model,
        4,
        labels,
        restarts=1,
        iterations=4,
        branch_sweeps=0,
        seed=8,
    )
    assert ml.tree.n == 4
    assert ml.stats["model_search"] == "ml"
    assert np.isfinite(ml.log_likelihood)

    boot = run_ml(
        model,
        4,
        labels,
        restarts=1,
        iterations=2,
        branch_sweeps=0,
        bootstrap_replicates=2,
        bootstrap_restarts=1,
        bootstrap_iterations=2,
        bootstrap_branch_sweeps=0,
        seed=9,
    )
    assert boot.stats["bootstrap_replicates"] == 2
    assert boot.support
    assert boot.consensus is not None


def test_consensus_display_from_support():
    labels = ["a", "b", "c", "d"]
    support = {
        frozenset({"b", "c"}): 0.8,
        frozenset({"a", "b"}): 0.3,
    }
    # converte para ids de folhas
    ids = {"a": 0, "b": 1, "c": 2, "d": 3}
    support_ids = {
        frozenset(ids[x] for x in clade): freq
        for clade, freq in support.items()
    }
    tree = consensus_tree_display(support_ids, 4, labels, threshold=0.5)
    assert tree["roots"]
    internal = [n for n in tree["nodes"] if n["children"]]
    assert any(n["support"] == 0.8 for n in internal)


def test_bm_is_invariant_to_zero_padding_dimensions():
    labels = ["s0", "s1", "s2", "s3"]
    base = np.array([[1.0, 0.0], [-1.0, 0.0]], dtype=np.float64)
    reduced = _affine_coordinates(base)
    assert reduced.shape == (2, 1)
    tree = PhyloTree.random_tree(4, rng=np.random.default_rng(1), initial_length=0.1)
    observed = {
        0: (np.array([0]), np.array([1.0])),
        1: (np.array([1]), np.array([1.0])),
        2: (np.array([0]), np.array([1.0])),
        3: (np.array([1]), np.array([1.0])),
    }
    values = []
    for dim in (2, 12):
        vectors = np.zeros((2, dim), dtype=np.float64)
        vectors[:, :2] = base
        dataset = LikelihoodDataset(
            labels=labels,
            characters=[
                Character(
                    homologue=1,
                    states=["0", "1"],
                    state_vectors=vectors,
                    observed=dict(observed),
                    relation="exclusive",
                )
            ],
            dim=dim,
        )
        model = ContinuousTraitModel(dataset, process="bm")
        values.append(model.log_likelihood(tree))
    assert np.isfinite(values[0])
    assert np.isclose(values[0], values[1], rtol=1e-9, atol=1e-9)
