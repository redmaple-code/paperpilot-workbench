"""Module contracts on isolated papers, with the real Pi worker and local provider substitutes."""
import ast
import json
import sqlite3
from pathlib import Path

import pytest

import app
from paperpilot.services import agent_module_context, agent_module_tasks, citation_review, outline, visual_evidence
from paperpilot.services.project_errors import ProjectServiceError
from tests import test_agent_actions as actions
from tests import test_manuscript_import as imports
from tests import test_req023_jobs as drawings
from tests import test_stage3_citation as citations
from tests.test_conversation_product import workspace
from tests.test_req022_assets import png, project, upload
from tests.test_results_workspace import ok, payload


def confirm_recovery(client, pid, run_id):
    endpoint = f"/api/projects/{pid}/agent/runs/{run_id}/resume"
    preview = ok(client.post(endpoint + "/preview"))
    assert preview["recovery"] == "known_output"
    body = {"request_id": "recover-original", "preview_fingerprint": preview["preview_fingerprint"],
            "consent_to_send": True, "possible_cost_confirmed": True}
    assert client.post(endpoint, json={**body, "consent_to_send": False}).status_code == 409
    restored = ok(client.post(endpoint, json=body))
    assert restored["output_ids"] and restored["budget"]["model_calls"] == 1
    assert ok(client.post(endpoint, json=body))["output_ids"] == restored["output_ids"]
    return restored


def storage_failure(*args, **kwargs):
    raise ProjectServiceError(503, "fixture_storage_interruption", "隔离用例模拟所有者写入中断")


def test_directory_entries_have_installed_task_interfaces():
    from paperpilot.services import agent_task_profiles, workspace_catalog

    for entry in workspace_catalog.ENTRIES:
        declared = set(entry['task_modules'])
        assert declared <= agent_task_profiles.PROFILES.keys(), entry['id']
        if entry['execution'] == '模块内调用 Agent':
            assert entry['id'] in agent_module_tasks.RECOVERY_HANDLERS, entry['id']
        elif entry['execution'].startswith('Agent '):
            assert declared, entry['id']


def test_business_modules_use_host_model_transports():
    # Resolve imports as well as aliases so a feature cannot call the raw provider by renaming it.
    root = Path(app.__file__).parent
    transport_owners = {
        'paperpilot.services.provider_runtime.execute_messages': {'paperpilot/services/agent_runtime.py'},
        'paperpilot.services.provider_runtime.execute_call': {'paperpilot/services/agent_module_tasks.py'},
        'paperpilot.adapters.openai_compat.call_chat_completion': {'app.py', 'paperpilot/services/provider_runtime.py'},
        'paperpilot.adapters.visual_image.generate': {'paperpilot/services/agent_media.py', 'paperpilot/services/provider_runtime.py'},
        'paperpilot.adapters.visual_vision.analyze': {'paperpilot/services/agent_media.py', 'paperpilot/services/provider_runtime.py'},
        'app.call_ai': {'app.py'},
    }
    for path in [root / 'app.py', *(root / 'paperpilot').rglob('*.py')]:
        relative_path = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        aliases = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                aliases.update({name.asname or name.name: node.module + '.' + name.name for name in node.names})
            elif isinstance(node, ast.Import):
                aliases.update({name.asname: name.name for name in node.names if name.asname})
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute):
                expression = ast.unparse(node).split('.')
            elif isinstance(node, ast.Name):
                expression = [node.id]
            else:
                continue
            expression[0] = aliases.get(expression[0], expression[0])
            owners = transport_owners.get('.'.join(expression))
            assert owners is None or relative_path in owners, f'{relative_path}:{node.lineno} uses {".".join(expression)}'


