"use client";

import React, { useState, useCallback, useEffect, useRef } from "react";
import Sidebar from "@/components/Sidebar";
import ChatWindow from "@/components/ChatWindow";
import ChatInput from "@/components/ChatInput";
import GraphPanel from "@/components/GraphPanel";
import AuthGuard from "@/components/AuthGuard";
import SettingsPanel from "@/components/SettingsPanel";
import { Message, Conversation } from "@/types";
import { loadConversations, saveConversations, generateTitle } from "@/lib/storage";
import { useAuth } from "@/lib/auth";

const API_BASE = "http://localhost:8000";
const POLL_INTERVAL = 3000;

function HomeContent() {
  const { user, getIdToken, signOut, isDevMode } = useAuth();

  const [conversations, setConversations]         = useState<Conversation[]>([]);
  const [activeConversationId, setActiveId]       = useState<string | null>(null);
  const [isLoading, setIsLoading]                 = useState(false);
  const [isUploading, setIsUploading]             = useState(false);
  const [graphRefreshKey, setGraphRefreshKey]     = useState(0);
  const [showGraphPanel, setShowGraphPanel]       = useState(true);
  const [showSettings, setShowSettings]           = useState(false);
  const [uploadProgress, setUploadProgress]       = useState<{docId: string; status: string} | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    const saved = loadConversations();
    if (saved.length > 0) {
      setConversations(saved);
      setActiveId(saved[0].id);
    } else {
      createNewChat(true);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (conversations.length > 0) saveConversations(conversations);
  }, [conversations]);

  // ── Auth headers ───────────────────────────────
  const getAuthHeaders = useCallback(async (): Promise<HeadersInit> => {
    try {
      const token = await getIdToken();
      return { Authorization: `Bearer ${token}` };
    } catch {
      return {};
    }
  }, [getIdToken]);

  // ── Helpers ────────────────────────────────────
  const activeConversation = conversations.find(c => c.id === activeConversationId) ?? null;
  const activeMessages     = activeConversation?.messages ?? [];

  const refreshGraph = useCallback(() => setGraphRefreshKey(k => k + 1), []);

  const updateConversation = useCallback((id: string, fn: (c: Conversation) => Conversation) => {
    setConversations(prev => prev.map(c => c.id === id ? fn(c) : c));
  }, []);

  const addMessage = useCallback((convId: string, msg: Message) => {
    updateConversation(convId, conv => {
      const updated = { ...conv, messages: [...conv.messages, msg], updatedAt: new Date() };
      if (conv.title === "New Chat") updated.title = generateTitle(updated.messages);
      return updated;
    });
  }, [updateConversation]);

  // ── New chat ───────────────────────────────────
  const createNewChat = (isInitial = false) => {
    const c: Conversation = {
      id: crypto.randomUUID(), title: "New Chat",
      messages: [], createdAt: new Date(), updatedAt: new Date(),
    };
    setConversations(prev => [c, ...prev]);
    setActiveId(c.id);
    if (!isInitial) saveConversations([c, ...conversations]);
  };

  const handleDeleteConversation = (id: string) => {
    setConversations(prev => {
      const next = prev.filter(c => c.id !== id);
      if (activeConversationId === id)
        setActiveId(next.length > 0 ? next[0].id : (() => {
          const blank: Conversation = { id: crypto.randomUUID(), title: "New Chat", messages: [], createdAt: new Date(), updatedAt: new Date() };
          setTimeout(() => setConversations(p => [blank, ...p]), 0);
          return blank.id;
        })());
      return next;
    });
  };

  // ── Send message ───────────────────────────────
  const handleSend = async (text: string) => {
    if (!activeConversationId) return;

    addMessage(activeConversationId, {
      id: crypto.randomUUID(), role: "user", content: text, timestamp: new Date(),
    });
    setIsLoading(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...await getAuthHeaders() },
        body: JSON.stringify({ question: text, session_id: activeConversationId }),
      });
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Server error");
      const d = await res.json();

      addMessage(activeConversationId, {
        id: crypto.randomUUID(), role: "assistant",
        content: d.answer, cypher: d.cypher, graphData: d.graph_data,
        result_count: d.result_count, used_fallback: d.used_fallback,
        source: d.source || (d.used_fallback ? "vector" : "graph"),
        timestamp: new Date(),
      });
      refreshGraph();
    } catch (err) {
      addMessage(activeConversationId, {
        id: crypto.randomUUID(), role: "assistant",
        content: `Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
        timestamp: new Date(),
      });
    } finally {
      setIsLoading(false);
    }
  };

  // ── Upload + poll ──────────────────────────────
  const pollStatus = useCallback(async (docId: string, convId: string) => {
    if (pollRef.current) clearInterval(pollRef.current);
    pollRef.current = setInterval(async () => {
      try {
        const res  = await fetch(`${API_BASE}/upload-status/${docId}`, { headers: await getAuthHeaders() });
        const data = await res.json();
        setUploadProgress({ docId, status: data.status });

        if (data.status === "done") {
          clearInterval(pollRef.current!);
          pollRef.current = null;
          setIsUploading(false);
          setUploadProgress(null);
          addMessage(convId, {
            id: crypto.randomUUID(), role: "assistant",
            content: `Graph ready — ${data.chunks} chunks processed, ${data.triples} triples extracted. You can now ask questions.`,
            timestamp: new Date(),
          });
          refreshGraph();
        } else if (data.status === "error") {
          clearInterval(pollRef.current!);
          pollRef.current = null;
          setIsUploading(false);
          setUploadProgress(null);
          addMessage(convId, {
            id: crypto.randomUUID(), role: "assistant",
            content: `Upload failed: ${data.error || "Unknown error"}`,
            timestamp: new Date(),
          });
        }
      } catch { /* network blip — keep polling */ }
    }, POLL_INTERVAL);
  }, [getAuthHeaders, addMessage, refreshGraph]);

  const handleFileUpload = async (file: File) => {
    if (!activeConversationId) return;
    setIsUploading(true);

    addMessage(activeConversationId, {
      id: crypto.randomUUID(), role: "user",
      content: `Uploading: ${file.name}`, timestamp: new Date(),
    });

    try {
      const form = new FormData();
      form.append("file", file);
      const res = await fetch(`${API_BASE}/upload`, {
        method: "POST",
        headers: await getAuthHeaders(),
        body: form,
      });
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Upload failed");
      const d = await res.json();

      addMessage(activeConversationId, {
        id: crypto.randomUUID(), role: "assistant",
        content: `Document received — building knowledge graph in background (ID: ${d.document_id}). You'll be notified when it's ready.`,
        timestamp: new Date(),
      });

      // Start polling for completion
      pollStatus(d.document_id, activeConversationId);
    } catch (err) {
      setIsUploading(false);
      addMessage(activeConversationId, {
        id: crypto.randomUUID(), role: "assistant",
        content: `Upload failed: ${err instanceof Error ? err.message : "Unknown error"}`,
        timestamp: new Date(),
      });
    }
  };

  useEffect(() => () => { if (pollRef.current) clearInterval(pollRef.current); }, []);

  // ── Layout ─────────────────────────────────────
  return (
    <div className="h-screen w-screen overflow-hidden bg-[var(--color-bg-primary)] flex">
      {/* Settings overlay */}
      {showSettings && (
        <SettingsPanel
          user={user}
          isDevMode={isDevMode}
          onClose={() => setShowSettings(false)}
          onSignOut={signOut}
        />
      )}

      {/* Sidebar */}
      <div className="hidden lg:flex w-[260px] shrink-0 flex-col h-full p-3">
        <div className="panel h-full">
          <Sidebar
            conversations={conversations}
            activeConversationId={activeConversationId}
            onSelectConversation={setActiveId}
            onNewChat={() => createNewChat()}
            onDeleteConversation={handleDeleteConversation}
            user={user}
            onSignOut={signOut}
            isDevMode={isDevMode}
            onOpenSettings={() => setShowSettings(true)}
          />
        </div>
      </div>

      {/* Chat area */}
      <div className="flex-1 flex flex-col h-full p-3 min-w-0">
        <div className="panel h-full">
          <ChatWindow
            messages={activeMessages}
            isLoading={isLoading}
            conversationTitle={activeConversation?.title ?? "New Chat"}
            showGraphPanel={showGraphPanel}
            onToggleGraph={() => setShowGraphPanel(v => !v)}
            uploadProgress={uploadProgress}
          />
          <ChatInput
            onSend={handleSend}
            onFileUpload={handleFileUpload}
            isLoading={isLoading}
            isUploading={isUploading}
          />
        </div>
      </div>

      {/* Graph panel */}
      {showGraphPanel && (
        <div className="hidden xl:flex w-[320px] shrink-0 flex-col h-full p-3">
          <div className="panel h-full">
            <div className="panel-header">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-lg flex items-center justify-center bg-[rgba(165,180,252,0.1)] border border-[rgba(165,180,252,0.15)]">
                  <svg className="w-3.5 h-3.5 text-[var(--color-graph-accent)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>
                    <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13"/>
                  </svg>
                </div>
                <span className="text-sm font-semibold text-[var(--color-text-primary)]">Knowledge Graph</span>
              </div>
              <button onClick={refreshGraph} className="btn-ghost p-1.5" aria-label="Refresh graph">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
                </svg>
              </button>
            </div>
            <div className="flex-1 min-h-0">
              <GraphPanel refreshKey={graphRefreshKey} getAuthHeaders={getAuthHeaders} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function Home() {
  return <AuthGuard><HomeContent /></AuthGuard>;
}