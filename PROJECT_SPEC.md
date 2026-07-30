# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 1 — Executive Summary, Vision & Product Goals

## Project Name

**Research Lens 2.0**

**Tagline**

*"The AI Research Companion That Learns With You."*

---

# Executive Summary

Research Lens is an AI-powered research assistant designed to transform how researchers, students, engineers, and professionals consume scientific literature.

Unlike traditional research assistants that simply retrieve information from uploaded documents, Research Lens builds a **persistent, evolving understanding of both the research corpus and the individual researcher**.

The system combines:

* Multi-agent reasoning
* Long-term memory
* Personalized learning
* Knowledge graphs
* Research automation

into one unified platform.

The defining innovation is the integration of **Cognee** as the application's **persistent memory engine**.

Rather than functioning as another vector database, Cognee becomes the system's long-term memory, enabling Research Lens to remember what the user has read, what they have learned, which concepts they understand, what they struggle with, how their knowledge evolves over time, and how different papers relate to one another.

The result is an AI companion that improves with every interaction instead of starting from scratch every session.

---

# Problem Statement

Modern researchers face several challenges:

* Reading hundreds of papers every year.
* Forgetting previously learned concepts.
* Re-reading the same background material repeatedly.
* Losing valuable notes across sessions.
* Difficulty connecting ideas across multiple papers.
* No personalized explanation based on prior knowledge.
* Limited awareness of emerging research trends.
* Poor visibility into personal learning progress.

Existing AI assistants generally provide **session-based assistance**.

They retrieve relevant chunks from documents but lack persistent memory.

As a result:

* every conversation begins from zero,
* explanations are generic,
* learning history is ignored,
* and the assistant cannot evolve alongside the researcher.

---

# Vision

Research Lens should function as an **AI-powered research partner** rather than a chatbot.

Instead of merely answering questions, it should:

* understand what the researcher already knows,
* remember every paper they have read,
* remember concepts they have learned,
* identify concepts they repeatedly struggle with,
* personalize explanations,
* recommend future reading,
* identify research opportunities,
* build a continuously evolving knowledge graph,
* and become more useful every day.

The system should feel like working with an experienced research mentor who has perfect memory.

---

# Core Philosophy

Most research assistants are **document-centric**.

Research Lens is **researcher-centric**.

The application should optimize for long-term knowledge growth rather than one-time question answering.

Every interaction contributes to a growing memory.

Examples include:

* uploading papers,
* asking questions,
* highlighting text,
* bookmarking sections,
* writing notes,
* requesting explanations,
* clicking unfamiliar concepts,
* reviewing old concepts,
* comparing papers,
* conducting literature reviews,
* generating summaries.

Each interaction strengthens the user's personalized research memory.

---

# Target Users

## Undergraduate Students

Need intuitive explanations.

Want guided reading.

Need help understanding terminology.

Require concept reinforcement.

---

## Graduate Students

Read dozens of papers weekly.

Need literature reviews.

Need research gap identification.

Need personalized recommendations.

---

## PhD Researchers

Track emerging research.

Connect ideas across papers.

Generate hypotheses.

Organize research notes.

Maintain long-term knowledge.

---

## Machine Learning Engineers

Read implementation papers.

Understand architectures quickly.

Retrieve equations.

Recall datasets.

Compare methods.

Generate implementation plans.

---

## Industry Researchers

Track trends.

Review state-of-the-art methods.

Monitor research evolution.

Understand competing techniques.

---

# Key Product Goals

## Goal 1

Reduce research reading time by more than 60%.

---

## Goal 2

Eliminate repetitive explanations.

The assistant should never explain concepts the user already understands unless requested.

---

## Goal 3

Create persistent research memory.

Every valuable interaction becomes part of long-term memory.

---

## Goal 4

Build a personalized knowledge graph.

The graph evolves as more papers are read.

---

## Goal 5

Continuously improve recommendations.

Recommendations should become smarter after every paper.

---

## Goal 6

Support long-term research projects.

Research Lens should remain useful for months or years.

---

## Goal 7

Act as a research mentor.

Rather than simply answering questions, the assistant should guide learning.

---

# Unique Selling Proposition

Research Lens is not simply:

* a PDF reader,
* a chatbot,
* a RAG application,
* a summarizer,
* or a literature review tool.

Instead, it is:

> **A persistent AI research companion that learns alongside its user.**

The system continuously builds a long-term understanding of:

* the researcher's interests,
* their knowledge,
* their learning history,
* their reading behavior,
* and the relationships among thousands of research concepts.

---

# Why Cognee

Cognee is the foundation that enables persistent memory.

Research Lens should use Cognee as the **memory operating system** of the application.

The system should leverage Cognee's native memory lifecycle rather than building a custom memory layer.

Whenever possible, use Cognee's supported capabilities instead of duplicating them.

The application should rely on Cognee to:

* remember knowledge,
* recall relevant memories,
* improve memory quality,
* remove obsolete memories,
* preserve relationships,
* maintain context across sessions.

---

# Memory-First Design Principle

Every feature must answer one question:

**"What should the system remember?"**

Examples:

Uploading a paper

→ remember the paper

Learning a concept

→ remember the concept

Writing a note

→ remember the note

Highlighting text

→ remember why it was important

Explaining a concept

→ remember that the user requested help

Marking "I understand"

→ strengthen confidence

Deleting a paper

→ forget associated memories

Correcting an explanation

→ improve future recall

Everything contributes to long-term learning.

---

# Product Differentiators

Research Lens combines:

* Multi-Agent AI
* Long-Term Memory
* Personalized Learning
* Knowledge Graphs
* Adaptive Explanations
* Research Analytics
* Literature Review Assistance
* Citation Intelligence
* Learning Progress Tracking
* Research Recommendations

into a single integrated experience.

No single component defines the product.

The value emerges from the interaction between reasoning (LangGraph) and memory (Cognee).

---

# Success Metrics

The project should be considered successful if it can demonstrate:

* Persistent memory across sessions.
* Personalized explanations using prior knowledge.
* Continuous knowledge graph growth.
* Automatic learning profile generation.
* Adaptive recommendations.
* Research gap detection across many papers.
* Intelligent literature review assistance.
* Concept mastery tracking.
* Memory improvement over time.
* Meaningful use of Cognee's complete memory lifecycle:

  * remember
  * recall
  * improve
  * forget

---

# Non-Goals

The application is **not** intended to:

* Replace academic search engines.
* Replace citation managers.
* Replace IDEs.
* Generate fake research.
* Hallucinate unsupported scientific claims.
* Store unnecessary personal information.

Instead, the focus is on helping users **understand, organize, remember, and build upon scientific knowledge**.

---

# Guiding Engineering Principles

Throughout development, prioritize:

* correctness over speed,
* explainability over black-box outputs,
* memory-aware behavior over stateless responses,
* modular architecture,
* production-ready code,
* extensibility,
* and seamless integration with Cognee's evolving APIs.

If uncertainty arises regarding Cognee functionality, consult the latest official documentation and repository before implementing or assuming any API behavior.

This specification assumes Cognee is the authoritative source for long-term memory management and should remain the central memory layer throughout the application.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 2 — System Architecture & Technical Design

---

# 2.1 System Overview

Research Lens is built around one central idea:

> **Reason with LangGraph. Remember with Cognee. Retrieve with RAG.**

Every component has a single responsibility.

Instead of allowing every agent to maintain its own memory, all persistent knowledge flows through Cognee.

This keeps the system modular while allowing every agent to benefit from shared long-term memory.

---

# High Level Architecture

```text
                        ┌─────────────────────────────┐
                        │        Next.js 16 UI        │
                        │                             │
                        │ Dashboard                  │
                        │ Paper Reader               │
                        │ Research Mentor            │
                        │ Knowledge Graph            │
                        │ Chat                       │
                        │ Timeline                   │
                        │ Analytics                 │
                        └──────────────┬──────────────┘
                                       │
                              REST / WebSocket
                                       │
                        ┌──────────────▼──────────────┐
                        │         FastAPI API         │
                        │ Authentication             │
                        │ Upload Service             │
                        │ Background Tasks           │
                        │ Streaming                  │
                        └──────────────┬──────────────┘
                                       │
                        ┌──────────────▼──────────────┐
                        │     LangGraph Workflow      │
                        │ State Management            │
                        │ Agent Routing               │
                        └──────────────┬──────────────┘
                                       │
      ┌────────────────────────────────────────────────────────────┐
      │                        AI Agent Layer                       │
      │                                                            │
      │ Document Agent                                              │
      │ Pass 1 Agent                                                │
      │ Pass 2 Agent                                                │
      │ Pass 3 Agent                                                │
      │ Critique Agent                                              │
      │ Citation Agent                                              │
      │ Explain Agent                                               │
      │ Research Gap Agent                                          │
      │ Recommendation Agent                                        │
      │ Mentor Agent                                                │
      │ Reflection Agent                                            │
      └────────────────────────────────────────────────────────────┘
                                       │
                        ┌──────────────▼──────────────┐
                        │      Memory Manager         │
                        └──────────────┬──────────────┘
                                       │
              ┌────────────────────────┴─────────────────────────┐
              │                                                  │
      ┌───────▼────────┐                              ┌──────────▼──────────┐
      │     Cognee     │                              │      ChromaDB       │
      │ Long-Term Brain│                              │ Vector Retrieval    │
      └────────────────┘                              └─────────────────────┘
```

---

# Core Philosophy

Every request passes through five stages.

```text
User Request

↓

Reason

↓

Recall

↓

Think

↓

Remember
```

Meaning:

1. Understand user request.
2. Recall previous memories.
3. Run appropriate agents.
4. Produce answer.
5. Store useful new knowledge.

Memory is not optional.

It is part of every workflow.

---

# Responsibilities

## Frontend

Responsible for presentation only.

Never performs AI reasoning.

Responsibilities

* Upload PDFs
* Read papers
* Highlight text
* Display chat
* Render graphs
* Render figures
* Display analytics
* Timeline
* Dashboard
* Concept cards

---

## FastAPI

Responsible for orchestration.

Responsibilities

* Upload handling
* Authentication
* API validation
* Background jobs
* Streaming responses
* File management
* Agent execution

---

## LangGraph

Responsible for reasoning.

Responsibilities

* Decide which agents run
* Maintain workflow state
* Retry failed nodes
* Route execution
* Merge outputs
* Handle conditional execution

LangGraph should never permanently store knowledge.

---

## Cognee

Responsible for memory.

Cognee should remember

* papers
* concepts
* notes
* questions
* explanations
* research interests
* learning progress
* research sessions
* bookmarks
* highlights
* feedback
* user preferences
* relationships

Cognee becomes the application's brain.

---

## Chroma

Responsible only for semantic retrieval.

Examples

Retrieve

* paper chunks
* relevant paragraphs
* equations
* nearby context

It should never replace Cognee.

---

# Memory Flow

Every interaction follows this lifecycle.

```text
User Uploads Paper

↓

Document Agent

↓

Structured Paper

↓

remember()

↓

Paper Memory

↓

Embedding

↓

Chroma

↓

Future Recall
```

---

Example

User asks

"What is GraphRAG?"

Workflow

```text
Question

↓

recall()

↓

Retrieve previous learning

↓

Retrieve relevant paper chunks

↓

Explain Agent

↓

Response

↓

remember(question)

↓

remember(explanation)

↓

improve()
```

