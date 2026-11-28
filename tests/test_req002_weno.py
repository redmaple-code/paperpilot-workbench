"""REQ-002 handoffs against the recorded WENO-AS paper using an isolated database."""
from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

import pytest

import app
from paperpilot.services import agent_module_context, manuscript_import, manuscript_plan, project_resources, term_comparison
from paperpilot.services.agent_conversations import text_hash
from paperpilot.services.agent_module_tasks import ModuleTask
from paperpilot.services.project_errors import ProjectServiceError
from tests.test_agent_conversations import conversation, wait_run
from tests.test_manuscript_import import URL, ok, upload
from tests.test_req001 import enter_revision
from tests.test_stage4_acceptance import file


@pytest.fixture(scope="module")
def weno_pdf():
    root = Path(__file__).resolve().parents[1]
    benchmark = root / ".project-to-act/docs/project-development/evidence/req025-20261119/weno-as-benchmark.json"
    manifest = json.loads(benchmark.read_text(encoding="utf-8"))
    source = root / manifest["source"]
    if not source.is_file():
        pytest.skip("The locally recorded WENO-AS paper is unavailable.")
    raw = source.read_bytes()
    assert sha256(raw).hexdigest() == manifest["sha256"]
    return raw


@pytest.fixture
def weno_paper(client, weno_pdf):
    pid = ok(client.post("/api/projects", json={"name": "WENO-AS terminology test"}))["project"]["id"]
    batch = ok(client.post(URL, json={"project_id": pid, "target_mode": "existing",
                                     "name": "WENO-AS terminology", "request_id": "weno-import"}))
    batch_path = f"{URL}/{batch['id']}"
    source = next(item for item in ok(upload(client, batch["id"], "WENO-AS.pdf", weno_pdf))["sources"]
                  if item["kind"] == "pdf")
    selection = next(line for fragment in source["fragments"] if fragment.get("page") == 1
                     for line in fragment["text"].splitlines() if "WENO-AS 在一阶临界点处" in line)
    assert "WENO-Z+" in selection
    return pid, batch_path, source, selection


@pytest.fixture
def weno_terms(client, weno_paper):
    pid, _, _, _ = weno_paper
    definitions = {
        "变分权重格式": ("融合两个后验权重的变分格式。", "WENO-AS, variational WENO"),
        "一阶临界点": ("一阶导数消失且二阶导数非零的点。", "first-order critical point"),
        "WENO-Z+": ("对 WENO-Z 权重增加降耗散修正的格式。", ""),
        "分辨率后验": ("由未解析尺度代价构造的后验权重。", "resolution posterior"),
        "WENO-Z": ("采用全局光滑度指示子的基准格式。", ""),
        "保正性": ("在适用条件下维持密度与压力为正。", "positivity preserving"),
    }
    return {name: ok(client.post(f"/api/projects/{pid}/terms", json={"term": name,
            "definition": meaning, "aliases": aliases})) for name, (meaning, aliases) in definitions.items()}


USED_TERMS = {"变分权重格式", "一阶临界点", "WENO-Z+", "分辨率后验"}


def assert_definitions_once(message, terms):
    for name, term in terms.items():
        assert message.count(term["definition"]) == int(name in USED_TERMS), name


