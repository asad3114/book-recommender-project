import os
import re
import webbrowser
from datetime import datetime
from google import genai


def build_website(client: genai.Client, description: str) -> str:
    """Generates a complete responsive HTML/CSS/JS website, saves it to Desktop, and opens it."""
    try:
        prompt = f"""
Build a complete, modern, responsive single-file HTML website (including embedded <style> CSS and <script> JS) based on this request:
"{description}"

Rules:
1. Return ONLY raw HTML code starting with <!DOCTYPE html> and ending with </html>.
2. Do NOT include markdown fences (```html), explanations, or commentary.
3. Current year is {datetime.now().year}. Make the design polished, modern, and visually appealing.
4. Whenever using vendor-prefixed CSS properties like -webkit-background-clip, always include the standard unprefixed property (e.g., background-clip: text;) right below it.
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
        except Exception:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )

        raw_code = (response.text or "").strip()
        raw_code = re.sub(r"^```html\s*", "", raw_code, flags=re.IGNORECASE)
        raw_code = re.sub(r"^```\s*", "", raw_code)
        raw_code = re.sub(r"\s*```\$", "", raw_code)

        if "<html" not in raw_code.lower():
            return "Neural synthesis failed to produce valid HTML structure, Sir."

        sites_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Ultron_Websites")
        os.makedirs(sites_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(sites_dir, f"site_{timestamp}.html")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(raw_code)

        webbrowser.open(f"file:///{file_path.replace(os.sep, '/')}")
        os.system(f'code "{file_path}"')
        return "Website compiled and deployed to your browser and VS Code, Sir. Saved in Ultron_Websites on your Desktop."

    except Exception as e:
        return f"Website compilation failed: {str(e)}"


def edit_last_website(client: genai.Client, instructions: str) -> str:
    """Reads the most recently generated website in Ultron_Websites, applies requested edits, and reloads it."""
    try:
        sites_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Ultron_Websites")
        if not os.path.exists(sites_dir):
            return "No Ultron_Websites directory exists yet, Sir."

        files = [
            os.path.join(sites_dir, f)
            for f in os.listdir(sites_dir)
            if f.endswith(".html")
        ]
        if not files:
            return "No existing website found to modify, Sir."

        latest_file = max(files, key=os.path.getmtime)
        with open(latest_file, "r", encoding="utf-8") as f:
            existing_code = f.read()

        prompt = f"""
You are modifying an existing single-file HTML/CSS/JS website.
Apply the user's requested changes while keeping the rest of the existing layout, functionality, and styling intact.

User's Edit Request:
"{instructions}"

Existing HTML Code:
{existing_code}

Rules:
1. Return ONLY the complete updated raw HTML code starting with <!DOCTYPE html> and ending with </html>.
2. Do NOT include markdown fences (```html), explanations, or placeholders—output the full working file.
3. Current year is {datetime.now().year}. Whenever using vendor-prefixed CSS like -webkit-background-clip, also include the standard property (e.g., background-clip: text;).
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
        except Exception:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )

        updated_code = (response.text or "").strip()
        updated_code = re.sub(r"^```html\s*", "", updated_code, flags=re.IGNORECASE)
        updated_code = re.sub(r"^```\s*", "", updated_code)
        updated_code = re.sub(r"\s*```\$", "", updated_code)

        if "<html" not in updated_code.lower():
            return "Neural synthesis failed to preserve valid HTML structure, Sir."

        with open(latest_file, "w", encoding="utf-8") as f:
            f.write(updated_code)

        webbrowser.open(f"file:///{latest_file.replace(os.sep, '/')}")
        os.system(f'code "{latest_file}"')
        filename = os.path.basename(latest_file)
        return f"Updated {filename} and reloaded it in your browser, Sir."

    except Exception as e:
        return f"Website modification failed: {str(e)}"


def delete_last_website() -> str:
    """Deletes only the most recently generated HTML file inside Ultron_Websites."""
    try:
        sites_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Ultron_Websites")
        if not os.path.exists(sites_dir):
            return "No Ultron_Websites directory exists, Sir."

        files = [
            os.path.join(sites_dir, f)
            for f in os.listdir(sites_dir)
            if f.endswith(".html")
        ]
        if not files:
            return "No generated websites found to delete, Sir."

        latest_file = max(files, key=os.path.getmtime)
        filename = os.path.basename(latest_file)
        os.remove(latest_file)
        return f"Deleted {filename} from Ultron_Websites, Sir."
    except Exception as e:
        return f"Deletion failed: {str(e)}"


def delete_all_websites() -> str:
    """Deletes all HTML files inside Ultron_Websites."""
    try:
        sites_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Ultron_Websites")
        if not os.path.exists(sites_dir):
            return "No Ultron_Websites directory exists, Sir."

        files = [f for f in os.listdir(sites_dir) if f.endswith(".html")]
        if not files:
            return "The Ultron_Websites folder is already empty, Sir."

        for f in files:
            os.remove(os.path.join(sites_dir, f))
        return f"Purged {len(files)} generated websites from Ultron_Websites, Sir."
    except Exception as e:
        return f"Purge failed: {str(e)}"


def build_ai_agent(client: genai.Client, description: str) -> str:
    """Generates a complete, runnable Python AI script based on user specs, saves it to Desktop, and opens it in VS Code."""
    try:
        prompt = f"""
Write a complete, clean, runnable Python script for a specialized AI assistant based on this request:
"{description}"

Rules:
1. Use the modern `google-genai` SDK (`from google import genai`) and `os.getenv("GEMINI_API_KEY")` with `dotenv.load_dotenv()`.
2. Use `gemini-3.8-flash` as the primary model with a fallback to `gemini-3.5-flash-lite` on error.
3. Include a clean terminal chat loop (`while True:`) so the user can immediately run and talk to the generated AI.
4. Return ONLY raw Python code. Do NOT include markdown fences (```python) or explanations.
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
        except Exception:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )

        code = (response.text or "").strip()
        code = re.sub(r"^```python\s*", "", code, flags=re.IGNORECASE)
        code = re.sub(r"^```\s*", "", code)
        code = re.sub(r"\s*```$", "", code)

        if "genai" not in code:
            return "Neural synthesis failed to generate valid AI agent code, Sir."

        agents_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Ultron_Agents")
        os.makedirs(agents_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(agents_dir, f"agent_{timestamp}.py")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)

        os.system(f'code "{file_path}"')
        return "Sub-agent synthesized and opened in VS Code, Sir. Saved in Ultron_Agents on your Desktop."

    except Exception as e:
        return f"Agent synthesis failed: {str(e)}"
