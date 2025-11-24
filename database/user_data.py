import mysql.connector
from mysql.connector import Error
from constants import *
import pandas as pd
from datetime import date
import json



def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASS,
        database="lazy_learner"
    )


def create_user_table(usertablename):
    """Creates a user-specific progress table with course-title uniqueness."""
    query = f"""
    CREATE TABLE IF NOT EXISTS `{usertablename}` (
        course VARCHAR(225),
        title VARCHAR(500),
        progress INTEGER DEFAULT 10 CHECK (progress >= 0 AND progress <= 100),
        lastProgress integer default 0 ,
        lastUpdateDate date ,
        currentUpdateDate date,
        UNIQUE(course, title)
    );
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        print(f"Table `{usertablename}` created successfully.")
    except Error as e:
        print(f"Error creating table: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()




def bulk_insert_or_update(usertablename, course_title_progress_list):
    """
    Bulk insert or update multiple progress records.
    Format: [("Course1", "Title1", 40), ("Course2", "Title2", 75)]
    """
    query = f"""
    INSERT INTO `{usertablename}` (course, title, progress)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
        progress = VALUES(progress);
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, course_title_progress_list)
        conn.commit()
        print(f"Bulk progress saved for {len(course_title_progress_list)} entries.")
    except Error as e:
        print(f"Error during bulk insert/update: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_user_progress(usertablename, course_table_name):
    """
    Fetch user's progress for a specific course by joining with the course table to get links.
    Joins user progress table and course content table on `title`.
    """
    user_table = f"`{usertablename}`"
    course_table = f"`{course_table_name}`"

    query = f"""
    SELECT u.title, u.progress, c.link, c.mode
    FROM {user_table} AS u
    JOIN {course_table} AS c ON u.title = c.title
    WHERE u.course = %s
    """

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, (course_table_name,))
        results = cursor.fetchall()
        return results  # List of (title, progress, link)
    except Error as e:
        print(f"Error fetching joined progress: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()



def fetch_course_meta(user_table: str, course_table: str):
    """
    Returns the number of progress records for a given course
    from the user's progress table.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = f"""
        SELECT COUNT(*) FROM `{user_table}` 
        WHERE course = %s
        """
        cursor.execute(query, (course_table,))
        count = cursor.fetchone()[0] or 0

        return {"count": count}

    except Error as e:
        print(f"Error fetching course meta: {e}")
        return {"count": 0}

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_new_course(usertablename, course_table_name):
    """
    Fetch titles from course table that are not already present in the user's table
    for the given course, and insert them with progress = 0.
    """
    user_table = f"`{usertablename}`"
    course_table = f"`{course_table_name}`"

    fetch_query = f"""
    SELECT c.title
    FROM {course_table} AS c
    LEFT JOIN {user_table} AS u
        ON c.title = u.title AND u.course = %s
    WHERE u.title IS NULL
    """

    insert_query = f"""
    INSERT INTO {user_table} (course, title, progress)
    VALUES (%s, %s, %s)
    """

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Get titles not in user progress for this course
        cursor.execute(fetch_query, (course_table_name,))
        new_titles = cursor.fetchall()  # list of (title,)

        if not new_titles:
            print("No new content to insert.")
            return

        # Step 2: Prepare entries with progress = 0
        new_entries = [(course_table_name, title[0], 0) for title in new_titles]

        # Step 3: Insert into user progress table
        cursor.executemany(insert_query, new_entries)
        conn.commit()
        print(f"Inserted {len(new_entries)} new items into user progress table.")

    except Error as e:
        print(f"Error updating new course entries: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()



def update_progress(usertablename, course, title, new_progress):
    """Update progress for a specific course-title and maintain history columns."""

    print("Trying to update progress for:", usertablename, 
          "Course:", course, "Title:", title, "Progress:", new_progress)

    table_name = f"{usertablename}"
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Fetch current progress and currentUpdateDate
        fetch_query = f"""
        SELECT progress, currentUpdateDate
        FROM `{table_name}`
        WHERE course = %s AND title = %s
        """
        cursor.execute(fetch_query, (course, title))
        result = cursor.fetchone()

        if not result:
            print("No matching course-title found.")
            return

        old_progress, old_current_date = result

        # Step 2: Update row with new values
        update_query = f"""
        UPDATE `{table_name}`
        SET 
            progress = %s,
            lastProgress = %s,
            lastUpdateDate = %s,
            currentUpdateDate = %s
        WHERE course = %s AND title = %s
        """
        cursor.execute(update_query, (
            new_progress,
            old_progress,
            old_current_date,
            date.today(),
            course,
            title
        ))

        conn.commit()
        print("Progress updated successfully.")

    except Error as e:
        print(f"Error updating progress: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

from datetime import date

def update_progress(usertablename, course, title, new_progress):
    """Update progress for a specific course-title and maintain history columns."""

    print("Trying to update progress for:", usertablename, 
          "Course:", course, "Title:", title, "Progress:", new_progress)

    table_name = f"{usertablename}"
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Step 1: Fetch current progress and currentUpdateDate
        fetch_query = f"""
        SELECT progress, currentUpdateDate
        FROM `{table_name}`
        WHERE course = %s AND title = %s
        """
        cursor.execute(fetch_query, (course, title))
        result = cursor.fetchone()

        if not result:
            print("No matching course-title found.")
            return

        old_progress, old_current_date = result

        # Step 2: Update row with new values
        update_query = f"""
        UPDATE `{table_name}`
        SET 
            progress = %s,
            lastProgress = %s,
            lastUpdateDate = %s,
            currentUpdateDate = %s
        WHERE course = %s AND title = %s
        """
        cursor.execute(update_query, (
            new_progress,
            old_progress,
            old_current_date,
            date.today(),
            course,
            title
        ))

        conn.commit()
        print("Progress updated successfully.")

    except Error as e:
        print(f"Error updating progress: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_all_topics():
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall() if not  "user" in  table[0]]  # extract names

        return {"success": True, "tables": tables}
    except Error as e:
        return {"success": False, "message": str(e)}
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_all_users():


    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT username from user")
        users = [row[0] for row in cursor.fetchall()] 

        return {"success": True, "users": users}
    except Error as e:
        return {"success": False, "message": str(e)}
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def get_progress_for_course(usertablename, course):


    query = f"""
    SELECT 
        COALESCE(u.progress, 0) AS progress
    FROM `{course}` m
    LEFT JOIN `{usertablename}` u 
        ON u.title = m.title AND u.course = %s
"""


    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query,(course,))

        course_vec = [float(row[0]) for row in cursor.fetchall()]
        if("2" in usertablename):
            print(course_vec)
        return course_vec
    except Error as e:
        print(f"Error fetching progress vector: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_all_course_all_title_df(topics):

    topics_col = []
    title_col = []

    for topic in topics :

        query = f"SELECT title FROM {topic}"
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            
            for row in cursor.fetchall():
                title_col.append(row[0])
                topics_col.append(topic)
        
        except Error as e:
            print(f"Error fetching titles from topic: {topic}")
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
    
    df = pd.DataFrame({
        "topic" : topics_col,
        "title" : title_col
    })

    print("Fetched titles for each course : ",df)

    return df
        



def get_user_progress_vector():

    topics = get_all_topics()["tables"]
    users = get_all_users()["users"]
    
    user_matrix = []
    for user in users:
        vector = []
        usertable = "user_" + user

        for topic  in topics:

            vector = vector + get_progress_for_course(usertable,topic)
        
        user_matrix.append(vector)
    

        

    
    return [ pd.DataFrame( {
        "username" : users,
        "vector" : user_matrix,
    }), get_all_course_all_title_df(topics)]


def save_profile_data(username: str, profile_json: dict):
    """
    Update profile_data column in user table with JSON for the given username.
    
    :param username: The username in the user table
    :param profile_json: The profile data dictionary to store as JSON
    """
    try:
        
        conn = get_connection()
        cursor = conn.cursor()

        # Convert dict to JSON string
        profile_data_str = json.dumps(profile_json)

        # Update query
        query = """
        UPDATE user 
        SET profile_data = %s
        WHERE username = %s
        """
        cursor.execute(query, (profile_data_str, username))
        conn.commit()

        print(f"✅ Profile data saved for {username}")

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



def get_profile_data(username: str) -> dict:
    
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        SELECT profile_data
        FROM user
        WHERE username = %s
        """
        cursor.execute(query, (username,))
        result = cursor.fetchone()

        if result and result[0]:
            return (result[0])  # Convert JSON string back to dict
        else:
            return None

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()





