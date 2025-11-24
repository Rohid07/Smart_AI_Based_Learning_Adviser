from database.operations import is_admin
import streamlit as st

# Initialize session
if "username" not in st.session_state:
    st.session_state.username = None
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# Navigation
if not st.session_state.logged_in:
    pages = {
        "Your account": [
            st.Page("login.py", title="Login/Signin"),
        ]
    }
else:
    pages = {
        "Resources": [
            st.Page("courses.py", title="All Courses"), 
        ],
        "Report" : [
            st.Page("report_page.py", title="Personal Report"),
            st.Page("user_form.py", title="User Info"),
        ]
    }
    if is_admin(st.session_state.username):
        pages["Admin Usage"] = [
            st.Page("Admin_activity.py", title="Admin page")
        ]

pg = st.navigation(pages, position="top")
pg.run()