Every interaction improves future interactions.

---

# Separation of Concerns

Reasoning Layer

* LangGraph

Memory Layer

* Cognee

Retrieval Layer

* Chroma

Document Layer

* Docling
* PyMuPDF

Presentation Layer

* Next.js

API Layer

* FastAPI

Keeping these concerns isolated makes the system maintainable and scalable.

---

# Memory Decision Layer

Introduce a dedicated Memory Manager between LangGraph and Cognee.

Agents never call Cognee directly.

Instead

```text
Agent

↓

Memory Manager

↓

Cognee
```

Advantages

* Centralized logic
* Easier testing
* Easier upgrades
* Easier API changes
* Cleaner codebase

---

# Memory Manager Responsibilities

The Memory Manager decides

Should this interaction be remembered?

Should it update an existing memory?

Should it improve an existing memory?

Should it be forgotten?

Should similar memories be recalled first?

The agents simply request memory operations.

---

# Knowledge Types

Research Lens stores several categories of knowledge.

---

## Paper Memory

Stores

* title
* authors
* abstract
* summary
* methodology
* datasets
* figures
* tables
* future work
* limitations
* keywords

---

## Concept Memory

Stores

Transformer

Attention

LoRA

MoE

GraphRAG

Bayesian Optimization

Each concept maintains

* confidence
* first learned
* last reviewed
* related papers
* related concepts

---

## User Memory

Stores

Research interests

Preferred explanation level

Favorite domains

Reading habits

Learning preferences

---

## Session Memory

Stores

Current conversation

Temporary context

Active paper

Current research task

These may later be promoted into permanent memory.

---

## Research Memory

Stores

Open questions

Research ideas

Hypotheses

Notes

Bookmarks

Highlights

Writing drafts

---

# Long-Term Knowledge Graph

Instead of isolated memories

Cognee gradually builds

```text
Paper

↓

Concepts

↓

Methods

↓

Datasets

↓

Authors

↓

Research Fields

↓

Relationships
```

Eventually becoming

```text
Transformer

│

├── Attention

├── BERT

├── GPT

├── ViT

├── GraphRAG

├── LoRA

├── MoE
```

This graph powers recommendations and adaptive explanations.

---

# Agent Communication

Agents should never directly communicate.

Instead

```text
Agent

↓

LangGraph State

↓

Next Agent
```

Shared state contains

Current paper

Current task

Memory references

Retrieved context

Previous outputs

Confidence scores

Execution logs

This keeps workflows deterministic and traceable.

---

# Event-Driven Architecture

Every user action emits an event.

Examples

PaperUploaded

ConceptClicked

ExplanationRequested

HighlightCreated

NoteAdded

QuestionAsked

PaperDeleted

ConceptMastered

ReviewCompleted

MemoryImproved

ReflectionCompleted

These events feed both analytics and memory updates.

---

# Background Workers

Some tasks should never block the UI.

Run asynchronously

Paper indexing

Knowledge graph updates

Memory consolidation

Reflection

Recommendation generation

Gap analysis

Citation expansion

Analytics updates

Timeline updates

This keeps the interface responsive.

---

# Scalability Principles

The architecture should support

Thousands of papers

Millions of memories

Thousands of concepts

Long-term research projects

Multiple concurrent users

Future multi-modal inputs

Future code repositories

Future notebooks

Future video lectures

Future datasets

Without architectural changes.

---

# Engineering Principles

Every module should satisfy

Single Responsibility Principle

Loose coupling

High cohesion

Dependency injection

Strong typing

Async-first design

Production logging

Observability

Retry handling

Graceful failures

Comprehensive testing

---

# Future Expansion

The architecture should make it easy to add

GitHub repository ingestion

YouTube lecture ingestion

Conference video summarization

Podcast learning

Notebook memory

ArXiv monitoring

Collaborative research workspaces

Research teams

Institutional knowledge bases

without redesigning the core system.

---

# Architecture Summary

The final system is composed of five cooperating layers:

1. **Presentation Layer (Next.js)** — delivers a rich, interactive research experience.
2. **Reasoning Layer (LangGraph)** — orchestrates intelligent multi-agent workflows.
3. **Memory Layer (Cognee)** — stores, recalls, improves, and forgets long-term knowledge.
4. **Retrieval Layer (ChromaDB)** — provides efficient semantic search over paper content.
5. **Document Intelligence Layer (Docling + PyMuPDF)** — extracts structured text, figures, tables, and metadata from research papers.

This separation ensures that Research Lens remains modular, scalable, and centered around persistent, evolving researcher memory.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 3 — Production Architecture, Folder Structure & Project Organization

---

# 3.1 Architecture Philosophy

Research Lens should be designed as a **production-ready AI platform**, not as a hackathon prototype.

Every module should have a single responsibility.

The architecture should remain maintainable as the project grows to support:

* thousands of papers
* millions of memories
* multiple users
* collaborative workspaces
* additional AI agents
* new memory providers
* future multimodal research

The project should follow a clean layered architecture.

---

# High Level Layers

```text
Presentation Layer
        │
Application Layer
        │
Agent Layer
        │
Memory Layer
        │
Retrieval Layer
        │
Persistence Layer
```

Every layer communicates only with the layer directly beneath it.

---

# Complete Repository Structure

```text
research-lens/

│
├── frontend/
│
├── backend/
│
├── shared/
│
├── docs/
│
├── docker/
│
├── scripts/
│
├── tests/
│
├── .github/
│
├── docker-compose.yml
│
├── README.md
│
└── .env.example
```

---

# Frontend Structure

```text
frontend/

src/

app/

components/

features/

hooks/

services/

stores/

types/

styles/

utils/

assets/

providers/

config/

constants/

middleware/

public/
```

---

# App Directory

```text
app/

layout.tsx

page.tsx

library/

reader/

chat/

dashboard/

mentor/

knowledge/

timeline/

analytics/

settings/

profile/
```

Each page represents one feature domain.

---

# Components

```text
components/

ui/

layout/

cards/

buttons/

dialogs/

inputs/

charts/

graphs/

animations/

navigation/
```

Reusable components only.

No business logic.

---

# Feature Modules

```text
features/

upload/

reader/

chat/

papers/

concepts/

knowledge/

mentor/

timeline/

analytics/

recommendations/

memory/
```

Each feature owns:

* components
* hooks
* API calls
* state

---

# Hooks

```text
hooks/

usePaper()

useMemory()

useKnowledgeGraph()

useTimeline()

useMentor()

useChat()

useUpload()

useRecommendations()
```

---

# Services

```text
services/

api.ts

paper.service.ts

memory.service.ts

mentor.service.ts

analytics.service.ts

chat.service.ts
```

Frontend services only call FastAPI.

No AI logic.

---

# State Management

```text
stores/

paperStore

memoryStore

chatStore

dashboardStore

userStore

timelineStore
```

---

# Types

```text
types/

paper.ts

memory.ts

concept.ts

citation.ts

graph.ts

chat.ts

timeline.ts

analytics.ts
```

Strong typing everywhere.

---

# Backend Structure

```text
backend/

app/

agents/

memory/

services/

repositories/

routers/

schemas/

models/

database/

utils/

core/

workers/

prompts/

tools/

events/

tests/
```

---

# Backend App

```text
app/

main.py

config.py

dependencies.py

logging.py

exceptions.py
```

Application entry.

---

# Routers

```text
routers/

papers.py

chat.py

memory.py

mentor.py

analytics.py

knowledge.py

timeline.py

recommendations.py

users.py
```

Every feature owns its routes.

---

# Services

Business logic lives here.

```text
services/

paper_service.py

chat_service.py

memory_service.py

mentor_service.py

graph_service.py

analytics_service.py

recommendation_service.py
```

No route should contain business logic.

---

# Repositories

Responsible only for persistence.

```text
repositories/

paper_repository.py

memory_repository.py

graph_repository.py

user_repository.py
```

---

# Database Layer

```text
database/

postgres.py

chroma.py

migrations/

seed.py
```

---

# AI Layer

```text
agents/

document/

pass1/

pass2/

pass3/

critique/

explain/

citation/

gap/

mentor/

recommendation/

reflection/
```

Each folder contains

```text
agent.py

prompt.py

schema.py

tools.py
```

---

# LangGraph

```text
agents/

orchestrator/

graph.py

nodes.py

edges.py

state.py

routing.py

validators.py
```

Graph logic should remain isolated.

---

# Memory Layer

This is the heart of the application.

```text
memory/

manager.py

cognee_client.py

memory_events.py

reflection.py

ontology.py

session_memory.py

memory_models.py

memory_rules.py
```

---

# Memory Manager

The Memory Manager becomes the only component allowed to communicate with Cognee.

Every AI agent communicates with the Memory Manager instead of calling Cognee directly.

Example

```text
Explain Agent

↓

Memory Manager

↓

Cognee

↓

Memory Manager

↓

Explain Agent
```

Advantages

* centralized memory rules
* easier testing
* future memory providers
* cleaner architecture

---

# Memory Manager Responsibilities

It decides

Should this be remembered?

Should existing memory be updated?

Should memory be forgotten?

Should related memories be recalled?

Should memories be merged?

Agents never make these decisions.

---

# Memory Operations

The manager exposes methods similar to:

```text
rememberPaper()

rememberConcept()

rememberQuestion()

rememberConversation()

rememberResearchNote()

rememberHighlight()

rememberBookmark()

rememberExplanation()

rememberPreference()

recallContext()

recallKnowledge()

recallResearch()

improveKnowledge()

forgetPaper()

forgetConcept()

forgetSession()
```

Internally these delegate to Cognee's supported APIs rather than reimplementing memory functionality.

---

# Background Workers

```text
workers/

reflection_worker.py

recommendation_worker.py

graph_worker.py

analytics_worker.py

timeline_worker.py

cleanup_worker.py
```

---

# Prompt Library

```text
prompts/

document.txt

pass1.txt

pass2.txt

pass3.txt

explain.txt

critique.txt

mentor.txt

recommendation.txt

reflection.txt
```

Version controlled.

---

# Tools

```text
tools/

semantic_scholar.py

arxiv.py

crossref.py

docling.py

mupdf.py

calculator.py
```

Each tool has

* input schema
* output schema
* error handling

---

# Events

Everything emits events.

```text
events/

paper_uploaded.py

concept_clicked.py

memory_created.py

memory_improved.py

paper_deleted.py

question_asked.py

note_created.py

highlight_created.py
```

---

# Shared Package

```text
shared/

schemas/

constants/

types/

enums/

interfaces/
```

Shared by frontend and backend.

---

# Documentation

```text
docs/

architecture.md

api.md

memory.md

agents.md

deployment.md

database.md

contributing.md
```

---

# Tests

```text
tests/

unit/

integration/

api/

agents/

memory/

frontend/

e2e/
```

Every service should be testable independently.

---

# Environment Variables

```text
OPENAI_API_KEY

GEMINI_API_KEY

COGNEE_API_KEY (if required)

DATABASE_URL

CHROMA_URL

POSTGRES_URL

SEMANTIC_SCHOLAR_KEY

ARXIV_ENDPOINT

LOG_LEVEL
```

---

# Logging

Structured logging.

Every request receives

