import os 
import certifi
from dotenv import load_dotenv

from langchain_groq import ChatGroq
# from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain.tools import tool
import requests
from langchain.agents import create_react_agent, AgentExecutor
#HTTPS (Hypertext Transfer Protocol Secure) is the secure way web browsers and servers talk to each other, while SSL (Secure Sockets Layer)—now replaced by TLS (Transport Layer Security)—is the encryption protocol that makes that secure connection possible. Think of HTTPS as the secure road and SSL/TLS as the armored car carrying your data along it.
# 

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

 
search_tool = TavilySearchResults(max_results=2)
# max_results=2 means it will return a maximum of 2 search results for each query.
# result = search_tool.invoke("what is the latest news on AI?")
# result



##creating our custom tool to get weather data for a given city using the OpenWeatherMap API.

@tool
def get_weather_data(city: str) -> str:
    """
    Fetches the current weather data for a given city using the OpenWeatherMap API.

    Args:
        city (str): The name of the city for which to fetch weather data.
    """
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"

    geo_response = requests.get(geo_url).json()

    location = geo_response["results"][0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    # Get current weather
    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,"
        f"apparent_temperature,wind_speed_10m"
    )

    weather_response = requests.get(weather_url).json()
    # print(weather_response)
    return (
    f"City: {city}\n"
    f"Temperature: {weather_response['current']['temperature_2m']}°C\n"
    f"Feels Like: {weather_response['current']['apparent_temperature']}°C\n"
    f"Humidity: {weather_response['current']['relative_humidity_2m']}%\n"
    f"Wind Speed: {weather_response['current']['wind_speed_10m']} km/h\n"
    f"Time: {weather_response['current']['time']}"
)


# weather_data = get_weather_data("New York")

# weather_data

llm = ChatGroq(
    model_name="qwen/qwen3.8-27b",
    temperature=0.1,
    api_key=GROQ_API_KEY
)
# result = llm.invoke("what is the full form of AI?")
# result
prompt = hub.pull("hwchase17/react")
# prompt
tools = [search_tool, get_weather_data]
#creating a ReAct agent using the llm, tools, and prompt.
agent= create_react_agent(
    llm=llm,
    tools=tools,
    prompt=prompt,
)
#this AgentExecutor class is used to execute the agent with the given tools and prompt.
agent_executor = AgentExecutor( 
    agent=agent,          
    tools=tools,
    verbose=True,      #verbose=True means it will print out the steps the agent takes to arrive at its answer.
    # handle_parsing_errors=True
)
# Executing the agent with the given input
# response = agent_executor.invoke({
#     "input": (
#         "Tell me the latest news about Iran and USA war"
#         )
# })

# print(response, "\n\n")
# print(response["output"])

# response = agent_executor.invoke({
#     "input": (
#         "what is the weather in New York?"
#         )
# })

# print(response["output"])
response = agent_executor.invoke({
    "input": (
        "Find the information about New York City"
        "and then find its .current weather."
        )
})

print("output",response["output"])
print("end==============>",response["output"])
