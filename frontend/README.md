# Frontend Module

## Overview

The frontend provides the user interface for the AP Police LLM system. It is built with Next.js, TypeScript, and Tailwind CSS.

## Structure

```
frontend/
├── README.md
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── next.config.js
├── postcss.config.js
├── public/
│   └── favicon.ico
└── src/
    ├── app/
    │   ├── layout.tsx           # Root layout
    │   ├── page.tsx             # Home page
    │   ├── login/
    │   │   └── page.tsx         # Login page
    │   ├── copilot/
    │   │   └── page.tsx         # AI copilot chat
    │   ├── knowledge/
    │   │   └── page.tsx         # Knowledge search
    │   ├── fir-assistant/
    │   │   └── page.tsx         # FIR drafting
    │   ├── reports/
    │   │   └── page.tsx         # Report generation
    │   └── admin/
    │       └── page.tsx         # Admin dashboard
    ├── components/
    │   ├── layout/
    │   │   ├── Header.tsx
    │   │   ├── Sidebar.tsx
    │   │   └── Footer.tsx
    │   └── ui/
    │       ├── Button.tsx
    │       ├── Input.tsx
    │       ├── Card.tsx
    │       └── Modal.tsx
    └── lib/
        ├── api.ts               # API client
        ├── auth.ts              # Authentication utilities
        └── types.ts             # TypeScript types
```

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

## Design Principles

- Professional government enterprise appearance
- Secure and trustworthy
- Modern and highly usable
- Responsive across devices
- Accessible
- Telugu and English support

## Routes

| Route | Description | Auth Required |
|-------|-------------|---------------|
| `/` | Home/dashboard | Yes |
| `/login` | Authentication | No |
| `/copilot` | AI chat interface | Yes |
| `/knowledge` | Knowledge search | Yes |
| `/fir-assistant` | FIR drafting | Yes |
| `/reports` | Report generation | Yes |
| `/admin` | Admin dashboard | Admin only |

## TODO

- [ ] Initialize Next.js project
- [ ] Set up Tailwind CSS
- [ ] Create authentication flows
- [ ] Build copilot chat interface
- [ ] Implement knowledge search UI
- [ ] Create FIR drafting interface
- [ ] Build report generation UI
- [ ] Add Telugu language support
- [ ] Implement responsive design
- [ ] Add accessibility features
