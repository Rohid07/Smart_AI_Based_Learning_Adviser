import streamlit as st
from database.operations import *
from database.user_data import create_user_table

st.set_page_config(page_title="Login / Sign Up", layout="centered")

# Always put this at the very top of every script
if "username" not in st.session_state:
    st.session_state.username = None
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False



st.markdown("""
<style>
/* Global dark theme */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #1e293b;
    color: #f8fafc;
    font-family: 'Segoe UI', sans-serif;
}

/* Headings & text */
h1, h2, h3, h4, h5, h6, label, .stMarkdown p { 
    color: #f1f5f9 !important; 
}

/* Input fields */
input, textarea, select {
    background-color: #334155 !important;
    color: #f8fafc !important;
    border: 1px solid #475569 !important;
    border-radius: 8px !important;
    padding: 10px !important;
}
input:focus, textarea:focus, select:focus {
    border-color: #3b82f6 !important;
    outline: none !important;
}

/* Buttons */
.stButton>button {
    width: 100%;
    background: #3b82f6;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px;
    font-weight: 600;
    transition: 0.25s ease;
}
.stButton>button:hover {
    background: #2563eb;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}

/* Tabs */
.stTabs [role="tab"] {
    background: #334155 !important;
    color: #f1f5f9 !important;
    border-radius: 8px !important;
    padding: 10px 20px !important;
}
.stTabs [role="tab"][aria-selected="true"] {
    background: #3b82f6 !important;
    color: white !important;
}

/* Links */
.link a {
    color: #3b82f6 !important;
    text-decoration: none;
}
.link a:hover {
    text-decoration: underline;
}
</style>
""", unsafe_allow_html=True)


tab1, tab2 = st.tabs(["🔑 Login", "📝 Sign Up"])

with tab1:
    st.markdown("## 👋 Welcome Back", unsafe_allow_html=True)

    username = st.text_input("👤 Username")
    password = st.text_input("🔒 Password", type="password")

    st.markdown("<div class='link'><a href='#'>Forgot Password?</a></div>", unsafe_allow_html=True)

    if st.button("Log In"):
        result = login_user(username, password)
        if result["success"]:
            st.success("✅ Login successful! Use the top nav to continue.")

            st.session_state.username = username
            st.session_state.usertablename = "user_" + username
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error(result["message"])


with tab2:
    st.markdown("## 🆕 Create Account", unsafe_allow_html=True)

    new_user = st.text_input("👤 Choose a Username")
    new_email = st.text_input("📧 Email Address")
    new_pass = st.text_input("🔑 Choose a Password", type="password")
    confirm_pass = st.text_input("🔑 Confirm Password", type="password")
    
    if st.button("Sign Up"):
        if new_pass != confirm_pass:
            st.error("❌ Passwords do not match!")
        else:
            result = signup_user(new_user, new_email, new_pass)
            if result["success"]:
                st.success(f"🎉 Account created successfully for {new_user}!")

                st.session_state.username = new_user   # or new_user
                st.session_state.usertablename = "user_" + new_user
                st.session_state.logged_in = True
                create_user_table(st.session_state.usertablename)
                st.rerun()
            else:
                st.error(result["message"])
