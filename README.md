# 🧠 KG QA Chat System

A **Knowledge Graph Question Answering** system that converts documents into a [Neo4j](https://neo4j.com/) knowledge graph and answers questions through an interactive chat interface using LLM-assisted Cypher queries.

> Upload a document → Build a knowledge graph → Ask questions in natural language

---

## ✨ Features

- **Document Ingestion** — Upload PDF, DOCX, or TXT files to automatically extract knowledge triples and text chunks
- **Knowledge Graph Construction** — Entities and relationships are stored in Neo4j as a structured graph
- **Vector Search Fallback** — Integrates FAISS to gracefully fall back to semantic search when graph queries yield no direct results
- **Natural Language QA** — Ask questions in plain English; the system generates Cypher queries behind the scenes
- **LLM-Powered, Knowledge-Grounded** — Google Gemini generates queries and answers, but only from graph/document data (no hallucination)
- **Read-Only Safety** — Cypher queries are validated to prevent any destructive operations
- **Interactive Chat UI** — Modern chat interface with UI badges for data sourcing, message history, file upload, and typing indicators
- **Knowledge Graph Viewer** — Visualize the graph structure directly in the UI

---

## 🛠️ Tech Stack

| Layer      | Technology                        |
| ---------- | --------------------------------- |
| Frontend   | Next.js, React, Tailwind CSS     |
| Backend    | Python, FastAPI                   |
| Database   | Neo4j (Graph) & FAISS (Vector)    |
| AI Model   | Google Gemini API                 |

---

## 🔄 How It Works

```text
┌─────────────┐     ┌──────────────────┐     ┌──────────────┐
│  Upload Doc  │────▶│  Extract Triples │────▶│  Store in    │
│(PDF/DOCX/TXT)│     │  (Gemini LLM)    │     │  Neo4j Graph │
└─────────────┘     └──────────────────┘     └──────────────┘
                                  │
                                  ▼
                            ┌──────────────┐
                            │  Index in    │
                            │  FAISS Vector│
                            └──────────────┘

┌─────────────┐     ┌──────────────────┐     ┌──────────────┐     ┌──────────────┐
│  Ask a       │────▶│  Generate Cypher │────▶│  Execute on  │────▶│  Generate    │
│  Question    │     │  (Gemini LLM)    │     │  Neo4j       │     │  NL Answer   │
└─────────────┘     └──────────────────┘     └──────────────┘     └──────────────┘
                                                    │ (if no results)
                                                    ▼
                                             ┌──────────────┐
                                             │  Fallback to │
                                             │  FAISS Vector│
                                             └──────────────┘
```

1. **Ingestion**: Documents are split into chunks. Gemini extracts `(Entity, Relation, Entity)` triples, which are stored in Neo4j. The chunks are simultaneously embedded and stored in a FAISS vector index.
2. **Querying**: User question → Gemini generates a Cypher query → executed on Neo4j. If graph results are empty, the system falls back to a semantic vector search. Gemini then summarizes the retrieved results (graph or vector) in natural language.

---

## 📁 Project Structure

```
LLM_KG/
├── backend/
│   ├── ingestion/          # Document loading, triple extraction, graph building
│   │   ├── document_loader.py
│   │   ├── triple_extractor.py
│   │   ├── entity_normalizer.py
│   │   └── graph_builder.py
│   ├── query/              # Cypher generation, validation, execution, answer generation
│   │   ├── cypher_generator.py
│   │   ├── cypher_validator.py
│   │   ├── query_executor.py
│   │   ├── schema_inspector.py
│   │   └── answer_generator.py
│   ├── vector_store/       # FAISS vector database integration for fallback search
│   │   ├── embedding_utils.py
│   │   ├── vector_index.py
│   │   └── vector_search.py
│   ├── utils/              # Retry logic and helpers
│   ├── config.py           # Environment variable loading
│   ├── db.py               # Neo4j driver setup
│   ├── main.py             # FastAPI application entry point
│   └── requirements.txt    # Python dependencies
├── frontend/
│   └── src/
│       ├── app/            # Next.js pages and layout
│       └── components/     # React UI components
├── .env.example            # Environment variable template
├── .gitignore
└── README.md
```

---

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Neo4j** instance (local or [Aura cloud](https://neo4j.com/cloud/aura/))
- **Google Gemini API key** ([Get one here](https://ai.google.dev/))

### 1. Clone the Repository

```bash
git clone https://github.com/NithishGajjela/KG-QA-Chat-System.git
cd KG-QA-Chat-System
```

### 2. Set Up Environment Variables

```bash
cp .env.example backend/.env
```

Edit `backend/.env` and fill in your actual credentials:

```env
GEMINI_API_KEY=your_gemini_api_key_here
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password_here
VECTOR_DB_PATH=vector_store
EMBEDDING_MODEL=models/text-embedding-004
```

### 3. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`. Check health at `http://localhost:8000/health`.

### 4. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI will be available at `http://localhost:3000`.

### 5. Use the App

1. Open `http://localhost:3000` in your browser
2. Upload a PDF, DOCX, or TXT document using the attachment button
3. Wait for the knowledge graph and vector index to be built
4. Ask questions about the document in the chat

---

## 📜 License

This project is for academic and educational purposes.
