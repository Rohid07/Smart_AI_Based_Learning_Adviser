import re
import math
import streamlit as st
from database.operations import get_connection
from database.user_data import get_user_progress, fetch_course_meta, get_new_course, update_progress, get_all_topics
from collaborative_filtering import getRecommendation
from mysql.connector import Error



def getUserTableName():

    return st.session_state.usertablename

def getUserName():

    return st.session_state.username

st.set_page_config(layout="wide", page_title="Course Explorer", page_icon="🎓")

# ------------------ Custom CSS for Modern UI ------------------

st.markdown("""
<style>
    /* Global background */
    .stApp {
        background: linear-gradient(135deg, #1f1f29, #2a2a38);
        color: #FAFAFA;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #18181f;
        border-right: 1px solid #333;
    }

    /* Title */
    .main h1 {
        text-align: center;
        font-size: 2.5em !important;
        background: linear-gradient(90deg, #89CFF0, #FFB347);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        margin-bottom: 30px;
    }

    /* ----------- Course cards (main grid) ----------- */
    .course-card {
        background: #2d2d3a;
        border-radius: 16px;
        padding: 20px;
        text-align: left;
        box-shadow: 0 6px 16px rgba(0,0,0,0.3);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        border: 1px solid #444;
        height: 120px;
        display: flex;
        margin-bottom : 20px;
        flex-direction: column;
        justify-content: center;
    }
    .course-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 12px 24px rgba(0,0,0,0.4);
        border: 1px solid #89CFF0;
    }

    .course-title {
        font-size: 1.2em;
        font-weight: 700;
        margin-bottom: 8px;
        color: #ffffff;
    }

    .course-meta {
        font-size: 0.9em;
        color: #b0b0b0;
        margin-bottom: 15px;
    }

    /* ----------- Detail cards (inside course detail page) ----------- */
            
    .detail-card {
    background: #1e1e2f;
    border-radius: 14px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: 1px solid #333;

    /* spacing fixes */
    margin: 8px;               /* ✅ space between cards */
    min-height: 100px;         /* ✅ flexible height if title wraps */
    display: flex;
    justify-content: center;
    align-items: center;
}

    }
    .detail-card:hover {
        transform: translateY(-5px) scale(1.01);
        box-shadow: 0 8px 18px rgba(0,0,0,0.35);
        border: 1px solid #FFB347;
    }

    .detail-card a {
        text-decoration: none !important;
        font-size: 1.05em;
        font-weight: 600;
        color: #89CFF0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        width: 100%;
    }
    .detail-card a:hover {
        color: #FFB347;
    }

    /* Explore button */
    div[data-testid="stButton"] > button {
        width: 100%;
        border-radius: 10px;
        background: linear-gradient(90deg, #89CFF0, #6A5ACD);
        color: white;
        font-size: 1em;
        font-weight: 600;
        border: none;
        height: 45px;
        transition: all 0.2s ease-in-out;
    }
    div[data-testid="stButton"] > button:hover {
        background: linear-gradient(90deg, #6A5ACD, #FFB347);
        transform: scale(1.03);
    }

            
            /* Difficulty badge */
    .difficulty {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8em;
        font-weight: 600;
        margin-top: 10px;
        color: white;
    }

    /* Colors for modes */
    .easy {
        background-color: #28a745;   /* green */
    }
    .medium {
        background-color: #ffc107;   /* yellow */
        color: #000;                 /* dark text on yellow */
    }
    .hard {
        background-color: #dc3545;   /* red */
    }
            
            

</style>
""", unsafe_allow_html=True)





# ------------------ Session Defaults ------------------
if "active_course" not in st.session_state:
    st.session_state.active_course = None


# ------------------ Helpers -----------------


def _prettify_topic(name: str) -> str:
    return re.sub(r"_+", " ", name).title()




@st.cache_data(ttl=60)
def list_courses():
    res = get_all_topics()
    return res["tables"]

# ------------------ UI ------------------
def show_courses_grid_improved():
    st.title("Explore Courses")

    tables = list_courses()
    cols_per_row = 3
    rows = math.ceil(len(tables) / cols_per_row)

    for r in range(rows):
        cols = st.columns(cols_per_row)
        for i, col in enumerate(cols):
            idx = r * cols_per_row + i
            if idx >= len(tables):
                break

            tname = tables[idx]
            pretty = _prettify_topic(tname)
            meta = fetch_course_meta(getUserTableName(),tname)

            with col:
                
                with st.container():

                    st.markdown(f"""
                    <div class="course-card">
                        <div class="course-title">{pretty}</div>
                        <div class="course-meta">{meta['count']} items</div>

                        """, unsafe_allow_html=True)

                    if st.button("Explore", key=f"btn_{tname}"):
                        st.session_state.active_course = tname
                        st.rerun()

                    st.markdown("</div>", unsafe_allow_html=True)  # close card div

    st.title("Recommendations for you")

    st.markdown(
    "<p style='color:red;'>Note that recommendations are susceptible to change with each refresh!</p>",
    unsafe_allow_html=True
    )

    try:
        recommendations = getRecommendation(getUserName())

        with st.spinner("Fetching Similar Users :)"):

            if recommendations.empty:
                st.warning("No recommendations available for this user.")
            else:
                st.subheader(f"Recommended Courses for '{getUserName()}':")
                st.dataframe(recommendations)
    
    except Exception as e:
        st.error(f"An error occurred while fetching recommendations: {e}")

    
    


def get_progress(update_title,titles,progresses):

    for i in range(0,len(titles)):
        if(titles[i] == update_title):
            return progresses[i]

def show_course_detail(course_table: str):


    pretty = _prettify_topic(course_table)
    st.title(f"📘 {pretty}")

    meta = fetch_course_meta(getUserTableName(),course_table)
    st.caption(f"{meta['count']} resources")

    if st.button("⬅ Back to all courses"):
        st.session_state.active_course = None
        st.rerun()

    data = get_user_progress(getUserTableName() ,course_table)

    titles = [row[0] for row in data]
    progresses = [row[1] for row in data]
    with st.popover("Update progress"):

        update_title = st.selectbox("Select title",titles)

        current_progress = get_progress(update_title,titles,progresses)

        current_progress =  st.slider("current progress",value=current_progress,max_value=100)    

        if(st.button("Update")):

            update_progress(getUserTableName(),course_table,update_title,current_progress)
            st.rerun()



    # Grid display for course items
    cols_per_row = 3
    rows = math.ceil(len(data) / cols_per_row)

    for r in range(rows):
        cols = st.columns(cols_per_row)
        for i, col in enumerate(cols):
            idx = r * cols_per_row + i
            if idx >= len(data):
                break

            row = data[idx]
            difficulty = row[3].lower()  # easy/medium/hard 

            with col:
                st.markdown(f"""
                    <div class="detail-card">
                        <a href="{row[2]}" target="_blank">{row[0]  }</a>
                        <div class="difficulty {difficulty}">{difficulty.title() + " : " +str( row[1]) + "%"}</div>
                    </div>
                    """, unsafe_allow_html=True)
    
    if(st.button("Get More Courses")) :
        get_new_course(getUserTableName(),course_table)
    




# ------------------ Router ------------------
if st.session_state.active_course:
    show_course_detail(st.session_state.active_course)
else:
    show_courses_grid_improved()
