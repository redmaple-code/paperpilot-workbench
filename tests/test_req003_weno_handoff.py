"""Isolated WENO-AS coverage of REQ-003 and its writing and import consumers."""

import hashlib
import json
from pathlib import Path

import pytest

import app
from paperpilot.services import agent_conversations, agent_module_context, outline, structure_integration
from tests.test_agent_conversations import payload as agent_request, wait_run
from tests.test_manuscript_import import URL, new, ok, upload


METHOD_TITLE = "基于智能体的权重格式研究框架"
METHOD_V1 = "按探索顺序梳理权重格式"
METHOD_V2 = "对照固定混合与 WENO-AS 自适应权重"
OTHER_GOAL = "独立列出数值实验的误差项"
LEGACY_GOAL = "早期稿件的顺序说明"
TERM = "光滑度量"
TERM_DEFINITION = "用候选模板的局部变化衡量光滑性"
ALGORITHM_DEFINITION = "本次对照采用的自适应权重格式"
SELECTION = "作者用光滑性指标比较WENO-AS权重。"


@pytest.fixture
def weno_v1(client):
    pid = ok(client.post("/api/projects", json={"name": "WENO-AS 大纲交接"}))["project"]["id"]
    root = f"/api/projects/{pid}"
    project = ok(client.get(root))
    ok(client.put(root + "/outline", json={"base_version": project["outline_version"], "content": LEGACY_GOAL}))
    file = next(item for item in project["files"] if item["path"] == "main.tex")
    ok(client.put(root + "/files", json={"path": "main.tex", "base_version": file["version"], "content": SELECTION}))
    ok(client.put(root + "/files", json={"path": "draft-method.tex", "base_version": 0, "content": SELECTION}))
    workflow = ok(client.get(root + "/workflow"))
    ok(client.post(root + "/human-revision", json={"workflow_version": workflow["version"]}))
    nodes = [
        {"id": "methods", "title": METHOD_TITLE, "purpose": METHOD_V1, "source_anchor": "main.tex"},
        {"id": "results", "title": "数值实验", "purpose": OTHER_GOAL},
    ]
    initial = ok(client.post(root + "/outline/candidates", json={
        "request_id": "weno-seed", "base_version": 0, "operations": [{"op": "add_node", "node": node} for node in nodes],
    }))
    saved = ok(client.post(root + f"/outline/candidates/{initial['id']}/decision", json={
        "request_id": "weno-seed-accept", "base_version": 0, "decision": "accept",
    }))
    assert saved["version"] == 1
    term = ok(client.post(root + "/terms", json={"term": TERM, "aliases": "光滑性指标", "definition": TERM_DEFINITION}))
    ok(client.post(root + "/terms", json={"term": "WENO-AS", "definition": ALGORITHM_DEFINITION}))
    ok(client.post(root + "/terms", json={"term": "边界闭合", "definition": "本选区不使用的边界定义"}))
    return pid, root, term["id"]


def propose_node_update(client, root, monkeypatch):
    sent = []

    def model(action, prompt, *args, **kwargs):
        sent.append(prompt)
        operations = [{"op": "update_node", "id": "methods", "changes": {"purpose": METHOD_V2}}]
        return {"ok": True, "content": json.dumps({"operations": operations})}

    monkeypatch.setattr(app, "call_ai", model)
    body = {"request_id": "weno-node-generate", "instruction": "规划 WENO-AS 方法章节的对照"}
    preview = ok(client.post(root + "/outline/suggestion-preview", json=body))
    proposed = ok(client.post(root + "/outline/suggestions", json={
        **body, "consent_to_send": True, "preview_fingerprint": preview["preview_fingerprint"],
    }))
    assert len(sent) == 1 and sent[0].count(METHOD_V1) == 1 and sent[0].count(TERM_DEFINITION) == 1
    decision = {"request_id": "weno-node-accept", "base_version": 1, "decision": "accept"}
    return proposed["agent_run_id"], root + f"/outline/candidates/{proposed['id']}/decision", decision


