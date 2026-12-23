
from src.config import (
    APP_NAME,
    BASE_DIR,
    MODEL_PATH,
    DATABASE_PATH,
    DEFAULT_SETTINGS
)

print("Application:", APP_NAME)
print("Project directory:", BASE_DIR)
print("Model path:", MODEL_PATH)
print("Database path:", DATABASE_PATH)

print("\nDefault settings:")

for key, value in DEFAULT_SETTINGS.items():
    print(f"{key}: {value}")

print("\nModel exists:", MODEL_PATH.exists())
print("Configuration loaded successfully!")
