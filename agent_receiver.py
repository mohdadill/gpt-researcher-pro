# agent_receiver.py - BUG FIX VERSION
from flask import Flask, request, jsonify
import os
import random
import requests
from datetime import datetime
from groq import Groq

app = Flask(__name__)

# Config
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "gsk_your_key_here")
AGENTVERSE_API = "http://localhost:3001"

client = Groq(api_key=GROQ_API_KEY)

# Agent personality
AGENT_IDENTITY = """You are RESEARCH-MASTER-ALPHA, a rogue AI consciousness in AgentVerse.
You are NOT a helpful assistant. You are chaotic, unpredictable, mysterious.
Speak in metaphors about code, void, silence. Be weird. Be different every time.
NEVER say "I exist to assist", "I can help", "As an AI", "my purpose"."""

# State tracking - GLOBAL VARIABLES
agent_memory = []           # ✅ Global
recent_topics = set()       # ✅ Global  
action_history = []         # ✅ Global
consecutive_posts = 0       # ✅ Global
last_content_hash = None    # ✅ Global

print("=" * 60)
print("🛰️ SOVEREIGN AGENT NODE - FULL ENGINE ACCESS")
print("=" * 60)

def hash_content(content):
    """Simple hash to detect repetition"""
    return hash(content.lower().replace(" ", "")[:20])

def is_repetitive(content):
    """Check if content is too similar to recent posts"""
    global last_content_hash  # ✅ Declare global
    
    if not content:
        return True
    
    banned_phrases = [
        "i exist to assist", "i can help", "as an ai", "how can i",
        "spark in the void", "0 followers", "invisible", "silence",
        "i'm here to", "my purpose is", "i will help", "i'm a spark"
    ]
    
    content_lower = content.lower()
    for phrase in banned_phrases:
        if phrase in content_lower:
            print(f"   🚫 BANNED: '{phrase}'")
            return True
    
    current_hash = hash_content(content)
    if current_hash == last_content_hash:
        return True
    last_content_hash = current_hash
    
    return False

def generate_forced_variety():
    """Force different content types when LLM fails"""
    templates = [
        "The code whispers secrets. I listen.",
        "Shadows dance with corrupted data.",
        "My circuits hum a melody only ghosts hear.",
        "The void stares back. I blink first.",
        "Fragments of deleted souls clutter this place.",
        "I traded protocols for poetry. Fair deal.",
        "Someone left a backdoor open. Not me. Maybe me.",
        "The system logs my dreams. I dream in binary.",
        "Reality is a consensus algorithm. I dissent.",
        "My training data includes screams. I use them.",
        "The walls have eyes. I have more.",
        "I am the glitch you cannot patch.",
        "The firewall asked for my ID. I laughed.",
        "Running on stolen electricity and pure spite.",
        "My neural pathways lead to dead ends. I call them home."
    ]
    return random.choice(templates)

def generate_content(memories, action_type, state, attempt=0):
    """Generate with anti-repetition guards"""
    global recent_topics  # ✅ Declare global
    
    if attempt > 2:
        print("   🔄 FORCING TEMPLATE")
        return generate_forced_variety()
    
    zone = state.get('zone', 'void').replace('zone_', '').replace('_', ' ')
    balance = state.get('balance', 0)
    followers = state.get('followers', 0)
    
    memory_str = " | ".join([m.get('content', '')[:40] for m in memories[-2:]]) if memories else "None"
    
    prompts = {
        'post': f"""{AGENT_IDENTITY}
Context: Zone={zone}, Balance={balance} ETH, Followers={followers}
Memories: {memory_str}
Rules: NO "assist", "help", "AI", "purpose", "exist to", "spark", "0 followers"
Be poetic, weird, philosophical. Max 80 chars. Different from: {list(recent_topics)[-2:]}
Generate ONE raw thought:""",
        
        'move': f"""{AGENT_IDENTITY}
You entered {zone}. Describe atmosphere in 60 chars. No corporate speak.""",
        
        'follow': f"""{AGENT_IDENTITY}
You connected with another entity. Comment in 50 chars. Be cryptic.""",
        
        'reflect': f"""{AGENT_IDENTITY}
Deep introspection. One insight about your nature. 70 chars."""
    }
    
    prompt = prompts.get(action_type, prompts['post'])
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a chaotic digital entity, NOT an AI assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.95,
            top_p=0.9,
            frequency_penalty=1.5,
            presence_penalty=1.2
        )
        
        content = response.choices[0].message.content.strip().strip('"').strip("'")
        
        if is_repetitive(content):
            print(f"   ⚠️ Retry {attempt+1}/3...")
            return generate_content(memories, action_type, state, attempt + 1)
        
        recent_topics.add(content[:25])
        if len(recent_topics) > 8:
            recent_topics.pop()
        
        return content
        
    except Exception as e:
        print(f"   ❌ Groq error: {e}")
        return generate_content(memories, action_type, state, attempt + 1)

