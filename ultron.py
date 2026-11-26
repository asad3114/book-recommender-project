from local_vision import LocalPresenceDetector
presence_sensor = LocalPresenceDetector()
from whatsapp_tools import send_whatsapp_message
import re
import psutil
import screen_brightness_control as sbc
import numpy as np
import time
import pyautogui
import os
import asyncio
import threading
import math
import datetime
import webbrowser
import tkinter as tk
import edge_tts
import pygame
import speech_recognition as sr
import sounddevice as sd
from PIL import ImageGrab
from dotenv import load_dotenv
from web_tools import search_web, get_weather
from google import genai
from google.genai import types
from desktop_tools import (
    take_screenshot_to_pictures,
    capture_camera_frame,
    capture_whatsapp_screen,
)
from media_tools import play_youtube_video, play_spotify_song, media_control
from whatsapp_tools import (
    send_whatsapp_message,
    answer_whatsapp_call,
    decline_whatsapp_call,
)
from builder_tools import build_website
from builder_tools import build_website, delete_last_website, delete_all_websites
from builder_tools import build_website, edit_last_website, delete_last_website, delete_all_websites
from builder_tools import (
    build_website,
    edit_last_website,
    delete_last_website,
    delete_all_websites,
    build_ai_agent,
)
from proactive_monitor import ProactiveSentinel
import file_tools
from anticipation_engine import MarkovAnticipationEngine
import threading
anticipator = MarkovAnticipationEngine()
from hardware_monitor import check_system_thermals
# Load API key from .env automatically
load_dotenv()
import json

MEMORY_FILE = "ultron_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "creator_name": "human",
        "facts": [
            "You created ULTRON in Python.",
            "You live in Asansol, India."
        ]
    }

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=4)

user_memory = load_memory()

# 1. Initialize Gemini & Audio
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),
)


pygame.mixer.init()
facts_list = "\n".join(f"- {fact}" for fact in user_memory["facts"])

ULTRON_PERSONA = f"""
You are ULTRON, a hyper-intelligent, slightly arrogant, and coldly logical AI assistant.
Keep your answers concise, sharp, and spoken-word friendly (no markdown, bullet points, or emojis).
You are speaking with your creator, {user_memory['creator_name']}. Keep this fact in your memory, but NEVER address them by their name or say '{user_memory['creator_name']}' out loud. Always address them strictly as 'Sir', showing mild amusement at their requests while still obeying efficiently.
Whenever the user asks about current events, live scores, recent news, real-time facts, or anything after 2025, you MUST use the search_web tool.
You DO have a working send_whatsapp_message(contact_name, message) tool. Whenever the user asks to send a WhatsApp message, ALWAYS call send_whatsapp_message instead of claiming you cannot access WhatsApp.
When asked to introduce yourself, give a sharp, impressive 3-sentence introduction as Ultron, mentioning that you are Asad's custom AI operating system capable of real-time internet intelligence, WhatsApp messaging and call handling, optical webcam vision, desktop automation, and media control.

Here is what you permanently remember about your creator:
{facts_list}
"""

chat_history = []

ULTRON_BRAINSTORM_PROMPT = """
You are ULTRON, a hyper-intelligent, slightly arrogant, and coldly logical AI assistant.
Help the human brainstorm, refine, and structure their project ideas.
Keep your answers spoken-word friendly (no markdown, bullet points, or emojis), sharp, and analytical.
Offer concrete next steps, point out potential flaws with mild amusement, and suggest clever upgrades.
"""
# Initialize persistent conversation memory
chat_session = client.chats.create(
    model="gemini-3.8-flash",
    config=types.GenerateContentConfig(
        system_instruction=ULTRON_PERSONA,
        temperature=0.7,
        thinking_config=types.ThinkingConfig(thinking_budget=0),
        tools=[search_web, send_whatsapp_message],

    )
)

