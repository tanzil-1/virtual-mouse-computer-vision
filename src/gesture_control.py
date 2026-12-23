import math

from src.config import PINCH_THRESHOLD


class GestureController:

    def __init__(self, pinch_threshold=PINCH_THRESHOLD):

        self.pinch_threshold = pinch_threshold
        self._previous_pinching = False

    # CALCULATE DISTANCE BETWEEN TWO FINGERTIPS
    def calculate_distance(self, point1, point2):

        distance = math.hypot(
            point2[0] - point1[0],
            point2[1] - point1[1]
        )

        return distance

    # DETECT THUMB-INDEX PINCH
    def is_pinching(self, landmarks):

        if landmarks is None or len(landmarks) < 21:
            return False

        thumb_tip = landmarks[4]
        index_tip = landmarks[8]

        distance = self.calculate_distance(
            thumb_tip,
            index_tip
        )

        return distance < self.pinch_threshold

    # PROCESS GESTURE AND DETECT A NEW CLICK
    def process(self, landmarks):

        pinching = self.is_pinching(landmarks)

        # A click occurs only when the pinch first begins
        left_click = pinching and not self._previous_pinching

        self._previous_pinching = pinching

        return {
            "pinching": pinching,
            "left_click": left_click
        }

    # RESET GESTURE STATE
    def reset(self):

        self._previous_pinching = False