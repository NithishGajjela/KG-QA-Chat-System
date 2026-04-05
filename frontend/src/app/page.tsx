"use client";

import React, { useState, useCallback, useEffect } from "react";
import Sidebar from "@/components/Sidebar";
import ChatWindow from "@/components/ChatWindow";
import ChatInput from "@/components/ChatInput";
import GraphPanel from "@/components/GraphPanel";
import AuthGuard from "@/components/AuthGuard";
import { Message, Conversation } from "@/types";
import { loadConversations, saveConversations, generateTitle } from "@/lib/storage";
import { useAuth } from "@/lib/auth";

const API_BASE = "http://localhost:8000";

function HomeContent() {
  const { user, getIdToken, signOut, isDevMode } = useAuth();

  // ── State ──────────────────────────────────
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [graphRefreshKey, setGraphRefreshKey] = useState(0);
  const [showGraphPanel, setShowGraphPanel] = useState(true);

  // ── Load from localStorage on mount ────────────
  useEffect(() => {
    const saved = loadConversations();
    if (saved.length > 0) {
      setConversations(saved);
      setActiveConversationId(saved[0].id);
    } else {
      createNewChat(true);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ── Persist to localStorage on change ──────────
  useEffect(() => {
    if (conversations.length > 0) {
      saveConversations(conversations);
    }
  }, [conversations]);

  // ── Auth Headers Helper ──────────────────────
  const getAuthHeaders = useCallback(async (): Promise<HeadersInit> => {
    const headers: HeadersInit = {};
    try {
      const token = await getIdToken();
      headers["Authorization"] = `Bearer ${token}`;
    } catch {
      // Dev mode or not authenticated — no token
    }
    return headers;
  }, [getIdToken]);

  // ── Helpers ─────────────────────────────────
  const activeConversation = conversations.find((c) => c.id === activeConversationId) ?? null;
  const activeMessages = activeConversation?.messages ?? [];

  const refreshGraph = useCallback(() => {
    setGraphRefreshKey((k) => k + 1);
  }, []);

  const updateConversation = useCallback(
    (convId: string, updater: (conv: Conversation) => Conversation) => {
      setConversations((prev) =>
        prev.map((c) => (c.id === convId ? updater(c) : c))
      );
    },
    []
  );

  // ── Create New Chat ─────────────────────────
  const createNewChat = (isInitial = false) => {
    const newConv: Conversation = {
      id: crypto.randomUUID(),
      title: "New Chat",
      messages: [],
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    setConversations((prev) => [newConv, ...prev]);
    setActiveConversationId(newConv.id);

    if (!isInitial) {
      setTimeout(() => {
        saveConversations([newConv, ...conversations]);
      }, 0);
    }
  };

  // ── Select Conversation ─────────────────────
  const handleSelectConversation = (id: string) => {
    setActiveConversationId(id);
  };

  // ── Delete Conversation ─────────────────────
  const handleDeleteConversation = (id: string) => {
    setConversations((prev) => {
      const updated = prev.filter((c) => c.id !== id);
      if (activeConversationId === id) {
        if (updated.length > 0) {
          setActiveConversationId(updated[0].id);
        } else {
          const newConv: Conversation = {
            id: crypto.randomUUID(),
            title: "New Chat",
            messages: [],
            createdAt: new Date(),
            updatedAt: new Date(),
          };
          setActiveConversationId(newConv.id);
          return [newConv];
        }
      }
      return updated;
    });
  };

  // ── Send Message ───────────────────────────
  const handleSend = async (text: string) => {
    if (!activeConversationId) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      timestamp: new Date(),
    };

    // Add user message
    updateConversation(activeConversationId, (conv) => {
      const updated = {
        ...conv,
        messages: [...conv.messages, userMessage],
        updatedAt: new Date(),
      };
      if (conv.title === "New Chat") {
        updated.title = generateTitle([...conv.messages, userMessage]);
      }
      return updated;
    });

    setIsLoading(true);

    try {
      const authHeaders = await getAuthHeaders();

      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeaders,
        },
        body: JSON.stringify({
          question: text,
          session_id: activeConversationId,
        }),
      });

      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Server error" }));
        throw new Error(error.detail || "Failed to get answer");
      }

      const data = await res.json();

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: data.answer,
        cypher: data.cypher,
        graphData: data.graph_data,
        result_count: data.result_count,
        used_fallback: data.used_fallback,
        source: data.source || (data.used_fallback ? "vector" : "graph"),
        timestamp: new Date(),
      };

      updateConversation(activeConversationId, (conv) => ({
        ...conv,
        messages: [...conv.messages, assistantMessage],
        updatedAt: new Date(),
      }));

      refreshGraph();
    } catch (err) {
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: `⚠️ Error: ${err instanceof Error ? err.message : "Something went wrong"}. Please make sure the backend is running and a knowledge graph has been built.`,
        timestamp: new Date(),
      };
      updateConversation(activeConversationId, (conv) => ({
        ...conv,
        messages: [...conv.messages, errorMessage],
        updatedAt: new Date(),
      }));
    } finally {
      setIsLoading(false);
    }
  };

  // ── Upload File ─────────────────────────────
  const handleFileUpload = async (file: File) => {
    if (!activeConversationId) return;

    setIsUploading(true);

    const uploadMsg: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: `📄 Uploading: ${file.name}`,
      timestamp: new Date(),
    };

    updateConversation(activeConversationId, (conv) => {
      const updated = {
        ...conv,
        messages: [...conv.messages, uploadMsg],
        updatedAt: new Date(),
      };
      if (conv.title === "New Chat") {
        updated.title = generateTitle([...conv.messages, uploadMsg]);
      }
      return updated;
    });

    try {
      const authHeaders = await getAuthHeaders();
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`${API_BASE}/upload`, {
        method: "POST",
        headers: {
          ...authHeaders,
        },
        body: formData,
      });

      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Upload failed" }));
        throw new Error(error.detail || "Upload failed");
      }

      const data = await res.json();

      const successMsg: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: `✅ Knowledge graph built successfully!\n\n📊 **${data.chunks_processed}** text chunks processed\n🔗 **${data.triples_created}** triples extracted and stored\n📄 Document ID: \`${data.document_id}\`\n\nYou can now ask questions about the document.`,
        timestamp: new Date(),
      };

      updateConversation(activeConversationId, (conv) => ({
        ...conv,
        messages: [...conv.messages, successMsg],
        updatedAt: new Date(),
      }));

      refreshGraph();
    } catch (err) {
      const errorMsg: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: `⚠️ Upload failed: ${err instanceof Error ? err.message : "Something went wrong"}. Make sure the backend is running at ${API_BASE}.`,
        timestamp: new Date(),
      };
      updateConversation(activeConversationId, (conv) => ({
        ...conv,
        messages: [...conv.messages, errorMsg],
        updatedAt: new Date(),
      }));
    } finally {
      setIsUploading(false);
    }
  };

  // ── Render ─────────────────────────────────
  const gridColsClass = showGraphPanel
    ? "lg:grid-cols-[280px_minmax(0,1fr)_360px]"
    : "lg:grid-cols-[280px_minmax(0,1fr)]";

  return (
    <div className="h-screen bg-[var(--color-bg-primary)] px-4 py-6">
      <div className={`relative mx-auto grid h-full max-w-[1500px] gap-6 items-stretch grid-cols-1 ${gridColsClass}`}>
        <Sidebar
          conversations={conversations}
          activeConversationId={activeConversationId}
          onSelectConversation={handleSelectConversation}
          onNewChat={() => createNewChat()}
          onDeleteConversation={handleDeleteConversation}
          user={user}
          onSignOut={signOut}
          isDevMode={isDevMode}
        />

        <div className="flex flex-col h-full min-h-0 min-w-0 relative z-10 overflow-hidden rounded-[32px] border border-[var(--color-border)] bg-[var(--color-surface)] shadow-[0_30px_80px_-40px_rgba(15,23,42,0.8)]">
          <ChatWindow
            messages={activeMessages}
            isLoading={isLoading}
            conversationTitle={activeConversation?.title ?? "New Chat"}
            showGraphPanel={showGraphPanel}
            onToggleGraph={() => setShowGraphPanel(!showGraphPanel)}
          />
          <ChatInput
            onSend={handleSend}
            onFileUpload={handleFileUpload}
            isLoading={isLoading}
            isUploading={isUploading}
          />
        </div>

        {showGraphPanel && (
          <div className="relative z-10 flex flex-col h-full min-h-0 overflow-hidden rounded-[32px] border border-[var(--color-border)] bg-[var(--color-surface)] shadow-[0_30px_80px_-40px_rgba(15,23,42,0.8)]">
            <div className="shrink-0 px-6 py-4 border-b border-[var(--color-graph-border)] bg-[rgba(15,23,42,0.8)]">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-2xl flex items-center justify-center bg-[rgba(59,130,246,0.1)] border border-[rgba(59,130,246,0.2)]">
                  <svg className="w-4 h-4 text-[var(--color-graph-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <circle cx="12" cy="5" r="2" />
                    <circle cx="5" cy="19" r="2" />
                    <circle cx="19" cy="19" r="2" />
                    <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-sm font-semibold text-[var(--color-text-primary)]">Knowledge Graph</h2>
                  <p className="text-xs text-[var(--color-text-muted)] mt-0.5">Preview · max 30 nodes</p>
                </div>
              </div>
              <button
                id="graph-refresh-btn"
                onClick={refreshGraph}
                className="p-2 rounded-2xl text-[var(--color-text-muted)] transition hover:text-[var(--color-accent)] hover:bg-[rgba(59,130,246,0.12)]"
                aria-label="Refresh graph"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round"
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
              </button>
            </div>
          </div>

          <div className="flex-1 min-h-0">
            <GraphPanel refreshKey={graphRefreshKey} getAuthHeaders={getAuthHeaders} />
          </div>
        </div>
        )}
      </div>
    </div>
  );
}

export default function Home() {
  return (
    <AuthGuard>
      <HomeContent />
    </AuthGuard>
  );
}
