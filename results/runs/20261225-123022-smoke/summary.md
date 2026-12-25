# Results

Run `20261225-123022-smoke`. 2 pages by one writer, original photos only, unless a column says otherwise.

**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has 10 marks. Lower is better. A missing mark costs the question's full marks. The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.

| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct | Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks | s per page, direct | USD per 1,000 pages, direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-vl-8b | 3.00 | 3.00 | 3.00 | 5.50 | 8/12 | 4 / 2 | 50.0% | 1.00 | 75.0% | 5.91 | 3.890 |

## Same model, both ways: accept only when they agree

| Model | Sent to a teacher | Accuracy when both agree |
| --- | --- | --- |
| qwen3-vl-8b | 66.7% | 100.0% |

## Photo quality (mark error, direct)

| Model | Original | Tilted | Dim and blurred |
| --- | --- | --- | --- |
| qwen3-vl-8b | 3.00 | n/a | n/a |
