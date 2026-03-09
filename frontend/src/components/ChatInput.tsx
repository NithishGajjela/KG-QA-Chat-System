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
            // Reset so the same file can be re-selected
            e.target.value = "";
        }
    };

    return (
        <div className="shrink-0 px-4 pb-4 pt-2">
            {/* File upload indicator */}
            {selectedFile && (
                <div className="mb-2 flex items-center gap-2 px-4 py-2 rounded-xl
                        bg-[var(--color-surface)] border border-[var(--color-border)]
                        animate-fade-in">
                    <svg
                        className="w-4 h-4 text-[var(--color-success)]"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={2}
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                    </svg>
                    <span className="text-xs text-[var(--color-text-secondary)] truncate">
                        {isUploading ? "Uploading..." : `Uploaded: ${selectedFile.name}`}
                    </span>
                    <button
                        onClick={() => setSelectedFile(null)}
                        className="ml-auto text-[var(--color-text-muted)] hover:text-[var(--color-error)] transition-colors"
                    >
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
            )}

            {/* Input bar */}
            <div className="glass rounded-2xl flex items-center gap-2 px-4 py-3">
                {/* File upload button */}
                <button
                    id="file-upload-btn"
                    onClick={() => fileInputRef.current?.click()}
                    disabled={isUploading}
                    className="p-2 rounded-xl hover:bg-[var(--color-surface)] transition-colors
                     text-[var(--color-text-muted)] hover:text-[var(--color-accent)]
                     disabled:opacity-50 disabled:cursor-not-allowed"
                    aria-label="Upload document"
                >
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
                    </svg>
                </button>
                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.txt,.md"
                    onChange={handleFileChange}
                    className="hidden"
                />

                {/* Text input */}
                <input
                    id="chat-input"
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={isLoading ? "Waiting for response…" : "Ask a question about your knowledge graph…"}
                    disabled={isLoading}
                    className="flex-1 bg-transparent text-sm text-[var(--color-text-primary)]
                     placeholder:text-[var(--color-text-muted)] outline-none
                     disabled:opacity-50"
                />

                {/* Send button */}
                <button
                    id="send-btn"
                    onClick={handleSend}
                    disabled={!input.trim() || isLoading}
                    className="p-2.5 rounded-xl bg-[var(--color-accent)] hover:bg-[var(--color-accent-hover)]
                     text-white transition-all duration-200
                     disabled:opacity-30 disabled:cursor-not-allowed
                     hover:shadow-lg hover:shadow-[var(--color-accent-glow)]"
                    aria-label="Send message"
                >
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" />
                    </svg>
                </button>
            </div>

            <p className="text-center text-[10px] text-[var(--color-text-muted)] mt-2">
                Answers are generated from your knowledge graph. Upload documents to expand the graph.
            </p>
        </div>
    );
}
