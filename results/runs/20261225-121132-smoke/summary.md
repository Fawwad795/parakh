# Results

Run `20261225-121132-smoke`. 2 pages by one writer, original photos only, unless a column says otherwise.

**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has 10 marks. Lower is better. A missing mark costs the question's full marks. The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.

| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct | Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks | s per page, direct | USD per 1,000 pages, direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| inkling-2-mini | 0.50 | 1.00 | 0.00 | 1.50 | 11/12 | 0 / 1 | 0.0% | 0.34 | 100.0% | 7.07 | 4.654 |
| gemma-4-e4b | 1.00 | 1.00 | 1.00 | 1.50 | 10/12 | 0 / 2 | 0.0% | 0.27 | 100.0% | 6.39 | 2.433 |

## Same model, both ways: accept only when they agree

| Model | Sent to a teacher | Accuracy when both agree |
| --- | --- | --- |
| inkling-2-mini | 25.0% | 100.0% |
| gemma-4-e4b | 8.3% | 81.8% |

## Photo quality (mark error, direct)

| Model | Original | Tilted | Dim and blurred |
| --- | --- | --- | --- |
| inkling-2-mini | 0.50 | n/a | n/a |
| gemma-4-e4b | 1.00 | n/a | n/a |

## Did not run

- qwen3-vl-8b: RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {}
