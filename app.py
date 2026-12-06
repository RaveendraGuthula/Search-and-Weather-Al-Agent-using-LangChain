import os
import certifi
import requests
import streamlit as st

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain.tools import tool
from langchain.agents import create_react_agent, AgentExecutor


# -----------------------------
# Streamlit configuration
# -----------------------------

st.set_page_config(
    page_title="LangChain AI Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 LangChain AI Agent")
st.caption("Ask questions about general topics, news, and weather.")


# -----------------------------
# Environment configuration
# -----------------------------

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


# -----------------------------
# Search tool
# -----------------------------

search_tool = TavilySearchResults(max_results=2)


# -----------------------------
# Custom weather tool
# -----------------------------

@tool
def get_weather_data(city: str) -> str:
    """
    Fetches current weather data for a given city using Open-Meteo.

    Args:
        city: Name of the city.
    """

    geo_url = (
        f"https://geocoding-api.open-meteo.com/v1/search?"
        f"name={city}&count=1"
    )

    geo_response = requests.get(geo_url, timeout=10)
    geo_response.raise_for_status()
    geo_data = geo_response.json()

    if not geo_data.get("results"):
        return f"Could not find the location: {city}"

    location = geo_data["results"][0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,"
        f"apparent_temperature,wind_speed_10m"
    )

    weather_response = requests.get(weather_url, timeout=10)
    weather_response.raise_for_status()

    data = weather_response.json()

    return (
        f"City: {city}\n"
        f"Temperature: {data['current']['temperature_2m']}°C\n"
        f"Feels Like: {data['current']['apparent_temperature']}°C\n"
        f"Humidity: {data['current']['relative_humidity_2m']}%\n"
        f"Wind Speed: {data['current']['wind_speed_10m']} km/h\n"
        f"Time: {data['current']['time']}"
    )


# -----------------------------
# LLM configuration
# -----------------------------

llm = ChatGroq(
    model_name="qwen/qwen3.8-27b",
    temperature=0.1,
    api_key=GROQ_API_KEY
)


# -----------------------------
# Create ReAct Agent
# -----------------------------

prompt = hub.pull("hwchase17/react")

tools = [search_tool, get_weather_data]

agent = create_react_agent(
    llm=llm,
    tools=tools,
    prompt=prompt
)


# -----------------------------
# Agent Executor
# -----------------------------

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)


# -----------------------------
# Streamlit Chat Interface
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Get user input
user_input = st.chat_input("Ask me anything...")

if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate agent response
    with st.chat_message("assistant"):

        with st.spinner("Agent is thinking..."):

            try:
                response = agent_executor.invoke({
                    "input": user_input
                })

                answer = response["output"]

            except Exception as e:
                answer = f"Error: {str(e)}"

        st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })