import json
from dataclasses import replace

import pytest

import app
from paperpilot.services import agent_module_context as inputs
from paperpilot.services import agent_actions, agent_task_profiles, agent_tools
from paperpilot.services.project_errors import ProjectServiceError
from tests.test_agent_conversations import payload, wait_run
from tests.test_conversation_product import workspace


def test_module_registration_composition_isolation_and_invalidation(monkeypatch):
    monkeypatch.setattr(inputs, "PROVIDERS", {})
    versions = {"alpha": 3, "beta": 8}

    def read(conn, scope):
        version = versions.get(scope.project_id)
        if version and scope.stage_id == "review":
            return inputs.ModuleInput([{"id": scope.project_id, "version": version}], "module evidence")

    provider = inputs.InputProvider("sample", 1, "review evidence", "evidence", ("paper",),
                                    ("turn", "tool:inspect"), read)
    inputs.register(provider)
    with pytest.raises(ValueError):
        inputs.register(provider)
    with pytest.raises(ValueError, match="consumer"):
        inputs.register(replace(provider, module_id="misconfigured", consumers=("draft",)))
    malformed = replace(provider, module_id="unversioned", read=lambda conn, scope: inputs.ModuleInput([{"id": "x"}], "text"))
    inputs.register(malformed)
    scope = inputs.TaskScope("alpha", "review", "writing", "paper")
    with pytest.raises(ValueError, match="versioned reference"):
        inputs.bind(None, scope)
    del inputs.PROVIDERS["unversioned"]
    snapshot, blocks, _ = inputs.bind(None, scope)
    messages = [{"role": "user", "content": [{"type": "text", "text": "inspect"}]}]
    combined = inputs.with_material(messages, inputs.material_for(snapshot, blocks, "tool:inspect"))
    assert "module evidence" in combined[0]["content"][0]["text"]
    assert len(messages[0]["content"]) == 1
    assert inputs.material_for(snapshot, blocks, "delegate:writing") == ""
    assert inputs.bind(None, replace(scope, purpose="result-library"))[0]["modules"] == {}
    assert not inputs.bind(None, replace(scope, stage_id="planning"))[1]
    inputs.PROVIDERS["sample"] = replace(provider, stages=("review",), tasks=("methods",))
    assert not inputs.bind(None, scope)[0]["modules"]
    active = replace(scope, task_modules=("methods",))
    assert inputs.bind(None, active)[1]["sample"]
    assert not inputs.bind(None, replace(active, stage_id="planning"))[0]["modules"]
    inputs.PROVIDERS["sample"] = provider
    with pytest.raises(ProjectServiceError, match="论文身份"):
        inputs.require_current(None, "beta", snapshot)
    with pytest.raises(ProjectServiceError, match="预检"):
        inputs.material_for(snapshot, {}, "turn")
    del versions["alpha"]
    with pytest.raises(ProjectServiceError, match="sample"):
        inputs.require_current(None, "alpha", snapshot)
    del inputs.PROVIDERS["sample"]
    assert not inputs.bind(None, scope)[1]
    with pytest.raises(ProjectServiceError, match="sample"):
        inputs.require_current(None, "alpha", snapshot)


