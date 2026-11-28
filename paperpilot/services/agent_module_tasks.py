"""One authorized Pi turn for module-owned requests with a fixed response protocol."""
from __future__ import annotations

import json
import os
import uuid
from contextvars import ContextVar
from dataclasses import dataclass, replace

from paperpilot.services import agent_conversations as store, agent_execution, agent_module_context
from paperpilot.services import provider_runtime, redmaple_runtime
from paperpilot.services.ai_jobs import estimate_tokens
from paperpilot.services.context import redact_sensitive_text, redact_sensitive_value
from paperpilot.services.project_errors import ProjectServiceError


RECOVERY_HANDLERS = {}
SCOPE_VALIDATORS = {}
_replaying = ContextVar("paperpilot_known_module_run", default="")


def register_recovery(module, handler, *, check_scope=None):
    if module in RECOVERY_HANDLERS:
        raise ValueError("duplicate_module_recovery")
    RECOVERY_HANDLERS[module] = handler
    if check_scope is not None:
        SCOPE_VALIDATORS[module] = check_scope


def require_scope(conn, project_id, task):
    validate = SCOPE_VALIDATORS.get(task.get("module"))
    if validate:
        return validate(conn, project_id, task["scope"])
    from paperpilot.services.agent_actions import require_writable
    require_writable(conn, project_id)


def known_call(conn, run_id):
    return conn.execute("""SELECT id,status,input_hash,result_json FROM agent_call_ledger
                           WHERE run_id=? AND kind='model'""", (run_id,)).fetchone()


def recovery_receipt(conn, task, pid):
    run_id = ModuleTask(task["module"], "", "").run_id(pid, task["request_id"])
    if _replaying.get() != run_id:
        raise ProjectServiceError(409, "known_response_required", "请先确认原运行的回填范围。")
    record = known_call(conn, run_id)
    if not record or record["status"] != "succeeded":
        raise ProjectServiceError(409, "result_unknown", "没有可回填的已知响应。")
    return {**json.loads(record["result_json"]), "agent_run_id": run_id}


def recovery_preview(conn, row):
    saved = json.loads(row["input_json"])
    task = saved["module_task"]
    run_id = row["id"]
    require_scope(conn, row["project_id"], task)
    if row["cancel_requested"] or row["status"] == "cancelled":
        raise ProjectServiceError(409, "cancelled", "该运行已经取消。")
    if conn.execute("SELECT 1 FROM agent_module_candidates WHERE run_id=?", (run_id,)).fetchone():
        raise ProjectServiceError(409, "module_output_exists", "所属模块已保存结果，请打开原产物。")
    if row["status"] in ("queued", "running") and agent_execution.owner_alive(row["owner_pid"]):
        raise ProjectServiceError(409, "run_busy", "原运行正在执行。")
    call = known_call(conn, run_id)
    if call and call["status"] in ("pending", "unknown"):
        raise ProjectServiceError(409, "result_unknown", "费用或结果待核对，请在所属模块核对原请求。")
    if row["status"] in ("failed", "blocked") or (call and call["status"] == "failed"):
        response = json.loads(call["result_json"]) if call else {}
        raise ProjectServiceError(response.get("http_status", 409), row["error_code"] or response.get("error_code") or "module_result_rejected",
                                  row["blocked_reason"] or response.get("error") or "请在所属模块查看原失败记录。")
    known = bool(call and call["status"] == "succeeded" and task["module"] in RECOVERY_HANDLERS
                 and "_owner_input" in saved)
    fingerprint = store.fingerprint([run_id, row["preview_fingerprint"], call["id"] if call else "", known])
    return {"run_id": run_id, "module": task["module"], "owner_request_id": task["request_id"],
            "preview_fingerprint": fingerprint, "recovery": "known_output" if known else "module",
            "budget": json.loads(row["budget_json"]), "note": "按原回执恢复模块产物，本次外发 0 次。" if known
            else "请在所属模块核对原请求和结果，再决定是否重新预检。"}


