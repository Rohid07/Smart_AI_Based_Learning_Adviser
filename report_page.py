import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
import plotly.express as px
from datetime import datetime
from constants import *


# -------------------------
# Database Connection
# -------------------------
def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASS,
        database="lazy_learner"
    )


# -----------------------------
# Fetch data from user table
# -----------------------------
def fetch_user_data(table_name):
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"SELECT * FROM `{table_name}`")
        data = cursor.fetchall()
        df = pd.DataFrame(data)
        return df
    except Error as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# -----------------------------
# Streamlit App
# -----------------------------
st.set_page_config("User Progress Dashboard", layout="wide")
st.title("📊 User Progress Dashboard")

user_table = st.session_state.usertablename

if user_table:
    df = fetch_user_data(user_table)

    if df.empty:
        st.warning("No data found or error in fetching.")
    else:
        # Convert dates
        df["lastUpdateDate"] = pd.to_datetime(df["lastUpdateDate"], errors='coerce')
        df["currentUpdateDate"] = pd.to_datetime(df["currentUpdateDate"], errors='coerce')

        st.success(f"Data fetched from `{user_table}` successfully.")

        # Sidebar Filters
        st.sidebar.header("🔍 Filters")
        course_filter = st.sidebar.selectbox("Filter by Course", options=["All"] + sorted(df["course"].dropna().unique().tolist()))
        filtered_df = df if course_filter == "All" else df[df["course"] == course_filter]

        # -----------------------------
        # Main Table (Filtered)
        # -----------------------------
        st.subheader("📄 Filtered Progress Data")
        st.dataframe(filtered_df, use_container_width=True, height=300)

        # -----------------------------
        # INSIGHT 1: Progress Comparison
        # -----------------------------
        st.subheader("📈 Progress Comparison (Before vs After)")

        comparison_df = filtered_df.melt(
            id_vars=["course", "title"],
            value_vars=["lastProgress", "progress"],
            var_name="Type",
            value_name="Value"
        )

        fig_compare = px.bar(
            comparison_df,
            x="title",
            y="Value",
            color="Type",
            barmode="group",
            title="Progress Comparison per Topic",
            height=500
        )
        st.plotly_chart(fig_compare, use_container_width=True)

        # -----------------------------
        # INSIGHT 2: Update Timeline
        # -----------------------------
        st.subheader("📅 Update Timeline (All Updates)")
        timeline_df = filtered_df.dropna(subset=["currentUpdateDate"]).sort_values(by="currentUpdateDate")

        fig_timeline = px.scatter(
            timeline_df,
            x="currentUpdateDate",
            y="progress",
            color="course",
            hover_data=["title"],
            title="Progress over Time"
        )
        st.plotly_chart(fig_timeline, use_container_width=True)

        # -----------------------------
        # INSIGHT 3: Progress Distribution
        # -----------------------------
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📊 Progress Distribution")
            fig_hist = px.histogram(
                filtered_df,
                x="progress",
                nbins=10,
                title="Distribution of Progress",
                color="course"
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        # -----------------------------
        # INSIGHT 4: Avg Progress per Course
        # -----------------------------
        with col2:
            st.markdown("### 📈 Average Progress per Course")
            avg_course = filtered_df.groupby("course")["progress"].mean().reset_index().sort_values(by="progress", ascending=False)
            fig_avg = px.bar(avg_course, x="course", y="progress", title="Average Progress by Course")
            st.plotly_chart(fig_avg, use_container_width=True)

        # -----------------------------
        # INSIGHT 5: Most Updated Topics
        # -----------------------------
        st.markdown("### 🔁 Most Updated Topics")

        # Calculate how much each topic changed
        update_diff = filtered_df.copy()
        update_diff["progress_delta"] = update_diff["progress"] - update_diff["lastProgress"]
        update_diff = update_diff[update_diff["progress_delta"] > 0]
        top_updated = update_diff.sort_values(by="progress_delta", ascending=False).head(5)

        fig_top_updates = px.bar(
            top_updated,
            x="title",
            y="progress_delta",
            color="course",
            title="Top 5 Updated Topics"
        )
        st.plotly_chart(fig_top_updates, use_container_width=True)

        # -----------------------------
        # INSIGHT 6: Recent Activity Table
        # -----------------------------
        st.markdown("### ⏱️ Recently Updated Topics")
        recent_df = filtered_df.sort_values(by="currentUpdateDate", ascending=False).head(5)
        st.dataframe(recent_df[["course", "title", "progress", "lastProgress", "currentUpdateDate"]], use_container_width=True)
