from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, BackgroundTasks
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
from utils.domain_classifier import detect_domain
from utils.trust_scorer import TrustScoreStore

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx", ".doc"}
MAX_FILE_SIZE = 20 * 1024 * 1024

app = FastAPI(
    title="Knowledge Graph QA System",
    description="Upload documents, build knowledge graphs, and ask questions.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

trust_store = TrustScoreStore()

# <<< NEW >>> In-memory job status store — tracks async upload progress
# Key: document_id  Value: dict with status, counts, error
_upload_jobs: dict[str, dict] = {}


# ── Models ───────────────────────────────────────────────────────────────────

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
    document_id: str
    message: str                    # <<< NEW >>> tells user graph is building


# ── Background worker ─────────────────────────────────────────────────────────

def _build_graph_background(
    text:        str,
    user_id:     str,
    document_id: str,
    domain:      str,
    filename:    str,
) -> None:
    """
    Runs in a background thread via FastAPI BackgroundTasks.
    Updates _upload_jobs[document_id] so /upload-status can report progress.
    """
    _upload_jobs[document_id] = {"status": "processing", "chunks": 0, "triples": 0}
    try:
        stats = build_graph(
            text,
            user_id=user_id,
            document_id=document_id,
            domain=domain,
        )
        # Feed trust store
        for t in stats.get("triples", []):
            trust_store.add(
                subject    = t["entity1"],
                predicate  = t["relation"],
                object     = t["entity2"],
                confidence = t.get("confidence", 0.75),
                source     = filename,
                domain     = domain,
            )
        _upload_jobs[document_id] = {
            "status":  "done",
            "chunks":  stats["chunks_processed"],
            "triples": stats["triples_created"],
            "domain":  domain,
        }
    except Exception as e:
        _upload_jobs[document_id] = {"status": "error", "error": str(e)}


# ── Events ────────────────────────────────────────────────────────────────────

@app.on_event("shutdown")
def shutdown():
    close_driver()


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "auth_configured": is_firebase_configured()}


