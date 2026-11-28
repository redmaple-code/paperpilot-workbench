"""Module-owned conversation scopes, prompt contributions and tool permissions."""
from dataclasses import dataclass
from collections.abc import Callable

from paperpilot.services.project_errors import ProjectServiceError


@dataclass(frozen=True)
class Policy:
    key: str
    purpose: str
    matches: Callable
    prepare: Callable
    private: tuple = ()
    allowed: Callable | None = None
    prompt: Callable | None = None
    instruction: Callable | None = None
    isolated: bool = False
    legacy: Callable | None = None
    delegate: Callable | None = None
    state_keys: tuple[str, ...] = ()
    paper_authority: Callable | None = None
    draft_fields: bool = False
    legacy_tool_intent: str = ""
    revision: int = 1
    validate: Callable | None = None


POLICIES = {}


def register(policy):
    if not policy.key or policy.revision < 1 or policy.key in POLICIES:
        raise ValueError("duplicate_agent_policy")
    POLICIES[policy.key] = policy


def select(payload):
    chosen = [p for p in POLICIES.values() if p.matches(payload)]
    isolated = [p for p in chosen if p.isolated]
    chosen = isolated or chosen
    purposes = {p.purpose for p in chosen if p.purpose != "paper"}
    if len(isolated) > 1 or len(purposes) > 1:
        raise ProjectServiceError(422,"task_scope_conflict","本轮任务要求使用不同的材料范围，请分别预览。")
    return chosen, next(iter(purposes), "paper")


def active(state):
    if "run_policies" in state:
        if any(key not in POLICIES for key in state["run_policies"]):
            raise ProjectServiceError(409, "module_policy_unavailable", "运行依赖的模块策略已变化。")
        return [POLICIES[key] for key in state["run_policies"]]
    return [p for p in POLICIES.values() if p.legacy and p.legacy(state)]


def reviewed_policies(manifest):
    policies = []
    for key in manifest.get("run_policies", ()):
        policy = POLICIES.get(key)
        if not policy or policy.revision != manifest.get("policy_revisions", {}).get(key, 1):
            raise ProjectServiceError(409, "module_policy_stale", "专项任务规则已更新，请重新预检。")
        policies.append(policy)
    return policies


def require_current(conn, pid, manifest):
    from paperpilot.services.agent_actions import sources_current
    sources_current(conn, pid, manifest.get('source_refs', ()))
    for policy in reviewed_policies(manifest):
        if policy.validate:
            policy.validate(conn, pid, manifest)


def tool_names(state, tools):
    policies = active(state)
    private = {name for policy in POLICIES.values() if policy not in policies for name in policy.private}
    limits = [set(policy.allowed(state)) for policy in policies if policy.allowed]
    if "parent_tools" in state:
        limits.append(set(state["parent_tools"]))
    return [name for name in tools if name not in private and all(name in allowed for allowed in limits)]
