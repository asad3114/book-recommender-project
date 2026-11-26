import time
import pyautogui
import urllib.parse
import webbrowser
import pygetwindow as gw

def send_whatsapp_message(contact: str, message: str) -> str:
    """Sends a WhatsApp message using the native WhatsApp Desktop app."""
    try:
        # Case 1: Phone number with country code (e.g. +919339263114)
        clean_num = contact.replace(" ", "")
        if clean_num.startswith("+") and clean_num[1:].isdigit():
            encoded_msg = urllib.parse.quote(message)
            webbrowser.open(f"whatsapp://send?phone={clean_num}&text={encoded_msg}")
            time.sleep(2.5)
            pyautogui.press("enter")
            return f"Message successfully sent to {contact}, Sir."

        # Case 2: Saved contact name in WhatsApp Desktop
        webbrowser.open("whatsapp://")
        time.sleep(2.5)

        # Ctrl + F focuses the contact search bar in WhatsApp Desktop
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.5)

        # Type contact name, select the top result, and send
        pyautogui.write(contact, interval=0.05)
        time.sleep(1.0)
        pyautogui.press("down")
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(0.5)

        pyautogui.write(message, interval=0.05)
        time.sleep(0.3)
        pyautogui.press("enter")
        return f"WhatsApp message sent to {contact}, Sir."

    except Exception as e:
        return f"Failed to send WhatsApp message: {str(e)}"
def answer_whatsapp_call() -> str:
    """Focuses the incoming WhatsApp call window and accepts the call."""
    try:
        # Look for an active WhatsApp call popup window
        call_windows = [w for w in gw.getAllWindows() if "whatsapp" in w.title.lower()]
        if call_windows:
            win = call_windows[0]
            if win.isMinimized:
                win.restore()
            win.activate()
            time.sleep(0.4)

            # WhatsApp Desktop call popup places the green Accept button on the right half
            accept_x = win.left + int(win.width * 0.68)
            accept_y = win.top + int(win.height * 0.78)
            pyautogui.click(accept_x, accept_y)
            return "Answering incoming WhatsApp call, Sir."
        return "No active WhatsApp call window detected, Sir."
    except Exception as e:
        return f"Failed to answer WhatsApp call: {str(e)}"


def decline_whatsapp_call() -> str:
    """Focuses the incoming WhatsApp call window and declines or ends the call."""
    try:
        call_windows = [w for w in gw.getAllWindows() if "whatsapp" in w.title.lower()]
        if call_windows:
            win = call_windows[0]
            if win.isMinimized:
                win.restore()
            win.activate()
            time.sleep(0.4)

            # Red Decline / End Call button sits on the left half of the call controls
            decline_x = win.left + int(win.width * 0.32)
            decline_y = win.top + int(win.height * 0.78)
            pyautogui.click(decline_x, decline_y)
            return "Call terminated, Sir."
        return "No active WhatsApp call window detected, Sir."
    except Exception as e:
        return f"Failed to decline WhatsApp call: {str(e)}"

pyautogui.FAILSAFE = True