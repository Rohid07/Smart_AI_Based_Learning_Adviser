import mysql.connector
from mysql.connector import Error
import bcrypt
import re

from database.PREPERED_QUERIES import CREATE_TOPIC
from constants import *
import streamlit as st


# -------------------------
# Database Connection
# -------------------------
def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,      # change if needed
        user=MYSQL_USER,           # your DB user
        password=MYSQL_PASS,  # your DB password
        database="lazy_learner"     # your DB name
    )

# -------------------------
# Create User
# -------------------------
def create_user(username, email, password):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO `user` (username, email, password) VALUES (%s, %s, %s)"
        cursor.execute(sql, (username, email, password))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print("Error creating user:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------
# Get User by ID
# -------------------------
def get_user_by_id(user_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM `user` WHERE id = %s"
        cursor.execute(sql, (user_id,))
        return cursor.fetchone()
    except Error as e:
        print("Error fetching user:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------
# Get User by Username
# -------------------------
def get_user_by_username(username):

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM `user` WHERE username = %s"
        cursor.execute(sql, (username,))
        return cursor.fetchone()
    except Error as e:
        print("Error fetching user:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------
# Get All Users
# -------------------------
def get_all_users():

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM `user`"
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        print("Error fetching users:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()


def update_user(user_id, username=None, email=None, password=None):

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        fields = []
        values = []
        
        if username:
            fields.append("username=%s")
            values.append(username)
        if email:
            fields.append("email=%s")
            values.append(email)
        if password:
            fields.append("password=%s")
            values.append(password)

        values.append(user_id)
        sql = f"UPDATE `user` SET {', '.join(fields)} WHERE id=%s"
        cursor.execute(sql, tuple(values))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        print("Error updating user:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------
# Delete User
# -------------------------
def delete_user(user_id):

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM `user` WHERE id = %s"
        cursor.execute(sql, (user_id,))
        conn.commit()
        return cursor.rowcount
    except Error as e:
        print("Error deleting user:", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

def signup_user(username, email, password,isadmin_user = False):

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()


        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            return {"success": False, "message": "Invalid email format"}

        # ✅ Check if username already exists
        cursor.execute("SELECT id FROM `user` WHERE username=%s", (username,))
        if cursor.fetchone():
            return {"success": False, "message": "Username already exists"}

        # ✅ Check if email already exists
        cursor.execute("SELECT id FROM `user` WHERE email=%s", (email,))
        if cursor.fetchone():
            return {"success": False, "message": "Email already registered"}

        # ✅ Hash password
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        sql = "INSERT INTO `user` (username, email, password, isadmin) VALUES (%s, %s, %s,   %s)"
        cursor.execute(sql, (username, email, hashed_pw.decode('utf-8'), isadmin_user))
        conn.commit()

        return {"success": True, "message": "User registered successfully", "user_id": cursor.lastrowid}
    
    except Error as e:
        print(e)
        return {"success": False, "message": str(e)}
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------
# Login User
# -------------------------
def login_user(username, password):



    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        sql = "SELECT * FROM `user` WHERE username=%s"
        cursor.execute(sql, (username,))
        user = cursor.fetchone()

        if not user:
            return {"success": False, "message": "User not found"}

        # Verify password
        if bcrypt.checkpw(password.encode('utf-8'), user["password"].encode('utf-8')):
            return {"success": True, "message": "Login successful", "user": user}
        else:
            return {"success": False, "message": "Invalid password"}
    except Error as e:
        return {"success": False, "message": str(e)}
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()
    

def is_admin(username) :
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT isadmin FROM user WHERE username = %s", (username,))
        result = cursor.fetchall()[0][0] 

        return result
    except Error as e:
        print("Error occrured ",e)
        return False
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def delete_topic(topic_name):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DROP TABLE " + topic_name)
        conn.commit()
    except Error as e:
        print("Error occrured ",e)
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def  create_topic(topic_name):
    conn = None
    cursor = None
    try:    
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(CREATE_TOPIC.format(topic_name))
        conn.commit()
        return True
    except Error as e:
        print("Error occrured ",e)
        return False
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()




def write_into_topic(topic,input_list):
    
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO " + topic + " (title,mode,link)  VALUES (%s, %s, %s) "
        cursor.executemany(query, input_list)
        conn.commit()
        return True
    except Error as e:
        print("Error while inserting into topic :", e)
        return False
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()
            

def get_all_links(topic):
    
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "   SELECT link FROM  " + topic
        cursor.execute(query)
        links = [ row[0] for row in cursor.fetchall()]
        return links
    
    except Error as e:
        print("Error while fetching links :", e)
    finally:
        if conn is not None and  conn.is_connected():
            cursor.close()
            conn.close()




