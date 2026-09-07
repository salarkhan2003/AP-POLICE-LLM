"use client";

import { useState } from "react";

export default function FIRAssistantPage() {
  const [language, setLanguage] = useState("en");
  const [incidentDetails, setIncidentDetails] = useState("");
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    if (!incidentDetails.trim()) return;
    setLoading(true);
    setTimeout(() => {
      setDraft(`[PLACEHOLDER - FIR DRAFT]\n\nLanguage: ${language.toUpperCase()}\n\nThis is a placeholder FIR draft. The FIR drafting module is not yet connected to the backend.\n\nIncident Details:\n${incidentDetails}\n\n[TO BE ASSIGNED]`);
      setLoading(false);
    }, 1500);
  };

  return (
    <div className="min-h-screen p-8 cyber-grid-bg">
      <div className="flex items-center gap-2 mb-2">
        <div className="w-1 h-4 bg-neon-blue rounded-full" />
        <h1 className="text-sm font-mono text-gray-400 tracking-wider">FIR ASSISTANT</h1>
      </div>
      <p className="text-xs text-gray-600 font-mono mb-8">DRAFT AND VALIDATE FIRST INFORMATION REPORTS</p>

      <div className="grid grid-cols-2 gap-6">
        {/* Input Panel */}
        <div className="cyber-card rounded-xl p-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-[10px] font-mono text-neon-blue/50">INPUT.DRAFT</span>
            <div className="h-px flex-1 bg-dark-border" />
          </div>

          <div className="mb-4">
            <label className="block text-xs font-mono text-gray-500 mb-2">LANGUAGE</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="w-full terminal-input rounded-lg px-4 py-2.5 text-sm font-mono"
            >
              <option value="en">ENGLISH</option>
              <option value="te">TELUGU</option>
              <option value="hi">HINDI</option>
            </select>
          </div>

          <div className="mb-4">
            <label className="block text-xs font-mono text-gray-500 mb-2">INCIDENT DETAILS</label>
            <textarea
              value={incidentDetails}
              onChange={(e) => setIncidentDetails(e.target.value)}
              placeholder="Describe the incident in detail..."
              className="w-full h-48 terminal-input rounded-lg px-4 py-3 text-sm font-mono placeholder:text-gray-700 focus:outline-none resize-none"
            />
          </div>

          <button onClick={handleGenerate} disabled={loading || !incidentDetails.trim()} className="w-full cyber-btn py-3 rounded-lg text-xs">
            {loading ? "GENERATING..." : "GENERATE FIR DRAFT"}
          </button>
        </div>

        {/* Output Panel */}
        <div className="cyber-card rounded-xl p-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-[10px] font-mono text-neon-green/50">OUTPUT.DRAFT</span>
            <div className="h-px flex-1 bg-dark-border" />
          </div>

          <div className="h-64 terminal-input rounded-lg p-4 overflow-y-auto">
            {draft ? (
              <pre className="text-sm text-neon-green/80 font-mono whitespace-pre-wrap">{draft}</pre>
            ) : (
              <p className="text-sm text-gray-700 font-mono">FIR draft will appear here...</p>
            )}
          </div>

          <div className="flex gap-3 mt-4">
            <button disabled={!draft} className="flex-1 py-2.5 rounded-lg border border-dark-border text-xs font-mono text-gray-400 hover:border-neon-green/30 hover:text-neon-green/70 transition-all disabled:opacity-30">
              COPY DRAFT
            </button>
            <button disabled={!draft} className="flex-1 py-2.5 rounded-lg border border-dark-border text-xs font-mono text-gray-400 hover:border-neon-blue/30 hover:text-neon-blue/70 transition-all disabled:opacity-30">
              EXPORT PDF
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
