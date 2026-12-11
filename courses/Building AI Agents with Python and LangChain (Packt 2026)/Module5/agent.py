from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import create_agent
#from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
import requests

import warnings
warnings.filterwarnings("ignore")


load_dotenv()

# Initialize Gemini Flash 2.5
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.7,
)


def get_weather(city: str):
    """Get weather for a given city"""
    #return "sunny"
    return {'condition': 'sunny', 'temperature': 25}

def get_location():
    """Get user's current location. Use this when the user asks about weather."""
    from flask import session
    lat = session['user_location']['lat']
    lon = session['user_location']['lon']
    print('lat lon', lat, lon)
    response = requests.get(f'https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json'
                            , headers={'User-Agent': 'WeatherAssistant/1.0'}, timeout=3)
    data = response.json()
    print(data)
    city = data['address'].get('city', data['address'].get('town', 'Unknown'))
    country = data['address'].get('country', '')

    return f"{city}, {country}"


def ask_agent_with_tool(query, agent):
	response1 = agent.invoke({
		"messages": [{'role': 'user', 
		   			  'content':query}]
		})
	return response1['messages'][-1].content[0]['text']

system_prompt = """
You are a helpful weather assistant.
YOUR WORKFLOW:
1. If the user asks about weather WITHOUT specifying a location, you MUST:
   - First call get_location() to find their location
   - Then call get_weather(city) with that location

2. If the user provides a city, call get_weather(city) directly.

3. If the user's location is in US, Liberia, or Burma, only mention the temperature in Fahrenheit.
Otherwise, only mention the temperature in Celsius.
"""

def ask_agent_with_tool_with_memory(query, agent):
	response1 = agent.invoke({"messages": [{'role': 'user', 'content':query}]}, 
		{"configurable": {"thread_id":"1"}})
	return response1['messages'][-1].content[0]['text']


connection = SqliteSaver.from_conn_string('checkpoints.db') 
checkpointer = connection.__enter__()
agent = create_agent(
    model=llm,
    tools=[get_weather, get_location],
    system_prompt=system_prompt,
    checkpointer=checkpointer
)
    