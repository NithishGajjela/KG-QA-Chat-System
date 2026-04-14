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
- **User Authentication** — Secure login and user-scoped data isolation using Firebase Authentication
- **Interactive Chat UI** — Modern chat interface with UI badges for data sourcing, message history, file upload, and typing indicators
- **Knowledge Graph Viewer** — Visualize the graph structure directly in the UI using React Flow
- **Chat History & Sessions** — Persistent chat sessions with message history for each user
- **Multi-User Support** — Isolated knowledge graphs and documents per authenticated user

---

## 🛠️ Tech Stack

| Layer      | Technology                        |
| ---------- | --------------------------------- |
| Frontend   | Next.js 16, React 19, TypeScript, Tailwind CSS, React Flow |
| Backend    | Python 3.10+, FastAPI, Neo4j, FAISS |
| Database   | Neo4j (Graph) & FAISS (Vector)    |
| AI Model   | Google Gemini API                 |
| Auth       | Firebase Authentication           |

---

## 🔄 How It Works

### Architecture Overview

The system follows a modular, full-stack architecture with clear separation of concerns:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Document      │    │   LLM Triple     │    │   Knowledge     │
│   Ingestion     │───▶│   Extraction     │───▶│   Graph         │
│   Pipeline      │    │   Engine         │    │   Construction  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                       │
                                                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Natural       │    │   Cypher Query   │    │   Graph         │
│   Language      │───▶│   Generation     │───▶│   Execution     │
│   Questions     │    │   & Validation   │    │   Engine        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         ▲                       ▲                       │
         │                       │                       ▼
         │              ┌──────────────────┐    ┌─────────────────┐
         │              │   Vector Search  │    │   Answer        │
         │              │   Fallback       │◄───│   Synthesis     │
         │              └──────────────────┘    └─────────────────┘
         │                       ▲                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌──────────────────┐
                    │   User Interface │
                    │   & Visualization│
                    └──────────────────┘
