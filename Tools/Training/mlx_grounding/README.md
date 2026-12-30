# Local tap grounding with MLX

Run on Apple silicon from a separate experiment directory. Set TOOLS to this
directory. Use Python 3.14 and the pinned requirements. No phone, signing or paid
endpoint is required. The MLX checkpoint cannot be installed as a Core AI release.

The training data format is JSONL with id, image, task and box. Image paths are
relative to the JSONL file. Each box is normalized left, top, right, bottom on
the original upright image. Keep images free of credentials and personal content.
The experiment uses a SwiftUI training and test corpus under synthetic/, a set
of app examples and ScreenSpot test examples under data/, and a separate
challenge/test.jsonl. Place the 0.8B Microsoft checkpoint in candidate/base
and 4B in baseline/model. Run in an empty output directory per experiment.

```sh
mkdir -p bench
python "$TOOLS/split.py"
python "$TOOLS/challenge.py"
python "$TOOLS/train.py" --steps 360 --interval 60 > candidate/train.log
python -m mlx_vlm.convert --hf-path candidate/tuned --mlx-path candidate/q4 -q --q-bits 4 --q-group-size 64
for model in baseline/model candidate/base candidate/tuned candidate/q4; do
  for suite in tasks extra; do
    python "$TOOLS/predict.py" --model "$model" --tasks "bench/$suite.jsonl" --out "bench/${model##*/}-$suite.jsonl"
  done
done
```

Split files assign 12 synthetic images to validation, reserve independent test
screens and check for duplicate decoded images. The predictor receives only
task IDs, requests and image paths. Match by ID and score one hit when the
predicted point is inside the box on both axes, inclusive. Invalid clicks and
other actions are misses. Use each model's own unchanged predictions for both
suites. Keep the additional challenge separate.

Base revisions from Hugging Face

- microsoft/Sico-GUI-0.8B at 47fd0a531fb595765c3aac35f39eda6fa68201db
- microsoft/Sico-GUI-4B at 957a5a826427f933853282d9ae7a0bfe83120ada

Only self-attention query and value matrices in blocks 11, 15, 19 and 23 get
rank-8 updates. Loss covers the completion, including the templated summary.
The saved adapter is separate from the merged model so the loader never treats
adapter tensors as extra checkpoint shards. The best checkpoint minimizes
validation loss among the training intervals. Score the unchanged model too.

For the second run, put new annotations in dense/train.jsonl and dense/test.jsonl.
The script reserves 12 dense images for validation and checks decoded images
against the earlier sets. Keep the final suite separate.

```sh
python "$TOOLS/dense.py"
python "$TOOLS/train.py" --dense --name dense --steps 240 --interval 60 --lr 0.000025 > candidate/dense-train.log
python "$TOOLS/predict.py" --model candidate/dense --tasks bench/final.jsonl --out bench/dense-final.jsonl
python "$TOOLS/evaluate.py" bench/final-labels.jsonl bench/dense-final.jsonl
```

This setting restarts from the original weights. It trains the last two full
attention blocks, supervising the coordinate suffix. Validation losses are on
different examples and different token spans from the first run.
