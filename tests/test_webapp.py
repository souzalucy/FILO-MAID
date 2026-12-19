from __future__ import annotations

import json
import threading
import urllib.request

import numpy as np

from filomaid.webapp import (
    annotate_tree,
    build_server,
    build_tree_payload,
    extract_state_data,
    reroot_tree,
)
from filomaid.version import RELEASE_LABEL, VERSION, VERSION_PEP440


LONG_CSV = """species,homologue,phrase
sp0,0,alpha
sp0,1,beta
sp1,0,gamma
sp1,1,beta
sp2,0,delta
sp2,1,beta
sp3,0,epsilon
sp3,1,beta
"""

MATRIX_CSV = (
    "species,1,2,3\n"
    "Alligator mississipiensis,0,0,0\n"
    "Crocodylus niloticus,1,0,0\n"
    "Tomistoma schlegelii,1,0,0\n"
)


def test_build_tree_from_long_csv():
    payload = build_tree_payload(
        LONG_CSV,
        {
            "embed_dim": 4,
            "min_shared": 2,
            "min_pair_shared": 2,
            "pair_storage": "dense",
            "backend": "numpy",
            "max_rounds": 1,
            "polymorphism": "distribution",
        },
    )
    assert payload["ok"]
    assert payload["version"] == VERSION
    assert payload["release"] == RELEASE_LABEL
    assert payload["input"]["n_species"] == 4
    assert len(payload["labels"]) == 4
    assert len(payload["result"]["history"]) == 1
    assert "score_var" in payload["result"]["history"][0]
    assert payload["tree"]["max_round"] == 1
    assert len(payload["tree"]["nodes"]) == 5
    assert len(payload["tree"]["roots"]) == 2
    assert payload["logs"]
    assert len(payload["timeline"]) == 3
    assert payload["timeline"][-1]["final"] is True


def test_build_tree_from_matrix_csv_uses_dictionary():
    payload = build_tree_payload(
        MATRIX_CSV,
        {
            "embed_dim": 4,
            "min_shared": 3,
            "min_pair_shared": 3,
            "pair_storage": "dense",
            "backend": "numpy",
            "max_rounds": 1,
        },
    )
    assert payload["ok"]
    assert payload["version"] == VERSION
    assert payload["input"]["n_species"] == 3
    assert payload["input"]["H"] == 4
    assert len(payload["result"]["history"]) == 1
    assert len(payload["tree"]["nodes"]) == 4
    assert payload["tree"]["parsimony_steps"] == 1
    assert any(
        node["branch_labels"] for node in payload["tree"]["nodes"]
    )


def test_reroot_and_fitch_annotation():
    payload = build_tree_payload(
        MATRIX_CSV,
        {
            "embed_dim": 4,
            "min_shared": 3,
            "min_pair_shared": 3,
            "pair_storage": "dense",
            "backend": "numpy",
            "max_rounds": 1,
        },
    )
    states, phrases = extract_state_data(MATRIX_CSV)
    rooted = reroot_tree(payload["tree"], 0)
    rooted = annotate_tree(rooted, states, phrases)
    assert len(rooted["roots"]) == 1
    root_node = next(
        n for n in rooted["nodes"] if n["id"] == rooted["roots"][0]
    )
    assert 0 in root_node["children"]
    assert rooted["parsimony_steps"] == payload["tree"]["parsimony_steps"]
    assert any(node["branch_labels"] for node in rooted["nodes"])