def test_registered_inputs_reach_parent_delegate_and_nested_draft(client, monkeypatch):
    pid, cid = workspace(client)
    paper = f"/api/projects/{pid}"
    assert client.post(paper + "/terms", json={"term": "T-047", "definition": "sampling convention"}).is_success
    outline_version = client.get(paper + "/outline/structured").json()["version"]
    assert client.post(paper + "/outline/nodes", json={"command": "create", "base_version": outline_version,
        "request_id": "add-goal", "node": {"title": "Measurement", "purpose": "G-923"}}).is_success
    monkeypatch.setattr(inputs, "PROVIDERS", inputs.PROVIDERS.copy())
    monkeypatch.setattr(agent_task_profiles, "PROFILES", agent_task_profiles.PROFILES.copy())
    monkeypatch.setattr(agent_tools, "REGISTRY", agent_tools.REGISTRY.copy())
    tool = agent_tools.Tool("read_editorial", "Read the editorial scope", {"type": "object"}, lambda args, ctx: {"ok": True})
    agent_tools.register(tool)
    profile = agent_task_profiles.TaskProfile("editorial", 1, "POLICY-219", "读取编辑要求", (tool.name,),
        lambda scope, instruction, explicit: (tool.name,) if explicit and scope.purpose == "paper" else None)
    agent_task_profiles.register(profile)
    assert agent_tools.call_tool({}, tool.name, {})["error_code"] == "task_tool_out_of_scope"
    markers = {"editorial": "E-421", "methods": "M-716", "unused": "U-515"}
    versions = dict.fromkeys(markers, 1)
    for key, consumers in (("editorial", ("turn", "tool:write_draft")),
                           ("methods", ("delegate:writing", "tool:write_draft")), ("unused", ("tool:inspect",))):
        def read(conn, scope, key=key):
            assert scope.project_id == pid
            return inputs.ModuleInput([{"id": key, "version": versions[key]}], markers[key])
        inputs.register(inputs.InputProvider(key, 1, key, "constraint", ("paper",), consumers, read))

    received = {}

    def model(*args, **kwargs):
        messages = kwargs["messages"]
        system = messages[0]["content"]
        plain = "只输出可直接放进论文的正文" in system
        child = "「正文写作」" in system
        channel = "draft" if plain else "delegate" if child else "turn"
        assert ("POLICY-219" in system) == (channel == "turn")
        names = [schema["function"]["name"] for schema in kwargs.get("tools") or []]
        assert (tool.name in names) == (channel == "turn")
        received.setdefault(channel, []).append(json.dumps(messages, ensure_ascii=False))
        if plain or any(message["role"] == "tool" for message in messages):
            return {"ok": True, "content": "这是依据作者提供材料写成的论文正文候选。", "usage": {"total_tokens": 60}}
        name = "write_draft" if child else "delegate_agent"
        assert name in names
        arguments = {"instruction": "起草本段论文", "content": "给定段落材料"} if child else {
            "module_key": "writing", "instruction": "起草本段论文"}
        return {"ok": True, "content": "", "tool_calls": [{"id": name, "type": "function",
                "function": {"name": name, "arguments": json.dumps(arguments)}}], "usage": {"total_tokens": 60}}

    monkeypatch.setattr(app, "call_ai", model)
    base = f"/api/projects/{pid}/agent"
    assert client.post(base + "/preview", json={"conversation_id": cid, "task_modules": ["missing"]}).status_code == 422
    preflight = client.post(base + "/preview", json={"conversation_id": cid, "task_modules": ["editorial"]}).json()
    assert preflight["module_previews"]["methods"] == markers["methods"]
    assert preflight["context_manifest"]["task_profiles"]["editorial"]["tools"] == [tool.name]
    request = payload(client, pid, cid, "请委托写作助理起草一段正文", task_modules=["editorial"])
    versions["methods"] = 2
    assert client.post(base + "/runs", json=request).status_code == 409
    assert not received
    request = payload(client, pid, cid, request["instruction"], task_modules=["editorial"])
    response = client.post(base + "/runs", json=request)
    assert response.status_code == 200, response.text
    done = wait_run(client, pid, response.json()["id"])
    assert done["status"] == "succeeded", done
    assert {name for name in received} == {"turn", "delegate", "draft"}
    assert markers["editorial"] in received["turn"][0] and markers["methods"] not in received["turn"][0]
    assert markers["methods"] in received["delegate"][0] and markers["editorial"] not in received["delegate"][0]
    assert all(markers[key] in received["draft"][0] for key in ("editorial", "methods"))
    assert all(value in received["draft"][0] for value in ("T-047", "G-923"))
    assert all(markers["unused"] not in message for calls in received.values() for message in calls)
    assert done["result"]["context_manifest"]["module_context"]["modules"]["methods"]["references"][0]["version"] == 2
    card = next(card for card in done["result"]["cards"] if card["kind"] == "draft")
    decision = base + f"/conversations/{cid}/cards/{card['id']}/decision"
    versions["unused"] += 1
    assert client.post(decision, json={"action": "accepted"}).status_code == 200
    versions["editorial"] += 1
    assert client.post(decision, json={"action": "applied"}).json()["detail"]["code"] == "module_context_stale"
    assert client.post(decision, json={"action": "rejected"}).status_code == 200


