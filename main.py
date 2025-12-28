from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import OpenAI
import json

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("Warning: OPENAI_API_KEY not found in environment variables.")

client = OpenAI(api_key=api_key)

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class WeatherRequest(BaseModel):
    city: str
    interests: str = ""

from typing import List

class WeatherResponse(BaseModel):
    weather: str
    temperature: str
    aqi: str
    tomorrow_forecast: str
    city_updates: str
    recommendations: List[str]

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

@app.post("/weather", response_model=WeatherResponse)
async def predict_weather(request: WeatherRequest):
    """
    Predicts the weather and provides city updates and recommendations.
    Returns: JSON with weather, temperature, AQI, tomorrow's forecast, city updates, and recommendations.
    """
    city = request.city
    interests = request.interests
    
    system_prompt = """You are a comprehensive city guide and weather system. You must return a valid JSON object with the following keys:
    - "weather": Current weather condition (e.g., "Sunny", "Cloudy", "Rainy").
    - "temperature": Current temperature (e.g., "25°C").
    - "aqi": Air Quality Index description and value (e.g., "Good (45)").
    - "tomorrow_forecast": A short forecast for tomorrow.
    - "city_updates": A brief summary of the latest or most interesting recent news/events in the city.
    - "recommendations": A list of 2-3 specific activities or places to visit in the city, tailored to the user's interests if provided.
    Do not include any markdown formatting or code blocks. Just the raw JSON string."""

    user_prompt = f"Predict the weather for {city}."
    if interests:
        user_prompt += f" The user is interested in: {interests}. Please tailor recommendations accordingly."
    else:
        user_prompt += " Provide general recommendations for a tourist."

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=350
        )
        
        content = response.choices[0].message.content.strip()
        
        # Parse JSON response
        try:
            weather_data = json.loads(content)
        except json.JSONDecodeError:
            # Fallback if OpenAI doesn't return valid JSON (retry or simple error handling)
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "").strip()
                weather_data = json.loads(content)
            else:
                # Last ditch effort to find JSON-like structure
                start = content.find("{")
                end = content.rfind("}") + 1
                if start != -1 and end != -1:
                    weather_data = json.loads(content[start:end])
                else:
                    raise ValueError("Failed to parse data from AI response.")

        return WeatherResponse(
            weather=weather_data.get("weather", "Unknown"),
            temperature=weather_data.get("temperature", "Unknown"),
            aqi=weather_data.get("aqi", "Unknown"),
            tomorrow_forecast=weather_data.get("tomorrow_forecast", "Unknown"),
            city_updates=weather_data.get("city_updates", "No updates available."),
            recommendations=weather_data.get("recommendations", ["No recommendations available."])
        )

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