def test_fixed_object_isolation_and_historical_version(client, monkeypatch):
    pid, cid = workspace(client)
    base = f"/api/projects/{pid}"
    root = base + "/results"
    first = ok(client.post(root, json=payload(b"sample,initial\n1,2\n", "first", title="fixed")))
    ok(client.post(root + "/" + first["dataset_id"] + "/versions",
                   json=payload(b"sample,newvalue\n2,9\n", "second")))
    other = ok(client.post(root, json=payload(b"x,y\n3,4\n", "other", title="unselected")))
    target = {"id": first["dataset_id"], "version": first["id"]}
    request = {"conversation_id": cid, "task_modules": ["results"], "module_targets": {"results": target}}
    preview = ok(client.post(base + "/agent/preview", json=request))
    view = preview["module_previews"]["results"]
    assert (view["id"], view["version"], view["version_no"]) == (first["dataset_id"], first["id"], 1)
    assert other["dataset_id"] not in json.dumps(view)
    assert len(ok(client.post(base + "/agent/preview", json={**request,"module_targets":{}}))["module_previews"]["results"]) == 2
    for changes in ({"task_modules":[]}, {"instruction":"帮我把结果库分组"},
                    {"task_modules":["terms"], "module_targets":{"terms":target}}):
        response = client.post(base + "/agent/preview", json={**request, **changes})
        assert response.status_code == 422, response.text
    foreign, foreign_cid = workspace(client)
    assert client.post(f"/api/projects/{foreign}/agent/preview", json={**request,"conversation_id":foreign_cid}).status_code == 404
    with app.db() as conn:
        manifest = preview["context_manifest"]["module_context"]
        monkeypatch.delitem(agent_module_context.TARGET_READERS, "results")
        with pytest.raises(ProjectServiceError) as failure:
            agent_module_context.require_current(conn, pid, manifest, "turn")
        assert failure.value.code == "module_context_stale"
    history = ok(client.get(base + "/versions", params={"target_kind":"file","target_path":"main.tex"}))
    pinned = ok(client.post(base + "/agent/preview", json={"conversation_id":cid, "task_modules":["versions"],
        "module_targets":{"versions":{"id":history[0]["id"], "version":str(history[0]["version"])}}}))
    assert pinned["module_previews"]["versions"]["target_path"] == "main.tex"


def test_outline_recover_after_provider_commit_and_scope_checks(client, monkeypatch):
    pid, other = project(client), project(client, "另一篇")
    root = f"/api/projects/{pid}/outline"
    body = {"request_id":"owner-interrupted","instruction":"起草大纲"}
    preview = ok(client.post(root+"/suggestion-preview",json=body))
    body.update(preview_fingerprint=preview["preview_fingerprint"],consent_to_send=True)
    sent = []
    def model(*args, **kwargs):
        sent.append(args)
        return {"ok":True,"content":json.dumps({"operations":[{"op":"add_node","node":{"id":"added","title":"验证"}}]})}
    monkeypatch.setattr(app,"call_ai",model)
    with monkeypatch.context() as patch:
        patch.setattr(outline,"create_candidate",storage_failure)
        assert client.post(root+"/suggestions",json=body).status_code == 503
    run = ok(client.get(f"/api/projects/{pid}/agent/runs"))[0]
    assert run["module"] == "outline" and run["output_ids"] == []
    other_url = f"/api/projects/{other}/agent/runs/{run['id']}/resume/preview"
    assert client.post(other_url).status_code == 404
    restored = confirm_recovery(client,pid,run["id"])
    assert len(sent) == 1 and len(restored["output_ids"]) == 1
    assert "added" not in [n["id"] for n in ok(client.get(root+"/structured"))["nodes"]]
    with app.db() as conn:
        conn.execute("UPDATE projects SET archived=1 WHERE id=?", (pid,))
    assert client.post(f"/api/projects/{pid}/agent/runs/{run['id']}/resume/preview").status_code == 403