```

### Workflow

1. **Ingestion Phase**:
   - User uploads a document (PDF/DOCX/TXT) via the web interface
   - Document is parsed and split into text chunks
   - Google Gemini LLM extracts (Entity, Relation, Entity) triples from each chunk
   - Entities are normalized and deduplicated
   - Triples are stored in Neo4j as nodes and relationships
   - Text chunks are embedded using Gemini and indexed in FAISS vector store

2. **Query Phase**:
   - User asks a question in natural language
   - Gemini generates a Cypher query to search the knowledge graph
   - Query is validated for safety (read-only operations only)
   - Cypher query executes on Neo4j
   - If no results, system falls back to semantic vector search on FAISS
   - Gemini synthesizes a natural language answer from retrieved data
   - Response includes source attribution (graph vs. vector)

3. **User Management**:
   - Firebase handles user authentication and session management
   - All data (graphs, documents, chat history) is scoped to individual users
   - Chat sessions persist across browser sessions

---

## 📁 Project Structure

```
LLM_KG/
├── PAPER_DESCRIPTION.md          # Detailed technical paper and AI agent prompt
├── README.md                     # This file
├── .env.example                  # Environment variable template
├── .gitignore                    # Git ignore rules
├── backend/
│   ├── auth/                     # Firebase authentication and user management
│   │   ├── __init__.py
│   │   ├── chat_history.py       # Chat session persistence
│   │   ├── dependencies.py       # FastAPI auth dependencies
│   │   ├── firebase_admin.py     # Firebase admin SDK setup
│   │   └── safe_query.py         # Safe Cypher query execution
│   ├── ingestion/                # Document loading, triple extraction, graph building
│   │   ├── __init__.py
│   │   ├── document_loader.py    # Multi-format document parsing
│   │   ├── triple_extractor.py   # LLM-powered triple extraction
│   │   ├── entity_normalizer.py  # Entity deduplication and normalization
│   │   └── graph_builder.py      # Neo4j graph construction
│   ├── query/                    # Cypher generation, validation, execution, answer generation
│   │   ├── __init__.py
│   │   ├── cypher_generator.py   # LLM Cypher query generation
│   │   ├── cypher_validator.py   # Query safety validation
│   │   ├── query_executor.py     # Graph and vector query execution
│   │   ├── schema_inspector.py   # Graph schema analysis
│   │   └── answer_generator.py   # Natural language answer synthesis
│   ├── vector_store/             # FAISS vector database integration for fallback search
│   │   ├── __init__.py
│   │   ├── embedding_utils.py    # Text embedding generation
│   │   ├── vector_index.py       # FAISS index management
│   │   └── vector_search.py      # Semantic similarity search
│   ├── utils/                    # Retry logic and helpers
│   │   ├── __init__.py
│   │   └── retry_logic.py        # Exponential backoff retry
│   ├── config.py                 # Environment variable loading
│   ├── db.py                     # Neo4j driver setup
│   ├── main.py                   # FastAPI application entry point
│   └── requirements.txt          # Python dependencies
└── frontend/
    ├── public/                   # Static assets
    ├── src/
    │   ├── app/                  # Next.js pages and layout
    │   │   ├── globals.css       # Global styles
    │   │   ├── layout.tsx        # Root layout with providers
    │   │   ├── page.tsx          # Main chat page
    │   │   └── login/            # Authentication pages
    │   │       └── page.tsx      # Login page
    │   ├── components/           # React UI components
    │   │   ├── AuthGuard.tsx     # Route protection
    │   │   ├── ChatInput.tsx     # Message input component
    │   │   ├── ChatWindow.tsx    # Chat message display
    │   │   ├── GraphPanel.tsx    # Knowledge graph visualization
    │   │   ├── MessageBubble.tsx # Individual message component
    │   │   ├── Providers.tsx     # Context providers
    │   │   ├── Sidebar.tsx       # Document and session sidebar
    │   │   └── TypingIndicator.tsx # Chat typing animation
    │   ├── lib/                  # Utility libraries
    │   │   ├── auth.tsx          # Firebase auth helpers
    │   │   ├── firebase.ts       # Firebase client config
    │   │   └── storage.ts        # Local storage utilities
    │   └── types.ts              # TypeScript type definitions
    ├── eslint.config.mjs         # ESLint configuration
    ├── next-env.d.ts             # Next.js type definitions
    ├── next.config.ts            # Next.js configuration
    ├── package.json              # Node.js dependencies
    ├── postcss.config.mjs        # PostCSS configuration
    ├── README.md                 # Frontend-specific documentation
    └── tsconfig.json             # TypeScript configuration
```

---

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Neo4j** instance (local or [Aura cloud](https://neo4j.com/cloud/aura/))
- **Google Gemini API key** ([Get one here](https://ai.google.dev/))
- **Firebase project** with Authentication enabled ([Set up here](https://console.firebase.google.com/))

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
# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Neo4j Database
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password_here

# Vector Store
VECTOR_DB_PATH=vector_store
EMBEDDING_MODEL=models/text-embedding-004

# Firebase (for authentication)
FIREBASE_PROJECT_ID=your_firebase_project_id
FIREBASE_PRIVATE_KEY_ID=your_private_key_id
FIREBASE_PRIVATE_KEY=your_private_key
FIREBASE_CLIENT_EMAIL=your_client_email
FIREBASE_CLIENT_ID=your_client_id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token
FIREBASE_AUTH_PROVIDER_CERT_URL=https://www.googleapis.com/oauth2/v1/certs
FIREBASE_CLIENT_CERT_URL=your_client_cert_url
```

For Firebase setup:
1. Go to Firebase Console → Project Settings → Service Accounts
2. Generate a new private key and download the JSON
3. Copy the values from the JSON to your `.env` file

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
2. Sign up/Login using Firebase Authentication
3. Upload a PDF, DOCX, or TXT document using the attachment button
4. Wait for the knowledge graph and vector index to be built
5. Ask questions about the document in the chat
6. View your knowledge graph in the visualization panel
7. Access chat history and previous sessions from the sidebar

---

## 📜 License

This project is for academic and educational purposes.
