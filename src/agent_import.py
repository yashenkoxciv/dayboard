"""Versioned, create-only agent protocol. This module never writes to disk."""
import hashlib
import json
import re
from agent_models import AgentBundle, AgentGoal, AgentTask

MAX_BYTES = 1_048_576
MAX_RECORDS = 200
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}\Z")


class InvalidAgentBundle(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidAgentBundle(message)


def object_fields(value, allowed, path):
    require(isinstance(value, dict), f"{path}: expected an object.")
    require(not (set(value) - set(allowed)), f"{path}: unsupported field(s).")


def text(value, path, maximum=20_000, required=False):
    require(isinstance(value, str), f"{path}: expected text.")
    require(len(value) <= maximum, f"{path}: maximum {maximum} characters.")
    require(not required or bool(value.strip()), f"{path}: must not be empty.")
    return value


def key(value, path):
    require(isinstance(value, str) and KEY.fullmatch(value) is not None,
        f"{path}: use 1–160 letters, digits, dots, underscores, colons, slashes or hyphens; start with a letter or digit.")
    return value


def no_duplicate_fields(pairs):
    result = {}
    for name, value in pairs:
        require(name not in result, f"Duplicate JSON field: {name}.")
        result[name] = value
    return result


def parse_bundle(raw: str | bytes) -> AgentBundle:
    try:
        encoded = raw.encode("utf-8") if isinstance(raw, str) else raw
        require(len(encoded) <= MAX_BYTES, "Maximum file size is 1 MiB.")
        payload = json.loads(encoded.decode("utf-8-sig"), object_pairs_hook=no_duplicate_fields,
            parse_constant=lambda value: require(False, f"Invalid JSON constant: {value}."))
    except InvalidAgentBundle:
        raise
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise InvalidAgentBundle("Expected a UTF-8 JSON object.") from exc
    object_fields(payload, ("format", "version", "import_id", "source", "goals", "tasks"), "bundle")
    require(payload.get("format") == "dayboard-agent", "format must be dayboard-agent.")
    require(type(payload.get("version")) is int and payload["version"] == 1, "version must be 1.")
    import_id = key(payload.get("import_id"), "import_id")
    source = text(payload.get("source", "external-agent"), "source", 120, True).strip()
    goals, tasks = payload.get("goals", []), payload.get("tasks", [])
    require(isinstance(goals, list) and isinstance(tasks, list), "goals and tasks must be arrays.")
    require(0 < len(goals) + len(tasks) <= MAX_RECORDS, "Include 1–200 goals and tasks in total.")
    parsed_goals, parsed_tasks = [], []
    goal_keys, task_keys = set(), set()
    for index, goal in enumerate(goals):
        path = f"goals[{index}]"
        object_fields(goal, ("key", "title", "description"), path)
        goal_key = key(goal.get("key"), f"{path}.key")
        require(goal_key not in goal_keys, f"{path}: duplicate goal key.")
        goal_keys.add(goal_key)
        parsed_goals.append(AgentGoal(goal_key,
            text(goal.get("title"), f"{path}.title", 240, True).strip(),
            text(goal.get("description", ""), f"{path}.description")))
    for index, task in enumerate(tasks):
        path = f"tasks[{index}]"
        object_fields(task, ("key", "title", "description", "notes", "tags", "period", "goal_key", "goal_id", "checklist"), path)
        task_key = key(task.get("key"), f"{path}.key")
        require(task_key not in task_keys, f"{path}: duplicate task key.")
        task_keys.add(task_key)
        period = task.get("period", "today")
        require(period in ("today", "tomorrow"), f"{path}.period: use today or tomorrow.")
        goal_key, goal_id = task.get("goal_key"), task.get("goal_id")
        require(goal_key is None or goal_id is None, f"{path}: use only one of goal_key and goal_id.")
        if goal_key is not None:
            key(goal_key, f"{path}.goal_key")
            require(goal_key in goal_keys, f"{path}.goal_key: no such goal in this bundle.")
        if goal_id is not None:
            key(goal_id, f"{path}.goal_id")
        tags = task.get("tags", ["personal"])
        require(isinstance(tags, list) and 1 <= len(tags) <= 20, f"{path}.tags: include 1–20 tags.")
        tags = [text(tag, f"{path}.tags", 80, True).strip().lstrip("#").strip() for tag in tags]
        require(all(tags) and all("," not in tag for tag in tags), f"{path}.tags: empty tags and commas are not allowed.")
        checklist = task.get("checklist", [])
        require(isinstance(checklist, list) and len(checklist) <= 100, f"{path}.checklist: maximum 100 items.")
        checklist = [text(item, f"{path}.checklist", 500, True).strip() for item in checklist]
        parsed_tasks.append(AgentTask(task_key,
            text(task.get("title"), f"{path}.title", 240, True).strip(),
            text(task.get("description", ""), f"{path}.description"),
            text(task.get("notes", ""), f"{path}.notes"), list(dict.fromkeys(tags)), period,
            goal_key, goal_id, checklist))
    # A fingerprint detects changed content under an already committed import_id.
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return AgentBundle(import_id, source, hashlib.sha256(canonical.encode()).hexdigest(), parsed_goals, parsed_tasks)


def receipt_json(receipt, created):
    return json.dumps({"format": "dayboard-agent-receipt", "version": 1,
        "import_id": receipt.import_id, "source": receipt.source, "created": created,
        "goals": receipt.goals, "tasks": receipt.tasks}, ensure_ascii=False, indent=2)