def test_term_provider_matches_mixed_script_aliases_and_local_ids(client, monkeypatch):
    first, second = [ok(client.post("/api/projects", json={"name": title}))["project"]["id"]
                     for title in ("Selected glossary", "Another paper")]
    labels = ((first, "相位裕度", "phase margin"), (first, "Fluxmeter", "flux probe"),
              (first, "采样频率", "sample rate"), (first, "Fluxm", ""), (second, "Probe", "flux probe"))
    ids = [ok(client.post(f"/api/projects/{pid}/terms", json={"term": name, "definition": name, "aliases": aliases}))["id"]
           for pid, name, aliases in labels]
    chosen = {"terms": [ids[2], ids[0], ids[2], ids[4]]}
    selection = "先核对相位裕度（phase margin），随后用该FLUXMETER及 flux probe 读数。"
    with closing(app.db()) as conn:
        inputs = ModuleTask("follow", "跟写", "paper").inputs(conn, first, selected_ids=chosen, selection=selection)
        refs = inputs["manifest"]["modules"]["terms"]["references"]
        assert {ref["id"] for ref in refs} == set(ids[:3]) and len(refs) == 3
        assert {ref["version"] for ref in refs} == {1}
        isolated = ModuleTask("terms", "术语分类", "term-classification").inputs(conn, first, selection=selection)
        assert "terms" not in isolated["blocks"]
        scope = agent_module_context.TaskScope(first, "STAGE-02", "outline", "structure", selected_ids={"terms": ids[:1]})
        provider = agent_module_context.PROVIDERS["terms"]
        old_reader = dict(provider.legacy_readers)[2]
        with monkeypatch.context() as previous:
            previous.setitem(agent_module_context.PROVIDERS, "terms", replace(provider, revision=2, read=old_reader))
            old, _, _ = agent_module_context.bind(conn, scope, only={"terms"})
        assert agent_module_context.require_current(conn, first, old, "turn") == {"terms": [{"id": ids[0], "version": 1}]}


def test_weno_background_writing_sends_selected_terms_once(client, weno_paper, weno_terms, monkeypatch):
    pid, _, _, selection = weno_paper
    base = f"/api/projects/{pid}"
    enter_revision(client, pid)
    content = f"\\documentclass{{article}}\n\\begin{{document}}\n{selection}\n正文另有 WENO-Z 与保正性。\n\\end{{document}}\n"
    ok(client.put(base + "/files", json={"path": "main.tex", "content": content,
                                          "base_version": file(client, pid)["version"]}))
    with closing(app.db()) as conn, conn:
        for number in range(40):
            project_resources.add_term(conn, pid, {"term": f"Legacy entry {number}", "definition": "WENO legacy entry"})
    selected = [weno_terms["分辨率后验"]["id"]]
    task = {"action": "follow", "prompt": "起草该选区的衔接段", "content": content, "selection": selection}
    preview = ok(client.post(base + "/ai-context", json=task | {"target_kind": "file", "target_path": "main.tex",
                                                                 "context_source_ids": selected}))
    sent = []

    def model(action, prompt, body, excerpt, model_id, base_url, context, **kwargs):
        sent.append(context)
        return {"ok": True, "content": content + "% Terminology regression", "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    queued = ok(client.post(base + "/ai-jobs", json=task | {"request_id": "weno-follow",
        "scope": {"targets": [{"kind": "file", "path": "main.tex", "start": 0, "end": len(content)}],
                  "context_source_ids": selected}, "context_version": preview["version"],
        "base_file_versions": {"main.tex": file(client, pid)["version"]}}))
    done = ok(client.get(base + "/ai-jobs/" + queued["job"]["id"]))
    assert done["job"]["status"] == "succeeded", done["job"]
    assert len(sent) == 1
    assert_definitions_once(sent[0], weno_terms)
    assert "WENO legacy entry" not in sent[0]
    term_sources = {source["id"] for source in done["candidate"]["context_sources"] if source["kind"] == "term"}
    assert term_sources == {weno_terms[name]["id"] for name in USED_TERMS}


