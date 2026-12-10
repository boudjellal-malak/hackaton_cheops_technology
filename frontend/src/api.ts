import type { ChatResponse } from "./types";

export const API = import.meta.env.BASE_URL + "api";

export function newId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random()}`;
}

export function fileUrl(url: string): string {
  // url is already "/api/files/{doc_id}", just return it as-is
  return url;
}

export async function chat(
  message: string,
  threadId: string
): Promise<ChatResponse> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);

  try {
    const res = await fetch(`${API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, thread_id: threadId }),
      signal: controller.signal,
    });

    if (res.status === 503) {
      throw new Error("LLM indisponible");
    }

    if (!res.ok) {
      throw new Error("Serveur indisponible");
    }

    return (await res.json()) as ChatResponse;
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new Error("LLM indisponible");
    }
    if (err instanceof Error && err.message === "LLM indisponible") {
      throw err;
    }
    throw new Error("Serveur indisponible");
  } finally {
    clearTimeout(timeout);
  }
}