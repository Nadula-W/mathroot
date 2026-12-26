# Sadeepa — Indices and Logarithms

The `indices_logs` topic is registered and ready. It provides nine validated
question families:

- **Easy:** product law, converting index form to logarithmic form, converting
  logarithmic form to index form, and evaluating a whole-number logarithm.
- **Medium:** quotient law, sums of logarithms, and differences of logarithms.
- **Hard:** powers of powers and the logarithm power law.

The manual generator builds questions dynamically, validates the answer key
and each misconception-labelled distractor, and remains available whenever
Ollama is disabled or unavailable. The generator and shared assessment route
use the existing `InternalQuestion` contract; no new grading or database
contracts are introduced.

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

## Teacher-authored questions and preview

The teacher test builder can add up to ten custom Indices and Logarithms MCQs
alongside the generated questions. Each custom question has a statement, four
distinct options, a teacher-selected answer and a worked explanation. The
teacher is responsible for checking the mathematical correctness of that
custom key and explanation. Do not include student names or other personal
information in custom question text, since question content may be sent to the
configured feedback provider.

Use **Preview Questions** before **Send Test to Students**. The preview shows
the answer key and worked explanations to the authenticated teacher. Sending
persists that same previewed question set; it does not regenerate the questions.
Student endpoints continue to omit correct option IDs, explanations and
misconception labels. Custom questions use the same deterministic option-ID
grading and grounded feedback selection as generated questions; no diagnosis
is inferred for their distractors.

The browser requests `POST /api/tests/preview` to build the draft and submits
the resulting `prepared_questions` to `POST /api/tests` when the teacher
confirms. Both endpoints require an approved teacher and ownership of the
selected class.

## Sinhala display

No unreviewed translation is displayed. Until this topic has group-reviewed
Sinhala templates, its generated statements and explanations remain canonical
English and response metadata reports missing translations where applicable.
This does not change question IDs, options, keys, scores or stored answers.

## Checks

From `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_indices_logs.py tests/test_indices_logs_ai.py tests/test_assessments.py -q -p no:cacheprovider
```

The tests cover all nine laws, 100+ generated variants per level, incorrect
keys and labels, hostile/unreadable mathematical strings, AI response
validation and fallback, preview-to-save identity, custom question validation,
and public answer-key privacy. They use mocked providers and an in-memory
database adapter; they do not require live Ollama or Supabase.
