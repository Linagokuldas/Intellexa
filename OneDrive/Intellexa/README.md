# Intellexa - Enterprise Temporal Knowledge Platform

Intellexa is a living, time-aware knowledge brain for organizations that ingests data from tools like Slack, Jira, Confluence, GitHub, and uses AI to extract entities, relationships, and events, storing them in a Temporal Knowledge Graph.

## 🏗️ Project Structure

```
intellexa/
├── frontend/                 # Next.js React frontend
├── backend/                  # FastAPI Python backend
├── shared/                   # Shared types and utilities
├── docker/                   # Docker configurations
├── docs/                     # Documentation
└── scripts/                  # Development scripts
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL, Neo4j, Redis (running via Docker)

### Development Setup

1. **Clone and setup environment**
```bash
git clone <repository>
cd intellexa
cp .env.example .env
```

2. **Start services**
```bash
docker-compose up -d
```

3. **Install dependencies**
```bash
# Frontend
cd frontend && npm install

# Backend
cd backend && pip install -r requirements.txt
```

4. **Run development servers**
```bash
# Frontend (port 3000)
cd frontend && npm run dev

# Backend (port 8000)
cd backend && uvicorn main:app --reload
```

## 🧠 Core Features

- **Multi-source Ingestion**: Slack, Jira, Confluence, GitHub, Google Drive
- **Temporal Knowledge Graph**: Time-aware entity relationships
- **Graph-RAG AI Search**: Contextual, source-cited answers
- **Interactive Visualizations**: Graph exploration and timeline views
- **Real-time Intelligence**: Change detection and impact analysis
- **Enterprise Security**: Role-based access and data isolation

## 🛠️ Tech Stack

### Frontend
- Next.js 14 (React)
- TypeScript
- TailwindCSS + ShadCN UI
- D3.js / Cytoscape.js
- Zustand (State)
- Socket.IO

### Backend
- FastAPI (Python)
- PostgreSQL (Users/Orgs)
- Neo4j (Knowledge Graph)
- Pinecone (Vector DB)
- Redis (Cache/Jobs)
- LangGraph (AI Workflows)

## 📋 MVP Roadmap

### Phase 1 (Core)
- [x] Auth + Org Management
- [x] Slack + Jira Ingestion
- [x] Basic Graph Storage
- [x] AI Chat (RAG)
- [x] Simple Dashboard

### Phase 2 (Temporal)
- [ ] Temporal Graph Features
- [ ] Visual Graph UI
- [ ] Timeline Queries
- [ ] Source Citations

### Phase 3 (Intelligence)
- [ ] LangGraph Multi-agent
- [ ] Insights Engine
- [ ] Auto Summaries
- [ ] Risk Detection

## 🔐 Security

- Organization-level data isolation
- Role-based permissions (Admin, Manager, Member, Viewer)
- Encrypted API tokens
- Comprehensive audit trails
- Source-level access control

## 📚 Documentation

- [API Documentation](./docs/api.md)
- [Database Schema](./docs/database.md)
- [Deployment Guide](./docs/deployment.md)
- [Architecture Overview](./docs/architecture.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.