def test_weno_agent_selection_reaches_turn_delegate_and_draft(client, weno_paper, weno_terms, monkeypatch):
    pid, _, _, selection = weno_paper
    base = f"/api/projects/{pid}"
    cid = ok(client.post(base + "/agent/workspace", json={"request_id": "weno-conversations"}))["root"]["id"]
    current = ok(client.get(base + "/outline/structured"))
    chapter_goal = "阐明权重在临界点处的变化。"
    ok(client.post(base + "/outline/nodes", json={"command": "create", "base_version": current["version"],
        "request_id": "weno-goal", "node": {"title": "数值方法", "purpose": chapter_goal}}))
    request = {"conversation_id": cid, "instruction": "请委托写作助理起草这段正文",
               "selected_ids": {"terms": [weno_terms["分辨率后验"]["id"]]},
               "context_snapshot": {"project_id": pid, "selected_text": selection,
                                    "selection_end": len(selection), "selection_hash": text_hash(selection)}}
    calls = {}

    def model(*args, **kwargs):
        messages = kwargs["messages"]
        system = messages[0]["content"]
        draft = "只输出可直接放进论文的正文" in system
        child = "「正文写作」" in system
        channel = "draft" if draft else "delegate" if child else "turn"
        calls.setdefault(channel, []).append(json.dumps(messages, ensure_ascii=False))
        if draft or any(message["role"] == "tool" for message in messages):
            return {"ok": True, "content": "本段候选基于 WENO-AS 样稿与选定的术语定义。", "usage": {"total_tokens": 60}}
        name = "write_draft" if child else "delegate_agent"
        params = {"instruction": "起草本段", "content": selection} if child else {
            "instruction": "起草本段", "module_key": "writing"}
        return {"ok": True, "content": "", "tool_calls": [{"id": name, "type": "function",
                "function": {"name": name, "arguments": json.dumps(params)}}], "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    preview = ok(client.post(base + "/agent/preview", json=request))
    assert {term["term"] for term in preview["module_previews"]["terms"]} == USED_TERMS
    run = ok(client.post(base + "/agent/runs", json=request | {"request_id": "weno-agent",
        "preview_fingerprint": preview["preview_fingerprint"], "consent_to_send": True, "possible_cost_confirmed": True}))
    done = wait_run(client, pid, run["id"])
    assert done["status"] == "succeeded", done["error_code"]
    assert calls.keys() == {"turn", "delegate", "draft"}
    for messages in calls.values():
        for message in messages:
            assert_definitions_once(message, weno_terms)
            assert message.count(chapter_goal) == 1
    monkeypatch.delitem(agent_module_context.PROVIDERS, "terms")
    without_terms = ok(client.post(base + "/agent/preview", json=request))["module_previews"]
    assert "terms" not in without_terms and "outline" in without_terms


def test_weno_manuscript_replacement_preserves_versions_fragment_and_receipt(client, weno_paper, monkeypatch):
    pid, batch_path, source, _ = weno_paper
    base = f"/api/projects/{pid}"
    term = ok(client.post(base + "/terms", json={"term": "WENO-AS", "definition": "旧版权重说明。", "aliases": "变分权重格式"}))
    fragment = next(part for part in source["fragments"] if part.get("page") == 13 and "WENO-AS 的权重为" in part["text"])
    quote = next(line for line in fragment["text"].splitlines() if "WENO-AS 的权重为" in line)
    history_path = base + f"/terminology/comparison/{term['id']}/history"
    batch_id = batch_path.rsplit("/", 1)[1]
    evidence = [manuscript_plan.excerpt(source, fragment, quote)]
    with closing(app.db()) as conn, conn:
        conn.execute("SAVEPOINT manuscript_group")
        write = dict(expected_version=1, definition=quote, request_id="owner-failure", batch_id=batch_id, evidence=evidence)
        with pytest.raises(ProjectServiceError) as invalid:
            term_comparison.write_imported_term(conn, pid, term["id"], **(write | {
                "evidence": [evidence[0] | {"fragment_id": "missing-fragment"}]}))
        assert invalid.value.code == "term_source_unavailable"
        saved = term_comparison.write_imported_term(conn, pid, term["id"], **write)
        assert saved["version"] == 2
        assert term_comparison.write_imported_term(conn, pid, term["id"], **write) == saved
        with pytest.raises(ProjectServiceError) as reused:
            term_comparison.write_imported_term(conn, pid, term["id"], **(write | {"definition": "另一份定义"}))
        assert reused.value.code == "idempotency_key_reused"
        with pytest.raises(ProjectServiceError) as stale:
            term_comparison.write_imported_term(conn, pid, term["id"], **(write | {"request_id": "stale"}))
        assert stale.value.code == "term_version_conflict"
        conn.execute("ROLLBACK TO manuscript_group")
        assert conn.execute("SELECT 1 FROM term_comparison_receipts WHERE request_id='owner-failure'").fetchone() is None
        conn.execute("RELEASE manuscript_group")
    assert [row["version"] for row in ok(client.get(history_path))["versions"]] == [1]

    with closing(app.db()) as conn:
        materials = manuscript_import.sources(conn, batch_id)
        chunk = next(i for i, pieces in enumerate(manuscript_plan.packages(materials))
                     if any(quote in part["text"] for part in pieces))
    preview = ok(client.post(batch_path + "/model-preview", json={"chunks": [chunk]}))

    def model(action, prompt, content, *args, **kwargs):
        piece = next(part for part in json.loads(content) if quote in part["text"])
        return {"ok": True, "content": json.dumps({"items": [{"module": "terms", "label": "WENO-AS",
            "text": "稿件给出的变分权重。", "anchor": piece["id"], "quote": quote}]}), "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    ok(client.post(batch_path + "/model-runs", json={"request_id": "weno-term-excerpt", "chunks": [chunk],
        "fingerprint": preview["fingerprint"], "authorize": True}))
    review = ok(client.get(batch_path + "/preview"))
    item, = [entry for entry in review["items"] if entry["kind"] == "term" and entry["origin"] == "ai"]
    assert item["data"]["definition"] == quote and "replace" in item["choices"]
    request = {"request_id": "weno-term-replace", "fingerprint": review["fingerprint"],
               "decisions": {item["id"]: "replace"}}
    receipt = ok(client.post(batch_path + "/apply", json=request))
    group, = receipt["outcomes"]
    assert group["status"] == "applied", group
    assert group["items"][0]["result"] == {"id": term["id"], "version": 2}
    assert ok(client.post(batch_path + "/apply", json=request)) == receipt | {"idempotent_replay": True}
    changed = client.post(batch_path + "/apply", json=request | {"decisions": {item["id"]: "keep"}})
    assert changed.status_code == 409 and changed.json()["detail"]["code"] == "idempotency_key_reused"
    latest, original = ok(client.get(history_path))["versions"]
    assert original["version"] == 1 and original["snapshot"]["definition"] == term["definition"]
    assert latest["version"] == 2 and latest["snapshot"]["definition"] == quote
    assert latest["snapshot"]["aliases"] == term["aliases"]
    anchor, = latest["sources"]
    assert (anchor["source_id"], anchor["fragment_id"], anchor["page"]) == (source["id"], fragment["id"], 13)
    assert anchor["quote"] == quote


