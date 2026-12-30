# General models and planners, 21–27 December 2026

## Which small models merit attention?

### Takeaway
Minico is an inexpensive experiment for selecting a visible control from text. Dory offers a pattern for adding compute only on difficult decisions. Neither demonstrates an end-to-end iPhone omni agent.

### Cited Findings
- NVIDIA published [Nemotron Labs Dory2.0 4B](https://research.nvidia.com/labs/nemotron/dory2.0/) on Dec 22, with BF16, NVFP4 and GGUF weights. Its recurrent block can be run 1–4 times per token with shared parameters. NVIDIA’s 13-benchmark average moved from 43.3 to 55.0, 57.8 and 58.6 across those settings. [Weights, OpenMDW 1.1](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16).
- [Minico M1.1](https://huggingface.co/Mincofficial/Minico-M1.1) is a 350M text fine-tune derived from LFM2.5-350M through Minico M1 1105, with a WebGPU demo, LFM Open License v1.0 revenue conditions and optional thinking. The author observed six unfinished reasoning responses in 146 everyday prompts. [Weight commit Dec 25 at 21:41 UTC](https://huggingface.co/api/models/Mincofficial/Minico-M1.1/commits/main), Dec 26 in Melbourne.
- [Fermion Neutrino-2](https://www.fermionresearch.com/research/neutrino-2/) is compression of Inkling-2-Mini, excluded from new foundations. Its reported 102.1 tokens/s on 16 GB M5 MacBook Air used speculative decoding, compared with 44.4 without the draft head. Its 4.8 GB file is a disk measurement. [Tracker dates it Dec 23](https://llm-events.top/).

### Inferences
- Try Minico thinking off on a fixed set of visible control labels plus abstain, alongside the existing Swift and Sico paths. Approximate raw 4-bit weights alone at 175 MB for Minico and 2 GB for Dory by parameter count, excluding caches, encoders, activations and quantization overhead. No iOS runtime compatibility implied. Pay for a second pass only when the first decision is ambiguous or stale, and recheck device state.

### Gaps
- No verified iPhone hardware speed, power, GUI success or direct Core AI conversion results in these sources. No evidence they can accept simultaneous screen and voice input.

## What larger models could help with training?

### Takeaway
MOBIUS is especially useful as an architectural reference for one-pass decision scoring. Large visual models are potential teachers on approved nonpersonal examples only.

### Cited Findings
- [MOBIUS-1](https://huggingface.co/vllm-sr/mobius-1), [initial 1.0 weight commit Dec 22 UTC](https://huggingface.co/api/models/vllm-sr/mobius-1/commits/main), [announcement tracked Dec 24](https://newaimodels.org/releases/2026-12), Apache 2.0, about 28.4B including vision. It replaces the language head with a decision readout for choices and probabilities, with optional grounding boxes and tracking. The authors’ 92 ms median per request is on an AMD MI325X.
- [Ling-3.3-flash](https://huggingface.co/inclusionAI/Ling-3.3-flash) is MIT, 560B total and 25B active, 1M context with text, image and video inputs. [Dec 24 UTC upload](https://huggingface.co/inclusionAI/Ling-3.3-flash/commits/main), [Dec 25 announcement per tracker](https://newaimodels.org/releases/2026-12). Even 4-bit raw weights imply ~280 GB for all experts.
- [Kimi K3.2 Flash](https://www.kimi.ai/blog/kimi-k3-2-flash), [Dec 22 per tracker](https://followmodels.com/en/latest), announced text, image and video understanding and a 1M context. Its announcement explicitly listed API access and downloadable weights as future releases. Do not count this as a confirmed open checkpoint for the week.

### Inferences
- Prioritize a small per-control scorer plus no-action, scroll, ask and done classes over generating full sentences and JSON for every tap. Distinguish multiple identical labels, revalidate predictions before action and keep consent external. Compare against existing control-only selection for latency and wrong-action rate.

### Gaps
- Public repository upload dates can precede availability. Dates from trackers are secondary. None of these results establishes iPhone speed or validates use of provider outputs for training.
