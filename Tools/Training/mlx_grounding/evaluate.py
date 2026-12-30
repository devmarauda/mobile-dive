"""Score every request, with no credit for missing or malformed clicks."""
import argparse
import json
import math
from pathlib import Path


def load(path):
    rows = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row['id'] in rows:
            raise ValueError("Duplicate ID")
        rows[row['id']] = row
    return rows


def evaluate(labels, predictions):
    if not labels or predictions.keys() - labels.keys():
        raise ValueError("Empty labels or predictions on an unknown task")
    hits = invalid = 0
    for key, row in labels.items():
        x, y, right, bottom = row['box']
        if not (0 <= x < right <= 1 and 0 <= y < bottom <= 1):
            raise ValueError("Invalid reference rectangle")
        point = predictions.get(key, {}).get('point')
        if not (isinstance(point, list) and len(point) == 2 and
                all(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1 for v in point)):
            invalid += 1
            continue
        hits += int(x <= point[0] <= right and y <= point[1] <= bottom)
    return dict(tasks=len(labels), hits=hits, missing_or_invalid=invalid, accuracy=hits/len(labels))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('labels', type=Path)
    parser.add_argument('predictions', type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(load(args.labels), load(args.predictions))))
