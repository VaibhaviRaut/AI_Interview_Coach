

# VERSION 2 CODE:

import requests
import streamlit as st
from pydantic import ValidationError

from app.extract import extract_text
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
    response = requests.post(API_URL, json=candidate.model_dump(), timeout=90)
    response.raise_for_status()
    return response.json()


def show_results(result: dict) -> None:
    st.subheader("Skills shown in your resume")
    st.write(", ".join(result["demonstrated_skills"]) or "None found")

    st.subheader("Potential gaps")
    gaps = [r for r in result["requirements"] if not r["evidenced"]]
    if not gaps:
        st.write("No gaps found in this comparison.")
    for gap in gaps:
        st.text(f"{gap['skill']}: not evidenced in resume")

    st.subheader("Requirements your resume supports")
    for item in result["requirements"]:
        if item["evidenced"]:
            st.text(f"{item['skill']}: {item['evidence']}")


def main() -> None:
    st.title("AI Interview Coach")
    resume = read_upload("Upload your resume")
    job_description = read_job_description()
    if not st.button("Analyze skills"):
        return
    try:
        candidate = CandidateInput(resume=resume, job_description=job_description)
    except ValidationError as error:
        for issue in error.errors():
            st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
        return
    try:
        with st.spinner("Analyzing..."):
            result = request_analysis(candidate)
    except requests.RequestException:
        st.error("Could not get an analysis. Is the API running?")
        return
    show_results(result)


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