Request ID

User ID

Paper ID

Session ID

Memory ID

Agent ID

Execution Time

Token Usage

Memory Operations

---

# Configuration

Separate

Development

Testing

Production

Configurations.

No hardcoded values.

---

# Dependency Injection

Services should receive dependencies.

Example

```text
Chat Service

↓

Memory Manager

↓

Cognee Client

↓

Cognee
```

Avoid global singletons where possible.

---

# Docker

Containers

```text
frontend

backend

postgres

chroma

redis

worker

nginx
```

---

# CI/CD

GitHub Actions

Run

Lint

Tests

Type checking

Formatting

Docker build

Security scan

Deployment

---

# Coding Standards

Use

Python

* Ruff
* Black
* mypy

TypeScript

* ESLint
* Prettier
* Strict TypeScript

Every public function should include type annotations and documentation.

---

# Error Handling

Never expose raw exceptions.

Return structured API errors.

Retry transient failures for external AI providers.

Log all memory operations for debugging and observability.

---

# Security

Validate uploaded files.

Sanitize inputs.

Rate limit AI endpoints.

Protect API keys.

Separate user memories.

Implement authentication before multi-user deployment.

---

# Extensibility

The architecture should make it straightforward to add:

* new AI agents
* new document formats
* additional LLM providers
* alternative memory backends
* collaborative workspaces
* browser extension
* VS Code extension
* mobile application

without restructuring the core system.

---

# Summary

This organization keeps the codebase modular, scalable, and maintainable while enforcing a clear separation of responsibilities:

* **Next.js** handles presentation.
* **FastAPI** exposes APIs and coordinates requests.
* **LangGraph** orchestrates reasoning.
* **Cognee** provides persistent long-term memory.
* **ChromaDB** powers semantic retrieval.
* **Docling** and **PyMuPDF** extract structured document content.

Every feature in the application should build on this foundation, ensuring that memory, reasoning, and retrieval remain cleanly separated as the platform evolves.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 4 — AI Agents, LangGraph Workflow & Cognee Memory Lifecycle

---

# 4.1 AI Philosophy

Research Lens is **not** a single chatbot.

It is a **team of specialized AI agents** coordinated by **LangGraph**, with **Cognee acting as the shared long-term memory**.

Each agent has one responsibility.

Agents **do not remember anything themselves**.

Instead, every agent interacts with the **Memory Manager**, which delegates persistent memory operations to Cognee.

---

# AI Execution Pipeline

```text
                    User Request
                          │
                          ▼
                 Intent Detection Node
                          │
         ┌────────────────┼────────────────┐
         │                │                │
         ▼                ▼                ▼
   Paper Upload      Chat Request     Dashboard
         │                │                │
         └────────────────┼────────────────┘
                          ▼
                 LangGraph Orchestrator
                          │
       ┌────────────────────────────────────┐
       │        Memory Manager              │
       │      (Cognee Interface)            │
       └────────────────────────────────────┘
                          │
         recall() before every reasoning step
                          │
         ▼
 Appropriate Agent Executes
         │
 remember()/improve()
         │
         ▼
 Response Returned
```

---

# Rule for Every Agent

Every agent follows the same lifecycle.

```text
Receive Task

↓

Recall Relevant Memory

↓

Reason

↓

Generate Output

↓

Remember Important Knowledge

↓

Improve Existing Memories

↓

Return Response
```

No agent should permanently store information outside Cognee.

---

# Agent Communication

Agents communicate only through:

* LangGraph State
* Memory Manager
* Structured Outputs

Never by directly calling one another.

---

# Shared Agent State

Every node receives a shared state containing:

* Current paper
* User profile
* Session context
* Retrieved memories
* Relevant paper chunks
* Previous agent outputs
* Confidence scores
* Execution history

---

# Agent 1 — Intent Router

## Responsibility

Determine what the user wants.

Examples

* Upload paper
* Ask question
* Compare papers
* Explain concept
* Generate literature review
* Open Research Mentor
* Build citation graph
* Perform gap analysis
* Review forgotten concepts

---

## Inputs

* User request
* Current page
* Active paper
* Session

---

## Memory

Before routing

```text
recall()

recent tasks

recent paper

recent concepts

active research project
```

---

## Outputs

Selected workflow.

---

# Agent 2 — Document Processing Agent

## Responsibility

Convert uploaded PDF into structured knowledge.

Uses

* Docling
* PyMuPDF

Extracts

* Title
* Abstract
* Sections
* Figures
* Tables
* References
* Equations
* Captions
* Metadata

---

## Memory

After processing

```text
remember()

Paper

Authors

Keywords

Research Area

Methods

Datasets

Future Work

Limitations
```

---

## Output

StructuredPaper

---

# Agent 3 — Pass 1 (Skim Agent)

Purpose

Quickly determine relevance.

Reads

* Abstract
* Introduction
* Conclusion

Produces

* Problem Statement
* Contributions
* Relevance Score
* Reading Recommendation

---

## Memory

Recall

Previous papers.

Previously learned concepts.

Current research interests.

---

Remember

Reading relevance.

Topic.

Research field.

Difficulty.

---

# Agent 4 — Pass 2 (Core Analysis Agent)

Reads

Results

Figures

Tables

Experiments

Benchmarks

Produces

* Key findings
* Metrics
* Figure explanations
* Table explanations
* Performance comparison

---

Recall

Related papers.

Previous benchmarks.

Known datasets.

---

Remember

Important experimental insights.

Datasets.

Metrics.

Novel findings.

---

# Agent 5 — Pass 3 (Deep Dive Agent)

Reads

Methods

Algorithms

Mathematics

Architecture

Pseudo-code

Produces

Implementation guide.

Replication guide.

Algorithm explanation.

Complexity analysis.

---

Recall

Known algorithms.

Known mathematical concepts.

Previously explained methods.

---

Remember

Algorithms.

Equations.

Implementation notes.

---

# Agent 6 — Concept Learning Agent ⭐

One of the core innovations.

Whenever user clicks

Transformer

Cross Attention

GraphRAG

LoRA

Diffusion

Rotary Embeddings

etc.

This agent activates.

---

It generates

Definition

ELI5

Student Explanation

Research Explanation

Industry Explanation

Analogy

Visual Description

Related Concepts

Common Mistakes

Code Example

Further Reading

---

User Buttons

✓ I Understand

❓ Explain Again

📖 Show Example

🧮 Show Math

💻 Show Code

🎥 Visual Explanation

---

If user clicks

"I Understand"

Memory Manager

```python
remember()

Concept Learned

Confidence +10%

Timestamp

Paper Source

Difficulty
```

---

If user clicks

"Explain Again"

Memory Manager

```python
remember()

Concept Difficult

Needs Reinforcement
```

---

This allows personalized learning.

---

# Agent 7 — Explain Agent

Unlike ordinary explainers

It first recalls

Known concepts.

Learning history.

Research level.

Preferred explanation style.

---

Example

Instead of

"What is LoRA?"

Response

"Since you already understand matrix multiplication and transformers..."

---

Memory

Remember

Explanation delivered.

Difficulty.

Success.

---

# Agent 8 — Critique Agent

Acts as a peer reviewer.

Evaluates

Bias

Sample size

Statistics

Methodology

Reproducibility

Threats

Weaknesses

Produces

Trust Score

Reproducibility Score

Strengths

Weaknesses

Reviewer comments

---

Memory

Remember

Critique.

Trust score.

Paper quality.

---

# Agent 9 — Citation Intelligence Agent

Uses

Semantic Scholar

CrossRef

arXiv

Builds

Citation graph.

Influence graph.

Suggested reading order.

Key papers.

Seminal works.

---

Memory

Remember

Citation relationships.

Influential authors.

Related work.

---

# Agent 10 — Research Gap Agent

Compares

Current paper

*

All relevant papers recalled from Cognee

Finds

Research gaps.

Contradictions.

Open questions.

Future opportunities.

---

This agent should never compare only uploaded papers.

It should leverage long-term memory.

---

# Agent 11 — Research Mentor ⭐

Acts like a PhD supervisor.

Questions

"What should I read next?"

"What topic am I weakest at?"

"What concepts have I mastered?"

"What should I revise?"

"What topics interest me most?"

---

Recall

Entire learning history.

Concept confidence.

Reading timeline.

Research interests.

---

Produces

Personalized roadmap.

---

# Agent 12 — Recommendation Agent

Recommends

Papers

Repositories

Datasets

Authors

Courses

Videos

Books

Based on

Cognee memories.

Not popularity.

---

# Agent 13 — Literature Review Agent

Produces

Background.

Related Work.

Method Comparison.

Research Trends.

Research Timeline.

Uses

Recall()

instead of only RAG.

---

# Agent 14 — Reflection Agent ⭐⭐⭐

Runs in background.

Most hackathon projects stop at remember().

This project improves memory.

Tasks

Merge duplicate concepts.

Merge duplicate notes.

Increase confidence.

Detect contradictions.

Detect stale memories.

Connect isolated concepts.

Build stronger graph relationships.

Call

improve()

---

Example

User learned

Transformer

Attention

BERT

GPT

Reflection Agent

Creates

Higher-level memory

"Large Language Models"

---

# Agent 15 — Forget Agent

Runs when

Paper deleted.

Concept removed.

Memory reset.

Incorrect information.

Calls

forget()

Removes

Paper memories.

Concept memories.

Relationships.

Derived knowledge.

---

# Agent 16 — Conversation Memory Agent

Observes chat.

Stores

Interesting questions.

Research interests.

Preferred explanation style.

Favorite domains.

Writing preferences.

Only promotes valuable knowledge.

Not every message.

---

# Agent 17 — Research Analytics Agent

Builds

Learning statistics.

Knowledge growth.

Reading streak.

Concept mastery.

Domain coverage.

Memory quality.

Dashboard metrics.

---

# Agent 18 — Knowledge Graph Agent

Maintains

Concept graph.

Paper graph.

Author graph.

Dataset graph.

Method graph.

Equation graph.

Updates after every upload.

---

# LangGraph Workflow

## Upload Flow

```text
Upload

↓

Intent Router

↓

Document Agent

↓

Memory Recall

↓

Pass 1

↓

Pass 2

↓

Pass 3

↓

Citation Agent

↓

Research Gap

↓

Reflection

↓

Remember

↓

Improve

↓

Dashboard Updated
```

---

# Chat Flow

```text
Question

↓

Intent Router

↓

Recall

↓

Retrieve Chunks

↓

Explain Agent

↓

Conversation Memory

↓

Remember

↓

Improve
```

---

# Concept Click Flow ⭐

```text
Click Concept

↓

Recall User Knowledge

↓

Concept Learning Agent

↓

User Reads

↓

"I Understand"

↓

remember()

↓

Confidence++

↓

Knowledge Graph Updated
```

---

# Reflection Flow

```text
Every Night

↓

Recall Recent Memories

↓

Merge Similar Concepts

↓

Remove Duplicates

↓

Improve Graph

↓

Improve()
```

---

# Memory Lifecycle Mapping

