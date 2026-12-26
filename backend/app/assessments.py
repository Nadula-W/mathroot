"""Supabase-backed teacher tests and student submissions. No SQLite.

All table queries use a server-only privileged Supabase client after verifying
Supabase Auth and checking roles/ownership in this module.
"""
import logging
import secrets
from dataclasses import asdict
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from app.contracts import Difficulty, InternalOption, InternalQuestion
from app.supabase_auth import (
    admin_client, current_user, require_student, require_teacher,
)
from app.answer_verification import verify_answer
from app.presentation import question_translation, feedback_translation, recommendation_translation
from app.topics import TOPICS
from app.topics.development.binomial.manual import BinomialTopic

logger = logging.getLogger("uvicorn.error")
router = APIRouter(tags=["Supabase assessments"])


def answer_rows(table="mathroot_answers", **filters):
    """Read all matching rows, including classes with more than one API page."""
    rows = []
    while True:
        query = admin_client().table(table).select("*")
        for key, value in filters.items():
            query = query.eq(key, value)
        keys = {
            "mathroot_answers": ("test_id", "question_id", "student_id"),
            "mathroot_class_members": ("class_id", "student_id"),
        }.get(table, ("id",))
        for key in keys:
            query = query.order(key)
        page = query.range(len(rows), len(rows) + 499).execute().data or []
        rows.extend(page)
        if len(page) < 500:
            return rows


def progress(test, rows):
    """Derive status and scores solely from immutable persisted answers."""
    valid = {q["id"] for q in test["questions"]}
    rows = [r for r in rows if r["question_id"] in valid]
    total = len(valid)
    correct = sum(bool(r["correct"]) for r in rows)
    completed = bool(total) and len(rows) == total
    return {"answered": len(rows), "correct": correct, "incorrect": len(rows) - correct,
            "percentage": round(100 * correct / total, 1) if total else 0,
            "status": "Completed" if completed else "In Progress" if rows else "Not Started",
            "completed_at": max((r.get("created_at", "") for r in rows), default=None) if completed else None}


def review(test, student_id):
    rows = answer_rows(test_id=test["id"], student_id=student_id)
    history = answer_rows(class_id=test["class_id"], student_id=student_id)
    answers = []
    positions = {q["id"]: i for i, q in enumerate(test["questions"])}
    for row in sorted(rows, key=lambda r: positions.get(r["question_id"], len(positions))):
        data = next((q for q in test["questions"] if q["id"] == row["question_id"]), None)
        if not data:
            continue
        question = InternalQuestion(**{**data, "options": [InternalOption(**o) for o in data["options"]]})
        evidence = sum(r["topic_id"] == row["topic_id"] and r["misconception"] == row["misconception"] for r in history)
        levels = ["easy", "medium", "hard"]
        level = levels.index(data["difficulty"])
        detail = {"question_id": data["id"], "statement": data["statement"],
                        "option_id": row["option_id"], "correct": row["correct"],
                        "selected_option": next(o["text"] for o in data["options"] if o["id"] == row["option_id"]),
                        "correct_answer": next(o["text"] for o in data["options"] if o["id"] == data["correct_option_id"]),
                        "explanation": data["explanation"], "suspected_misconception": row["misconception"],
                        "diagnosis_status": "none" if row["correct"] else "repeated_signal" if evidence >= 2 else "suspected",
                        "recommended_next_difficulty": levels[min(2, level + 1) if row["correct"] else max(0, level - 1)],
                        "feedback": (TOPICS[data["topic_id"]].feedback(question, row["misconception"])
                                     if row["correct"] or row["misconception"] else "Incorrect answer. " + question.explanation)}
        # Old rows have no snapshot: retain deterministic review without invoking AI.
        snapshot = row.get("verification")
        if snapshot:
            detail.update({k: snapshot[k] for k in (
                "feedback", "explanation", "corrective_guidance", "teaching_recommendation",
                "verification_method", "confidence",
            ) if k in snapshot})
        else:
            detail.update(verification_method="manual_fallback", confidence=None,
                          corrective_guidance=TOPICS[data["topic_id"]].teaching_recommendation(row["misconception"]) if row["misconception"] else "Review the worked solution.")
        if not row["correct"] and not row["misconception"]:
            detail["diagnosis_status"] = "unknown"
        # Presentation metadata is derived after grading/snapshot loading. It is
        # never written back to historical questions, answers or verification.
        detail.update(feedback_translation(question, detail, TOPICS[data["topic_id"]]))
        answers.append(detail)
    return {**public_detail(test), **progress(test, rows), "answers": answers}


