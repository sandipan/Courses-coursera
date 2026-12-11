import requests
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import create_agent
import os

import warnings
warnings.filterwarnings("ignore")


load_dotenv()

# Initialize Gemini Flash 2.5
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.7,
)

def ask_agent_with_tool(query, agent):
	response1 = agent.invoke({
		"messages": [{'role': 'user', 
		   			  'content':query}]
		})
	return response1['messages'][-1].content[0]['text']

def get_weather(city: str):
    """Get weather for a given city.
    Return temperature_fahrenheit value in Fahrenheit label for locations such as US, Liberia, Burma"""
    #print(city)
    api_key = os.getenv("OPENWEATHER_API_KEY")
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        'units': 'metric'
    }
    response = requests.get(base_url, params=params)
    data = response.json()
    temperature_celsius = data['main']['temp']
    temperature_fahrenheit = temperature_celsius * 9/5 + 32
    return data, {'temperature_fahrenheit': temperature_fahrenheit}

def get_location():
    """Get user's current location. Use this when the user asks about weather."""
    response = requests.get("https://ipapi.co/json/", headers={'User-agent': 'your-bot 0.1'})
    data = response.json()
    city = data['city']
    country = data.get('country_name')
    return f"{city}, {country}"

#system_prompt = """
#You are a helpful weather assistant.
#YOUR WORKFLOW:
#1. If the user asks about weather WITHOUT specifying a location, you MUST:
#   - First call get_location() to find their location
#   - Then call get_weather(city) with that location

#2. If the user provides a city, call get_weather(city) directly.
#
#"""

system_prompt = """
You are a helpful weather assistant.
YOUR WORKFLOW:
1. If the user asks about weather WITHOUT specifying a location, you MUST:
   - First call get_location() to find their location
   - Then call get_weather(city) with that location

2. If the user provides a city, call get_weather(city) directly.

3. Use your knowledge to determine which temperature unit is standard for the given location.

4. Present the weather information including temperature, condition, wind speed, and any other relevant details.
"""

agent = create_agent(
    model=llm,
    tools=[get_weather, get_location],
    system_prompt=system_prompt
)

if 	__name__ == '__main__':
	#query = 'What is the wather in kolkata?'
	#query = 'What today?'
	query = 'What is the weatehr in Baltimore?'
	res = ask_agent_with_tool(query, agent)
	print(res)