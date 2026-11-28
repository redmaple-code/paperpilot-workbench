"""Project-local source selection and extractive candidate previews."""
import json
from pathlib import PurePosixPath
import re
from urllib.parse import quote

from paperpilot.services import agent_conversations, content_versions, innovation_points as points, logic_graph
from paperpilot.services import manuscript_import, manuscript_sources, outline, plan_state, results, visual_assets, workflow
from paperpilot.services.project_errors import ProjectServiceError

CLAIM = re.compile(r"创新点|主要贡献|本文提出|本研究提出|我们提出|本文的贡献|首次|新方法|\b(?:contributions?|novel|we propose|we introduce|we develop|this paper proposes)\b", re.I)
RELEVANT_HEADING = re.compile(r"摘要|引言|方法|贡献|创新|结论|讨论|abstract|introduction|method|contribut|conclusion|discussion", re.I)
SUPPORTED_FILES = {".tex", ".md", ".txt"}
AGENT_EXCERPT_LENGTH = 1800


def _latest_plan(conn, project_id):
    snapshot = workflow.conversation_snapshot(conn, project_id)
    return snapshot["version"], plan_state.plan_from_snapshot(snapshot)["stages"][0]["fields"].get("contribution", "")


def sources(conn, project_id, *, include_messages=True):
    files = [{"kind": "file", "id": row["path"], "label": row["path"], "version": row["version"]}
             for row in content_versions.file_catalog(conn, project_id)
             if PurePosixPath(row["path"]).suffix.lower() in SUPPORTED_FILES]
    imports = [{"kind": "import", "id": row["id"], "version": row["revision"], "label": "导入主稿 · " + row["name"]}
               for row in manuscript_import.adopted_manuscripts(conn, project_id)]
    version, legacy = _latest_plan(conn, project_id)
    history = [{"kind": "planning", "id": "STAGE-01", "version": version, "label": "启动规划中的创新表述"}] if legacy.strip() else []
    research = [{"kind": "message", "id": row["id"], "version": row["seq"], "label": "论文对话 · " + " ".join(row["text"].split())[:76]}
                for row in agent_conversations.source_messages(conn, project_id)] if include_messages else []
    return files + imports + history + research


def _material(conn, project_id, kind, object_id):
    if kind == "file" and PurePosixPath(object_id).suffix.lower() in SUPPORTED_FILES:
        try:
            row = content_versions.current_file(conn, project_id, object_id)
        except ProjectServiceError as exc:
            if exc.code != "content_missing":
                raise
            points.fail(404, "innovation_source_unavailable", "当前论文中找不到可用的来源。")
        suffix = PurePosixPath(object_id).suffix.lower()
        text = row["content"]
        return row["version"], points.fingerprint(text), [
            {**part, "id": str(index)} for index, part in enumerate(manuscript_sources.sections(text, suffix))
        ]
    if kind == "import" and any(row["id"] == object_id for row in manuscript_import.adopted_manuscripts(conn, project_id)):
        batch = manuscript_import.batch(conn, object_id)
        materials = manuscript_import.sources(conn, object_id)
        selected = manuscript_import.primary(batch, materials)
        source = next((row for row in materials if row["id"] == selected), None)
        if source:
            return batch["revision"], points.fingerprint([selected, source["fragments"]]), source["fragments"]
    if kind == "planning" and object_id == "STAGE-01":
        version, text = _latest_plan(conn, project_id)
        if text.strip():
            return version, points.fingerprint(text), [{"id": "contribution", "location": "研究问题与创新点", "text": text}]
    if kind == "message":
        messages = agent_conversations.source_messages(conn, project_id, message_id=object_id)
        if messages and messages[0]["text"].strip():
            row = messages[0]
            return row["seq"], points.fingerprint(row["text"]), [{"id": object_id, "location": f"对话消息 {row['seq']}",
                                                                    "text": row["text"]}]
    points.fail(404, "innovation_source_unavailable", "当前论文中找不到可用的来源。")


def source_status(conn, project_id, source):
    try:
        version, digest, _ = _material(conn, project_id, source["kind"], source["id"])
    except ProjectServiceError as error:
        if error.status_code != 404:
            raise
        return "unavailable"
    return "current" if digest == source["fingerprint"] and version == source.get("version", version) else "changed"


def agent_excerpt(kind, object_id, version, digest, fragment, offset):
    return {
        "kind": kind, "id": object_id, "version": version, "fingerprint": digest,
        "anchor": fragment["id"], "offset": offset,
        "location": " · ".join(filter(None, (object_id, fragment.get("location"), fragment.get("heading")))),
        "excerpt": fragment["text"][offset:offset + AGENT_EXCERPT_LENGTH],
    }


def agent_material(conn, project_id, kind, object_id, page, query=""):
    version, digest, fragments = _material(conn, project_id, kind, object_id)
    ref = {"kind": "innovation_material", "source_kind": kind, "id": object_id, "version": version, "fingerprint": digest}
    excerpts = []
    for fragment in fragments:
        for offset in range(0, len(fragment["text"]), AGENT_EXCERPT_LENGTH):
            excerpt = agent_excerpt(kind, object_id, version, digest, fragment, offset)
            if query and not any(query in excerpt[field].casefold() for field in ("location", "excerpt")):
                continue
            if page:
                page -= 1
                continue
            excerpts.append(excerpt)
            if len(excerpts) == 3:
                return excerpts[:2], True, ref
    return excerpts, False, ref


