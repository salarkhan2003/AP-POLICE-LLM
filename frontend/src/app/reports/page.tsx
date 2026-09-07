"use client";

import { useState } from "react";

export default function ReportsPage() {
  const [summaryType, setSummaryType] = useState("brief");
  const [content, setContent] = useState("");
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSummarize = async () => {
    if (!content.trim()) return;
    setLoading(true);
    setTimeout(() => {
      setSummary(`[PLACEHOLDER - REPORT SUMMARY]\n\nType: ${summaryType.toUpperCase()}\n\nThis is a placeholder summary. The report summarizer is not yet connected to the backend.\n\n[TO BE IMPLEMENTED]`);
      setLoading(false);
    }, 1500);
  };

  return (
    <div className="min-h-screen p-8 cyber-grid-bg">
      <div className="flex items-center gap-2 mb-2">
        <div className="w-1 h-4 bg-neon-purple rounded-full" />
        <h1 className="text-sm font-mono text-gray-400 tracking-wider">REPORTS</h1>
      </div>
      <p className="text-xs text-gray-600 font-mono mb-8">GENERATE AND SUMMARIZE POLICE REPORTS</p>

      <div className="grid grid-cols-2 gap-6">
        {/* Input Panel */}
        <div className="cyber-card rounded-xl p-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-[10px] font-mono text-neon-purple/50">INPUT.CONTENT</span>
            <div className="h-px flex-1 bg-dark-border" />
          </div>

          <div className="mb-4">
            <label className="block text-xs font-mono text-gray-500 mb-2">SUMMARY TYPE</label>
            <select
              value={summaryType}
              onChange={(e) => setSummaryType(e.target.value)}
              className="w-full terminal-input rounded-lg px-4 py-2.5 text-sm font-mono"
            >
              <option value="brief">BRIEF</option>
              <option value="detailed">DETAILED</option>
              <option value="executive">EXECUTIVE</option>
            </select>
          </div>

          <div className="mb-4">
            <label className="block text-xs font-mono text-gray-500 mb-2">REPORT CONTENT</label>
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste report content here..."
              className="w-full h-48 terminal-input rounded-lg px-4 py-3 text-sm font-mono placeholder:text-gray-700 focus:outline-none resize-none"
            />
          </div>

          <button onClick={handleSummarize} disabled={loading || !content.trim()} className="w-full cyber-btn py-3 rounded-lg text-xs" style={{ background: "linear-gradient(135deg, #9d00ff 0%, #6600cc 100%)" }}>
            {loading ? "GENERATING..." : "GENERATE SUMMARY"}
          </button>
        </div>

        {/* Output Panel */}
        <div className="cyber-card rounded-xl p-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-[10px] font-mono text-neon-green/50">OUTPUT.SUMMARY</span>
            <div className="h-px flex-1 bg-dark-border" />
          </div>

          <div className="h-64 terminal-input rounded-lg p-4 overflow-y-auto">
            {summary ? (
              <pre className="text-sm text-neon-green/80 font-mono whitespace-pre-wrap">{summary}</pre>
            ) : (
              <p className="text-sm text-gray-700 font-mono">Summary will appear here...</p>
            )}
          </div>

          <div className="flex gap-3 mt-4">
            <button disabled={!summary} className="flex-1 py-2.5 rounded-lg border border-dark-border text-xs font-mono text-gray-400 hover:border-neon-purple/30 hover:text-neon-purple/70 transition-all disabled:opacity-30">
              COPY SUMMARY
            </button>
            <button disabled={!summary} className="flex-1 py-2.5 rounded-lg border border-dark-border text-xs font-mono text-gray-400 hover:border-neon-blue/30 hover:text-neon-blue/70 transition-all disabled:opacity-30">
              EXPORT
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