def test_citation_known_item_recovers_without_advancing_next_claim(client, monkeypatch):
    pid, _, _, opts, task = citations.setup_review(client)
    sent = []
    def model(*args, **kwargs):
        sent.append(1)
        return citations.model_response(*args, **kwargs)
    monkeypatch.setattr(app,"call_ai",model)
    base = f"/api/projects/{pid}/citation-review/tasks/{task['id']}"
    with monkeypatch.context() as patch:
        patch.setattr(citation_review,"_complete_item",storage_failure)
        assert ok(client.post(base + "/step",json=citations.command(opts)))["coverage"]["checked"] == 0
    run = ok(client.get(f"/api/projects/{pid}/agent/runs"))[0]
    confirm_recovery(client, pid, run["id"])
    assert len(sent) == 1 and ok(client.get(base))["coverage"]["checked"] == 1


def test_drawing_bytes_stay_in_owner_and_recover_original_candidate(client, monkeypatch):
    from paperpilot.adapters import visual_image
    pid = project(client)
    drawings.bind_image_model(client,pid,{"image_generation":True,"price_per_image":0.01})
    sent = []
    def generate(*args, **kwargs):
        sent.append(1)
        return {"content":png(), "filename":"fixture.png", "usage":{"images":1}}
    monkeypatch.setattr(visual_image,"generate",generate)
    run = drawings.create(client,pid)
    chosen = ok(drawings.decision(client,pid,run,"ai_image",{"prompt":"draw fixture"}))
    with monkeypatch.context() as patch:
        patch.setattr(agent_module_tasks,"link_output",lambda *args: (_ for _ in ()).throw(OSError("fixture interruption")))
        ok(drawings.dispatch(client,pid,chosen,external_consent=True,hard_limit=1))
    record = ok(client.get(f"/api/projects/{pid}/agent/runs"))[0]
    restored = confirm_recovery(client,pid,record["id"])
    with app.db() as conn:
        receipt = json.loads(agent_module_tasks.known_call(conn, record["id"])["result_json"])
        assert set(receipt) == {"ok","candidate_id","usage"}
        assert conn.execute("SELECT content FROM drawing_candidates WHERE id=?", (restored["output_ids"][0],)).fetchone()[0] == png()
    assert len(sent) == 1 and drawings.read(client,pid,run)["status"] == "preview_ready"
    assert not ok(client.get(drawings.url(pid,"/assets")))["assets"]


def test_vision_report_recovers_with_current_asset_scope(client, monkeypatch):
    from paperpilot.adapters import visual_vision
    pid = project(client)
    drawings.bind_image_model(client,pid,{"vision_analysis":True})
    asset = ok(client.post(f"/api/projects/{pid}/agent/workspace", json={}))
    cid = asset["root"]["id"]
    uploaded = ok(upload(client,pid))
    vid = uploaded["version"]["id"]
    body = {"request_id":"vision","asset_version_id":vid,"cloud":True,"external_consent":True,"unknown_price_confirmed":True}
    sent = []
    def analyze(*args):
        sent.append(1)
        return {"findings":[],"usage":{"total_tokens":30}}
    monkeypatch.setattr(visual_vision,"analyze",analyze)
    with monkeypatch.context() as patch:
        patch.setattr(visual_evidence,"_save_report",storage_failure)
        with pytest.raises(ProjectServiceError):
            client.post(f"/api/projects/{pid}/visual-checks",json=body)
    record = ok(client.get(f"/api/projects/{pid}/agent/runs"))[0]
    confirm_recovery(client,pid,record["id"])
    material = ok(client.post(f"/api/projects/{pid}/agent/preview",json={"conversation_id":cid,"task_modules":["vision","images","paper"],
        "module_targets":{"images":{"id":uploaded["asset"]["id"],"version":vid}}}))["module_previews"]
    assert material["vision"][0]["asset_version_id"] == vid and material["images"]["version"] == vid
    assert material["paper"] and len(sent) == 1


