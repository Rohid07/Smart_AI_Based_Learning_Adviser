import streamlit as st
import Backend.courses as courses

if "user" not in st.session_state :

    st.write("### Please login First")

else : 

    courses.show_course_
