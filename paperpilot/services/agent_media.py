"""Red Maple transport for REQ-014 image and vision bindings."""
import hashlib

from paperpilot.services import agent_module_tasks as tasks, provider_config, visual_provider, vision_capacity
from paperpilot.services.credential_vault import scoped
from paperpilot.services.project_errors import ProjectServiceError

DRAW = tasks.ModuleTask("draw", "图像生成候选", "drawing")
VISION = tasks.ModuleTask("vision", "视觉证据报告", "vision")


def _send(conn, pid, task, request_id, gate, outbound, invoke, guard, temporary_key, input_tokens, output_tokens):
    def dispatch(inputs, before_send):
        visual_provider.verify_gate(conn, pid, gate)
        credential = provider_config.resolve_credentials(conn, gate['profile_id'], gate['profile_version'],
                                                         temporary_key=temporary_key)
        before_send()
        with scoped(credential):
            return {"ok": True, **invoke(inputs)}
    result = tasks.run(conn, task, pid, request_id, gate, outbound, dispatch, scope={"attempt":request_id,
                       "mode":gate["mode"], "hard_limit":gate["hard_limit"]}, guard=guard,
                       input_tokens=input_tokens, output_tokens=output_tokens, token_limit=input_tokens+output_tokens, owner_input={})
    if not result.get("ok"):
        code = result.get("error_code", "provider_failed")
        raise ProjectServiceError(502, "provider_unknown" if code=="provider_result_unknown" else code,
                                  result.get("error") or "图像提供方调用未完成。")
    return result


def generate(conn, pid, attempt_id, gate, snapshot, reference, mask, save, guard, temporary_key):
    from paperpilot.adapters import visual_image
    outbound = {"spec":snapshot["spec"], "plan":snapshot["plan"],
                "images":[hashlib.sha256(item[1]).hexdigest() if item else None for item in (reference, mask)]}
    def invoke(inputs):
        output = visual_image.generate(gate, inputs["spec"], inputs["plan"], reference=reference, mask=mask)
        return {"candidate_id":save(output), "usage":output["usage"]}
    # Image generation is metered per image. The gate fixes the price and allows one invocation.
    return _send(conn, pid, DRAW, attempt_id, gate, outbound, invoke, guard, temporary_key, 0, 1)


def analyze(conn, pid, request_id, gate, images, checks, guard, temporary_key):
    from paperpilot.adapters import visual_vision
    capacity = vision_capacity.admit(gate, images, checks)
    if capacity != gate.get("capacity"):
        raise ProjectServiceError(409, "vision_preview_stale", "核验图像或容量已变化，请重新预览。")
    outbound = {"checks":checks, "images":capacity["images"]}
    return _send(conn, pid, VISION, request_id, gate, outbound,
                 lambda inputs: visual_vision.analyze(gate, images, inputs["checks"]), guard, temporary_key,
                 capacity["estimated_input_tokens"], capacity["reserved_output_tokens"])