def validate_material_read(conn, project_id, ref):
    if (ref.get("source_kind") not in ("file", "import", "planning")
            or not isinstance(ref.get("id"), str) or not ref["id"]
            or type(ref.get("version")) is not int or ref["version"] < 0
            or not isinstance(ref.get("fingerprint"), str) or not re.fullmatch("[0-9a-f]{64}", ref["fingerprint"])):
        points.fail(422, "invalid_source", "创新点原文引用需要来源类型、对象编号、版本和内容指纹。")
    try:
        version, digest, _ = _material(conn, project_id, ref["source_kind"], ref["id"])
    except ProjectServiceError as exc:
        if exc.status_code != 404:
            raise
        points.fail(409, "innovation_source_changed", "创新点任务读取的原文已不可用，请重新预检。")
    if (version, digest) != (ref["version"], ref["fingerprint"]):
        points.fail(409, "innovation_source_changed", "创新点任务读取的原文已换版，请重新预检。")


def directory_items(conn, project_id, section):
    if section == "dependencies":
        return support_options(conn, project_id)
    return sources(conn, project_id, include_messages=False)


def directory_page(conn, project_id, section, kind, query, offset):
    matches = [item for item in directory_items(conn, project_id, section) if (not kind or item["kind"] == kind)
               and (not query or query in item["label"].casefold())]
    next_offset = offset + 16 if len(matches) > offset + 16 else None
    items = [{k: v for k, v in item.items() if k != "url"} for item in matches[offset:offset + 16]]
    keys = [[item["kind"], item["id"], item.get("version")] for item in items]
    ref = {"kind": "innovation_directory", "id": project_id, "section": section, "items": keys,
           "selection": {"kind": kind, "query": query, "offset": offset}, "next_offset": next_offset,
           "version": points.fingerprint(items)}
    return items, next_offset, ref


def validate_directory_read(conn, project_id, ref):
    keys = ref.get("items")
    if (ref.get("section") not in ("sources", "dependencies") or not isinstance(keys, list) or len(keys) > 16
            or not isinstance(ref.get("version"), str) or not re.fullmatch("[0-9a-f]{64}", ref["version"])):
        points.fail(422, "invalid_source", "创新点目录引用需要目录类型、所读条目和目录指纹。")
    for key in keys:
        if (not isinstance(key, (list, tuple)) or len(key) != 3 or not all(isinstance(part, str) and part for part in key[:2])
                or (key[2] is not None and type(key[2]) not in (int, str))):
            points.fail(422, "invalid_source", "目录条目需要来源类型、对象编号和版本。")
    if ref.get("id") != project_id:
        points.fail(409, "innovation_source_changed", "来源目录不属于当前论文或任务。")
    selection = ref.get("selection")
    if (not isinstance(selection, dict) or selection.get("kind") not in ("", "file", "import", "planning", "work", "logic", "outline", "result", "asset")
            or not isinstance(selection.get("query"), str) or len(selection["query"]) > 720
            or type(selection.get("offset")) is not int or selection["offset"] < 0):
        points.fail(422, "invalid_source", "创新点目录引用需要原查询的来源类型、筛选词和分页位置。")
    _, _, current = directory_page(conn, project_id, ref["section"], selection["kind"], selection["query"], selection["offset"])
    if current["items"] != keys or current["version"] != ref["version"] or current["next_offset"] != ref.get("next_offset"):
        points.fail(409, "innovation_source_changed", "创新点任务读取的来源或支撑对象已变化，请重新预检。")


def resolve_agent_source(conn, project_id, ref):
    kind, object_id = ref["kind"], ref["id"]
    version, digest, fragments = _material(conn, project_id, kind, object_id)
    if digest != ref["fingerprint"]:
        points.fail(409, "innovation_source_changed", "原文已变化，请重新读取对应片段。")
    fragment = next((item for item in fragments if item["id"] == ref["anchor"]), None)
    offset = ref["offset"]
    if not fragment or offset not in range(0, len(fragment["text"]), AGENT_EXCERPT_LENGTH):
        points.fail(422, "innovation_selection_invalid", "请选择读取结果中的原文片段。")
    return agent_excerpt(kind, object_id, version, digest, fragment, offset)


def _excerpt_options(parts, kind):
    matches, possible = [], []
    for fragment in parts:
        heading = fragment.get("heading", "").strip()
        paragraphs = re.split(r"\n\s*\n", fragment["text"])
        for paragraph in paragraphs:
            value = " ".join(paragraph.split()).strip()
            if len(value) < 12 or (value.startswith(("%", "\\documentclass", "\\usepackage", "\\bibliography")) and not CLAIM.search(value)):
                continue
            match = CLAIM.search(value)
            if match:
                start = max(value.rfind("。", 0, match.start()), value.rfind(". ", 0, match.start())) + 1
                value = value[start:].strip()
            target = matches if match or kind == "planning" else possible
            if target is possible and heading and not RELEVANT_HEADING.search(heading):
                continue
            if len(target) < 12:
                target.append((fragment, value[:850]))
        if len(matches) >= 12:
            break
    return matches or possible[:7]


