# AI Testing Practice

My learning projects for testing AI / LLM applications. I test LLM-based applications in a logistics context. I work as a manual QA engineer and am building the skills to test AI systems: evaluation, RAG, agents and safety.

All examples run locally with Ollama, so no paid API is needed.

## What is inside

- `test_ollama.py` - Sends one question to a local LLM. Tests that the setup works
- `temperature_test.py` – Sends the same prompt 10 times at temperature 0 and 1, saves results to results.csv Shows that LLM answers change, and how temperature affects it
- `tiny_rag.py` – a tiny RAG system over 5 carrier SOP pages, printing retrieved chunks next to every answer. Tests retrieval quality and whether answers stay faithful to the documents
- `agent_with_tool.py` - An agent with one mock tool (get_shipment_status); every tool call is logged to tool_calls.log . Tests Tool choice, tool arguments, error handling and hallucination

## How to run

**Requirements**: Python 3, Ollama and the requests library.
```
ollama pull llama3.2:latest
ollama pull nomic-embed-text
pip install requests
```

Then run any script:
```
python temperature_test.py
python tiny_rag.py
python agent_with_tool.py
```