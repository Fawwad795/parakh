# Model choice

Which open models we benchmark, and why. Approved by Fawwad on 25 December 2026: seven models in the main run, and Muse-Glimmer-1.5-30B as a separate eighth run.

Sources were read on 25 December 2026. Scores on this page were published by other people on other data. They helped to pick models and never go in our results table.

## The list

| Model | Role | GPU | Worst case per run |
| --- | --- | --- | --- |
| [Qwen3.6-35B-A3B-FP8](https://huggingface.co/Qwen/Qwen3.6-35B-A3B-FP8) | Best open general model on handwritten Arabic-script school essays | L40S | $0.72 |
| [Gemma-4-31B](https://huggingface.co/google/gemma-4-31B-it) | Third on the same test, and rarely corrects wrong answers | A100 80 GB | $0.94 |
| [Qwen3.8-27B-FP8](https://huggingface.co/Qwen/Qwen3.8-27B-FP8) | Newest Apache-2.0 Qwen that our engine loads and one GPU holds | L40S | $0.72 |
| [Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) | A third vendor, with a strong document score | L40S | $0.72 |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | Mid-size, and close to the large models on handwritten Arabic | L40S | $0.72 |
| [Qwen3-VL-8B](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) | Baseline with a published Urdu handwriting score | A10 | $0.42 |
| [Gemma-4-E4B](https://huggingface.co/google/gemma-4-E4B-it) | Small, for cost at volume | A10 | $0.42 |

**All seven: $4.67 at worst, under the $5 cap.** The worst case means that every container runs until its 1,100 second limit. Prices are in [run.yaml](../configs/run.yaml). If Qwen3.6-35B does not fit the L40S, an A100 80 GB makes the total $4.89.

## Checks

| Check | How | Result |
| --- | --- | --- |
| Open weights, no access request | Hugging Face API | All seven |
| Licence allows commercial use | Licence on the model page | Apache-2.0 on all seven. Inkling-2-Mini also links an [acceptable use policy](https://thinkingmachines.ai/model-acceptable-use-policy/), to read before any real use in schools |
| Takes images | Vision settings in `config.json` | All seven |
| Engine support | [vLLM 0.35.0](https://github.com/vllm-project/vllm/releases/tag/v0.35.0) source code and the official recipes, not only the list of model names | All seven, with one condition below |
| Fits one GPU | Weights against GPU memory | All seven. Tightest: Qwen3-VL-8B on the A10 and Qwen3.6-35B on the L40S |
| Reads our page and prompt | Each model's own image and text processor, on a laptop CPU, with our two photos and the final prompts | All seven. The prompt is 1,388 to 2,719 tokens. With the longest reply we allow, that is at most 4,767 against a limit of 8,192. Urdu text survives unchanged |
| Fixed version | Commit in [models.yaml](../configs/models.yaml) | Newest commit on 25 December |

The smoke run (issue 4) and the full run (issue 5) show whether each model really works on a GPU. In the smoke run, Gemma-4-E4B and Inkling-2-Mini worked. Qwen3-VL-8B did not start on the A10, because our own 92% memory limit left it too little room. We removed that limit for every model.

**Condition for Inkling-2-Mini.** It ignores the `enable_thinking` switch and needs `reasoning_effort: none` instead. It also writes a short header before each reply, which forced JSON would block. The harness now sets both for it in [models.yaml](../configs/models.yaml).

## Evidence

**Handwritten Arabic script.** [arXiv 2611.32211](https://arxiv.org/abs/2611.32211) (ArEssays) tested photos of essays by school students in Egypt. Lower word error rate is better.

| Model | Word error rate |
| --- | --- |
| Qwen3.6-35B-A3B | 54.6% |
| Gemma-4-31B | 60.1% |
| Qwen3.5-9B | 66.2% |
| Qwen3-VL-8B | 92.9% |

This is Arabic, not Urdu in Nastaliq, and even the best model got about half of the words wrong.

**Urdu handwriting.** [arXiv 2611.01635](https://arxiv.org/abs/2611.01635) tested 2,465 images of handwritten Urdu lines. Qwen3-VL-8B was the better of the two open models it ranked, with a character error rate of 0.486. The best closed model had 0.172. The open models ran in 4-bit, which may have lowered their scores. We found no published Urdu handwriting score for the other six, so our own run has to answer that.

**Copying what is really on the page.** [arXiv 2611.38852](https://arxiv.org/abs/2611.38852) (DiploMat) gave models false handwritten equations to copy, and counted how often they changed a digit to make the equation true.

| Model | Plain request | Told to copy mistakes too |
| --- | --- | --- |
| Gemma-4-31B | 3.3% | 1.6% |
| Qwen3.8-27B | 4.6% | 3.0% |
| Qwen3.5-9B | 6.4% | 4.1% |

These are clean images made from pen strokes. On photographed solutions all ten open models did it more often, in 7% to 32% of readings. The paper does not say which model had which rate there.

What this means for us: the models had no answer key in that test. So our read mode, which hides the key, stops a model from copying the key but does not stop this. When both of our modes repair the same wrong answer, they agree and the mistake gets through. Only the comparison with human marks catches it, which is why we report wrong answers passed.

**Grading by rubric.** [arXiv 2611.35608](https://arxiv.org/abs/2611.35608) graded 1,752 handwritten maths exam copies. The open GLM-5.3-Flash agreed well with human graders on geometry (correlation 0.930), but trailed a closed model on all four exams. It is too large for one GPU.

**Documents.** From the makers' own cards: Inkling-2-Mini 92.8% on OmniDocBench v1.6, Qwen3.8-27B 91.1 and Qwen3.5-9B 87.7 on version 1.5.

## Eighth model, run on its own: Muse-Glimmer-1.5-30B

It is first on the [trending list](https://huggingface.co/models?pipeline_tag=image-text-to-text&sort=trending), so we want to know how it does. It runs after the main seven, with the official `vllm/vllm-openai:muse-glimmer-15` image, for $0.94 at worst on an A100 80 GB. If it fails, it stays in the table as failed, with the reason.

It must not run on vLLM 0.35.0, the newest release, and that is why it is not in the main run:

- Support for version 1.5 was [merged on 21 December](https://github.com/vllm-project/vllm/pull/75696), after the 0.35.0 release on 8 December. The [recipe](https://recipes.vllm.ai/meta-models/Muse-Glimmer-1.5-30B) asks for 0.36.0 or newer.
- Version 0.35.0 still loads it, because version 1.0 has the same model name. But it ignores the `use_ij_pos_encoding` setting and swaps height and width in the image positions. The scores would look real and be wrong.
- With its reasoning parser on, [JSON output is ignored without an error](https://github.com/vllm-project/vllm/issues/75779). This bug is still open, so the harness writes the reply header itself and counts any reply that is not JSON as an error.
- The recipe does not list the A100 for this version. The person who reported the JSON bug did run it on one.
- Its card is about agents and coding, and says the model is not intended for people under 18. We found no handwriting result for it.

## If time allows

**Qwen4-35B-A3B** (3 December 2026) also needs its own official image, given in its [recipe](https://recipes.vllm.ai/Qwen/Qwen4-35B-A3B). It keeps about 20 GB in normal memory, so the 24 GiB in `run.yaml` is too little and `models.yaml` gives it 48 GiB. Run alone, its worst case is $1.00.

## Left out

| Model | Reason |
| --- | --- |
| DeepSeek-V4.1-Flash, GLM-5.3-Flash, Hy4.1-flash, Kimi-K3.1-Pro | 328 GB to 1,561 GB of weights, too large for one GPU |
| Qwen3.8-Flash-Next | Too large for one GPU, and its own licence |
| NemoChonk-Nano-95B-A7B | Needs Mistral's own version of vLLM, and has its own licence |
| GLM-4.6V-Flash | Fewest repairs of the ten open models in DiploMat (0.9%), and MIT licence. But it copied true equations less exactly, and we found no Arabic or Urdu score. First spare if a model fails |
| Gemma-4-12B | Between our two Gemma models in size. Second spare |
| urdu-nastaliq-ocr-qwen3vl-2b | A small model tuned for Urdu handwriting. It can only copy text, not grade, and needs its parts merged first. Worth a later test |
| InternVL3.5-8B | Wrote fluent Urdu unrelated to the page in arXiv 2611.01635 (4-bit) |
| MiniCPM-V-4.5 | Unstable on a handful of Urdu images in arXiv 2611.01635 (4-bit) |
