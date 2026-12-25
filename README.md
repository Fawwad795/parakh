# Parakh <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/parakh-urdu-dark.svg"><img src="docs/img/parakh-urdu-light.svg" alt="پرکھ" height="46" align="right"></picture>

**Parakh** (Urdu: to test, to assess) grades handwritten quizzes with open-source vision-language models, and measures which model does it best.
Internship Task for Elements.AI, due Friday 25 December 2026.

> Every number here comes from a run saved in `results/`.

## The task

1. Take two handwritten quizzes: maths, and Pakistan Studies in Urdu.
2. Photograph them.
3. Grade them with an open-source VLM.
4. Benchmark several open-source VLMs to find the best one.
5. Work out how to grade 10,000 of them efficiently.

## Results

Eight models graded the same two pages, one maths and one Urdu, on 25 December 2026. **Gemma-4-31B had the lowest mark error:** it gave the human mark on all 12 questions.

| Model | Mark error per page | Maths | Urdu | Wrong answers passed | GPU cost per 1,000 pages (USD) |
| --- | --- | --- | --- | --- | --- |
| Gemma-4-31B | 0.0 | 0 | 0 | 0 of 6 | 3.74 |
| Muse-Glimmer-1.5-30B | 0.5 | 1 | 0 | 0 of 6 | 2.90 |
| Qwen3.8-27B (FP8) | 0.5 | 0 | 1 | 1 of 6 | 2.74 |
| Inkling-2-Mini | 1.0 | 1 | 1 | 0 of 6 | 1.20 |
| Qwen3.5-9B | 1.0 | 1 | 1 | 1 of 6 | 1.95 |
| Gemma-4-E4B | 1.5 | 2 | 1 | 0 of 6 | 1.04 |
| Qwen3.6-35B-A3B (FP8) | 1.5 | 1 | 2 | 1 of 6 | 0.89 |
| Qwen3-VL-8B | 3.0 | 3 | 3 | 3 of 6 | 4.98 |

Mark error is out of 10, and lower is better. Costs come from a very small batch. The full table, with read mode and photo quality, is in [summary.md](results/runs/20261225-123509/summary.md). [Examples from the benchmark](docs/benchmark-examples.md) shows what the best two models got right and wrong.

## Grading 10,000 quizzes

We estimate about 73 minutes and 37 USD on 10 GPUs, with every page graded both ways and a teacher checking the disagreements. This is worked out from a speed test on 500 changed copies of our own pages. [The plan](docs/volume-plan.md) has the numbers, the risks and what is not done yet.

## How it works

```mermaid
flowchart LR
    P[Page photos] --> D[Direct mode<br/>model sees the answer key<br/>and gives marks]
    P --> R[Read mode<br/>model copies the answers<br/>and never sees the key]
    R --> K[Rules mark the short answers.<br/>The same model marks its copy<br/>of the long one, without the photo]
    D --> S[Compare with<br/>human marks]
    K --> S
    S --> T{Do both<br/>ways agree?}
    T -- yes --> A[Accept the mark]
    T -- no --> H[Send to a teacher]
```

Each quiz has five short questions worth 1 mark and one long question worth 5, marked with the scheme in `configs/quizzes.yaml`.

Read mode is there because a model that can see the key may "read" the right answer on a page that has a wrong one. A model can also fix a mistake while copying, even without the key, so the prompt tells it to copy mistakes too. Only the human marks can catch a mistake that both ways fix.

## Metrics

**Mark error decides the winner.** It is the gap to the human mark, added up over the questions of a page, in direct mode. Each page has 10 marks. For $P$ pages, with human mark $y_{pq}$ and model mark $\hat{y}_{pq}$ on question $q$:

$$\text{mark error} = \frac{1}{P}\sum_{p=1}^{P}\sum_{q}\lvert \hat{y}_{pq} - y_{pq} \rvert$$

A missing, broken or impossible mark costs the full marks of its question. Gaps are added per question, so one mark too high and one too low do not cancel out. If two models tie, the one that passes fewer wrong answers wins, then the cheaper one.

We also report:

- **Wrong answers passed:** share of answers below full marks that the model marks too high. The most harmful mistake.
- **Marks too high and too low:** which way the model leans.
- **Exact marks:** questions where the model and the human agree fully.
- **CER:** character error rate of the copied Urdu answers, capped at 1.
- **Usable marks:** share of questions where the output could be read and the mark was possible.
- **Speed and cost:** seconds and GPU dollars per page in direct mode.

For 10,000 pages on $c$ containers, with $L$ seconds to load, $r$ pages per second per GPU and $p$ dollars per second:

$$T = L + \frac{10000}{c\,r} \qquad C = p\,c\,T$$

## Run it

```bash
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash
export PYTHONUTF8=1
pip install -e ".[dev]"
pytest -q

# photos go in data/pages as math_1.jpg, urdu_1.jpg ... and human marks in data/truth.csv
modal run modal_app.py::fetch                 # weights, no GPU
modal run modal_app.py::main --models qwen3-vl-8b,gemma-4-e4b --smoke
modal run modal_app.py::main
PARAKH_ENGINE=muse-glimmer-1.5-30b modal run modal_app.py::main --models muse-glimmer-1.5-30b   # needs its own vLLM build
python -m parakh.report results/runs/<run-id> results/runs/<muse-run-id>   # one table for all eight
modal run modal_app.py::volume --model <best> --pages 500 --containers 4
python -m parakh.plan                         # time and cost for 10,000 pages
```

Every run prints its worst-case cost first, and stops if that is above the cap in `configs/run.yaml`.

## Layout

| Path | Holds |
| --- | --- |
| `configs/` | quizzes and keys, models, prices and limits |
| `docs/model-choice.md` | the models we chose and why |
| `docs/benchmark-examples.md` | what the best two models got right and wrong |
| `docs/volume-plan.md` | how to grade 10,000 quizzes |
| `docs/model-candidates.md` | leads for picking the models (issue 1) |
| `data/` | page photos and the human marks |
| `modal_app.py` | GPU runs on Modal with vLLM |
| `src/parakh/` | prompts, image handling, scoring, report |
| `results/` | raw model outputs, tables and charts |

## Limits

- The sample is two pages by one writer, and marks shifted a little between runs. It ranks models for this demo and does not prove how they do in real classrooms.
- The tilted and dim copies test photo quality. They are not extra evidence, so the main table leaves them out.
- The 10,000 page figures are worked out from a measured run on changed copies of the same photos.

## Licence

Code is under the [MIT licence](LICENSE). Model weights keep their own licences.
