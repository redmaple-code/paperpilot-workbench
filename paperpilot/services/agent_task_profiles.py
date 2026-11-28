"""Optional module-owned instructions and tools for a Red Maple task."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from paperpilot.services.agent_conversations import text_hash
from paperpilot.services.agent_module_context import TaskScope
from paperpilot.services.project_errors import ProjectServiceError


@dataclass(frozen=True)
class TaskProfile:
    module_id: str
    revision: int
    prompt: str
    disclosure: str
    tools: tuple[str, ...]
    select: Callable[[TaskScope, str, bool], tuple[str, ...] | None]
    legacy_manifest_key: str = ""
    legacy_state_key: str = ""


PROFILES: dict[str, TaskProfile] = {}


def register(profile: TaskProfile):
    from paperpilot.services.agent_tools import REGISTRY
    if not profile.module_id or profile.module_id in PROFILES or profile.revision < 1 or not profile.disclosure:
        raise ValueError("invalid_or_duplicate_task_profile")
    if not set(profile.tools) <= REGISTRY.keys() or any(set(profile.tools).intersection(item.tools) for item in PROFILES.values()):
        raise ValueError("task_profile_tools_require_a_single_registered_owner")
    PROFILES[profile.module_id] = profile


def _binding(profile, tools):
    if len(set(tools)) != len(tools) or not set(tools).issubset(profile.tools):
        raise ValueError("invalid_task_tool_selection")
    return {"revision": profile.revision, "prompt_hash": text_hash(profile.prompt),
            "disclosure": profile.disclosure, "tools": list(tools)}


def bind(scope, instruction, requested=()):
    requested = set(requested)
    if requested.difference(PROFILES):
        raise ProjectServiceError(422, "unknown_task_module", "指定的任务模块尚未注册。")
    selected = {}
    for key, profile in sorted(PROFILES.items()):
        tools = profile.select(scope, instruction, key in requested)
        if tools is not None:
            selected[key] = _binding(profile, tools)
        elif key in requested:
            raise ProjectServiceError(422, "task_module_out_of_scope", "指定模块不适用于本次任务范围。")
    return selected


def for_state(state):
    bindings = state.get("task_profiles")
    if bindings is None:
        # Old checkpoints keep their explicit opt-in, including after restart.
        bindings = {}
        for key, profile in PROFILES.items():
            if profile.legacy_state_key and state.get(profile.legacy_state_key):
                scope = TaskScope("", state.get("stage_id", ""), "", "paper")
                tools = profile.select(scope, state.get("instruction", ""), True)
                if tools is not None:
                    bindings[key] = _binding(profile, tools)
    for key, record in bindings.items():
        profile = PROFILES.get(key)
        if (not profile or not set(record["tools"]).issubset(profile.tools)
                or _binding(profile, record["tools"]) != record):
            raise ProjectServiceError(409, "task_profile_stale", "任务模块或其授权范围已更新，请重新预检。")
    return bindings


def tool_allowed(bindings, name):
    return all(name not in profile.tools or name in bindings.get(key, {}).get("tools", ())
               for key, profile in PROFILES.items())
