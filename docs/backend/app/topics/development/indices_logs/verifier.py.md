# verifier.py - Indices and Logarithms independent verification

**Source:** [backend/app/topics/development/indices_logs/verifier.py](../../../../../../backend/app/topics/development/indices_logs/verifier.py)

`verify_answer()` first calls `manual.verify_answer()` to validate the saved
question and compare its option ID with the hidden key. It then passes the
question and the topic adapter to the shared verification service.

The shared service:

- grades by the deterministic option-ID key;
- checks supported misconception evidence;
- optionally obtains grounded Ollama feedback;
- rejects ungrounded or contradictory provider output;
- falls back to manual feedback on provider failure.

It does not duplicate grading or fallback logic.
