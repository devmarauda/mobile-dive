# GUI and vision models

## Which weights appeared December 21–27 2026?

### Takeaway
The most relevant small model artifact is a new Mac conversion with an additional verifier. The clearest new dedicated checkpoint is much too large for Dive. All dates below are weight commit dates in UTC, which can differ from public announcement dates.

### Cited Findings
- Dec 27 at 02:37 UTC, Avinash Puppala added a 519 MB Core ML port of SmolVLM-256M-GUI-Grounding with a new LoRA check function. Its main function predicts a percentage point from a screenshot and instruction. The second examines two magnified views and asks whether it found the intended control. 512-square tiles yield 256 features each. [Weights history](https://huggingface.co/avinash2468/SmolVLM-256M-GUI-Grounding-CoreML/commits/main) and [model card with Swift links](https://huggingface.co/avinash2468/SmolVLM-256M-GUI-Grounding-CoreML).
- The trainable BF16 weights (~0.5 GB) date to Nov 12. On Dec 27 the author changed their license from CC BY-NC to Apache 2.0. Check individual training datasets separately. [Original model](https://huggingface.co/avinash2468/SmolVLM-256M-GUI-Grounding) and [license history](https://huggingface.co/avinash2468/SmolVLM-256M-GUI-Grounding/commits/main).
- Dec 22 15:33 UTC (Dec 23 Melbourne) Kingsware added KV-Ground-V2, a new 27B Apache 2.0 Qwen3.8-27B fine-tune for localizing controls on high-resolution professional desktop screens. [Weights](https://huggingface.co/kingsware-ai/KV-Ground-V2/commits/main) and [model card](https://huggingface.co/kingsware-ai/KV-Ground-V2).
- Dec 26 23:53 UTC (Dec 27 Melbourne) KamilPyc added a community Gemma 4 E4B Core AI build. No additional training. The 4 GB package omits audio, puts images on GPU and text on Neural Engine, and includes speculative decoding. The author reports 35 tokens/s writing and 3 GB held by Neural Engine alone on M4 Pro with 48 GB. [Card](https://huggingface.co/KamilPyc/gemma-4-E4B-it-coreai) and [history](https://huggingface.co/KamilPyc/gemma-4-E4B-it-coreai/commits/main).
- Dec 21 15:38 UTC (Dec 22 Melbourne), a community 5.7 GB INT8 Sico-GUI-4B LiteRT conversion appeared. Tested Linux and M4 Max. [Card](https://huggingface.co/mlboydaisuke/Sico-GUI-4B-LiteRT) and [history](https://huggingface.co/mlboydaisuke/Sico-GUI-4B-LiteRT/commits/main).

### Inferences
- KV-Ground-V2 would require about 13.5 GB for weights alone at nominal 4-bit precision. Use only as a possible offline labeling comparison after testing transfer to iPhone layouts.

### Gaps
- Searched web releases and screened three pages of Hugging Face image-text-to-text metadata by model name, date and selected model cards. This cannot catch private releases, incorrectly tagged models or all older repos with new checkpoints. No verified iPhone performance for these artifacts.

## How would we test a fast pointer?

### Takeaway
Keep the planner. Benchmark SmolVLM for localization and rejection only.

### Cited Findings
- Mac M4 Pro, macOS 27, only machine tested. Median pointing time 0.83 s plus 0.27 s for a second look, peak footprint 0.7 GB, first preparation 10–15 s. Prior-exposure samples ranged from 97/120 on ScreenSpot-v2 desktop to 16/90 on ScreenSpot-Pro macOS. A missing target still yields a point and controls under 20 pixels are frequently missed. [Core ML card](https://huggingface.co/avinash2468/SmolVLM-256M-GUI-Grounding-CoreML).
- Microsoft's Sico-GUI-0.8B weights appeared Dec 4, outside this week. Its MIT card reports AndroidWorld three-run averages of 29.0% task success for 0.8B and 54.3% for 4B. Sico chooses a structured action, extending beyond grounding. [History](https://huggingface.co/microsoft/Sico-GUI-0.8B/commits/main) and [card](https://huggingface.co/microsoft/Sico-GUI-0.8B).

### Inferences
- Hold the prompt, task planner, screens, device and safety checks fixed. Compare 0.8B, 4B and 256M with and without verification. Include absent targets, near duplicates, small icons and stale views. Score hit inside target box, false acceptance on absent targets, p50/p95 warm latency, cold load, peak app memory and full task success separately. Convert percent coordinates to Dive thousandths after reversing any crop transform. Keep explicit permission checks independent of predicted confidence.

### Gaps
- No independent iOS test or proof that the compiled macOS files load on iOS. Re-export from original weights may be necessary. No checked standalone training weights for the second-look adapter.