@router.get("/api/student/classes")
def student_classes(student: Annotated[dict, Depends(require_student)]):
    result = []
    for member in answer_rows("mathroot_class_members", student_id=student["id"]):
        group = first("mathroot_classes", "id", member["class_id"])
        if group:
            teacher = first("profiles", "id", group["teacher_id"], "full_name")
            result.append({"class_id": group["id"], "teacher_name": (teacher or {}).get("full_name")})
    return result


@router.get("/api/student/results")
def student_results(student: Annotated[dict, Depends(require_student)]):
    result = []
    for group in student_classes(student):
        for test in answer_rows("mathroot_tests", class_id=group["class_id"]):
            state = progress(test, answer_rows(test_id=test["id"], student_id=student["id"]))
            if state["status"] == "Completed":
                result.append({**public_detail(test), **state})
    return sorted(result, key=lambda r: r["completed_at"] or "", reverse=True)


@router.get("/api/teacher/tests")
def managed_tests(teacher: Annotated[dict, Depends(require_teacher)]):
    return [{**public_detail(t), "participant_count": len({a["student_id"] for a in answer_rows(test_id=t["id"])})}
            for t in sorted(answer_rows("mathroot_tests", teacher_id=teacher["id"]), key=lambda t: t.get("created_at", ""), reverse=True)]


@router.delete("/api/tests/{test_id}")
def delete_test(test_id: str, teacher: Annotated[dict, Depends(require_teacher)]):
    test = get_test_record(test_id)
    owned_class(test["class_id"], teacher["id"])
    if test["teacher_id"] != teacher["id"]:
        raise HTTPException(403, "You do not own this test.")
    # Existing FK ON DELETE CASCADE removes answers in the same transaction.
    admin_client().table("mathroot_tests").delete().eq("id", test_id).eq("teacher_id", teacher["id"]).execute()
    return {"status": "deleted"}


@router.get("/api/tests/{test_id}/progress")
def saved_progress(test_id: str, student: Annotated[dict, Depends(require_student)]):
    test = get_test_record(test_id)
    class_member(test["class_id"], student)
    return review(test, student["id"])


@router.get("/api/tests/{test_id}/students/{student_id}")
def student_review(test_id: str, student_id: str, teacher: Annotated[dict, Depends(require_teacher)]):
    test = get_test_record(test_id)
    owned_test(test, teacher["id"])
    return review(test, student_id)


class CustomQuestionInput(BaseModel):
    statement: str = Field(min_length=1, max_length=500)
    options: list[str] = Field(min_length=4, max_length=4)
    correct_option_index: int = Field(ge=0, le=3)
    explanation: str = Field(min_length=1, max_length=2000)

    @field_validator("statement", "explanation")
    @classmethod
    def strip_nonempty_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Text cannot be blank.")
        return value

    @field_validator("options")
    @classmethod
    def normalize_options(cls, options: list[str]) -> list[str]:
        normalized = [option.strip() for option in options]
        if any(not option or len(option) > 250 for option in normalized):
            raise ValueError("Options must contain 1 to 250 characters.")
        if len({option.casefold() for option in normalized}) != 4:
            raise ValueError("Custom option text must be unique.")
        return normalized