def test_import_without_project_recovers_only_authorized_chunk(client, monkeypatch):
    bid = imports.new(client)
    ok(imports.upload(client,bid,"main.md",imports.PAPER))
    base = imports.URL + "/" + bid
    preview = ok(client.post(base + "/model-preview",json={}))
    sent = []
    def model(*args, **kwargs):
        sent.append(1)
        return {"ok":True,"content":json.dumps({"items":[]})}
    monkeypatch.setattr(app,"call_ai",model)
    with monkeypatch.context() as patch:
        patch.setattr(agent_module_tasks,"link_output",storage_failure)
        response = client.post(base+"/model-runs",json={"request_id":"analysis","chunks":preview["selected_indices"],
            "fingerprint":preview["fingerprint"],"authorize":True})
        assert response.status_code == 503
    with app.db() as conn:
        conn.execute("UPDATE manuscript_analyses SET status='interrupted' WHERE batch_id=?", (bid,))
    receipt = ok(client.get(base + "/analyses/analysis/receipts"))[0]
    approval = {"request_id":"receipt","preview_fingerprint":receipt["preview_fingerprint"],"consent_to_send":True,"possible_cost_confirmed":True}
    foreign = imports.new(client,"foreign")
    path = "/runs/" + receipt["run_id"] + "/recover"
    assert client.post(imports.URL + "/" + foreign + path,json=approval).status_code == 404
    for _ in range(2):
        analysis = ok(client.post(base + path,json=approval))["analyses"][0]
        assert analysis["status"] == "succeeded" and len(analysis["result"]["outcomes"]) == 1
    assert len(sent) == 1 and not ok(client.get("/api/projects"))


@pytest.mark.parametrize("operation", ["work_item", "domain_copy", "compile"])
def test_owner_review_is_required_before_queue_or_write(client, monkeypatch, operation):
    pid = project(client)
    base = f"/api/projects/{pid}"
    monkeypatch.setattr(app, "_wake_pending_builds", lambda: None)
    with app.db() as conn:
        if operation == "work_item":
            item = conn.execute("SELECT * FROM workflow_work_items WHERE project_id=? LIMIT 1", (pid,)).fetchone()
            data = {"item_id":item["id"],"status":"done"}
            version = conn.execute("SELECT MAX(version) FROM workflow_snapshots WHERE project_id=?", (pid,)).fetchone()[0]
            query = "SELECT count(*) FROM workflow_work_items WHERE status='done' AND project_id=?"
        elif operation == "compile":
            version = conn.execute("SELECT project_revision FROM projects WHERE id=?", (pid,)).fetchone()[0]
            data = {"purpose":"draft_preview"}
            query = "SELECT count(*) FROM build_jobs WHERE project_id=?"
        else:
            paper = ok(client.get(base))["project"]
            domain_id = paper["domain_id"]
            if not domain_id:
                domain_id = ok(client.post("/api/domains",json={"name":"fixture domain"}))["id"]
                ok(client.put(base+"/domain",json={"domain_id":domain_id,"base_project_revision":paper["project_revision"]}))
            resource = ok(client.post(f"/api/domains/{domain_id}/resources",json={"resource_type":"term","title":"M-018","content":"definition"}))
            version = ok(client.get(base))["project"]["project_revision"]
            data = {"resource_id":resource["id"],"resource_version":resource["version"]}
            query = "SELECT count(*) FROM terms WHERE term='M-018' AND project_id=?"
        before = conn.execute(query,(pid,)).fetchone()[0]
    card = ok(client.post(base+"/agent/actions",json={"request_id":"proposal","operation":operation,"base_version":version,"payload":data}))
    preview = actions.preview(client,pid,card)
    with app.db() as conn:
        assert conn.execute(query,(pid,)).fetchone()[0] == before
    assert actions.apply(client,pid,card,preview,accepted=False).status_code == 422
    ok(actions.apply(client,pid,card,preview,"apply"))
    assert ok(actions.apply(client,pid,card,preview,"apply"))["idempotent_replay"]
    with app.db() as conn:
        assert conn.execute(query,(pid,)).fetchone()[0] == before + 1


