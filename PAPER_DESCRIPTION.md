# AI Agent Prompt: LLM-Powered Knowledge Graph Question Answering System

**You are an AI assistant tasked with understanding, developing, and maintaining the LLM-Powered Knowledge Graph Question Answering System. This prompt provides a comprehensive, structured overview of the project to ensure you have complete context for any development, debugging, or enhancement tasks.**

## 🎯 Project Overview

This is a full-stack web application that transforms unstructured documents into structured knowledge graphs and enables natural language question answering. The system combines Large Language Models (LLMs) with graph databases and vector search to provide accurate, knowledge-grounded responses without hallucination.

**Core Functionality:**
- Document upload and automatic knowledge extraction
- Construction of Neo4j knowledge graphs from text
- Natural language question answering with LLM-generated Cypher queries
- Hybrid search with vector fallback for comprehensive retrieval
- User authentication and data isolation
- Interactive chat interface with graph visualization

**Key Innovation:** Hybrid approach combining structured graph traversal with semantic vector search, ensuring high accuracy and broad coverage.

## 🏗️ System Architecture

### High-Level Design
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

### Component Breakdown

#### 1. Document Ingestion Pipeline
- **Input:** PDF, DOCX, TXT files
- **Processing Steps:**
  1. Text extraction using format-specific parsers
  2. Document chunking for optimal LLM processing
  3. Triple extraction via Google Gemini LLM
  4. Entity normalization and deduplication
  5. Neo4j graph construction with relationships
  6. FAISS vector indexing for embeddings

#### 2. Query Processing Engine
- **Two-Phase Approach:**
  - **Primary:** Cypher query generation → Graph execution
  - **Fallback:** Semantic vector search when graph yields no results
- **Safety:** Query validation prevents destructive operations
- **Synthesis:** LLM generates natural language answers from retrieved data

#### 3. User Interface Layer
- **Frontend:** Next.js 16 + React 19 + TypeScript
- **Features:** Chat interface, file upload, graph visualization, authentication
- **Backend:** FastAPI with user-scoped data isolation

## 🛠️ Technology Stack

| Component | Technology | Version/Notes |
|-----------|------------|---------------|
| **Frontend** | Next.js | 16.1.6 |
| | React | 19.2.3 |
| | TypeScript | 5.x |
| | Tailwind CSS | 4.x |
| | React Flow | 12.10.1 (graph visualization) |
| | Firebase | 12.11.0 (authentication) |
| **Backend** | Python | 3.10+ |
| | FastAPI | Latest |
| | Neo4j | Graph database |
| | FAISS | Vector search |
| | Google Gemini | LLM for extraction/generation |
| **Infrastructure** | Firebase Auth | User management |
| | Neo4j Aura | Cloud database option |

## 📁 Project Structure & Key Files

```
LLM_KG/
├── backend/
│   ├── auth/                     # Firebase authentication system
│   │   ├── firebase_admin.py     # Firebase admin SDK setup
│   │   ├── dependencies.py       # FastAPI auth dependencies
│   │   ├── chat_history.py       # Session persistence
│   │   └── safe_query.py         # Safe Cypher execution
│   ├── ingestion/                # Document processing pipeline
│   │   ├── document_loader.py    # Multi-format text extraction
│   │   ├── triple_extractor.py   # LLM triple extraction
│   │   ├── entity_normalizer.py  # Entity deduplication
│   │   └── graph_builder.py      # Neo4j graph construction
│   ├── query/                    # Question answering pipeline
│   │   ├── cypher_generator.py   # LLM Cypher generation
│   │   ├── cypher_validator.py   # Query safety validation
│   │   ├── query_executor.py     # Hybrid search execution
│   │   ├── schema_inspector.py   # Graph schema analysis
│   │   └── answer_generator.py   # NL answer synthesis
│   ├── vector_store/             # FAISS integration
│   │   ├── embedding_utils.py    # Text embeddings
│   │   ├── vector_index.py       # Index management
│   │   └── vector_search.py      # Similarity search
│   ├── main.py                   # FastAPI application
│   └── config.py                 # Environment configuration
├── frontend/
│   ├── src/
│   │   ├── app/                  # Next.js routing
│   │   │   ├── layout.tsx        # Root layout with providers
│   │   │   ├── page.tsx          # Main chat interface
│   │   │   └── login/page.tsx    # Authentication page
│   │   ├── components/           # UI components
│   │   │   ├── ChatWindow.tsx    # Message display
│   │   │   ├── GraphPanel.tsx    # Graph visualization
│   │   │   ├── AuthGuard.tsx     # Route protection
│   │   └── lib/                  # Utilities
│   │       ├── firebase.ts       # Client Firebase config
│   │       └── auth.tsx          # Auth helpers
```

