import streamlit as st
from constants import SUBJECT_OPTIONS, STRENGTH_OPTIONS, WEAKNESS_OPTIONS
from database.user_data import save_profile_data, get_profile_data
from user_report import create_pdf
import json

def student_profile():
    st.title("📘 Student Academic Profile")

    # --- Load profile if available ---
    saved_profile = get_profile_data(st.session_state.username)
    if saved_profile:
        try:
            saved_profile = json.loads(saved_profile)
        except Exception:
            saved_profile = {}
    else:
        saved_profile = {}

    # --- Basic Info ---
    st.subheader("Basic Information")
    col1, col2, col3 = st.columns(3)

    with col1:
        year_options = ["1st Year", "2nd Year", "3rd Year", "4th Year", "Other"]
        current_year = st.selectbox(
            "Current Year",
            year_options,
            index=(year_options.index(saved_profile.get("Current Year"))
                   if saved_profile.get("Current Year") in year_options else 0)
        )

    with col2:
        cgpa = st.number_input(
            "Overall % / CGPA",
            min_value=0.0,
            max_value=100.0,
            value=float(saved_profile.get("CGPA", 0.0)),
            step=0.1,
            help="Ex. 80"
        )

    with col3:
        medium_options = ["English", "Tamil", "Other"]
        medium = st.selectbox(
            "Medium",
            medium_options,
            index=(medium_options.index(saved_profile.get("Medium"))
                   if saved_profile.get("Medium") in medium_options else 0)
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        tenth_marks = st.number_input(
            "10th Marks (%)",
            min_value=0.0, max_value=100.0, step=0.1,
            value=float(saved_profile.get("10th Marks", 0.0))
        )
    with col5:
        twelfth_marks = st.number_input(
            "12th Marks (%)",
            min_value=0.0, max_value=100.0, step=0.1,
            value=float(saved_profile.get("12th Marks", 0.0))
        )
    with col6:
        region_options = ["Rural", "Urban"]
        study_region = st.selectbox(
            "Region",
            region_options,
            index=(region_options.index(saved_profile.get("Region"))
                   if saved_profile.get("Region") in region_options else 0)
        )

    # --- Learning Preferences ---
    st.subheader("Learning Preferences")
    col7, col8 = st.columns(2)

    with col7:
        lang_options = ["English", "Tamil", "Both"]
        lang_pref = st.selectbox(
            "Study Language",
            lang_options,
            index=(lang_options.index(saved_profile.get("Language Preference"))
                   if saved_profile.get("Language Preference") in lang_options else 0)
        )

    with col8:
        mode_pref = st.multiselect(
            "Learning Mode",
            ["Videos", "PDFs", "Quizzes", "Practice Problems"],
            default=saved_profile.get("Learning Modes", [])
        )

    # --- Subject Section ---
    st.subheader("Subject Details")

    if "subjects" not in st.session_state:
        if saved_profile.get("Subjects"):
            st.session_state.subjects = [
                {"name": name, "confidence": vals.get("Confidence", 3), "interest": vals.get("Interest", 3)}
                for name, vals in saved_profile["Subjects"].items()
            ]
        else:
            st.session_state.subjects = []

    new_subject = st.selectbox("Select Subject", SUBJECT_OPTIONS, key="subject_to_add")
    if st.button("➕ Add Subject"):
        if new_subject not in [s["name"] for s in st.session_state.subjects]:
            st.session_state.subjects.append({"name": new_subject, "confidence": 3, "interest": 3})

    subject_data = {}
    for subj in st.session_state.subjects:
        with st.expander(f"📖 {subj['name']}", expanded=False):
            c1, c2, c3 = st.columns([1, 1, 0.5])
            with c1:
                confidence = st.slider(
                    f"Confidence (1–100)",
                    min_value=1, max_value=100,
                    value=int(subj.get("confidence", 3)),
                    key=f"{subj['name']}_conf"
                )
            with c2:
                interest = st.slider(
                    f"Interest (1–5)",
                    min_value=1, max_value=5,
                    value=int(subj.get("interest", 3)),
                    key=f"{subj['name']}_int"
                )
            with c3:
                if st.button("🗑 Remove", key=f"remove_{subj['name']}"):
                    st.session_state.subjects = [s for s in st.session_state.subjects if s["name"] != subj["name"]]
                    st.rerun()

            subject_data[subj['name']] = {
                "Confidence": confidence,
                "Interest": interest
            }

    # --- Strengths & Weaknesses ---
    st.subheader("Strengths & Weaknesses")
    col_s, col_w = st.columns(2)

    with col_s:
        strengths = st.multiselect(
            "Select Strengths",
            STRENGTH_OPTIONS,
            default=saved_profile.get("Strengths", [])
        )

    with col_w:
        weaknesses = st.multiselect(
            "Select Weaknesses",
            WEAKNESS_OPTIONS,
            default=saved_profile.get("Weaknesses", [])
        )

    # --- Summary ---
    if st.button("✅ Submit and Download"):

        if len(subject_data) < 3:
            st.info("Please select atleast 3 subjects to continue")
        elif len(strengths) < 3:
            st.info("Please select atleast 3 strengths to continue")
        elif len(weaknesses) < 3:
            st.info("Please select atleast 3 weaknesses to continue")
        else:
            profile = {
                "Current Year": current_year,
                "CGPA": cgpa,
                "Medium": medium,
                "10th Marks": tenth_marks,
                "12th Marks": twelfth_marks,
                "Region": study_region,
                "Language Preference": lang_pref,
                "Learning Modes": mode_pref,
                "Subjects": subject_data,
                "Strengths": strengths,
                "Weaknesses": weaknesses
            }

            save_profile_data(st.session_state.username, profile)
            st.success("Data submitted successfully!")
        
            saved = get_profile_data(st.session_state.username)
            if not saved:
                st.warning("No profile saved for this user.")
                st.stop()

            try:
                profile = json.loads(saved)
            except Exception:
                st.error("Failed to parse saved profile JSON.")
                st.stop()

            pdf_buf = create_pdf(profile)

            st.download_button(
                label="📥 Download Visual PDF Report",
                data=pdf_buf,
                file_name="student_visual_report.pdf",
                mime="application/pdf"
            )

student_profile()
