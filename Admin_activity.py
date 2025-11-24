import streamlit as st
from database.operations import *
from database.user_data import get_all_topics
from gemini_operations import add_new_content
import time

# ------------------ Session Defaults ------------------
if "username" not in st.session_state:
    st.session_state.username = None
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ------------------ Custom CSS ------------------
st.markdown("""
<style>
/* ===== Base Theme ===== */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #1e293b;
    color: #f8fafc;
    font-family: 'Segoe UI', sans-serif;
}
h1, h2, h3, h4, h5, h6, .stMarkdown p { 
    color: #f1f5f9 !important; 
}

/* ===== Form Labels ===== */
label, .stSelectbox label, .stTextInput label, .stNumberInput label, .stTextArea label {
    color: #f1f5f9 !important;
    font-weight: 600;
}


/* ===== Buttons ===== */
.stButton button {
    width: 100%;
    background: #3b82f6;
    color: white !important;
    border: 0;
    border-radius: 12px;
    padding: 10px 16px;
    font-weight:700;
    transition: transform .2s ease, box-shadow .2s ease;
}
.stButton button:hover { 
    transform: translateY(-2px); 
    box-shadow: 0 12px 28px rgba(0,0,0,0.25); 
}


""", unsafe_allow_html=True)


# ------------------ Page ------------------
st.markdown("## 🛠 Admin Dashboard")

topics = get_all_topics()["tables"]

columns = st.columns(4, gap="large")

with columns[0]:
    st.markdown("### Remove a Topic")
    to_be_deleted = st.selectbox("### Topic", options=topics)
    if(to_be_deleted is not None):
        if(st.button("Delete " + to_be_deleted)):
            delete_topic(to_be_deleted)
            st.success("Topic " + to_be_deleted + " deleted ")
            time.sleep(3)
            st.rerun()

with columns[1]:
    st.markdown("### Create New Topic")
    new_topic = st.text_input("Topic Name", placeholder="Enter a topic name...")

    if st.button("Create Topic"):
        if not new_topic:
            st.warning("Please enter a topic name!")
        elif new_topic in topics:
            st.warning("Topic already exists!")
        else:
            try:
                successs = create_topic(new_topic)
                if(successs):
                    st.success(f"Topic '{new_topic}' created successfully!")
                    time.sleep(3)
                    st.rerun()
                else:
                    st.error(f"Error creating topic")

            except Exception as e:
                st.error(f"Error creating topic: {e}")


with columns[2]:

    st.markdown("### Add contents to Topic")
    contnet_topic = st.selectbox("### Select Topic", options=topics)
    if(st.button("Add new contents ")):

        with st.spinner("Please wait, adding AI powered contents :)"):
            content_result = add_new_content(contnet_topic)
        
        
        if(content_result == False):
            st.info("Can not add new content, try some other time or try with new api key")
        else:
            st.success("New content succcessfully added")

            

# ------------------ Future Expansion ------------------
def json_to_list(topic):
    pass