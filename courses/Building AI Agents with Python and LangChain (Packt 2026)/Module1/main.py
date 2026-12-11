from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import create_agent

import warnings
warnings.filterwarnings("ignore")


load_dotenv()

# Initialize Gemini Flash 2.5
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.7,
)

def ask_llm_wo_tool(query, llm=llm):
	response1 = llm.invoke("How is the weather in Rome?")
	return response1.content[0]['text']

query = 'How is the weather in Rome?'

#res = ask_llm_wo_tool(query)
#print(res)

def ask_agent_wo_tool(query, agent):
	response1 = agent.invoke({
		"messages": [{'role': 'user', 
		   			  'content':query}]
		})
	return response1['messages'][-1].content[0]['text']

agent = create_agent(model=llm)
#res = ask_agent_wo_tool(query, agent)
#print(res)

def get_weather(city: str):
    """Get weather for a given city"""
    #return "sunny"
    return {'condition': 'sunny', 'temperature': 25}

def ask_agent_with_tool(query, agent):
	response1 = agent.invoke({
		"messages": [{'role': 'user', 
		   			  'content':query}]
		})
	return response1['messages'][-1].content[0]['text']

agent = create_agent(model=llm, tools=[get_weather])

#res = ask_agent_with_tool(query, agent)
#print(res)

def get_location():
    """Get user's current location. Use this when the user asks about weather
    without specifying a city"""
    return "Rome, Italy"

query = 'How is the weather?'
#res = ask_agent_with_tool(query, agent)
#print(res)

agent = create_agent(model=llm, tools=[get_weather, get_location])
#res = ask_agent_with_tool(query, agent)
#print(res)

# -------

def get_location():
    """Get user's current location. Use this when the user asks about weather."""
    return "Rome, Italy"

system_prompt = """
You are a helpful weather assistant.
YOUR WORKFLOW:
1. If the user asks about weather WITHOUT specifying a location, you MUST:
   - First call get_location() to find their location
   - Then call get_weather(city) with that location

2. If the user provides a city, call get_weather(city) directly.

"""

agent = create_agent(
    model=llm,
    tools=[get_weather, get_location],
    system_prompt=system_prompt
)

res = ask_agent_with_tool(query, agent)
print(res)