def propose_traceify_update(client, pid, root, monkeypatch):
    saved = ok(client.post(root + "/structure-workspaces", json={
        "request_id": "weno-trace-workspace", "entry_mode": "paper_import", "content": SELECTION,
    }))
    wid = saved["workspace"]["id"]
    base = root + f"/structure-workspaces/{wid}"
    sent = []

    def model(*args, **kwargs):
        sent.append(json.dumps(kwargs["messages"], ensure_ascii=False))
        if len(sent) > 1:
            return {"ok": True, "content": "已保存 WENO-AS 章节目标，待审阅。"}
        arguments = {
            "workspace_id": wid, "batch_key": "weno-method", "expected_draft_revision": 0,
            "result": {"outline_updates": [{"section_id": "methods", "purpose": METHOD_V2}], "complete": True},
        }
        return {"ok": True, "content": "", "tool_calls": [{
            "id": "weno-outline-update", "type": "function",
            "function": {"name": "traceify_record_result", "arguments": json.dumps(arguments, ensure_ascii=False)},
        }]}

    monkeypatch.setattr(app, "call_ai", model)
    payload = {"instruction": "调整 WENO-AS 方法章节目标", "context_snapshot": {"project_id": pid}}
    preview = ok(client.post(base + "/generation/preview", json=payload))
    run = ok(client.post(base + "/generations", json={
        **payload, "request_id": "weno-trace-generate", "preview_fingerprint": preview["preview_fingerprint"],
        "consent_to_send": True, "possible_cost_confirmed": True,
    }))
    assert wait_run(client, pid, run["id"])["status"] == "succeeded"
    assert sent and sent[0].count(TERM_DEFINITION) == 1 and METHOD_V1 in sent[0]
    generated = ok(client.get(base + "/generations/" + run["id"]))
    draft = generated["drafts"][0]
    card = ok(client.post(base + "/outline-proposal", json={"request_id": "weno-trace-proposal", "draft_id": draft["id"]}))
    action = root + f"/agent/actions/{card['id']}"
    preview = ok(client.post(action + "/preview", json={"selected_indices": [0]}))
    request = {"request_id": "weno-trace-accept", "expected_version": 1,
               "action_fingerprint": preview["action_fingerprint"], "accepted": True}
    return run["id"], action + "/apply", request, base


def propose_conversation_update(client, pid, root, monkeypatch):
    sent = []

    def model(*args, **kwargs):
        sent.append(json.dumps(kwargs["messages"], ensure_ascii=False))
        if len(sent) > 1:
            return {"ok": True, "content": "大纲修改已提议。"}
        arguments = {"operation": "outline", "base_version": 1, "payload": {
            "operations": [{"op": "update_node", "id": "methods", "changes": {"purpose": METHOD_V2}}],
        }}
        return {"ok": True, "content": "", "tool_calls": [{
            "id": "weno-outline-action", "type": "function",
            "function": {"name": "propose_business", "arguments": json.dumps(arguments, ensure_ascii=False)},
        }]}

    monkeypatch.setattr(app, "call_ai", model)
    cid = ok(client.post(root + "/agent/conversations", json={"title": "WENO-AS 章节建议"}))["id"]
    request = agent_request(client, pid, cid, "请调整方法章节的写作目标", stage_id="STAGE-02")
    started = ok(client.post(root + "/agent/runs", json=request))
    run = wait_run(client, pid, started["id"])
    assert run["status"] == "succeeded"
    assert sent[0].count(METHOD_V1) == 1 and sent[0].count(TERM_DEFINITION) == 1
    cards = [card for card in run["result"]["cards"] if card["kind"] == "outline_proposal"]
    assert cards, run["steps"]
    card = cards[0]
    action = root + f"/agent/actions/{card['id']}"
    preview = ok(client.post(action + "/preview", json={}))
    return run["id"], action + "/apply", {
        "request_id": "weno-chat-outline-accept", "expected_version": 1,
        "action_fingerprint": preview["action_fingerprint"], "accepted": True,
    }