| Cognee Lifecycle | Used By                                                                                               |
| ---------------- | ----------------------------------------------------------------------------------------------------- |
| **remember()**   | Uploads, concept learning, explanations, notes, conversations, highlights, bookmarks, preferences     |
| **recall()**     | Every agent before reasoning, personalized explanations, mentor, recommendations, literature review   |
| **improve()**    | Reflection Agent, confidence updates, duplicate merging, graph enrichment, preference refinement      |
| **forget()**     | Paper deletion, concept removal, resetting learning history, removing obsolete or incorrect knowledge |

---

# Guiding Principle

The intelligence of Research Lens should not come from a larger language model alone.

It should emerge from the interaction between:

* **LangGraph**, which decides *how to think*,
* **Cognee**, which remembers *what has been learned*,
* **ChromaDB**, which retrieves *document evidence*,
* and the specialized agents, each focused on a single responsibility.

Together, these components create a research assistant that evolves with the user instead of behaving like a stateless chatbot.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 5 — Cognee Memory System & Long-Term Knowledge Architecture

---

# 5.1 Philosophy

The defining feature of Research Lens is **memory**.

Most AI applications are stateless.

Research Lens should never feel stateless.

Every paper, explanation, question, highlight, correction, and research insight should contribute to an evolving understanding of the researcher.

Cognee is not another storage layer.

Cognee is the **Long-Term Cognitive Memory** of the application.

LangGraph reasons.

Cognee remembers.

Chroma retrieves evidence.

---

# Core Principle

Every feature must answer

> **Should this become memory?**

If yes,

Memory Manager decides

* Remember
* Recall
* Improve
* Forget

using Cognee.

---

# Memory Architecture

```text
                 User Interaction
                        │
                        ▼
               Memory Decision Layer
                        │
        ┌───────────────┼────────────────┐
        │               │                │
 remember()         recall()        improve()
        │               │                │
        └───────────────┼────────────────┘
                        │
                     Cognee
                        │
        Knowledge Graph + Relationships
                        │
                 Future Reasoning
```

---

# Memory Categories

Research Lens maintains multiple memory domains.

Each domain represents a different kind of knowledge.

---

## 1. Paper Memory

Stores information extracted from papers.

Includes

* Title
* Authors
* Abstract
* Sections
* Figures
* Tables
* Equations
* Keywords
* Research field
* Datasets
* Methods
* Results
* Future Work
* Limitations

Example

```text
Paper

Attention Is All You Need

↓

Concepts

Transformer

Attention

Encoder

Decoder

↓

Datasets

WMT14

↓

Methods

Self Attention

↓

Future Work
```

---

## 2. Concept Memory

Every technical concept becomes an independent memory.

Examples

Transformer

GraphRAG

Bayesian Optimization

Cross Entropy

Diffusion Models

LoRA

Mixture of Experts

Rotary Embeddings

Each concept stores

* first learned
* last reviewed
* confidence
* difficulty
* explanation history
* related papers
* related concepts
* prerequisites

---

## 3. User Learning Memory

Tracks what the user has learned.

Stores

Concept

Learning Date

Learning Source

Confidence

Review Count

Mistakes

Mastery

Example

```text
Concept

Transformer

Status

Mastered

Confidence

92%

Learned From

Attention Is All You Need

Reviewed

8 times
```

---

## 4. Conversation Memory

Stores only valuable conversations.

Not every message.

Examples

Interesting research questions

User preferences

Research goals

Long discussions

Paper comparisons

Writing style

---

## 5. Research Interest Memory

Automatically inferred.

Examples

Large Language Models

GraphRAG

Agentic AI

Actuarial AI

Computer Vision

Time Series

This becomes the basis for recommendations.

---

## 6. Note Memory

Stores

Research notes

Bookmarks

Highlights

Annotations

Voice notes

Personal observations

Questions

---

## 7. Preference Memory

Examples

User prefers

ELI5 first

Then mathematics

Then implementation

Likes diagrams

Reads AI papers

Prefers code examples

Never ask user to configure these.

Infer automatically.

---

# Memory Relationships

Memories should never exist independently.

Cognee should connect them.

Example

```text
Transformer

│

├── Uses

│      Attention

│

├── Extended By

│      BERT

│

├── Extended By

│      GPT

│

├── Related To

│      LoRA

│

└── Appears In

15 papers
```

---

# Memory Lifecycle

Everything follows four stages.

---

## Stage 1

Remember

Examples

Upload paper

↓

remember()

---

User learns concept

↓

remember()

---

Highlight

↓

remember()

---

Bookmark

↓

remember()

---

Research note

↓

remember()

---

Conversation

↓

remember()

---

## Stage 2

Recall

Before every AI response

Memory Manager should ask

"What do we already know?"

Retrieve

Relevant papers

Known concepts

Research interests

Current project

Past conversations

Preferred explanation style

Recently viewed papers

Mastered concepts

Weak concepts

Then reasoning begins.

---

## Stage 3

Improve

Reflection agent continuously enriches memory.

Examples

Merge duplicate concepts.

Merge duplicate papers.

Connect isolated memories.

Increase confidence.

Detect stronger relationships.

Create higher-level concepts.

Example

Instead of

Transformer

BERT

GPT

ViT

Remaining independent

Cognee creates

Foundation Models

↓

Links

Transformer

↓

GPT

↓

BERT

↓

ViT

---

## Stage 4

Forget

Triggered by

Delete paper

Delete concept

Reset learning

Incorrect information

Expired notes

Forget should remove

Concept

Relationships

Derived knowledge

Dependent notes

---

# Memory Confidence

Every memory maintains a confidence score.

Example

```text
Concept

GraphRAG

Confidence

68%

Reason

Explained twice

Clicked 3 times

Reviewed once
```

Confidence increases when

User understands.

User applies concept.

Concept appears in multiple papers.

Confidence decreases when

Repeated explanation requests.

User marks confusion.

Long time since review.

---

# Memory Strength

Every memory has strength.

Factors

Frequency

Recency

Importance

Connections

Research relevance

User feedback

Highly connected memories become easier to recall.

---

# Memory Events

Every action generates an event.

Examples

PaperUploaded

ConceptClicked

ConceptMastered

HighlightCreated

BookmarkAdded

QuestionAsked

ExplanationGenerated

ReviewCompleted

PaperDeleted

MemoryImproved

ReflectionCompleted

These events update Cognee.

---

# Concept Learning Flow

One of the flagship features.

User clicks

GraphRAG

↓

Concept Agent

↓

Explanation

↓

Buttons

Understand

Explain Again

Show Example

Show Math

↓

User clicks

"I Understand"

↓

Memory Manager

↓

remember()

↓

Increase confidence

↓

Knowledge graph updated

↓

Recommendation engine updated

---

# Adaptive Explanations

Every explanation should begin with recall.

Instead of

"What is LoRA?"

AI asks

What does the user already know?

Cognee returns

Transformer

Matrix Multiplication

Attention

Linear Layers

Explanation becomes

"Since you already understand attention..."

Instead of generic explanations.

---

# Learning Profile

Automatically generated.

No onboarding questionnaire.

Example

```text
Knowledge

Machine Learning

██████████

Transformers

████████

GraphRAG

██████

Diffusion

██

Bayesian Optimization

█
```

Built entirely from memories.

---

# Research Timeline

Memory creates a learning history.

```text
January

Transformer

↓

February

Attention

↓

March

BERT

↓

April

GPT

↓

May

RAG

↓

June

GraphRAG
```

Useful for analytics and recommendations.

---

# Knowledge Graph

Memory continuously builds

People

Papers

Concepts

Methods

Datasets

Equations

Institutions

Research fields

Every node contains

Definition

Connections

Confidence

Timeline

Papers

Learning history

---

# Reflection Cycle

Runs periodically.

Workflow

```text
Recent Memories

↓

Recall

↓

Merge Similar Concepts

↓

Remove Duplicates

↓

Strengthen Links

↓

Update Confidence

↓

improve()

↓

Save Better Graph
```

This keeps memory evolving instead of merely growing.

---

# Memory Retention

Research Lens should distinguish between:

### Short-Term Memory

Current session

Current paper

Current task

Temporary context

---

### Long-Term Memory

Mastered concepts

Research interests

Papers

Writing style

Learning history

Preferences

Only valuable information should be promoted into long-term memory.

---

# Personalization

Because Cognee remembers the user,

the system adapts automatically.

Examples

Research recommendations

Reading order

Explanation depth

Learning roadmap

Revision reminders

Paper difficulty

Writing suggestions

Mentor advice

No manual configuration required.

---

# Memory Analytics

Expose memory statistics in the dashboard.

Examples

Total Memories

Concept Memories

Paper Memories

Research Notes

Knowledge Graph Nodes

Knowledge Graph Relationships

Average Confidence

Weak Concepts

Strong Concepts

Recently Learned

Recently Forgotten

Reflection Improvements

Memory Growth Over Time

---

# Engineering Rules

1. Every persistent knowledge item flows through the Memory Manager.
2. Agents never write directly to Cognee.
3. Every reasoning task begins with a recall step.
4. Reflection regularly enriches and consolidates memories.
5. Forget operations remove related knowledge safely.
6. Avoid storing trivial or redundant information.
7. Preserve provenance wherever possible (e.g., which paper, note, or interaction created a memory).
8. Prefer Cognee's native APIs and ontology capabilities instead of reimplementing them.
9. Keep session memory separate from long-term memory until promotion criteria are met.
10. Every memory should be explainable, traceable, and linked to its origin.

---

# Summary

The Cognee Memory System transforms Research Lens from a document analysis tool into a **persistent AI research companion**.

Rather than remembering documents alone, the platform remembers:

* what the researcher has read,
* what they have learned,
* what they still struggle with,
* how their understanding evolves,
* and how ideas connect across time.

Memory becomes the foundation upon which every other feature—reasoning, recommendations, explanations, analytics, mentoring, and research planning—is built.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 6 — Frontend UX/UI Design & User Experience

---

# 6.1 Design Philosophy

Research Lens is not another PDF reader.

It should feel like a premium operating system for research.

The experience should combine the simplicity of Notion, the polish of Linear, the intelligence of ChatGPT, and the visual exploration of Obsidian—while remaining focused on helping users understand and remember research.

The interface should communicate that the application is learning alongside the user rather than simply answering isolated questions.

---

# Design Principles

Every screen should satisfy these principles:

* Minimal cognitive load
* Context-first interfaces
* AI should assist, not interrupt
* Memory should be visible
* Important actions should require one click
* Progressive disclosure for advanced features
* Responsive across desktop and tablet
* Keyboard-first navigation where appropriate

---

# Visual Identity

Theme:

Premium dark mode with glassmorphism.

Primary Accent

```
Emerald Green
```

Secondary Accent

```
Purple
```

Background

```
Deep Slate / Black
```

Cards

```
Blurred Glass
```

Animations

Smooth

Subtle

Physics-based

No excessive motion.

---

# Global Layout

```text
──────────────────────────────────────────────

 Sidebar

──────────────────────────────────────────────

 Logo

 Search

 Dashboard

 Library

 Reader

 Chat

 Knowledge Graph

 Timeline

 Mentor

 Analytics

 Settings

──────────────────────────────────────────────

 User Profile

 Learning Streak

──────────────────────────────────────────────

                    Main Content

──────────────────────────────────────────────

 Floating AI Assistant

 Notifications

 Memory Indicator
```

---

# Sidebar

Always visible.

Contains

Dashboard

Library

Current Reading

Knowledge Graph

Research Mentor

