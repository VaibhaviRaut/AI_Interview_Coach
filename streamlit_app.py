
# VERSION 4 CODE: 
# Find Version 2 and 3 in github changes. 

import altair as alt
import pandas as pd
import requests
import streamlit as st
from pydantic import ValidationError

from app.ats import ats_check
from app.extract import extract_text
from app.report import build_report
from app.schemas import CandidateInput

LABELS = {"resume": "Resume", "job_description": "Job description"}
API_URL = "http://127.0.0.1:8000/analyze"


def read_upload(label: str) -> str:
    file = st.file_uploader(label, type=["pdf", "docx"])
    if file is None:
        return ""
    try:
        text = extract_text(file.name, file.getvalue())
    except Exception:
        st.error("Could not read this file. Try another PDF or .docx.")
        return ""
    if not text.strip():
        st.warning("No text found. A scanned PDF won't work yet.")
    return text


def read_job_description() -> str:
    choice = st.radio("Job description", ["Paste text", "Upload file"], horizontal=True)
    if choice == "Paste text":
        return st.text_area("Paste the job description", height=250)
    return read_upload("Upload the job description")


def request_analysis(candidate: CandidateInput) -> dict:
    response = requests.post(API_URL, json=candidate.model_dump(), timeout=180)
    response.raise_for_status()
    return response.json()


def show_results(result: dict) -> None:
    items = result["requirements"]
    if not items:
        st.warning("No requirements found in the job description.")
        return
    met = sum(r["evidenced"] for r in items)
    resume = st.session_state["resume"]
    ats = ats_check(resume, items)
    left, right = st.columns(2)
    left.metric("Requirements evidenced", f"{met} of {len(items)}")
    right.metric("ATS estimate", f"{ats['score']}/100")

    table = pd.DataFrame(items)
    table["status"] = table["evidenced"].map({True: "Evidenced", False: "Not evidenced"})
    groups = table.groupby(["category", "status"], as_index=False).agg(
        count=("skill", "size"), skills=("skill", ", ".join))
    chart = alt.Chart(groups).mark_bar().encode(
        y=alt.Y("category:N", title=None),
        x=alt.X("count:Q", title="Number of skills", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("status:N", title=None, scale=alt.Scale(
            domain=["Evidenced", "Not evidenced"], range=["#2e9e6b", "#e8913a"])),
        tooltip=[alt.Tooltip("status:N", title="Status"), alt.Tooltip("skills:N", title="Skills")],
    )
    st.altair_chart(chart, use_container_width=True)
    # Also listed as text, so nothing depends on hovering
    for category, group in table.groupby("category"):
        with st.expander(f"{category}: {group['evidenced'].sum()} of {len(group)} evidenced"):
            for row in group.itertuples():
                st.text(f"{'✅' if row.evidenced else '⬜'} {row.skill}")

    st.subheader("Focus on these first")
    gaps = sorted((r for r in items if not r["evidenced"]), key=lambda r: not r["must_have"])
    for gap in gaps[:5]:
        st.markdown(f"- **{gap['skill']}**: not evidenced in resume")

    st.download_button("Download full report (Word)", build_report(result, ats), "skill_gap_report.docx")


def run_analysis(resume: str, job_description: str) -> None:
    st.session_state.pop("result", None)
    try:
        candidate = CandidateInput(resume=resume, job_description=job_description)
    except ValidationError as error:
        for issue in error.errors():
            st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
        return
    try:
        with st.spinner("Analyzing..."):
            st.session_state["result"] = request_analysis(candidate)
            st.session_state["resume"] = candidate.resume
    except requests.RequestException:
        st.error("Could not get an analysis. Is the API running?")


def main() -> None:
    st.title("AI Interview Coach")
    resume = read_upload("Upload your resume")
    job_description = read_job_description()
    if st.button("Analyze skills"):
        run_analysis(resume, job_description)
    if "result" in st.session_state:
        show_results(st.session_state["result"])


if __name__ == "__main__":
    main()








# Basic Version Code: 

# import streamlit as st
# from pydantic import ValidationError

# from app.extract import extract_text
# from app.schemas import CandidateInput

# LABELS = {"resume": "Resume", "job_description": "Job description"}

# st.title("AI Interview Coach")



# def read_upload(label: str) -> str:
#     file = st.file_uploader(label, type=["pdf", "docx"])
#     if file is None:
#         return ""
#     try:
#         text = extract_text(file.name, file.getvalue())
#     except Exception:
#         st.error("Could not read this file. Try another PDF or .docx.")
#         return ""
#     if not text.strip():
#         st.warning("No text found. A scanned PDF won't work yet.")
#     return text


# def read_job_description() -> str:
#     choice = st.radio("Job description", ["Paste text", "Upload file"], horizontal=True)
#     if choice == "Paste text":
#         return st.text_area("Paste the job description", height=250)
#     return read_upload("Upload the job description")


# def save_inputs(resume: str, job_description: str) -> None:
#     try:
#         data = CandidateInput(resume=resume, job_description=job_description)
#     except ValidationError as error:
#         st.session_state.pop("candidate", None)
#         for issue in error.errors():
#             st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
#     else:
#         st.session_state["candidate"] = data
#         st.success("Inputs saved. Ready for the next step.")


# def main() -> None:
#     st.title("AI Interview Coach")
#     resume = read_upload("Upload your resume")
#     job_description = read_job_description()
#     if st.button("Continue"):
#         save_inputs(resume, job_description)


# if __name__ == "__main__":
#     main()






# # Verison 1 Code: 

# # resume = read_upload("Upload your resume")

# # jd_choice = st.radio("Job description", ["Paste text", "Upload file"], horizontal=True)
# # if jd_choice == "Paste text":
# #     job_description = st.text_area("Paste the job description", height=250)
# # else:
# #     job_description = read_upload("Upload the job description")

# # if st.button("Continue"):
# #     try:
# #         data = CandidateInput(resume=resume, job_description=job_description)
# #     except ValidationError as error:
# #         st.session_state.pop("candidate", None)
# #         for issue in error.errors():
# #             st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
# #     else:
# #         st.session_state["candidate"] = data
# #         st.success("Inputs saved. Ready for the next step.")