"""Offline, single-example LoRA training for a compatible local vision checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[2]
MANUAL = textwrap.dedent((ROOT / "iOS/App/MindWords.swift").read_text().split('#"""\n')[1].split('"""#')[0]).rstrip()
FIELDS = {
    "click": ["coordinate"], "long_press": ["coordinate"],
    "drag": ["start_coordinate", "end_coordinate"],
    "open_app": ["text"], "input_text": ["text"], "answer": ["text"],
    "scroll": ["direction"], "status": ["goal_status"],
    "navigate_home": [], "navigate_back": [], "keyboard_enter": [], "wait": []
}


def check(condition):
    if not condition:
        raise ValueError("Invalid or overlapping reviewed training examples")


def clean(s):
    check(isinstance(s, str) and s.strip() and "<|" not in s and "<tool_call>" not in s)
    return s


def validate_action(action):
    check(isinstance(action, dict))
    kind = action["action_type"]
    check(kind in FIELDS and set(action) == {"action_type", *FIELDS[kind]})
    for key in FIELDS[kind]:
        value = action[key]
        if key.endswith("coordinate"):
            check(isinstance(value, list) and len(value) == 2 and
                  all(type(x) is int and 0 <= x <= 1000 for x in value))
        elif key == "goal_status":
            check(value in ("complete", "infeasible"))
        elif key == "direction":
            check(value in ("up", "down", "left", "right"))
        else:
            clean(value)


def format_step(task, history, step):
    action = step["action"]
    validate_action(action)
    lines = [f"Step {i}: {s}" for i, s in enumerate(history, 1)]
    if len(lines) > 16:
        lines = lines[:3] + lines[-12:]
    request = ("Task:\n" + clean(task)[:1500] + "\n\nHistory:\n" + "\n".join(lines)).strip()
    prefix = request + "<|im_end|>\n<|im_start|>assistant\n<think>\n</think>\n\n<summary>"
    target = clean(step["summary"]) + "</summary>\n<tool_call>" + json.dumps(
        action, ensure_ascii=False, separators=(",", ":")) + "</tool_call><|im_end|>"
    return prefix, target


def load(path):
    splits = {"train": [], "eval": []}
    seen = {}
    for line in path.read_text().splitlines():
        episode = json.loads(line)
        split = episode["split"]
        if split == "test":
            splits.setdefault("test", [])
        check(episode["reviewed"] is True and episode["steps"] and split in splits)
        history = []
        for step in episode["steps"]:
            image = (path.parent / step["image"]).resolve()
            check(path.parent.resolve() in image.parents)
            digest = hashlib.sha256(image.read_bytes()).digest()
            for key in (("family", clean(episode["family"]).casefold().strip()), ("image", digest),
                        ("task", clean(episode["task"]).casefold().strip())):
                check(seen.setdefault(key, split) == split)
            splits[split].append((image, *format_step(episode["task"], history, step)))
            # Match MindTrail.did for successful typing and unsuccessful moves.
            summary = step["summary"].strip()[:240]
            if step["action"]["action_type"] == "input_text":
                summary += f' Typed “{step["action"]["text"][:80]}”.'
            if "trouble" in step:
                summary += f' ({clean(step["trouble"])})'
            elif step.get("unchanged") is True and not summary.endswith(")"):
                summary += " (Nothing on the screen changed.)"
            history.append(summary)
    check(all(splits.values()))
    return splits


def train(data, base, output, epochs):
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from PIL import Image
    from transformers import AutoProcessor, AutoModelForImageTextToText
    from peft import get_peft_model, LoraConfig

    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    processor = AutoProcessor.from_pretrained(base, local_files_only=True)
    tok = processor.tokenizer
    encode = lambda text: tok.encode(text, add_special_tokens=False)
    head = encode("<|im_start|>system\n" + MANUAL)
    tail = encode("<|im_end|>\n<|im_start|>user\n<|vision_start|>")
    room = 1169 - len(head) - len(tail)
    check(room >= 0 and encode("\n") == [198] and encode("<|image_pad|>") == [248056])
    system = head + [198] * room + tail

    def batch(row):
        path, prefix, target = row
        with Image.open(path) as source:
            image = source.convert("RGB").resize((576, 1280))
        visual = processor.image_processor(images=[image], return_tensors="pt")
        check(visual["image_grid_thw"].tolist() == [[1, 80, 36]])
        prompt = system + [248056] * 720 + encode("<|vision_end|>" + prefix)
        answer = encode(target)
        check(len(prompt) + len(answer) <= 4096)
        ids = torch.tensor([prompt + answer], device=device)
        labels = torch.tensor([[-100] * len(prompt) + answer], device=device)
        return dict(visual.to(device), input_ids=ids, attention_mask=torch.ones_like(ids), labels=labels)

    model = AutoModelForImageTextToText.from_pretrained(
        base, local_files_only=True, torch_dtype=torch.float32 if device == "cpu" else torch.bfloat16)
    modules = [name for name, _ in model.named_modules()
               if ".language_model." in name and name.endswith((".q_proj", ".v_proj"))]
    check(bool(modules))
    model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, target_modules=modules)).to(device)
    model.config.use_cache = False
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-5)

    @torch.no_grad()
    def evaluate():
        model.eval()
        loss = sum(model(**batch(row)).loss.item() for row in data["eval"]) / len(data["eval"])
        print("Mean held-out step loss", loss)
        return loss

    best = evaluate()
    for _ in range(epochs):
        model.train()
        for i in torch.randperm(len(data["train"])).tolist():
            optimizer.zero_grad(set_to_none=True)
            model(**batch(data["train"][i])).loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            optimizer.step()
        loss = evaluate()
        if loss < best:
            model.save_pretrained(output)
            best = loss
            print("Saved improved adapter")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--epochs", type=int, default=1)
    args = parser.parse_args()
    data = load(args.manifest)
    print({k: len(v) for k, v in data.items()})
    if args.base or args.output:
        check(args.base and args.base.is_dir() and args.output and not args.output.exists() and args.epochs > 0)
        train(data, args.base, args.output, args.epochs)
