import requests
import math

# ---------- Settings ----------
CHAT_MODEL = "llama3.2:latest"         # the model that answers (from "ollama list")
EMBED_MODEL = "nomic-embed-text"   # the model that turns text into numbers
TOP_K = 2                          # how many chunks to retrieve per question
OLLAMA = "http://localhost:11434"

# ---------- 1. The 5 carrier SOP pages (made-up example data) ----------
PAGES = {
    "SOP-01 Booking and cut-off": """
Bookings for FCL sea freight must be made at least 7 days before vessel departure.
Each booking needs the shipper name, port of loading, port of discharge, container type and number of containers.

The cargo cut-off is 48 hours before vessel departure. Containers arriving at the terminal after cut-off are rolled to the next vessel.

The documentation cut-off (shipping instructions and VGM) is 24 hours before cargo cut-off. Late documents cause a late fee of 75 EUR per bill of lading.
""",
    "SOP-02 Dangerous goods": """
Dangerous goods (DG) must be declared at booking with the UN number, IMO class and packing group.
A Dangerous Goods Declaration signed by the shipper is required for every DG shipment.

DG bookings need approval from the carrier's DG desk. Approval takes up to 3 working days.

Class 1 explosives and class 7 radioactive materials are not accepted on standard services.
""",
    "SOP-03 Reefer containers": """
Reefer containers carry temperature-controlled cargo such as fruit, meat and pharmaceuticals.
The shipper must state the set temperature in Celsius and the ventilation setting at booking.

Reefer containers must be pre-cooled before loading. The cargo itself must already be at the set temperature.

During the voyage the temperature is logged every hour. Temperature deviations above 2 degrees must be reported to the customer within 24 hours.
""",
    "SOP-04 Demurrage and detention": """
Demurrage is charged when a full container stays in the terminal longer than the free time.
The standard free time at the port of discharge is 5 calendar days.

Detention is charged when the customer keeps the container outside the terminal longer than the free time.
Standard detention free time is 7 calendar days for dry containers and 3 days for reefers.

After free time, demurrage costs 60 EUR per container per day for the first 5 days, then 120 EUR per day.
""",
    "SOP-05 Cargo damage claims": """
Visible cargo damage must be noted on the delivery receipt at the time of delivery.
Hidden damage must be reported in writing within 3 days of delivery.

A claim must include the bill of lading number, photos of the damage, the commercial invoice and a damage survey report.

The carrier answers a complete claim within 30 days. Liability is limited according to the bill of lading terms.
""",
}


# ---------- 2. Chunking: cut each page into small pieces ----------
def chunk_pages(pages):
    chunks = []
    for title, text in pages.items():
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        for number, paragraph in enumerate(paragraphs, start=1):
            chunks.append({
                "source": f"{title} (part {number})",
                "text": paragraph,
            })
    return chunks


# ---------- 3. Embedding: turn text into a list of numbers ----------
def embed(texts):
    response = requests.post(f"{OLLAMA}/api/embed", json={
        "model": EMBED_MODEL,
        "input": texts,
    })
    data = response.json()
    if "error" in data:
        print("Ollama error (embedding):", data["error"])
        exit()
    return data["embeddings"]


# ---------- 4. Similarity: how close are two lists of numbers? ----------
def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    length_a = math.sqrt(sum(x * x for x in a))
    length_b = math.sqrt(sum(y * y for y in b))
    return dot / (length_a * length_b)


# ---------- 5. Search: find the chunks most similar to the question ----------
def search(question, chunks, top_k=TOP_K):
    question_vector = embed([question])[0]
    for chunk in chunks:
        chunk["score"] = cosine_similarity(question_vector, chunk["vector"])
    ranked = sorted(chunks, key=lambda c: c["score"], reverse=True)
    return ranked[:top_k]


# ---------- 6. Answer: give the retrieved chunks to the LLM ----------
def answer(question, retrieved):
    context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in retrieved)
    prompt = (
        "You are a logistics assistant. Answer the question using ONLY the context below. "
        "If the answer is not in the context, say exactly: I don't know.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer in 1-2 sentences:"
    )
    response = requests.post(f"{OLLAMA}/api/generate", json={
        "model": CHAT_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    })
    data = response.json()
    if "error" in data:
        print("Ollama error (answer):", data["error"])
        exit()
    return data["response"].strip()


# ---------- Run everything ----------
chunks = chunk_pages(PAGES)
print(f"Cut {len(PAGES)} pages into {len(chunks)} chunks.")

vectors = embed([c["text"] for c in chunks])
for chunk, vector in zip(chunks, vectors):
    chunk["vector"] = vector
print(f"Embedded all chunks. Each chunk is now {len(vectors[0])} numbers.\n")

questions = [
    "What is the cargo cut-off time?",
    "How much does demurrage cost after the free time?",
    "What must the shipper tell us when booking a reefer container?",
    "How long do I have to report hidden damage?",
    "Does the carrier accept live animals?",   # NOT in the pages: should say "I don't know"
]

for question in questions:
    retrieved = search(question, chunks)
    print("=" * 70)
    print("QUESTION:", question)
    print("-" * 70)
    print("RETRIEVED CHUNKS:")
    for c in retrieved:
        short_text = c["text"].replace("\n", " ")[:120]
        print(f"  ({c['score']:.2f}) {c['source']}: {short_text}...")
    print("-" * 70)
    print("ANSWER:", answer(question, retrieved))
    print()