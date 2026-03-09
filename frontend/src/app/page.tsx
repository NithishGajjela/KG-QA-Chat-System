"use client";

import React, { useState } from "react";
import Header from "@/components/Header";
import ChatWindow from "@/components/ChatWindow";
import ChatInput from "@/components/ChatInput";
import KGViewer from "@/components/KGViewer";
import Sidebar from "@/components/Sidebar";
import { Message } from "@/components/MessageBubble";

const API_BASE = "http://localhost:8000";

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [showKG, setShowKG] = useState(false);
  const [showSidebar, setShowSidebar] = useState(false);

  // ── Send chat message ─────────────────────────

  const handleSend = async (text: string) => {
    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text }),
      });

      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Server error" }));
        throw new Error(error.detail || "Failed to get answer");
      }

      const data = await res.json();

      const systemMessage: Message = {
        id: crypto.randomUUID(),
        role: "system",
        content: data.answer,
        cypher: data.cypher,
        graphData: data.graph_data,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, systemMessage]);
    } catch (err) {
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "system",
        content: `⚠️ Error: ${err instanceof Error ? err.message : "Something went wrong"}. Please make sure the backend is running and a knowledge graph has been built.`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // ── Upload file ───────────────────────────────

  const handleFileUpload = async (file: File) => {
    setIsUploading(true);

    // Add a user message about the upload
    const uploadMsg: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: `📄 Uploading: ${file.name}`,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, uploadMsg]);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`${API_BASE}/upload`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Upload failed" }));
        throw new Error(error.detail || "Upload failed");
      }

      const data = await res.json();

      const successMsg: Message = {
        id: crypto.randomUUID(),
        role: "system",
        content: `✅ Knowledge graph built successfully!\n\n📊 **${data.chunks_processed}** text chunks processed\n🔗 **${data.triples_created}** triples extracted and stored\n\nYou can now ask questions about the document.`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, successMsg]);
    } catch (err) {
      const errorMsg: Message = {
        id: crypto.randomUUID(),
        role: "system",
        content: `⚠️ Upload failed: ${err instanceof Error ? err.message : "Something went wrong"}. Make sure the backend is running at ${API_BASE}.`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsUploading(false);
    }
  };

  // ── Clear chat ────────────────────────────────

  const handleClearChat = () => {
    setMessages([]);
  };

  // ── Render ────────────────────────────────────

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[var(--color-bg-primary)]">
      {/* Sidebar */}
      <Sidebar
        isOpen={showSidebar}
        onClose={() => setShowSidebar(false)}
        onClearChat={handleClearChat}
      />

      {/* Main content */}
      <div className="flex flex-col flex-1 min-w-0">
        <Header
          onToggleKG={() => setShowKG(true)}
          onToggleSidebar={() => setShowSidebar(!showSidebar)}
        />
        <ChatWindow messages={messages} isLoading={isLoading} />
        <ChatInput
          onSend={handleSend}
          onFileUpload={handleFileUpload}
          isLoading={isLoading}
          isUploading={isUploading}
        />
      </div>

      {/* KG Viewer Modal */}
      <KGViewer isOpen={showKG} onClose={() => setShowKG(false)} />
    </div>
  );
}
