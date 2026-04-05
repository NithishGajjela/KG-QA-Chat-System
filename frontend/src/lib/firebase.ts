/**
 * Firebase Client SDK — Configuration & Initialization
 * 
 * Uses placeholder config values. Replace with your actual Firebase
 * project config when ready. The app gracefully handles missing config.
 */

import { initializeApp, FirebaseApp } from "firebase/app";
import { getAuth, Auth } from "firebase/auth";

// ── Firebase Config (placeholders — replace with your project values) ──
const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY || "",
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN || "",
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID || "",
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET || "",
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID || "",
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID || "",
};

// ── Safe Init ───────────────────────────────────────
let app: FirebaseApp | null = null;
let auth: Auth | null = null;

function isConfigured(): boolean {
  return Boolean(firebaseConfig.apiKey && firebaseConfig.projectId);
}

try {
  if (isConfigured()) {
    app = initializeApp(firebaseConfig);
    auth = getAuth(app);
    console.log("[Firebase] Initialized successfully");
  } else {
    console.log("[Firebase] Not configured — running in dev mode");
  }
} catch (error) {
  console.warn("[Firebase] Init failed:", error);
}

export { app, auth, isConfigured };
