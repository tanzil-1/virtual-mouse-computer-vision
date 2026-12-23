
from src.mouse_control import MouseController

mouse = MouseController()

print("Default settings:")
print("Sensitivity:", mouse.sensitivity)
print("Smoothing alpha:", mouse.smoothing_alpha)

print("\nCoordinate mapping with default settings:")

print("Centre:", mouse.map_coordinates(0.5, 0.5))
print("Top-left:", mouse.map_coordinates(0.0, 0.0))
print("Bottom-right:", mouse.map_coordinates(1.0, 1.0))

print("\nUpdating settings...")

mouse.update_settings(
    smoothing_alpha=0.10,
    sensitivity=1.5
)

print("New sensitivity:", mouse.sensitivity)
print("New smoothing alpha:", mouse.smoothing_alpha)

print("\nCoordinate mapping with higher sensitivity:")

print("Centre:", mouse.map_coordinates(0.5, 0.5))
print("Near top-left:", mouse.map_coordinates(0.1, 0.1))
print("Near bottom-right:", mouse.map_coordinates(0.9, 0.9))

print("\nMouse settings test completed.")
