"use client";

import { useLanguage } from "../../lib/i18n/LanguageProvider";
import { backendApi } from "../../lib/backend-api";
import { useEffect, useState } from "react";

type Topic = {
  id: string;
  name: string;
  owner: string;
  ready: boolean;
};

type TestInfo = {
  test_id: string;
  title: string;
  class_id: string;
  question_count: number;
  topics: string[];
};

type CustomQuestionDraft = {
  statement: string;
  options: string[];
  correct_option_index: number;
  explanation: string;
};

type PreviewOption = {
  id: string;
  text: string;
  misconception: string | null;
};

type PreviewQuestion = {
  id: string;
  topic_id: string;
  difficulty: string;
  statement: string;
  options: PreviewOption[];
  correct_option_id: string;
  explanation: string;
  source_expression: string;
  correct_expression: string;
};

type PreviewResult = {
  question_count: number;
  questions: PreviewQuestion[];
};

async function jsonRequest<T>(
  url: string,
  options: RequestInit = {}
): Promise<T> {
  const path = url.startsWith("/backend/")
    ? url.slice("/backend".length)
    : url;
  return backendApi<T>(path, options);
}

function blankCustomQuestion(): CustomQuestionDraft {
  return {
    statement: "",
    options: ["", "", "", ""],
    correct_option_index: 0,
    explanation: "",
  };
}