def apply_outline_suggestion(client, base, selection, term, monkeypatch):
    request = {"request_id": "weno-nodes", "instruction": f"据此增加临界点分析一节\n{selection}"}
    preview = ok(client.post(base + "/outline/suggestion-preview", json=request))

    def model(action, prompt, *args, **kwargs):
        assert prompt.count(term["definition"]) == 1
        return {"ok": True, "content": json.dumps({"operations": [{"op": "add_node",
            "node": {"id": "critical-point-analysis", "title": "临界点分析"}}]}), "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    candidate = ok(client.post(base + "/outline/suggestions", json=request | {
        "preview_fingerprint": preview["preview_fingerprint"], "consent_to_send": True}))
    ok(client.post(base + f"/outline/candidates/{candidate['id']}/decision", json={"request_id": "weno-nodes-apply",
        "decision": "accept", "base_version": candidate["base_version"]}))


def apply_traceify_outline(client, pid, base, selection, term, monkeypatch):
    work = ok(client.post(base + "/structure-workspaces", json={"entry_mode": "paper_import",
        "request_id": "weno-structure", "content": selection}))
    workspace = work["workspace"]
    wid = workspace["id"]
    path = f"{base}/structure-workspaces/{wid}"
    segment_ids = [segment["id"] for segment in workspace["source"]["segments"]]
    calls = []

    def model(*args, **kwargs):
        calls.append(kwargs["messages"])
        if len(calls) == 1:
            assert json.dumps(calls[0], ensure_ascii=False).count(term["definition"]) == 1
            name, data = "traceify_context", {"workspace_id": wid}
        elif len(calls) == 2:
            name = "traceify_record_result"
            data = {"workspace_id": wid, "batch_key": "weno", "expected_draft_revision": 0, "result": {
                "nodes": [{"id": "critical-points", "label": "临界点分析", "kind": "section", "segment_ids": segment_ids}],
                "edges": [], "groups": [], "paper_outline": [{"section_id": "critical-points", "parent_id": None,
                    "position": 0, "title": "临界点分析", "purpose": "解释权重变化", "node_ids": ["critical-points"]}],
                "covered_segment_ids": segment_ids, "complete": True}}
        else:
            return {"ok": True, "content": "WENO-AS 大纲已准备供作者审阅。", "usage": {"total_tokens": 60}}
        return {"ok": True, "content": "", "tool_calls": [{"id": name, "type": "function",
            "function": {"name": name, "arguments": json.dumps(data)}}], "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    request = {"conversation_id": conversation(client, pid), "instruction": "根据节选生成大纲",
               "context_snapshot": {"project_id": pid, "selected_text": selection,
                                    "selection_end": len(selection), "selection_hash": text_hash(selection)}}
    preview = ok(client.post(path + "/generation/preview", json=request))
    run = ok(client.post(path + "/generations", json=request | {"request_id": "weno-traceify",
        "preview_fingerprint": preview["preview_fingerprint"], "consent_to_send": True, "possible_cost_confirmed": True}))
    assert wait_run(client, pid, run["id"])["status"] == "succeeded"
    draft, = ok(client.get(path + "/generations/" + run["id"]))["drafts"]
    card = ok(client.post(path + "/outline-proposal", json={"request_id": "weno-structure-proposal", "draft_id": draft["id"]}))
    action = base + f"/agent/actions/{card['id']}"
    review = ok(client.post(action + "/preview", json={}))
    ok(client.post(action + "/apply", json={"request_id": "weno-structure-apply", "accepted": True,
        "expected_version": card["base_version"], "action_fingerprint": review["action_fingerprint"]}))


