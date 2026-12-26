# Sadeepa — Indices and Logarithms

The `indices_logs` topic provides nine validated
question families:

- **Easy:** product law, converting index form to logarithmic form, converting
  logarithmic form to index form, and evaluating a whole-number logarithm.
- **Medium:** quotient law, sums of logarithms, and differences of logarithms.
- **Hard:** powers of powers and the logarithm power law.

The manual generator builds questions dynamically, validates the answer key
and each misconception-labelled distractor, and remains available whenever
Ollama is disabled or unavailable. The topic uses the existing
`InternalQuestion` contract; no new grading or database contracts are
introduced.

## Reviewed Sinhala wording

The topic adapter provides reviewed Sinhala templates for:

- all nine question statement families;
- worked explanations;
- correct and incorrect answer feedback;
- all misconception feedback prefixes;
- all teaching recommendations.

The formulas, numbers and mathematical notation remain in their canonical
form. Unknown or unvalidated text stays in English. The topic does not enable
dynamic translation yet; `TopicTranslationProvider` exists for provider work,
but the shared presentation hook uses only exact reviewed templates.

## Ollama and deterministic grading

Set these values in the ignored `backend/.env` or the backend process
environment. Ollama is optional; manual generation and feedback remain usable
without it.

```dotenv
MATHROOT_INDICES_LOGS_MODE=auto
MATHROOT_INDICES_LOGS_PROVIDER=ollama
MATHROOT_INDICES_LOGS_MODEL=your-installed-model
MATHROOT_INDICES_LOGS_BASE_URL=http://127.0.0.1:11434
MATHROOT_INDICES_LOGS_TIMEOUT_SECONDS=4
```

`MATHROOT_INDICES_LOGS_MODE=manual` skips topic-owned Ollama calls. The provider
accepts an empty provider name or `ollama`; unsupported provider names and
missing models cause a safe manual fallback. The timeout is bounded to 0.1–15
seconds. Do not put keys or backend environment values in frontend settings.

On answer submission, Python has already determined correctness by comparing
the selected option ID with the validated key. Ollama receives only question
content, the verified result and approved explanations/guidance; it selects
among those choices and cannot change the grade or invent a misconception.
Invalid output, network errors, low confidence or disagreement use the
deterministic feedback path. The shared `MATHROOT_ANSWER_VERIFIER=manual`
setting disables AI feedback for every topic.

## Registration and shared integration

Registration in `app/topics/__init__.py`, shared API routes, frontend pages,
and Supabase persistence are intentionally left to the maintainer. This topic
does not modify those shared surfaces.

## Checks

From `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_indices_logs.py tests/test_indices_logs_ai.py tests/test_assessments.py -q -p no:cacheprovider
```

The tests cover all nine laws, 100+ generated variants per level, incorrect
keys and labels, hostile/unreadable mathematical strings, Sinhala templates,
AI response validation and grounded fallback. They use mocked providers and
an in-memory database adapter where shared assessment tests are used; they do
not require live Ollama or Supabase.

## Latest verification

- Indices and Logarithms topic suite: `124 passed`.
- Earlier full-backend verification: `383 passed`.
- Frontend typecheck and i18n suite pass.

The result is based on the topic tests, shared assessment tests and frontend
checks available in this branch. Live Supabase and Ollama smoke testing is
still required outside the automated suite.
