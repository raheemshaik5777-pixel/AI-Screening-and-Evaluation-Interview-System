from __future__ import annotations

import json
import re
from typing import Any

import google.generativeai as genai

from config import Config


def _fallback_evaluation(answer: str) -> dict[str, Any]:
    """Safe local fallback when the Gemini API is unavailable."""
    word_count = len(answer.split())
    if word_count == 0:
        score = 0.0
        feedback = "No meaningful answer was provided."
    elif word_count < 5:
        score = 3.0
        feedback = "The answer is too brief to demonstrate the required reasoning."
    elif word_count < 15:
        score = 5.0
        feedback = "The answer shows an initial attempt but needs more technical detail."
    else:
        score = 7.0
        feedback = "The answer contains enough detail for a basic screening response; deeper validation is recommended."

    return {"score": score, "feedback": feedback}


def evaluate_answer_ai(
    question: str,
    answer: str,
    category: str,
    role: str,
    experience: str,
    reference_answer: str | None = None,
) -> dict[str, Any]:
    """Evaluate an interview response using Gemini and return normalized JSON."""
    if not Config.GEMINI_API_KEY:
        return _fallback_evaluation(answer)

    genai.configure(api_key=Config.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash")

    reference = (
        f"\nReference answer (use only as an evaluation aid): {reference_answer}\n"
        if reference_answer
        else ""
    )

    prompt = f"""
You are an interview evaluator.

Role: {role}
Experience: {experience}
Question category: {category}
Question: {question}
Candidate answer:
{answer}
{reference}

Evaluate correctness, relevance, technical reasoning, and completeness.
Return ONLY valid JSON in this exact shape:
{{"score": 0, "feedback": "short constructive feedback"}}

Score must be a number from 0 to 10.
Do not include markdown fences or extra keys.
"""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw).strip()
        data = json.loads(raw)

        score = max(0.0, min(10.0, float(data.get("score", 0))))
        feedback = str(data.get("feedback", "")).strip()

        if not feedback:
            feedback = "No detailed feedback was returned."

        return {"score": score, "feedback": feedback}
    except Exception:
        return _fallback_evaluation(answer)