def recover_output(conn, pid, run_id, payload):
    digest = store.fingerprint(payload)
    with conn:
        if not conn.in_transaction:
            conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM agent_runs WHERE project_id=? AND id=?", (pid, run_id)).fetchone()
        if not row:
            raise ProjectServiceError(404, "agent_run_not_found", "运行不存在。")
        saved = json.loads(row["input_json"])
        prior = conn.execute("SELECT input_hash FROM agent_resume_requests WHERE run_id=? AND request_id=?",
                             (run_id, payload["request_id"])).fetchone()
        if prior and prior["input_hash"] != digest:
            raise ProjectServiceError(409, "idempotency_key_reused", "恢复请求编号已用于不同内容。")
        if prior and conn.execute("SELECT 1 FROM agent_module_candidates WHERE run_id=?", (run_id,)).fetchone():
            return
        agent_module_context.require_run_current(conn, pid, run_id)
        info = recovery_preview(conn, row)
        if info["recovery"] != "known_output" or payload["preview_fingerprint"] != info["preview_fingerprint"]:
            raise ProjectServiceError(409, "module_recovery_changed", "原运行状态或结果已变化，请重新核对。")
        if not payload.get("consent_to_send") or not payload.get("possible_cost_confirmed"):
            raise ProjectServiceError(409, "consent_required", "请确认按原回执回填此次结果。")
        conn.execute("INSERT OR IGNORE INTO agent_resume_requests VALUES(?,?,?,?)",
                     (run_id, payload["request_id"], digest, store.stamp()))
    marker = _replaying.set(run_id)
    try:
        with conn:
            try:
                RECOVERY_HANDLERS[info["module"]](conn, pid, saved["module_task"], saved["_owner_input"])
            except (KeyError, ValueError, TypeError) as exc:
                raise ProjectServiceError(409, "module_response_invalid", "原回执不符合模块协议，请在所属模块核对。") from exc
            if not conn.execute("SELECT 1 FROM agent_module_candidates WHERE run_id=?", (run_id,)).fetchone():
                raise ProjectServiceError(409, "module_output_unavailable", "原模块未能按原版本恢复产物，请核对原请求。")
            conn.execute("""UPDATE agent_runs SET status='succeeded',error_code='',blocked_reason='',lease_token='',
                            lease_until=0,updated_at=? WHERE id=? AND status IN ('running','interrupted')""",
                         (store.stamp(), run_id))
    finally:
        _replaying.reset(marker)


@dataclass(frozen=True)
class ModuleTask:
    module: str
    title: str
    purpose: str
    stale_result_code: str = 'context_permission_stale'

    def inputs(self, conn, project_id, *, stage_id="", file_path="", selected_ids=None, instruction="", selection=""):
        scope = agent_module_context.TaskScope(project_id, stage_id, self.module, self.purpose,
                                              file_path, (self.module,), selected_ids)
        from paperpilot.services import agent_task_profiles
        selected = agent_task_profiles.bind(scope, instruction)
        scope = replace(scope, task_modules=tuple(dict.fromkeys((self.module, *selected))))
        scope = agent_module_context.select_inputs(conn, scope, instruction, selection)
        manifest, blocks, aliases = agent_module_context.bind(conn, scope)
        preview_fields = {agent_module_context.PROVIDERS[key].legacy_content_key: json.loads(block)["content"]
                          for key, block in blocks.items() if agent_module_context.PROVIDERS[key].legacy_content_key}
        return {"manifest": manifest, "blocks": blocks, "references": aliases, "preview_fields": preview_fields,
                "text": agent_module_context.material_for(manifest, blocks, "turn")}

    def run_id(self, project_id, request_id):
        return uuid.uuid5(uuid.NAMESPACE_URL, store.compact(["paperpilot-module-v1", project_id, self.module, request_id])).hex


def link_output(conn, run_id, output_id):
    """Record the owner's durable result in the same transaction as its creation."""
    if run_id and output_id:
        agent_module_context.remember_candidates(conn, run_id, [{"id":str(output_id)}])


def link_candidate(conn, pid, run_id, kind, candidate_id, version, title):
    link_output(conn, run_id, candidate_id)
    used = agent_module_context.require_run_current(conn, pid, run_id, candidate_id)
    agent_module_context.record_usage(conn, pid, used, kind, candidate_id, version, title)
    return agent_module_context.usage_aliases(used)


def valid_unbound_scope(conn, row):
    """A run without a project row needs an explicit owner to verify its scope."""
    task = json.loads(row['input_json']).get('module_task') or {}
    if task.get('module') not in SCOPE_VALIDATORS:
        return False
    try:
        require_scope(conn, row['project_id'], task)
    except ProjectServiceError:
        return False
    return True


