import requests
import streamlit as st

from app.api_client import call_api
from app.interview_report import build_interview_report


def next_question() -> None:
    st.session_state["index"] += 1


def show_interview() -> None:
    state = st.session_state
    questions, index = state["questions"], state["index"]
    practice = state["mode"] == "Mock practice"
    st.subheader(state["mode"])
    if index >= len(questions):
        show_review(practice)
        return

    item = questions[index]
    st.caption(f"Question {index + 1} of {len(questions)} · {item['difficulty']}")
    st.write(item["question"])
    answer = st.text_area("Your answer", key=f"answer_{state['run']}_{index}")
    done = index in state["feedback"]
    if not done and st.button("Submit answer"):
        if len(answer.strip()) < 10:
            st.warning("Write a little more, at least 10 characters.")
            return
        state["answers"][index] = answer.strip()[:5000]
        if not practice:  # interview mode: no feedback until the end
            next_question()
            st.rerun()
        try:
            with st.spinner("Reviewing..."):
                state["feedback"][index] = call_api("evaluate", {
                    "question": item["question"], "criteria": item["criteria"],
                    "answer": state["answers"][index]})
        except requests.RequestException:
            st.error("Could not review that answer. Please try again.")
    if index in state["feedback"]:
        review = state["feedback"][index]
        st.success(f"{review['score']}/10. Strength: {review['strength']}")
        st.info(f"Improve: {review['improvement']}")
        st.button("Next", on_click=next_question)


def show_review(practice: bool) -> None:
    state = st.session_state
    questions, answers = state["questions"], state["answers"]
    if "review" not in state:
        # Practice asks first; interview reviews automatically
        if practice and not st.button("Create my report"):
            return
        payload = {**state["candidate"], "items": [
            {**q, "answer": answers[i]} for i, q in enumerate(questions)]}
        try:
            with st.spinner("Reviewing all your answers..."):
                review = call_api("review", payload)
        except requests.RequestException:
            st.error("Could not create the report. Your answers are saved.")
            st.button("Try again")
            return
        for i, scored in state["feedback"].items():  # keep scores already shown
            if i < len(review["reviews"]):
                review["reviews"][i]["score"] = scored["score"]
        state["review"] = review

    review = state["review"]
    scores = [r["score"] for r in review["reviews"]]
    st.metric("Overall score", f"{sum(scores) / max(len(scores), 1):.1f} / 10")
    st.write(review["summary"])
    st.markdown("**Top 3 to work on**")
    for line in review["highlights"][:3]:
        st.markdown(f"- {line}")
    st.download_button("Download interview report (Word)",
                       build_interview_report(questions, answers, review),
                       "interview_report.docx")