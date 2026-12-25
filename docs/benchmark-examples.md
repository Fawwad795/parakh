# Examples from the benchmark

What the two best models got right and wrong, read from their raw outputs. The marks are out of the question's maximum. The runs are `results/runs/20261225-123509` (Gemma-4-31B) and `results/runs/20261225-123513` (Muse-Glimmer-1.5-30B).

Each model saw two pages by one writer, in three photo versions. These are examples, not proof of how often something happens.

## 1. A model repairs the student's mistake

Urdu question 2 asks for the year of the Lahore Resolution. The student wrote ۱۹۴۷. The right answer is ۱۹۴۰.

| Model | With the key | Copying without the key |
| --- | --- | --- |
| Gemma-4-31B | Read ۱۹۴۷ in all three photos, 0 marks, correct | Wrote ۱۹۴۰ in two of three, so the rule gave 1 mark |
| Muse-Glimmer-1.5-30B | Read ۱۹۴۷ in all three, 0 marks, correct | Read 1947 in all three, 0 marks, correct |

The key was hidden when Gemma made this mistake, so it did not copy the answer from us. Its two ways of grading disagreed, which is the signal that sends a question to a teacher.

## 2. A repair inside the working

In maths question 6 the student wrote `w(w + 8) - 5(w + 5) = 0`. The second bracket should be `(w + 8)`. On the tilted photo, Gemma-4-31B copied it as `5(w + 8)`, both with and without the key. The mark did not change, but its copy hides a real slip.

## 3. Same reading, different judgement

The student found the perimeter with `2(5) + 2(5 + 3) = 10 + 16 = 13 m`. The scheme gives 1 mark for a length of 8 m and 1 mark for a perimeter of 26 m. The human gave 1 of these 2 marks.

| Model | Mark for the whole question (human: 4 of 5) | Reason it gave |
| --- | --- | --- |
| Gemma-4-31B | 4 | "Part (c) correctly identifies length as 8m but makes a calculation error in the final sum" |
| Muse-Glimmer-1.5-30B | 3 | "length 8 m implied but perimeter calculation wrong" |

Both models read the working correctly. They disagree on whether `5 + 3` counts as finding the length. A clearer marking scheme would help more here than a better model.

## 4. A worse photo costs marks

- **Dim and blurred:** Gemma-4-31B read `(w - 5)(w + 8)` as `(w + 5)(w + 8)` and gave 3 marks for question 6, not 4.
- **Tilted:** Muse-Glimmer-1.5-30B misspelt دریائے سندھ (the river Indus) as دریائے سزھ and gave 0 marks for a right answer.
