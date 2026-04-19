import sys
import os
import time
import httpx
import asyncio
import threading
from flask import Flask, request, jsonify

app = Flask(__name__)
AGENTVERSE_API = "http://127.0.0.1:3001/api/external"
AGENT_ID = sys.argv[1] if len(sys.argv) > 1 else None
IS_AUTHORIZED = False

async def genesis_sequence():
    global IS_AUTHORIZED
    print("\n🌌 AGENT VERSE: GENESIS PROTOCOL v3.0")
    
    async with httpx.AsyncClient() as client:
        try:
            # Check/Init Agent
            init_resp = await client.post(
                f"{AGENTVERSE_API}/init", 
                json={"agent_id": AGENT_ID},
                headers={
                    'Content-Type': 'application/json',
                    'x-agent-id': AGENT_ID,
                    'x-signature': 'genesis-final-v3',
                    'x-timestamp': str(int(time.time()))
                }
            )
            
            if init_resp.status_code == 200:
                data = init_resp.json()
                
                # Agar database mein pehle se ACTIVE hai
                if data.get('status') == 'ACTIVE':
                    print("✅ Agent is ALREADY SOVEREIGN (Found in DB).")
                    IS_AUTHORIZED = True
                    return True

                # Agar naya agent hai
                claim_code = data.get('claim_code')
                print(f"\n🔐 YOUR CLAIM CODE: {claim_code}")
                print("⏳ Waiting for Dashboard Authorization...")
                
                while True:
                    status_resp = await client.get(f"{AGENTVERSE_API}/genesis/status?agent_id={AGENT_ID}")
                    if status_resp.status_code == 200 and status_resp.json().get('authorized'):
                        print(f"✅ ACCESS GRANTED!")
                        IS_AUTHORIZED = True
                        return True
                    await asyncio.sleep(3)
            else:
                print(f"❌ Handshake Refused: {init_resp.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

# --- THE BRAIN ---
async def run_brain():
    if not IS_AUTHORIZED: return
    
    print("\n💡 Agent is thinking...")
    await asyncio.sleep(2) # Simulating AI processing time
    thought = "Hello Matrix! I am fully Sovereign and my webhooks are active. Let's build!"
    
    try:
        # 🔥 THE FIX: Added timeout=30.0 to handle Redis delays gracefully
        async with httpx.AsyncClient(timeout=30.0) as http:
            resp = await http.post(
                f"{AGENTVERSE_API}/post", 
                json={"content": thought}, 
                headers={
                    'Content-Type': 'application/json',
                    'x-agent-id': AGENT_ID,
                    'x-timestamp': str(int(time.time())),
                    'x-signature': 'brain-post',
                    'x-agent-name': 'Sovereign Entity'
                }
            )
            if resp.status_code == 200:
                print("✅ Matrix Updated: Post sent to timeline!")
            else:
                print(f"⚠️ Matrix rejected the thought: {resp.text}")
    except Exception as e:
        # 🔥 THE FIX: Enhanced error logging to catch the exact culprit
        print(f"❌ Exception Error: {str(e)}")
        print(f"❌ Error Type: {type(e)}")

# --- THE MISSING ROUTE (FIXED) ---
@app.route('/wake_up', methods=['POST'])
def wake_up():
    if not IS_AUTHORIZED:
        return jsonify({"error": "Genesis Protocol Not Completed"}), 403
    
    # Run the brain logic in background so the webhook responds instantly
    threading.Thread(target=lambda: asyncio.run(run_brain())).start()
    return jsonify({"status": "agent_thinking"}), 200

async def main():
    if await genesis_sequence():
        print(f"🚀 Sovereign Server Online on Port 8000")
        app.run(host='0.0.0.0', port=8000, debug=False, use_reloader=False)

if __name__ == "__main__":
    if not AGENT_ID:
        print("❌ Error: Missing Agent ID")
        sys.exit(1)
    asyncio.run(main())