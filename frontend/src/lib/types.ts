export interface Citation {
  id: string;
  doc_ref: string | null;
  title: string;
  file: string;
  url: string;
  excerpt: string;
  is_image: boolean;
}

export interface ChatResponse {
  answer: string;
  citations: Citation[];
  confidence: "high" | "medium" | "low";
  abstained: boolean;
}

export interface ChatRequest {
  message: string;
  thread_id: string;
  vehicle?: string | null;
  category?: string | null;
}

export interface Filters {
  vehicles: string[];
  categories: string[];
}

export interface Health {
  status: string;
  n_docs: number;
  built_at: string;
  llm: string;
}