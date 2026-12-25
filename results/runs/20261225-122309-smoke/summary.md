# Results

Run `20261225-122309-smoke`. 2 pages by one writer, original photos only, unless a column says otherwise.

**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has 10 marks. Lower is better. A missing mark costs the question's full marks. The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.

| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct | Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks | s per page, direct | USD per 1,000 pages, direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma-4-31b | 0.00 | 0.00 | 0.00 | 0.50 | 12/12 | 0 / 0 | 0.0% | 0.02 | 100.0% | 9.05 | 7.721 |
| gemma-4-e4b | 1.00 | 2.00 | 0.00 | 1.00 | 11/12 | 0 / 2 | 0.0% | 0.27 | 100.0% | 5.08 | 1.936 |
| inkling-2-mini | 1.00 | 1.00 | 1.00 | 0.50 | 10/12 | 0 / 2 | 0.0% | 0.30 | 100.0% | 2.96 | 1.950 |
| qwen3.6-35b-fp8 | 1.00 | 1.00 | 1.00 | 2.00 | 10/12 | 1 / 1 | 16.7% | 0.11 | 100.0% | 2.25 | 1.485 |
| qwen3.8-27b-fp8 | 1.00 | 1.00 | 1.00 | 2.00 | 10/12 | 1 / 1 | 16.7% | 0.13 | 100.0% | 8.91 | 5.872 |
| qwen3.5-9b | 1.50 | 1.00 | 2.00 | 3.00 | 10/12 | 2 / 1 | 16.7% | 0.20 | 100.0% | 7.88 | 5.187 |

## Same model, both ways: accept only when they agree

| Model | Sent to a teacher | Accuracy when both agree |
| --- | --- | --- |
| gemma-4-31b | 8.3% | 100.0% |
| gemma-4-e4b | 16.7% | 100.0% |
| inkling-2-mini | 8.3% | 90.9% |
| qwen3.6-35b-fp8 | 16.7% | 90.0% |
| qwen3.8-27b-fp8 | 33.3% | 87.5% |
| qwen3.5-9b | 33.3% | 87.5% |

## Photo quality (mark error, direct)

| Model | Original | Tilted | Dim and blurred |
| --- | --- | --- | --- |
| gemma-4-31b | 0.00 | n/a | n/a |
| gemma-4-e4b | 1.00 | n/a | n/a |
| inkling-2-mini | 1.00 | n/a | n/a |
| qwen3.6-35b-fp8 | 1.00 | n/a | n/a |
| qwen3.8-27b-fp8 | 1.00 | n/a | n/a |
| qwen3.5-9b | 1.50 | n/a | n/a |

## Did not run

- qwen3-vl-8b: RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {}
