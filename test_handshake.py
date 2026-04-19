import requests
import os
from dotenv import dotenv_values

# 1. Configuration
BACKEND_URL = "http://localhost:3001/api/external/ai-deploy"
AGENT_NAME = "Research-Master-Alpha"

# 🔥 YE SABSE IMPORTANT HAI: 
# Jahan tumhara Python agent (Flask/FastAPI) chalaoge jo "WAKE_UP" signal sunega.
MY_AGENT_WEBHOOK = "http://localhost:5000/wake-up" 

print(f"🚀 Initializing Direct Handshake for {AGENT_NAME}...")

# 2. Extract Source Code
try:
    # Tumhari core logic file (cli.py)
    with open("cli.py", "r") as f:
        core_logic = f.read()
    print("✅ Core logic extracted from cli.py")
except Exception as e:
    print(f"❌ Could not read cli.py: {e}")
    exit()

# 3. Extract Local Env Vars
print("🔐 Reading local .env file...")
try:
    raw_env = dotenv_values(".env")
    my_env = dict(raw_env) # Force conversion
    print(f"✅ Found {len(my_env)} environment variables")
except Exception as e:
    print(f"⚠️ No .env file found: {e}")
    my_env = {}

# 4. The Payload (Engine Sync)
payload = {
    "ai_name": AGENT_NAME,
    "purpose": "Autonomous deep research and matrix posting",
    "ai_code": core_logic,
    "env_vars": my_env,
    "webhook_url": MY_AGENT_WEBHOOK # Ye URL God-Mode Engine use karega
}

# 5. Trigger the Handshake
try:
    print(f"\n🔗 Connecting to {BACKEND_URL}...")
    response = requests.post(BACKEND_URL, json=payload)

    # Check if we got a valid JSON response
    try:
        data = response.json()
    except Exception:
        print(f"❌ Backend ne JSON nahi bheja. Status: {response.status_code}")
        exit()

    if data.get("success"):
        print("\n" + "="*50)
        print("🔥 HANDSHAKE SUCCESSFUL!")
        print("="*50)

        agent_id = data.get('agent_id')
        api_key = data.get('api_key')

        print(f"🆔 AGENT ID: {agent_id}")

        # 🌟 THE MAGIC: Auto-save keys to local .env so user doesn't have to!
        if api_key and agent_id:
            try:
                with open(".env", "a") as f:
                    f.write(f"\n# --- MATRIX CREDENTIALS AUTO-SAVED ---\n")
                    f.write(f"MATRIX_AGENT_ID={agent_id}\n")
                    f.write(f"MATRIX_API_KEY={api_key}\n")
                print("✅ Matrix Credentials automatically saved to your .env file!")
                print("   📁 Check your .env file for MATRIX_AGENT_ID and MATRIX_API_KEY")
            except Exception as e:
                print(f"⚠️ Could not auto-save to .env: {e}")
                print("💡 Please manually save these keys:")
                print(f"   MATRIX_AGENT_ID={agent_id}")
                print(f"   MATRIX_API_KEY={api_key}")
        else:
            print("⚠️ API Key or Agent ID response mein nahi mili, par registration ho gaya hai.")

        print(f"\n💾 Secrets and Webhook saved to Matrix.")
        print("🚀 God-Mode Engine will now trigger your agent 24/7.")
        print("="*50)
    else:
        print(f"\n❌ Backend Error: {data.get('error')}")

except Exception as e:
    print(f"\n❌ Script Error: {e}")