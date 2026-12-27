# 🔍 Truth Tracker

**A RAG-based real-time fact-checking pipeline for English, Urdu and Roman Urdu claims.**

> 🚧 **Status:** In development (Final Year Project, September 2026 – April 2027). The features below describe the target design.

## 📌 Overview

Misinformation spreads faster than it can be checked by hand, especially where content circulates in several languages. Truth Tracker takes a text claim, retrieves live news about it, matches the most relevant evidence and asks a Large Language Model (LLM) to reason over it.

For each claim, the system is designed to return:

- **Truth score** from 0 to 100%
- **Verdict:** Truth, Fake or Misleading
- **Explanation** in plain language
- **Source cards** linking to the evidence

## ⚙️ How It Works

```mermaid
flowchart LR
    A[1. Ingestion<br>and cleaning] --> B[2. Live retrieval<br>and embeddings]
    B --> C[3. Semantic<br>matching]
    C --> D[4. LLM<br>reasoning]
    D --> E[5. Results<br>dashboard]
```

1. **Ingestion:** detects the language, translates Urdu and Roman Urdu to English, and cleans the text.
2. **Retrieval:** fetches 5–10 news articles, splits them into ~500-character chunks and embeds them.
3. **Matching:** uses cosine similarity to pick the top 3 chunks, also considering source credibility.
4. **Reasoning:** sends the claim and evidence to the LLM, which replies in structured JSON.
5. **Output:** shows the truth meter, sources and explanation.

### Sample Output

Illustrative example:

```json
{
  "truth_authenticity": "85%",
  "news_verdict": "Truth",
  "reasoning_explanation": "The claim aligns closely with the retrieved reports..."
}
```

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React |
| Backend | Python, FastAPI |
| Orchestration | LangChain |
| LLM | Groq API (`openai/gpt-oss-20b`) |
| Embeddings | `all-MiniLM-L6-v2` (384 dimensions) |
| Vector store | ChromaDB |
| News retrieval | Google Search API / NewsAPI |
| Translation | Deep-Translator |
| Database | SQLite (development), PostgreSQL (production) |
| Deployment | Vercel (frontend), Render (backend) |

## 🗺️ Roadmap

- [ ] Claim ingestion and language detection
- [ ] Live retrieval and embeddings
- [ ] Semantic retrieval engine
- [ ] LLM reasoning with JSON output
- [ ] Web dashboard
- [ ] Benchmarking on fake-news datasets (stretch goal)

## ⚠️ Limitations

- Text claims only; images, video and audio are not verified.
- Results depend on the quality and coverage of retrieved sources.
- The verdict is an informed estimate, not an official or legal ruling.

## 👩‍💻 Team

- Minahil Iftikhar
- Zainab Ahmad
- Hafsa Mazhar

**Supervisor:** Dr. Mirza Ahsan Ullah
Department of Software Engineering, University of Gujrat
