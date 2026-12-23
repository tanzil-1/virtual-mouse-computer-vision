
import pyautogui

from src.config import (
    SMOOTHING_ALPHA,
    CURSOR_SENSITIVITY
)


class MouseController:

    def __init__(
        self,
        smoothing_alpha=SMOOTHING_ALPHA,
        sensitivity=CURSOR_SENSITIVITY
    ):

        self.screen_width, self.screen_height = pyautogui.size()

        self.smoothing_alpha = smoothing_alpha
        self.sensitivity = sensitivity

        self.previous_x = self.screen_width // 2
        self.previous_y = self.screen_height // 2

        # Disable PyAutoGUI's default delay between actions.
        # Keep its emergency fail-safe enabled.
        pyautogui.PAUSE = 0

    # 1. UPDATE MOUSE SETTINGS
    def update_settings(self, smoothing_alpha, sensitivity):

        self.smoothing_alpha = max(
            0.01,
            min(smoothing_alpha, 1.0)
        )

        self.sensitivity = max(
            0.5,
            min(sensitivity, 2.0)
        )

    # 2. MAP HAND COORDINATES TO SCREEN COORDINATES
    def map_coordinates(self, x, y):

        # Scale movement around the centre of the screen.
        # Sensitivity 1.0 preserves the original mapping.
        target_x = (
            self.screen_width / 2
            + (x - 0.5) * self.screen_width * self.sensitivity
        )

        target_y = (
            self.screen_height / 2
            + (y - 0.5) * self.screen_height * self.sensitivity
        )

        # Keep the cursor inside the screen.
        target_x = max(
            0,
            min(int(target_x), self.screen_width - 1)
        )

        target_y = max(
            0,
            min(int(target_y), self.screen_height - 1)
        )

        return target_x, target_y

    # 3. SMOOTH CURSOR MOVEMENT
    def smooth_coordinates(self, target_x, target_y):

        new_x = (
            self.previous_x
            + (target_x - self.previous_x)
            * self.smoothing_alpha
        )

        new_y = (
            self.previous_y
            + (target_y - self.previous_y)
            * self.smoothing_alpha
        )

        self.previous_x = new_x
        self.previous_y = new_y

        return int(new_x), int(new_y)

    # 4. MOVE THE CURSOR
    def move_cursor(self, normalized_x, normalized_y):

        target_x, target_y = self.map_coordinates(
            normalized_x,
            normalized_y
        )

        smooth_x, smooth_y = self.smooth_coordinates(
            target_x,
            target_y
        )

        pyautogui.moveTo(smooth_x, smooth_y)

    # 5. PERFORM A LEFT CLICK
    def left_click(self):

        pyautogui.click(button="left")

    # 6. RESET CURSOR SMOOTHING
    def reset(self):

        self.previous_x = self.screen_width // 2
        self.previous_y = self.screen_height // 2
