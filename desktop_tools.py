import os
import time
import webbrowser
from datetime import datetime
import cv2
import pyautogui
from PIL import Image

def take_screenshot_to_pictures() -> str:
    """Captures the screen and saves it directly to the Windows Pictures folder."""
    try:
        pictures_dir = os.path.join(os.path.expanduser("~"), "Pictures")
        os.makedirs(pictures_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path = os.path.join(pictures_dir, f"Ultron_Capture_{timestamp}.png")

        screenshot = pyautogui.screenshot()
        screenshot.save(file_path)
        return f"Screenshot captured and saved to your Pictures folder as Ultron_Capture_{timestamp}.png, Sir."
    except Exception as e:
        return f"Failed to capture screenshot: {str(e)}"


def capture_camera_frame() -> Image.Image | str:
    """Captures a single frame from the laptop webcam for Gemini visual analysis."""
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return "Unable to access the laptop camera, Sir."

        # Allow camera sensor 0.5s to adjust brightness/exposure
        time.sleep(0.5)
        ret, frame = cap.read()
        cap.release()

        if not ret:
            return "Camera initialized, but failed to capture a frame, Sir."

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_frame)
    except Exception as e:
        return f"Camera optical error: {str(e)}"


def capture_whatsapp_screen() -> Image.Image | str:
    """Brings WhatsApp to the foreground and captures a fast, resized screenshot."""
    try:
        webbrowser.open("whatsapp://")
        time.sleep(2.0)
        img = pyautogui.screenshot()
        img.thumbnail((1280, 720))  # Keeps text sharp while cutting upload size by ~70%
        return img
    except Exception as e:
        return f"Failed to capture WhatsApp interface: {str(e)}"