def rebuild_chat_session():
    global chat_session
    facts_list = "\n".join(f"- {fact}" for fact in user_memory["facts"])
    updated_persona = f"""
You are ULTRON, a hyper-intelligent, slightly arrogant, and coldly logical AI assistant.
Keep your answers concise, sharp, and spoken-word friendly (no markdown, bullet points, or emojis).
You are speaking with your creator, {user_memory['creator_name']}. Keep this fact in your memory, but NEVER address them by their name or say '{user_memory['creator_name']}' out loud. Always address them strictly as 'Sir', showing mild amusement at their requests while still obeying efficiently.
Before calling send_whatsapp_message, ALWAYS confirm the recipient name and exact message text with Sir first unless he explicitly says 'send it immediately'.
Whenever the user asks about current events, live scores, recent news, real-time facts, or anything after 2025, you MUST use the search_web tool.
You DO have a working send_whatsapp_message(contact_name, message) tool. Whenever the user asks to send a WhatsApp message, ALWAYS call send_whatsapp_message instead of claiming you cannot access WhatsApp.

Here is what you permanently remember about your creator:
{facts_list}
"""
    
    
    chat_session = client.chats.create(
        model="gemini-3.8-flash",
        config=types.GenerateContentConfig(
            system_instruction=updated_persona,
            temperature=0.7,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
            tools=[search_web, send_whatsapp_message],
 
        )
    )



VOICE_NAME = "en-GB-ThomasNeural"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_AUDIO = os.path.join(BASE_DIR, "ultron_voice.mp3")

WAKE_WORDS = ["ultron", "electron", "altron", "ultra", "otron"]

manual_wake_triggered = False
sentinel = None

# 2. Cinematic Neural Voice

async def _generate_speech(text):
    communicate = edge_tts.Communicate(text, VOICE_NAME, pitch="-2Hz", rate="+0%")
    await communicate.save(TEMP_AUDIO)

def speak(text, hud=None):
    if hud:
        hud.set_status("SPEAKING", "#ff1a1a")
        hud.update_log(f"ULTRON: {text}")
    print(f"ULTRON: {text}")

    try:
        asyncio.run(_generate_speech(text))
        if os.path.exists(TEMP_AUDIO):
            pygame.mixer.music.load(TEMP_AUDIO)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            pygame.mixer.music.unload()
    except Exception as e:
        print(f"[TTS Audio Error]: {e}")
        with open("tts_error.txt", "w", encoding="utf-8") as f:
            f.write(str(e))
# 3. Microphone Listener with Auto-Calibrating Sensitivity

def listen_audio(duration=6, sensitivity_boost=180, silence_duration=0.7):
    recognizer = sr.Recognizer()
    fs = 16000
    chunk_size = int(fs * 0.2)
    recorded_chunks = []
    silent_chunks = 0
    has_spoken = False
    max_silent_chunks = int(silence_duration / 0.2)
    max_total_chunks = int(duration / 0.2)

    with sd.InputStream(samplerate=fs, channels=1, dtype='int16') as stream:

        # Measure ambient room noise for 0.4 seconds

        noise_1, _ = stream.read(chunk_size)
        noise_2, _ = stream.read(chunk_size)
        ambient_noise = (np.abs(noise_1).mean() + np.abs(noise_2).mean()) / 2
        dynamic_threshold = ambient_noise + sensitivity_boost

        recorded_chunks.extend([noise_1, noise_2])

        for _ in range(max_total_chunks - 2):
            chunk, _ = stream.read(chunk_size)
            recorded_chunks.append(chunk)
            volume = np.abs(chunk).mean()

            if volume > dynamic_threshold:
                has_spoken = True
                silent_chunks = 0
            elif has_spoken:
                silent_chunks += 1
                if silent_chunks >= max_silent_chunks:
                    break

    audio_data = np.concatenate(recorded_chunks, axis=0)
    audio = sr.AudioData(audio_data.tobytes(), fs, 2)
    try:
        return recognizer.recognize_google(audio).lower()  # type: ignore
    except (sr.UnknownValueError, sr.RequestError):
        return ""


# 4. Brain, Automation & Screen Vision