Timeline

Analytics

Settings

Search

Recent Papers

Pinned Papers

Recently Learned Concepts

---

# Global Search

One search bar.

Can search

Papers

Concepts

Methods

Authors

Datasets

Equations

Research Notes

Conversations

Bookmarks

Highlights

Knowledge Graph

Cognee memories

Search should query both

Cognee

and

Chroma.

---

# Dashboard

The dashboard is the home page.

Instead of showing files,

it shows progress.

Widgets

Today's Learning

Recently Uploaded Papers

Concepts Learned

Learning Streak

Knowledge Growth

Research Domains

Weak Concepts

Suggested Reading

AI Insights

Memory Activity

Reflection Results

Recent Conversations

Research Projects

Knowledge Graph Snapshot

---

Example

```text
Today

📄 3 Papers Read

💡 11 Concepts Learned

🧠 Memory Improved

📈 Confidence +6%

🔥 14 Day Learning Streak

⭐ Suggested Reading

GraphRAG Survey
```

---

# Library Page

Displays uploaded papers.

Each card contains

Title

Authors

Conference

Year

Research Domain

Difficulty

Relevance Score

Reading Status

Memory Status

Reflection Status

Buttons

Open

Delete

Compare

Ask AI

Bookmark

View Knowledge Graph

---

Filters

Research Area

Conference

Author

Year

Read

Unread

Favorites

Mastered

Recently Uploaded

Recently Reviewed

---

# Paper Reader

The most important screen.

Layout

```text
--------------------------------------------------

Left

Table of Contents

Sections

Bookmarks

Highlights

--------------------------------------------------

Center

PDF Viewer

--------------------------------------------------

Right

AI Panel

Concept Card

Chat

Notes

Memory

Recommendations

--------------------------------------------------
```

---

# Intelligent Reading Mode

When opening a paper

Research Lens should immediately show

Why this paper matters

How it relates to previous papers

Novel concepts

Prerequisites

Estimated reading time

Difficulty

What can be skipped

Recommended order

---

# Clickable Concepts ⭐

Every technical term becomes interactive.

Examples

Transformer

Encoder

Decoder

GraphRAG

LoRA

RLHF

Mixture of Experts

Bayesian Optimization

Cross Entropy

When clicked

Side panel opens.

---

# Concept Card

Contains

Definition

ELI5

Student

Researcher

Industry

Analogy

Visualization

Code Example

Mathematics

Related Concepts

Appears In

Learning History

Confidence

Mastery

Buttons

✓ I Understand

Explain Again

Visual Explanation

Show Math

Show Code

Add Note

Bookmark

---

# Memory Interaction

If user clicks

"I Understand"

Animation

```text
Concept Learned

Memory Updated

Confidence +10%
```

Dashboard updates automatically.

Knowledge graph updates automatically.

---

# Highlight System

Selecting text opens

Floating toolbar

Highlight

Ask AI

Explain

Bookmark

Create Note

Remember This

Compare

Generate Flashcard

---

# Notes Panel

Supports

Markdown

Code

Math

Images

Voice Notes

AI Suggestions

References

Every note is linked to

Paper

Section

Paragraph

Concept

Memory

---

# Chat Interface

Unlike ChatGPT,

chat is always grounded.

Top shows

Current Paper

Memory Used

Sources

Related Papers

Conversation Timeline

Suggested Questions

---

Suggested prompts

Explain Figure 4

Summarize Method

Compare with previous paper

Show equations

Generate implementation

Find weaknesses

Find future work

---

# Research Mentor

Dedicated page.

Feels like

Talking to a PhD advisor.

Questions

What should I learn next?

What am I weak at?

How much have I improved?

Recommend papers

Generate roadmap

Review forgotten concepts

---

Shows

Learning roadmap

Progress

Suggested concepts

Suggested papers

Weak areas

---

# Knowledge Graph

One of the flagship pages.

Interactive graph.

Nodes

Concepts

Authors

Datasets

Methods

Papers

Projects

Research Fields

Edges

Uses

Extends

Inspired By

Contradicts

Requires

Appears In

Learned From

---

Clicking node opens

Definition

Timeline

Related papers

Connections

Confidence

Learning history

---

# Timeline Page

Shows research journey.

```text
January

Transformer

↓

February

Attention

↓

March

BERT

↓

April

GPT

↓

May

RAG

↓

June

GraphRAG
```

Every event clickable.

---

# Analytics Dashboard

Shows

Reading Time

Concept Growth

Knowledge Growth

Learning Streak

Research Areas

Paper Statistics

Memory Statistics

Strong Concepts

Weak Concepts

Reading Trends

Monthly Progress

Yearly Progress

Reflection Results

Recommendation Accuracy

---

Charts

Line Charts

Heatmaps

Radar Charts

Knowledge Tree

Progress Bars

Network Graphs

---

# Recommendation Page

Shows

Recommended Papers

Recommended Authors

Repositories

Books

Courses

Datasets

Videos

Each recommendation includes

Reason

Prerequisites

Estimated Difficulty

Expected Learning Gain

---

# Memory Dashboard ⭐

A unique page for the hackathon.

Displays

Total Memories

Permanent Memories

Session Memories

Memory Growth

Reflection Activity

Knowledge Connections

Recently Improved Memories

Recently Forgotten Memories

Most Connected Concepts

Memory Health

Graph Density

This demonstrates Cognee's role directly.

---

# Reflection Center

Displays

What changed overnight.

Examples

Merged

12 concepts

Improved

23 memories

Removed

4 duplicates

Created

8 new relationships

Updated

Confidence scores

---

# Research Projects

Allows grouping papers.

Example

Project

Agentic AI

Contains

27 papers

134 concepts

42 notes

18 research questions

Knowledge graph

Timeline

Gap analysis

---

# Writing Workspace

Supports

Literature Review

Survey

Research Notes

Paper Summary

Proposal

The assistant can pull

Memories

Notes

Papers

Citations

Automatically.

---

# Settings

Preferences

LLM Provider

Memory Settings

Theme

Shortcuts

Export

Import

Backup

Reflection Frequency

Privacy

---

# Keyboard Shortcuts

Examples

Ctrl + K

Global Search

Ctrl + /

Ask AI

Ctrl + Shift + G

Knowledge Graph

Ctrl + Shift + T

Timeline

Ctrl + Shift + M

Memory Dashboard

Ctrl + Shift + R

Research Mentor

---

# Notifications

Examples

New memory created

Concept mastered

Reflection completed

Recommendation updated

Knowledge graph expanded

Weak concept detected

Paper processed

Gap analysis complete

---

# Empty States

Instead of

"No Papers"

Show

Welcome illustration

Upload first paper

Suggested papers

Demo dataset

Quick tutorial

---

# Microinteractions

Small animations for

Memory saved

Knowledge graph updated

Concept mastered

Reflection completed

Recommendation improved

Learning streak

Paper completed

These reinforce that the system is actively learning.

---

# Accessibility

Support

Keyboard navigation

Screen readers

High contrast mode

Resizable text

Reduced motion

Color-independent indicators

---

# Responsive Design

Desktop

Full experience.

Tablet

Collapsible sidebar.

Mobile

Read-only dashboard, chat, and paper viewer with simplified interactions.

---

# Design Principle

The interface should make users feel that they are building a **living research brain**.

Every paper adds knowledge.

Every concept strengthens understanding.

Every interaction expands the knowledge graph.

Every explanation improves future explanations.

The UI should constantly reinforce this idea through subtle visual feedback and transparent memory indicators.

---

# Hackathon Showcase Features ⭐

To emphasize Cognee's memory capabilities during the demo, surface the following prominently:

* **Memory Activity Feed** — Live stream of recent `remember`, `improve`, and `forget` events (described in user-friendly language).
* **Concept Mastery Badges** — Visual indicators showing mastery progression for learned concepts.
* **Memory Diff View** — Show what changed after a reflection cycle (new links, merged concepts, updated confidence).
* **Explain With My Knowledge** toggle — Demonstrate adaptive explanations that leverage previously learned concepts.
* **Memory Provenance Panel** — For any answer, display which papers, notes, or learning events contributed to the explanation.
* **Research Brain Overview** — A landing widget summarizing:

  * Papers remembered
  * Concepts mastered
  * Active research interests
  * Recent learning
  * Recommended next topic

These features make Cognee's contribution tangible to judges rather than hidden behind the scenes.

---

# Summary

The frontend should communicate one central message:

**Research Lens is not storing documents—it is growing your research intelligence.**

Every page should reinforce the feeling that the application remembers, connects, and evolves with the user over time, making Cognee's persistent memory the centerpiece of the overall experience.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 7 — Database Design, Knowledge Graph & Data Models

---

# 7.1 Database Philosophy

Research Lens should separate **operational data**, **retrieval data**, and **memory data**.

Instead of forcing every piece of information into a single database, each storage technology should have one clear responsibility.

| Layer        | Responsibility                                             |
| ------------ | ---------------------------------------------------------- |
| PostgreSQL   | Application data, users, papers, notes, projects           |
| ChromaDB     | Semantic embeddings and RAG retrieval                      |
| Cognee       | Long-term memory, ontology, knowledge graph, relationships |
| File Storage | PDFs, extracted figures, tables, images                    |

The database should never duplicate Cognee's responsibilities.

---

# Storage Architecture

```text
                    User Upload

                         │

                         ▼

                Document Processing

                         │

        ┌────────────────┼─────────────────┐

        │                │                 │

        ▼                ▼                 ▼

 PostgreSQL         ChromaDB           Cognee

 Metadata         Embeddings         Long-Term Memory

        │                │                 │

        └────────────────┼─────────────────┘

                         ▼

                LangGraph Agents
```

---

# PostgreSQL Responsibilities

Only store application state.

Examples

* User accounts
* Sessions
* Uploaded papers
* Reading progress
* Notes
* Bookmarks
* Highlights
* Projects
* API logs
* Analytics cache

Do **not** store semantic relationships here.

---

# Chroma Responsibilities

Store only

* embeddings
* chunk metadata
* chunk IDs
* retrieval indexes

Purpose

Fast semantic retrieval.

Not reasoning.

Not personalization.

---

# Cognee Responsibilities

Cognee owns

* concept memory
* paper memory
* ontology
* relationships
* user learning
* confidence
* research interests
* adaptive knowledge
* memory graph

No duplication in PostgreSQL.

---

# File Storage

Stores

PDFs

Extracted Figures

Tables

Images

Equation Snapshots

Audio Notes

Generated Diagrams

Future

Video Lectures

---

# Core Database Tables

---

## Users

Stores

```text
id

name

email

avatar

created_at

updated_at
```

---

## Papers

```text
paper_id

title

authors

conference

journal

year

doi

arxiv

pdf_path

status

difficulty

relevance_score

processing_status

created_at
```

---

## Paper Sections

```text
section_id

paper_id

name

order

text

summary
```

---

## Figures

```text
figure_id

paper_id

caption

page

image_path

annotation
```

---

## Tables

```text
table_id

paper_id

caption

page

parsed_data
```

---

## Notes

```text
note_id

user_id

paper_id

section_id

content

markdown

created_at
```

---

## Highlights

```text
highlight_id

paper_id

page

text

color

note_id
```

---

## Bookmarks

```text
bookmark_id

paper_id

page

label
```

