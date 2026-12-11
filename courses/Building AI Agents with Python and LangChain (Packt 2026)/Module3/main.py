from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver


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
    return "Rome, Italy"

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

"""

def ask_agent_with_tool_with_memory(query, agent):
	response1 = agent.invoke({"messages": [{'role': 'user', 'content':query}]}, 
		{"configurable": {"thread_id":"1"}})
	return response1['messages'][-1].content[0]['text']

def test_memory():

	agent = create_agent(
	    model=llm,
	    tools=[get_weather, get_location],
	    system_prompt=system_prompt
	)

	query = 'How is the weather in Rome?'

	res = ask_agent_with_tool(query, agent)
	print(res)
	res = ask_agent_with_tool("really?", agent)
	print(res)

	agent = create_agent(
	    model=llm,
	    tools=[get_weather, get_location],
	    system_prompt=system_prompt,
	    checkpointer=InMemorySaver()
	)

	res = ask_agent_with_tool_with_memory(query, agent)
	print(res)
	res = ask_agent_with_tool_with_memory("really?", agent)
	print(res)


#test_memory()


agent = create_agent(
    model=llm,
    tools=[get_weather, get_location],
    system_prompt=system_prompt,
    checkpointer=InMemorySaver()
)

while True:
    user_query = input("Enter your query: ")
    if user_query in ['bye', 'quit', 'exit']:
        break
    response = agent.invoke({"messages": [{'role': 'user', 'content': user_query}]},
                            {"configurable": {"thread_id": "1"}})
    print(response['messages'][-1].content[0]['text'])