"use client";

import React, { useRef, useState } from "react";

interface Props {
  onSend: (message: string) => void;
  onFileUpload: (file: File) => void;
  isLoading: boolean;
  isUploading: boolean;
}

export default function ChatInput({ onSend, onFileUpload, isLoading, isUploading }: Props) {
  const [input, setInput]               = useState("");
  const [uploadedName, setUploadedName] = useState<string | null>(null);
  const fileRef                         = useRef<HTMLInputElement>(null);

  const send = () => {
    const t = input.trim();
    if (!t || isLoading) return;
    onSend(t);
    setInput("");
  };

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
  };

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setUploadedName(f.name);
    onFileUpload(f);
    e.target.value = "";
  };

  return (
    <div className="shrink-0 border-t border-[var(--color-border)] px-4 py-3 bg-[var(--color-surface-light)]">
      {/* Uploaded file chip */}
      {uploadedName && (
        <div className="mb-2 flex items-center gap-2 rounded-xl border border-[rgba(52,211,153,0.2)] bg-[rgba(52,211,153,0.07)] px-3 py-1.5">
          <span className="text-xs text-[#6ee7b7] truncate flex-1">
            {isUploading ? "Processing…" : `Uploaded: ${uploadedName}`}
          </span>
          {!isUploading && (
            <button
              onClick={() => setUploadedName(null)}
              className="text-[var(--color-text-muted)] hover:text-[var(--color-error)] text-xs"
            >✕</button>
          )}
        </div>
      )}

      {/* Input row */}
      <div className="flex items-center gap-2 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg-glass)] px-3 py-2">
        {/* Upload button */}
        <button
          onClick={() => fileRef.current?.click()}
          disabled={isUploading}
          className="btn-ghost p-2 shrink-0"
          aria-label="Upload document"
          title="Upload PDF, TXT, or DOCX"
        >
          {isUploading
            ? <div className="w-4 h-4 rounded-full border border-t-transparent border-[var(--color-accent)] animate-spin"/>
            : <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13"/>
              </svg>
          }
        </button>
        <input ref={fileRef} type="file" accept=".pdf,.txt,.docx,.doc" onChange={handleFile} className="hidden"/>

        {/* Text input */}
        <input
          type="text" value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder={isLoading ? "Waiting…" : "Ask a question or upload a document"}
          disabled={isLoading}
          className="input-field text-sm py-1.5 flex-1"
        />

        {/* Send button */}
        <button
          onClick={send}
          disabled={!input.trim() || isLoading}
          className="btn-primary px-4 py-2 shrink-0"
          aria-label="Send"
        >
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M5 12h14M12 5l7 7-7 7"/>
          </svg>
        </button>
      </div>

      <p className="mt-2 text-center text-[10px] text-[var(--color-text-muted)]">
        Answers generated from your knowledge graph · data is private to your account
      </p>
    </div>
  );
}