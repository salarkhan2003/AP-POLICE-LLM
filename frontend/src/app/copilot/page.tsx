"use client';

import { useState, useRef, useEffect } from "react";

interface Source {
  title: string;
  document_type: string;
  page_number?: number;
  relevance_score: number;
  source_category?: string;
  chunk_preview?: string;
}

interface EvidenceInfo {
  total_chunks_retrieved: number;
  top_score: number;
  avg_score: number;
  source_index: string;
  abstained: boolean;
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
  evidence: EvidenceInfo;
  confidence: number;
  retrieved_chunks: RetrievedChunk[];
  query_id: string;
  model_info: ModelInfo;
  source_category: string;
}

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  evidence?: EvidenceInfo;
  confidence?: number;
  modelInfo?: ModelInfo;
  abstained?: boolean;
  timestamp: string;
}

type SourceCategory = "public" | "crime_case_demo";

const SOURCE_LABELS: Record<SourceCategory, string> = {
  public: "Public / SOPs",
  crime_case_demo: "Crime & Case Docs",
};

export default function CopilotPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const [sourceCategory, setSourceCategory] = useState<SourceCategory>("crime_case_demo");
  const [expandedSources, setExpandedSources] = useState<Record<number, boolean>>({});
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

  const toggleSource = (msgIdx: number, srcIdx: number) => {
    const key = msgIdx * 100 + srcIdx;
    setExpandedSources((prev) => ({ ...prev, [key]: !prev[key] }));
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
        body: JSON.stringify({
          query: input,
          top_k: 5,
          language: "en",
          source_category: sourceCategory,
        }),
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
        evidence: data.evidence,
        confidence: data.confidence,
        modelInfo: data.model_info,
        abstained: data.evidence?.abstained ?? false,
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
                <span className="glow-green">AP Police</span> AI Copilot
              </h2>
              <p className="text-sm text-gray-500 font-mono max-w-md mx-auto">
                Query SOPs, legal references, and case procedures.
                All responses grounded in retrieved documents.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3 max-w-lg mx-auto">
              {[
                "What is the procedure for registering an FIR?",
                "Explain chain of custody procedures",
                "What are arrest procedures under BNS?",
                "How to handle a non-cognizable offence?",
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
              {msg.role === "assistant" && (
                <span className={`text-[9px] font-mono px-1.5 py-0.5 rounded ${
                  SOURCE_LABELS[sourceCategory] === "Crime & Case Docs"
                    ? "bg-amber-500/10 text-amber-400/70 border border-amber-500/20"
                    : "bg-blue-500/10 text-blue-400/70 border border-blue-500/20"
                }`}>
                  {SOURCE_LABELS[sourceCategory]}
                </span>
              )}
            </div>

            {/* Message Content */}
            <div className={`rounded-lg p-4 ${
              msg.role === "user"
                ? "bg-dark-200 border border-dark-border ml-4"
                : msg.abstained
                  ? "bg-dark-300 border border-amber-500/20 mr-4"
                  : "bg-dark-300 border border-neon-green/10 mr-4"
            }`}>
              {/* Abstention notice */}
              {msg.abstained && (
                <div className="flex items-center gap-2 mb-3 pb-2 border-b border-amber-500/20">
                  <div className="w-2 h-2 rounded-full bg-amber-500/60" />
                  <span className="text-[10px] font-mono text-amber-400/70 uppercase">Insufficient Evidence</span>
                </div>
              )}

              <p className="text-sm text-gray-300 leading-relaxed whitespace-pre-wrap">{msg.content}</p>

              {/* Evidence Info */}
              {msg.evidence && (
                <div className="mt-3 pt-2 border-t border-dark-border">
                  <div className="flex items-center gap-3 text-[10px] font-mono text-gray-600">
                    <span>EVIDENCE: <span className="text-neon-green">{msg.evidence.total_chunks_retrieved} chunks</span></span>
                    <span>|</span>
                    <span>TOP: <span className="text-neon-cyan">{(msg.evidence.top_score * 100).toFixed(1)}%</span></span>
                    <span>|</span>
                    <span>AVG: <span className="text-neon-green">{(msg.evidence.avg_score * 100).toFixed(1)}%</span></span>
                  </div>
                </div>
              )}

              {/* Sources */}
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-3 pt-3 border-t border-dark-border">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-[10px] font-mono text-neon-green/50">SOURCES</span>
                    <div className="h-px flex-1 bg-dark-border" />
                  </div>
                  <div className="space-y-1">
                    {msg.sources.map((source, i) => {
                      const key = idx * 100 + i;
                      const expanded = expandedSources[key] ?? false;
                      return (
                        <div key={i} className="rounded-md bg-dark-200/50 border border-dark-border">
                          <button
                            onClick={() => toggleSource(idx, i)}
                            className="w-full flex items-center gap-3 text-xs p-2 hover:bg-dark-200 transition-colors"
                          >
                            <span className="text-neon-green/50 font-mono shrink-0">[{i + 1}]</span>
                            <span className="text-gray-300 truncate">{source.title}</span>
                            <span className="text-gray-600 shrink-0">({source.document_type})</span>
                            {source.page_number && (
                              <span className="text-gray-600 font-mono shrink-0">p.{source.page_number}</span>
                            )}
                            {source.source_category && (
                              <span className={`text-[9px] font-mono px-1 py-0.5 rounded shrink-0 ${
                                source.source_category === "crime_case_demo"
                                  ? "bg-amber-500/10 text-amber-400/60"
                                  : "bg-blue-500/10 text-blue-400/60"
                              }`}>
                                {source.source_category === "crime_case_demo" ? "CRIME" : "PUBLIC"}
                              </span>
                            )}
                            <span className="ml-auto text-neon-green/70 font-mono shrink-0">
                              {(source.relevance_score * 100).toFixed(0)}%
                            </span>
                            <svg
                              className={`w-3 h-3 text-gray-600 shrink-0 transition-transform ${expanded ? "rotate-180" : ""}`}
                              fill="none" viewBox="0 0 24 24" stroke="currentColor"
                            >
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                            </svg>
                          </button>
                          {expanded && source.chunk_preview && (
                            <div className="px-3 pb-2 pt-1 border-t border-dark-border">
                              <p className="text-[11px] text-gray-500 leading-relaxed font-mono">
                                {source.chunk_preview}
                              </p>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Confidence */}
              {msg.confidence !== undefined && !msg.abstained && (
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
                <span className="font-mono text-xs">
                  Searching {SOURCE_LABELS[sourceCategory].toLowerCase()}...
                </span>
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
          {/* Source Category Selector */}
          <div className="flex items-center gap-2 mb-2">
            <span className="text-[10px] font-mono text-gray-600 shrink-0">INDEX:</span>
            <div className="flex gap-1">
              {(Object.keys(SOURCE_LABELS) as SourceCategory[]).map((cat) => (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setSourceCategory(cat)}
                  className={`text-[10px] font-mono px-2 py-1 rounded border transition-all ${
                    sourceCategory === cat
                      ? cat === "crime_case_demo"
                        ? "bg-amber-500/15 border-amber-500/40 text-amber-400"
                        : "bg-blue-500/15 border-blue-500/40 text-blue-400"
                      : "bg-dark-200 border-dark-border text-gray-600 hover:text-gray-400"
                  }`}
                >
                  {SOURCE_LABELS[cat]}
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-neon-green/50 font-mono text-sm">&gt;</span>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                sourceCategory === "crime_case_demo"
                  ? "Query crime documents and case procedures..."
                  : "Query SOPs and public documents..."
              }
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
            <span>|</span>
            <span className="text-neon-green/50">
              {sourceCategory === "crime_case_demo" ? "537 CRIME CHUNKS" : "3 PUBLIC CHUNKS"}
            </span>
          </div>
        </form>
      </div>
    </div>
  );
}
