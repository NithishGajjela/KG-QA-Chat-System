from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import uuid

from ingestion.document_loader import load_document
from ingestion.graph_builder import build_graph
from query.query_executor import execute_question
from query.answer_generator import generate_answer
from db import get_session, close_driver
from auth.dependencies import get_current_user
from auth.firebase_admin import is_firebase_configured
from auth.safe_query import execute_safe_query
from auth.chat_history import save_chat_message, load_chat_sessions

# ── Constants ────────────────────────────────────────

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx", ".doc"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

# ── App ──────────────────────────────────────────────

app = FastAPI(
    title="Knowledge Graph QA System",
    description="Upload documents, build knowledge graphs, and ask questions.",
    version="2.0.0",
)

# ── CORS ─────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ───────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str
    document_id: str | None = None
    session_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    cypher: str
    graph_data: list[dict]
    result_count: int = 0
    used_fallback: bool = False
    source: str = "graph"


class UploadResponse(BaseModel):
    status: str
    chunks_processed: int
    triples_created: int
    document_id: str


# ── Events ───────────────────────────────────────────

@app.on_event("shutdown")
def shutdown():
    close_driver()


# ── Routes ───────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "ok",
        "auth_configured": is_firebase_configured(),
    }


@app.post("/upload", response_model=UploadResponse)
async def upload(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """Upload a document (PDF or TXT) to build the knowledge graph."""
    try:
        user_id = user["user_id"]
        document_id = str(uuid.uuid4())

        # ── File type validation ──────────────────
        ext = os.path.splitext(file.filename or "")[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type '{ext}'. Only .pdf, .txt, .docx and .doc files are allowed.",
            )

        # ── File size validation ──────────────────
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large ({len(contents)} bytes). Maximum allowed size is 5 MB.",
            )
        # Reset file pointer so load_document can read it
        await file.seek(0)

        text = load_document(file)

        if not text:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from the uploaded file.",
            )

        stats = build_graph(text, user_id=user_id, document_id=document_id)

        return UploadResponse(
            status="graph_created",
            chunks_processed=stats["chunks_processed"],
            triples_created=stats["triples_created"],
            document_id=document_id,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user: dict = Depends(get_current_user),
):
    """Ask a question against the knowledge graph."""
    try:
        user_id = user["user_id"]
        result = execute_question(
            request.question,
            user_id=user_id,
            document_id=request.document_id,
        )
        cypher = result.get("cypher", "")
        data = result.get("results", [])
        fallback_chunks = result.get("fallback_chunks", [])
        used_fallback = result.get("used_fallback", False)
        answer = generate_answer(
            request.question,
            data,
            fallback_chunks=fallback_chunks,
            used_fallback=used_fallback,
        )

        source = "vector" if used_fallback else "graph"

        # Save to chat history (best-effort, non-blocking)
        if request.session_id:
            save_chat_message(user_id, request.session_id, "user", request.question)
            save_chat_message(user_id, request.session_id, "assistant", answer)

        return ChatResponse(
            answer=answer,
            cypher=cypher,
            graph_data=data,
            result_count=len(data),
            used_fallback=used_fallback,
            source=source,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Chat History ─────────────────────────────────────

@app.get("/chat-history")
async def get_chat_history(user: dict = Depends(get_current_user)):
    """Load all chat sessions for the current user."""
    try:
        sessions = load_chat_sessions(user["user_id"])
        return {"sessions": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── User Documents ───────────────────────────────────

@app.get("/documents")
async def get_documents(user: dict = Depends(get_current_user)):
    """List all documents uploaded by the current user."""
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                "MATCH (e:Entity) WHERE e.user_id = $user_id "
                "RETURN DISTINCT e.document_id AS document_id "
                "LIMIT 100",
                user_id=user_id,
            )
            docs = [record["document_id"] for record in result if record["document_id"]]
        return {"documents": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Graph Preview (read-only, user-scoped) ───────────

@app.get("/graph-preview")
def graph_preview(user: dict = Depends(get_current_user)):
    """
    Return a small subgraph preview (max 30 nodes) for visualization.
    Filtered by user_id for data isolation.
    """
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                "MATCH (n)-[r]->(m) "
                "WHERE n.user_id = $user_id "
                "RETURN n, r, m LIMIT 30",
                user_id=user_id,
            )

            nodes_map: dict[str, dict] = {}
            edges: list[dict] = []

            for record in result:
                n = record["n"]
                m = record["m"]
                r = record["r"]

                n_id = str(n.element_id)
                m_id = str(m.element_id)

                # Determine the best label for a node
                n_label = (
                    n.get("name")
                    or n.get("title")
                    or (list(n.labels)[0] if n.labels else "Node")
                )
                m_label = (
                    m.get("name")
                    or m.get("title")
                    or (list(m.labels)[0] if m.labels else "Node")
                )

                nodes_map[n_id] = {"id": n_id, "label": str(n_label)}
                nodes_map[m_id] = {"id": m_id, "label": str(m_label)}

                edges.append({
                    "source": n_id,
                    "target": m_id,
                    "label": r.type,
                })

            return {
                "nodes": list(nodes_map.values()),
                "edges": edges,
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