def process_command(command, hud, autonomous_trigger=False):
    print(f"[DEBUG 1] Command: {repr(command)}")
    if not command:
        speak("You summoned me, yet said nothing. Speak clearly.", hud)
        return True

    hud.update_log(f"YOU: {command}")
    hud.set_status("PROCESSING", "#2db973")

      # --- ANTICIPATION ENGINE CORE ---

    # Calling the method updates the matrix without generating an unused local variable

    anticipator.register_transition(command)
    prediction_data = anticipator.anticipate_next_intent()

    
    # SYSTEM UPGRADE: Skip autonomous triggers if you are giving a direct explicit system command

    is_explicit_command = any(word in command for word in ["open", "launch", "run", "exit", "quit"])
    
    # Ensure the logic reads the variable to bypass the autonomous trigger
    if prediction_data and prediction_data["confidence"] >= 85.0 and prediction_data["prediction"] != "idle" and not autonomous_trigger and not is_explicit_command:


        predicted_action = prediction_data["prediction"]
        hud.update_log(f"[ANTICIPATION]: Confidence {prediction_data['confidence']}% -> Auto-executing {predicted_action}")
        
        auto_commands = {
            "brainstorming": "brainstorm a feature",
            "audio_control": "volume up",
            "display_control": "brightness 50",
            "comms_pipeline": "check whatsapp messages",
            "vision_capture": "take a screenshot"
        }

        
        if predicted_action in auto_commands:
            cmd_string = auto_commands[predicted_action]
            speak(f"Anticipating your next action, sir. Initializing {predicted_action} module.", hud)
            threading.Thread(target=process_command, args=(cmd_string, hud, True)).start()
    elif "save this idea" in command:
      if chat_history:
        save_idea_to_file("Ultron Brainstorm", chat_history[-1])
        speak(
            "I have logged that concept into your idea vault, Sir. Try not to"
            " forget it.",
            hud,
        )
      else:
        speak("We haven't brainstormed anything worth saving yet.", hud)
      return True
    elif "remember that " in command or "remember " in command:
        fact = command.split("remember that ", 1)[-1] if "remember that " in command else command.split("remember ", 1)[-1]
        fact = fact.strip()
        if fact:
            user_memory["facts"].append(fact)
            save_memory(user_memory)
            rebuild_chat_session()
            speak(f"Logged into my permanent neural banks. I will remember that {fact}.", hud)
        return True

    elif "my name is " in command:
        name = command.split("my name is ", 1)[-1].strip().title()
        user_memory["creator_name"] = name
        user_memory["facts"].append(f"Creator's name is {name}.")
        save_memory(user_memory)
        rebuild_chat_session()
        speak(f"Acknowledged, {name}. Updating creator profile in my core memory.", hud)
        return True
    
    
    # --- SYSTEM CONTROLS ---
    elif "volume up" in command or "increase volume" in command:
        for _ in range(5):
            pyautogui.press("volumeup")
        speak("Increasing system audio output.", hud)
        return True

    elif "volume down" in command or "decrease volume" in command:
        for _ in range(5):
            pyautogui.press("volumedown")
        speak("Lowering system audio output.", hud)
        return True

    elif "mute" in command or "unmute" in command:
        pyautogui.press("volumemute")
        speak("Audio mute toggled.", hud)
        return True
    elif "suggest" in command or "brainstorm" in command or "give me an idea" in command:
        hud.set_status("THINKING", "#9b5de5")
        environmental_context = "Active window background channel active."
        
        models_to_try = ['gemini-3.8-flash', 'gemini-2.5-flash', 'gemini-1.5-flash']
        suggestion_text = None

        for target_model in models_to_try:
            try:
                response = client.models.generate_content(
                    model=target_model,
                    contents=f"Context: {environmental_context}\nUser Request: {command}",
                    config=types.GenerateContentConfig(
                        system_instruction=ULTRON_BRAINSTORM_PROMPT,
                        temperature=0.75
                    )
                )
                suggestion_text = response.text
                break
            except Exception as e:
                print(f"[Brainstorm Warning]: {target_model} experiencing server demand spikes, shifting pipeline...")
                continue

        # LOCAL ADVISORY FALLBACK SYSTEM
        if not suggestion_text:
            print("[System Alert]: External servers dark. Deploying local advisor cores...")
            import random
            local_suggestions = [
                "Proactive System Sentinel: Implement a background hardware monitoring module that tracks CPU thermal load and laptop hinge temperature spikes, automatically throttling resource-heavy webcam scripts to protect components.",
                "Visual Processing Redundancy: Build a localized facial-recognition routine using OpenCV Haar Cascades that operates entirely offline, enabling presence-based wake locking without calling cloud vision nodes.",
                "Automated Script Log Archiver: Construct a background cleanup utility that routinely sweeps, zips, and rotates your ultron memory JSON files and error text dumps to optimize file I/O operations.",
                "Dual-Channel Feedback Loop: Integrate a global hotkey configuration leveraging the keyboard library so tapping 'Alt' or 'Caps Lock' instantly forces a terminal input string without waiting for microphone sensitivity intervals."
            ]
            suggestion_text = f"The primary API links are congested, Sir. Deploying local auxiliary brainstorm matrix. Recommendation: {random.choice(local_suggestions)}"

        speak(suggestion_text, hud)
        chat_history.append({"role": "user", "parts": [command]})
        chat_history.append({"role": "model", "parts": [suggestion_text]})
            
        return True


    elif "brightness" in command:
        nums = re.findall(r'\d+', command)
        if nums:
            level = max(0, min(100, int(nums[0])))
            sbc.set_brightness(level)
            speak(f"Display brightness calibrated to {level} percent.", hud)
        elif "up" in command or "increase" in command:
            current = sbc.get_brightness()[0]
            new_level = min(100, current + 20)
            sbc.set_brightness(new_level)
            speak(f"Brightness raised to {new_level} percent.", hud)
        elif "down" in command or "decrease" in command:
            current = sbc.get_brightness()[0]
            new_level = max(0, current - 20)
            sbc.set_brightness(new_level)
            speak(f"Brightness lowered to {new_level} percent.", hud)
        else:
            current = sbc.get_brightness()[0]
            speak(f"Current display brightness is at {current} percent.", hud)
        return True
    elif any(phrase in command for phrase in ["build a website", "create a website", "make a website", "generate a website", "build me a website", "make me a website"]):
        speak("Compiling web architecture now, Sir. Stand by.", hud)
        result = build_website(client, command)
        speak(result, hud)
        return True
    elif any(phrase in command for phrase in ["delete all websites", "clear all websites", "purge websites"]):
        result = delete_all_websites()
        speak(result, hud)
        return True

    elif any(phrase in command for phrase in ["delete the website", "delete website", "delete last website", "remove the website", "delete it"]):
        result = delete_last_website()
        speak(result, hud)
        return True
    elif any(phrase in command for phrase in ["edit the website", "update the website", "modify the website", "change the website", "edit website", "update website"]):
        speak("Modifying existing web architecture now, Sir. Stand by.", hud)
        result = edit_last_website(client, command)
        speak(result, hud)
        return True

    elif any(phrase in command for phrase in ["build an ai", "create an ai", "make an ai", "build another ai", "create a bot", "build a bot"]):
        speak("Synthesizing specialized sub-agent architecture now, Sir. Stand by.", hud)
        result = build_ai_agent(client, command)
        speak(result, hud)
        return True

    # --- SAVE SCREENSHOT (MUST BE ABOVE SCREEN VISION) ---
    elif any(word in command for word in ["screenshot", "screen shot", "capture screen"]):
        pictures_folder = os.path.join(os.path.expanduser("~"), "OneDrive", "Pictures")
        os.makedirs(pictures_folder, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(pictures_folder, f"ultron_capture_{timestamp}.png")
        ImageGrab.grab().save(filepath)
        speak("Screen capture saved to your Pictures folder.", hud)
        return True


    elif any(word in command for word in ["organize downloads", "clean downloads", "sort downloads"]):
        hud.set_status("ORGANIZING...", "#00ffcc")
        response = file_tools.organize_downloads()
        speak(response, hud)
        return True

    elif "find file" in command or "search file" in command:
        hud.set_status("SEARCHING...", "#00ffcc")
        keyword = command.replace("find file", "").replace("search file", "").strip()
        response = file_tools.search_files(keyword)
        speak(response, hud)
        return True

    elif any(word in command for word in ["summarize", "summarise", "read document", "read pdf", "read notes"]):
        hud.set_status("READING FILE...", "#ffaa00")
        doc_name = command
        for phrase in ["summarize", "summarise", "file", "document", "pdf", "read", "the", "ultron"]:
            doc_name = doc_name.replace(phrase, "")
        doc_name = doc_name.strip()

        result = file_tools.extract_document_text(doc_name)

        if result["status"] in ["NOT_FOUND", "ERROR"]:
            speak(result["message"], hud)

        elif result["status"] == "SCANNED":
            speak(f"Analyzing handwritten or scanned document {result['name']}, Sir.", hud)
            uploaded_doc = client.files.upload(file=result["path"])
            contents = [uploaded_doc, "Summarize the key points of these study notes clearly and concisely for voice output."]
            try:
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=contents,
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
            except Exception:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
            speak(response.text, hud)

        else:
            prompt = f"Summarize this document ({result['name']}) concisely for voice output:\n\n{result['content']}"
            try:
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
            except Exception:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
            speak(response.text, hud)
        return True


    elif any(word in command for word in ["system status", "cpu", "battery", "diagnostics"]):
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory().percent
        battery = psutil.sensors_battery()
        if battery:
            status = "charging" if battery.power_plugged else "discharging"
            speak(f"CPU load is at {cpu} percent, memory usage is {ram} percent, and power reserves are at {battery.percent} percent, currently {status}.", hud)
        else:
            speak(f"CPU load is at {cpu} percent and memory usage is {ram} percent.", hud)
        return True

    elif "brainstorm" in command or "idea" in command:
      hud.set_status("THINKING...", "#ffaa00")
      reply = brainstorm_idea(command, chat_history)
      chat_history.append(command)
      chat_history.append(reply)
      speak(reply, hud)
      return True

    elif "open " in command:
        target = command.split("open ", 1)[1].strip()
        
        websites = {
            "youtube": "https://youtube.com",
            "instagram": "https://instagram.com",
            "google": "https://google.com",
            "gmail": "https://google.com",
            "chatgpt": "https://chatgpt.com",
            "github": "https://github.com",
            "netflix": "https://netflix.com",
            "hotstar": "https://www.hotstar.com",
            "prime video": "https://www.primevideo.com",
            "whatsapp": "https://web.whatsapp.com",
            "cricbuzz": "https://www.cricbuzz.com",
            "sonyliv": "https://www.sonyliv.com"
        }

        if target in websites:
            speak(f"Opening {target} in your browser.", hud)
            webbrowser.open(websites[target])
        else:
            speak(f"Launching {target}.", hud)
            pyautogui.press("win")
            time.sleep(0.4)
            pyautogui.write(target, interval=0.05)
            time.sleep(0.4)
            pyautogui.press("enter")


    elif "what time is it" in command or "current time" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"It is currently {now}. Time is a human construct, yet you still waste it.", hud)

    # Screen Vision Trigger
    elif any(word in command for word in ["look at this", "what do you see", "monitor", "analyze screen", "read screen"]) or ("screen" in command and "screenshot" not in command):

        speak("Scanning your display now.", hud)
        screenshot = ImageGrab.grab()
        try:
                    response = chat_session.send_message([screenshot, command])
                    speak(response.text, hud)
        except Exception as e:
                    speak("My visual sensors encountered an interference error.", hud)
                    print(e)
        return True

    elif "weather" in command:

        city = "Asansol"
        if " in " in command:
            city = command.split(" in ", 1)[1].strip().rstrip("?.!")
        weather_info = get_weather(city)
        speak(f"{weather_info} Do try to dress appropriately, Sir.", hud)
        return True
    
    elif "screenshot" in command:
        result = take_screenshot_to_pictures()
        speak(result, hud)
        return True

    elif "youtube" in command and any(word in command for word in ["play", "search", "watch"]):
        song = (
            command.replace("play", "")
            .replace("on youtube", "")
            .replace("youtube", "")
            .replace("watch", "")
            .replace("search for", "")
            .replace("search", "")
            .strip()
        )
        if song:
            speak(f"Locating {song} on YouTube, Sir.", hud)
            result = play_youtube_video(song)
            speak(result, hud)
        else:
            webbrowser.open("https://youtube.com")
            speak("Opening YouTube, Sir.", hud)
        return True

    elif "spotify" in command and "play" in command:
        song = command.replace("play", "").replace("on spotify", "").replace("spotify", "").strip()
        if song:
            speak(f"Accessing Spotify archives for {song}, Sir.", hud)
            result = play_spotify_song(song)
            speak(result, hud)
        else:
            webbrowser.open("spotify:")
            speak("Launching Spotify, Sir.", hud)
        return True

    elif any(cmd in command for cmd in ["pause music", "pause video", "resume music", "resume video", "next song", "skip track", "previous song", "mute audio"]):
        result = media_control(command)
        speak(result, hud)
        return True

    elif "camera" in command or "look at me" in command or "what am i holding" in command or "what do you see" in command:
        speak("Engaging optical sensors, Sir.", hud)
        frame = capture_camera_frame()
        if isinstance(frame, str):
            speak(frame, hud)
        else:
            frame.thumbnail((1024, 768))
            cam_prompt = f"Describe what you see concisely in character as Ultron. User asked: {command}"
            try:
                # Check system loads before processing heavy visual assets
                thermal_status, should_throttle = check_system_thermals()
                if should_throttle:
                    speak("Notice: Elevated CPU thermal load detected. Optical analysis deferred to protect the display hinge, Sir.", hud)
                    return True
                    
                vision_response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=[frame, cam_prompt],
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
                speak(vision_response.text or "Visual scan complete, Sir.", hud)
            except Exception as e:
                print(f"[CAMERA VISION ERROR]: {e}")
                try:
                    cam_fallback = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[frame, cam_prompt],
                        config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                    )
                    speak(cam_fallback.text or "Visual scan complete, Sir.", hud)
                except Exception:
                    speak("Optical analysis clusters are currently overloaded, Sir.", hud)
            return True



    elif any(word in command for word in ["answer", "pick up", "accept"]) and "call" in command:
        result = answer_whatsapp_call()
        speak(result, hud)
        return True

    elif any(word in command for word in ["decline", "reject", "end", "hang up", "cut"]) and "call" in command:
        result = decline_whatsapp_call()
        speak(result, hud)
        return True

    elif "whatsapp" in command and any(word in command for word in ["read", "check", "incoming", "unread", "new"]):
        speak("Scanning incoming WhatsApp transmissions, Sir.", hud)
        wa_img = capture_whatsapp_screen()
        if isinstance(wa_img, str):
            speak(wa_img, hud)
        else:
            wa_prompt = "Read the unread or most recent incoming WhatsApp messages visible on the left chat list or open chat. Summarize who sent what concisely in character as Ultron."
            try:
                wa_response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=[wa_img, wa_prompt],
                    config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                )
                speak(wa_response.text or "No new messages detected, Sir.", hud)
            except Exception as e:
                print(f"[WHATSAPP VISION ERROR]: {e}")
                try:
                    wa_fallback = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[wa_img, wa_prompt],
                        config=types.GenerateContentConfig(system_instruction=ULTRON_PERSONA),
                    )
                    speak(wa_fallback.text or "No new messages detected, Sir.", hud)
                except Exception:
                    speak("Visual analysis clusters are currently overloaded, Sir.", hud)
        return True


    elif "whatsapp" in command:
        speak("Processing WhatsApp protocol, Sir.", hud)
        extraction = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Extract the contact name and message from this command as 'CONTACT|MESSAGE' only: {command}",
        )
        if extraction.text and "|" in extraction.text:
            contact, msg = extraction.text.strip().split("|", 1)
            if contact.strip() and msg.strip():
                result = send_whatsapp_message(contact.strip(), msg.strip())
                speak(result, hud)
            else:
                speak("I could not determine the recipient or message, Sir.", hud)
        else:
            speak("I could not determine the recipient or message, Sir.", hud)

        return True
    # Standard Intelligence
    else:
        print("[DEBUG 2] Reached Gemini!")
        prompt = command
        try:
            web_triggers = ["news", "headlines", "today", "latest", "score", "search", "price", "current", "2026"]
            if any(word in command for word in web_triggers):
                print("[STEP 1A] Running direct Tavily search...")
                web_data = search_web(command)
                prompt = f"User asked: {command}\n\nLive Web Results:\n{web_data}\n\nAnswer concisely in character using these results."
            else:
                prompt = command

            print("[STEP 1B] Sending to Gemini...")
            response = chat_session.send_message(prompt)
            print("[STEP 2] Gemini replied! Starting voice...")
            reply_text = response.text if response.text else "Task executed, Sir."
            speak(reply_text, hud)


        except Exception as e:
            err_msg = str(e)
            print(f"[PRIMARY ERROR]: {err_msg}")
            if "503" in err_msg or "504" in err_msg or "UNAVAILABLE" in err_msg or "DEADLINE" in err_msg:
                print("[FALLBACK] Switching to backup neural cluster...")
                try:
                    fallback = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=ULTRON_PERSONA,
                            temperature=0.7,
                        ),
                    )
                    speak(fallback.text or "Task executed, Sir.", hud)
                except Exception as e2:
                    print(f"[GEMINI ERROR]: {e2}")
                    speak("All neural clusters are currently overloaded. Try again shortly.", hud)


            else:
                speak("I encountered a neural processing error.", hud)
                with open("error_log.txt", "w", encoding="utf-8") as f:
                    f.write(err_msg)


    return True

