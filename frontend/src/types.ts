export type Citation = {
  id: string;
  doc_ref: string | null;
  title: string;
  file: string;
  url: string;
  excerpt: string;
  is_image: boolean;
};

export type Confidence = "high" | "medium" | "low";

export type ChatResponse = {
  answer: string;
  citations: Citation[];
  confidence: Confidence;
  abstained: boolean;
  degraded?: boolean;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  text: string;
  response?: ChatResponse;
  error?: boolean;
};