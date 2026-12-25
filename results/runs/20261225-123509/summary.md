# Results

Run `20261225-123509` and `20261225-123513`. 2 pages by one writer, original photos only, unless a column says otherwise.

**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has 10 marks. Lower is better. A missing mark costs the question's full marks. The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.

| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct | Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks | s per page, direct | USD per 1,000 pages, direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma-4-31b | 0.00 | 0.00 | 0.00 | 0.50 | 12/12 | 0 / 0 | 0.0% | 0.02 | 100.0% | 4.39 | 3.743 |
| muse-glimmer-1.5-30b | 0.50 | 1.00 | 0.00 | 1.00 | 11/12 | 0 / 1 | 0.0% | 0.03 | 100.0% | 3.40 | 2.901 |
| qwen3.8-27b-fp8 | 0.50 | 0.00 | 1.00 | 2.00 | 11/12 | 1 / 0 | 16.7% | 0.13 | 100.0% | 4.16 | 2.740 |
| inkling-2-mini | 1.00 | 1.00 | 1.00 | 1.50 | 10/12 | 0 / 2 | 0.0% | 0.33 | 100.0% | 1.82 | 1.196 |
| qwen3.5-9b | 1.00 | 1.00 | 1.00 | 3.50 | 10/12 | 1 / 1 | 16.7% | 0.21 | 100.0% | 2.96 | 1.946 |
| gemma-4-e4b | 1.50 | 2.00 | 1.00 | 1.00 | 10/12 | 0 / 3 | 0.0% | 0.27 | 100.0% | 2.74 | 1.042 |
| qwen3.6-35b-fp8 | 1.50 | 1.00 | 2.00 | 1.50 | 9/12 | 1 / 2 | 16.7% | 0.13 | 100.0% | 1.36 | 0.895 |
| qwen3-vl-8b | 3.00 | 3.00 | 3.00 | 2.50 | 8/12 | 4 / 2 | 50.0% | 0.32 | 100.0% | 7.57 | 4.983 |

## Same model, both ways: accept only when they agree

| Model | Sent to a teacher | Accuracy when both agree |
| --- | --- | --- |
| gemma-4-31b | 8.3% | 100.0% |
| muse-glimmer-1.5-30b | 8.3% | 90.9% |
| qwen3.8-27b-fp8 | 25.0% | 88.9% |
| inkling-2-mini | 16.7% | 100.0% |
| qwen3.5-9b | 41.7% | 85.7% |
| gemma-4-e4b | 25.0% | 100.0% |
| qwen3.6-35b-fp8 | 0.0% | 75.0% |
| qwen3-vl-8b | 41.7% | 100.0% |

## Photo quality (mark error, direct)

| Model | Original | Tilted | Dim and blurred |
| --- | --- | --- | --- |
| gemma-4-31b | 0.00 | 0.00 | 0.50 |
| muse-glimmer-1.5-30b | 0.50 | 1.00 | 1.00 |
| qwen3.8-27b-fp8 | 0.50 | 0.50 | 1.50 |
| inkling-2-mini | 1.00 | 1.00 | 1.00 |
| qwen3.5-9b | 1.00 | 2.00 | 2.00 |
| gemma-4-e4b | 1.50 | 0.50 | 0.50 |
| qwen3.6-35b-fp8 | 1.50 | 1.00 | 1.50 |
| qwen3-vl-8b | 3.00 | 2.00 | 6.00 |
