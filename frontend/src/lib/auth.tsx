/**
 * Authentication Context & Hooks
 * 
 * Provides auth state management throughout the app.
 * When Firebase is not configured, runs in dev mode with a mock user.
 */

"use client";

import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import {
  User,
  onAuthStateChanged,
  signInWithPopup,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signOut as firebaseSignOut,
  GoogleAuthProvider,
} from "firebase/auth";
import { auth, isConfigured } from "./firebase";

// ── Types ──────────────────────────────────────────

interface AuthUser {
  uid: string;
  email: string | null;
  displayName: string | null;
  photoURL: string | null;
}

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  isDevMode: boolean;
  signInWithGoogle: () => Promise<void>;
  signInWithEmail: (email: string, password: string) => Promise<void>;
  signUpWithEmail: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  getIdToken: () => Promise<string>;
}

// ── Dev Mode User ──────────────────────────────────

const DEV_USER: AuthUser = {
  uid: "dev_user",
  email: "dev@localhost",
  displayName: "Dev User",
  photoURL: null,
};

// ── Context ────────────────────────────────────────

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const isDevMode = !isConfigured();

  useEffect(() => {
    if (isDevMode) {
      // Dev mode: auto-login with mock user
      setUser(DEV_USER);
      setLoading(false);
      return;
    }

    if (!auth) {
      setLoading(false);
      return;
    }

    const unsubscribe = onAuthStateChanged(auth, (firebaseUser: User | null) => {
      if (firebaseUser) {
        setUser({
          uid: firebaseUser.uid,
          email: firebaseUser.email,
          displayName: firebaseUser.displayName,
          photoURL: firebaseUser.photoURL,
        });
      } else {
        setUser(null);
      }
      setLoading(false);
    });

    return () => unsubscribe();
  }, [isDevMode]);

  const signInWithGoogle = useCallback(async () => {
    if (!auth) throw new Error("Auth not configured");
    const provider = new GoogleAuthProvider();
    await signInWithPopup(auth, provider);
  }, []);

  const signInWithEmail = useCallback(async (email: string, password: string) => {
    if (!auth) throw new Error("Auth not configured");
    await signInWithEmailAndPassword(auth, email, password);
  }, []);

  const signUpWithEmail = useCallback(async (email: string, password: string) => {
    if (!auth) throw new Error("Auth not configured");
    await createUserWithEmailAndPassword(auth, email, password);
  }, []);

  const signOut = useCallback(async () => {
    if (isDevMode) {
      setUser(null);
      return;
    }
    if (!auth) return;
    await firebaseSignOut(auth);
  }, [isDevMode]);

  const getIdToken = useCallback(async (): Promise<string> => {
    if (isDevMode) return "dev-token";
    if (!auth?.currentUser) throw new Error("Not authenticated");
    return auth.currentUser.getIdToken();
  }, [isDevMode]);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isDevMode,
        signInWithGoogle,
        signInWithEmail,
        signUpWithEmail,
        signOut,
        getIdToken,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
