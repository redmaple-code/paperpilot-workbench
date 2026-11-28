"""Project resource creation shared by manual endpoints and accepted AI proposals."""
import json
import uuid
from datetime import datetime, timezone
from paperpilot.services import corpus_lifecycle
from paperpilot.services.project_errors import ProjectServiceError


def touch(conn, project_id):
    conn.execute("UPDATE projects SET project_revision=project_revision+1,updated_at=? WHERE id=?", (datetime.now(timezone.utc).isoformat(), project_id))


def copy_published(conn, project_id, payload):
    source_id, resource_id, kind = (payload[key] for key in ("source_project_id", "resource_id", "resource_type"))
    table = {"term":"terms", "corpus":"corpus", "ref":"refs"}.get(kind)
    if not table:
        raise ProjectServiceError(400, "invalid_resource_type", "资源类型必须是 term、corpus 或 ref。")
    request_id = payload.get("request_id")
    identity = json.dumps(payload, sort_keys=True)
    if request_id:
        prior = conn.execute("SELECT input_json,result_json FROM resource_copy_requests WHERE project_id=? AND request_id=?",
                             (project_id, request_id)).fetchone()
        if prior:
            if identity != prior["input_json"]:
                raise ProjectServiceError(409, "idempotency_key_reused", "此编号已用于不同的复制请求。")
            return json.loads(prior["result_json"])
    source = conn.execute("SELECT lifecycle_state,project_revision,archived FROM projects WHERE id=?", (source_id,)).fetchone()
    if not source:
        raise ProjectServiceError(404, "resource_not_found", "源论文不存在。")
    if source["lifecycle_state"] != "published":
        raise ProjectServiceError(409, "source_not_published", "只能从已发布论文复制资源。")
    target_version = conn.execute("SELECT project_revision FROM projects WHERE id=?", (project_id,)).fetchone()[0]
    if payload.get("base_version") not in (None, target_version) or payload.get("source_project_revision") not in (None, source["project_revision"]):
        raise ProjectServiceError(409, "project_version_conflict", "来源或目标论文已变化，请刷新后重新选择。")
    row = conn.execute(f"SELECT * FROM {table} WHERE id=? AND project_id=?", (resource_id, source_id)).fetchone()
    values = dict(row) if row else {}
    if not values and kind == "ref":
        from paperpilot.services import reference_library
        linked = next((item for item in reference_library.project_references(conn, source_id) if item["id"] == resource_id), None)
        if linked:
            values = {key:linked[key] for key in ("cite_key", "title", "authors", "year", "bibtex")}
    if not values:
        raise ProjectServiceError(404, "resource_not_found", "源资源不存在。")
    if kind == "corpus":
        values.update(corpus_lifecycle.copy_source_text(conn, resource_id))
    new_id = uuid.uuid4().hex[:12]
    values.update(id=new_id, project_id=project_id, source_project_id=source_id, source_resource_id=resource_id,
                  source_project_state=source["lifecycle_state"], source_project_revision=source["project_revision"],
                  source_project_archived=source["archived"])
    conn.execute(f"INSERT INTO {table} ({','.join(values)}) VALUES ({','.join('?' for _ in values)})", tuple(values.values()))
    if kind == "corpus":
        corpus_lifecycle.ensure_source_version(conn, new_id, values["content"], values["source"], "project_copy", permission_state="unknown")
    touch(conn, project_id)
    result = {"ok":True, "id":new_id, "resource_type":kind, "source":{"project_id":source_id,
              "lifecycle_state":source["lifecycle_state"], "project_revision":source["project_revision"], "archived":bool(source["archived"])}}
    if request_id:
        conn.execute("INSERT INTO resource_copy_requests VALUES(?,?,?,?)", (project_id, request_id, identity, json.dumps(result)))
    return result


def add_term(conn, project_id, payload):
    item_id = uuid.uuid4().hex[:12]
    conn.execute("INSERT INTO terms(id,project_id,term,definition,aliases,source_project_id,source_resource_id) VALUES(?,?,?,?,?,?,?)",
                 (item_id, project_id, payload["term"], payload.get("definition", ""), payload.get("aliases", ""), "", ""))
    touch(conn, project_id)
    return {"id": item_id, **payload, "version": 1}


def add_corpus(conn, project_id, payload):
    item_id = uuid.uuid4().hex[:12]
    conn.execute("INSERT INTO corpus(id,project_id,title,content,source,source_project_id,source_resource_id) VALUES(?,?,?,?,?,?,?)",
                 (item_id, project_id, payload["title"], payload.get("content", ""), payload.get("source", ""), "", ""))
    version = corpus_lifecycle.ensure_source_version(conn, item_id, payload.get("content", ""), payload.get("source", ""), "manual")
    corpus_lifecycle.rebuild_index(conn, project_id, item_id, version["version"])
    touch(conn, project_id)
    return {"id": item_id, **payload, "source_version": version, "version": version["version"]}
