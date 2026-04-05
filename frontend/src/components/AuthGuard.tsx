/**
 * AuthGuard — Protects routes by requiring authentication.
 * When Firebase is not configured, automatically passes through (dev mode).
 * When configured, redirects unauthenticated users to /login.
 */

"use client";

import React from "react";
import { useAuth } from "@/lib/auth";

interface AuthGuardProps {
  children: React.ReactNode;
}

export default function AuthGuard({ children }: AuthGuardProps) {
  const { user, loading, isDevMode } = useAuth();

  // Loading state
  if (loading) {
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-[var(--color-bg-primary)]">
        <div className="text-center">
          <div
            className="w-12 h-12 mx-auto mb-4 rounded-full border-2 border-t-transparent animate-spin"
            style={{ borderColor: "rgba(45, 212, 191, 0.4)", borderTopColor: "transparent" }}
          />
          <p className="text-sm text-[var(--color-text-muted)]">Loading...</p>
        </div>
      </div>
    );
  }

  // Dev mode: always pass through
  if (isDevMode) {
    return <>{children}</>;
  }

  // Not authenticated: show login prompt
  if (!user) {
    // Redirect to login page
    if (typeof window !== "undefined") {
      window.location.href = "/login";
    }
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-[var(--color-bg-primary)]">
        <p className="text-sm text-[var(--color-text-muted)]">Redirecting to login...</p>
      </div>
    );
  }

  return <>{children}</>;
}
