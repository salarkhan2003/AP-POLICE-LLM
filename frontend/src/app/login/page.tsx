"use client";

import { useState } from "react";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError("Authentication not yet implemented");
  };

  return (
    <div className="min-h-screen flex items-center justify-center cyber-grid-bg px-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-neon-green/20 to-neon-cyan/20 border border-neon-green/30 mb-4">
            <svg className="w-8 h-8 text-neon-green" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold text-white">
            <span className="glow-green">AP POLICE</span>
          </h1>
          <p className="text-xs font-mono text-neon-green/50 tracking-widest mt-1">SECURE ACCESS PORTAL</p>
        </div>

        {/* Login Form */}
        <div className="cyber-card rounded-xl p-6">
          <div className="flex items-center gap-2 mb-6">
            <span className="text-[10px] font-mono text-neon-green/50">AUTH.LOGIN</span>
            <div className="h-px flex-1 bg-dark-border" />
          </div>

          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label className="block text-xs font-mono text-gray-500 mb-2">BADGE ID</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter badge ID"
                className="w-full terminal-input rounded-lg px-4 py-3 text-sm font-mono"
              />
            </div>

            <div className="mb-6">
              <label className="block text-xs font-mono text-gray-500 mb-2">ACCESS CODE</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter access code"
                className="w-full terminal-input rounded-lg px-4 py-3 text-sm font-mono"
              />
            </div>

            {error && (
              <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30">
                <p className="text-xs font-mono text-red-400">{error}</p>
              </div>
            )}

            <button type="submit" className="w-full cyber-btn py-3 rounded-lg text-xs">
              AUTHENTICATE
            </button>
          </form>

          <div className="mt-4 text-center">
            <p className="text-[10px] font-mono text-gray-600">
              AUTHORIZED PERSONNEL ONLY
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
