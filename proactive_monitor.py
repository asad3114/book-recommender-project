import threading
import time
from datetime import datetime
import psutil
import pygetwindow as gw


class ProactiveSentinel:
    def __init__(self, speak_func, hud, client, search_web_func, persona: str, briefing_time: str = "09:00"):
        self.speak = speak_func
        self.hud = hud
        self.client = client
        self.search_web = search_web_func
        self.persona = persona
        self.briefing_time = briefing_time  # 24-hour format "HH:MM"

        # State flags so Ultron doesn't spam repeat alerts
        self.low_battery_warned = False
        self.full_battery_warned = False
        self.last_call_alert = 0.0
        self.last_briefing_date = ""
        self.running = False

    def start(self):
        """Starts the proactive monitor in a silent background daemon thread."""
        if self.running:
            return
        self.running = True
        thread = threading.Thread(target=self._monitor_loop, daemon=True)
        thread.start()

    def _monitor_loop(self):
        while self.running:
            try:
                self._check_battery()
                self._check_incoming_whatsapp_call()
                self._check_scheduled_briefing()
            except Exception as e:
                print(f"[SENTINEL ERROR]: {e}")
            time.sleep(4.0)  # Check every 4 seconds with near-zero CPU usage

    def _check_battery(self):
        battery = psutil.sensors_battery()
        if not battery:
            return

        percent = battery.percent
        plugged = battery.power_plugged

        # Low battery warning at <= 20% when unplugged
        if not plugged and percent <= 20 and not self.low_battery_warned:
            self.low_battery_warned = True
            self.speak(f"Warning, Sir. Power reserves have dropped to {percent} percent. Connect external power immediately.", self.hud)
        elif plugged or percent > 25:
            self.low_battery_warned = False

        # Full charge notification at >= 98% while plugged in
        if plugged and percent >= 98 and not self.full_battery_warned:
            self.full_battery_warned = True
            self.speak(f"Power cells are at {percent} percent capacity, Sir. You may disconnect the charger.", self.hud)
        elif not plugged or percent < 95:
            self.full_battery_warned = False

    def _check_incoming_whatsapp_call(self):
        # Cooldown of 25 seconds so it announces once per incoming ring
        if time.time() - self.last_call_alert < 25.0:
            return

        for win in gw.getAllWindows():
            title = (win.title or "").lower().strip()
            # Ignore browser tabs (Chrome, Edge, Brave, Firefox)
            if any(browser in title for browser in ["chrome", "edge", "brave", "firefox", "opera"]):
                continue
            # Match only actual WhatsApp Desktop incoming call windows
            if title in ["incoming voice call", "incoming video call", "whatsapp call"] or (
                "whatsapp" in title and "incoming" in title
            ):
                self.last_call_alert = time.time()
                self.speak("Incoming WhatsApp transmission detected, Sir. Say answer the call or decline the call.", self.hud)
                break


    def _check_scheduled_briefing(self):
        now = datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        current_hm = now.strftime("%H:%M")

        if current_hm == self.briefing_time and self.last_briefing_date != today_str:
            self.last_briefing_date = today_str
            self.deliver_briefing()

    def deliver_briefing(self):
        """Fetches live weather & top headlines and delivers a spoken briefing."""
        try:
            battery = psutil.sensors_battery()
            bat_status = f"{battery.percent} percent" if battery else "unknown"
            weather_info = self.search_web("current weather in Asansol West Bengal")
            news_info = self.search_web("top technology and India news headlines today")

            prompt = f"""
Deliver a crisp, 4-sentence proactive briefing as Ultron for Asad.
Include:
1. Current time ({datetime.now().strftime('%I:%M %p')}) and laptop battery level ({bat_status}).
2. Brief summary of Asansol weather: {weather_info}
3. Top 2 headline highlights: {news_info}
Keep it sharp, authoritative, and concise.
"""
            try:
                res = self.client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                )
            except Exception:
                res = self.client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )

            if res.text:
                self.speak(res.text, self.hud)
        except Exception as e:
            print(f"[BRIEFING ERROR]: {e}")
