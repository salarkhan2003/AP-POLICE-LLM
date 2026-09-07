"use client";

import { useState } from "react";

export default function KnowledgePage() {
  const [query, setQuery] = useState("");
  const [docType, setDocType] = useState("all");
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setTimeout(() => {
      setResults([
        {
          title: "Sample SOP Document",
          document_type: "SOP",
          chunk_text: "This is a placeholder result. The knowledge base is not yet connected.",
          relevance_score: 0.92,
        },
      ]);
      setLoading(false);
    }, 1000);
  };

  return (
    <div className="min-h-screen p-8 cyber-grid-bg">
      {/* Header */}
      <div className="flex items-center gap-2 mb-2">
        <div className="w-1 h-4 bg-neon-cyan rounded-full" />
        <h1 className="text-sm font-mono text-gray-400 tracking-wider">KNOWLEDGE BASE</h1>
      </div>
      <p className="text-xs text-gray-600 font-mono mb-8">SEARCH DOCUMENTS, SOPS, CIRCULARS, LEGAL REFERENCES</p>

      {/* Search Section */}
      <div className="cyber-card rounded-xl p-6 mb-8">
        <div className="flex items-center gap-2 mb-4">
          <span className="text-[10px] font-mono text-neon-cyan/50">SEARCH.QUERY</span>
          <div className="h-px flex-1 bg-dark-border" />
        </div>
        <div className="flex gap-3">
          <div className="flex-1 flex items-center gap-2 terminal-input rounded-lg px-4 py-3">
            <span className="text-neon-cyan/50 font-mono">&gt;</span>
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter search query..."
              className="flex-1 bg-transparent text-sm text-white font-mono placeholder:text-gray-600 focus:outline-none"
              onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            />
          </div>
          <select
            value={docType}
            onChange={(e) => setDocType(e.target.value)}
            className="terminal-input rounded-lg px-4 py-3 text-sm font-mono"
          >
            <option value="all">ALL TYPES</option>
            <option value="sop">SOP</option>
            <option value="circular">CIRCULAR</option>
            <option value="legal">LEGAL</option>
            <option value="manual">MANUAL</option>
          </select>
          <button onClick={handleSearch} disabled={loading} className="cyber-btn px-6 py-3 rounded-lg text-xs">
            {loading ? "SEARCHING..." : "SEARCH"}
          </button>
        </div>
      </div>

      {/* Results */}
      <div className="space-y-3">
        {results.map((result, i) => (
          <div key={i} className="cyber-card rounded-xl p-5 animate-fade-in">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                <span className="text-[10px] font-mono text-neon-cyan/50">[{String(i + 1).padStart(2, "0")}]</span>
                <h3 className="text-white font-medium">{result.title}</h3>
                <span className="text-[9px] font-mono px-2 py-0.5 rounded-full bg-neon-cyan/10 text-neon-cyan border border-neon-cyan/30">
                  {result.document_type}
                </span>
              </div>
              <span className="text-sm font-mono text-neon-green">{(result.relevance_score * 100).toFixed(0)}%</span>
            </div>
            <p className="text-sm text-gray-400 leading-relaxed ml-8">{result.chunk_text}</p>
          </div>
        ))}
        {results.length === 0 && !loading && (
          <div className="text-center py-16">
            <p className="text-gray-600 font-mono text-sm">NO RESULTS</p>
            <p className="text-gray-700 font-mono text-xs mt-1">Enter a query to search the knowledge base</p>
          </div>
        )}
      </div>
    </div>
  );
}