---

## Reading Sessions

```text
session_id

user

paper

started

ended

duration

completion
```

Useful for analytics.

---

# Projects

Research collections.

```text
project_id

title

description

papers

created_at
```

Example

Project

Agentic AI

contains

34 papers

---

# Conversations

```text
conversation_id

paper

messages

created

updated
```

Conversation history.

Long-term knowledge belongs in Cognee.

---

# Analytics Cache

Stores expensive calculations.

Examples

Learning streak

Reading statistics

Weekly progress

Knowledge score

---

# Chroma Schema

Each chunk

```text
chunk_id

paper_id

section

page

embedding

metadata
```

Metadata

contains

Section

Page

Figure

Table

Concepts

Keywords

---

# Chunk Strategy

Chunks should follow semantic boundaries.

Prefer

Abstract

Introduction

Method

Results

Discussion

Conclusion

instead of arbitrary token windows whenever possible.

---

# Cognee Knowledge Model

Cognee should represent knowledge as interconnected entities.

---

## Paper

Properties

Title

Authors

Summary

Methods

Results

Limitations

Future Work

Research Domain

---

## Concept

Properties

Name

Definition

Difficulty

Confidence

Mastery

Prerequisites

Related Concepts

---

## Author

Properties

Institution

Research Area

Papers

Influence

---

## Dataset

Properties

Name

Task

Domain

Paper Count

---

## Method

Properties

Architecture

Complexity

Strengths

Weaknesses

---

## Equation

Properties

Formula

Variables

Explanation

Appears In

---

## Research Area

Examples

Computer Vision

NLP

LLMs

Reinforcement Learning

Healthcare AI

Actuarial Science

---

# Knowledge Relationships

Examples

```text
Paper

USES

Method

Paper

INTRODUCES

Concept

Concept

REQUIRES

Concept

Method

USES

Dataset

Paper

WRITTEN_BY

Author

Paper

EXTENDS

Paper

Concept

RELATED_TO

Concept

Concept

LEARNED_BY

User

Concept

MASTERED_BY

User
```

These relationships are maintained by Cognee rather than relational tables.

---

# Learning Model

Every concept should have a learning state.

Example

```text
Concept

Transformer

↓

First Learned

↓

Last Reviewed

↓

Confidence

↓

Mastery

↓

Review Count

↓

Learning Sources

↓

Connected Concepts
```

This drives adaptive explanations and review suggestions.

---

# Memory Provenance

Every important memory should maintain provenance.

For example

Concept

GraphRAG

Origin

Paper

"GraphRAG: Unlocking..."

Learned Through

Concept Popup

Reinforced By

Conversation

Reviewed

4 times

This allows answers to explain where knowledge came from.

---

# Research Graph

The graph contains multiple node types.

```text
Paper

↓

Concept

↓

Method

↓

Dataset

↓

Author

↓

Institution

↓

Research Area
```

Relationships grow continuously through reflection.

---

# Analytics Model

Metrics

Reading Hours

Papers Read

Concepts Learned

Average Confidence

Knowledge Growth

Weak Topics

Strong Topics

Memory Growth

Reflection Improvements

Recommendation Accuracy

---

# Event Store

Every important action becomes an event.

Examples

PaperUploaded

PaperProcessed

ConceptLearned

ConceptReviewed

ConceptForgotten

MemoryImproved

ReflectionCompleted

RecommendationAccepted

GapAnalysisCompleted

ExplanationRequested

Events support analytics and debugging.

---

# Indexing Strategy

Index

Paper Title

Authors

Concept Names

Research Domains

Conference

Year

Keywords

Projects

Recent Activity

For Chroma

Index embeddings only.

For Cognee

Rely on native memory retrieval and graph traversal.

---

# Backup Strategy

PostgreSQL

Daily backup.

File Storage

Versioned snapshots.

Cognee

Export memories using supported mechanisms.

Chroma

Periodic persistence.

---

# Multi-User Isolation

Each user's

* memories
* projects
* conversations
* notes
* analytics

must remain isolated.

Shared papers may exist, but learning histories are personal.

---

# Data Retention

Users should be able to

Delete Paper

Delete Project

Delete Notes

Delete Conversations

Reset Learning

Forget Concept

Export Research Data

Delete Account

Corresponding long-term memories should trigger appropriate `forget()` operations in Cognee.

---

# Future Expansion

The schema should support future entities without redesign.

Examples

GitHub Repository

Notebook

Video Lecture

Course

Podcast

Research Experiment

Code Snippet

Patent

Benchmark

---

# Engineering Guidelines

* PostgreSQL stores application state.
* ChromaDB stores retrieval embeddings.
* Cognee stores persistent knowledge and relationships.
* Avoid duplicating memory across systems.
* Maintain provenance for every meaningful memory.
* Prefer semantic relationships over manual joins when supported by Cognee.
* Keep operational data and cognitive memory clearly separated.

---

# Summary

Research Lens uses a **polyglot persistence architecture**, where each storage layer has a dedicated purpose:

* **PostgreSQL** manages application data and user state.
* **ChromaDB** provides fast semantic retrieval for RAG.
* **Cognee** serves as the long-term memory engine and evolving knowledge graph.
* **File Storage** preserves research assets such as PDFs and extracted figures.

This separation keeps the platform scalable, maintainable, and aligned with the principle that reasoning, retrieval, and memory are distinct concerns working together to create a persistent AI research companion.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 8 — API Specification, Backend Services & LangGraph Workflows

---

# 8.1 API Philosophy

The backend should expose a clean, versioned REST API that separates:

* document management
* AI workflows
* memory operations
* analytics
* knowledge graph
* research projects
* recommendations
* mentor functionality

The frontend **never communicates directly** with LangGraph, Cognee, ChromaDB, or the LLM providers.

Instead

```text
Next.js

↓

FastAPI

↓

Service Layer

↓

LangGraph

↓

Memory Manager

↓

Cognee
```

This keeps the frontend completely independent of backend implementation.

---

# Backend Request Lifecycle

Every request follows the same pipeline.

```text
Request

↓

Authentication

↓

Validation

↓

Business Service

↓

Memory Recall

↓

LangGraph

↓

Memory Update

↓

Analytics Update

↓

Response
```

---

# API Versioning

```text
/api/v1/
```

Future versions

```text
/api/v2/
```

should coexist without breaking clients.

---

# Authentication

Future-ready

JWT

OAuth

GitHub

Google

Institution Login

---

# Main API Groups

```text
/api/v1/auth

/api/v1/users

/api/v1/papers

/api/v1/chat

/api/v1/concepts

/api/v1/memory

/api/v1/knowledge

/api/v1/projects

/api/v1/mentor

/api/v1/recommendations

/api/v1/timeline

/api/v1/analytics

/api/v1/settings
```

---

# Paper APIs

## Upload Paper

```http
POST /api/v1/papers/upload
```

Input

PDF

Output

Paper ID

Background Job ID

Processing Status

---

## Upload URL

```http
POST /api/v1/papers/upload-url
```

Supports

arXiv

PDF URL

Conference URLs

---

## Get Papers

```http
GET /api/v1/papers
```

Returns

Library

Status

Difficulty

Progress

---

## Get Paper

```http
GET /api/v1/papers/{paper_id}
```

Returns

Full metadata

Sections

Figures

Tables

Agent outputs

Learning statistics

Memory summary

---

## Delete Paper

```http
DELETE /api/v1/papers/{paper_id}
```

Should trigger

MemoryManager

↓

forget()

---

# Reader APIs

## Get Sections

```http
GET /api/v1/papers/{id}/sections
```

---

## Get Figures

```http
GET /api/v1/papers/{id}/figures
```

---

## Get Tables

```http
GET /api/v1/papers/{id}/tables
```

---

## Highlight

```http
POST /api/v1/papers/{id}/highlight
```

Triggers

remember()

---

## Bookmark

```http
POST /api/v1/papers/{id}/bookmark
```

---

## Add Note

```http
POST /api/v1/papers/{id}/note
```

---

# AI Analysis APIs

## Run Pass 1

```http
POST /api/v1/papers/{id}/pass1
```

---

## Run Pass 2

```http
POST /api/v1/papers/{id}/pass2
```

---

## Run Pass 3

```http
POST /api/v1/papers/{id}/pass3
```

---

## Critique

```http
POST /api/v1/papers/{id}/critique
```

---

## Citation Analysis

```http
POST /api/v1/papers/{id}/citations
```

---

## Research Gap

```http
POST /api/v1/papers/gap-analysis
```

Accepts

Multiple Paper IDs

Project ID

Research Area

---

# Chat APIs

## Chat

```http
POST /api/v1/chat
```

Pipeline

```text
Recall

↓

Retrieve

↓

Reason

↓

Remember

↓

Respond
```

---

## Streaming Chat

```http
POST /api/v1/chat/stream
```

Supports

Server Sent Events

or

WebSockets

---

## Chat History

```http
GET /api/v1/chat/history
```

---

# Concept APIs ⭐

## Click Concept

```http
POST /api/v1/concepts/explain
```

Input

Concept

Paper

Context

Output

Definition

Analogy

Math

Code

Related Concepts

Confidence

---

## Mark Understood

```http
POST /api/v1/concepts/mastered
```

Triggers

remember()

Increase confidence

Reflection queue

---

## Mark Confused

```http
POST /api/v1/concepts/confused
```

Triggers

remember()

Needs reinforcement

---

## Review Concept

```http
POST /api/v1/concepts/review
```

Updates learning history.

---

# Memory APIs ⭐⭐⭐

Frontend never calls Cognee directly.

Everything goes through Memory Manager.

---

## Memory Dashboard

```http
GET /api/v1/memory
```

Returns

Memory Statistics

Knowledge Growth

Recent Memories

Reflection Results

---

## Memory Timeline

```http
GET /api/v1/memory/timeline
```

---

## Memory Search

```http
POST /api/v1/memory/search
```

Search

Concepts

Notes

Papers

Research

Learning History

---

## Forget Memory

```http
DELETE /api/v1/memory/{memory_id}
```

Internally

forget()

---

## Export Memory

```http
GET /api/v1/memory/export
```

---

# Knowledge Graph APIs

## Graph

```http
GET /api/v1/knowledge/graph
```

---

## Node

```http
GET /api/v1/knowledge/node/{id}
```

Returns

Connections

Timeline

Papers

Confidence

Memory

---

## Expand Graph

```http
POST /api/v1/knowledge/expand
```

Runs Reflection Agent.

---

# Timeline APIs

```http
GET /api/v1/timeline
```

Returns

Learning events

Paper history

Research milestones

Concept mastery

---

# Mentor APIs ⭐

## Research Mentor

```http
POST /api/v1/mentor/chat
```

Uses

Entire Cognee memory.

---

## Learning Roadmap

```http
GET /api/v1/mentor/roadmap
```

---

## Weak Topics

```http
GET /api/v1/mentor/weak-topics
```

---

## Strong Topics

```http
GET /api/v1/mentor/mastered
```

---

## Revision Suggestions

```http
GET /api/v1/mentor/revision
```

---

# Recommendation APIs

```http
GET /api/v1/recommendations/papers

GET /api/v1/recommendations/authors

GET /api/v1/recommendations/datasets

GET /api/v1/recommendations/books

GET /api/v1/recommendations/courses
```

