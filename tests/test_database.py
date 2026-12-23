
from src.database import (
    initialize_database,
    get_all_settings,
    save_setting,
    get_setting,
    start_session,
    end_session,
    get_session_history
)


# 1. Initialize the database
initialize_database()

print("Database initialized successfully!")


# 2. Display default settings
print("\nDefault settings:")

settings = get_all_settings()

for name, value in settings.items():
    print(f"{name}: {value}")


# 3. Test updating a setting
save_setting("cursor_sensitivity", 1.5)

print("\nUpdated sensitivity:",
      get_setting("cursor_sensitivity"))


# 4. Test creating a session
session_id = start_session()

print("\nSession started. ID:", session_id)


# 5. Test finishing the session
duration = end_session(session_id, total_clicks=5)

print("Session finished.")
print("Duration:", duration, "seconds")


# 6. Display session history
print("\nSession history:")

history = get_session_history()

for session in history:
    print(session)


print("\nAll database tests completed!")