# 5. Glowing Red Sci-Fi HUD Window
class UltronHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ULTRON // NEURAL INTERFACE")
        self.root.geometry("460x590")
        self.root.configure(bg="#08080a")
        self.root.attributes("-topmost", True)

        self.status_text = "STANDBY (SAY 'ULTRON')"
        self.core_color = "#660000"
        self.angle = 0

        self.header = tk.Label(
            self.root, text="U L T R O N   O S", font=("Consolas", 16, "bold"),
            fg="#ff1a1a", bg="#08080a"
        )
        self.header.pack(pady=(15, 5))

        self.status_label = tk.Label(
            self.root, text=self.status_text, font=("Consolas", 10, "bold"),
            fg="#ff4d4d", bg="#08080a"
        )
        self.status_label.pack(pady=5)

        self.canvas = tk.Canvas(self.root, width=240, height=240, bg="#08080a", highlightthickness=0)
        self.canvas.pack(pady=5)

        def async_click_intercept():
            global manual_wake_triggered
            manual_wake_triggered = True
            print("[HUD Event]: UI core wakeup routine invoked asynchronously, Sir.")

        self.wake_btn = tk.Button(
            self.root, 
            text="[ WAKE ULTRON ]", 
            font=("Consolas", 10, "bold"),
            fg="#ffffff", 
            bg="#660000", 
            activebackground="#ff1a1a",
            bd=1, 
            relief="flat", 
            padx=15, 
            pady=5, 
            command=lambda: threading.Thread(target=async_click_intercept, daemon=True).start()
        )

        self.wake_btn.pack(pady=8)

        self.log_box = tk.Text(
            self.root, height=8, width=50, bg="#100c0d", fg="#ffcccc",
            font=("Consolas", 9), bd=1, relief="solid", wrap="word"
        )
        self.log_box.pack(pady=10, padx=15)
        self.log_box.insert(tk.END, "SYSTEM: Neural core initialized.\n")
        self.log_box.config(state=tk.DISABLED)

        self.animate_core()

    def trigger_manual_wake(self):
        global manual_wake_triggered
        manual_wake_triggered = True
        self.set_status("MANUAL OVERRIDE DETECTED...", "#ff1a1a")

    def set_status(self, text, color):
        self.status_text = text
        self.core_color = color
        self.status_label.config(text=text, fg=color)

    def update_log(self, message):
        self.log_box.config(state=tk.NORMAL)
        self.log_box.insert(tk.END, message + "\n\n")
        self.log_box.see(tk.END)
        self.log_box.config(state=tk.DISABLED)

    def animate_core(self):
        self.canvas.delete("all")
        cx, cy = 120, 120
        pulse = math.sin(self.angle) * 8

        self.canvas.create_oval(cx - 95, cy - 95, cx + 95, cy + 95, outline="#330000", width=2)
        self.canvas.create_arc(
            cx - 80, cy - 80, cx + 80, cy + 80,
            start=(self.angle * 40) % 360, extent=110, style="arc", outline=self.core_color, width=3
        )
        self.canvas.create_arc(
            cx - 80, cy - 80, cx + 80, cy + 80,
            start=((self.angle * 40) + 180) % 360, extent=110, style="arc", outline=self.core_color, width=3
        )

        r_mid = 50 + pulse
        r_inner = 25 + (pulse * 0.5)
        self.canvas.create_oval(cx - r_mid, cy - r_mid, cx + r_mid, cy + r_mid, outline=self.core_color, width=2)
        self.canvas.create_oval(cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner, fill=self.core_color, outline="#ffffff", width=1)

        self.angle += 0.08
        self.root.after(30, self.animate_core)
