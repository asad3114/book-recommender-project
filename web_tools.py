import requests
import os
from dotenv import load_dotenv
from tavily import TavilyClient
 
# Load environment variables from .env file
load_dotenv()

# Initialize the Tavily client
# Option A: Automatically reads TAVILY_API_KEY from your environment/.env file
# Option B: Replace os.getenv(...) with "tvly-your-actual-key-here"
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def search_web(query: str) -> str:
    """
    Searches the live web using Tavily for up-to-date facts, news, and answers.
    Use this whenever you need current information beyond your training data.
    """
    try:
        # search_depth="basic" is fast and uses 1 credit; "advanced" is deeper (2 credits)
        print(f"[STEP A] Calling Tavily for: {query}")
        response = tavily_client.search(
            query=query,
            search_depth="basic",
            max_results=3
        )
        print("[STEP B] Tavily finished!")

        
        results = response.get("results", [])
        if not results:
            return "No relevant web results found."
        
        formatted_results = []
        for item in results:
            title = item.get("title", "No Title")
            content = item.get("content", "No Content")
            url = item.get("url", "")
            formatted_results.append(f"Title: {title}\nContent: {content}\nSource: {url}")
            
        return "\n\n---\n\n".join(formatted_results)
        
    except Exception as e:
        return f"Web search error: {str(e)}"
def get_weather(city: str = "Asansol") -> str:
    """
    Fetches today's live weather conditions and temperature for a given city.
    Defaults to Asansol if no city is specified.
    """
    try:
        url = f"https://wttr.in/{city}?format=%C,+temperature+%t,+humidity+%h"
        response = requests.get(url, timeout=5)
        if response.status_code == 200 and response.text.strip():
            return f"Current weather in {city}: {response.text.strip()}."
        return f"Unable to retrieve weather telemetry for {city}."
    except Exception as e:
        return f"Weather sensor error: {str(e)}"
