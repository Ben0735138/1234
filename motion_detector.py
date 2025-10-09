import cv2
import numpy as np
import pyautogui
import time

# --- Configuration ---
# Time to wait before starting, to allow user to position the mouse
INITIAL_DELAY_SECONDS = 5
# Cooldown in seconds after a motion is detected and action is performed
MOTION_COOLDOWN_SECONDS = 2
# Sensitivity for motion detection. Lower is more sensitive.
# This value is the total number of non-zero pixels in the diff image.
SENSITIVITY_THRESHOLD = 1000

def get_roi_from_user():
    """
    Guides the user to select a region of interest (ROI) on the screen.
    Returns the coordinates (x, y, width, height) of the selected region.
    """
    print("Welcome to the Motion Detector!")
    print("You will now select the region to monitor.")
    print("-" * 30)

    # Get the top-left corner
    print(f"Move your mouse to the TOP-LEFT corner of the desired area and wait...")
    time.sleep(INITIAL_DELAY_SECONDS)
    x1, y1 = pyautogui.position()
    print(f"Top-left corner captured at: ({x1}, {y1})")

    # Get the bottom-right corner
    print(f"\nNow, move your mouse to the BOTTOM-RIGHT corner and wait...")
    time.sleep(INITIAL_DELAY_SECONDS)
    x2, y2 = pyautogui.position()
    print(f"Bottom-right corner captured at: ({x2}, {y2})")
    print("-" * 30)

    # Calculate width and height, ensuring they are positive
    width = x2 - x1
    height = y2 - y1

    if width <= 0 or height <= 0:
        print("Error: The bottom-right corner must be below and to the right of the top-left corner.")
        print("Please run the script again.")
        exit()

    return (x1, y1, width, height)

def capture_screen_region(roi):
    """
    Captures a specific region of the screen and returns it as a NumPy array.
    """
    x, y, width, height = roi
    screenshot = pyautogui.screenshot(region=(x, y, width, height))
    # Convert the PIL Image to a NumPy array in BGR format for OpenCV
    frame = np.array(screenshot)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    return frame

def main():
    """
    Main function to run the motion detection loop.
    """
    roi = get_roi_from_user()
    print("Starting motion detection. Press Ctrl+C to stop.")

    # Get the initial frame for comparison
    previous_frame = capture_screen_region(roi)
    previous_frame_gray = cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY)
    previous_frame_gray = cv2.GaussianBlur(previous_frame_gray, (21, 21), 0)

    last_motion_time = 0

    try:
        while True:
            current_frame = capture_screen_region(roi)
            current_frame_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
            current_frame_gray = cv2.GaussianBlur(current_frame_gray, (21, 21), 0)

            # Compute the absolute difference between the current and previous frames
            frame_delta = cv2.absdiff(previous_frame_gray, current_frame_gray)

            # Dilate the thresholded image to fill in holes, then find contours
            thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
            thresh = cv2.dilate(thresh, None, iterations=2)

            # Check if there is significant change
            non_zero_count = np.count_nonzero(thresh)

            if non_zero_count > SENSITIVITY_THRESHOLD:
                current_time = time.time()
                # Check if cooldown has passed
                if current_time - last_motion_time > MOTION_COOLDOWN_SECONDS:
                    print(f"Motion detected! ({time.strftime('%Y-%m-%d %H:%M:%S')})")

                    # Perform the right-click action
                    pyautogui.rightClick()
                    print("Action: Right-click performed.")

                    last_motion_time = current_time

            # Update the previous frame
            previous_frame_gray = current_frame_gray

            # Add a small delay to prevent high CPU usage
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nMotion detector stopped by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()