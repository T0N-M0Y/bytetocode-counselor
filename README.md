---
title: Byte To Code Counselor
emoji: 💬
colorFrom: green
colorTo: gray
sdk: docker
app_port: 8501
pinned: false
---

# 💬 Byte to Code — AI Student Counselor

An AI-powered student counselor chatbot for **Byte to Code**, an EdTech platform. It answers student inquiries about courses, pricing, scholarships, and enrollment in a natural, human-like way — and intelligently escalates special requests to the human team.

Built to automate repetitive WhatsApp support while keeping conversations warm and on-brand.

🔗 **Live Demo:** [Hugging Face Space](https://huggingface.co/spaces/tanmoy96/bytetocode-counselor)
💻 **GitHub:** [github.com/T0N-M0Y/bytetocode-counselor](https://github.com/T0N-M0Y/bytetocode-counselor)

---

##  Features

- **Conversational RAG** — answers grounded in a structured knowledge base, not guesswork.
- **Bilingual** — understands and replies in Bangla, English, and Banglish (the way students actually write).
- **Human-like persona** — talks like a real support representative, never reveals it is an AI.
- **Smart escalation** — hands off special requests (custom discounts, complaints, missing info) to the human team with a clear signal, instead of inventing answers.
- **Hallucination control** — strictly refuses to fabricate prices, policies, or numbers not in its data.
- **Static / dynamic data separation** — course pricing & offers live in a separate file, so business updates need no re-indexing.
- **WhatsApp-style UI** — familiar chat interface with branding, timestamps, and escalation badges.
- **REST API** — a FastAPI backend exposes the counselor via a `/chat` endpoint.

---

##  Architecture

```
Student → Streamlit (WhatsApp-style UI) → Counselor Logic
                                              │
                  ┌───────────────────────────┼───────────────────────────┐
                  │                           │                           │
          RAG retrieval               Dynamic course data          Persona + escalation
        (ChromaDB, static KB)         (courses.json, live)         (prompt engineering)
                  │                           │                           │
                  └───────────────────────────┴───────────────────────────┘
                                              │
                                       Groq (Llama 3.3 70B)
                                              │
                                        Human-like reply
```

**Key design decision:** static knowledge (FAQs, course topics) is embedded in the vector store for retrieval, while dynamic business data (prices, offers, dates) is injected directly into the prompt — so updating a price never requires re-indexing the knowledge base.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Groq — Llama 3.3 70B |
| RAG | LangChain |
| Vector DB | ChromaDB |
| Embeddings | Multilingual MiniLM (sentence-transformers) |
| Backend | FastAPI (REST API) |
| Frontend | Streamlit (WhatsApp-style UI) |
| Deployment | Docker on Hugging Face Spaces |

---

##  Run Locally

```bash
# 1. Clone
git clone https://github.com/T0N-M0Y/bytetocode-counselor.git
cd bytetocode-counselor

# 2. Setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Add your Groq API key
cp .env.example .env
# edit .env and paste your GROQ_API_KEY

# 4a. Run the Streamlit UI
streamlit run app.py

# 4b. Or run the REST API
uvicorn api:app --reload --port 8000
# then open http://localhost:8000/docs
```

---

##  API Usage

`POST /chat`

```json
{
  "message": "course koto taka?",
  "history": []
}
```

Response:

```json
{
  "answer": "কোর্সটির রেগুলার ফি ৪,৫৯৯ টাকা, তবে এখন Early Bird অফারে মাত্র ৩,০০০ টাকা...",
  "needs_human": false
}
```

---

##  Project Structure

```
bytetocode-counselor/
├── src/
│   ├── knowledge_base.py    # load static KB + dynamic course info
│   ├── embeddings.py        # multilingual embedding model
│   ├── vectorstore.py       # ChromaDB build/load
│   ├── prompts.py           # counselor persona + escalation rules
│   └── counselor.py         # RAG + persona + retry logic
├── data/
│   ├── knowledge_base.json  # static: FAQs, course topics (embedded)
│   └── courses.json         # dynamic: price, offer, payment (injected)
├── app.py                   # Streamlit WhatsApp-style UI
├── api.py                   # FastAPI REST backend
├── Dockerfile
└── requirements.txt
```

---

## 📝 License

MIT