class PreparedOption(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    text: str = Field(min_length=1, max_length=250)
    misconception: str | None = Field(default=None, max_length=100)


class PreparedQuestion(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    topic_id: str = Field(min_length=1, max_length=64)
    difficulty: Difficulty
    statement: str = Field(min_length=1, max_length=500)
    options: list[PreparedOption] = Field(min_length=4, max_length=4)
    correct_option_id: str = Field(min_length=1, max_length=64)
    explanation: str = Field(min_length=1, max_length=2000)
    source_expression: str = Field(min_length=1, max_length=500)
    correct_expression: str = Field(min_length=1, max_length=250)


class CreateTest(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    class_id: str = Field(min_length=1, max_length=64)
    topic_ids: list[str] = Field(min_length=1, max_length=5)
    questions_per_topic: int = Field(ge=1, le=10)
    difficulty: Difficulty = "easy"
    custom_questions: list[CustomQuestionInput] = Field(default_factory=list, max_length=10)
    prepared_questions: list[PreparedQuestion] | None = Field(default=None, max_length=40)


class JoinClass(BaseModel):
    class_id: str = Field(min_length=1, max_length=64)
    join_code: str = Field(min_length=1, max_length=128)


class SubmitTestAnswer(BaseModel):
    question_id: str
    option_id: str


def first(table_name: str, column: str, value: str, columns: str = "*") -> dict | None:
    rows = (
        admin_client().table(table_name).select(columns)
        .eq(column, value).limit(1).execute().data
    ) or []
    return rows[0] if rows else None


def owned_class(class_id: str, teacher_id: str) -> dict:
    group = first("mathroot_classes", "id", class_id)
    if not group or group["teacher_id"] != teacher_id:
        raise HTTPException(403, "This class is not owned by your teacher account.")
    return group


def owned_test(test: dict, teacher_id: str) -> None:
    owned_class(test["class_id"], teacher_id)
    if test["teacher_id"] != teacher_id:
        raise HTTPException(403, "You do not own this test.")


def class_member(class_id: str, user: dict) -> None:
    if user["role"] == "teacher":
        owned_class(class_id, user["id"])
        return
    if user["requested_role"] == "teacher":
        raise HTTPException(403, "Teacher account is awaiting approval.")
    record = (
        admin_client().table("mathroot_class_members")
        .select("class_id")
        .eq("class_id", class_id).eq("student_id", user["id"])
        .limit(1).execute().data
    ) or []
    if not record:
        raise HTTPException(403, "Join this class before accessing its tests.")


def get_test_record(test_id: str) -> dict:
    test = first("mathroot_tests", "id", test_id)
    if not test:
        raise HTTPException(404, "Test not found.")
    return test


def public_detail(test: dict, include_questions: bool = False) -> dict:
    items = test["questions"]
    result = {
        "test_id": test["id"],
        "title": test["title"],
        "class_id": test["class_id"],
        "question_count": len(items),
        "topics": list(dict.fromkeys(item["topic_id"] for item in items)),
        "difficulty": ", ".join(dict.fromkeys(item["difficulty"] for item in items)),
        "created_at": test.get("created_at"),
    }
    if include_questions:
        # Never expose correct_option_id, explanations, or misconception labels.
        result["questions"] = []
        for item in items:
            question = InternalQuestion(**{
                **item, "options": [InternalOption(**option) for option in item["options"]],
            })
            display = question_translation(question, TOPICS.get(item["topic_id"]))
            public = {
                "question_id": item["id"],
                "topic_id": item["topic_id"],
                "difficulty": item["difficulty"],
                "statement": item["statement"],
                "options": [
                    {"id": option["id"], "text": option["text"]}
                    for option in item["options"]
                ],
                **display,
            }
            # Keep each public option's identity/order while attaching wording.
            translated_options = display.get("translations", {}).get("si", {}).get("options", [])
            translated_text = {option["id"]: option["text"] for option in translated_options}
            for option in public["options"]:
                if option["id"] in translated_text:
                    option["translations"] = {"si": {"text": translated_text[option["id"]]}}
                if f"options.{option['id']}.text" in display.get("translation_warnings", []):
                    option["translation_warnings"] = ["text"]
            result["questions"].append(public)
    return result


@router.post("/api/classes")
def create_class(
    teacher: Annotated[dict, Depends(require_teacher)],
    class_id: str = Query(min_length=1, max_length=64),
):
    class_id = class_id.strip()
    if not class_id:
        raise HTTPException(422, "Class ID is required.")
    existing = first("mathroot_classes", "id", class_id)
    if existing:
        if existing["teacher_id"] != teacher["id"]:
            raise HTTPException(409, "This class ID is already in use.")
        return {"class_id": class_id, "join_code": existing["join_code"]}
    try:
        row = (
            admin_client().table("mathroot_classes")
            .insert({
                "id": class_id,
                "teacher_id": teacher["id"],
                "join_code": secrets.token_urlsafe(16),
            }).execute().data[0]
        )
    except Exception as exc:
        raise HTTPException(409, "Class could not be created; try another ID.") from exc
    return {"class_id": row["id"], "join_code": row["join_code"]}


@router.get("/api/classes")
def teacher_classes(teacher: Annotated[dict, Depends(require_teacher)]):
    rows = (
        admin_client().table("mathroot_classes")
        .select("id,join_code,created_at")
        .eq("teacher_id", teacher["id"]).order("created_at", desc=True)
        .execute().data
    ) or []
    return [{"class_id": row["id"], "join_code": row["join_code"]} for row in rows]


@router.post("/api/classes/join")
def join_class(req: JoinClass, student: Annotated[dict, Depends(require_student)]):
    req.class_id = req.class_id.strip()
    group = first("mathroot_classes", "id", req.class_id)
    if not group:
        raise HTTPException(404, "Class ID does not exist.")
    existing = answer_rows("mathroot_class_members", class_id=req.class_id, student_id=student["id"])
    if existing:
        return {"status": "already_enrolled", "class_id": req.class_id}
    if not secrets.compare_digest(group["join_code"], req.join_code.strip()):
        raise HTTPException(403, "Incorrect class join code.")
    admin_client().table("mathroot_class_members").upsert(
        {"class_id": req.class_id, "student_id": student["id"]},
        on_conflict="class_id,student_id",
    ).execute()
    return {"status": "joined", "class_id": req.class_id}


@router.post("/api/tests")
def create_test(req: CreateTest, teacher: Annotated[dict, Depends(require_teacher)]):
    _validate_create_request(req, teacher)
    questions = _build_test_questions(req)

    # One database insert persists the entire test and every question.
    test_id = str(uuid4())
    saved = (
        admin_client().table("mathroot_tests").insert({
            "id": test_id,
            "title": req.title,
            "class_id": req.class_id,
            "teacher_id": teacher["id"],
            "questions": [asdict(question) for question in questions],
        }).execute().data[0]
    )
    logger.info("MathRoot: saved %d questions to Supabase", len(questions))
    return public_detail(saved)


@router.post("/api/tests/preview")
def preview_test(req: CreateTest, teacher: Annotated[dict, Depends(require_teacher)]):
    _validate_create_request(req, teacher)
    if req.prepared_questions is not None:
        raise HTTPException(422, "A preview cannot contain prepared questions.")
    questions = _build_test_questions(req)
    return {
        "question_count": len(questions),
        "questions": [asdict(question) for question in questions],
    }


def _validate_create_request(req: CreateTest, teacher: dict) -> None:
    req.title = req.title.strip()
    req.class_id = req.class_id.strip()
    if len(req.title) < 3:
        raise HTTPException(422, "Test title must contain at least three characters.")
    if len(set(req.topic_ids)) != len(req.topic_ids):
        raise HTTPException(422, "Select each topic only once.")
    missing = [topic_id for topic_id in req.topic_ids if topic_id not in TOPICS]
    if missing:
        raise HTTPException(422, f"Topics not ready: {', '.join(missing)}")
    if len(req.topic_ids) * req.questions_per_topic > 40:
        raise HTTPException(422, "Maximum 40 questions per test.")
    if len(req.topic_ids) * req.questions_per_topic + len(req.custom_questions) > 40:
        raise HTTPException(422, "Maximum 40 questions per test.")
    if req.custom_questions and "indices_logs" not in req.topic_ids:
        raise HTTPException(422, "Select Indices and Logarithms to add custom questions.")

    owned_class(req.class_id, teacher["id"])


def _custom_question(draft: CustomQuestionInput, difficulty: str) -> InternalQuestion:
    options = [
        InternalOption(id=str(uuid4()), text=text)
        for text in draft.options
    ]
    question = InternalQuestion(
        id=str(uuid4()),
        topic_id="indices_logs",
        difficulty=difficulty,
        statement=draft.statement,
        options=options,
        correct_option_id=options[draft.correct_option_index].id,
        explanation=draft.explanation,
        source_expression="teacher-authored",
        correct_expression=options[draft.correct_option_index].text,
    )
    from app.topics.development.indices_logs.manual import validate_custom_question
    validate_custom_question(question)
    return question


def _prepared_questions(req: CreateTest) -> list[InternalQuestion]:
    questions = []
    for prepared in req.prepared_questions or []:
        data = prepared.model_dump()
        data["options"] = [InternalOption(**option) for option in data["options"]]
        question = InternalQuestion(**data)
        if question.topic_id not in req.topic_ids:
            raise HTTPException(422, "Prepared question topic is not selected.")
        if question.difficulty != req.difficulty:
            raise HTTPException(422, "Prepared question difficulty does not match the test.")
        questions.append(question)

    ids = [question.id for question in questions]
    if not questions or len(set(ids)) != len(ids):
        raise HTTPException(422, "Prepared questions must have unique ids.")
    custom = [question for question in questions if question.source_expression == "teacher-authored"]
    generated = [question for question in questions if question.source_expression != "teacher-authored"]
    expected_generated_count = len(req.topic_ids) * req.questions_per_topic
    if len(generated) != expected_generated_count or len(custom) != len(req.custom_questions):
        raise HTTPException(422, "Prepared question count does not match the preview request.")

    for topic_id in req.topic_ids:
        if sum(question.topic_id == topic_id for question in generated) != req.questions_per_topic:
            raise HTTPException(422, "Prepared question count does not match the selected topics.")

    sources_by_topic: dict[str, set[str]] = {}
    for question in questions:
        option_ids = [option.id for option in question.options]
        option_texts = [option.text.strip().casefold() for option in question.options]
        if (
            len(set(option_ids)) != 4
            or question.correct_option_id not in option_ids
            or len(set(option_texts)) != 4
            or any(not text for text in option_texts)
        ):
            raise HTTPException(422, "A prepared question has invalid options or answer key.")
        correct_option = next(
            option for option in question.options if option.id == question.correct_option_id
        )
        if correct_option.misconception is not None:
            raise HTTPException(422, "The correct answer cannot carry a misconception code.")
        if question.source_expression != "teacher-authored":
            sources = sources_by_topic.setdefault(question.topic_id, set())
            if question.source_expression in sources:
                raise HTTPException(422, "Prepared questions must have unique source expressions.")
            sources.add(question.source_expression)
        if question.topic_id == "indices_logs":
            from app.topics.development.indices_logs.manual import validate_question
            try:
                validate_question(question)
            except ValueError as exc:
                raise HTTPException(422, "A prepared indices/logarithms question is invalid.") from exc

    for question, draft in zip(custom, req.custom_questions):
        correct = next(option for option in question.options if option.id == question.correct_option_id)
        if (
            question.statement != draft.statement
            or question.explanation != draft.explanation
            or [option.text for option in question.options] != draft.options
            or correct.text != draft.options[draft.correct_option_index]
        ):
            raise HTTPException(422, "Prepared custom questions do not match the preview request.")
    return questions


def _build_test_questions(req: CreateTest) -> list[InternalQuestion]:
    if req.prepared_questions is not None:
        return _prepared_questions(req)

    questions = []
    for topic_id in req.topic_ids:
        seen = set()
        if topic_id == "binomial":
            manual = BinomialTopic()
        elif topic_id == "indices_logs":
            from app.topics.development.indices_logs import manual
        else:
            manual = None
        for _ in range(req.questions_per_topic):
            # The configured topic owns Ollama generation and its safe fallback.
            generator = TOPICS[topic_id]
            question = generator.generate_question(req.difficulty)
            if question.source_expression in seen and manual is not None:
                for _ in range(60):
                    alternative = manual.generate_question(req.difficulty)
                    if alternative.source_expression not in seen:
                        question = alternative
                        break
            if question.source_expression in seen:
                raise HTTPException(422, f"Not enough unique questions for {topic_id}.")
            seen.add(question.source_expression)
            questions.append(question)
    questions.extend(_custom_question(draft, req.difficulty) for draft in req.custom_questions)
    return questions


@router.get("/api/tests")
def list_tests(
    user: Annotated[dict, Depends(current_user)],
    class_id: str = Query(min_length=1, max_length=64),
):
    class_member(class_id, user)
    rows = (
        admin_client().table("mathroot_tests")
        .select("id,title,class_id,questions,created_at")
        .eq("class_id", class_id)
        .order("created_at", desc=True).execute().data
    ) or []
    return [{**public_detail(row), **progress(row, answer_rows("mathroot_answers", test_id=row["id"], student_id=user["id"]))} for row in rows]


@router.get("/api/tests/{test_id}")
def student_test(test_id: str, user: Annotated[dict, Depends(current_user)]):
    test = get_test_record(test_id)
    class_member(test["class_id"], user)
    return public_detail(test, include_questions=True)


@router.post("/api/tests/{test_id}/answers/submit")
def submit_test_answer(
    test_id: str,
    req: SubmitTestAnswer,
    student: Annotated[dict, Depends(require_student)],
):
    test = get_test_record(test_id)
    class_member(test["class_id"], student)
    data = next(
        (q for q in test["questions"] if q["id"] == req.question_id), None,
    )
    if data is None:
        raise HTTPException(404, "Question is not in this test.")
    option_data = next(
        (o for o in data["options"] if o["id"] == req.option_id), None,
    )
    if option_data is None:
        raise HTTPException(422, "Unknown answer option.")
    existing = answer_rows(test_id=test_id, question_id=req.question_id, student_id=student["id"])
    if existing:
        return next(a for a in review(test, student["id"])["answers"] if a["question_id"] == req.question_id)

    question = InternalQuestion(**{
        **data,
        "options": [InternalOption(**o) for o in data["options"]],
    })
    topic = TOPICS.get(question.topic_id)
    if not topic:
        raise HTTPException(422, "Topic module is unavailable.")

    verification = verify_answer(question, req.option_id, topic)
    correct = verification["correct"]
    misconception = verification["suspected_misconception"]
    try:
        admin_client().table("mathroot_answers").insert({
            "test_id": test_id,
            "question_id": req.question_id,
            "student_id": student["id"],
            "class_id": test["class_id"],
            "topic_id": question.topic_id,
            "option_id": req.option_id,
            "correct": correct,
            "misconception": misconception,
            "verification": verification,
        }).execute()
    except Exception as exc:
        existing = (
            admin_client().table("mathroot_answers")
            .select("question_id")
            .eq("test_id", test_id).eq("question_id", req.question_id)
            .eq("student_id", student["id"]).limit(1).execute().data
        ) or []
        if existing:
            return next(a for a in review(test, student["id"])["answers"] if a["question_id"] == req.question_id)
        logger.exception("Failed saving MathRoot answer")
        raise HTTPException(503, "Could not save answer to Supabase.") from exc

    return next(a for a in review(test, student["id"])["answers"] if a["question_id"] == req.question_id)


@router.get("/api/tests/{test_id}/results")
def test_results(test_id: str, teacher: Annotated[dict, Depends(require_teacher)]):
    test = get_test_record(test_id)
    owned_test(test, teacher["id"])
    rows = answer_rows(test_id=test_id)

    topics, students = {}, {}
    for row in rows:
        topic_id, student_id = row["topic_id"], row["student_id"]
        t = topics.setdefault(topic_id, {
            "topic_id": topic_id, "answers": 0, "correct": 0, "misconceptions": {},
        })
        s = students.setdefault(student_id, {
            "student_id": student_id, "answered": 0, "correct": 0, "misconceptions": {},
        })
        t["answers"] += 1
        s["answered"] += 1
        t["correct"] += int(row["correct"])
        s["correct"] += int(row["correct"])
        code = row["misconception"]
        if code:
            for current in (t, s):
                current["misconceptions"][code] = current["misconceptions"].get(code, 0) + 1

    for t in topics.values():
        t["misconceptions"] = [
            {
                "code": code,
                "count": count,
                "recommendation": TOPICS[t["topic_id"]].teaching_recommendation(code),
                **recommendation_translation(
                    TOPICS[t["topic_id"]], code,
                    TOPICS[t["topic_id"]].teaching_recommendation(code),
                ),
            }
            for code, count in sorted(
                t["misconceptions"].items(), key=lambda item: -item[1]
            )
        ]
    for s in students.values():
        profile = first("profiles", "id", s["student_id"], "full_name")
        s["full_name"] = (profile or {}).get("full_name") or "Student"
        s.update(progress(test, answer_rows(test_id=test_id, student_id=s["student_id"])))
        s["misconceptions"] = [
            {"code": code, "count": count}
            for code, count in s["misconceptions"].items()
        ]

    scores = [s["percentage"] for s in students.values() if s["status"] == "Completed"]
    return {
        **public_detail(test),
        "enrolled_count": len(answer_rows("mathroot_class_members", class_id=test["class_id"])),
        "completed_count": len(scores),
        "average_score": round(sum(scores) / len(scores), 1) if scores else None,
        "highest_score": max(scores) if scores else None,
        "lowest_score": min(scores) if scores else None,
        "student_count": len(students),
        "answers_submitted": len(rows),
        "topics_results": list(topics.values()),
        "students": sorted(students.values(), key=lambda s: s["student_id"]),
        "note": "Wrong-answer events suggest misconceptions; they do not prove them.",
    }


@router.get("/api/teacher/summary")
def teacher_summary(
    teacher: Annotated[dict, Depends(require_teacher)],
    class_id: str = Query(min_length=1, max_length=64),
    topic_id: str = "binomial",
):
    owned_class(class_id, teacher["id"])
    if topic_id not in TOPICS:
        raise HTTPException(422, "Topic module not available.")
    rows = (
        admin_client().table("mathroot_answers")
        .select("student_id,correct,misconception")
        .eq("class_id", class_id).eq("topic_id", topic_id)
        .execute().data
    ) or []
    counts = {}
    for row in rows:
        code = row["misconception"]
        if code:
            counts[code] = counts.get(code, 0) + 1
    signals = [
        {"code": code, "answer_count": count}
        for code, count in sorted(counts.items(), key=lambda x: -x[1])
    ]
    return {
        "class_id": class_id,
        "topic_id": topic_id,
        "total_answers": len(rows),
        "students": len({r["student_id"] for r in rows}),
        "correct_answers": sum(int(r["correct"]) for r in rows),
        "misconception_counts": signals,
        "recommendations": [
            {"code": s["code"], "action": TOPICS[topic_id].teaching_recommendation(s["code"]),
             **recommendation_translation(TOPICS[topic_id], s["code"], TOPICS[topic_id].teaching_recommendation(s["code"]))}
            for s in signals
        ],
        "note": "Incorrect-answer signals are not confirmed misconceptions.",
    }
