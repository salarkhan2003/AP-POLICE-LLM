import Link from "next/link";

const modules = [
  {
    name: "AI Copilot",
    href: "/copilot",
    description: "Intelligent assistant for police knowledge and support",
    icon: (
      <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
      </svg>
    ),
    status: "active",
    color: "neon-green",
  },
  {
    name: "Knowledge Base",
    href: "/knowledge",
    description: "Search SOPs, circulars, legal references",
    icon: (
      <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
      </svg>
    ),
    status: "active",
    color: "neon-cyan",
  },
  {
    name: "FIR Assistant",
    href: "/fir-assistant",
    description: "FIR drafting and validation tool",
    icon: (
      <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
    ),
    status: "beta",
    color: "neon-blue",
  },
  {
    name: "Reports",
    href: "/reports",
    description: "Generate and summarize police reports",
    icon: (
      <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
    status: "beta",
    color: "neon-purple",
  },
  {
    name: "Admin",
    href: "/admin",
    description: "System administration and audit logs",
    icon: (
      <svg className="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
    status: "restricted",
    color: "neon-orange",
  },
];

const stats = [
  { label: "DOCUMENTS", value: "0", icon: "01" },
  { label: "QUERIES", value: "0", icon: "10" },
  { label: "UPTIME", value: "--:--", icon: "11" },
  { label: "STATUS", value: "ONLINE", icon: "00" },
];

export default function Home() {
  return (
    <div className="min-h-screen p-8 cyber-grid-bg">
      {/* Header */}
      <header className="mb-10">
        <div className="flex items-center gap-3 mb-2">
          <div className="h-px flex-1 bg-gradient-to-r from-neon-green/50 to-transparent" />
          <span className="text-[10px] font-mono text-neon-green/50 tracking-[0.3em]">SYS.INIT</span>
          <div className="h-px flex-1 bg-gradient-to-l from-neon-green/50 to-transparent" />
        </div>
        <h1 className="text-3xl font-bold text-white mb-1">
          <span className="glow-green">AP POLICE</span>{" "}
          <span className="text-neon-green/70">CYBER NEXUS</span>
        </h1>
        <p className="text-sm text-gray-500 font-mono">
          SECURE AI COPILOT // ANDHRA PRADESH POLICE // RESEARCH PROTOTYPE
        </p>
      </header>

      {/* Stats Bar */}
      <div className="grid grid-cols-4 gap-4 mb-10">
        {stats.map((stat) => (
          <div key={stat.label} className="cyber-card rounded-lg p-4">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[10px] font-mono text-gray-600 tracking-wider">{stat.icon}</span>
              <span className="text-[10px] font-mono text-neon-green/50">{stat.label}</span>
            </div>
            <div className="text-xl font-bold text-white font-mono">{stat.value}</div>
          </div>
        ))}
      </div>

      {/* Module Grid */}
      <div className="mb-10">
        <div className="flex items-center gap-2 mb-5">
          <div className="w-1 h-4 bg-neon-green rounded-full" />
          <h2 className="text-sm font-mono text-gray-400 tracking-wider">AVAILABLE MODULES</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {modules.map((module) => (
            <Link key={module.name} href={module.href}>
              <div className="cyber-card rounded-xl p-5 h-full group cursor-pointer">
                <div className="flex items-start justify-between mb-4">
                  <div className={`text-${module.color} group-hover:glow-${module.color === "neon-green" ? "green" : module.color === "neon-cyan" ? "cyan" : "blue"} transition-all`}>
                    {module.icon}
                  </div>
                  <span className={`text-[9px] font-mono px-2 py-0.5 rounded-full border ${
                    module.status === "active"
                      ? "bg-neon-green/10 text-neon-green border-neon-green/30"
                      : module.status === "beta"
                      ? "bg-neon-blue/10 text-neon-blue border-neon-blue/30"
                      : "bg-neon-orange/10 text-neon-orange border-neon-orange/30"
                  }`}>
                    {module.status.toUpperCase()}
                  </span>
                </div>
                <h3 className="text-white font-semibold mb-1 group-hover:text-neon-green transition-colors">
                  {module.name}
                </h3>
                <p className="text-sm text-gray-500 leading-relaxed">
                  {module.description}
                </p>
                <div className="mt-4 flex items-center gap-2 text-xs text-gray-600 group-hover:text-neon-green/50 transition-colors">
                  <span className="font-mono">&gt;</span>
                  <span>ACCESS</span>
                  <svg className="w-3 h-3 transform group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* System Log */}
      <div className="cyber-card rounded-xl p-5">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-1 h-4 bg-neon-green rounded-full" />
          <h2 className="text-sm font-mono text-gray-400 tracking-wider">SYSTEM LOG</h2>
        </div>
        <div className="font-mono text-xs space-y-1.5">
          <div className="flex gap-3">
            <span className="text-gray-600">[00:00:00]</span>
            <span className="text-neon-green">SYSTEM</span>
            <span className="text-gray-500">Cyber Nexus initialized</span>
          </div>
          <div className="flex gap-3">
            <span className="text-gray-600">[00:00:01]</span>
            <span className="text-neon-cyan">RAG</span>
            <span className="text-gray-500">Pipeline ready</span>
          </div>
          <div className="flex gap-3">
            <span className="text-gray-600">[00:00:02]</span>
            <span className="text-neon-blue">LLM</span>
            <span className="text-gray-500">Awaiting model configuration</span>
          </div>
          <div className="flex gap-3">
            <span className="text-gray-600">[00:00:03]</span>
            <span className="text-neon-green">SEC</span>
            <span className="text-gray-500">All security checks passed</span>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="mt-10 text-center">
        <div className="flex items-center justify-center gap-3 text-[10px] font-mono text-gray-600">
          <span>AP POLICE LLM v0.2.0</span>
          <span className="text-neon-green/30">|</span>
          <span>RESEARCH PHASE</span>
          <span className="text-neon-green/30">|</span>
          <span>AUTHORIZED PERSONNEL ONLY</span>
        </div>
      </footer>
    </div>
  );
}
