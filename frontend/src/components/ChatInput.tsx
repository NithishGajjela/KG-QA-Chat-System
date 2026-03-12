"use client";
 
import React, { useRef, useState } from "react";
 
interface ChatInputProps {
  onSend: (message: string) => void;
  onFileUpload: (file: File) => void;
  isLoading: boolean;
  isUploading: boolean;
}
 
export default function ChatInput({
  onSend,
  onFileUpload,
  isLoading,
  isUploading,
}: ChatInputProps) {
  const [input, setInput] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
 
  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setInput("");
  };
 
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };
 
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      onFileUpload(file);
      e.target.value = "";
    }
  };
 
  const isActive = input.trim() && !isLoading;
 
  return (
    <div className="shrink-0 px-6 pb-4 pt-2">
      {/* ── File Upload Indicator ──────── */}
      {selectedFile && (
        <div
          className="mb-2 flex items-center gap-2 px-4 py-2 rounded-xl animate-fade-in"
          style={{
            background: "rgba(52, 211, 153, 0.08)",
            border: "1px solid rgba(52, 211, 153, 0.2)",
          }}
        >
          <svg className="w-4 h-4 text-[var(--color-success)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="text-xs text-[var(--color-text-secondary)] truncate flex-1">
            {isUploading ? "Processing document…" : `Uploaded: ${selectedFile.name}`}
          </span>
          {!isUploading && (
            <button
              onClick={() => setSelectedFile(null)}
              className="text-[var(--color-text-muted)] hover:text-[var(--color-error)] transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          )}
        </div>
      )}
 
      {/* ── Input Bar ─────────────────── */}
      <div
        className="rounded-2xl flex items-center gap-2 px-4 py-3"
        style={{
          background: "var(--color-bg-glass)",
          backdropFilter: "blur(20px)",
          WebkitBackdropFilter: "blur(20px)",
          border: "1px solid var(--color-border)",
        }}
      >
        {/* Upload button */}
        <button
          id="file-upload-btn"
          onClick={() => fileInputRef.current?.click()}
          disabled={isUploading}
          className="p-2 rounded-xl transition-all duration-200
                     text-[var(--color-text-muted)] hover:text-[var(--color-sidebar-accent)]
                     hover:bg-[var(--color-sidebar-glow)]
                     disabled:opacity-40 disabled:cursor-not-allowed"
          aria-label="Upload document"
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
          </svg>
        </button>
        <input
          id="hidden-file-input"
          ref={fileInputRef}
          type="file"
          accept=".pdf,.txt"
          onChange={handleFileChange}
          className="hidden"
        />
 
        {/* Text Input */}
        <input
          id="chat-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={isLoading ? "Waiting for response…" : "How can I help you today?"}
          disabled={isLoading}
          className="flex-1 bg-transparent text-base text-[var(--color-text-primary)]
                     placeholder:text-[var(--color-text-muted)] outline-none
                     disabled:opacity-50 px-4 py-3 min-h-[50px] leading-relaxed"
        />
 
        {/* Send button */}
        <button
          id="send-btn"
          onClick={handleSend}
          disabled={!input.trim() || isLoading}
          className="p-3 ml-2 rounded-xl transition-all duration-300
                     disabled:opacity-20 disabled:cursor-not-allowed shrink-0"
          style={
            isActive
              ? {
                  backgroundImage: "linear-gradient(135deg, #2dd4bf, #38bdf8, #a78bfa)",
                  backgroundSize: "200% 200%",
                  animation: "gradient-shift 4s ease infinite",
                  boxShadow: "0 4px 16px rgba(45, 212, 191, 0.2)",
                }
              : {
                  backgroundImage: "none",
                  backgroundColor: "rgba(100, 100, 180, 0.1)",
                  backgroundSize: "auto",
                  animation: "none",
                  boxShadow: "none",
                }
          }
          aria-label="Send message"
        >
          <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" />
          </svg>
        </button>
      </div>
 
      {/* ── Disclaimer ────────────────── */}
      <p className="text-center text-[10px] text-[var(--color-text-muted)] mt-2">
        Answers are generated from your knowledge graph · Upload documents to expand the graph
      </p>
    </div>
  );
}