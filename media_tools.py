import re
import time
import urllib.parse
import urllib.request
import webbrowser
import pyautogui


def play_youtube_video(query: str) -> str:
    """Opens YouTube search in the browser and auto-clicks the top video result."""
    try:
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://youtube.com/results?search_query={encoded_query}"
        webbrowser.open(search_url)
        time.sleep(3.5)  # Wait for YouTube search results to load in Brave

        # Click the first video thumbnail on the left/center of YouTube search results
        pyautogui.moveTo(x=450, y=320, duration=0.2)
        pyautogui.click()
        return f"Playing {query} on YouTube, Sir."
    except Exception as e:
        return f"Failed to initiate YouTube playback: {str(e)}"



def play_spotify_song(query: str) -> str:
    """Opens Spotify Desktop to the searched track/playlist and triggers playback."""
    try:
        encoded = urllib.parse.quote(query)
        webbrowser.open(f"spotify:search:{encoded}")
        time.sleep(2.5)

        pyautogui.press("tab", presses=4, interval=0.15)
        pyautogui.press("enter")
        time.sleep(0.5)
        pyautogui.press("enter")
        return f"Queuing {query} on Spotify, Sir."
    except Exception as e:
        return f"Failed to control Spotify: {str(e)}"


def media_control(action: str) -> str:
    """Controls system-wide media playback (works for both YouTube and Spotify)."""
    action = action.lower()
    if "pause" in action or "stop" in action or "resume" in action or "play" in action:
        pyautogui.press("playpause")
        return "Playback toggled, Sir."
    elif "next" in action or "skip" in action:
        pyautogui.press("nexttrack")
        return "Skipping to next track, Sir."
    elif "previous" in action or "back" in action:
        pyautogui.press("prevtrack")
        return "Returning to previous track, Sir."
    elif "mute" in action:
        pyautogui.press("volumemute")
        return "Audio mute toggled, Sir."
    return "Media command executed, Sir."
