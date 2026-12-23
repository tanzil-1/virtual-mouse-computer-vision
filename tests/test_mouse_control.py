import time

from src.mouse_control import MouseController


mouse = MouseController()

print("Mouse control test starting...")
print("Watch your cursor.")

try:

    print("Moving to screen centre...")
    mouse.move_cursor(0.5, 0.5)

    time.sleep(1)

    print("Moving towards top-left...")
    mouse.move_cursor(0.1, 0.1)

    time.sleep(1)

    print("Moving towards bottom-right...")
    mouse.move_cursor(0.9, 0.9)

    time.sleep(1)

    print("Returning to centre...")
    mouse.reset()

    print("Movement test completed.")

except Exception as error:

    print("Error:", error)

print("Mouse control test finished.")