
import sqlite3
import json

from datetime import datetime
from pathlib import Path

from src.config import DATABASE_PATH, DEFAULT_SETTINGS


# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

def get_connection():

    # Ensure the data directory exists
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to SQLite database
    connection = sqlite3.connect(DATABASE_PATH)

    # Return database connection
    return connection


# ==========================================
# 2. INITIALIZE DATABASE
# ==========================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # Create application settings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            setting_name TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL
        )
    """)

    # Create application sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_time TEXT NOT NULL,
            end_time TEXT,
            duration_seconds REAL DEFAULT 0,
            total_clicks INTEGER DEFAULT 0
        )
    """)

    # Insert default settings if they do not already exist
    for name, value in DEFAULT_SETTINGS.items():

        cursor.execute("""
            INSERT OR IGNORE INTO app_settings
            (setting_name, setting_value)
            VALUES (?, ?)
        """, (name, json.dumps(value)))

    connection.commit()

    connection.close()


# ==========================================
# 3. SAVE A SETTING
# ==========================================

def save_setting(name, value):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO app_settings
        (setting_name, setting_value)
        VALUES (?, ?)
    """, (name, json.dumps(value)))

    connection.commit()

    connection.close()


# ==========================================
# 4. RETRIEVE A SETTING
# ==========================================

def get_setting(name):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT setting_value
        FROM app_settings
        WHERE setting_name = ?
    """, (name,))

    result = cursor.fetchone()

    connection.close()

    if result is None:
        return None

    return json.loads(result[0])


# ==========================================
# 5. RETRIEVE ALL SETTINGS
# ==========================================

def get_all_settings():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT setting_name, setting_value
        FROM app_settings
    """)

    rows = cursor.fetchall()

    connection.close()

    return {
        name: json.loads(value)
        for name, value in rows
    }


# ==========================================
# 6. CREATE A SESSION
# ==========================================

def start_session():

    connection = get_connection()

    cursor = connection.cursor()

    start_time = datetime.now().isoformat(timespec="seconds")

    cursor.execute("""
        INSERT INTO sessions (start_time)
        VALUES (?)
    """, (start_time,))

    session_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return session_id


# ==========================================
# 7. FINISH A SESSION
# ==========================================

def end_session(session_id, total_clicks=0):

    connection = get_connection()

    cursor = connection.cursor()

    end_time = datetime.now().isoformat(timespec="seconds")

    cursor.execute("""
        SELECT start_time
        FROM sessions
        WHERE session_id = ?
    """, (session_id,))

    result = cursor.fetchone()

    if result is None:
        connection.close()
        raise ValueError("Session does not exist.")

    start_time = datetime.fromisoformat(result[0])

    finish_time = datetime.fromisoformat(end_time)

    duration = (finish_time - start_time).total_seconds()

    cursor.execute("""
        UPDATE sessions
        SET end_time = ?,
            duration_seconds = ?,
            total_clicks = ?
        WHERE session_id = ?
    """, (end_time, duration, total_clicks, session_id))

    connection.commit()

    connection.close()

    return duration


# ==========================================
# 8. RETRIEVE SESSION HISTORY
# ==========================================

def get_session_history():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT session_id,
               start_time,
               end_time,
               duration_seconds,
               total_clicks
        FROM sessions
        ORDER BY session_id DESC
    """)

    rows = cursor.fetchall()

    connection.close()

    return rows
