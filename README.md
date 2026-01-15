# Persona Distiller

A powerful AI system that distills the professional essence of individuals from their digital footprints. It resolves identities, harvests public data, extracts behavioral signals, and synthesizes detailed persona profiles with confidence scoring.

## Features

- **Identity Resolution**: Intelligent ambiguity detection and resolution.
- **Data Harvesting**: Aggregates data from multiple sources via Tavily.
- **Signal Extraction**: LLM-based extraction of behavioral signals using Groq (Llama 3).
- **Persona Synthesis**: Generates comprehensive profiles including traits, communication style, and interests.
- **Web Interface**: Modern, responsive dark-mode UI for easy interaction.
- **API**: Full REST API support via FastAPI.

## System Architecture

The system follows a modular agentic architecture:

```mermaid
graph TD
    User[User / Client] -->|Input| API[FastAPI Backend]
    API -->|Orchestrates| IR[Identity Resolver]
    
    IR -->|Ambiguous| CA[Clarification Agent]
    CA -->|Questions| User
    
    IR -->|Resolved| DH[Data Harvester]
    DH -->|Search Queries| Tavily[Tavily API]
    Tavily -->|Raw Data| DH
    
    DH -->|Chunks| SE[Signal Extractor]
    SE -->|LLM Extraction| Groq[Groq API]
    
    SE -->|Signals| PS[Persona Synthesizer]
    PS -->|LLM Synthesis| Groq
    
    PS -->|Persona JSON| API
    API -->|Result| User
```

## Project Structure

```
persona-distiller/
├── backend/
│   ├── agents/                 # Core AI Agents
│   │   ├── identity_resolver.py
│   │   ├── clarification_agent.py
│   │   ├── data_harvester.py
│   │   ├── signal_extractor.py
│   │   └── persona_synthesizer.py
│   ├── services/              # External Service Clients
│   │   ├── groq_client.py
│   │   └── search.py
│   ├── schemas/               # Pydantic Models
│   ├── api.py                 # FastAPI Application
│   ├── config.py              # Configuration & Environment
│   └── main.py                # CLI Entry Point
├── frontend/                  # Web Interface
│   ├── index.html
│   ├── style.css
│   └── script.js
├── .env                       # Environment Variables
└── README.md
```

## Setup

### Prerequisites
- Python 3.9+
- [Groq API Key](https://console.groq.com)
- [Tavily API Key](https://tavily.com)

### Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd persona-distiller
    ```

2.  **Create a virtual environment**:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Unix
    source .venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *(If requirements.txt is missing: `pip install fastapi uvicorn python-multipart requests python-dotenv pydantic`)*

4.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```env
    GROQ_API_KEY=your_groq_key_here
    TAVILY_API_KEY=your_tavily_key_here
    GROQ_MODEL=llama-3.3-70b-versatile
    ```

## Usage

### Web Interface (Recommended)

1.  **Start the server**:
    ```bash
    uvicorn backend.api:app --reload
    ```
2.  Open your browser to `http://localhost:8000`.
3.  Enter the name and details of the person you want to analyze.

### CLI Mode

You can also run the system directly from the command line:

```bash
python -m backend.main
```
Follow the interactive prompts to enter the person's details.

## API Documentation

Once the server is running, full API documentation (Swagger UI) is available at:
`http://localhost:8000/docs`
