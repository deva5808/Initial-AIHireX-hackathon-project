"""Streamlit dashboard for AIHireX."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from aihix.exporter import ExcelExporter
from aihix.logging_config import configure_logging
from aihix.pipeline import AIHireXPipeline

configure_logging()

st.set_page_config(page_title="AIHireX", page_icon="AI", layout="wide")
st.title("AIHireX")
st.caption("Explainable AI-based Intelligent Candidate Discovery System")

jd_file = st.file_uploader("Upload Job Description", type=["txt"])
resume_files = st.file_uploader("Upload Candidate Resumes", type=["pdf"], accept_multiple_files=True)

col_a, col_b, col_c = st.columns(3)
col_a.metric("JD", "Ready" if jd_file else "Waiting")
col_b.metric("Resumes", len(resume_files or []))
col_c.metric("Model", "BGE small")

if st.button("Analyze Candidates", type="primary", disabled=not jd_file or not resume_files):
    try:
        jd_text = jd_file.read().decode("utf-8", errors="ignore")
        progress = st.progress(0, text="Loading AIHireX pipeline")
        pipeline = AIHireXPipeline()
        progress.progress(25, text="Parsing resumes and JD")
        ranked_candidates = pipeline.analyze_uploads(jd_text, resume_files)
        progress.progress(80, text="Preparing leaderboard")

        if not ranked_candidates:
            st.warning("No candidates could be analyzed.")
            st.stop()

        dataframe = pd.DataFrame(
            [
                {
                    "Rank": item["rank"],
                    "Candidate": item.get("name"),
                    "Final Score": item.get("final_score"),
                    "Semantic Score": item.get("semantic_score"),
                    "Risk Score": item.get("risk_score"),
                    "Flags": "; ".join(item.get("flags") or []),
                }
                for item in ranked_candidates
            ]
        )

        st.subheader("Leaderboard")
        st.dataframe(dataframe, use_container_width=True, hide_index=True)

        st.subheader("Explanations")
        for candidate in ranked_candidates:
            with st.expander(f"#{candidate['rank']} {candidate.get('name', 'Candidate')}"):
                st.markdown(candidate.get("explanation", ""))
                flags = candidate.get("flags") or []
                if flags:
                    st.warning("\n".join(f"- {flag}" for flag in flags))
                else:
                    st.success("No suspicious profile flags detected.")

        buffer = BytesIO()
        export_path = Path("data/exports/aihix_ranked_candidates.xlsx")
        ExcelExporter().export(ranked_candidates, export_path)
        buffer.write(export_path.read_bytes())
        buffer.seek(0)
        progress.progress(100, text="Complete")
        st.download_button(
            "Download XLSX Report",
            data=buffer,
            file_name="aihix_ranked_candidates.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as exc:
        st.error(f"Analysis failed: {exc}")
else:
    st.info("Upload a JD text file and one or more PDF resumes to begin.")