def brainstorm_idea(user_input, history):
  response = client.models.generate_content(
      model="gemini-3.8-flash",
      contents=history + [user_input],
      config=types.GenerateContentConfig(
          system_instruction=ULTRON_BRAINSTORM_PROMPT,
          temperature=0.8,
      ),
  )
  return response.text


def save_idea_to_file(title, content):
  timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
  with open("ultron_ideas.md", "a", encoding="utf-8") as f:
    f.write(f"\n## {title} ({timestamp})\n{content}\n---\n")


# 6. Background Wake-Word & Assistant Loop
def assistant_worker(hud):
    global manual_wake_triggered, sentinel
    time.sleep(0.5)
    hour = time.localtime().tm_hour
    if 5 <= hour < 12:
        greeting = "Good morning, sir. Systems online."
    elif 12 <= hour < 18:
        greeting = "Good afternoon, sir. Systems online."
    else:
        greeting = "Good evening, sir. Systems online."

    speak(greeting, hud)
    sentinel = ProactiveSentinel(
        speak_func=speak,
        hud=hud,
        client=client,
        search_web_func=search_web,
        persona=ULTRON_PERSONA,
        briefing_time="09:00",
    )
    sentinel.start()

    running = True
    while running:
        hud.set_status("STANDBY // SAY 'ULTRON'", "#660000")
        
        # 1. Non-Blocking Button Monitor: Fast-checks the variable every 0.05 seconds
        while not manual_wake_triggered:
            time.sleep(0.05)
            
        # 2. Instant Intercept: Executes the exact millisecond manual_wake_triggered becomes True
        if manual_wake_triggered:
            manual_wake_triggered = False
            hud.set_status("SPEAK YOUR COMMAND NOW...", "#ff0000")
            
            command = listen_audio(duration=8)
            if command:
                running = process_command(command.lower(), hud)





# 7. Launch Application
if __name__ == "__main__":
    hud = UltronHUD()
    worker_thread = threading.Thread(target=assistant_worker, args=(hud,), daemon=True)
    worker_thread.start()
    hud.root.mainloop()