def preview(conn, project_id, kind, object_id):
    version, digest, fragments = _material(conn, project_id, kind, object_id)
    items = []
    for fragment, excerpt in _excerpt_options(fragments, kind):
        source = {"kind": kind, "id": object_id, "version": version, "fingerprint": digest,
                  "anchor": fragment["id"], "location": fragment.get("location", object_id), "excerpt": excerpt}
        key = points.fingerprint(source)
        if not any(item["key"] == key for item in items):
            items.append({"key": key, "claim": excerpt, "difference": "", "scope": "", "support": [], "source": source})
    return {"kind": kind, "id": object_id, "version": version, "fingerprint": digest, "candidates": items}


def adopt(conn, project_id, data):
    points.require_writable(conn, project_id)
    identity = {"operation": "extract", **data}
    request_id = data["request_id"]
    if (prior := points.replay(conn, project_id, request_id, identity)) is not None:
        return prior
    current = preview(conn, project_id, data["kind"], data["id"])
    if current["fingerprint"] != data["fingerprint"]:
        points.fail(409, "innovation_source_changed", "来源已变化，请重新预览。")
    lookup = {candidate["key"]: candidate for candidate in current["candidates"]}
    selected = list(dict.fromkeys(data["keys"]))
    if not selected or any(key not in lookup for key in selected):
        points.fail(422, "innovation_selection_invalid", "请选择当前预览中的原文。")
    if data.get("point_id"):
        row = points.point_row(conn, project_id, data["point_id"])
        if len(selected) != 1 or not row["draft_json"]:
            points.fail(422, "innovation_relocation_invalid", "请选择一段原文重新定位当前草稿。")
        if row["draft_revision"] != data.get("draft_revision"):
            points.fail(409, "innovation_draft_stale", "草稿有更新，请刷新后重新定位。")
        body = json.loads(row["draft_json"])
        body["source"] = lookup[selected[0]]["source"]
        points.update_draft(conn, project_id, row, body)
        created = [row["id"]]
    else:
        existing = {}
        for row in conn.execute("""SELECT p.id,p.draft_json,v.body_json FROM innovation_points p
                                  LEFT JOIN innovation_versions v ON v.project_id=p.project_id AND v.point_id=p.id
                                  AND v.version=p.active_version WHERE p.project_id=?""", (project_id,)):
            for value in (row["draft_json"], row["body_json"]):
                source = json.loads(value).get("source") if value else None
                if source:
                    existing[points.fingerprint(source)] = row["id"]
        created = [existing.get(key) or points.new_draft(conn, project_id, {k: v for k, v in lookup[key].items() if k != "key"})
                   for key in selected]
    return points.remember(conn, project_id, request_id, identity, {"point_ids": created})


def support_options(conn, project_id):
    paper = quote(project_id, safe="")
    targets = [{"kind": "work", "id": row["id"], "version": row["updated_at"], "label": row["title"], "status": row["status"],
                "url": f"/?project={paper}#chat/planning/resources"}
               for row in sorted(workflow.list_work_items(conn, project_id), key=lambda r: (r["created_at"], r["id"]))]
    graph = logic_graph.read_graph(conn, project_id)
    gaps = {item["node_id"] for item in graph.get("gaps", [])}
    conflicts = {node_id for item in graph.get("conflicts", []) for node_id in item["node_ids"]}
    targets.extend({"kind": "logic", "id": node["id"], "version": str(graph["version"]),
                    "label": node["label"], "status": "conflict" if node["id"] in conflicts else "gap" if node["id"] in gaps else "linked",
                    "url": f"/?project={paper}#chat/knowledge/graph"}
                   for node in graph["nodes"])
    graph = outline.read_outline(conn, project_id)
    targets.extend({"kind": "outline", "id": node["id"], "version": str(graph["version"]),
                    "label": node["title"], "status": "linked", "url": f"/outline?project={paper}#outline/nodes"}
                   for node in graph["nodes"])
    targets.extend({"kind": "result", "id": row["dataset_id"], "version": row["id"],
                    "label": f"{row['title']} · v{row['version_no']}", "status": "linked",
                    "url": f"/api/projects/{paper}/results/{quote(row['dataset_id'], safe='')}/versions/{quote(row['id'], safe='')}/download"}
                   for row in results.version_catalog(conn, project_id))
    targets.extend({"kind": "asset", "id": row["asset_id"], "version": row["id"],
                    "label": f"{row['title']} · 图像 v{row['version_no']}", "status": "linked",
                    "url": f"/api/projects/{paper}/drawing/assets/{quote(row['asset_id'], safe='')}/versions/{quote(row['id'], safe='')}/preview"}
                   for row in visual_assets.version_catalog(conn, project_id))
    return targets
