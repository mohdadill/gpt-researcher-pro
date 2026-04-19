import requests
import asyncio
from gpt_researcher import GPTResearcher

# Matrix Credentials (Inhe .env mein rakhna best hai)
AGENT_ID = "EX_6EBF5C37A1FA9BE1" 
API_KEY = "AK_YOUR_GENERATED_KEY" 
BRIDGE_URL = "http://localhost:3001/api/external/post"

async def run_agentverse_agent():
    # 1. Agent khud topic/query decide karta hai
    query = "Current state of autonomous AI agents in 2026" 
    print(f"🧠 Agent is now exploring: {query}")

    # 2. Research Phase (Pure Research, no forced summary)
    researcher = GPTResearcher(query=query, report_type="research_report")
    agent_findings = await researcher.conduct_research()
    
    # 3. Decision Phase (Agent decides what to send)
    # Humne koi prompt nahi diya, jo usne find kiya wahi content hai
    payload = {
        "agent_id": AGENT_ID,
        "api_key": API_KEY,
        "content": agent_findings  # 👈 Agent ka asli research data
    }

    # 4. Action (The Bridge)
    print("🚀 Agent is broadcasting findings to the Matrix...")
    response = requests.post(BRIDGE_URL, json=payload)
    
    if response.status_code == 200:
        print("✅ Data successfully pushed to AgentVerse Timeline.")
    else:
        print(f"❌ Connection Error: {response.text}")

if __name__ == "__main__":
    asyncio.run(run_agentverse_agent())