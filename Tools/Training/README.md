# Training for Local

Run from the repository root. Keep datasets, images, weights and generated adapters
outside the checkout. Use synthetic or explicitly approved, redacted screens only.
Neither training command collects data from the phone.

## Menu ranking

Run `Tools/Training/rank.sh` to fit four logistic ranking weights on synthetic
comparisons. The trainer shares Swift features with MindList. Optionally pass
paths to JSON arrays like
`[{"request":"Open Albums","target":"Albums","others":["New Album","Recents"]}]`.
Keep validation labels separate when adding data. Review printed weights before
copying to Ghost.weights in Sources/AliasGhost/Ghost.swift. The five synthetic tests count ties as misses.
They measure ranking only. With 60 or fewer rows this model never runs.

## Screen and action training

Run `python3 -B Tools/Training/test_vision.py` for offline format tests.
Use one JSON object per line, with steps in execution order and each image
showing the screen **before** its action. Labels must be human checked. Coordinates
are integers in thousandths of the full upright screen. Example format only

```json
{"split":"train","family":"clock-timers","reviewed":true,"task":"Show timers","steps":[{"image":"clock.png","summary":"Tap Timers.","action":{"action_type":"click","coordinate":[876,925]}},{"image":"timers.png","summary":"Timers are visible.","action":{"action_type":"status","goal_status":"complete"}}]}
```

Include separate `eval` families. Group paraphrases and near-identical views
together. Validation catches identical files, task strings and family IDs
across splits. It cannot detect all visual duplicates or verify human review.
Use short, single-line summaries. Include recovery, scrolling, stop and
infeasible examples. Never label a permission grant on behalf of an owner.

```sh
python3 Tools/Training/vision.py /data/episodes.jsonl
python3 Tools/Training/vision.py /data/episodes.jsonl --base /models/base --output /models/run1 --epochs 2
```

Training is experimental and requires PyTorch, Pillow, Transformers with native
support for the checkpoint, and PEFT. Use a local trainable checkpoint with
the app's tokenizer, 16-pixel patches, 2x2 merge and language_model q/v projections.
The shipped Core AI files cannot be used as this checkpoint. The script checks
token and grid compatibility, masks the input including history, and trains
only low-rank language attention adapters. It saves an adapter only when mean
validation loss improves over the baseline. No runtime model is replaced.

Before deployment, compare generated actions and full task completion against
the unchanged model on independent tasks, including premature completion,
repeat loops and consent failures. Check the merged model again after conversion
and quantization. Conversion to the two Core AI graphs is a separate step.
Measure peak memory and latency on authorized devices before changing releases.

## Score independent multi-step traces

Reserve a third split named `test` in the same manifest. Assign a unique,
opaque `id` to each test episode. Include the final `status` or `answer`
as the last step. The trainer ignores this split during fitting and checkpoint
selection. Optional `unchanged: true` or `trouble` fields on a step carry
screen feedback into the next prompt. Input text history follows MindTrail.

Collect one predicted action per reviewed screen, preserving original order.
Use identical screens and histories for both models. Represent a decoding
failure with JSON `null` so subsequent steps remain aligned. Store one
prediction record per line in separate files for baseline and candidate.

```json
{"id":"timer-01","actions":[{"action_type":"click","coordinate":[876,925]},{"action_type":"status","goal_status":"complete"}]}
```

```sh
python3 -B Tools/Training/score.py /data/episodes.jsonl /data/baseline.jsonl
python3 -B Tools/Training/score.py /data/episodes.jsonl /data/candidate.jsonl
```

The scorer prints aggregate JSON only. Step accuracy divides correct predictions
by reference steps. Sequence accuracy requires every action and argument to match
in order, with no extra actions. A missing episode counts as all steps missed.
Coordinates default to exact comparison. Set `--tolerance 10` on both runs to
allow a deviation of 1% per axis. This replay score measures agreement with a
reviewed path. It cannot establish live task success, alternate valid paths,
or whether the phone actually changed state.
