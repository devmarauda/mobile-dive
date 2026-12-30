"""Compare offline action traces on a frozen, independent set of reviewed screens."""
import argparse
import json
from pathlib import Path

import vision


def read_traces(path):
    traces = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        key = vision.clean(row["id"])
        if key in traces or not isinstance(row["actions"], list):
            raise ValueError("Repeated trace ID or invalid action list")
        traces[key] = row["actions"]
    return traces


def compare(expected, actual, tolerance):
    # Model output may be malformed. Count it as a miss, never drop a step.
    try:
        vision.validate_action(actual)
    except (TypeError, ValueError, KeyError):
        return "invalid"
    if expected["action_type"] != actual["action_type"]:
        if actual["action_type"] in ("status", "answer") and expected["action_type"] not in ("status", "answer"):
            return "premature_stop"
        return "wrong_action"
    for key, target in expected.items():
        if key.endswith("coordinate"):
            if any(abs(x - y) > tolerance for x, y in zip(target, actual[key])):
                return "off_target"
        elif actual[key] != target:
            return "wrong_argument"
    return "correct"


def score(manifest, traces, tolerance=0):
    if type(tolerance) is not int or not 0 <= tolerance <= 1000:
        raise ValueError("Tolerance must be an integer in 0...1000")
    # Always re-check for leakage between train, validation and test.
    vision.load(manifest)
    seen = set()
    counts = dict(episodes=0, exact_sequences=0, steps=0, correct=0, missing=0, extra=0,
                  invalid=0, premature_stop=0, wrong_action=0, wrong_argument=0, off_target=0)
    for line in manifest.read_text().splitlines():
        episode = json.loads(line)
        if episode["split"] != "test":
            continue
        key = vision.clean(episode["id"])
        if key in seen:
            raise ValueError("Repeated test ID")
        seen.add(key)
        expected = [step["action"] for step in episode["steps"]]
        for index, action in enumerate(expected):
            terminal = action["action_type"] in ("answer", "status")
            if terminal != (index == len(expected) - 1):
                raise ValueError("Test episodes require a single terminal action at the end")
        actual = traces.get(key, [])
        counts["episodes"] += 1
        counts["steps"] += len(expected)
        counts["missing"] += max(0, len(expected) - len(actual))
        counts["extra"] += max(0, len(actual) - len(expected))
        passed = len(expected) == len(actual)
        for reference, predicted in zip(expected, actual):
            result = compare(reference, predicted, tolerance)
            counts[result] += 1
            passed &= result == "correct"
        counts["exact_sequences"] += int(passed)
    if not seen or traces.keys() - seen:
        raise ValueError("No test episodes or unrecognized prediction IDs")
    return dict(tolerance=tolerance, **counts,
                sequence_accuracy=counts["exact_sequences"] / counts["episodes"],
                step_accuracy=counts["correct"] / counts["steps"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--tolerance", type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(score(args.manifest, read_traces(args.predictions), args.tolerance), indent=2))
