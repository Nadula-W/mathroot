# generator.py - Indices and Logarithms adapter

**Source:** [backend/app/topics/development/indices_logs/generator.py](../../../../../../backend/app/topics/development/indices_logs/generator.py)

`generate_question(difficulty)` validates the difficulty, uses manual mode
directly when configured, or otherwise tries topic-owned Ollama generation.
Any provider, schema or mathematics failure falls back to
`manual.generate_question()`.

`IndicesLogsTopic` implements the shared topic interface:

- `topic_id` is `indices_logs`;
- `misconception_definitions` contains the stable evidence codes;
- `generate_question()` returns a validated `InternalQuestion`;
- `feedback()` and `teaching_recommendation()` use manual deterministic text;
- `answer_feedback_provider()` supplies grounded Ollama feedback;
- `presentation_text()` currently declines unreviewed Sinhala text;
- `translation_provider()` is disabled until reviewed Sinhala templates exist;
- `validate_translation()` safely rejects dynamic translations.

The adapter keeps the canonical English question and option IDs unchanged.
Sinhala metadata can be added later without changing the saved key or grade.
