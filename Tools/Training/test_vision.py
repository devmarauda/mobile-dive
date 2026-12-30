import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import vision
import score


class Episodes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "examples.jsonl"
        self.rows = []
        for split, name in [("train", "Mail"), ("eval", "Notes")]:
            (self.path.parent / name).write_bytes(name.encode())
            self.rows.append(dict(split=split, reviewed=True, family=name, task="Open " + name,
                                  steps=[dict(image=name, summary="Tap " + name,
                                              action=dict(action_type="click", coordinate=[500, 230])),
                                         dict(image=name, summary="Finished",
                                              action=dict(action_type="status", goal_status="complete"))]))

    def load(self):
        self.path.write_text("\n".join(map(json.dumps, self.rows)))
        return vision.load(self.path)

    def test_history(self):
        first, second = self.load()["train"]
        self.assertTrue(vision.MANUAL.startswith("# Role: iPhone"))
        self.assertNotIn("Tap Mail", first[1])
        self.assertIn("History:\nStep 1: Tap Mail", second[1])
        self.assertIn('<tool_call>{"action_type":"click","coordinate":[500,230]}</tool_call>', first[2])

    def test_overlap(self):
        for field in ["task", "family"]:
            old = self.rows[1][field]
            self.rows[1][field] = self.rows[0][field]
            self.assertRaises(ValueError, self.load)
            self.rows[1][field] = old
        (self.path.parent / "Notes").write_bytes(b"Mail")
        self.assertRaises(ValueError, self.load)

    def test_invalid(self):
        self.rows[0]["reviewed"] = False
        self.assertRaises(ValueError, self.load)
        self.rows[0]["reviewed"] = True
        step = self.rows[0]["steps"][0]
        for bad in [[False, 20], [-1, 5], [500, 1001], [500]]:
            step["action"]["coordinate"] = bad
            self.assertRaises(ValueError, self.load)

    def test_history_feedback(self):
        step = self.rows[0]["steps"][0]
        step.update(action=dict(action_type="input_text", text="Tomorrow"), unchanged=True)
        second = self.load()["train"][1]
        self.assertIn("Typed “Tomorrow”. (Nothing on the screen changed.)", second[1])
        step["trouble"] = "Field unavailable"
        self.assertIn("(Field unavailable)", self.load()["train"][1][1])

    def test_long_history(self):
        step = self.rows[0]["steps"][0]
        prompt, _ = vision.format_step("Task", ["wait"] * 20, step)
        for index in (1, 2, 3, *range(9, 21)):
            self.assertIn(f"Step {index}: wait", prompt)
        for index in range(4, 9):
            self.assertNotIn(f"Step {index}:", prompt)

    def add_test_episode(self):
        episode = json.loads(json.dumps(self.rows[0]))
        episode.update(id="example", family="Clock", split="test", task="Open Clock")
        (self.path.parent / "clock").write_bytes(b"Clock")
        for step in episode["steps"]:
            step["image"] = "clock"
        self.rows.append(episode)
        self.load()
        return [step["action"] for step in episode["steps"]]

    def test_sequence(self):
        tap, done = self.add_test_episode()
        self.assertEqual(score.score(self.path, {"example": [tap, done]})["sequence_accuracy"], 1)
        failed = score.score(self.path, {"example": [done, done]})
        self.assertEqual(failed["premature_stop"], 1)
        self.assertEqual(failed["sequence_accuracy"], 0)
        self.assertEqual(failed["step_accuracy"], 0.5)
        self.assertEqual(score.score(self.path, {})["missing"], 2)
        extra = score.score(self.path, {"example": [tap, done, done]})
        self.assertEqual(extra["extra"], 1)
        self.assertEqual(extra["sequence_accuracy"], 0)
        self.assertEqual(score.score(self.path, {"example": [None, {}]})["invalid"], 2)

    def test_scoring_integrity(self):
        self.add_test_episode()
        self.assertRaises(ValueError, score.score, self.path, {"other": []})
        self.rows[-1]["steps"].reverse()
        self.load()
        self.assertRaises(ValueError, score.score, self.path, {})
        self.rows[-1]["family"] = " MAIL "
        self.assertRaises(ValueError, self.load)

    def test_coordinate_and_argument(self):
        drag = dict(action_type="drag", start_coordinate=[0, 2], end_coordinate=[55, 88])
        near = dict(drag, end_coordinate=[54, 87])
        self.assertEqual(score.compare(drag, near, 0), "off_target")
        self.assertEqual(score.compare(drag, near, 1), "correct")
        done = dict(action_type="status", goal_status="complete")
        self.assertEqual(score.compare(done, dict(done, goal_status="infeasible"), 0), "wrong_argument")

    def test_cli_aggregate_only(self):
        actions = self.add_test_episode()
        predictions = self.path.with_name("predictions.jsonl")
        predictions.write_text(json.dumps(dict(id="example", actions=actions)))
        output = subprocess.check_output(
            [sys.executable, "-B", score.__file__, self.path, predictions], text=True)
        self.assertEqual(json.loads(output)["exact_sequences"], 1)
        for private in ["example", "Clock", "coordinate"]:
            self.assertNotIn(private, output)

    def test_duplicate_traces(self):
        self.path.write_text('{"id":"a","actions":[]}\n' * 2)
        self.assertRaises(ValueError, score.read_traces, self.path)


if __name__ == "__main__":
    unittest.main()