def assert_continuation_receives_outline(client, root, monkeypatch):
    sent = []

    def model(action, prompt, content, selection, model, base_url=None, context="", **kwargs):
        sent.append((action, context))
        return {"ok": True, "content": "继续比较固定混合与自适应权重。"}

    monkeypatch.setattr(app, "call_ai", model)
    file = next(item for item in ok(client.get(root))["files"] if item["path"] == "draft-method.tex")
    prompt = "补写这段方法说明"
    preview = ok(client.post(root + "/ai-context", json={
        "action": "continue", "target_kind": "file", "target_path": file["path"], "content": file["content"],
        "selection": SELECTION, "prompt": prompt, "outline_node_ids": ["methods"],
    }))
    source = next(item for item in preview["sources"] if item["kind"] == "outline")
    assert source["version"] == 2
    batch = ok(client.post(root + "/continuations", json={
        "request_id": "weno-continue", "target_kind": "file", "target_path": file["path"],
        "base_version": file["version"], "anchor_start": 0, "anchor_end": len(SELECTION), "goal": prompt,
        "outline_node_id": "methods", "outline_version": 2, "scope_outline_context": True,
        "context_version": preview["version"],
    }))["batch"]
    saved = ok(client.get(root + f"/continuations/{batch['id']}"))
    assert saved["outline_version"] == 2 and saved["segments"][0]["candidate"]
    assert len(sent) == 1 and sent[0][0] == "continue"
    context = sent[0][1]
    assert_scoped_writing_material(context)


def assert_scoped_writing_material(context):
    assert all(context.count(value) == 1 for value in (METHOD_V2, TERM_DEFINITION, ALGORITHM_DEFINITION))
    assert all(value not in context for value in (LEGACY_GOAL, METHOD_V1, OTHER_GOAL, "本选区不使用的边界定义"))


def assert_conversation_drafts_from_outline(client, pid, root, monkeypatch):
    sent = []

    def model(*args, **kwargs):
        messages = kwargs["messages"]
        if "只输出可直接放进论文的正文" in messages[0]["content"]:
            sent.append(json.dumps(messages, ensure_ascii=False))
            return {"ok": True, "content": "固定混合可用于对照局部传感器的自适应权重。"}
        if any(message["role"] == "tool" for message in messages):
            return {"ok": True, "content": "草稿已生成，待确认。"}
        return {"ok": True, "content": "", "tool_calls": [{
            "id": "draft-weno-method", "type": "function",
            "function": {"name": "write_draft", "arguments": json.dumps({"instruction": "补写方法段"})},
        }]}

    monkeypatch.setattr(app, "call_ai", model)
    cid = ok(client.post(root + "/agent/conversations", json={"title": "WENO-AS 正文起草"}))["id"]
    digest = agent_conversations.text_hash(SELECTION)
    target = {"project_id": pid, "file_path": "main.tex", "file_hash": digest, "excerpt": SELECTION,
              "selected_text": SELECTION, "selection_hash": digest, "selection_start": 0, "selection_end": len(SELECTION)}
    request = agent_request(client, pid, cid, "请起草当前方法段", context_snapshot=target)
    started = ok(client.post(root + "/agent/runs", json=request))
    result = wait_run(client, pid, started["id"])
    assert result["status"] == "succeeded" and any(card["kind"] == "draft" for card in result["result"]["cards"])
    assert len(sent) == 1
    assert_scoped_writing_material(sent[0])