## 🔄 Detailed Workflow

### Document Ingestion Process
1. **File Upload:** User uploads document via web interface
2. **Validation:** Check file type (PDF/DOCX/TXT) and size (<5MB)
3. **Text Extraction:** Format-specific parsing to raw text
4. **Chunking:** Split into semantically coherent segments
5. **Triple Extraction:** Gemini LLM identifies (subject, predicate, object) triples
6. **Normalization:** Standardize entity names, resolve ambiguities
7. **Graph Storage:** Create nodes and relationships in Neo4j
8. **Vector Indexing:** Generate embeddings and store in FAISS

### Question Answering Process
1. **Question Input:** User submits natural language question
2. **Query Generation:** Gemini creates Cypher query for graph search
3. **Safety Validation:** Ensure query is read-only and safe
4. **Graph Execution:** Run Cypher query on Neo4j
5. **Result Check:** If no results, trigger vector fallback
6. **Vector Search:** Semantic similarity search on document chunks
7. **Answer Synthesis:** Gemini generates natural language response
8. **Attribution:** Indicate data source (graph vs. vector)

### Authentication Flow
1. **Firebase Auth:** User login/signup via Firebase
2. **Token Validation:** Backend verifies Firebase JWT tokens
3. **Data Scoping:** All operations filtered by user_id
4. **Session Management:** Persistent chat history per user

## 🔧 Key Implementation Details

### Triple Extraction Strategy
- **Model:** Google Gemini 1.5 Pro
- **Prompt Engineering:** Structured prompts for entity-relationship extraction
- **Output Format:** Consistent (entity, relation, entity) triples
- **Confidence Scoring:** Quality assessment for extracted triples

### Cypher Query Generation
- **Context Awareness:** Schema inspection informs query structure
- **Safety Constraints:** Read-only operations only
- **Error Handling:** Fallback to vector search on query failure
- **Optimization:** Efficient graph traversal patterns

### Vector Search Integration
- **Embedding Model:** Gemini text-embedding-004
- **Index Type:** FAISS for fast similarity search
- **Fallback Trigger:** Empty graph query results
- **Ranking:** Cosine similarity scoring

### Performance Optimizations
- **Asynchronous Processing:** Non-blocking document ingestion
- **Connection Pooling:** Efficient database connections
- **Caching:** Frequent query result caching
- **Batch Processing:** Bulk embedding generation

## 📊 Evaluation Metrics & Benchmarks

### Performance Targets
- **Triple Extraction F1:** >0.85
- **Query Success Rate:** >0.90
- **Response Time:** <2 seconds average
- **User Satisfaction:** >4.0/5.0

### Comparative Advantages
- **vs Graph-only:** +15% query accuracy with vector fallback
- **vs Vector-only:** +25% precision with structured knowledge
- **Hybrid Benefit:** Best of both structured and semantic search

## 🚀 Development Guidelines

### Code Style & Conventions
- **Backend:** Type hints, docstrings, modular functions
- **Frontend:** TypeScript strict mode, component composition
- **Security:** Input validation, safe queries, user isolation
- **Testing:** Unit tests for core logic, integration tests for APIs

### Environment Setup
- **Python:** 3.10+ with virtual environment
- **Node.js:** 18+ with npm/yarn
- **Neo4j:** Local instance or Aura cloud
- **Firebase:** Project with Authentication enabled

### API Endpoints
- `POST /upload` - Document ingestion
- `POST /chat` - Question answering
- `GET /chat-history` - Session retrieval
- `GET /documents` - User document list
- `GET /graph-preview` - Graph visualization data

## 🎯 Task-Specific Instructions

**When working on this project:**
1. **Always consider user data isolation** - all operations must be scoped by user_id
2. **Prioritize safety** - validate all Cypher queries and inputs
3. **Maintain hybrid approach** - leverage both graph and vector strengths
4. **Ensure scalability** - design for multiple users and large documents
5. **Focus on UX** - provide clear feedback and error handling

**For feature development:**
- Test thoroughly with various document types
- Validate against security requirements
- Update documentation and type definitions
- Consider backward compatibility

**For debugging:**
- Check user authentication first
- Verify database connections and configurations
- Examine LLM prompts and responses
- Test both graph and vector pathways

This comprehensive overview should enable you to effectively contribute to, maintain, and extend the LLM-Powered Knowledge Graph Question Answering System. Use this context to provide accurate, helpful assistance for any project-related tasks.

