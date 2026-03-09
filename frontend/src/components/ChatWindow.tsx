"use client";

import React, { useRef, useEffect } from "react";
import MessageBubble, { Message } from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";

interface ChatWindowProps {
    messages: Message[];
    isLoading: boolean;
}

export default function ChatWindow({ messages, isLoading }: ChatWindowProps) {
    const bottomRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, isLoading]);

    return (
        <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
            {messages.length === 0 && !isLoading && (
                <div className="flex flex-col items-center justify-center h-full animate-slide-up">
                    {/* Welcome icon */}
                    <div className="w-20 h-20 rounded-full bg-[var(--color-surface)] border border-[var(--color-border)]
                          flex items-center justify-center mb-6 animate-pulse-glow">
                        <svg
                            className="w-10 h-10 text-[var(--color-accent)]"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth={1.5}
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z"
                            />
                        </svg>
                    </div>

                    <h2 className="text-2xl font-bold gradient-text mb-2">
                        Knowledge Graph QA
                    </h2>
                    <p className="text-[var(--color-text-secondary)] text-sm text-center max-w-md mb-8">
                        Upload a document to build a knowledge graph, then ask questions.
                        Get answers powered by graph reasoning.
                    </p>

                    {/* Suggestion chips */}
                    <div className="flex flex-wrap justify-center gap-2 max-w-lg">
                        {[
                            "📄 Upload a document to get started",
                            "🔍 What entities are in the graph?",
                            "🧠 How are concepts connected?",
                        ].map((suggestion) => (
                            <div
                                key={suggestion}
                                className="px-4 py-2 rounded-xl text-xs font-medium
                           bg-[var(--color-surface)] border border-[var(--color-border)]
                           text-[var(--color-text-secondary)]"
                            >
                                {suggestion}
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {messages.map((msg) => (
                <MessageBubble key={msg.id} message={msg} />
            ))}

            {isLoading && <TypingIndicator />}

            <div ref={bottomRef} />
        </div>
    );
}