@pytest.mark.parametrize("entry", ["nodes", "traceify"])
def test_weno_formal_outline_identifies_the_changed_term(client, weno_paper, weno_terms, monkeypatch, entry):
    pid, _, _, selection = weno_paper
    base = f"/api/projects/{pid}"
    outline_path = base + "/outline/structured"
    baseline = ok(client.get(outline_path))["version"]
    original = ok(client.post(base + "/outline/nodes", json={"command": "create", "base_version": baseline,
        "request_id": "original-weno-outline", "node": {"id": "methods", "title": "数值方法"}}))
    term = weno_terms["一阶临界点"]
    if entry == "nodes":
        apply_outline_suggestion(client, base, selection, term, monkeypatch)
    else:
        apply_traceify_outline(client, pid, base, selection, term, monkeypatch)

    official = ok(client.get(outline_path))
    assert official["version"] == original["version"] + 1
    assert "临界点分析" in {node["title"] for node in official["nodes"]}
    assert not official["module_review_required"], official.get("review_reason")
    references = next(module["references"] for module in official["module_inputs"] if module["id"] == "terms")
    source = next(ref for ref in references if ref["id"] == term["id"])
    assert source["version"] == 1 and source["label"] == term["term"]
    ok(client.post(base + "/terms", json={"term": "未用的离散算子", "definition": "本轮新增材料。"}))
    assert not ok(client.get(outline_path))["module_review_required"]

    ok(client.put(base + f"/terms/{term['id']}", json={"term": term["term"], "aliases": term["aliases"],
        "definition": "在本文中 u 的一阶导数为零且二阶导数非零。", "expected_version": 1, "request_id": "update-weno-term"}))
    stale = ok(client.get(outline_path))
    assert stale["version"] == official["version"] and stale["module_review_required"]
    assert stale["review_code"] == "module_context_stale" and "一阶临界点 v1" in stale["review_reason"]
    assert [version["version"] for version in ok(client.get(source["url"]))["versions"]] == [2, 1]
