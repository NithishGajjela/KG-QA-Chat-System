"""
Chat history persistence using Firebase Firestore.

Stores chat sessions per user with append-only message updates.
Falls back gracefully if Firestore is not available.
"""

from datetime import datetime, timezone
from auth.firebase_admin import get_firestore_client


def save_chat_message(
    user_id: str,
    session_id: str,
    role: str,
    text: str,
) -> bool:
    """
    Append a message to a chat session in Firestore.
    Creates the session document if it doesn't exist.

    Returns True on success, False if Firestore is unavailable.
    """
    db = get_firestore_client()
    if db is None:
        return False

    try:
        from google.cloud.firestore_v1 import ArrayUnion

        doc_ref = db.collection("chat_sessions").document(f"{user_id}_{session_id}")

        message = {
            "role": role,
            "text": text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        # Use set with merge to create or update
        doc_ref.set(
            {
                "user_id": user_id,
                "session_id": session_id,
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "messages": ArrayUnion([message]),
            },
            merge=True,
        )
        return True
    except Exception as e:
        print(f"[CHAT] Failed to save message: {e}")
        return False


def load_chat_sessions(user_id: str) -> list[dict]:
    """
    Load all chat sessions for a user from Firestore.

    Returns a list of session dicts, each containing:
      - session_id: str
      - messages: list of {role, text, timestamp}
      - updated_at: str

    Returns empty list if Firestore is unavailable.
    """
    db = get_firestore_client()
    if db is None:
        return []

    try:
        sessions_ref = db.collection("chat_sessions")
        query = sessions_ref.where("user_id", "==", user_id).order_by(
            "updated_at", direction="DESCENDING"
        )

        sessions = []
        for doc in query.stream():
            data = doc.to_dict()
            sessions.append({
                "session_id": data.get("session_id", ""),
                "messages": data.get("messages", []),
                "updated_at": data.get("updated_at", ""),
            })

        return sessions
    except Exception as e:
        print(f"[CHAT] Failed to load sessions: {e}")
        return []


def load_chat_session(user_id: str, session_id: str) -> dict | None:
    """Load a specific chat session."""
    db = get_firestore_client()
    if db is None:
        return None

    try:
        doc_ref = db.collection("chat_sessions").document(f"{user_id}_{session_id}")
        doc = doc_ref.get()
        if doc.exists:
            data = doc.to_dict()
            if data.get("user_id") != user_id:
                return None  # Data isolation check
            return {
                "session_id": data.get("session_id", ""),
                "messages": data.get("messages", []),
                "updated_at": data.get("updated_at", ""),
            }
        return None
    except Exception as e:
        print(f"[CHAT] Failed to load session: {e}")
        return None
