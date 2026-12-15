from __future__ import annotations

import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.checks import emergency, final_report, health, resume
from scripts.checks.common import InputError
from tests.test_watchdog import Swarm


class EmergencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.swarm = Swarm(self.root).upto("reviews")
        self.now = datetime.now(timezone.utc)

    def start(self, minutes=31):
        return emergency.enter(self.root, "reviews", 1,
                               started_at=(self.now - timedelta(minutes=minutes)).isoformat())

    def paused(self):
        self.start()
        emergency.pause(self.root, ["task-1"], reason="deadline")
        return emergency.confirm(self.root, ["task-1"], quiescent=True)

    def plan(self, data):
        return {
            "incident_id": data["incident_id"],
            "checkpoint_sha256": data["checkpoint"]["sha256"],
            "root_cause": "Repeated full scans without bounded intermediate artifacts.",
            "change_of_approach": "Persist independent batches and verify each against frozen inputs.",
            "next_steps": ["Resume only the missing factual batch."],
        }

    def test_deadline_is_independent_of_fresh_heartbeats_and_files(self):
        self.start()
        self.swarm.write("reports/progress/exec/health.json", json.dumps({
            "schema_version": 1, "execution_id": "exec", "state": "active",
            "inactive_seconds": 0, "dispatches": {"running": 1},
            "session_activity": {"status": "processing", "stale": False},
        }))
        self.swarm.write("reports/new-batch.json", "{}")
        record = health.compose(self.root)
        self.assertEqual(record["state"], "overdue")
        self.assertGreaterEqual(record["emergency"]["elapsed_seconds"], 31 * 60)
        self.assertEqual(record["next"], [])
        self.assertIn("prazo excedido", health.render(record))

    def test_same_phase_does_not_reset_clock_and_no_observer_writes(self):
        initial = self.start(minutes=10)
        before = (self.root / "reports/emergency/state.json").read_bytes()
        emergency.enter(self.root, "reviews", 1)
        for _ in range(2):
            emergency.assess(self.root)
            health.compose(self.root)
            resume.project(self.root)
        self.assertEqual(before, (self.root / "reports/emergency/state.json").read_bytes())
        self.assertEqual(emergency.load(self.root)["started_at"], initial["started_at"])
        self.assertEqual(emergency.assess(self.root, now=self.now + timedelta(minutes=20))["status"], "overdue")

    def test_emergency_own_records_do_not_count_as_document_progress(self):
        old = self.now.timestamp() - 600
        for path in self.root.rglob("*"):
            if path.is_file():
                os.utime(path, (old, old))
        self.start(minutes=10)
        age, name = health.newest_artifact(self.root)
        self.assertGreaterEqual(age, 590)
        self.assertNotIn("emergency", name)

    def test_pause_is_idempotent_and_does_not_claim_agents_stopped(self):
        self.start()
        data = emergency.pause(self.root, ["task-1"], reason="deadline")
        self.assertEqual(data["status"], "pause_requested")
        self.assertEqual(data["pending_tasks"], ["task-1"])
        self.assertEqual(emergency.pause(self.root, ["task-1"], reason="again"), data)
        with self.assertRaises(InputError):
            emergency.confirm(self.root, [], quiescent=True)
        with self.assertRaises(InputError):
            emergency.resume(self.root, self.plan(data))
        with self.assertRaises(InputError):
            emergency.enter(self.root, "authors", 2)
        self.assertEqual(resume.project(self.root)["next"], [])
        self.assertEqual(health.compose(self.root)["state"], "paused")

    def test_resume_requires_diagnosis_and_confirmed_current_checkpoint(self):
        data = self.paused()
        plan = self.plan(data)
        for missing in ("root_cause", "change_of_approach", "next_steps", "checkpoint_sha256"):
            invalid = {k: v for k, v in plan.items() if k != missing}
            with self.subTest(missing=missing), self.assertRaises(InputError):
                emergency.resume(self.root, invalid)
        self.swarm.write("reports/late-result.json", "{}")
        # A recorded artifact changed after the stop acknowledgement.
        self.swarm.write("output/documento.md", "# Alterado\n")
        with self.assertRaisesRegex(InputError, "checkpoint is stale"):
            emergency.resume(self.root, plan)
        refreshed = emergency.confirm(self.root, [], quiescent=True)
        self.assertNotEqual(data["checkpoint"]["path"], refreshed["checkpoint"]["path"])
        self.assertTrue((self.root / data["checkpoint"]["path"]).exists())
        result = emergency.resume(self.root, self.plan(refreshed))
        self.assertEqual(result["status"], "running")
        self.assertEqual(len(result["resumptions"]), 1)

    def test_same_phase_can_only_restart_once_per_cycle(self):
        data = self.paused()
        emergency.resume(self.root, self.plan(data))
        emergency.pause(self.root, [], reason="same problem")
        data = emergency.confirm(self.root, [], quiescent=True)
        with self.assertRaisesRegex(InputError, "escalate"):
            emergency.resume(self.root, self.plan(data))

    def test_explicit_user_can_authorize_one_current_incident_without_removing_guard(self):
        data = self.paused()
        emergency.resume(self.root, self.plan(data))
        emergency.pause(self.root, [], reason="manual continuation requested")
        data = emergency.confirm(self.root, [], quiescent=True)
        plan = self.plan(data)
        plan["user_authorization"] = {
            "origin": "user", "incident_id": data["incident_id"],
            "request": "retome.", "at": emergency.utcnow().isoformat(),
        }
        result = emergency.resume(self.root, plan)
        self.assertEqual(result["status"], "running")
        self.assertEqual(result["phase_timeout_minutes"], 30)
        self.assertEqual(len(result["resumptions"]), 2)
        events = [json.loads(line) for line in
                  (self.root / "reports/emergency/events.jsonl").read_text().splitlines()]
        self.assertEqual(events[-1]["action"], "resumed_after_user_authorization")
        self.assertEqual(events[-1]["state"]["resumptions"][-1]["plan"]["user_authorization"],
                         plan["user_authorization"])
        emergency.pause(self.root, [], reason="new incident")
        later = emergency.confirm(self.root, [], quiescent=True)
        with self.assertRaisesRegex(InputError, "escalate"):
            emergency.resume(self.root, self.plan(later))
        replay = {**self.plan(later), "user_authorization": plan["user_authorization"]}
        with self.assertRaisesRegex(InputError, "current incident"):
            emergency.resume(self.root, replay)

    def test_manual_authorization_does_not_bypass_diagnosis_or_checkpoint(self):
        data = self.paused()
        plan = self.plan(data)
        plan["user_authorization"] = {
            "origin": "user", "incident_id": data["incident_id"],
            "request": "retome.", "at": emergency.utcnow().isoformat(),
        }
        with self.assertRaisesRegex(InputError, "root cause"):
            emergency.resume(self.root, {**plan, "root_cause": ""})
        self.swarm.write("reports/late-result.json", "{}")
        with self.assertRaisesRegex(InputError, "checkpoint is stale"):
            emergency.resume(self.root, plan)

    def test_malformed_or_outdated_user_authorization_is_rejected(self):
        data = self.paused()
        base = {"origin": "user", "incident_id": data["incident_id"],
                "request": "retome.", "at": emergency.utcnow().isoformat()}
        invalid = [True, {}, {**base, "origin": "watchdog"}, {**base, "request": " "},
                   {**base, "at": "not-a-date"},
                   {**base, "at": (self.now - timedelta(days=1)).isoformat()},
                   {**base, "at": (self.now + timedelta(days=1)).isoformat()}]
        for authorization in invalid:
            with self.subTest(authorization=authorization), self.assertRaises(InputError):
                emergency.resume(self.root, {**self.plan(data), "user_authorization": authorization})
        self.assertEqual(emergency.load(self.root)["status"], "paused")

    def test_a_late_new_artifact_requires_a_new_checkpoint(self):
        data = self.paused()
        self.swarm.write("reports/late-result.json", "{}")
        with self.assertRaisesRegex(InputError, "artifact membership changed"):
            emergency.resume(self.root, self.plan(data))

    def test_source_changes_cannot_silently_survive_resume(self):
        data = self.paused()
        self.swarm.write("sources/sources-check.json", '{"counts":{"ok":4,"fail":1}}')
        with self.assertRaisesRegex(InputError, "checkpoint is stale"):
            emergency.resume(self.root, self.plan(data))

    def test_emergencies_are_reported_without_claiming_runtime_stop(self):
        self.swarm.upto("memory")
        self.start()
        emergency.pause(self.root, ["task-1"], reason="deadline")
        text = final_report.render(self.root)
        self.assertIn("### Phase emergencies", text)
        self.assertIn("pause_requested", text)
        self.assertIn("do not attest runtime stop", text)

    def test_deadline_boundary_and_phase_change(self):
        initial = self.start(minutes=0)
        boundary = emergency.stamp(initial["started_at"]) + timedelta(minutes=30)
        self.assertEqual(emergency.assess(self.root, now=boundary - timedelta(seconds=1))["status"], "running")
        self.assertEqual(emergency.assess(self.root, now=boundary)["status"], "overdue")
        next_phase = emergency.enter(self.root, "rubber-duck", 1)
        self.assertEqual(next_phase["phase_timeout_minutes"], 30)

    def test_bad_or_future_clock_fails_closed(self):
        with self.assertRaises(InputError):
            emergency.enter(self.root, "reviews", 1, started_at="2026-01-01T00:00:00")
        with self.assertRaises(InputError):
            emergency.enter(self.root, "reviews", 1, started_at=(self.now + timedelta(days=1)).isoformat())
        with self.assertRaises(InputError):
            emergency.enter(self.root, "reviews", 1, timeout_minutes=0)


if __name__ == "__main__":
    unittest.main()
