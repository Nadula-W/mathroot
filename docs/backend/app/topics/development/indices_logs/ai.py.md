# ai.py - Indices and Logarithms AI provider

**Source:** [backend/app/topics/development/indices_logs/ai.py](../../../../../../backend/app/topics/development/indices_logs/ai.py)

This module uses the topic-owned `MATHROOT_INDICES_LOGS_*` environment prefix.
It provides:

- bounded Ollama question generation;
- bounded, structured answer-feedback selection;
- optional masked-prose translation support;
- safe errors that trigger the manual fallback.

`configuration()` validates the timeout with `setting()` and returns defaults
for missing or invalid values. The provider supports an empty provider name or
`ollama`; unsupported providers and missing models raise before a network call.
Manual mode skips topic-owned AI calls.

`generate_question()` asks Ollama to generate only the four options for a
fixed law and set of numbers. The statement, source expression and worked
explanation remain in Python, and `manual.validate_question()` independently
checks the result.

`analyze_answer()` sends only the mathematical context and approved
explanation/guidance arrays to Ollama. A `FeedbackSelection` response chooses
array indices instead of creating new prose. The shared verifier requires the
selected grade and misconception to agree with deterministic evidence and
requires selected text to belong to the approved arrays.

`TopicTranslationProvider` is implemented but not enabled by the topic adapter
because Indices and Logarithms has not yet added group-reviewed Sinhala
templates. `presentation_text()` and `validate_translation()` therefore keep
current topic text in English until reviewed translations are supplied.

## Viva explanation

"The Indices and Logarithms provider only proposes structured options or
feedback choices. Python fixes the question, validates the mathematics and
grades the answer. Ollama cannot create a new answer key or change the grade."