def test_background_writing_receipt_restores_only_candidate(client, monkeypatch):
    from tests.test_req001 import create_project, enter_revision, make_candidate
    pid = create_project(client)["project"]["id"]
    enter_revision(client, pid)
    before = ok(client.get(f"/api/projects/{pid}"))["files"]
    with monkeypatch.context() as patch:
        def interrupt_write(*args, **kwargs):
            raise sqlite3.OperationalError("simulated owner transaction failure")
        patch.setattr(app, "complete_job", interrupt_write)
        original, _ = make_candidate(client, monkeypatch, pid, request_id="recover-writing")
    assert original["job"]["status"] == "failed" and not original["candidate"]
    run = ok(client.get(f"/api/projects/{pid}/agent/runs"))[0]
    assert original["job"]["error_code"] == "output_store_interrupted"
    monkeypatch.setattr(app,"call_ai",lambda *args, **kwargs: pytest.fail("recovery called the provider"))
    restored = confirm_recovery(client, pid, run["id"])
    job = ok(client.get(f"/api/projects/{pid}/ai-jobs/{original['job']['id']}"))
    assert job["candidate"]["id"] in restored["output_ids"]
    assert ok(client.get(f"/api/projects/{pid}"))["files"] == before


@pytest.mark.parametrize("status,call_state,error", [
    ("cancelled","succeeded","cancelled"), ("interrupted","unknown","result_unknown"),
    ("blocked","succeeded","context_permission_stale"), ("failed","failed","fixture_failure")])
def test_module_resume_rejects_cancel_unknown_and_invalid_results(client, status, call_state, error):
    pid = project(client)
    with app.db() as conn:
        from paperpilot.services.agent_conversations import compact
        saved = compact({"module_task":{"module":"outline","request_id":"rejected","scope":{}},"_owner_input":{}})
        conn.execute("""INSERT INTO agent_runs(id,project_id,request_id,status,input_json,error_code,created_at,updated_at)
                       VALUES('test-run',?,'module-rejected',?,?,?,'now','now')""", (pid,status,saved,error))
        conn.execute("""INSERT INTO agent_call_ledger(id,run_id,call_key,kind,name,input_hash,status,started_at)
                       VALUES('call','test-run','known','model','outline','test',?,'now')""", (call_state,))
    response = client.post(f"/api/projects/{pid}/agent/runs/test-run/resume/preview")
    assert response.status_code == 409 and response.json()["detail"]["code"] == error


def test_dynamic_reads_expire_after_term_edit_or_reference_unlink(client):
    from paperpilot.services import agent_tools
    from tests.test_req013_citation_support import _linked_reference
    pid = project(client)
    ok(client.post(f"/api/projects/{pid}/terms", json={"term":"fixture-term","definition":"definition"}))
    ref_id = _linked_reference(client, pid)
    with app.db() as conn:
        for kind in ("terms","refs"):
            conn.execute("""INSERT INTO agent_runs(id,project_id,request_id,status,created_at,updated_at)
                            VALUES(?,?,?,'succeeded','now','now')""", (kind, pid, kind))
            refs = agent_tools._tool_read_knowledge({"kind":kind}, {"conn":conn,"project_id":pid})["read_refs"]
            assert refs
            agent_module_context.remember_reads(conn,kind,refs)
            agent_module_context.check_reads(conn,pid,kind)
        conn.execute("UPDATE terms SET version=version+1 WHERE project_id=?", (pid,))
        conn.execute("DELETE FROM project_reference_links WHERE project_id=? AND reference_id=?", (pid,ref_id))
        for kind in ("terms","refs"):
            with pytest.raises(ProjectServiceError, match="重新预检"):
                agent_module_context.check_reads(conn,pid,kind)


