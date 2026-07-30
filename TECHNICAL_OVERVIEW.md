# Research Lens — Technical & Architectural Overview

This document provides a comprehensive technical overview of the **Research Lens** application, detailing the system architecture, individual agent specifications, API interfaces, frontend components, and database configurations.

---

## 1. System Architecture

Research Lens uses a decoupled client-server architecture with a stateful multi-agent orchestrator in the backend and a premium glassmorphic user interface in the frontend:

```mermaid
graph TD
    subgraph Client ["Next.js Frontend (Port 3000)"]
        UploadZone["Upload Zone (PDF/URL)"]
        Library["Library & Gap Analysis"]
        Dashboard["Paper Dashboard"]
        Timeline["Timeline Progress Tracker"]
        SVGGraph["Interactive Radial SVG Graph"]
        ChatUI["Grounded RAG Chat UI"]
    end

    subgraph Server ["FastAPI Backend (Port 8000)"]
        API["FastAPI App + CORS + Background Tasks"]
        VectorDB["ChromaDB Vector Store"]
        Graph["LangGraph StateGraph"]

        subgraph Agents ["AI Agent Layer"]
            DocAgent["Document Processing Agent"]
            P1Agent["Pass 1: Skim Agent"]
            P2Agent["Pass 2: Core Agent"]
            P3Agent["Pass 3: Deep Dive Agent"]
            CritAgent["Critique (Reviewer) Agent"]
            ExpAgent["Explain (Multi-Level) Agent"]
            CitAgent["Citation Network Agent"]
            GapAgent["Research Gap Agent"]
        end

        subgraph Utilities ["Tooling & SDKs"]
            Docling["Docling Structurer"]
            MuPDF["PyMuPDF Visual Extractor"]
            SemScholar["Semantic Scholar API Client"]
            LLM["LLM Provider Factory"]
        end
    end

    UploadZone -->|POST /upload| API
    API -->|Async Task| Graph
    Graph -->|Orchestrates| Agents
    DocAgent -->|Extracts Text/Layout| Docling
    DocAgent -->|Extracts Figures/Tables| MuPDF
    P1Agent & P2Agent & P3Agent -->|Dual Provider| LLM
    CitAgent -->|Lookup Network| SemScholar
    API -->|Query Embeddings| VectorDB
    Dashboard -->|GET /papers/{id}| API
    ChatUI -->|POST /chat| API
    Library -->|POST /gap-analysis| API
```

---

## 2. Technical Stack

| Layer | Component | Technologies Used | Key Purpose |
|---|---|---|---|
| **Frontend** | Application Framework | **Next.js 16 (App Router)** | Rapid client routing, React Server Components, Turbopack builds |
| | Interface Styling | **Vanilla CSS** (Variables & Tokens) | Premium dark-mode-first glassmorphism, responsive flex layouts |
| | Visual Graphics | **HTML5 Inline SVG** | Custom radial force-directed node-link citation graph rendering |
| **Backend** | API Engine | **FastAPI** & **Uvicorn** | Async path routing, request validation, background task queueing |
| | Multi-Agent Loop | **LangGraph** (StateGraph) | Cyclic execution state, agent step boundaries, relevance routing |
| | LLM Drivers | **LangChain** suite (`google-genai` & `openai`) | Standardized prompt messaging, JSON output structuring |
| | PDF Structural Parser | **Docling** (IBM) | Section boundaries detection, structural layout hierarchy |
| | PDF Visual Extractor | **PyMuPDF** (`fitz`) | Table extraction, page coordinates, image base64 rendering |
| | Vector Database | **ChromaDB** | Vector indexing of text chunks for contextual retrieval (RAG) |

---

## 3. Stateful Agent Specifications

The core orchestration workflow (`backend/app/agents/orchestrator.py`) handles state parameters within a `TypedDict` containing paper document states, relevance ratings, and processing logs. 

### 📄 Agent 1: Document Processing Agent
- **Logic**: Slices documents using Docling into semantic sections (Abstract, Introduction, Methods, Results, Discussion, Conclusion). Extracted figures and tables are stored locally.
- **Output**: `StructuredPaper` schema.