@pytest.mark.parametrize("entrance", ["node_suggestion", "traceify", "conversation_outline"])
def test_weno_outline_acceptance_keeps_original_sources_and_feeds_continuation(client, monkeypatch, weno_v1, entrance):
    pid, root, term_id = weno_v1
    if entrance == "node_suggestion":
        run_id, path, decision = propose_node_update(client, root, monkeypatch)
    elif entrance == "traceify":
        run_id, path, decision, workspace_path = propose_traceify_update(client, pid, root, monkeypatch)
    else:
        run_id, path, decision = propose_conversation_update(client, pid, root, monkeypatch)

    # The original candidate was already frozen when this later read appeared.
    with app.db() as conn:
        agent_module_context.remember_reads(conn, run_id, [{"kind": "term", "id": "late-unavailable", "version": 1}])
    if entrance == "traceify":
        def interrupt(*args, **kwargs):
            raise RuntimeError("injected workflow write failure")

        with monkeypatch.context() as patch:
            patch.setattr(structure_integration.workflow, "append_snapshot", interrupt)
            with pytest.raises(RuntimeError, match="injected workflow write failure"):
                client.post(path, json=decision)
        assert ok(client.get(root + "/outline/structured"))["version"] == 1
        assert ok(client.get(workspace_path))["version"] == 1
        with app.db() as conn:
            assert not conn.execute("SELECT 1 FROM agent_artifact_runs WHERE project_id=? AND kind='outline' AND version='2'", (pid,)).fetchone()

    accepted = ok(client.post(path, json=decision))
    version = accepted["version"] if entrance == "node_suggestion" else accepted["result"]["version"]
    assert version == 2
    replay = ok(client.post(path, json=decision))
    assert replay["idempotent_replay"]
    assert (replay["version"] if entrance == "node_suggestion" else replay["result"]["version"]) == 2
    if entrance == "node_suggestion":
        conflict = client.post(path, json={**decision, "decision": "reject"})
        assert conflict.status_code == 409 and conflict.json()["detail"]["code"] == "outline_request_id_conflict"
    with app.db() as conn:
        origin = conn.execute(
            "SELECT run_id,through_seq,through_read_seq FROM agent_artifact_runs "
            "WHERE project_id=? AND kind='outline' AND object_id='2' AND version='2'", (pid,),
        ).fetchone()
    assert origin["run_id"] == run_id and origin["through_seq"] > 0 and origin["through_read_seq"] == 0
    official = ok(client.get(root + "/outline/structured"))
    assert not official["module_review_required"]
    sources = {part["id"]: part["references"] for part in official["module_inputs"]}
    assert sources["outline"] == [{"id": pid, "version": 1, "historical_base": True}]
    assert any(ref["id"] == term_id and ref["version"] == 1 for ref in sources["terms"])
    assert all(ref["id"] != "late-unavailable" for ref in official.get("read_sources", []))
    assert ok(client.get(root + "/outline/structured?version=1"))["nodes"][0]["purpose"] == METHOD_V1
    if entrance == "traceify":
        workspace = ok(client.get(workspace_path))["workspace"]
        assert workspace["domain_versions"]["outline"] == 2
        with app.db() as conn:
            stage = structure_integration.workflow.current_snapshot(conn, pid)["stage_outputs"]["startup_plan"]["stages"][1]
        assert stage["status"] == "draft" and METHOD_V2 in stage["fields"]["objectives"]
        assert client.post(workspace_path + "/outline-proposal", json={"request_id": "weno-trace-next"}).is_success
    assert_continuation_receives_outline(client, root, monkeypatch)
    assert_conversation_drafts_from_outline(client, pid, root, monkeypatch)

    ok(client.post(root + "/terms", json={"term": "新增未用术语", "definition": "只用于后续测试"}))
    assert not ok(client.get(root + "/outline/structured"))["module_review_required"]
    ok(client.put(root + f"/terms/{term_id}", json={
        "request_id": "weno-change-term", "expected_version": 1, "term": TERM,
        "aliases": "光滑性指标", "definition": "按新版本核对模板光滑性",
    }))
    revised = ok(client.get(root + "/outline/structured"))
    assert revised["module_review_required"] and revised["review_code"] == "module_context_stale"
    assert TERM in revised["review_reason"] and "v1" in revised["review_reason"]


def test_weno_legacy_outline_remains_available_with_no_terms(client, monkeypatch):
    pid = ok(client.post("/api/projects", json={"name": "WENO-AS 旧大纲"}))["project"]["id"]
    root = f"/api/projects/{pid}"
    project = ok(client.get(root))
    text = f"1. {METHOD_TITLE}\n2. 数值实验"
    ok(client.put(root + "/outline", json={"base_version": project["outline_version"], "content": text}))
    monkeypatch.setattr(agent_module_context, "PROVIDERS", {
        key: value for key, value in agent_module_context.PROVIDERS.items() if key != "terms"
    })
    preview = ok(client.post(root + "/ai-context", json={
        "action": "follow_write", "target_kind": "file", "target_path": "main.tex", "prompt": "核对当前章节",
    }))
    assert preview["preview"].count(METHOD_TITLE) == 1
    assert next(ref for ref in preview["sources"] if ref["kind"] == "outline")["version"] == 0
    graph = ok(client.get(root + "/outline/structured"))
    assert not graph["nodes"] and graph["legacy_text"] == text


