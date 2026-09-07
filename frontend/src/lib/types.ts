/**
 * TypeScript types for the AP Police LLM frontend.
 */

export interface User {
  id: string;
  username: string;
  full_name?: string;
  role: "constable" | "si" | "inspector" | "sp_dsp" | "admin";
  is_active: boolean;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  created_at: string;
}

export interface Citation {
  chunk_id: string;
  document_id: string;
  title: string;
  document_type: string;
  relevance_score: number;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface Document {
  id: string;
  title: string;
  document_type: string;
  classification: string;
  language: string;
  jurisdiction?: string;
  issue_date?: string;
  chunk_count: number;
}

export interface SearchResult {
  document_id: string;
  chunk_id: string;
  title: string;
  document_type: string;
  chunk_text: string;
  relevance_score: number;
  metadata: Record<string, unknown>;
}

export interface FIRDraft {
  draft_id: string;
  draft_text: string;
  language: string;
  sections_referenced: string[];
  citations: Citation[];
  warnings: string[];
}

export interface Summary {
  summary_id: string;
  summary_text: string;
  language: string;
  key_points: string[];
  source_document_id?: string;
}

export interface AuditLog {
  id: string;
  timestamp: string;
  event_type: string;
  user_id?: string;
  action: string;
  resource?: string;
  result: "success" | "failure";
  ip_address?: string;
}

export interface APIResponse<T> {
  success: boolean;
  data: T;
  error?: {
    code: string;
    message: string;
  };
  metadata?: {
    request_id: string;
    timestamp: string;
  };
}
