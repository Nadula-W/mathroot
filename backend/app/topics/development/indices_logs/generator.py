"""Sadeepa: AI-first question generation and the existing TopicModule adapter.

Unfinished: do not register this topic until manual and AI paths are validated.
"""
from app.contracts import InternalQuestion
from . import ai, manual


def generate_question(difficulty: str) -> InternalQuestion:
    if difficulty not in {"easy", "medium", "hard"}:
        raise ValueError("Difficulty must be easy, medium, or hard.")
    # The topic's mode is independent of Nadula's question-generation settings.
    if ai.configuration()["mode"] == "manual":
        question = manual.generate_question(difficulty)
    else:
        try:
            question = ai.generate_question(difficulty)
            # Never trust a provider's answer key without deterministic checking.
            manual.validate_question(question)
            return question
        except Exception:
            # Missing provider/model, timeout, bad schema or invalid mathematics.
            # Do not log API keys, prompts, provider bodies or student information.
            question = manual.generate_question(difficulty)
    manual.validate_question(question)
    return question


class IndicesLogsTopic:
    topic_id = "indices_logs"
    title = "Indices and Logarithms"
   
    misconception_definitions: dict[str, str] = manual.MISCONCEPTIONS

    def generate_question(self, difficulty: str) -> InternalQuestion:
        return generate_question(difficulty)

    def feedback(self, question: InternalQuestion, misconception: str | None) -> str:
        return manual.feedback(question, misconception)

    def teaching_recommendation(self, misconception: str) -> str:
        return manual.teaching_recommendation(misconception)

    def answer_feedback_provider(self):
        # The shared verifier calls this optional hook after registration.
        return ai.TopicFeedbackProvider()

    def verification_feedback(self, question, misconception, correct):
        explanations = [question.explanation]
        guidance = []
        if misconception:
            guidance.append(manual.teaching_recommendation(misconception))
        return explanations, guidance

    def presentation_text(self, field: str, text: str, question=None, misconception=None):
        # Until reviewed Sinhala templates are added, retain canonical English.
        return None

    def translation_provider(self):
        # Do not call a model until this topic has reviewed Sinhala templates.
        return None

    def validate_translation(self, field: str, source: str, translated: str, question=None) -> bool:
        # Translation is not displayed until reviewed topic wording exists.
        return False
