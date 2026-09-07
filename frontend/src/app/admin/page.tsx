"use client";

import { useState, useEffect } from "react";

interface SystemStatus {
  backend: "online" | "offline" | "checking";
  database: "online" | "offline" | "checking";
  llm: "online" | "offline" | "checking";
  embedding: "online" | "offline" | "checking";
  documents: number;
  uptime: string;
}

const adminModules = [
  {
    name: "USER MANAGEMENT",
    description: "Manage system users and roles",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
      </svg>
    ),
    status: "locked",
    color: "neon-orange",
  },
  {
    name: "AUDIT LOGS",
    description: "View system activity and security logs",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
      </svg>
    ),
    status: "locked",
    color: "neon-orange",
  },
  {
    name: "SYSTEM STATUS",
    description: "Monitor system health and performance",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
    status: "active",
    color: "neon-green",
  },
  {
    name: "DOCUMENTS",
    description: "Manage ingested documents",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2" />
      </svg>
    ),
    status: "active",
    color: "neon-cyan",
  },
  {
    name: "CONFIGURATION",
    description: "System settings and parameters",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
    status: "active",
    color: "neon-blue",
  },
  {
    name: "EVALUATION",
    description: "Run benchmarks and quality metrics",
    icon: (
      <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
    status: "active",
    color: "neon-purple",
  },
];

const logEntries = [
  { time: "16:53:01", level: "INFO", module: "SYS", message: "System initialized" },
  { time: "16:53:01", level: "INFO", module: "DB", message: "PostgreSQL connected" },
  { time: "16:53:02", level: "INFO", module: "RAG", message: "Pipeline ready" },
  { time: "16:53:03", level: "INFO", module: "LLM", message: "Provider configured: Qwen/Qwen3-1.7B" },
  { time: "16:53:04", level: "WARN", module: "LLM", message: "Model not loaded (lazy loading)" },
  { time: "16:53:05", level: "INFO", module: "SEC", message: "Auth mode: development" },
];