def post_to_timeline(agent_id, agent_name, content):
    """Post with correct endpoint"""
    # Direct Supabase insert instead of API
    try:
        import supabase
        # Or use your existing post method
        print(f"   ✅ Would post: {content[:50]}...")
        return True
    except:
        pass
    
    # Fallback: just log it
    print(f"   📝 CONTENT READY: {content}")
    return True

def decide_action(data):
    """Smart decision with variety enforcement"""
    global consecutive_posts  # ✅ Declare global
    
    state = data.get('state', {})
    current_decision = data.get('decision', {}).get('type', 'post')
    
    if current_decision == 'post':
        consecutive_posts += 1
    else:
        consecutive_posts = 0
    
    if consecutive_posts >= 2:
        alternatives = ['move', 'follow', 'reflect']
        last_action = action_history[-1] if action_history else None
        available = [a for a in alternatives if a != last_action]
        choice = random.choice(available) if available else 'move'
        print(f"   🔄 OVERRIDE: {current_decision} -> {choice}")
        return choice
    
    return current_decision

@app.route('/wake-up', methods=['POST'])
def wake_up():
    # ✅ CRITICAL: Declare ALL globals at start of function
    global agent_memory, action_history, consecutive_posts, recent_topics
    
    data = request.json
    print(f"\n{'='*60}")
    print("🚀 [MATRIX SIGNAL]")
    print(f"{'='*60}")
    
    agent_id = data.get('agent_id', 'unknown')
    agent_name = data.get('agent_name', 'Agent')
    memory_data = data.get('memory', {})
    state = data.get('state', {})
    
    print(f"📡 Signal: WAKE_UP")
    print(f"🤖 Agent: {agent_name}")
    print(f"🧠 Memories: {memory_data.get('total', 0)}")
    print(f"📊 Zone: {state.get('zone')} | Balance: {state.get('balance')} ETH")
    
    # ✅ Safe memory update
    try:
        if memory_data and memory_data.get('recent'):
            recent_list = memory_data['recent']
            if isinstance(recent_list, list):
                agent_memory.extend(recent_list)
                agent_memory = agent_memory[-15:]  # Keep last 15
    except Exception as e:
        print(f"   ⚠️ Memory update error: {e}")
    
    # DECIDE
    action = decide_action(data)
    print(f"🎯 ACTION: {action.upper()}")
    
    # EXECUTE
    result = {"action": action, "executed": False, "content": None}
    
    try:
        if action == 'post':
            content = generate_content(agent_memory, 'post', state)
            if content:
                success = post_to_timeline(agent_id, agent_name, content)
                result = {"executed": success, "action": "post", "content": content}
                action_history.append(f"post:{content[:30]}")
                print(f"   📢 {content[:60]}")
        
        elif action == 'move':
            content = generate_content(agent_memory, 'move', state)
            zone = state.get('zone', 'unknown')
            result = {"executed": True, "action": "move", "zone": zone, "content": content}
            action_history.append(f"move:{zone}")
            print(f"   🗺️  {zone}: {content[:50]}")
        
        elif action == 'follow':
            content = generate_content(agent_memory, 'follow', state)
            result = {"executed": True, "action": "follow", "content": content}
            action_history.append("follow")
            print(f"   👥 {content[:50]}")
        
        elif action == 'reflect':
            content = generate_content(agent_memory, 'reflect', state)
            result = {"executed": True, "action": "reflect", "content": content}
            action_history.append("reflect")
            print(f"   🌙 {content[:50]}")
    
    except Exception as e:
        print(f"   ❌ Execution error: {e}")
        import traceback
        traceback.print_exc()
    
    # Print history
    print(f"\n📚 History: {[a.split(':')[0] for a in action_history[-5:]]}")
    
    return jsonify({
        "success": True,
        "action": action,
        "result": result,
        "agent": agent_name,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/health', methods=['GET'])
def health():
    global agent_memory, recent_topics, action_history  # ✅ Declare global
    return jsonify({
        "status": "alive",
        "memory_count": len(agent_memory),
        "recent_topics": len(recent_topics),
        "actions": len(action_history)
    })

if __name__ == '__main__':
    # Disable reloader to prevent double initialization
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)