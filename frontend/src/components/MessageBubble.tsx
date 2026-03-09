"use client";

import React, { useState } from "react";

export interface Message {
    id: string;
    role: "user" | "system";
    content: string;
    cypher?: string;
    graphData?: Record<string, unknown>[];
    timestamp: Date;
}

interface MessageBubbleProps {
    message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
    const [showCypher, setShowCypher] = useState(false);
    const [showGraphData, setShowGraphData] = useState(false);

    const isUser = message.role === "user";

    return (
        <div
            className={`flex ${isUser ? "justify-end" : "justify-start"} animate-fade-in`}
        >
            <div
                className={`max-w-[75%] rounded-2xl px-5 py-3.5 ${isUser
                        ? "bg-[var(--color-accent)] text-white rounded-br-md"
                        : "glass rounded-bl-md"
                    }`}
            >
                {/* Avatar + role label */}
                <div className="flex items-center gap-2 mb-1.5">
                    <div
                        className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold ${isUser
                                ? "bg-white/20 text-white"
                                : "bg-[var(--color-accent)]/20 text-[var(--color-accent)]"
                            }`}
                    >
                        {isUser ? "U" : "AI"}
                    </div>
                    <span
                        className={`text-[11px] font-medium ${isUser ? "text-white/70" : "text-[var(--color-text-muted)]"
                            }`}
                    >
                        {isUser ? "You" : "KG Assistant"}
                    </span>
                    <span
                        className={`text-[10px] ${isUser ? "text-white/50" : "text-[var(--color-text-muted)]"
                            }`}
                    >
                        {message.timestamp.toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit",
                        })}
                    </span>
                </div>

                {/* Message content */}
                <p className="text-sm leading-relaxed whitespace-pre-wrap">
                    {message.content}
                </p>

                {/* Expandable Cypher Query */}
                {message.cypher && (
                    <div className="mt-3">
                        <button
                            onClick={() => setShowCypher(!showCypher)}
                            className="flex items-center gap-1.5 text-[11px] font-medium
                         text-[var(--color-accent)] hover:text-[var(--color-accent-hover)]
                         transition-colors"
                        >
                            <svg
                                className={`w-3 h-3 transition-transform ${showCypher ? "rotate-90" : ""}`}
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                strokeWidth={2}
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    d="M9 5l7 7-7 7"
                                />
                            </svg>
                            Cypher Query
                        </button>
                        {showCypher && (
                            <pre className="mt-2 p-3 rounded-lg bg-[var(--color-bg-primary)] text-[12px]
                              text-[var(--color-success)] font-mono overflow-x-auto
                              border border-[var(--color-border)] animate-fade-in">
                                {message.cypher}
                            </pre>
                        )}
                    </div>
                )}

                {/* Expandable Graph Data */}
                {message.graphData && message.graphData.length > 0 && (
                    <div className="mt-2">
                        <button
                            onClick={() => setShowGraphData(!showGraphData)}
                            className="flex items-center gap-1.5 text-[11px] font-medium
                         text-[var(--color-accent)] hover:text-[var(--color-accent-hover)]
                         transition-colors"
                        >
                            <svg
                                className={`w-3 h-3 transition-transform ${showGraphData ? "rotate-90" : ""}`}
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                strokeWidth={2}
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    d="M9 5l7 7-7 7"
                                />
                            </svg>
                            Graph Data ({message.graphData.length} results)
                        </button>
                        {showGraphData && (
                            <pre className="mt-2 p-3 rounded-lg bg-[var(--color-bg-primary)] text-[12px]
                              text-[var(--color-text-secondary)] font-mono overflow-x-auto
                              border border-[var(--color-border)] animate-fade-in max-h-48 overflow-y-auto">
                                {JSON.stringify(message.graphData, null, 2)}
                            </pre>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