### 👁️ Agent 2: Pass 1 — Skim Agent
- **Logic**: Inspects Abstract, Introduction, and Conclusion. Resolves the main problem, core contribution, and assigns a Relevance Score (0-100). If the score is below 40, the orchestrator routes to exit (avoiding wasted API costs).
- **Output**: `Pass1Output` schema.

### 🔍 Agent 3: Pass 2 — Core Agent
- **Logic**: Deep results inspection. Feeds visual tables and figure details to Gemini Vision / GPT-4o to write annotated captions, identify key metrics, and benchmark the best approach.
- **Output**: `Pass2Output` schema.

### 🔬 Agent 4: Pass 3 — Deep Dive Agent (On-Demand)
- **Logic**: Reconstructs experimental protocols, algorithms, and mathematical derivations from the Methods section.
- **Output**: `Pass3Output` schema (including an actionable `replication_guide`).

### ⚖️ Agent 5: Critique Agent (On-Demand)
- **Logic**: Peer review simulator. Assesses sample size validity, survivorship/selection biases, and statistical rigor to assign a **Trust Score** and **Reproducibility Rating**.
- **Output**: `CritiqueOutput` schema.

### 💡 Agent 6: Explain Agent (On-Demand)
- **Logic**: Tailors explanations to 6 different comprehension audiences (ELI5, High School, Undergrad, Master's, PhD, Industry) using targeted analogies and decoded concept lists.
- **Output**: `ExplainOutput` schema.

### 🔗 Agent 7: Citation Agent (On-Demand)
- **Logic**: Resolves DOI/arXiv IDs via Semantic Scholar, maps incoming/outgoing citation lines, and recommends a suggested reading order list.
- **Output**: `CitationOutput` schema.

### 🕳️ Agent 8: Research Gap Agent (On-Demand)
- **Logic**: Cross-paper literature analyzer. Takes multiple paper summaries from your library, comparing them to extract common themes, emerging trends, literature contradictions, and unaddressed research opportunities.
- **Output**: `GapOutput` schema.

---

## 4. API Endpoints Contract

### Paper Management
- `POST /api/papers/upload`: Form-data upload for local PDF files.
- `POST /api/papers/upload-url`: Process direct PDF links or arXiv urls.
- `GET /api/papers/`: Fetch lightweight summaries of all papers in library.
- `GET /api/papers/{id}`: Fetch detailed paper metadata, structural sections, and completed agent outcomes (e.g., skim, core, deep dive, critique, citations, and literature gaps).
- `DELETE /api/papers/{id}`: Delete metadata, PDF documents, and Chroma database collections.
- `GET /api/papers/{id}/figures/{figure_id}`: Stream base64 visual figure images.

### Agent Actions & Chat
- `POST /api/papers/{id}/analyze`: Trigger an on-demand agent run (e.g., Pass-3, Critique, Explain, Citations).
- `GET /api/papers/{id}/status`: Polling endpoint for background agent workflow progress.
- `POST /api/papers/{id}/chat`: RAG-grounded REST endpoint providing context-aware answers alongside list of source sections.
- `POST /api/papers/gap-analysis`: Cross-paper comparison trigger for multiple document IDs.

---

## 5. UI Layout Components

The frontend application (`frontend/src/`) features a responsive dashboard layout:

- **Library Hub (`/library`)**: Displaying paper cards with active relevance ratings, delete triggers, and multi-selection checkboxes. A floating action bar lets users run Gap Analysis across selected papers and view findings in a unified dashboard overlay.
- **Timeline Indicator (`PassTimeline.js`)**: Visualizes progress across the three reading passes with glowing keyframe animations indicating active backend processes.
- ** multimodality Visualizer (`Pass2View.js` & `FigureImage.js`)**: Displays figure galleries with LLM annotations (insights, trends, and takeaways). The sub-component dynamically loads binary image blobs from backend endpoints.
- **Explanation Selector (`ExplainSlider.js`)**: complexity control letting users trigger customized conceptual simplifications.
- **Radial Citation Map (`CitationView.js`)**: Custom inline SVG rendering references (cites) and citations (cited by) as coordinate-bound circles mapped around a central core node. Selection triggers a sidebar inspector showing external links and abstracts.
- **Ask-The-Paper Chat (`ChatInterface.js`)**: Grounded messaging interface displaying citation tags indicating where text chunks were extracted from.