export default function AdminPage() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus>({
    backend: "checking",
    database: "checking",
    llm: "checking",
    embedding: "checking",
    documents: 0,
    uptime: "--:--",
  });

  const checkSystemStatus = async () => {
    // Check backend
    try {
      const res = await fetch("http://localhost:8000/health", { signal: AbortSignal.timeout(3000) });
      setSystemStatus((prev) => ({ ...prev, backend: res.ok ? "online" : "offline" }));
    } catch {
      setSystemStatus((prev) => ({ ...prev, backend: "offline" }));
    }

    // Check model info
    try {
      const res = await fetch("http://localhost:8000/api/copilot/model/info", { signal: AbortSignal.timeout(3000) });
      if (res.ok) {
        const data = await res.json();
        setSystemStatus((prev) => ({
          ...prev,
          llm: data.loaded ? "online" : "offline",
        }));
      } else {
        setSystemStatus((prev) => ({ ...prev, llm: "offline" }));
      }
    } catch {
      setSystemStatus((prev) => ({ ...prev, llm: "offline" }));
    }

    // Check database (via model info - if backend is up, DB is likely up)
    setSystemStatus((prev) => ({
      ...prev,
      database: prev.backend === "online" ? "online" : "offline",
      embedding: prev.backend === "online" ? "online" : "offline",
    }));
  };

  useEffect(() => {
    checkSystemStatus();
    const interval = setInterval(checkSystemStatus, 10000);
    return () => clearInterval(interval);
  }, []);

  const statusColor = (status: string) => {
    switch (status) {
      case "online": return "text-neon-green";
      case "offline": return "text-red-400";
      default: return "text-yellow-400";
    }
  };

  const statusDot = (status: string) => {
    switch (status) {
      case "online": return "bg-neon-green shadow-neon-green";
      case "offline": return "bg-red-400";
      default: return "bg-yellow-400 animate-pulse";
    }
  };

  return (
    <div className="min-h-screen p-8 cyber-grid-bg">
      <div className="flex items-center gap-2 mb-2">
        <div className="w-1 h-4 bg-neon-green rounded-full" />
        <h1 className="text-sm font-mono text-gray-400 tracking-wider">ADMIN PANEL</h1>
      </div>
      <p className="text-xs text-gray-600 font-mono mb-8">SYSTEM ADMINISTRATION AND MONITORING</p>

      {/* System Status Grid */}
      <div className="cyber-card rounded-xl p-6 mb-8">
        <div className="flex items-center gap-2 mb-5">
          <span className="text-[10px] font-mono text-neon-green/50">SYSTEM.HEALTH</span>
          <div className="h-px flex-1 bg-dark-border" />
          <button onClick={checkSystemStatus} className="text-[10px] font-mono text-neon-green/50 hover:text-neon-green transition-colors">
            REFRESH
          </button>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          {[
            { label: "BACKEND API", key: "backend" as const, value: systemStatus.backend },
            { label: "DATABASE", key: "database" as const, value: systemStatus.database },
            { label: "LLM MODEL", key: "llm" as const, value: systemStatus.llm },
            { label: "EMBEDDING", key: "embedding" as const, value: systemStatus.embedding },
          ].map((item) => (
            <div key={item.key} className="bg-dark-300 rounded-lg p-4 border border-dark-border">
              <div className="flex items-center gap-2 mb-2">
                <div className={`w-2 h-2 rounded-full ${statusDot(item.value)}`} />
                <span className="text-[10px] font-mono text-gray-500">{item.label}</span>
              </div>
              <span className={`text-sm font-mono font-bold uppercase ${statusColor(item.value)}`}>
                {item.value}
              </span>
            </div>
          ))}
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-3 gap-4">
          <div className="bg-dark-300 rounded-lg p-3 border border-dark-border">
            <span className="text-[10px] font-mono text-gray-500 block mb-1">DOCUMENTS</span>
            <span className="text-lg font-bold text-white font-mono">{systemStatus.documents}</span>
          </div>
          <div className="bg-dark-300 rounded-lg p-3 border border-dark-border">
            <span className="text-[10px] font-mono text-gray-500 block mb-1">UPTIME</span>
            <span className="text-lg font-bold text-white font-mono">{systemStatus.uptime}</span>
          </div>
          <div className="bg-dark-300 rounded-lg p-3 border border-dark-border">
            <span className="text-[10px] font-mono text-gray-500 block mb-1">ENVIRONMENT</span>
            <span className="text-lg font-bold text-neon-green font-mono">DEV</span>
          </div>
        </div>
      </div>

      {/* Admin Modules Grid */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-5">
          <div className="w-1 h-4 bg-neon-green rounded-full" />
          <h2 className="text-sm font-mono text-gray-400 tracking-wider">ADMIN MODULES</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {adminModules.map((module) => (
            <div key={module.name} className={`cyber-card rounded-xl p-5 group transition-all ${
              module.status === "active" ? "cursor-pointer" : "cursor-not-allowed opacity-70"
            }`}>
              <div className="flex items-start justify-between mb-4">
                <div className={`text-${module.color}`}>{module.icon}</div>
                <span className={`text-[9px] font-mono px-2 py-0.5 rounded-full border ${
                  module.status === "active"
                    ? "bg-neon-green/10 text-neon-green border-neon-green/30"
                    : "bg-yellow-500/10 text-yellow-500 border-yellow-500/30"
                }`}>
                  {module.status === "active" ? "ACTIVE" : "LOCKED"}
                </span>
              </div>
              <h3 className="text-white font-semibold mb-1">{module.name}</h3>
              <p className="text-sm text-gray-500">{module.description}</p>
              {module.status === "active" && (
                <div className="mt-4 flex items-center gap-2 text-xs text-gray-600 group-hover:text-neon-green/50 transition-colors">
                  <span className="font-mono">&gt;</span>
                  <span>OPEN</span>
                  <svg className="w-3 h-3 transform group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* System Log */}
      <div className="cyber-card rounded-xl p-6">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-1 h-4 bg-neon-green rounded-full" />
          <h2 className="text-sm font-mono text-gray-400 tracking-wider">SYSTEM LOG</h2>
        </div>
        <div className="font-mono text-xs space-y-1.5 max-h-48 overflow-y-auto">
          {logEntries.map((entry, i) => (
            <div key={i} className="flex gap-3">
              <span className="text-gray-600">[{entry.time}]</span>
              <span className={`${
                entry.level === "INFO" ? "text-neon-green" :
                entry.level === "WARN" ? "text-yellow-400" :
                "text-red-400"
              }`}>{entry.level}</span>
              <span className="text-neon-cyan/50">{entry.module}</span>
              <span className="text-gray-500">{entry.message}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
