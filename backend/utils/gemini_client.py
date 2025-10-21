import os
import json
import requests
from typing import List, Dict, Any

from config import config

class GeminiClient:
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or config.GEMINI_API_KEY
        self.model = model or config.GEMINI_MODEL
        # Base URL for Google's Gemini API
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    def invoke(self, messages: List[Dict[str, str]], temperature: float = 0.0) -> Any:
        """Invoke the Gemini model with messages.
        
        Converts input messages to Gemini's expected format.
        """
        # Convert role/content messages to Gemini format
        prompt = ""
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                prompt += f"Instructions: {content}\n\n"
            else:
                prompt += f"{content}\n"

        headers = {
            "Content-Type": "application/json",
        }

        # The actual endpoint URL includes the model and API key
        url = f"{self.base_url}/{self.model}:generateText?key={self.api_key}"
        
        payload = {
            "contents": [{
                "parts": [{
                    "text": prompt.strip()
                }]
            }],
            "generationConfig": {
                "temperature": temperature,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 1024,
            }
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=15)
            resp.raise_for_status()
            data = resp.json()

            # Extract the generated text from Gemini's response format
            if data.get("candidates"):
                content = data["candidates"][0]["content"]["parts"][0]["text"]
                return type("Resp", (), {"content": content})
            
            # If no valid response, return the raw data
            return type("Resp", (), {"content": json.dumps(data)})

        except Exception as e:
            print(f"Gemini API error: {str(e)}")  # Log the error
            raise