Powered by

Cognee

Reflection

Learning profile

---

# Analytics APIs

```http
GET /api/v1/analytics/dashboard

GET /api/v1/analytics/streak

GET /api/v1/analytics/concepts

GET /api/v1/analytics/memory

GET /api/v1/analytics/papers
```

---

# Project APIs

```http
POST /api/v1/projects

GET /api/v1/projects

GET /api/v1/projects/{id}

DELETE /api/v1/projects/{id}
```

Projects contain

Papers

Notes

Knowledge Graph

Timeline

Gap Analysis

---

# Settings APIs

Theme

Reflection Frequency

Export

Import

Preferred LLM

Privacy

Memory Preferences

---

# Background Job APIs

Paper Processing

Reflection

Recommendations

Gap Analysis

Citation Expansion

Graph Update

---

## Status

```http
GET /api/v1/jobs/{id}
```

---

# LangGraph Workflow

---

## Upload Workflow

```text
Upload

↓

Validation

↓

Document Agent

↓

Memory Recall

↓

Pass 1

↓

Pass 2

↓

Pass 3

↓

Citation

↓

Gap Analysis

↓

Remember

↓

Improve

↓

Dashboard Update
```

---

## Chat Workflow

```text
Question

↓

Intent Router

↓

Memory Recall

↓

Retrieve Chunks

↓

Explain

↓

Conversation Memory

↓

Improve

↓

Respond
```

---

## Concept Workflow ⭐

```text
Click

↓

Recall Concept

↓

Recall User Knowledge

↓

Explain

↓

User Feedback

↓

Remember

↓

Reflection Queue

↓

Confidence Update
```

---

## Reflection Workflow

```text
Background Worker

↓

Recall Recent Memories

↓

Detect Duplicates

↓

Merge

↓

Strengthen Relationships

↓

Improve

↓

Update Graph

↓

Analytics Refresh
```

---

# Memory Manager Interface

Every service should communicate with a single abstraction.

Example responsibilities

```text
rememberPaper()

rememberConcept()

rememberQuestion()

rememberConversation()

rememberHighlight()

rememberBookmark()

rememberResearchNote()

recallKnowledge()

recallResearch()

recallPreferences()

improveKnowledge()

forgetPaper()

forgetConcept()
```

Internally these methods use Cognee's supported APIs and lifecycle.

---

# Service Layer

Controllers should remain thin.

Business logic belongs in services.

Example

```text
Paper Controller

↓

Paper Service

↓

Memory Manager

↓

LangGraph

↓

Repositories
```

No AI logic inside controllers.

---

# Error Handling

Standard response

```json
{
  "success": false,
  "error": {
    "code": "PAPER_NOT_FOUND",
    "message": "Requested paper does not exist."
  }
}
```

Never expose raw stack traces.

---

# Logging

Every request logs

Request ID

User ID

Paper ID

Agent

Execution Time

Token Usage

Memory Operations

Errors

This supports debugging and analytics.

---

# Future APIs

Designed for future expansion

GitHub Repository Analysis

Notebook Analysis

Video Lectures

Podcast Learning

Collaborative Teams

Browser Extension

VS Code Extension

Slack Integration

Email Digests

without breaking existing endpoints.

---

# API Design Principles

1. Version every endpoint.
2. Keep controllers lightweight.
3. Place business logic in services.
4. Route all persistent memory through the Memory Manager.
5. Keep LangGraph hidden behind service abstractions.
6. Return structured responses.
7. Support asynchronous background processing for expensive AI tasks.
8. Make every workflow observable through logs and job status APIs.

---

# Summary

The API layer serves as the contract between the frontend and the AI platform.

It hides the complexity of LangGraph, Cognee, ChromaDB, and external AI providers behind a clean, modular, versioned interface while ensuring that every meaningful interaction participates in the application's memory lifecycle.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 9 — Knowledge Graph, Ontology & Research Brain

---

# 9.1 Vision

The **Knowledge Graph** is the visual and structural representation of the user's evolving research brain.

Unlike a citation graph that only connects papers, this graph connects:

* Papers
* Concepts
* Authors
* Methods
* Datasets
* Equations
* Research Fields
* Institutions
* User Knowledge
* Research Projects

The graph is continuously enriched by Cognee through its memory lifecycle and becomes more intelligent after every interaction.

---

# Design Philosophy

Every uploaded paper should contribute to one evolving graph.

The graph should answer questions like:

* What concepts have I mastered?
* Which papers introduced this concept?
* Which authors influence my research?
* What methods are becoming popular?
* What should I learn next?
* Which papers contradict each other?
* What concepts connect two different research areas?

---

# Core Principle

The graph is **not generated once**.

It evolves continuously.

Every

* uploaded paper
* explanation
* conversation
* note
* highlight
* review
* reflection
* recommendation

changes the graph.

---

# Knowledge Graph Architecture

```text
                     Cognee Memory

                           │

           remember()   improve()   recall()

                           │

                    Memory Graph

                           │

      ┌──────────┬─────────┬──────────┐

      ▼          ▼         ▼          ▼

   Papers    Concepts   Methods   Authors

      │          │         │          │

      └──────────┴─────────┴──────────┘

                  Relationships

                           │

                           ▼

                 Interactive UI Graph
```

---

# Graph Node Types

The graph supports multiple node categories.

---

## Paper Node

Represents one research paper.

Properties

* Title
* Authors
* Conference
* Year
* DOI
* Summary
* Relevance
* Difficulty
* Trust Score
* Reading Status

Connected To

Concepts

Methods

Datasets

Authors

Projects

Research Fields

---

## Concept Node

Most important node.

Examples

Transformer

Attention

LoRA

GraphRAG

Mixture of Experts

Bayesian Optimization

Properties

* Definition
* Confidence
* Mastery
* Difficulty
* First Learned
* Last Reviewed
* Related Papers
* Related Concepts

---

## Method Node

Examples

Self Attention

RAG

Chain of Thought

ReAct

RLHF

Properties

Strengths

Weaknesses

Complexity

Implementation

---

## Dataset Node

Examples

ImageNet

COCO

WMT14

MMLU

HotpotQA

Properties

Task

Domain

Popularity

Appears In

---

## Author Node

Stores

Institution

Research Areas

Papers

Collaborators

Influence Score

---

## Institution Node

Examples

Stanford

OpenAI

DeepMind

Google Research

Meta AI

Carnegie Mellon

---

## Research Area Node

Examples

Computer Vision

Natural Language Processing

Reinforcement Learning

Healthcare AI

Time Series

Actuarial Science

Agentic AI

---

## User Knowledge Node ⭐

Unique to Research Lens.

Stores

Mastered Concepts

Weak Concepts

Learning Goals

Research Interests

Current Projects

Preferred Explanation Style

Confidence

This node personalizes the entire graph.

---

# Edge Types

Relationships are more important than nodes.

---

## Paper → Concept

INTRODUCES

USES

EXTENDS

EVALUATES

COMPARES

---

## Concept → Concept

REQUIRES

RELATED_TO

CONTRADICTS

IMPROVES

GENERALIZES

SPECIALIZES

---

## Paper → Paper

CITES

EXTENDS

REPRODUCES

CONTRADICTS

REPLACES

---

## Author → Paper

WROTE

---

## Paper → Dataset

USES

CREATES

BENCHMARKS

---

## Paper → Method

PROPOSES

USES

COMPARES

---

## User → Concept

LEARNED

MASTERED

CONFUSED_BY

REVIEWED

BOOKMARKED

---

## User → Paper

READ

BOOKMARKED

ANNOTATED

REVIEWED

LIKED

---

# Graph Evolution

Initially

```text
Transformer
```

Later

```text
Transformer

↓

Attention

↓

Encoder

↓

Decoder
```

Months later

```text
Transformer

↓

Attention

↓

BERT

↓

GPT

↓

Vision Transformer

↓

GraphRAG

↓

Agentic AI
```

Graph becomes richer through

Reflection

Memory Improvement

New Papers

New Concepts

---

# Reflection Integration ⭐

Reflection Agent continuously improves graph quality.

Tasks

Merge duplicate concepts.

Detect synonymous concepts.

Strengthen relationships.

Remove obsolete edges.

Create higher-level abstractions.

Example

Instead of

Transformer

BERT

GPT

ViT

Independent

Reflection creates

Foundation Models

↓

Transformer

↓

BERT

↓

GPT

↓

ViT

---

# Concept Confidence

Every concept has confidence.

Example

```text
GraphRAG

Confidence

78%

Reason

Read 5 papers

Reviewed twice

Explained once

Applied in notes
```

Confidence updates automatically.

---

# Graph Layout

Graph should support

Radial

Force Directed

Hierarchical

Timeline

Community Detection

Tree

depending on user preference.

---

# Node Details Panel

Clicking any node opens

Definition

Summary

Related Papers

Learning Timeline

Connections

Confidence

Mastery

References

Bookmarks

Notes

Recent Conversations

Recommendations

---

# Research Timeline Integration

Every node contains history.

Example

Transformer

```text
2026

Jan

First Learned

↓

Feb

Reviewed

↓

Mar

Applied

↓

Apr

Mastered

↓

Jun

Connected to GraphRAG
```

---

# Memory Heatmap

Visualize

Frequently used concepts

Frequently reviewed

Rarely reviewed

Forgotten

Weak

Strong

Colors

Green

Strong

Yellow

Medium

Red

Needs review

---

# Graph Search

Search

Concept

Author

Method

Dataset

Paper

Equation

Institution

Research Area

Autocomplete powered by

Cognee

---

# Graph Filters

Filter by

Year

Conference

Research Area

Project

Confidence

Mastery

Paper

Author

Institution

Recently Learned

Recently Updated

---

# Community Detection

Automatically cluster

LLMs

Computer Vision

Graphs

Healthcare

Time Series

Optimization

This helps discover research directions.

---

# Recommendation Integration

Click

Transformer

Sidebar

Recommended

Attention Is All You Need

BERT

GPT

ViT

Switch Transformer

Mixtral

DeepSeek MoE

Because Cognee knows

what the user already understands.

---

# Knowledge Growth

Instead of counting papers,

track graph growth.

Examples

Nodes

Relationships

Connected Components

Communities

Average Degree

Density

Growth Rate

Mastered Concepts

Weak Concepts

---

# Research Brain ⭐⭐⭐

The home screen should include

"My Research Brain"

Example

```text
Research Brain

Knowledge Score

87%

Concepts

482

Methods

97

Datasets

53

Authors

211

Papers

142

Relationships

7,821

Recently Expanded

+91

Confidence

81%
```

This is the application's signature feature.

---

# Ontology Support

The graph should use a consistent ontology.

Entity Types

Paper

Concept

Method

Dataset

Author

Institution

Project

Research Area

Equation

Tool

Repository

Experiment

Relationships should be semantically meaningful.

When Cognee provides ontology features, prefer native support over custom implementations.

---

# Research Projects

Every project has its own graph.

Example

Project

Agentic AI

Contains

Papers

Concepts

Methods

Open Questions

Research Notes

Timeline

Gap Analysis

Yet all project graphs connect to the global research brain.

---

# Future Expansion

Future nodes

GitHub Repository

Video

Notebook

Patent

Course

Experiment

Conference

Podcast

Benchmark

