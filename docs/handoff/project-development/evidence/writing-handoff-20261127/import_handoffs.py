"""Run explicitly to compare module handoffs on an empty, isolated PaperPilot host."""

from contextlib import closing

import pytest


@pytest.fixture
def paper(tmp_path, monkeypatch):
    database = tmp_path / "audit.db"
    projects = tmp_path / "projects"
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    for key, path in (("PWA_DATA_DIR", tmp_path), ("PWA_DB_PATH", database), ("PWA_PROJECTS_DIR", projects)):
        monkeypatch.setenv(key, str(path))
    import app

    monkeypatch.setattr(app, "DATA_DIR", tmp_path)
    monkeypatch.setattr(app, "DB_PATH", database)
    monkeypatch.setattr(app, "PROJECTS_DIR", projects)
    projects.mkdir(exist_ok=True)
    app.init_db()
    pid = "dependency-audit"
    with closing(app.db()) as conn:
        with conn:
            app.seed_project_workspace(conn, pid, app.ProjectIn(name="Isolated audit"), "", app.now())
        yield conn, pid, projects


def adopt_from_manuscript(paper, text, kind, decision):
    from paperpilot.services import manuscript_apply, manuscript_import

    conn, pid, projects = paper
    with conn:
        batch = manuscript_import.create(conn, "create", "existing", "Import audit", pid)
    with conn:
        manuscript_import.upload(conn, batch["id"], "upload", "paper.md", text.encode())
    review = manuscript_apply.preview(conn, batch["id"])
    item, = [entry for entry in review["items"] if entry["kind"] == kind]
    assert decision in item["choices"]
    with conn:
        receipt = manuscript_apply.apply(conn, projects, None, batch["id"], "adopt",
                                         review["fingerprint"], {item["id"]: decision})
    outcome, = receipt["outcomes"]
    assert outcome["status"] == "applied", outcome
    return outcome["items"][0]["result"], item["evidence"]


def assert_claim_visible(conn, pid, claim_id):
    from paperpilot.services import citation_support, logic_graph, outline

    graph = logic_graph.read_graph(conn, pid)
    assert claim_id in {node["id"] for node in graph["nodes"]}
    linkable = outline.list_linkable_resources(conn, pid)
    context = citation_support.analyze(conn, pid, target_path="main.tex")["context"]
    readers = {
        "outline": claim_id in {item["resource_id"] for item in linkable if item["resource_type"] == "logic_node"},
        "citation": claim_id in {item["id"] for item in context["logic"]},
    }
    assert readers == {"outline": True, "citation": True}


def test_accepted_logic_action_reaches_both_readers(paper):
    import app
    from paperpilot.services import agent_actions

    conn, pid, _ = paper
    node = {"id": "bench-claim", "kind": "claim", "label": "The sensor was calibrated on the bench"}
    adapters = app._business_adapters
    with conn:
        proposal = agent_actions.create(conn, pid, {
            "operation": "logic", "base_version": 0, "request_id": "propose",
            "payload": {"operations": [{"op": "add_node", "node": node}]},
        }, adapters)
        preview = agent_actions.preview(conn, pid, proposal["id"], {}, adapters)
        agent_actions.apply(conn, pid, proposal["id"], {
            "request_id": "accept", "accepted": True, "expected_version": 0,
            "action_fingerprint": preview["action_fingerprint"],
        }, adapters)
    assert_claim_visible(conn, pid, node["id"])


def test_imported_logic_reaches_both_readers(paper):
    receipt, _ = adopt_from_manuscript(paper, "# Methods\nThe sensor was calibrated on the bench.\n", "logic", "add")
    conn, pid, _ = paper
    assert_claim_visible(conn, pid, receipt["id"])


def test_imported_term_replacement_preserves_versions_and_source(paper):
    from paperpilot.services import project_resources, term_comparison

    conn, pid, _ = paper
    with conn:
        term = project_resources.add_term(conn, pid, {"term": "Fluxmeter", "definition": "First definition", "aliases": ""})
    definition = "A sensor used to measure magnetic flux."
    receipt, evidence = adopt_from_manuscript(paper, f"# Glossary\nFluxmeter: {definition}\n", "term", "replace")
    history = term_comparison.history(conn, pid, term["id"])
    assert history["term"]["version"] == receipt["version"] == 2
    assert history["term"]["definition"] == definition
    versions = {row["version"]: row for row in history["versions"]}
    current_sources = versions[2]["sources"]
    assert sorted(versions) == [1, 2], {"versions": sorted(versions), "current_sources": current_sources}
    assert versions[1]["snapshot"]["definition"] == "First definition"
    expected = {(item["source_id"], item["fragment_id"]) for item in evidence}
    observed = {(item.get("source_id"), item.get("fragment_id")) for item in current_sources}
    assert expected and expected <= observed