def test_candidate_review_checks_registered_task_and_policy_revisions(client, monkeypatch):
    from dataclasses import replace
    from paperpilot.services import agent_policies, agent_task_profiles

    pid = project(client)
    scope = agent_module_context.TaskScope(pid, '', 'outline', 'structure')
    policy = agent_policies.POLICIES['structure']
    profile = agent_task_profiles.PROFILES['terms']
    manifest = {'run_policies':['structure'], 'policy_revisions':{'structure':policy.revision},
                'task_profiles':agent_task_profiles.bind(scope, '', ['terms'])}
    with app.db() as conn:
        conn.execute("""INSERT INTO agent_runs(id,project_id,request_id,status,input_json,created_at,updated_at)
                        VALUES('review-run',?,'review','succeeded',?,'now','now')""",
                     (pid, json.dumps({'_context_manifest':manifest})))
        agent_module_context.require_run_current(conn, pid, 'review-run')
        for registry, key, declaration, code in [(agent_policies.POLICIES,'structure',policy,'module_policy_stale'),
                                                 (agent_task_profiles.PROFILES,'terms',profile,'task_profile_stale')]:
            with monkeypatch.context() as patch:
                patch.setitem(registry, key, replace(declaration, revision=declaration.revision + 1))
                with pytest.raises(ProjectServiceError) as error:
                    agent_module_context.require_run_current(conn, pid, 'review-run')
                assert error.value.code == code


def test_legacy_paper_can_chat_without_creating_workflow(client, monkeypatch):
    from tests.test_agent_conversations import payload as chat_request, wait_run
    pid, cid = workspace(client)
    with app.db() as conn:
        conn.execute("DELETE FROM workflow_snapshots WHERE project_id=?", (pid,))
    calls = []
    def model(*args, **kwargs):
        calls.append(kwargs["messages"])
        return {"ok":True, "content":"收到已授权材料。"}
    monkeypatch.setattr(app, "call_ai", model)
    body = chat_request(client, pid, cid, "解释当前术语", task_modules=["terms"])
    run = ok(client.post(f"/api/projects/{pid}/agent/runs",json=body))
    assert wait_run(client,pid,run["id"])["status"] == "succeeded" and len(calls) == 1
    with app.db() as conn:
        assert conn.execute("SELECT COUNT(*) FROM workflow_snapshots WHERE project_id=?", (pid,)).fetchone()[0] == 0


def test_copied_and_legacy_corpus_use_destination_permission_and_owner_versions(client):
    from paperpilot.services import agent_tools, corpus_lifecycle, corpus_migrations

    source, target = project(client), project(client)
    item = ok(client.post(f'/api/projects/{source}/corpus', json={'title':'source', 'content':'original fixture'}))
    with app.db() as conn:
        conn.execute("UPDATE projects SET lifecycle_state='published' WHERE id=?", (source,))
        conn.execute("INSERT INTO corpus(id,project_id,title,content) VALUES('legacy',?,'old record','old fixture')", (target,))
        corpus_migrations.initialize_schema(conn)
        corpus_migrations.initialize_schema(conn)
        assert conn.execute("SELECT permission_state FROM corpus_source_versions WHERE corpus_id='legacy'").fetchone()[0] == 'unknown'
    body = {'source_project_id':source, 'resource_type':'corpus', 'resource_id':item['id'], 'request_id':'copy-1'}
    api = f'/api/projects/{target}'
    copied = ok(client.post(api + '/copy-resource', json=body))
    assert ok(client.post(api + '/copy-resource', json=body)) == copied
    assert client.post(api + '/copy-resource', json={**body, 'resource_id':'different'}).status_code == 409
    url = api + '/corpus/' + copied['id']
    original = ok(client.get(url + '/lineage'))['current_source_version']
    assert original['version'] == 1 and original['permission_state'] == 'unknown'
    with app.db() as conn:
        assert not corpus_lifecycle.writing_sources(conn, target)
        assert corpus_lifecycle.writing_sources(conn, source)[0]['content'] == 'original fixture'
    candidate = ok(client.post(url + '/refresh', json={'base_source_version':1, 'content':'approved fixture',
        'source':'author', 'permission_state':'authorized', 'request_id':'new-source'}))
    ok(client.post(url + '/refresh/' + candidate['id'] + '/decision', json={'decision':'accept', 'request_id':'accept-source'}))
    with app.db() as conn:
        found = agent_tools._tool_read_knowledge({'kind':'corpus','query':'fixture'}, {'conn':conn,'project_id':target})
        assert found['read_refs'] == [{'kind':'corpus','id':copied['id'],'version':2}]
        assert corpus_lifecycle.writing_sources(conn, target)[0]['content'] == 'approved fixture'
        conn.execute("UPDATE corpus_source_versions SET permission_state='revoked' WHERE corpus_id=?", (item['id'],))
    assert client.post(api + '/copy-resource', json={**body,'request_id':'copy-revoked'}).status_code == 409


