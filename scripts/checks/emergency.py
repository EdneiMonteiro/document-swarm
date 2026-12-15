"""Persist phase deadlines and cooperative pause/checkpoint/replan transitions.

This module never executes or kills agents and never changes quality evidence.
Runtime quiescence must be observed by the coordinator, not inferred from a timer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.checks.common import InputError, parse_strict_json, write_json_atomic

PHASES = ("setup", "agents", "authors", "consolidation", "sources", "tables",
          "reviews", "rubber-duck", "gate", "delivery")


def stamp(value: str) -> datetime:
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError) as exc:
        raise InputError("expected an ISO timestamp with timezone") from exc
    if result.tzinfo is None:
        raise InputError("phase timestamps require a timezone")
    return result.astimezone(timezone.utc)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def load(root: Path) -> dict[str, Any] | None:
    path = root / "reports/emergency/state.json"
    if not path.exists():
        return None
    data = parse_strict_json(path.read_text(encoding="utf-8"), name=str(path))
    if (not isinstance(data, dict) or data.get("schema_version") != 1
            or type(data.get("phase_timeout_minutes")) is not int
            or data["phase_timeout_minutes"] <= 0
            or data.get("status") not in {"running", "pause_requested", "paused"}
            or data.get("phase") not in PHASES
            or type(data.get("cycle")) is not int or data["cycle"] < 0
            or not isinstance(data.get("started_at"), str)
            or not isinstance(data.get("resumptions"), list)):
        raise InputError("invalid emergency state; do not dispatch or resume")
    stamp(data["started_at"])
    if data["status"] != "running" and (
        not isinstance(data.get("pending_tasks"), list)
        or not isinstance(data.get("stopped_tasks"), list)
        or not isinstance(data.get("checkpoint"), dict)
        or not isinstance(data.get("incident_id"), str)
    ):
        raise InputError("invalid emergency pause record")
    return data


def save(root: Path, data: dict[str, Any], action: str) -> dict[str, Any]:
    folder = root / "reports/emergency"
    folder.mkdir(parents=True, exist_ok=True)
    event = {"at": utcnow().isoformat(), "action": action, "state": data}
    # Journal first: a partial write must not manufacture a completed transition.
    with (folder / "events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=True, sort_keys=True) + "\n")
    write_json_atomic(folder / "state.json", data)
    return data


def enter(root: Path, phase: str, cycle: int, *, timeout_minutes: int = 30,
          started_at: str | None = None) -> dict[str, Any]:
    if phase not in PHASES or type(cycle) is not int or cycle < 0:
        raise InputError("invalid phase or cycle")
    if type(timeout_minutes) is not int or timeout_minutes <= 0:
        raise InputError("phase timeout must be a positive number of minutes")
    now = utcnow()
    start = stamp(started_at) if started_at else now
    if start > now:
        raise InputError("phase start cannot be in the future")
    previous = load(root)
    if previous:
        if assess(root)["status"] != "running":
            raise InputError("emergency pending: pause, confirm and replan before entering a phase")
        if previous["phase"] == phase and previous["cycle"] == cycle:
            return previous
        if cycle < previous["cycle"]:
            raise InputError("cannot move the emergency clock to an earlier cycle")
        timeout_minutes = previous["phase_timeout_minutes"]
    return save(root, {
        "schema_version": 1, "phase_timeout_minutes": timeout_minutes,
        "phase": phase, "cycle": cycle, "started_at": start.isoformat(),
        "status": "running", "resumptions": previous.get("resumptions", []) if previous else [],
    }, "phase_entered")


def assess(root: Path, *, now: datetime | None = None) -> dict[str, Any] | None:
    data = load(root)
    if data is None:
        return None
    age = ((now or utcnow()) - stamp(data["started_at"])).total_seconds()
    if age < 0:
        raise InputError("phase clock is ahead of the current time")
    return {**data, "elapsed_seconds": age,
            "status": ("overdue" if data["status"] == "running"
                       and age >= data["phase_timeout_minutes"] * 60 else data["status"])}


def tracked_files(root: Path) -> list[Path]:
    result = []
    for folder in ("reports", "output", "agents", "sources"):
        for path in sorted((root / folder).rglob("*")):
            relative = path.relative_to(root)
            if (not path.is_file() or path.is_symlink()
                    or relative.parts[:2] in {("reports", "emergency"), ("reports", "progress")}):
                continue
            result.append(path)
    brief = root / "brief.md"
    if brief.is_file():
        result.append(brief)
    return result


def checkpoint(root: Path, incident: str) -> dict[str, str]:
    artifacts = []
    for path in tracked_files(root):
        before = path.stat()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        after = path.stat()
        artifacts.append({"path": path.relative_to(root).as_posix(), "sha256": digest,
                          "stable": (before.st_mtime_ns, before.st_size)
                          == (after.st_mtime_ns, after.st_size)})
    relative = f"reports/emergency/{incident}/checkpoint-{uuid.uuid4()}.json"
    write_json_atomic(root / relative, {
        "schema_version": 1, "incident_id": incident, "at": utcnow().isoformat(),
        "artifacts": artifacts, "quality_approval": False,
    })
    return {"path": relative, "sha256": hashlib.sha256((root / relative).read_bytes()).hexdigest()}


def pause(root: Path, tasks: list[str], *, reason: str) -> dict[str, Any]:
    data = load(root)
    if data is None:
        raise InputError("enter a phase before requesting emergency pause")
    if data["status"] != "running":
        if set(tasks) - set(data["pending_tasks"]) - set(data["stopped_tasks"]):
            raise InputError("pause already requested; do not lose untracked runtime participants")
        return data
    if not reason.strip():
        raise InputError("pause reason is required")
    incident = str(uuid.uuid4())
    return save(root, {**data, "status": "pause_requested", "incident_id": incident,
                       "reason": reason, "pending_tasks": sorted(set(tasks)), "stopped_tasks": [],
                       "checkpoint": checkpoint(root, incident)}, "pause_requested")


def confirm(root: Path, tasks: list[str], *, quiescent: bool) -> dict[str, Any]:
    data = load(root)
    if data is None or data["status"] not in {"pause_requested", "paused"}:
        raise InputError("no pause request awaiting runtime confirmation")
    if set(tasks) - set(data["pending_tasks"]):
        raise InputError("cannot acknowledge an unknown runtime task")
    remaining = sorted(set(data["pending_tasks"]) - set(tasks))
    if quiescent and remaining:
        raise InputError("runtime tasks still have no stop acknowledgement")
    updated = {**data, "pending_tasks": remaining,
               "stopped_tasks": sorted(set(data["stopped_tasks"]) | set(tasks))}
    if quiescent:
        updated.update(status="paused", checkpoint=checkpoint(root, data["incident_id"]))
    return save(root, updated, "pause_confirmed" if quiescent else "task_stopped")


def resume(root: Path, plan: dict[str, Any]) -> dict[str, Any]:
    data = load(root)
    if data is None or data["status"] != "paused" or data["pending_tasks"]:
        raise InputError("runtime pause must be confirmed before resuming")
    if not isinstance(plan, dict):
        raise InputError("recovery plan must be an object")
    if (plan.get("incident_id") != data["incident_id"]
            or plan.get("checkpoint_sha256") != data["checkpoint"]["sha256"]):
        raise InputError("recovery plan does not match the confirmed checkpoint")
    if any(not isinstance(plan.get(key), str) or not plan[key].strip()
           for key in ("root_cause", "change_of_approach")):
        raise InputError("root cause and a changed approach are required")
    steps = plan.get("next_steps")
    if not isinstance(steps, list) or not steps or any(not isinstance(s, str) or not s.strip() for s in steps):
        raise InputError("a bounded list of next steps is required")
    captured = json.loads((root / data["checkpoint"]["path"]).read_text(encoding="utf-8"))
    if hashlib.sha256((root / data["checkpoint"]["path"]).read_bytes()).hexdigest() != data["checkpoint"]["sha256"]:
        raise InputError("checkpoint was modified")
    if ({p.relative_to(root).as_posix() for p in tracked_files(root)}
            != {a["path"] for a in captured["artifacts"]}):
        raise InputError("checkpoint is stale: artifact membership changed; reconfirm quiescence")
    for artifact in captured["artifacts"]:
        path = root / artifact["path"]
        if (not artifact["stable"] or not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest() != artifact["sha256"]):
            raise InputError(f"checkpoint is stale: {artifact['path']}; reconfirm quiescence")
    attempt = {"incident_id": data["incident_id"], "phase": data["phase"], "cycle": data["cycle"],
               "at": utcnow().isoformat(), "plan": plan}
    previous = data["resumptions"]
    repeated = any(item["phase"] == data["phase"] and item["cycle"] == data["cycle"] for item in previous)
    authorization = plan.get("user_authorization")
    if authorization is not None:
        if (not isinstance(authorization, dict)
                or authorization.get("origin") != "user"
                or authorization.get("incident_id") != data["incident_id"]
                or not isinstance(authorization.get("request"), str)
                or not authorization["request"].strip()
                or not isinstance(authorization.get("at"), str)):
            raise InputError("user authorization must record the request, timestamp and current incident")
        authorized_at = stamp(authorization["at"])
        if not stamp(data["started_at"]) <= authorized_at <= utcnow():
            raise InputError("user authorization timestamp is outside the current phase")
    if repeated and authorization is None:
        raise InputError("this phase already resumed once in this cycle; escalate, do not loop")
    write_json_atomic(root / f"reports/emergency/{data['incident_id']}/recovery-plan.json", plan)
    return save(root, {key: value for key, value in {
        **data, "status": "running", "started_at": utcnow().isoformat(),
        "resumptions": [*previous, attempt],
    }.items() if key not in {"incident_id", "reason", "checkpoint", "pending_tasks", "stopped_tasks"}},
                "resumed_after_user_authorization" if repeated else "resumed_after_diagnosis")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("enter", "limit", "check", "pause", "confirm", "resume"))
    parser.add_argument("swarm", type=Path)
    parser.add_argument("--phase", choices=PHASES)
    parser.add_argument("--cycle", type=int)
    parser.add_argument("--timeout-minutes", type=int, default=30)
    parser.add_argument("--started-at")
    parser.add_argument("--task-id", action="append", default=[])
    parser.add_argument("--reason", default="phase deadline exceeded")
    parser.add_argument("--quiescent", action="store_true")
    parser.add_argument("--plan", type=Path)
    args = parser.parse_args(argv)
    try:
        root = args.swarm.resolve(strict=True)
        if args.operation == "enter":
            result = enter(root, args.phase, args.cycle, timeout_minutes=args.timeout_minutes,
                           started_at=args.started_at)
        elif args.operation == "limit":
            result = load(root)
            if result is None or args.timeout_minutes <= 0:
                raise InputError("enter a phase first; the new timeout must be positive")
            result = save(root, {**result, "phase_timeout_minutes": args.timeout_minutes}, "limit_changed")
        elif args.operation == "pause":
            result = pause(root, args.task_id, reason=args.reason)
        elif args.operation == "confirm":
            result = confirm(root, args.task_id, quiescent=args.quiescent)
        elif args.operation == "resume":
            if not args.plan:
                raise InputError("--plan is required")
            result = resume(root, json.loads(args.plan.read_text(encoding="utf-8")))
        else:
            result = assess(root) or {"status": "disabled"}
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 1 if result["status"] in {"overdue", "pause_requested", "paused"} else 0
    except (OSError, UnicodeError, InputError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
