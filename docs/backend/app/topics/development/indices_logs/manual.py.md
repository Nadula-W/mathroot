# manual.py - Indices and Logarithms mathematics

**Source:** [backend/app/topics/development/indices_logs/manual.py](../../../../../../backend/app/topics/development/indices_logs/manual.py)

This module is the mathematical fallback and independent validator.

## Difficulty families

- Easy: product law, index/log conversions and whole-number log values.
- Medium: quotient law, log sums and log differences.
- Hard: powers of powers and the log power law.

`generate_question()` builds a random variant, assigns opaque option IDs,
selects exactly one correct answer and labels justified distractors with stable
misconception codes.

`validate_question()` strictly parses the source expression and option text
without executing user/provider Python. It rejects wrong keys, duplicates,
unsafe numbers, wrong misconception labels and options that do not match their
stated evidence.

`validate_custom_question()` validates a teacher-authored four-option MCQ.
Teacher distractors do not claim a misconception; their correctness is based
on the teacher-selected key.

`verify_answer()` validates the full question and compares the submitted option
ID with the stored key. `feedback()` and `teaching_recommendation()` return
deterministic worked text and teaching actions.
