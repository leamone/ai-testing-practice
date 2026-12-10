import requests
import csv

# ---- Settings ----
MODEL = "llama3.2:latest"
PROMPT = (
    "You classify logistics emails. Answer with exactly one word: "
    "tracking, booking, invoice or complaint. "
    "Email: This is the third time I ask where my shipment is!!"
)

# ---- Function that asks the AI one question ----
def ask_llm(prompt, temperature):
    response = requests.post("http://localhost:11434/api/generate", json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature},
    })
    data = response.json()
    if "error" in data:                      # stop with a clear message if Ollama has a problem
        print("Ollama error:", data["error"])
        exit()
    return data["response"].strip()          # strip() removes extra spaces and new lines

# ---- Ask 10 times at each temperature ----
results = []
for temperature in [0.0, 1.0]:
    for run in range(1, 11):                 # run = 1, 2, ... 10
        answer = ask_llm(PROMPT, temperature)
        results.append({"temperature": temperature, "run": run, "answer": answer})
        print(f"Temperature {temperature}, run {run}: {answer}")

# ---- Save all answers to a CSV file (opens in Excel) ----
with open("results.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["temperature", "run", "answer"])
    writer.writeheader()
    writer.writerows(results)
print("\nSaved all answers to results.csv")

# ---- Count how many different answers ----
for temperature in [0.0, 1.0]:
    answers = [r["answer"] for r in results if r["temperature"] == temperature]
    different = set(answers)                 # a set keeps each different answer only once
    print(f"\nTemperature {temperature}: {len(different)} different answers out of {len(answers)}")
    for a in different:
        print(f"  {answers.count(a)} times: {a}")