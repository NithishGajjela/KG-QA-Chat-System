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
    <div className="shrink-0 border-t border-[var(--color-border)] bg-[var(--color-surface-light)] px-6 py-5">
      {selectedFile && (
        <div className="mb-3 flex items-center gap-3 rounded-3xl border border-[rgba(52,211,153,0.2)] bg-[rgba(52,211,153,0.08)] px-4 py-3 text-sm text-[var(--color-text-secondary)]">
          <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-[rgba(52,211,153,0.12)] text-[var(--color-success)]">✓</span>
          <span className="truncate">{isUploading ? "Processing document…" : `Uploaded: ${selectedFile.name}`}</span>
          {!isUploading && (
            <button
              onClick={() => setSelectedFile(null)}
              className="rounded-xl p-2 text-[var(--color-text-muted)] transition hover:text-[var(--color-error)]"
            >
              ✕
            </button>
          )}
        </div>
      )}

      <div className="rounded-[32px] bg-[var(--color-bg-glass)] border border-[var(--color-border)] p-3 shadow-inner backdrop-blur-xl">
        <div className="flex items-center gap-3">
          <button
            id="file-upload-btn"
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            className="inline-flex h-12 w-12 items-center justify-center rounded-3xl border border-[var(--color-border)] text-[var(--color-text-muted)] transition hover:border-[var(--color-accent-border)] hover:text-[var(--color-accent)] disabled:opacity-40 disabled:cursor-not-allowed"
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

          <input
            id="chat-input"
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={isLoading ? "Waiting for response…" : "Ask about your graph or upload a document"}
            disabled={isLoading}
            className="input-field bg-transparent text-base text-[var(--color-text-primary)] placeholder:text-[var(--color-text-muted)] outline-none min-h-[54px]"
          />

          <button
            id="send-btn"
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="btn-primary inline-flex h-12 items-center justify-center rounded-3xl px-5 text-sm font-semibold disabled:opacity-30 disabled:cursor-not-allowed"
            aria-label="Send message"
          >
            Send
          </button>
        </div>
      </div>

      <p className="mt-3 text-center text-[11px] text-[var(--color-text-muted)]">
        Answers are generated from your knowledge graph. Upload documents to grow the graph.
      </p>
    </div>
  );
}
