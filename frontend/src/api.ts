import type { ChatResponse, Citation } from "./types";

export const USE_MOCK = true;

export const API = import.meta.env.BASE_URL + "api";

export function newId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random()}`;
}

export function fileUrl(url: string): string {
  return url.replace("/api/files/", `${API}/files/`);
}

const TEST_CITATION: Citation = {
  id: "3fa91c02",
  doc_ref: "TEST-001",
  title: "Document de test",
  file: "test.md",
  url: "/api/files/test",
  excerpt: "Couple : 20 N·m",
  is_image: false,
};

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function mockResponse(message: string): ChatResponse {
  const lower = message.toLowerCase();

  if (lower.includes("procédure") || lower.includes("vidange")) {
    return {
      answer:
        "> ATTENTION : donnée de test\n\n1. Stationner le véhicule sur chariot élévateur.\n2. Couper le contact et attendre le refroidissement du moteur.\n3. Placer le bac de récupération sous le carter.\n4. Contrôler le couple de serrage du bouchon de vidange : 20 N·m [S:3fa91c02].",
      citations: [TEST_CITATION],
      confidence: "high",
      abstained: false,
    };
  }

  if (lower.includes("tarte")) {
    return {
      answer:
        "Je ne sais pas : cette information n'est pas dans la documentation.",
      citations: [],
      confidence: "low",
      abstained: true,
    };
  }

  if (lower.includes("panne")) {
    return {
      answer:
        "Résultat brut de recherche : la documentation mentionne un contrôle des capteurs de température freins après une panne moteur [S:3fa91c02].",
      citations: [TEST_CITATION],
      confidence: "low",
      abstained: false,
      degraded: true,
    };
  }

  return {
    answer: "Donnée de test : 20 N·m [S:3fa91c02].",
    citations: [TEST_CITATION],
    confidence: "high",
    abstained: false,
  };
}

export async function chat(
  message: string,
  threadId: string,
  vehicle?: string,
  category?: string
): Promise<ChatResponse> {
  if (USE_MOCK) {
    await wait(2500);
    return mockResponse(message);
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);

  try {
    const body: Record<string, string> = { message, thread_id: threadId };
    if (vehicle && vehicle !== "Toutes") body.vehicle = vehicle;
    if (category && category !== "Toutes") body.category = category;

    const res = await fetch(`${API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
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