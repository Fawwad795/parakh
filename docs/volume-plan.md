# How to grade 10,000 quizzes

**Recommendation:** Gemma-4-31B grades every page both ways, on 10 GPUs at once. A teacher checks the questions where the two ways disagree, plus a small random sample. We estimate **about 73 minutes and 37 USD** of GPU cost for 10,000 pages.

Everything under "Measured" comes from our own runs on 25 December 2026. Everything under "Estimated" is worked out from those numbers. We have not graded 10,000 pages.

## The design

```mermaid
flowchart LR
    U[10,000 photos] --> B[40 batches<br/>of 250 pages]
    B --> G[10 GPUs<br/>each page graded both ways]
    G --> S[Save each batch<br/>when it finishes]
    S --> T{Do both<br/>marks agree?}
    T -- yes --> A[Accept the mark]
    T -- no --> H[Teacher checks<br/>that question]
    A -- random sample --> H
```

1. **Large batches.** In batches of 125 pages, one GPU graded 1.9 times faster than in our small benchmark.
2. **Many GPUs.** Ten GPUs finish about nine times sooner than one, for almost the same money, because the total work does not change.
3. **Both ways.** With the key, the model gives marks. Without the key, it copies the answers and they are marked from the copy. This costs about 1.7 times as much, and it is how we find the marks that need a teacher.

## Measured

| What | Value | Source |
| --- | --- | --- |
| Speed with the key, one A100 80 GB | 0.426 pages per second | [speed test](../results/volume-20261225-125426-gemma-4-31b-500.json), 500 pages on 4 GPUs |
| Time to load the model | 216.6 s | Same |
| Start-up before loading | 57.1 s and 0.027 USD per GPU | Speed test and [Modal's bill](../results/modal-cost.json) |
| Price with CPU and memory | 0.00085268 USD per second | [timing.json](../results/runs/20261225-123509/timing.json) |
| Work for both ways, against the key only | 1.749 times | Same, from the small benchmark |
| Questions where both ways disagreed | 1 of 12 | [items.csv](../results/runs/20261225-123509/items.csv), original photos |

The 500 pages were changed copies of our own two photos. They measure speed, not accuracy.

## Estimated

For $N$ pages on $c$ GPUs, with start-up $S$, load time $L$, $r$ pages per second, work factor $k$, price $p$ per second and start-up cost $s$:

$$T = S + L + \frac{N k}{c\,r} \qquad C = c\,\big((T - S)\,p + s\big)$$

| GPUs | Key only: time | Key only: cost | Both ways: time | Both ways: cost |
| --- | --- | --- | --- | --- |
| 1 | 6 h 36 min | 20.23 USD | 11 h 29 min | 35.22 USD |
| 5 | 1 h 23 min | 21.07 USD | 2 h 21 min | 36.07 USD |
| 10 | 44 min | 22.13 USD | **1 h 13 min** | **37.13 USD** |

`python -m parakh.plan` rebuilds these numbers into [volume-plan.json](../results/volume-plan.json).

**The weakest number here** is the work factor for both ways. The speed test ran only with the key, so the extra time for the second way comes from the small benchmark.

## How much a teacher checks

10,000 pages hold 60,000 questions. If both ways disagree as often as in our benchmark, a teacher checks about **5,000 questions**. That rests on 1 disagreement in 12 questions, so the 95% range is very wide: about 900 to 21,000.

Agreement is not proof. Over all three photo versions, Gemma's two ways agreed on 33 of 36 questions, and 1 of those 33 marks was still wrong. So a teacher also checks a random sample of the accepted marks. If the sample shows too many errors, the accepted marks are not released.

## Before the full run

1. **A pilot of 100 real pages** from many pupils, marked by a teacher first. We estimate 11 minutes and 0.56 USD on one GPU. It gives a real error rate and a real disagreement rate.
2. **A yes to the cost.** 37 USD is far above the 5 USD cap in `configs/run.yaml`.

## Failures and retries

| What goes wrong | What happens |
| --- | --- |
| A GPU stops in the middle | Each batch is saved when it finishes, so only one batch runs again. That is about 22 minutes and 1.09 USD at most |
| A batch fails twice | It is set aside and reported. The other batches carry on |
| An answer is cut off or unreadable | That page runs once more. If it fails again, a teacher marks it |
| A photo is too dark, tilted or missing a corner | It goes to a teacher, or is photographed again |
| The same page is sent twice | Each page has its own id, so it is graded and counted once |

**Not built yet.** Today's code runs batches side by side and measures them. It does not save each batch as it finishes, retry, or keep a list for the teacher.

## Privacy of pupils' work

- Replace names with page ids and cover the name and registration boxes **before** upload. We did this for our own page.
- Remove the location data that phones store in photos.
- The models are open and run in our own Modal account, so no page goes to a model company. Modal still processes the photos, so the school has to agree to that.
- Keep photos in private storage, delete them after an agreed time, and never put real pupils' work in this repo.
- A teacher owns the final mark, and a pupil can ask for it to be checked.

## When this design would change

| If | Then |
| --- | --- |
| The pilot sends too many questions to teachers | Make the marking scheme clearer first. Our two best models read the same working and disagreed on what earns a mark |
| Cost matters more than accuracy | Speed test Inkling-2-Mini. In the small benchmark it cost 1.20 USD per 1,000 pages against 3.74 for Gemma-4-31B, passed no wrong answers, and had a mark error of 1.0 |
| There is no hurry | Use one GPU overnight. It saves about 2 USD |
| The quizzes hold only short answers | Test copying alone, with rules for the marks |

**What could make it faster, not tested.** Gemma-4-31B leaves room for about 19,000 tokens of text and image at once on each GPU ([engine log](../results/volume-20261225-125426-engine-log.txt)), which is about 9 of our pages. A compressed version would fit more pages. Preparing photos on other machines would help little, because the model itself took about 93% of the working time.

## Next step: real handwriting from many people

**Not done.** Our result rests on two pages by one writer. We checked these datasets on 25 December 2026 and ran none of them.

| Dataset | What it holds | Licence | Marks |
| --- | --- | --- | --- |
| [NUST-UHWR](https://zenodo.org/records/21674269), version 1.0 | 10,605 handwritten Urdu lines by about 1,000 people | CC BY 4.0 | No, transcripts only |
| [Urdu Handwritten Text Dataset](https://data.mendeley.com/datasets/bg2sctsysf/1) | Images of a set text written by many people | CC BY 4.0 | No |
| [FERMAT](https://huggingface.co/datasets/ai4bharat/FERMAT) | Handwritten maths solutions with deliberate errors. Needs a Hugging Face login, so we have not seen the files | CC BY 4.0 | Error labels, to check |
| [Student exam papers](https://data.mendeley.com/datasets/sf3kvjwknt/1), version 1 | 50 answer sheets in Data Science, with a key and marks | CC BY 4.0 | Yes |
| [DrawEduMath](https://huggingface.co/datasets/allenai/DrawEduMath) | Pupils' handwritten maths with teachers' descriptions | CC BY-NC 4.0 | No |
| [ScratchMath](https://huggingface.co/datasets/songdj/ScratchMath) | Pupils' handwritten maths with error types, in Chinese | CC BY-NC-SA 4.0 | Error types only |

**Our picks**

- **Urdu: NUST-UHWR.** It has the most writers we found, an open licence, and a test part of 1,061 lines. It can only show how well a model reads, not how well it grades.
- **Maths: FERMAT,** if its files match its description. It is about mistakes in handwritten maths, which is our hardest problem, and its licence allows commercial use.

We found no open set of handwritten Urdu answers with marks. That is why the pilot with a real teacher matters most.