def test_chat_draft_commits_file_and_receipt_in_one_owner_transaction(client, monkeypatch):
    from paperpilot.services import agent_conversations as chat
    pid, cid = workspace(client)
    base = f'/api/projects/{pid}'
    original = 'A😀BC'
    file = ok(client.put(base + '/files', json={'path':'main.tex', 'base_version':1, 'content':original}))
    target = {'project_id':pid, 'file_path':'main.tex', 'file_hash':chat.text_hash(original),
              'selection_start':1, 'selection_end':3}
    with app.db() as conn:
        cards = [{'kind':'draft', 'id':key, 'target':target, 'text':'改'} for key in ('draft-one','draft-two')]
        chat.append_message(conn, pid, cid, 'assistant', '草稿供审阅', cards=cards)
    path = base + f'/agent/conversations/{cid}/cards/draft-one/decision'
    apply = {'request_id':'review-1', 'base_version':file['version'], 'start':1, 'end':3, 'mode':'replace'}
    body = {'action':'applied', 'file_path':'main.tex', 'target_hash':target['file_hash'], 'application':apply}
    assert client.post(path, json={**body, 'application':{**apply, 'base_version':0}}).status_code == 409
    assert client.post(path, json={**body, 'application':{**apply, 'start':2, 'relocated':True}}).status_code == 422
    with monkeypatch.context() as patch:
        patch.setattr(agent_module_context, 'record_usage', storage_failure)
        assert client.post(path, json=body).status_code == 503
    assert next(f['content'] for f in ok(client.get(base))['files'] if f['path']=='main.tex') == original
    receipt = ok(client.post(path, json=body))['receipt']
    assert receipt['version'] == file['version'] + 1 and receipt['content_hash'] == chat.text_hash('A改BC')
    assert ok(client.post(path, json=body))['receipt'] == receipt
    assert client.post(path, json={**body,'application':{**apply,'end':1,'mode':'insert'}}).status_code == 409
    second = path.replace('draft-one','draft-two')
    assert client.post(second, json=body).status_code == 409
    assert next(f['content'] for f in ok(client.get(base))['files'] if f['path']=='main.tex') == 'A改BC'


def test_grouping_scope_change_stops_before_nested_send(client, monkeypatch):
    from tests.test_agent_conversations import payload as chat_request, wait_run
    pid, cid = workspace(client)
    base = f'/api/projects/{pid}'
    ok(client.post(base + '/results', json=payload(b'x,y\n1,2\n','first')))
    goal = '请给结果库分组'
    request = chat_request(client, pid, cid, goal)
    preflight = ok(client.post(base + '/agent/preview', json={'conversation_id':cid, 'instruction':goal}))
    assert [item['id'] for item in preflight['result_group_preview']] == ['1']
    calls = []
    def model(*args, **kwargs):
        calls.append(kwargs['messages'])
        ok(client.post(base + '/results', json=payload(b'x,y\n9,8\n','changed')))
        return {'ok':True, 'tool_calls':[{'id':'organize','type':'function',
                'function':{'name':'group_result_library','arguments':'{}'}}]}
    monkeypatch.setattr(app, 'call_ai', model)
    run = ok(client.post(base + '/agent/runs', json=request))
    stopped = wait_run(client, pid, run['id'])
    assert stopped['error_code'] == 'result_layout_stale' and len(calls) == 1
    assert not ok(client.get(base + '/agent/actions'))['cards']
