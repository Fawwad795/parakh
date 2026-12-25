# Results

Run `20261225-122805-smoke`. 2 pages by one writer, original photos only, unless a column says otherwise.

**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has 10 marks. Lower is better. A missing mark costs the question's full marks. The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.

| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct | Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks | s per page, direct | USD per 1,000 pages, direct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| muse-glimmer-1.5-30b | 0.50 | 1.00 | 0.00 | 1.00 | 11/12 | 0 / 1 | 0.0% | 0.03 | 100.0% | 7.28 | 6.203 |

## Same model, both ways: accept only when they agree

| Model | Sent to a teacher | Accuracy when both agree |
| --- | --- | --- |
| muse-glimmer-1.5-30b | 8.3% | 90.9% |

## Photo quality (mark error, direct)

| Model | Original | Tilted | Dim and blurred |
| --- | --- | --- | --- |
| muse-glimmer-1.5-30b | 0.50 | n/a | n/a |
