"use client";

import { useState, useRef, useEffect } from "react";

interface Source {
  title: string;
  document_type: string;
  page_number?: number;
  relevance_score: number;
}

interface RetrievedChunk {
  id: string;
  content: string;
  score: number;
  title?: string;
  page_number?: number;
}

interface ModelInfo {
  provider: string;
  model: string;
  device: string;
  loaded: boolean;
}

interface ChatResponse {
  answer: string;
  sources: Source[];
  confidence: number;
  retrieved_chunks: RetrievedChunk[];
  query_id: string;
  model_info: ModelInfo;
}

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  confidence?: number;
  modelInfo?: ModelInfo;
  timestamp: string;
}

export default function CopilotPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const getTimestamp = () => {
    const now = new Date();
    return now.toLocaleTimeString("en-US", { hour12: false });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: "user",
      content: input,
      timestamp: getTimestamp(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:8000/api/copilot/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: input, top_k: 5, language: "en" }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        throw new Error(errorData?.detail || `API error: ${response.status}`);
      }

      const data: ChatResponse = await response.json();

      if (data.model_info) {
        setModelInfo(data.model_info);
      }

      const assistantMessage: Message = {
        role: "assistant",
        content: data.answer,
        sources: data.sources,
        confidence: data.confidence,
        modelInfo: data.model_info,
        timestamp: getTimestamp(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-screen flex flex-col">
      {/* Terminal Header */}
      <div className="h-12 bg-dark-300 border-b border-dark-border flex items-center px-4 gap-4 shrink-0">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-red-500/80" />
          <div className="w-3 h-3 rounded-full bg-yellow-500/80" />
          <div className="w-3 h-3 rounded-full bg-green-500/80" />
        </div>
        <div className="flex-1 flex items-center justify-center">
          <div className="flex items-center gap-2 text-xs font-mono">
            <span className="text-neon-green/50">ap-nexus@copilot</span>
            <span className="text-gray-600">:</span>
            <span className="text-neon-cyan/50">~</span>
            <span className="text-gray-600">$</span>
            <span className="text-white">query --interactive</span>
            <span className="w-2 h-4 bg-neon-green/70 animate-pulse" />
          </div>
        </div>
        <div className="flex items-center gap-3 text-[10px] font-mono text-gray-600">
          {modelInfo && (
            <>
              <span className="text-neon-green/50">{modelInfo.model}</span>
              <span>|</span>
              <span className="text-neon-cyan/50">{modelInfo.device.toUpperCase()}</span>
            </>
          )}
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-dark-400 cyber-grid-bg">
        {/* Welcome Message */}
        {messages.length === 0 && (
          <div className="max-w-3xl mx-auto py-16">
            <div className="text-center mb-8">
              <div className="inline-flex items-center gap-2 text-neon-green/30 text-xs font-mono mb-4">
                <div className="h-px w-8 bg-neon-green/30" />
                <span>SECURE CHANNEL ESTABLISHED</span>
                <div className="h-px w-8 bg-neon-green/30" />
              </div>
              <h2 className="text-2xl font-bold text-white mb-2">
                <span className="glow-green">AI COPilot</span> Ready
              </h2>
              <p className="text-sm text-gray-500 font-mono max-w-md mx-auto">
                Query the knowledge base for SOPs, legal references, and police procedures.
                All responses are grounded in retrieved documents.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3 max-w-lg mx-auto">
              {[
                "What is an FIR?",
                "Explain chain of custody",
                "What are arrest procedures?",
                "How to file a complaint?",
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => setInput(suggestion)}
                  className="text-left p-3 rounded-lg bg-dark-200 border border-dark-border text-xs text-gray-400 hover:border-neon-green/30 hover:text-neon-green/70 transition-all group"
                >
                  <span className="text-neon-green/30 group-hover:text-neon-green/50 mr-1">&gt;</span>
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Message List */}
        {messages.map((msg, idx) => (
          <div key={idx} className="max-w-3xl mx-auto animate-fade-in">
            {/* Message Header */}
            <div className="flex items-center gap-2 mb-1.5">
              <span className={`text-[10px] font-mono ${msg.role === "user" ? "text-neon-cyan" : "text-neon-green"}`}>
                {msg.role === "user" ? "[USER]" : "[NEXUS]"}
              </span>
              <span className="text-[10px] font-mono text-gray-600">{msg.timestamp}</span>
            </div>

            {/* Message Content */}
            <div className={`rounded-lg p-4 ${
              msg.role === "user"
                ? "bg-dark-200 border border-dark-border ml-4"
                : "bg-dark-300 border border-neon-green/10 mr-4"
            }`}>
              <p className="text-sm text-gray-300 leading-relaxed whitespace-pre-wrap">{msg.content}</p>

              {/* Sources */}
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-4 pt-3 border-t border-dark-border">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-[10px] font-mono text-neon-green/50">SOURCES</span>
                    <div className="h-px flex-1 bg-dark-border" />
                  </div>
                  <div className="space-y-1.5">
                    {msg.sources.map((source, i) => (
                      <div key={i} className="flex items-center gap-3 text-xs">
                        <span className="text-neon-green/50 font-mono">[{i + 1}]</span>
                        <span className="text-gray-400">{source.title}</span>
                        <span className="text-gray-600">({source.document_type})</span>
                        {source.page_number && (
                          <span className="text-gray-600 font-mono">p.{source.page_number}</span>
                        )}
                        <span className="ml-auto text-neon-green/70 font-mono">
                          {(source.relevance_score * 100).toFixed(0)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Confidence & Model Info */}
              {msg.confidence !== undefined && (
                <div className="mt-3 flex items-center gap-4 text-[10px] font-mono text-gray-600">
                  <span>CONFIDENCE: <span className="text-neon-green">{(msg.confidence * 100).toFixed(1)}%</span></span>
                  {msg.modelInfo && (
                    <>
                      <span>|</span>
                      <span>MODEL: <span className="text-neon-cyan">{msg.modelInfo.model}</span></span>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {/* Loading State */}
        {loading && (
          <div className="max-w-3xl mx-auto animate-fade-in">
            <div className="flex items-center gap-2 mb-1.5">
              <span className="text-[10px] font-mono text-neon-green">[NEXUS]</span>
              <span className="text-[10px] font-mono text-gray-600">{getTimestamp()}</span>
            </div>
            <div className="bg-dark-300 border border-neon-green/10 rounded-lg p-4 mr-4">
              <div className="flex items-center gap-3 text-sm text-gray-500">
                <div className="flex gap-1">
                  <div className="w-1.5 h-1.5 rounded-full bg-neon-green animate-pulse" />
                  <div className="w-1.5 h-1.5 rounded-full bg-neon-green animate-pulse" style={{ animationDelay: "0.2s" }} />
                  <div className="w-1.5 h-1.5 rounded-full bg-neon-green animate-pulse" style={{ animationDelay: "0.4s" }} />
                </div>
                <span className="font-mono text-xs">Searching knowledge base...</span>
              </div>
              <div className="mt-2 text-[10px] font-mono text-gray-600">
                Retrieving documents // Generating response // Formatting citations
              </div>
            </div>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="max-w-3xl mx-auto animate-fade-in">
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 mr-4">
              <div className="flex items-center gap-2 mb-1">
                <span className="text-red-400 font-mono text-xs">[ERROR]</span>
              </div>
              <p className="text-sm text-red-300">{error}</p>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-dark-300 border-t border-dark-border p-4 shrink-0">
        <form onSubmit={handleSubmit} className="max-w-3xl mx-auto">
          <div className="flex items-center gap-2">
            <span className="text-neon-green/50 font-mono text-sm">&gt;</span>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Enter query..."
              className="flex-1 bg-transparent text-sm text-white font-mono placeholder:text-gray-600 focus:outline-none"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="cyber-btn px-4 py-2 rounded-lg text-xs disabled:opacity-30"
            >
              EXEC
            </button>
          </div>
          <div className="mt-2 flex items-center gap-4 text-[10px] font-mono text-gray-600">
            <span>END-TO-END ENCRYPTED</span>
            <span>|</span>
            <span>GROUNDING: ENABLED</span>
            <span>|</span>
            <span>CITATIONS: ON</span>
          </div>
        </form>
      </div>
    </div>
  );
}
