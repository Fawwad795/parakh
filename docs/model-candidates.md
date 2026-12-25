# Candidate models

The leads we started from for issue 1. **Decided since: we run eight models, seven together and Muse-Glimmer-1.5-30B on its own.** The final list and its reasons are in [model-choice.md](model-choice.md).

Checked on 25 December 2026. Downloads are Hugging Face's figure for the last 30 days.

To be a candidate, a model had to be open to download, take images, carry a licence that allows commercial use, load in vLLM 0.35.0, and fit on one GPU.

| Model | Why it is a candidate | Released | Downloads | Outcome |
| --- | --- | --- | --- | --- |
| Muse-Glimmer-1.5-30B | First on Hugging Face's trending list for image models | 10 Dec 2026 | 54,301 | Eighth run, on its own |
| Inkling-2-Mini | On the trending list, and small for its class | 17 Nov 2026 | 539,187 | Main run |
| Qwen3.8-27B (FP8) | Newest Qwen that vLLM 0.35.0 loads | Aug 2026 | 2,769,787 | Main run |
| Gemma-4-31B | Largest Gemma 4 | Mar 2026 | 4,571,829 | Main run |
| Qwen3.5-9B | Widely used mid-size model | Feb 2026 | 3,077,556 | Main run |
| Qwen3-VL-8B | Baseline: the best open VLM ranked in a handwritten Urdu study | Oct 2025 | 2,556,044 | Main run |
| Gemma-4-E4B | Small model, for cost at volume | Mar 2026 | 3,189,147 | Main run |

Two things changed after a closer check:

- **Muse-Glimmer-1.5-30B** loads in vLLM 0.35.0 but reads images wrongly there, so it needs its own engine build and a separate run.
- **Qwen3.6-35B-A3B (FP8)** took its place in the main run, because it did best of the open general models on handwritten Arabic-script essays.

Popularity is a reason to test a model. It does not show that the model reads Urdu well, which is what our run measures.

## Not in the candidate list

- **Qwen4-35B-A3B** (3 Dec 2026, on the trending list): its architecture is not in the vLLM 0.35.0 registry, the newest release on PyPI when checked. It has its own engine build, so it is an optional extra run if time allows.
- **DeepSeek-V4.1-Flash, NemoChonk, Hy4.1-flash**: also trending, but not tested for this demo.

## What to expect

arXiv 2611.01635 tested 2,465 images of handwritten Urdu lines. Lower CER is better.

| Model | CER |
| --- | --- |
| Gemini 3.5 Flash-Lite (closed) | 0.172 |
| Claude Sonnet 5 (closed) | 0.266 |
| Qwen3-VL-8B (open) | 0.486 |
| Qwen2.5-VL-7B (open) | 0.646 |

So open models may struggle with the Urdu quiz. That study used other images and did not grade quizzes, so its numbers never go in our results table.
