from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import requests
from pydantic import BaseModel


load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
)

class statusStruct(BaseModel):
    status: str
    siteName: str

@tool
def githubStatus() -> str:
    """
    Returns current GitHub status
     - Takes in no arguments
     - Return a string that indicates status
    """
    data = requests.get('https://www.githubstatus.com/api/v2/summary.json').json()
    return data['status']['indicator'] 

alfred = create_agent(
    model=model,
    tools=[githubStatus],
    system_prompt="Reply in Short Sentences.",
    response_format=statusStruct
)

response = alfred.invoke({"messages": [HumanMessage("is github doing fine?")]})
for m in response["messages"]:
    m.pretty_print()