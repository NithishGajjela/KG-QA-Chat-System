import {
  Conversation,
  Message,
  SerializedConversation,
  SerializedMessage,
} from "@/types";

const STORAGE_KEY = "kg-qa-conversations";

// ── Serialize / Deserialize ───────────────────────

function serializeMessage(msg: Message): SerializedMessage {
  return {
    ...msg,
    timestamp: msg.timestamp.toISOString(),
  };
}

function deserializeMessage(msg: SerializedMessage): Message {
  return {
    ...msg,
    timestamp: new Date(msg.timestamp),
  };
}

function serializeConversation(conv: Conversation): SerializedConversation {
  return {
    ...conv,
    messages: conv.messages.map(serializeMessage),
    createdAt: conv.createdAt.toISOString(),
    updatedAt: conv.updatedAt.toISOString(),
  };
}

function deserializeConversation(conv: SerializedConversation): Conversation {
  return {
    ...conv,
    messages: conv.messages.map(deserializeMessage),
    createdAt: new Date(conv.createdAt),
    updatedAt: new Date(conv.updatedAt),
  };
}

// ── Public API ────────────────────────────────────

export function loadConversations(): Conversation[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed: SerializedConversation[] = JSON.parse(raw);
    return parsed.map(deserializeConversation);
  } catch {
    return [];
  }
}

export function saveConversations(conversations: Conversation[]): void {
  if (typeof window === "undefined") return;
  try {
    const serialized = conversations.map(serializeConversation);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(serialized));
  } catch (e) {
    console.error("Failed to save conversations:", e);
  }
}

export function generateTitle(messages: Message[]): string {
  const firstUserMsg = messages.find((m) => m.role === "user");
  if (firstUserMsg) {
    const text = firstUserMsg.content.replace(/📄\s*Uploading:\s*/, "");
    return text.length > 40 ? text.slice(0, 40) + "…" : text;
  }
  return "New Chat";
}
