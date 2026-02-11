export type Role = "user" | "assistant" | "system";

export interface RetrievedChunk {
  text: string;
  metadata: Record<string, any>;
  score: number;
  retrieval_type?: string | null;
}

export interface QueryResponse {
  answer: string;
  sources: string[];
  results?: RetrievedChunk[];
}

export interface Message {
  id: string;
  role: Role;
  content: string;
  createdAt: number;
  sources?: string[];
  chunks?: RetrievedChunk[];
  error?: string;
}

export interface ChatSession {
  id: string;
  title: string;
  createdAt: number;
  updatedAt: number;
  messages: Message[];
}

