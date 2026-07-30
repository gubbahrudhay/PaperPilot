# Research Lens v1.0

Research Lens is a **local-first, privacy-focused research operating system** that helps you read, understand, and connect academic papers. It runs entirely on your own hardware using Docker and Ollama, ensuring your research data never leaves your machine.

Instead of just being a "chat with PDF" tool, Research Lens acts as an autonomous research assistant. It uses a structured multi-agent workflow based on the **Three-Pass Method** to extract knowledge, critique methodology, and build a persistent, long-term memory graph of your domain.

---

## 🌟 Key Differentiators

* **100% Local & Private**: No cloud accounts, no tracking, no mandatory external APIs. Your PDFs and notes stay on your machine.
* **Ollama Integration**: Built from the ground up to work with local models via Ollama (e.g., Llama 3.2).
* **Docker-First Deployment**: One command to spin up the entire stack (PostgreSQL, ChromaDB, FastAPI, Next.js).
* **Persistent Knowledge Graph**: Extracts concepts across multiple papers and connects them in a semantic memory graph using Cognee.
* **No Authentication Friction**: It’s designed for single-user local deployment. Just open it and start working.
* **Backup & Restore**: Easily snapshot your entire research library and database to a single archive file.

---

## 🔬 Core Features

- **The Three-Pass Workflow**: Automatically parses PDFs, extracts figures/tables, and performs structural, methodological, and critical analysis.
- **Explain Agent**: Re-explains complex concepts at varying levels of difficulty (from ELI5 to PhD level).
- **Interactive Knowledge Graph**: Visually explore how concepts, authors, and datasets connect across your entire library.
- **Cross-Paper Gap Analysis**: Select multiple papers to identify overlapping themes, contradictions, and emerging research gaps.
- **Research Mentor**: A chat interface that is grounded strictly in your verified Knowledge Graph and uploaded documents.

---

## 🚀 Quick Start (Docker)

The recommended way to run Research Lens is via Docker Compose.

### 1. Prerequisites
- Docker & Docker Compose installed on your system.

### 2. Configure API Keys (Gemini & OpenAI)
To use cloud models like Gemini or OpenAI, you need to provide your API keys. 
1. Create a `.env` file by copying the template:
   ```bash
   cp .env.example .env
   ```
2. Open the `.env` file in a text editor and add your API keys:
   ```env
   # Add your Gemini or OpenAI keys here
   GOOGLE_API_KEY=your_gemini_key_here
   OPENAI_API_KEY=your_openai_key_here
   ```
   *(Note: The `.gitignore` file ensures your `.env` file and keys will not be uploaded to Git).*

### 3. Setup Ollama (Local AI)
If you want to run completely offline, you can use Ollama to run models locally on your computer.
1. **Install Ollama**: Download and install it from [ollama.com](https://ollama.com/).
2. **Start Ollama**: Open the Ollama app (you will see a small Llama icon in your Mac/Windows menu bar).
3. **Download a model**: Open your terminal and run the following command to download the Llama 3.2 model:
   ```bash
   ollama pull llama3.2
   ```

**To Quit Ollama:**
- On Mac/Windows: Click the Llama icon in your top menu bar and select **"Quit Ollama"**.
- If running via terminal (`ollama serve`), press `Ctrl + C` in that terminal.
- To force quit via terminal: `pkill ollama`

### 4. Start the Application
Spin up the entire application (PostgreSQL, ChromaDB, Backend, Frontend) using Docker:
```bash
docker compose up -d
```
*(`-d` runs it in the background so you can close the terminal).*

### 5. Access Research Lens
Open your browser and navigate to:
```
http://localhost:3000
```

### 6. Stopping the Application
When you are done, you can stop all the Research Lens Docker containers by running:
```bash
docker compose down
```
*(This stops the application, but your data is safely saved in the `ResearchLens/data` folder).*

---

## 🛠️ Architecture

Research Lens consists of the following isolated components:
- **Frontend**: Next.js 14 App Router (Port 3000)
- **Backend**: Python FastAPI (Port 8080)
- **Vector Database**: ChromaDB (Port 8000 embedded)
- **Relational Database**: PostgreSQL (Port 5432)
- **Graph Engine**: Cognee Memory Framework

## 📚 Troubleshooting FAQ

**Q: The setup wizard says Ollama is offline.**
Make sure Ollama is running on your host machine. If you are using macOS/Windows, Ollama runs on `host.docker.internal`. The Docker Compose file is configured to route `http://host.docker.internal:11434` to your host's Ollama instance.

**Q: Uploads are failing or timing out.**
Check the backend logs: `docker compose logs -f backend`. Ensure you have enough disk space and memory allocated to Docker.

---

## 📅 Roadmap (v1.1+)

- PDF highlights and annotations syncing
- Global search (⌘K)
- Zotero / BibTeX integration
- Tauri desktop application packaging
