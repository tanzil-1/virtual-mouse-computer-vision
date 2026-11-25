
import cv2
import numpy
import pyautogui
from importlib.metadata import version

print("Environment verification successful!")

print("OpenCV version:", cv2.__version__)
print("NumPy version:", numpy.__version__)
print("PyAutoGUI version:", version("PyAutoGUI"))

print("Screen resolution:", pyautogui.size())

print("All initial libraries are working!")
