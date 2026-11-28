# API & Service Communication Contracts

Dalila expose une API REST synchrone versionnée pour les zones, lots et conversations. Les appels externes au LLM restent optionnels et disposent d'un chemin de secours déterministe.

## Service Catalog

| Service | Port | Category | Purpose |
|---|---:|---|---|
| React Frontend | 5173 | API Layer | Carte, recherche, chat, RTL et voix navigateur |
| FastAPI Backend | 8000 | Business | API métier, orchestration et validation des faits |
| MariaDB AFI | 3306 | Infrastructure | Source de vérité pour zones, lots, prix et statuts |
| Document Index | local | Infrastructure | Recherche dans les procédures et sources autorisées |
| RDF Graph | local | Infrastructure | Concepts, synonymes et relations stables |
| LLM Provider | external | Business | Compréhension et formulation configurable |

## API Endpoints Inventory

| Service | Method | Path | Request Type | Response Type |
|---|---|---|---|---|
| FastAPI | GET | `/api/v1/health` | None | HealthResponse |
| FastAPI | GET | `/api/v1/zones` | Query parameters | ZoneSummary array |
| FastAPI | GET | `/api/v1/lots` | LotSearchQuery | LotResult array |
| FastAPI | POST | `/api/v1/chat` | ChatRequest | ChatResponse |

## Management & Observability Endpoints

| Service | Endpoint | Custom Metrics |
|---|---|---|
| FastAPI | `/api/v1/health` | None in initial scaffold |
| FastAPI | `/docs` | OpenAPI interactive documentation |

## DTOs & Contracts

`ChatRequest`, `ChatResponse`, `LotResult`, `ZoneSummary` and `SourceReference` are service-level API DTOs. TypeScript interfaces and Pydantic models mirror the authoritative OpenAPI definitions in `contracts/openapi.yaml`.

## Communication Patterns

The browser calls FastAPI synchronously over REST. FastAPI performs read-only MariaDB queries and local document or RDF lookups before optionally asking the configured LLM to formulate an answer. The initial scaffold has no retry library or circuit breaker; failures use explicit degraded responses. Local development has no authentication or TLS, so production deployment must add HTTPS and authorization for administration routes.

## Service Technology Matrix

| Service | Web | Data Access | Discovery | Gateway | Health | Cache | Metrics |
|---|---|---|---|---|---|---|---|
| React Frontend | Vite React | REST client | Static URL | No | No | No | No |
| FastAPI Backend | FastAPI | SQLAlchemy | Configuration | No | Yes | No | Planned |
| MariaDB AFI | No | SQL | Configuration | No | Connection check | No | No |

## Service Communication Sequence

<!-- mermaid-checked: every participant uses `participant Id as "Label"`, no \n in aliases/messages/notes, every alt/opt/loop closed by end, no `:` inside any alias -->
```mermaid
sequenceDiagram
    participant Investor as "Investor"
    participant Web as "React Frontend"
    participant API as "FastAPI Backend"
    participant DB as "AFI MariaDB"
    participant Docs as "Document Index"
    participant Graph as "RDF Graph"
    participant LLM as "LLM Provider"

    Investor->>Web: Submit project request
    Web->>API: POST /api/v1/chat
    API->>API: Detect language and intent
    API->>DB: Search zones and lots
    DB-->>API: Verified AFI facts
    opt Procedure information requested
        API->>Docs: Retrieve sourced passages
        Docs-->>API: Passages and citations
        API->>Graph: Resolve concepts and relations
        Graph-->>API: Stable semantic relations
    end
    API->>LLM: Formulate from verified context
    alt LLM available
        LLM-->>API: Multilingual formulation
    else LLM unavailable
        API->>API: Build deterministic fallback
    end
    API->>API: Validate facts and sources
    API-->>Web: ChatResponse and lot results
    Web-->>Investor: Map, explanation and next action
```

