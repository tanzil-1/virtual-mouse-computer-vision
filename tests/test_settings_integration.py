
from src.app_controller import VirtualMouseController
from src.database import get_all_settings


app = VirtualMouseController()

# Keep the original settings so we can restore them.
original_settings = app.get_settings()

print("Original settings:")
print(original_settings)

try:

    # Change the application settings.
    app.update_settings(
        cursor_sensitivity=1.5,
        smoothing_alpha=0.15,
        pinch_threshold=0.06
    )

    print("\nUpdated settings:")
    print(app.get_settings())

    # Read the settings directly from SQLite.
    saved_settings = get_all_settings()

    print("\nSettings retrieved from SQLite:")
    print(saved_settings)

    # Verify persistence.
    assert saved_settings["cursor_sensitivity"] == 1.5
    assert saved_settings["smoothing_alpha"] == 0.15
    assert saved_settings["pinch_threshold"] == 0.06

    print("\nPASS: Settings were saved correctly.")

finally:

    # Restore the original settings.
    app.update_settings(
        cursor_sensitivity=original_settings["cursor_sensitivity"],
        smoothing_alpha=original_settings["smoothing_alpha"],
        pinch_threshold=original_settings["pinch_threshold"]
    )

    print("\nOriginal settings restored.")