def test_likelihood_payloads_and_reroot_preserve_branch_lengths():
    relations = "homologue,relation,states\n1,ordered,0|1\n"
    payload = build_tree_payload(
        MATRIX_CSV,
        {
            "model": "ctmc",
            "embed_dim": 8,
            "search": "ml",
            "ml_restarts": 1,
            "ml_iterations": 2,
            "ml_branch_sweeps": 0,
            "seed": 1,
        },
        relations,
    )
    assert payload["ok"] is True
    assert payload["model"] == "ctmc"
    assert payload["result"]["stats"]["n_characters"] >= 1
    assert payload["tree"]["nodes"]
    assert any(
        node.get("branch_length") is not None
        for node in payload["tree"]["nodes"]
    )
    assert payload["logs"]
    assert payload["timeline"]
    assert payload["timeline"][-1]["final"] is True

    mcmc = build_tree_payload(
        MATRIX_CSV,
        {
            "model": "bm",
            "embed_dim": 8,
            "search": "mcmc",
            "mcmc_steps": 4,
            "mcmc_burnin": 1,
            "mcmc_temps": 2,
            "mcmc_sample_every": 1,
            "seed": 2,
        },
    )
    assert mcmc["ok"] is True
    assert mcmc["consensus"] is not None
    assert mcmc["result"]["stats"]["search_stats"]["n_samples"] >= 1
    assert mcmc["logs"]
    assert mcmc["timeline"]
    assert mcmc["timeline"][-1]["final"] is True

    rooted = reroot_tree(payload["tree"], 0)
    assert any(
        node.get("branch_length") is not None for node in rooted["nodes"]
    )
    before = sum(
        node.get("branch_length") or 0.0 for node in payload["tree"]["nodes"]
    )
    after = sum(
        node.get("branch_length") or 0.0 for node in rooted["nodes"]
    )
    assert np.isclose(before, after, rtol=1e-12, atol=1e-12)


def test_default_relations_are_loaded_without_upload():
    payload = build_tree_payload(
        MATRIX_CSV,
        {
            "model": "ctmc",
            "embed_dim": 8,
            "search": "ml",
            "ml_restarts": 1,
            "ml_iterations": 1,
            "ml_branch_sweeps": 0,
            "seed": 1,
        },
    )
    relations = payload["result"]["stats"]["geometry"]["relations"]
    assert relations["13"] == "ordered"
    assert relations["3"] == "continuous"

    without_defaults = build_tree_payload(
        MATRIX_CSV,
        {
            "model": "ctmc",
            "embed_dim": 8,
            "search": "ml",
            "ml_restarts": 1,
            "ml_iterations": 1,
            "ml_branch_sweeps": 0,
            "use_default_relations": False,
            "seed": 1,
        },
    )
    fallback = without_defaults["result"]["stats"]["geometry"]["relations"]
    assert set(fallback.values()) == {"exclusive"}


def test_http_server_serves_frontend_and_tree_api():
    server = build_server("127.0.0.1", 0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    base = f"http://127.0.0.1:{port}"
    try:
        with opener.open(base + "/", timeout=5) as response:
            html = response.read().decode("utf-8")
        assert "Gerar árvore" in html
        assert "FILO MAID" in html
        assert "CTMC" in html
        assert "relations-file" in html
        assert "Logs da reconstrução" in html
        assert "Time-lapse (5 s)" in html
        assert 'id="app-version"' in html
        assert "alpha 1.1" in html

        with opener.open(base + "/api/health", timeout=5) as response:
            health = json.loads(response.read())
        assert health["ok"] is True
        assert health["version"] == VERSION
        assert health["release"] == RELEASE_LABEL

        with opener.open(base + "/api/version", timeout=5) as response:
            version = json.loads(response.read())
        assert version["ok"] is True
        assert version["name"] == "FILO MAID"
        assert version["version"] == VERSION
        assert version["version_pep440"] == VERSION_PEP440
        assert version["release"] == RELEASE_LABEL

        body = json.dumps(
            {
                "csv_text": LONG_CSV,
                "options": {
                    "embed_dim": 4,
                    "min_shared": 2,
                    "min_pair_shared": 2,
                    "pair_storage": "dense",
                    "backend": "numpy",
                    "max_rounds": 1,
                },
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            base + "/api/tree",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(request, timeout=30) as response:
            payload = json.loads(response.read())
        assert payload["ok"] is True
        assert payload["tree"]["nodes"]

        reroot_body = json.dumps(
            {
                "csv_text": LONG_CSV,
                "tree": payload["tree"],
                "root_id": 0,
            }
        ).encode("utf-8")
        reroot_request = urllib.request.Request(
            base + "/api/reroot",
            data=reroot_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(reroot_request, timeout=30) as response:
            rerooted = json.loads(response.read())
        assert rerooted["ok"] is True
        assert rerooted["tree"]["roots"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
