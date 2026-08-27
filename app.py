from __future__ import annotations

import random
from typing import Any

import cv2
import streamlit as st
from av import VideoFrame
from streamlit_webrtc import webrtc_streamer

from config import Config
from security_monitor import monitor_frame, tab_switch_monitor
from utils.ai_utils import evaluate_answer_ai
from utils.db_ops import (
    create_interview,
    finalize_interview,
    get_interview_summary,
    init_db,
    save_candidate,
    save_response,
)

st.set_page_config(
    page_title="AI Interview Screening System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db(Config.DATABASE)


QUESTION_BANK: dict[str, list[dict[str, Any]]] = {
    "general": [
        {
            "question": "Which HTTP method is commonly used to update an existing resource?",
            "options": ["GET", "POST", "PUT", "DELETE"],
            "answer": "PUT",
            "category": "MCQ",
        },
        {
            "question": "Which of the following is a NoSQL database?",
            "options": ["MySQL", "MongoDB", "PostgreSQL", "Oracle"],
            "answer": "MongoDB",
            "category": "MCQ",
        },
        {
            "question": "Which language runs natively in web browsers?",
            "options": ["Python", "Java", "JavaScript", "C++"],
            "answer": "JavaScript",
            "category": "MCQ",
        },
        {
            "question": "Which HTTP status code means 'Not Found'?",
            "options": ["200", "301", "404", "500"],
            "answer": "404",
            "category": "MCQ",
        },
    ],
    "python": [
        {
            "question": "Write Python code to reverse a string.",
            "category": "Coding",
        },
        {
            "question": "Write Python code to generate the first N Fibonacci numbers.",
            "category": "Coding",
        },
        {
            "question": "Write Python code to remove duplicates from a list while preserving order.",
            "category": "Coding",
        },
    ],
    "web": [
        {
            "question": "What is the purpose of semantic HTML?",
            "category": "Technical",
            "answer": "Semantic HTML gives meaning to page structure and improves accessibility, maintainability, and search-engine understanding.",
        },
        {
            "question": "Explain the difference between HTTP and HTTPS.",
            "category": "Technical",
            "answer": "HTTPS is HTTP transmitted over TLS, providing encryption, integrity, and server authentication.",
        },
        {
            "question": "Write a small JavaScript function that returns the larger of two numbers.",
            "category": "Coding",
        },
    ],
}

DEFAULT_SESSION = {
    "candidate_id": None,
    "interview_id": None,
    "questions": [],
    "q_index": 0,
    "role": "",
    "experience": "",
    "started": False,
    "completed": False,
    "final_score": None,
}


def initialize_session() -> None:
    for key, value in DEFAULT_SESSION.items():
        if key not in st.session_state:
            st.session_state[key] = value


def generate_questions_for_role(role: str, count: int = 6) -> list[dict[str, Any]]:
    role_key = role.strip().lower()
    pool = QUESTION_BANK["general"].copy()

    if "python" in role_key:
        pool += QUESTION_BANK["python"]
    elif any(term in role_key for term in ("web", "frontend", "backend", "full stack")):
        pool += QUESTION_BANK["web"]
    else:
        pool += QUESTION_BANK["python"]

    count = min(count, len(pool))
    return random.sample(pool, count)


def reset_interview() -> None:
    for key, value in DEFAULT_SESSION.items():
        st.session_state[key] = value


def video_callback(frame: VideoFrame) -> VideoFrame:
    image = frame.to_ndarray(format="bgr24")
    image = cv2.flip(image, 1)
    monitored = monitor_frame(image)
    return VideoFrame.from_ndarray(monitored, format="bgr24")


def render_candidate_registration() -> None:
    st.subheader("Candidate Registration")

    with st.form("candidate_form", clear_on_submit=False):
        full_name = st.text_input("Full Name *")
        email = st.text_input("Email *")
        role = st.text_input("Role Applied For *", placeholder="e.g. Python Developer")
        experience = st.text_input("Experience", placeholder="e.g. 2 years")
        submitted = st.form_submit_button("Start Interview", type="primary")

    if not submitted:
        return

    if not all(value.strip() for value in (full_name, email, role)):
        st.error("Please complete all required fields.")
        return

    try:
        candidate_id = save_candidate(
            full_name=full_name.strip(),
            email=email.strip(),
            role=role.strip(),
            experience=experience.strip(),
            database=Config.DATABASE,
        )
        interview_id = create_interview(candidate_id, Config.DATABASE)

        st.session_state.candidate_id = candidate_id
        st.session_state.interview_id = interview_id
        st.session_state.role = role.strip()
        st.session_state.experience = experience.strip()
        st.session_state.questions = generate_questions_for_role(role)
        st.session_state.q_index = 0
        st.session_state.started = True
        st.session_state.completed = False
        st.session_state.final_score = None

        st.success("Interview started. Open the Interview tab.")
        st.rerun()
    except Exception as exc:
        st.error(f"Could not start the interview: {exc}")


def render_interview() -> None:
    if not st.session_state.started:
        st.info("Complete candidate registration before starting the interview.")
        return

    if st.session_state.completed:
        st.success(f"Interview completed. Final score: {st.session_state.final_score:.2f}/10")
        if st.button("Start New Interview"):
            reset_interview()
            st.rerun()
        return

    tab_switch_monitor()
    st.warning(
        "This demo includes browser focus, copy/paste, face-count, and phone-detection monitoring. "
        "Security detections should be treated as review signals, not definitive proof of misconduct."
    )

    st.subheader("Camera Monitoring")
    webrtc_streamer(
        key="interview-camera",
        video_frame_callback=video_callback,
        media_stream_constraints={"video": {"width": 640, "height": 480}, "audio": False},
        async_processing=True,
    )

    questions = st.session_state.questions
    q_index = st.session_state.q_index

    if q_index >= len(questions):
        try:
            score = finalize_interview(st.session_state.interview_id, Config.DATABASE)
            st.session_state.final_score = score
            st.session_state.completed = True
            st.rerun()
        except Exception as exc:
            st.error(f"Could not finalize interview: {exc}")
        return

    question = questions[q_index]
    progress = (q_index + 1) / len(questions)
    st.progress(progress, text=f"Question {q_index + 1} of {len(questions)}")
    st.markdown(f"### {question['question']}")
    st.caption(f"Category: {question['category']}")

    response_key = f"response_{st.session_state.interview_id}_{q_index}"

    if question["category"] == "MCQ":
        answer = st.radio("Select your answer", question["options"], key=response_key)

    else:
        answer = st.text_area(
            "Your answer",
            key=response_key,
            height=220,
            placeholder="Write your answer here...",
        )

    if st.button("Submit Answer", type="primary", key=f"submit_{q_index}"):
        if not answer or not str(answer).strip():
            st.warning("Please provide an answer before submitting.")
            return

        try:
            if question["category"] == "MCQ":
                score = 10.0 if answer == question["answer"] else 0.0
                feedback = "Correct answer." if score else f"Expected answer: {question['answer']}."
            elif question["category"] == "Technical" and question.get("answer"):
                evaluation = evaluate_answer_ai(
                    question["question"],
                    answer,
                    question["category"],
                    st.session_state.role,
                    st.session_state.experience,
                    reference_answer=question["answer"],
                )
                score = evaluation["score"]
                feedback = evaluation["feedback"]
            else:
                evaluation = evaluate_answer_ai(
                    question["question"],
                    answer,
                    question["category"],
                    st.session_state.role,
                    st.session_state.experience,
                )
                score = evaluation["score"]
                feedback = evaluation["feedback"]

            save_response(
                interview_id=st.session_state.interview_id,
                question_number=q_index + 1,
                category=question["category"],
                question=question["question"],
                response=str(answer),
                score=score,
                feedback=feedback,
                database=Config.DATABASE,
            )
            st.session_state.q_index += 1
            st.rerun()
        except Exception as exc:
            st.error(f"Could not evaluate/save the answer: {exc}")


def render_admin() -> None:
    st.subheader("Admin Dashboard")
    st.caption("Local demo dashboard. Use environment variables for credentials.")

    with st.form("admin_login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login = st.form_submit_button("Sign in")

    if not login:
        return

    if username != Config.ADMIN_USER or password != Config.ADMIN_PASS:
        st.error("Invalid credentials.")
        return

    summary = get_interview_summary(Config.DATABASE)
    if not summary:
        st.info("No completed interviews yet.")
        return

    st.dataframe(summary, use_container_width=True, hide_index=True)


def main() -> None:
    initialize_session()

    st.title("🤖 AI Interview Screening System")
    st.caption("AI-assisted technical screening with interview scoring and webcam-based monitoring.")

    with st.sidebar:
        st.header("Navigation")
        st.write(f"**Role:** {st.session_state.role or 'Not started'}")
        if st.session_state.started:
            st.write(f"**Question:** {st.session_state.q_index + 1}/{len(st.session_state.questions)}")
        st.divider()
        st.caption("Prototype / portfolio project")

    candidate_tab, interview_tab, admin_tab = st.tabs(
        ["🧑 Candidate", "🎤 Interview", "📊 Admin"]
    )

    with candidate_tab:
        render_candidate_registration()

    with interview_tab:
        render_interview()

    with admin_tab:
        render_admin()


if __name__ == "__main__":
    main()
