"""
Firebase Admin SDK — Lazy initialization with graceful fallback.

If credentials are not configured, all auth-dependent features
are disabled and the system runs in dev mode.
"""

import os
from config import FIREBASE_PROJECT_ID, FIREBASE_PRIVATE_KEY, FIREBASE_CLIENT_EMAIL, DEV_MODE

_firebase_app = None
_firebase_initialized = False
_firestore_client = None


def _init_firebase():
    """Attempt to initialize Firebase Admin SDK. Safe to call multiple times."""
    global _firebase_app, _firebase_initialized

    if _firebase_initialized:
        return _firebase_app

    _firebase_initialized = True

    try:
        import firebase_admin
        from firebase_admin import credentials

        if FIREBASE_PROJECT_ID and FIREBASE_PRIVATE_KEY and FIREBASE_CLIENT_EMAIL:
            cred_dict = {
                "type": "service_account",
                "project_id": FIREBASE_PROJECT_ID,
                "private_key": FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
                "client_email": FIREBASE_CLIENT_EMAIL,
                "token_uri": "https://oauth2.googleapis.com/token",
            }
            cred = credentials.Certificate(cred_dict)
            _firebase_app = firebase_admin.initialize_app(cred)
            print("[AUTH] Firebase Admin SDK initialized successfully.")
        else:
            print("[AUTH] Firebase config missing from env variables. Auth disabled.")
    except ImportError:
        print("[AUTH] firebase-admin not installed. Auth disabled.")
    except Exception as e:
        print(f"[AUTH] Firebase init error: {e}. Auth disabled.")

    return _firebase_app


def get_firebase_app():
    """Get the Firebase app instance, initializing if needed."""
    return _init_firebase()


def is_firebase_configured() -> bool:
    """Check if Firebase is properly configured and initialized."""
    return get_firebase_app() is not None


def verify_id_token(token: str) -> dict | None:
    """
    Verify a Firebase ID token and return decoded claims.
    Returns None if Firebase is not configured or token is invalid.
    """
    if not is_firebase_configured():
        return None

    try:
        from firebase_admin import auth
        decoded = auth.verify_id_token(token)
        return decoded
    except Exception as e:
        print(f"[AUTH] Token verification failed: {e}")
        return None


def get_firestore_client():
    """Get a Firestore client, initializing Firebase if needed."""
    global _firestore_client

    if _firestore_client is not None:
        return _firestore_client

    if not is_firebase_configured():
        return None

    try:
        from firebase_admin import firestore
        _firestore_client = firestore.client()
        return _firestore_client
    except Exception as e:
        print(f"[AUTH] Firestore client error: {e}")
        return None
