import streamlit as st
from pydantic import ValidationError

from app.schemas import CandidateInput

LABELS = {"resume": "Resume", "job_description": "Job description"}

st.title("AI Interview Coach")

resume = st.text_area("Paste your resume", height=250)
job_description = st.text_area("Paste the job description", height=250)

if st.button("Continue"):
    try:
        data = CandidateInput(resume=resume, job_description=job_description)
    except ValidationError as error:
        st.session_state.pop("candidate", None)
        for issue in error.errors():
            st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
    else:
        st.session_state["candidate"] = data
        st.success("Inputs saved. Ready for the next step.")