def test_weno_pdf_import_shares_outline_and_graph_resources(client):
    root = Path(__file__).resolve().parents[1]
    manifest = root / ".project-to-act/docs/project-development/evidence/req025-20261119/weno-as-benchmark.json"
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    sample = (root / spec["source"]).resolve()
    if not sample.is_file():
        pytest.skip("固定 WENO-AS 样稿仅存在于作者本机")
    manuscript = sample.read_bytes()
    assert hashlib.sha256(manuscript).hexdigest() == spec["sha256"]
    bid = new(client, "weno-pdf")
    batch = ok(upload(client, bid, sample.name, manuscript))
    pdf = next(source for source in batch["sources"] if source["kind"] == "pdf")
    assert len({fragment["page"] for fragment in pdf["fragments"] if fragment.get("page")}) == spec["expected"]["pdf_pages"]
    checked = ok(client.get(f"{URL}/{bid}/preview"))
    sections = [item for item in checked["items"] if item["kind"] == "outline"]
    assert len(sections) == spec["expected"]["outline_nodes"]
    logic = next(item for item in checked["items"] if item["kind"] == "logic" and "add" in item["choices"])
    decisions = {item["id"]: "add" for item in checked["items"] if item["kind"] in {"outline", "file"} and item["suggested"]}
    decisions[logic["id"]] = "add"
    request = {"request_id": "weno-pdf-accept", "fingerprint": checked["fingerprint"], "decisions": decisions}
    imported = ok(client.post(f"{URL}/{bid}/apply", json=request))
    assert all(item["status"] == "applied" for item in imported["outcomes"])
    assert ok(client.post(f"{URL}/{bid}/apply", json=request))["idempotent_replay"]
    pid = imported["project_id"]
    project = f"/api/projects/{pid}"
    graph = ok(client.get(project + "/outline/structured"))
    assert len(graph["nodes"]) == len(sections)
    assert graph["version"] == len(sections)
    method = next(node for node in graph["nodes"] if METHOD_TITLE in node["title"])
    assert method["source_version"] > 0 and any(node["parent_id"] == method["id"] for node in graph["nodes"])
    assert method["title"] in ok(client.get(project))["outline"]

    workspace = ok(client.post(project + f"/structure-workspaces/from-manuscript/{bid}"))
    assert workspace["host"]["context_manifest"]["manuscript_import"]["source_id"] == pdf["id"]
    assert any(section["section_id"] == method["id"] for section in workspace["workspace"]["paper_outline"])
    with app.db() as conn:
        assert [node["id"] for node in outline.writing_view(conn, pid, file_path=method["source_anchor"])["nodes"]] == [method["id"]]

    arguments = ok(client.get(project + "/logic/graph"))
    argument = next(node for node in arguments["nodes"] if node["label"] == logic["title"])
    resource = next(item for item in ok(client.get(project + "/outline/resources")) if item["resource_id"] == argument["id"])
    assert (resource["label"], resource["details"], resource["version"]) == (argument["label"], argument["details"], arguments["version"])
    linked = ok(client.post(project + "/outline/nodes", json={
        "command": "link", "request_id": "weno-link", "base_version": graph["version"], "node_id": method["id"],
        "link": {"resource_type": "logic_node", "resource_id": argument["id"], "source_version": arguments["version"]},
    }))
    assert linked["version"] == graph["version"] + 1
    assert ok(client.get(project + "/outline/structured"))["links"][0]["status"] == "active"
    argument["label"] = "WENO-AS 论证节点修订"
    arguments = ok(client.put(project + "/logic/graph", json={
        "request_id": "weno-rename-logic", "base_version": arguments["version"],
        "nodes": arguments["nodes"], "edges": arguments["edges"],
    }))
    link = ok(client.get(project + "/outline/structured"))["links"][0]
    assert (link["label"], link["current_version"], link["status"]) == (argument["label"], arguments["version"], "stale")
    ok(client.put(project + "/logic/graph", json={
        "request_id": "weno-delete-logic", "base_version": arguments["version"], "nodes": [], "edges": [],
    }))
    link = ok(client.get(project + "/outline/structured"))["links"][0]
    assert link["status"] == "missing"
