from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ingestion.document_loader import load_document
from ingestion.graph_builder import build_graph
from query.query_executor import execute_question
from query.answer_generator import generate_answer
from db import close_driver

# ── App ──────────────────────────────────────────────

app = FastAPI(
    title="Knowledge Graph QA System",
    description="Upload documents, build knowledge graphs, and ask questions.",
    version="1.0.0",
)

# ── CORS ─────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ───────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    cypher: str
    graph_data: list[dict]


class UploadResponse(BaseModel):
    status: str
    chunks_processed: int
    triples_created: int


# ── Events ───────────────────────────────────────────

@app.on_event("shutdown")
def shutdown():
    close_driver()


# ── Routes ───────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)):
    """Upload a document (PDF or TXT) to build the knowledge graph."""
    try:
        text = load_document(file)

        if not text:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from the uploaded file.",
            )

        stats = build_graph(text)

        return UploadResponse(
            status="graph_created",
            chunks_processed=stats["chunks_processed"],
            triples_created=stats["triples_created"],
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Ask a question against the knowledge graph."""
    try:
        cypher, data = execute_question(request.question)
        answer = generate_answer(request.question, data)

        return ChatResponse(
            answer=answer,
            cypher=cypher,
            graph_data=data,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
