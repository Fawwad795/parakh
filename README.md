# parakh

**Parakh** (Urdu: to test, to assess) grades handwritten quizzes with open-source vision-language models, and measures which model does it best.
Demo task for Elements.AI, due Friday 25 December 2026.

> Status: no results yet. Every number here will come from a run saved in `results/`.

## The task

1. Take two handwritten quizzes: maths, and Pakistan Studies in Urdu.
2. Photograph them.
3. Grade them with an open-source VLM.
4. Benchmark several open-source VLMs to find the best one.
5. Work out how to grade 10,000 of them efficiently.

## How it works

```mermaid
flowchart LR
    P[Page photos] --> D[Direct mode<br/>model sees the answer key<br/>and gives marks]
    P --> R[Read mode<br/>model copies the answers<br/>and never sees the key]
    R --> K[Our rules compare<br/>answers with the key]
    D --> S[Compare with<br/>human marks]
    K --> S
    S --> T{Do both<br/>ways agree?}
    T -- yes --> A[Accept the mark]
    T -- no --> H[Send to a teacher]
```

Read mode is there because a model that can see the key may "read" the right answer on a page that has a wrong one.

## Metrics

For $N$ questions with human mark $y_i$ and model mark $\hat{y}_i$:

$$\text{mark accuracy} = \frac{1}{N}\sum_{i=1}^{N}\mathbb{1}[\hat{y}_i = y_i]$$

- **Wrong answers passed:** share of wrong answers that the model marks right. The most harmful mistake.
- **Mean total error:** average gap in marks on a whole page.
- **CER:** character error rate of the copied answers, capped at 1.
- **Speed and cost:** seconds and GPU dollars per page.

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
python -m parakh.report results/runs/<run-id>
modal run modal_app.py::volume --model <best> --pages 500
```

Every run prints its worst-case cost first, and stops if that is above the cap in `configs/run.yaml`.

## Layout

| Path | Holds |
| --- | --- |
| `configs/` | quizzes and keys, models, prices and limits |
| `docs/model-candidates.md` | leads for picking the models (issue 1) |
| `data/` | page photos and the human marks |
| `modal_app.py` | GPU runs on Modal with vLLM |
| `src/parakh/` | prompts, image handling, scoring, report |
| `results/` | raw model outputs, tables and charts |

## Limits

- The sample is a handful of pages by one writer. It ranks models for this demo and does not prove how they do in real classrooms.
- The tilted and dim copies test photo quality. They are not extra evidence, so the main table leaves them out.
- The 10,000 page figures are worked out from a measured run on changed copies of the same photos.

## Licence

Code is under the [MIT licence](LICENSE). Model weights keep their own licences.