def test_registered_review_operation_uses_owner_and_replays_after_uninstall(client, monkeypatch, request):
    pid, cid = workspace(client)
    name = "sample_annotation"
    original_operations = list(agent_actions.OPERATIONS)
    monkeypatch.setattr(agent_actions, "KINDS", agent_actions.KINDS.copy())
    monkeypatch.setattr(agent_actions, "TITLES", agent_actions.TITLES.copy())
    monkeypatch.setattr(agent_actions, "SOURCE_VALIDATORS", agent_actions.SOURCE_VALIDATORS.copy())

    def remove_operation():
        app._business_adapters.pop(name, None)
        agent_actions.OPERATIONS[:] = original_operations

    request.addfinalizer(remove_operation)
    with app.db() as conn:
        conn.execute("CREATE TABLE sample_annotations(project_id TEXT PRIMARY KEY, version INTEGER, text TEXT)")
        conn.execute("INSERT INTO sample_annotations VALUES(?, 1, 'before')", (pid,))

    def preview(conn, project_id, data, version, selection):
        row = conn.execute("SELECT version,text FROM sample_annotations WHERE project_id=?", (project_id,)).fetchone()
        if row["version"] != version:
            raise ProjectServiceError(409, "stale_version", "批注版本已变化。")
        return {"before": row["text"], "after": data["text"]}

    def apply(conn, project_id, data, version, selection, request_id):
        preview(conn, project_id, data, version, selection)
        conn.execute("UPDATE sample_annotations SET version=version+1, text=? WHERE project_id=?", (data["text"], project_id))
        return {"version": version + 1}

    notifications = []
    source = {"kind": "sample_method", "id": "procedure", "version": 3}
    def validate_source(conn, project_id, reference):
        if project_id != pid or reference != source:
            raise ProjectServiceError(409, "stale_version", "方法来源版本已变化。")
    agent_actions.register_source("sample_method", validate_source)
    agent_actions.register_operation(app._business_adapters, name, title="批注候选", preview=preview, apply=apply,
                                     resource_kind="annotation", after_commit=notifications.append)
    enum = agent_tools.REGISTRY["propose_business"].schema()["function"]["parameters"]["properties"]["operation"]["enum"]
    assert name in enum
    base = f"/api/projects/{pid}/agent/actions"
    body = {"operation": name, "request_id": "suggest", "conversation_id": cid, "base_version": 1,
            "payload": {"text": "after"}, "source_refs": [source.copy()]}
    assert client.post(base, json={**body, "operation": "unregistered"}).json()["detail"]["code"] == "invalid_operation"
    card = client.post(base, json=body).json()
    assert (card["kind"], card["title"]) == ("module_proposal", "批注候选")
    url = f"{base}/{card['id']}"
    snapshot = client.post(url + "/preview", json={}).json()
    assert snapshot["diff"] == {"before": "before", "after": "after"}
    approval = {"expected_version": 1, "action_fingerprint": snapshot["action_fingerprint"], "request_id": "apply"}
    assert client.post(url + "/apply", json=approval).status_code == 422
    with app.db() as conn:
        assert tuple(conn.execute("SELECT version,text FROM sample_annotations").fetchone()) == (1, "before")
    approval["accepted"] = True
    source["version"] = 4
    assert client.post(url + "/apply", json=approval).json()["detail"]["code"] == "stale_version"
    source["version"] = 3
    receipt = client.post(url + "/apply", json=approval).json()
    assert receipt["event"]["kind"] == "annotation" and notifications == [receipt]
    remove_operation()
    with app.db() as conn:
        assert tuple(conn.execute("SELECT version,text FROM sample_annotations").fetchone()) == (2, "after")
    assert client.post(url + "/apply", json=approval).json() == {**receipt, "idempotent_replay": True}
    assert len(notifications) == 1


def test_two_model_calls_in_one_registered_tool_have_separate_receipts(client, monkeypatch):
    pid, cid = workspace(client)
    monkeypatch.setattr(agent_tools, "REGISTRY", agent_tools.REGISTRY.copy())
    monkeypatch.setattr(agent_task_profiles, "PROFILES", agent_task_profiles.PROFILES.copy())
    monkeypatch.setattr(inputs, "PROVIDERS", inputs.PROVIDERS.copy())
    name = "inspect_samples"
    def inspect(args, ctx):
        responses = [ctx["call_plain"]([{"role": "user", "content": label}], 64)
                     for label in ("sample A", "sample B")]
        return {"ok": all(result["ok"] for result in responses), "answers": [result["content"] for result in responses]}
    agent_tools.register(agent_tools.Tool(name, "检查样本", {"type": "object"}, inspect))
    profile = agent_task_profiles.TaskProfile("samples", 1, "检查两个样本", "按需读取两个合成样本", (name,),
        lambda scope, instruction, explicit: (name,) if explicit and scope.purpose == "paper" else None)
    agent_task_profiles.register(profile)
    inputs.register(inputs.InputProvider("sample_method", 1, "样本约束", "constraint", ("paper",), ("tool:" + name,),
                    lambda conn, scope: inputs.ModuleInput([{"id": "method", "version": 2}], "METHOD-819"), tasks=("samples",)))
    calls = []
    def model(*args, **kwargs):
        messages = kwargs["messages"]
        if messages[0]["role"] == "user":
            assert "METHOD-819" in messages[0]["content"]
            calls.append(messages[0]["content"].splitlines()[-1])
            return {"ok": True, "content": calls[-1], "usage": {"total_tokens": 20}}
        assert "METHOD-819" not in json.dumps(messages, ensure_ascii=False)
        if any(message["role"] == "tool" for message in messages):
            return {"ok": True, "content": "已检查样本。", "usage": {"total_tokens": 20}}
        return {"ok": True, "content": "", "usage": {"total_tokens": 20},
                "tool_calls": [{"id": "inspect", "type": "function", "function": {"name": name, "arguments": "{}"}}]}
    monkeypatch.setattr(app, "call_ai", model)
    base = f"/api/projects/{pid}/agent"
    ordinary = client.post(base + "/preview", json={"conversation_id": cid, "instruction": "检查样本"}).json()
    assert "sample_method" not in ordinary["context_manifest"]["module_context"]["modules"]
    admitted = client.post(base + "/runs", json=payload(client, pid, cid, "检查样本", task_modules=["samples"])).json()
    assert wait_run(client, pid, admitted["id"])["status"] == "succeeded"
    assert calls == ["sample A", "sample B"]
    with app.db() as conn:
        assert conn.execute("SELECT COUNT(DISTINCT call_id) FROM agent_module_calls WHERE run_id=? AND consumer=?",
                            (admitted["id"], "tool:" + name)).fetchone()[0] == 2