@app.post("/upload", response_model=UploadResponse)
async def upload(
    background_tasks: BackgroundTasks,              # <<< NEW >>>
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """
    Upload a document. Returns immediately with document_id.
    Graph builds in the background — poll /upload-status/{document_id}.

    CHANGED: was synchronous (blocked until graph built).
    Now returns in <1 second; extraction runs async.
    """
    try:
        user_id     = user["user_id"]
        document_id = str(uuid.uuid4())

        ext = os.path.splitext(file.filename or "")[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type '{ext}'. Allowed: .pdf .txt .docx .doc",
            )

        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max 5 MB.",
            )
        await file.seek(0)

        text = load_document(file)
        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text.")

        domain = detect_domain(text)

        # <<< NEW >>> Queue graph building — do NOT await it
        background_tasks.add_task(
            _build_graph_background,
            text, user_id, document_id, domain, file.filename or document_id,
        )

        return UploadResponse(
            status      = "processing",
            document_id = document_id,
            message     = "Document received. Graph is building — poll /upload-status/{document_id}",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# <<< NEW >>> Poll endpoint — lets frontend know when graph is ready
@app.get("/upload-status/{document_id}")
async def upload_status(
    document_id: str,
    user: dict = Depends(get_current_user),
):
    """
    Returns the current build status for a document_id.
    Status values: 'processing' | 'done' | 'error'
    """
    job = _upload_jobs.get(document_id)
    if not job:
        raise HTTPException(status_code=404, detail="Document ID not found.")
    return {"document_id": document_id, **job}


@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user: dict = Depends(get_current_user),
):
    """Ask a question against the knowledge graph."""
    try:
        user_id = user["user_id"]
        domain  = detect_domain(request.question)

        result = execute_question(
            request.question,
            user_id=user_id,
            document_id=request.document_id,
            domain=domain,
        )

        cypher         = result.get("cypher", "")
        data           = result.get("results", [])
        fallback_chunks = result.get("fallback_chunks", [])
        used_fallback  = result.get("used_fallback", False)

        answer = generate_answer(
            request.question,
            data,
            fallback_chunks=fallback_chunks,
            used_fallback=used_fallback,
        )

        source = "vector" if used_fallback else "graph"

        if request.session_id:
            save_chat_message(user_id, request.session_id, "user", request.question)
            save_chat_message(user_id, request.session_id, "assistant", answer)

        return ChatResponse(
            answer       = answer,
            cypher       = cypher,
            graph_data   = data,
            result_count = len(data),
            used_fallback = used_fallback,
            source       = source,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# <<< NEW >>> Cross-document reasoning — concepts shared across docs
@app.get("/cross-document")
async def cross_document(user: dict = Depends(get_current_user)):
    """
    Returns concepts that appear in more than one uploaded document
    for the current user. This is the core multi-document insight —
    no plain RAG system can do this.
    """
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                """
                MATCH (e:Entity)
                WHERE e.user_id = $user_id
                WITH e.name AS concept, collect(DISTINCT e.document_id) AS docs
                WHERE size(docs) > 1
                RETURN concept, docs, size(docs) AS doc_count
                ORDER BY doc_count DESC
                LIMIT 50
                """,
                user_id=user_id,
            )
            shared = [
                {"concept": r["concept"], "documents": r["docs"], "doc_count": r["doc_count"]}
                for r in result
            ]
        return {"shared_concepts": shared, "total": len(shared)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# <<< NEW >>> Contradiction detection — same entity pair, conflicting relations
@app.get("/contradictions")
async def contradictions(user: dict = Depends(get_current_user)):
    """
    Finds entity pairs connected by different relation types across documents.
    Example: Doc A says "X CAUSES Y", Doc B says "X PREVENTS Y".
    Surfaces genuine conflicts for the user to review.
    """
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                """
                MATCH (a:Entity)-[r1]->(b:Entity)
                WHERE a.user_id = $user_id
                WITH a, b, collect(DISTINCT type(r1)) AS relations,
                     collect(DISTINCT r1.document_id) AS docs
                WHERE size(relations) > 1
                RETURN a.name AS entity_a,
                       b.name AS entity_b,
                       relations,
                       docs
                ORDER BY size(relations) DESC
                LIMIT 30
                """,
                user_id=user_id,
            )
            conflicts = [
                {
                    "entity_a":  r["entity_a"],
                    "entity_b":  r["entity_b"],
                    "relations": r["relations"],
                    "documents": r["docs"],
                }
                for r in result
            ]
        return {"contradictions": conflicts, "total": len(conflicts)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── UNCHANGED endpoints ───────────────────────────────────────────────────────

@app.get("/chat-history")
async def get_chat_history(user: dict = Depends(get_current_user)):
    try:
        sessions = load_chat_sessions(user["user_id"])
        return {"sessions": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents")
async def get_documents(user: dict = Depends(get_current_user)):
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                "MATCH (e:Entity) WHERE e.user_id = $user_id "
                "RETURN DISTINCT e.document_id AS document_id LIMIT 100",
                user_id=user_id,
            )
            docs = [r["document_id"] for r in result if r["document_id"]]
        return {"documents": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph-preview")
def graph_preview(user: dict = Depends(get_current_user)):
    try:
        user_id = user["user_id"]
        with get_session() as session:
            result = session.run(
                "MATCH (n)-[r]->(m) WHERE n.user_id = $user_id RETURN n, r, m LIMIT 30",
                user_id=user_id,
            )
            nodes_map: dict[str, dict] = {}
            edges: list[dict] = []
            for record in result:
                n, m, r = record["n"], record["m"], record["r"]
                n_id, m_id = str(n.element_id), str(m.element_id)
                nodes_map[n_id] = {"id": n_id, "label": str(n.get("name") or n.get("title") or "Node")}
                nodes_map[m_id] = {"id": m_id, "label": str(m.get("name") or m.get("title") or "Node")}
                edges.append({"source": n_id, "target": m_id, "label": r.type})
            return {"nodes": list(nodes_map.values()), "edges": edges}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))