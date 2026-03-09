"use client";

import React from "react";

interface KGViewerProps {
    isOpen: boolean;
    onClose: () => void;
}

export default function KGViewer({ isOpen, onClose }: KGViewerProps) {
    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
                onClick={onClose}
            />

            {/* Modal */}
            <div className="relative w-full max-w-4xl h-[80vh] glass rounded-2xl
                      flex flex-col animate-slide-up overflow-hidden">
                {/* Header */}
                <div className="flex items-center justify-between px-6 py-4 border-b border-[var(--color-border)]">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-[var(--color-accent)]/10 flex items-center justify-center">
                            <svg
                                className="w-4 h-4 text-[var(--color-accent)]"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                strokeWidth={2}
                            >
                                <circle cx="12" cy="5" r="2" />
                                <circle cx="5" cy="19" r="2" />
                                <circle cx="19" cy="19" r="2" />
                                <path d="M12 7v4M7.5 17.5L10.5 13M16.5 17.5L13.5 13" />
                            </svg>
                        </div>
                        <div>
                            <h2 className="text-base font-bold text-[var(--color-text-primary)]">
                                Knowledge Graph Viewer
                            </h2>
                            <p className="text-xs text-[var(--color-text-muted)]">
                                Visual representation of extracted entities and relationships
                            </p>
                        </div>
                    </div>
                    <button
                        id="kg-viewer-close"
                        onClick={onClose}
                        className="p-2 rounded-lg hover:bg-[var(--color-surface)] transition-colors
                       text-[var(--color-text-muted)] hover:text-[var(--color-text-primary)]"
                    >
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Graph area — placeholder for future D3/Cytoscape integration */}
                <div className="flex-1 flex items-center justify-center">
                    <div className="text-center">
                        <div className="w-24 h-24 mx-auto mb-4 rounded-full bg-[var(--color-surface)]
                            border border-[var(--color-border)] flex items-center justify-center">
                            <svg
                                className="w-12 h-12 text-[var(--color-text-muted)]"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                strokeWidth={1}
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    d="M12 3c2.755 0 5.455.232 8.083.678.533.09.917.556.917 1.096v1.044a2.25 2.25 0 01-.659 1.591l-5.432 5.432a2.25 2.25 0 00-.659 1.591v2.927a2.25 2.25 0 01-1.244 2.013L9.75 21v-6.568a2.25 2.25 0 00-.659-1.591L3.659 7.409A2.25 2.25 0 013 5.818V4.774c0-.54.384-1.006.917-1.096A48.32 48.32 0 0112 3z"
                                />
                            </svg>
                        </div>
                        <p className="text-sm text-[var(--color-text-secondary)] mb-1">
                            Graph Visualization
                        </p>
                        <p className="text-xs text-[var(--color-text-muted)] max-w-sm">
                            Upload a document to populate the knowledge graph.
                            The graph will be displayed here once entities and relationships are extracted.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