def run(conn, task, project_id, request_id, provider, outbound, send, *, scope, guard,
        input_tokens, output_tokens, token_limit, manifest=None, owner_input=None):
    """The owner supplies its authorized inputs and transport. Pi owns dispatch and the call ledger.

    Only serializable responses or immutable asset pointers cross this boundary. A known response
    can finish owner-side processing after interruption without sending a second model request.
    """
    from paperpilot.services import agent_runtime
    run_id = task.run_id(project_id, request_id)
    limits = dict(model_calls=1, tool_calls=0, tokens=token_limit, seconds=agent_execution.DEFAULT_LIMITS['seconds'])
    identity = dict(module=task.module, request_id=request_id, scope=scope, input_hash=store.fingerprint(outbound))
    saved = {"module_task": identity, "_context_manifest": {"module_context": manifest} if manifest else {}}
    digest = store.fingerprint([saved, provider, limits, input_tokens, output_tokens])
    if owner_input is not None:
        # Owner re-entry parameters are local. Temporary credentials are never part of a checkpoint.
        saved["_owner_input"] = redact_sensitive_value({key:value for key,value in owner_input.items() if key!="temporary_key"})[0]
    state = {"runtime_engine": redmaple_runtime.VERSION, "module": task.module}

    def check(*, after_send=False):
        require_scope(conn, project_id, identity)
        if not guard():
            code = task.stale_result_code if after_send else 'context_permission_stale'
            raise ProjectServiceError(409, code, "模块输入、目标版本或发送授权已变化，请重新预览。")
        if manifest:
            agent_module_context.require_current(conn, project_id, manifest, "turn")
        return True

    def deliver(response):
        if response.get("http_status"):
            raise ProjectServiceError(response["http_status"], response["error_code"], response["error"])
        return {**response, "agent_run_id": run_id}

    check()
    if input_tokens + output_tokens > token_limit:
        raise ProjectServiceError(422, "budget_exceeded", "完整模块输入与输出预留超过已确认预算。")
    replay_error = None
    with conn:
        if not conn.in_transaction:
            conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM agent_runs WHERE id=?", (run_id,)).fetchone()
        if _replaying.get() and (_replaying.get()!=run_id or not row or not conn.execute(
                "SELECT 1 FROM agent_call_ledger WHERE run_id=? AND kind='model' AND status='succeeded'",(run_id,)).fetchone()):
            raise ProjectServiceError(409, "known_response_required", "本次恢复仅允许读取原有回执。")
        if row:
            if row["preview_fingerprint"] != digest:
                raise ProjectServiceError(409, "idempotency_key_reused", "该模块请求编号绑定了其他输入或授权。")
            if row["status"] == "cancelled" or row['cancel_requested']:
                raise ProjectServiceError(409, "cancelled", "作者已停止本次运行。")
            if row["status"] in ("queued", "running") and agent_execution.owner_alive(row["owner_pid"]):
                raise ProjectServiceError(409, "run_busy", "同一模块请求正在处理。")
            call = conn.execute("SELECT status,result_json FROM agent_call_ledger WHERE run_id=? AND kind='model'", (run_id,)).fetchone()
            if call and call["status"] in ("pending", "unknown"):
                raise ProjectServiceError(409, "provider_result_unknown", "上次调用结果或费用待核对，未重复发送。")
            if call:
                response = json.loads(call["result_json"])
                if row["status"] in ("running", "interrupted"):
                    check(after_send=True)
                    status = "succeeded" if call["status"] == "succeeded" else "failed"
                    conn.execute("""UPDATE agent_runs SET status=?,error_code=?,lease_token='',lease_until=0,
                                    result_json=?,updated_at=? WHERE id=?""",
                                 (status, response.get("error_code", ""), store.compact({"module":task.module,
                                  "request_id":request_id}), store.stamp(), run_id))
                elif row["status"] != "succeeded" and response.get("ok"):
                    raise ProjectServiceError(409, row["error_code"] or "module_result_rejected",
                                              row["blocked_reason"] or "该运行结果已经停用，请重新预检。")
                # A stored provider rejection has the same public semantics as its first delivery.
                if not response.get("http_status"):
                    return deliver(response)
                replay_error = ProjectServiceError(response["http_status"], response["error_code"], response["error"])
            else:
                if row["status"] not in ("interrupted", "running", "queued"):
                    raise ProjectServiceError(409, row["error_code"] or "module_result_rejected",
                                              row["blocked_reason"] or "请重新预检并提交模块任务。")
                conn.execute("""UPDATE agent_runs SET status='queued',lease_token='',owner_pid=?,owner_token=?,
                                resume_count=resume_count+1 WHERE id=?""", (os.getpid(), agent_execution.PROCESS_TOKEN, run_id))
        else:
            now = store.stamp()
            conn.execute("""INSERT INTO agent_runs(id,project_id,stage_id,request_id,goal,status,provider_json,
                input_json,state_json,limits_json,preview_fingerprint,max_tokens,max_supersteps,owner_pid,owner_token,
                created_at,updated_at) VALUES(?,?,?,?,?,'queued',?,?,?,?,?,?,1,?,?,?,?)""",
                (run_id, project_id, (manifest or {}).get('scope', {}).get('stage_id', ''), "module:"+run_id, task.title,
                 store.compact(provider), store.compact(saved), store.compact(state), store.compact(limits), digest,
                 token_limit, os.getpid(), agent_execution.PROCESS_TOKEN, now, now))
    if replay_error:
        raise replay_error
    token = agent_execution.claim(conn, run_id)
    if not token:
        raise ProjectServiceError(409, "run_busy", "模块运行已被接管或停止。")
    ledger = agent_execution.Ledger(conn, run_id, token)
    config = dict(model=provider['model'], system=task.title, instruction=store.compact(outbound),
                  requestId=run_id, history=[], tools=[], maxTools=1,
                  inputTokens=input_tokens, outputTokens=max(1, output_tokens), contextWindow=max(token_limit, 1), limits=dict(modelCalls=1, toolCalls=0,
                  tokens=token_limit, seconds=limits['seconds']))
    response = {}

    def handle(kind, payload):
        nonlocal response
        if kind == "model":
            message = payload['messages'][-1]
            if message['role'] != 'user' or message['content'] != config['instruction'] or payload.get('tools'):
                raise ProjectServiceError(409, "module_scope_changed", "运行尝试使用授权范围之外的材料或工具。")
            check()
            def dispatch(call_id):
                def before_send():
                    ledger.check()
                    check()
                    with conn:
                        conn.execute("INSERT INTO agent_module_calls(run_id,call_id,consumer) VALUES(?,?,'turn')", (run_id,call_id))
                    return True
                try:
                    return send(json.loads(message['content']), before_send)
                except ProjectServiceError as exc:
                    code = "provider_result_unknown" if exc.code == "provider_unknown" else exc.code
                    return {"ok": False, "error_code": code, "error": exc.message, "http_status": exc.status_code}
            response = ledger.invoke("redmaple:"+payload['key'], "model", task.module, outbound, dispatch,
                                     input_tokens=input_tokens, output_tokens=output_tokens)
            # Media and candidate bodies are recorded by their owner / call ledger. Pi only needs the receipt.
            return {"ok": response.get("ok", False), "content": "已收到模块结果", "usage": response.get("usage", {}),
                    "error_code": response.get("error_code"), "error": response.get("error")}
        if kind == "checkpoint":
            snapshot = payload["state"]["runs"].get(run_id) or {}
            agent_runtime._checkpoint(conn, run_id, {**state, "phase": snapshot.get("status", "starting")},
                                      conn.execute("SELECT COUNT(*) FROM agent_checkpoints WHERE run_id=?", (run_id,)).fetchone()[0], "module")
        elif kind == "steering":
            return {"items": []}
        elif kind != "complete":
            raise ProjectServiceError(409, "module_protocol_failed", "固定范围的模块任务收到了未授权事件。")
        return {"ok": True}

    try:
        agent_runtime._event(conn, run_id, "runtime_selected", {"engine": redmaple_runtime.VERSION, "module":task.module})
        completion = redmaple_runtime.drive(config, ledger, handle)
        if response.get("ok") and completion.get("status") != "succeeded" or not response:
            raise ProjectServiceError(409, completion.get("errorCode") or "module_run_failed", "红枫模块运行未完成。")
        check(after_send=True)
        status = "succeeded" if response.get("ok") else "failed"
        agent_runtime.settle(conn, run_id, token, status, {"module":task.module,"request_id":request_id},
                             response.get("error_code",""), response.get("error",""))
    except (ProjectServiceError, agent_execution.ExecutionStopped) as exc:
        code = "provider_result_unknown" if exc.code == "result_unknown" else exc.code
        agent_runtime.settle(conn, run_id, token, "cancelled" if code=="cancelled" else "blocked", {}, code, str(exc))
        if code == "provider_result_unknown":
            return {"ok":False, "error_code":code, "error":str(exc), "agent_run_id":run_id}
        raise ProjectServiceError(getattr(exc, "status_code", 409), code, str(exc)) from exc
    except Exception:
        agent_runtime.settle(conn, run_id, token, "interrupted", {}, "module_interrupted", "模块运行中断，已保存调用记录。")
        raise
    finally:
        ledger.persist_elapsed()
        with conn:
            conn.execute("UPDATE agent_runs SET lease_token='',lease_until=0 WHERE id=? AND lease_token=?", (run_id,token))
    return deliver(response)


def text_turn(task, conn, project_id, request_id, snapshot, action, prompt, content='', selection='', context='',
              *, max_tokens=4000, max_job_tokens=16000, temporary_key=None, call=None, scope, guard,
              manifest=None, audit_id=None, owner_input=None):
    values = [redact_sensitive_text(value)[0] for value in (prompt, content, selection, context)]
    def send(inputs, before_send):
        return provider_runtime.execute_call(conn, project_id, request_id, snapshot, action, *inputs,
                max_tokens=max_tokens, max_job_tokens=max_job_tokens, temporary_key=temporary_key, call=call,
                scope=scope, guard=before_send, audit_id=audit_id)
    return run(conn, task, project_id, request_id, snapshot, values, send, scope=scope, guard=guard,
               input_tokens=estimate_tokens(''.join(values))+256, output_tokens=max_tokens,
               token_limit=max_job_tokens, manifest=manifest, owner_input=owner_input)
