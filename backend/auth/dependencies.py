"""
FastAPI dependencies for authentication.

In dev mode (Firebase not configured), uses fallback user_id = "dev_user".
In production, verifies the Firebase ID token from the Authorization header.
"""

from fastapi import Request, HTTPException
from auth.firebase_admin import is_firebase_configured, verify_id_token
from config import DEV_MODE

DEV_USER_ID = "dev_user"
DEV_EMAIL = "dev@localhost"


async def get_current_user(request: Request) -> dict:
    """
    FastAPI dependency that extracts the current user from the request.

    Returns a dict with:
      - user_id: str (Firebase UID or "dev_user")
      - email: str

    If Firebase is not configured, returns dev user without requiring auth.
    If Firebase IS configured, requires valid Bearer token.
    """
    if not is_firebase_configured():
        # Dev mode: no auth required
        if DEV_MODE:
            return {"user_id": DEV_USER_ID, "email": DEV_EMAIL}
        else:
            raise HTTPException(
                status_code=503,
                detail="Auth not configured. Set FIREBASE_CREDENTIALS_PATH or enable DEV_MODE.",
            )

    # Extract token from Authorization header
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header. Expected: Bearer <token>",
        )

    token = auth_header.split("Bearer ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Empty token.")

    # Verify token
    decoded = verify_id_token(token)
    if decoded is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    return {
        "user_id": decoded.get("uid", ""),
        "email": decoded.get("email", ""),
    }