export default function TestCreator() {
  const { t, topic: topicLabel, errorText } = useLanguage();
  const [topics, setTopics] = useState<Topic[]>([]);
  const [selected, setSelected] = useState<string[]>(["binomial"]);
  const [classId, setClassId] = useState("");
  const [title, setTitle] = useState("O/L Mathematics Practice Test");
  const [count, setCount] = useState(3);
  const [difficulty, setDifficulty] = useState("easy");
  const [classes, setClasses] = useState<{ class_id: string }[]>([]);
  const [customQuestions, setCustomQuestions] = useState<CustomQuestionDraft[]>([]);
  const [preview, setPreview] = useState<PreviewQuestion[] | null>(null);
  const [previewSignature, setPreviewSignature] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    jsonRequest<Topic[]>("/backend/api/topics")
      .then(setTopics)
      .catch(() => setError("Cannot load topics. Check backend port 8000."));
  }, []);

  useEffect(() => {
    const load = () => {
      backendApi<{ class_id: string }[]>("/api/classes")
        .then(setClasses)
        .catch((e) => setError(e.message));
    };
    load();
    window.addEventListener("assessments-changed", load);
    return () => window.removeEventListener("assessments-changed", load);
  }, []);

  function invalidatePreview() {
    setPreview(null);
    setPreviewSignature("");
    setMessage("");
  }

  function toggle(topicId: string) {
    setSelected((previous) =>
      previous.includes(topicId)
        ? previous.filter((id) => id !== topicId)
        : [...previous, topicId]
    );
    invalidatePreview();
  }

  function updateCustomQuestion(
    index: number,
    update: (question: CustomQuestionDraft) => CustomQuestionDraft
  ) {
    setCustomQuestions((previous) =>
      previous.map((question, current) =>
        current === index ? update(question) : question
      )
    );
    invalidatePreview();
  }

  function addCustomQuestion() {
    if (customQuestions.length >= 10) {
      setError("A test can include at most 10 custom questions.");
      return;
    }
    if (!selected.includes("indices_logs")) {
      setSelected((previous) => [...previous, "indices_logs"]);
    }
    setCustomQuestions((previous) => [...previous, blankCustomQuestion()]);
    setError("");
    invalidatePreview();
  }

  function removeCustomQuestion(index: number) {
    setCustomQuestions((previous) =>
      previous.filter((_, current) => current !== index)
    );
    invalidatePreview();
  }

  const requestBody = {
    title:
      (title === "O/L Mathematics Practice Test" ? t(title) : title).trim(),
    class_id: classId.trim(),
    topic_ids: selected,
    questions_per_topic: count,
    difficulty,
    custom_questions: customQuestions,
  };
  const currentSignature = JSON.stringify(requestBody);
  const previewIsCurrent =
    preview !== null && previewSignature === currentSignature;
  const customQuestionsValid = customQuestions.every((question) => {
    const options = question.options.map((option) => option.trim());
    return (
      question.statement.trim().length > 0 &&
      question.explanation.trim().length > 0 &&
      options.every((option) => option.length > 0) &&
      new Set(options.map((option) => option.toLocaleLowerCase())).size === 4
    );
  });
  const canPreview =
    Boolean(classId.trim() && title.trim()) &&
    selected.length > 0 &&
    Number.isInteger(count) &&
    count >= 1 &&
    count <= 10 &&
    selected.length * count + customQuestions.length <= 40 &&
    (customQuestions.length === 0 || selected.includes("indices_logs")) &&
    customQuestionsValid;

  async function previewQuestions() {
    if (!canPreview) {
      setError("Check the test details and complete each custom question.");
      return;
    }
    setBusy(true);
    setError("");
    setMessage("");
    setPreview(null);
    try {
      const signature = JSON.stringify(requestBody);
      const result = await jsonRequest<PreviewResult>("/backend/api/tests/preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody),
      });
      setPreview(result.questions);
      setPreviewSignature(signature);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Preview failed.");
    } finally {
      setBusy(false);
    }
  }

  async function sendTest() {
    if (!previewIsCurrent || !preview) {
      setError("Preview the current questions before sending the test.");
      return;
    }
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const created = await jsonRequest<TestInfo>("/backend/api/tests", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...requestBody,
          prepared_questions: preview,
        }),
      });
      setMessage(`Test created: ${created.title}`);
      setPreview(null);
      setPreviewSignature("");
      window.dispatchEvent(new Event("assessments-changed"));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Creation failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel" style={{ marginBottom: 24 }}>
      <div className="panel-kicker">{t("Teacher Assessment Builder")}</div>
      <h2>{t("Create Mathematics Test")}</h2>

      {error && <div className="alert">{errorText(error)}</div>}
      {message && <div className="alert soft">{errorText(message)}</div>}

      <div className="form-grid">
        <label className="field">
          <span>{t("Class ID")}</span>
          <select value={classId} onChange={(e) => { setClassId(e.target.value); invalidatePreview(); }}>
            <option value="">{t("Select your class")}</option>
            {classes.map((c) => <option key={c.class_id}>{c.class_id}</option>)}
          </select>
        </label>

        <label className="field">
          <span>{t("Test Title")}</span>
          <input
            value={title === "O/L Mathematics Practice Test" ? t(title) : title}
            maxLength={100}
            onChange={(e) => { setTitle(e.target.value); invalidatePreview(); }}
          />
        </label>
      </div>

      <h3>{t("Select Mathematics Topics")}</h3>
      <div className="topic-choices">
        {topics.map((topic) => (
          <label className="topic-choice" key={topic.id}>
            <input
              type="checkbox"
              checked={selected.includes(topic.id)}
              disabled={!topic.ready || busy || (topic.id === "indices_logs" && customQuestions.length > 0)}
              onChange={() => toggle(topic.id)}
            />
            <span>
              {topicLabel(topic.id)}
              <small>
                {" "}({topic.owner}) —{" "}
                {t(topic.ready ? "Ready" : "Coming soon")}
              </small>
            </span>
          </label>
        ))}
      </div>

      <div className="form-grid">
        <label className="field">
          <span>{t("Questions per Topic")}</span>
          <input
            type="number"
            min={1}
            max={10}
            value={count}
            onChange={(e) => { setCount(Number(e.target.value)); invalidatePreview(); }}
          />
        </label>

        <label className="field">
          <span>{t("Difficulty")}</span>
          <select value={difficulty} onChange={(e) => { setDifficulty(e.target.value); invalidatePreview(); }}>
            <option value="easy">{t("Easy")}</option>
            <option value="medium">{t("Medium")}</option>
            <option value="hard">{t("Hard")}</option>
          </select>
        </label>
      </div>

      <div style={{ marginTop: 20 }}>
        <h3>{t("Teacher-authored questions")}</h3>
        <p>{t("Custom questions are added alongside generated questions. Check the answer key and explanation before sending.")}</p>
        <p className="muted">{t("Do not include student names or personal information in custom questions.")}</p>
        {customQuestions.map((question, index) => (
          <fieldset className="panel" key={index} style={{ marginTop: 12 }}>
            <legend>{t("Custom Question")} {index + 1}</legend>
            <label className="field">
              <span>{t("Question")}</span>
              <textarea
                maxLength={500}
                value={question.statement}
                onChange={(e) => updateCustomQuestion(index, (current) => ({ ...current, statement: e.target.value }))}
              />
            </label>
            <div className="form-grid">
              {question.options.map((option, optionIndex) => (
                <label className="field" key={optionIndex}>
                  <span>{t("Option")} {optionIndex + 1}</span>
                  <input
                    maxLength={250}
                    value={option}
                    onChange={(e) => updateCustomQuestion(index, (current) => ({
                      ...current,
                      options: current.options.map((value, i) => i === optionIndex ? e.target.value : value),
                    }))}
                  />
                </label>
              ))}
            </div>
            <fieldset>
              <legend>{t("Correct answer")}</legend>
              {question.options.map((option, optionIndex) => (
                <label key={optionIndex} style={{ display: "block", margin: "6px 0" }}>
                  <input
                    type="radio"
                    name={`custom-answer-${index}`}
                    checked={question.correct_option_index === optionIndex}
                    onChange={() => updateCustomQuestion(index, (current) => ({ ...current, correct_option_index: optionIndex }))}
                  />
                  {" "}{t("Option")} {optionIndex + 1}
                </label>
              ))}
            </fieldset>
            <label className="field">
              <span>{t("Worked explanation")}</span>
              <textarea
                maxLength={2000}
                value={question.explanation}
                onChange={(e) => updateCustomQuestion(index, (current) => ({ ...current, explanation: e.target.value }))}
              />
            </label>
            <button type="button" className="button" onClick={() => removeCustomQuestion(index)} disabled={busy}>
              {t("Remove custom question")}
            </button>
          </fieldset>
        ))}
        <button type="button" className="button" onClick={addCustomQuestion} disabled={busy || customQuestions.length >= 10}>
          {t("Add custom question")}
        </button>
      </div>

      <div style={{ display: "flex", gap: 12, marginTop: 20, flexWrap: "wrap" }}>
        <button className="button primary" onClick={previewQuestions} disabled={busy || !canPreview}>
          {t(busy ? "Working..." : "Preview Questions")}
        </button>
        <button className="button primary" onClick={sendTest} disabled={busy || !previewIsCurrent}>
          {t("Send Test to Students")}
        </button>
      </div>

      {previewIsCurrent && preview && (
        <div style={{ marginTop: 24 }}>
          <h3>{t("Review Questions Before Sending")}</h3>
          {preview.map((question, index) => (
            <article className="panel" key={question.id} style={{ marginTop: 12 }}>
              <div className="panel-kicker">
                {question.source_expression === "teacher-authored"
                  ? t("Teacher-authored question")
                  : t("Generated question")}
              </div>
              <h4>{t("Question")} {index + 1}: {question.statement}</h4>
              <ol type="A">
                {question.options.map((option) => (
                  <li key={option.id}>
                    {option.text}
                    {option.id === question.correct_option_id && <strong> — {t("Correct answer")}</strong>}
                  </li>
                ))}
              </ol>
              <p><strong>{t("Worked explanation")}:</strong> {question.explanation}</p>
            </article>
          ))}
          <p>{t("Ollama-assisted feedback uses the approved explanation after the student answers; the answer key remains deterministic.")}</p>
        </div>
      )}
    </section>
  );
}
