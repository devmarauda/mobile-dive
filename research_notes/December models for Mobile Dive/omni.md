# Native omni and speech releases

## Which audio and visual models are genuinely new this week?

### Takeaway
Prioritize NEO-Omni-2B for architectural investigation and CullPen for a small ablation. Both produce text. Neither establishes an iPhone speed record. Dates below refer to checkpoint commits converted to Melbourne AEDT, not upload page creation or publicity. HF API metadata was read directly. These are public upload dates, not proof of first public access.

### Cited Findings
- **Dec 27 at 20:11 AEDT**. BeierLab published [NEO-Omni-2B weights](https://huggingface.co/nn-wang/Neo-Omni-v1-1226-2B/commits/main) and [9B weights](https://huggingface.co/nn-wang/Neo-Omni-v1-1226-9B/commits/main). Both listed public and ungated. Model names include 1226 but both release commits are Dec 27 UTC. The 2B model actually stores 2,914,883,456 BF16 parameters in 5,829,926,094 bytes [HF metadata](https://huggingface.co/api/models/nn-wang/Neo-Omni-v1-1226-2B). Theoretical flat 4-bit weight floor 1.457 GB decimal before any quantization overhead, activations, cache, app or iOS. This is arithmetic, no tested 4-bit port.
- [BeierLab project](https://github.com/BeierLab/NEO-Omni) describes a single backbone using lightweight projections for audio, pixels, text, and aligned timing for audio and video. Training took an estimated 80.81 billion additional tokens. Its [2B card](https://huggingface.co/nn-wang/Neo-Omni-v1-1226-2B) specifies CUDA BF16 and text generation. Its 56.26 aggregate is an average of 11 audio and audiovisual benchmark scores. None establishes GUI action accuracy. No explicit weight license found on that card or in the weight repository's listed files [metadata](https://huggingface.co/api/models/nn-wang/Neo-Omni-v1-1226-2B). Confirm licensing before training for redistribution.
- **Dec 24 AEDT** (Dec 23 22:35 UTC). [CullPen/Qwen3.5-2B-Audio commits](https://huggingface.co/CullPen/Qwen3.5-2B-Audio/commits/main). Independent experiment with English FastConformer speech probabilities projected into the Qwen visual language decoder. No intermediate transcript string. [Card](https://huggingface.co/CullPen/Qwen3.5-2B-Audio) reports 14/17 small repeated-clip checks and warns about hallucinations in silence. Custom Transformers code, text output. [Component notices](https://huggingface.co/CullPen/Qwen3.5-2B-Audio/blob/main/NOTICE) list Apache 2.0 and CC BY 4.0. [Metadata](https://huggingface.co/api/models/CullPen/Qwen3.5-2B-Audio) shows 2.34B stored elements, 4.93 GB checkpoint and theoretical 1.17 GB at 4 bits.
- [Liquid AI LFM3](https://www.liquid.ai/blog/lfm3) is dated Oct 27, outside this week. [SherryOmni](https://huggingface.co/valendra/sherryomni-1.0) is a voice-in voice-out system built on Qwen4-35B-A3B, substantially larger, with [BF16 uploads](https://huggingface.co/valendra/sherryomni-1.0/commits/main) beginning Dec 24. Neither is a new small screen operator this week.

### Inferences
- Test one screen plus a short spoken instruction against the exact same screen plus a transcript. Collect first validated action latency, peak memory, tap correctness, false activation on silence and after repeated commands. Preserve native speech synthesis. A shared backbone can still have expensive prefill, so compare to local speech plus Dive's existing shortcut and vision paths.

### Gaps
- No matched iPhone run, mobile quantization result or verified GUI benchmark for the two compact omni candidates. No evidence either speaks responses directly. No NEO deployment rights verified.

## What speech-only releases are useful controls?

### Takeaway
Run a silence and background-sound test before attempting a large speech fusion training run.

### Cited Findings
- Dec 25 AEDT release followed by Dec 26 weight upload [hynt history](https://huggingface.co/hynt/Qwen3-ASR-Enhanced-0.6B/commits/main). [Apache-2.0 tagged 30-language Qwen3-ASR fine-tune](https://huggingface.co/hynt/Qwen3-ASR-Enhanced-0.6B) reports invented transcripts on non-speech falling from 43.09% to 1.45% against the base model on its own evaluation. Environmental sounds passing voice activity detection still yielded 12.50%. These are ASR errors, not action rates. [HF metadata](https://huggingface.co/api/models/hynt/Qwen3-ASR-Enhanced-0.6B) shows 782M BF16 parameters.
- Dec 22 AEDT (Dec 21 UTC) [SraVaani-1.5 CoreML upload](https://huggingface.co/typealias/SraVaani-1.5-CoreML/commits/main). New conversion, no new foundation model. [MIT package](https://huggingface.co/typealias/SraVaani-1.5-CoreML) for Indic speech and mixed English reports median 15.02 ms processing on 243 clips of 1–5 seconds on an M4 Pro Mac, and 59.631% actual WER on 426 human-transcribed clips. Useful deployment technique only.
- [dots.scribe-mini](https://huggingface.co/dots-studio/dots.scribe-mini) was [released Dec 23](https://huggingface.co/dots-studio/dots.scribe-mini/commits/main), an Apache 2.0-tagged Qwen3-ASR 1.7B derivative for bilingual Chinese and English speaker-aware transcription, a different workload from short commands.

### Inferences
- Score false proposed actions separately from false transcripts. No spoken transcript alone should authorize a sensitive action.

### Gaps
- No evidence these improve short English iPhone tasks end to end. All benchmarks here are author reported.