No redesign should be necessary.

---

# AI-Powered Graph Exploration

Users should be able to ask

"Show everything connected to LoRA."

"Find papers connecting GraphRAG and Multi-Agent Systems."

"What concepts bridge Reinforcement Learning and LLMs?"

"Which author appears most in my research?"

"Which concept has the highest confidence?"

These questions are answered using the graph plus Cognee recall.

---

# Hackathon Showcase ⭐⭐⭐

During the demo, visually animate graph growth.

Example

Upload Paper

↓

New Concepts Appear

↓

Edges Connect

↓

Reflection Runs

↓

Communities Merge

↓

Knowledge Score Increases

↓

Memory Feed Updates

This makes Cognee's memory lifecycle visible and easy for judges to understand.

---

# Engineering Principles

1. The graph represents knowledge, not documents.
2. Every node should have provenance.
3. Every relationship should be explainable.
4. Reflection continuously improves graph quality.
5. The graph should support reasoning, recommendations, mentoring, and adaptive explanations.
6. Prefer Cognee's native graph and ontology capabilities whenever available.
7. The UI should make the user's evolving "research brain" tangible.

---

# Summary

The Knowledge Graph is the centerpiece of Research Lens.

Rather than visualizing citations alone, it visualizes the user's evolving understanding of research.

It continuously grows through paper ingestion, concept learning, conversations, notes, and reflection, ultimately becoming a living representation of the researcher's knowledge—powered by Cognee's persistent memory and enriched through LangGraph's reasoning.
# Research Lens 2.0 — Product Requirements & Engineering Specification

# Part 10 — Research Dashboard, Analytics & Personal Research Intelligence

---

# 10.1 Vision

The Dashboard is not a homepage.

It is the **control center of the user's research life.**

Unlike existing paper managers that simply display uploaded PDFs, Research Lens should present an evolving picture of the researcher's knowledge, progress, habits, strengths, weaknesses, and future learning opportunities.

When the user opens the application, they should immediately understand:

* What they learned today
* What they forgot
* What has improved
* What deserves attention
* What to read next
* How their research brain has evolved

The dashboard should answer these questions before the user even asks.

---

# Dashboard Philosophy

Traditional dashboards show statistics.

Research Lens should show **insights.**

Instead of

> Papers Uploaded

show

> Your understanding of GraphRAG increased by 18% this week.

Instead of

> Notes Created

show

> Your notes connected Reinforcement Learning and Agentic AI for the first time.

The dashboard should feel alive.

---

# Main Dashboard Layout

```text
────────────────────────────────────────────────────────────

Top Navigation

────────────────────────────────────────────────────────────

Greeting

Today's Goal

Quick Search

Notifications

Learning Streak

────────────────────────────────────────────────────────────

Research Brain

Today's Progress

Recommended Reading

────────────────────────────────────────────────────────────

Knowledge Graph

Timeline

Current Projects

────────────────────────────────────────────────────────────

Reflection

Weak Concepts

Mentor

Analytics

────────────────────────────────────────────────────────────
```

---

# Hero Section

The first thing users see.

Example

```text
Good Evening, Sai.

You expanded your research brain today.

📄 Papers Read

3

💡 Concepts Learned

12

🧠 Memories Improved

21

📈 Knowledge Growth

+7%

🔥 Learning Streak

18 Days
```

This section should change every day.

---

# Research Brain Widget ⭐⭐⭐

This is the application's signature widget.

Displays

```text
Research Brain

Knowledge Score

84%

Concepts

482

Methods

117

Datasets

41

Authors

208

Projects

8

Relationships

7,912

Graph Density

High

Memory Health

Excellent
```

Animated graph growth should reinforce the idea of an evolving research brain.

---

# Daily Intelligence Feed

Instead of a notification center.

Examples

```text
Reflection improved 14 memories.

You mastered Rotary Embeddings.

GraphRAG is now connected to 9 new concepts.

You haven't reviewed Bayesian Optimization for 18 days.

Your knowledge of RLHF increased.

You discovered your first contradiction between two papers.
```

This feed should summarize meaningful cognitive changes rather than generic activity logs.

---

# Today's Learning

Displays

* Papers read
* Concepts learned
* Notes written
* Highlights created
* Research questions asked
* Explanations requested
* Memory improvements

Example

```text
Today

Read

3 Papers

Learned

8 Concepts

Asked

12 Questions

Created

5 Notes

Reflection

Completed
```

---

# Current Research Projects

Each project appears as a card.

Example

```text
Project

Agentic AI

Progress

78%

Papers

43

Concepts

182

Open Questions

7

Knowledge Score

86%
```

Clicking opens the project workspace.

---

# Knowledge Growth Chart

Visualize cumulative growth.

Metrics

Concepts

Methods

Datasets

Papers

Relationships

Mastery

Time

The graph should support

Daily

Weekly

Monthly

Yearly

All Time

---

# Learning Streak

Track meaningful learning.

Streak increases only if the user performs valuable activities such as

Reading

Learning

Reviewing

Writing

Reflection

Not merely opening the application.

Example

```text
Learning Streak

23 Days

Longest

64 Days

This Week

7/7
```

---

# Concept Mastery Dashboard ⭐

Displays concept confidence.

Example

```text
Transformers

95%

GraphRAG

81%

Diffusion

63%

Bayesian Optimization

41%

Game Theory

18%
```

Each concept links directly to review materials.

---

# Weak Concepts Panel

Reflection Agent continuously identifies

* misunderstood concepts
* infrequently reviewed topics
* repeatedly clicked definitions
* low-confidence memories

Example

```text
Needs Review

Bayesian Optimization

Cross Attention

Variational Autoencoders
```

Buttons

Review

Explain Again

Find Paper

Practice

---

# Recommended Reading

Unlike recommendation engines based on popularity,

Research Lens recommends papers based on

* current knowledge
* prerequisites
* interests
* ongoing projects
* weak concepts
* recent learning

Example

```text
Recommended

Switch Transformer

Reason

You recently mastered Mixture of Experts.

Difficulty

Medium

Estimated Time

42 min
```

---

# Reflection Dashboard ⭐⭐⭐

Unique to Research Lens.

Displays the result of the Reflection Agent.

Example

```text
Reflection

Merged

16 Concepts

Improved

29 Memories

Strengthened

84 Relationships

Removed

7 Duplicate Memories

Created

12 Higher-Level Concepts
```

This makes `improve()` visible to users and hackathon judges.

---

# Memory Health

Memory is not just quantity.

Display

Coverage

Connectivity

Freshness

Confidence

Redundancy

Consistency

Example

```text
Memory Health

Coverage

92%

Freshness

81%

Confidence

88%

Duplicates

3

Overall

Excellent
```

---

# Knowledge Distribution

Visualize

Research Areas

Machine Learning

LLMs

Graphs

Vision

Optimization

Healthcare

Actuarial Science

Time Series

Users immediately see where most of their research effort is concentrated.

---

# Reading Analytics

Metrics

Reading Hours

Reading Speed

Papers Completed

Sections Skipped

Average Difficulty

Average Relevance

Time per Paper

Completion Rate

Preferred Reading Time

---

# AI Usage Analytics

Track

Questions Asked

Concept Explanations

Literature Reviews

Gap Analyses

Mentor Sessions

Recommendations Accepted

Writing Assistance Usage

Reflection Sessions

This helps users understand how they interact with the assistant.

---

# Memory Activity Feed ⭐

A live timeline of memory events.

Examples

```text
remember()

Stored new concept

GraphRAG

remember()

Saved research note

improve()

Merged Transformer variants

improve()

Strengthened GraphRAG relationships

forget()

Removed deleted paper memories
```

The feed should use friendly language while clearly demonstrating the memory lifecycle.

---

# Knowledge Timeline Widget

Displays milestones.

```text
Jan

Transformer

Feb

Attention

Mar

BERT

Apr

GPT

May

RAG

Jun

GraphRAG
```

Every event opens associated papers and notes.

---

# Research Mentor Widget

Quick actions

What should I read next?

Review weak concepts

Generate learning roadmap

Find research gaps

Continue yesterday's work

Resume current project

---

# Research Heatmap

Visual calendar.

Shows

Reading

Learning

Reflection

Writing

Reviews

Activity intensity

Similar to GitHub contributions.

---

# Research Goals

User-defined or AI-generated goals.

Examples

```text
Complete

10 GraphRAG papers

Progress

7/10

Master

Bayesian Optimization

Confidence

41%

Target

80%

Finish Literature Review

62%
```

Goals adapt based on Mentor recommendations.

---

# Quick Actions

Floating actions

Upload Paper

Ask AI

Search Concepts

Start Literature Review

Review Weak Concepts

Open Knowledge Graph

Resume Reading

---

# Notifications

High-value notifications only.

Examples

```text
Reflection completed.

You may be forgetting Diffusion Models.

A new paper closely matches your current project.

GraphRAG confidence increased.

You have mastered LoRA.
```

Avoid notification overload.

---

# Export Dashboard

Users should export

Weekly Report

Monthly Report

Learning Progress

Research Portfolio

Knowledge Summary

Mentor Report

Suitable for students, researchers, or internship portfolios.

---

# Multi-Project Overview

For users managing multiple research areas.

Example

```text
LLMs

82%

Healthcare AI

41%

Graphs

76%

Optimization

58%
```

Switching projects updates all dashboard widgets.

---

# Personal Research Score ⭐⭐⭐

An aggregated metric—not based on quantity alone.

Possible inputs

Knowledge Confidence

Concept Connectivity

Reflection Quality

Reading Consistency

Project Completion

Concept Mastery

Research Diversity

Review Frequency

Writing Activity

The score should encourage healthy research habits rather than competition.

---

# Dashboard Personalization

Every widget adapts to the user.

Examples

Beginners see

Learning

Prerequisites

Roadmaps

Advanced users see

Research trends

Contradictions

Gap analysis

Writing insights

Mentor adapts automatically using Cognee memories.

---

# Dashboard Performance

The dashboard should remain responsive.

Heavy computations such as

Reflection

Recommendations

Analytics

Knowledge graph statistics

should be generated asynchronously and cached.

---

# Hackathon Demonstration Flow ⭐⭐⭐

The dashboard should be the first screen shown during the demo.

Suggested sequence

1. Upload a paper.
2. Watch processing progress.
3. Observe new concepts appearing.
4. Open the Memory Activity Feed.
5. Show the Knowledge Graph expanding.
6. Display Reflection results.
7. Click a concept and mark it understood.
8. Return to the dashboard.
9. Show confidence increasing, recommendations updating, and the Research Brain score improving.

This makes Cognee's memory lifecycle immediately visible and ties together the entire application story.

---

# Engineering Principles

* Surface insights, not raw metrics.
* Make memory growth visible.
* Reinforce the idea of an evolving research brain.
* Explain why recommendations changed.
* Highlight improvements from Reflection.
* Avoid dashboards that become static after initial use.
* Ensure every widget is backed by meaningful data rather than placeholder statistics.

---

# Summary

The Dashboard is the narrative center of Research Lens.

It transforms raw data into a story of learning, showing users how their understanding evolves over time. Through personalized insights, memory analytics, knowledge growth, and mentor guidance, it demonstrates that the application is not simply storing papers—it is helping build and refine a long-term research intelligence powered by Cognee.
