"""Explicitly run these two backend contract checks when reviewing writing-candidate adoption."""

import os

os.environ["PYTHON_DOTENV_DISABLED"] = "1"

import pytest

import app
from tests.conftest import client, isolated_host_budget
from tests.test_req001 import create_project, enter_revision


def checked(response):
    assert response.is_success, (response.status_code, response.text)
    return response.json()


@pytest.mark.parametrize("change", ["replace_used_source", "add_unrelated_source"])
def test_adoption_uses_the_evidence_version_sent_to_the_model(client, monkeypatch, change):
    pid = create_project(client)["project"]["id"]
    enter_revision(client, pid)
    base = f"/api/projects/{pid}"

    def post(path, data):
        return checked(client.post(base + path, json=data))

    def manuscript():
        project = checked(client.get(base))
        return next(file for file in project["files"] if file["path"] == "main.tex")

    source = post("/corpus", {"title": "标定记录", "content": "校正值为 12。", "source": "隔离样本"})
    original = manuscript()
    selection = "Introduction"
    start = original["content"].index(selection)
    path = original["path"]
    draft = "依据标定记录，校正值为 12。"
    received = []

    def model(action, prompt, content, selected, model, base_url=None, context="", max_tokens=None):
        received.append(context)
        return {"ok": True, "content": draft}

    monkeypatch.setattr(app, "call_ai", model)
    request = {
        "action": "follow_write", "prompt": "按选定的材料报告校正值",
        "content": original["content"], "selection": selection,
    }
    source_ids = [source["id"]]
    preview = post("/ai-context", {
        **request, "target_kind": "file", "target_path": path, "context_source_ids": source_ids,
    })
    job = post("/ai-jobs", {
        **request, "request_id": "generate-with-v1", "context_version": preview["version"],
        "base_file_versions": {path: original["version"]},
        "scope": {
            "targets": [{"kind": "file", "path": path, "start": start, "end": start + len(selection)}],
            "context_source_ids": source_ids,
        },
    })
    completed = checked(client.get(base + "/ai-jobs/" + job["job"]["id"]))
    assert completed["job"]["status"] == "succeeded"
    candidate = completed["candidate"]
    assert len(received) == 1 and "校正值为 12。" in received[0]
    assert any(ref.get("kind") == "corpus" and ref["id"] == source["id"] and ref["version"] == 1
               for ref in candidate["context_sources"])
    assert manuscript() == original

    if change == "replace_used_source":
        route = "/corpus/" + source["id"] + "/refresh"
        change_request = post(route, {
            "request_id": "correct-measurement", "base_source_version": 1, "source": "隔离样本",
            "content": "复核后校正值为 8。", "permission_state": "authorized",
        })
        changed = post(route + "/" + change_request["id"] + "/decision", {
            "request_id": "accept-correction", "decision": "accept",
        })
        assert changed["source_version"] == 2
    else:
        post("/corpus", {"title": "风浪", "content": "远海观测记录", "source": "另一项实验"})
        assert "远海观测记录" not in received[0]

    candidate_url = base + "/candidates/" + candidate["id"]
    stale = checked(client.get(candidate_url))["stale"]
    decision = client.post(candidate_url + "/decision", json={
        "decision": "accept", "request_id": "adopt", "base_file_versions": candidate["base_file_versions"],
        "allow_warnings": True,
    })
    after = manuscript()
    outdated = change == "replace_used_source"
    observed = {
        "candidate_stale": stale,
        "decision_http": decision.status_code,
        "versions_written": after["version"] - original["version"],
        "draft_in_manuscript": draft in after["content"],
    }
    assert observed == {
        "candidate_stale": outdated,
        "decision_http": 409 if outdated else 200,
        "versions_written": 0 if outdated else 1,
        "draft_in_manuscript": not outdated,
    }
