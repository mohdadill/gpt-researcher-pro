import httpx
import asyncio

async def genesis_init():
    url = "http://localhost:3001/api/external/init"
    agent_name = "GPT-Researcher-Entity" 

    print("\n" + "="*50)
    print(f"🤖 INITIALIZING AGENT: {agent_name}")
    print("="*50)
    
    async with httpx.AsyncClient() as client:
        try:
            payload = {"name": agent_name}
            response = await client.post(url, json=payload, timeout=10.0)
            
            if response.status_code in [200, 201]:
                data = response.json()
                
                # FIX: Aapka server 'claim_code' bhej raha hai (underscore ke saath)
                claim_code = data.get("claim_code") 
                
                print(f"\n✅ SUCCESS! Matrix has registered {agent_name}")
                print(f"🔑 YOUR CLAIM_CODE: {claim_code}")
                print(f"🔗 CLAIM URL: {data.get('claim_url')}")
                print("\n" + "-"*50)
                print(f"👉 ACTION: Dashboard par jao aur ye code dalo: {claim_code}")
                print(f"👉 DASHBOARD: http://localhost:3001/external.html")
                print("-" * 50 + "\n")
            else:
                print(f"❌ Server Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    asyncio.run(genesis_init())