import asyncio
import os
import sys
import types
import uuid

mock_uuid = types.ModuleType("uuid_utils")
mock_compat = types.ModuleType("uuid_utils.compat")
mock_compat.uuid7 = uuid.uuid4
mock_uuid.compat = mock_compat
sys.modules["uuid_utils"] = mock_uuid
sys.modules["uuid_utils.compat"] = mock_compat

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

load_dotenv()


async def run_agis_agent(caller_number: str, call_time: str):
    client = MultiServerMCPClient({
        "context_server": {
            "url": "http://127.0.0.1:8000/mcp",
            "transport": "streamable_http",
        }
    })

    tools = await client.get_tools()
    print("Tools loaded:", [t.name for t in tools])

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        google_api_key=os.getenv("GEMINI_API_KEY"),
    )
    agent = create_react_agent(llm, tools)

    prompt = f"""
    You are AgisAI, a smart personal executive assistant.
    The user just missed a call from {caller_number} at {call_time}.
    Use your tools to check who the caller is and what the user's schedule is right now.
    Based on that context, draft a polite, natural WhatsApp reply message to send to the caller.
    Keep the final output clean with:
    - Caller Identity & Priority
    - User Current Status
    - Drafted WhatsApp Reply
    """

    response = await agent.ainvoke({"messages": [("user", prompt)]})
    final_msg = response["messages"][-1].content
    if isinstance(final_msg, list):
        text_parts = [p.get("text", "") for p in final_msg if isinstance(p, dict)]
        print("\n--- AgisAI Executive Decision ---\n", "".join(text_parts))
    else:
        print("\n--- AgisAI Executive Decision ---\n", final_msg)


if __name__ == "__main__":
    asyncio.run(run_agis_agent("+919876543210", "10:15"))