/**
 * API client for AP Police LLM backend.
 */

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface RequestOptions {
  method?: string;
  headers?: Record<string, string>;
  body?: unknown;
}

class APIClient {
  private baseURL: string;
  private token: string | null = null;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  /**
   * Set authentication token.
   */
  setToken(token: string) {
    this.token = token;
    if (typeof window !== "undefined") {
      localStorage.setItem("auth_token", token);
    }
  }

  /**
   * Get stored authentication token.
   */
  getToken(): string | null {
    if (this.token) return this.token;
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("auth_token");
    }
    return this.token;
  }

  /**
   * Clear authentication token.
   */
  clearToken() {
    this.token = null;
    if (typeof window !== "undefined") {
      localStorage.removeItem("auth_token");
    }
  }

  /**
   * Make API request.
   */
  async request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
    const { method = "GET", headers = {}, body } = options;

    const requestHeaders: Record<string, string> = {
      "Content-Type": "application/json",
      ...headers,
    };

    const token = this.getToken();
    if (token) {
      requestHeaders["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(`${this.baseURL}${endpoint}`, {
      method,
      headers: requestHeaders,
      body: body ? JSON.stringify(body) : undefined,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || `API error: ${response.status}`);
    }

    return response.json();
  }

  /**
   * Health check.
   */
  async health() {
    return this.request("/health");
  }

  /**
   * Login.
   */
  async login(username: string, password: string) {
    const data = await this.request<{
      access_token: string;
      user: { id: string; username: string; role: string };
    }>("/api/v1/auth/login", {
      method: "POST",
      body: { username, password },
    });
    this.setToken(data.access_token);
    return data;
  }

  /**
   * Chat with copilot.
   */
  async chat(message: string, conversationId?: string) {
    return this.request("/api/v1/copilot/chat", {
      method: "POST",
      body: { message, conversation_id: conversationId },
    });
  }

  /**
   * Search knowledge base.
   */
  async search(query: string, filters?: Record<string, unknown>, topK = 5) {
    return this.request("/api/v1/knowledge/search", {
      method: "POST",
      body: { query, filters, top_k: topK },
    });
  }

  /**
   * Generate FIR draft.
   */
  async draftFIR(complaintText: string, language = "en") {
    return this.request("/api/v1/fir/draft", {
      method: "POST",
      body: { complaint_text: complaintText, language },
    });
  }

  /**
   * Summarize text.
   */
  async summarize(text: string, summaryType = "brief", language = "en") {
    return this.request("/api/v1/reports/summarize", {
      method: "POST",
      body: { text, summary_type: summaryType, language },
    });
  }
}

export const apiClient = new APIClient(API_BASE_URL);
