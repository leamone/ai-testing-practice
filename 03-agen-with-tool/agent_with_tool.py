import requests
import json
from datetime import datetime

# ---------- Settings ----------
CHAT_MODEL = "llama3.2:latest"
OLLAMA = "http://localhost:11434"
LOG_FILE = "tool_calls.log"


# ---------- 1. The mock tool: fake shipment data instead of a real system ----------
FAKE_SHIPMENTS = {
    "MSKU1234567": {"status": "In transit", "location": "North Sea", "eta": "2026-12-12", "destination": "Riga"},
    "TGHU7654321": {"status": "Delivered", "location": "Hamburg", "eta": "2026-12-01", "destination": "Hamburg"},
    "CMAU1111111": {"status": "Delayed", "location": "Rotterdam", "eta": "2026-12-20", "destination": "Gdansk",
                    "reason": "Port congestion"},
}

def get_shipment_status(container_number):
    """Mock tool: looks up a container in the fake data."""
    container_number = container_number.strip().upper()
    if container_number in FAKE_SHIPMENTS:
        return {"container_number": container_number, **FAKE_SHIPMENTS[container_number]}
    return {"error": f"Container {container_number} not found"}


# ---------- 2. Describe the tool to the AI (name, purpose, arguments) ----------
TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_shipment_status",
        "description": "Get the current status, location and ETA of a shipping container.",
        "parameters": {
            "type": "object",
            "properties": {
                "container_number": {
                    "type": "string",
                    "description": "The container number, 4 letters and 7 digits, e.g. MSKU1234567",
                }
            },
            "required": ["container_number"],
        },
    },
}]

AVAILABLE_TOOLS = {"get_shipment_status": get_shipment_status}


# ---------- 3. Logging: write every tool call to the screen and to a file ----------
def log_tool_call(question, tool_name, arguments, result):
    entry = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "question": question,
        "tool": tool_name,
        "arguments": arguments,
        "result": result,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"  [TOOL CALL] {tool_name}({arguments}) -> {result}")


# ---------- 4. Talk to the AI (one round) ----------
def chat(messages):
    response = requests.post(f"{OLLAMA}/api/chat", json={
        "model": CHAT_MODEL,
        "messages": messages,
        "tools": TOOLS,
        "stream": False,
        "options": {"temperature": 0},
    })
    data = response.json()
    if "error" in data:
        print("Ollama error:", data["error"])
        exit()
    return data["message"]


# ---------- 5. The agent loop: ask -> maybe call tool -> answer ----------
def run_agent(question, max_rounds=3):
    messages = [
        {"role": "system", "content": (
            "You are a logistics assistant. If the user asks about a specific container, "
            "use the get_shipment_status tool. Answer only with facts from the tool result. "
            "If the container is not found, say so. Do not invent data."
        )},
        {"role": "user", "content": question},
    ]

    for _ in range(max_rounds):
        reply = chat(messages)
        messages.append(reply)

        tool_calls = reply.get("tool_calls") or []
        if not tool_calls:                       # no tool needed -> this is the final answer
            return reply.get("content", "").strip()

        for call in tool_calls:                  # the AI wants to use a tool
            name = call["function"]["name"]
            arguments = call["function"].get("arguments", {})
            if isinstance(arguments, str):       # some models send arguments as text
                arguments = json.loads(arguments)

            if name in AVAILABLE_TOOLS:
                try:
                    result = AVAILABLE_TOOLS[name](**arguments)
                except TypeError as error:       # wrong or missing arguments
                    result = {"error": f"Bad arguments: {error}"}
            else:
                result = {"error": f"Unknown tool: {name}"}

            log_tool_call(question, name, arguments, result)
            messages.append({"role": "tool", "content": json.dumps(result)})

    return "(Stopped: too many tool calls)"


# ---------- Run test questions ----------
questions = [
    "Where is container MSKU1234567?",              # known container -> tool call expected
    "When will CMAU1111111 arrive, and why is it late?",  # delayed container
    "What is the status of ABCD9999999?",           # unknown container -> should say not found
    "What does FOB mean?",                          # general question -> NO tool call expected
]

for question in questions:
    print("=" * 70)
    print("QUESTION:", question)
    answer = run_agent(question)
    print("ANSWER:", answer)
    print()

print(f"All tool calls were saved to {LOG_FILE}")