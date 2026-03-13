# Country Information AI Agent

A production-ready microservice built with FastAPI and LangGraph that uses an LLM-driven agent to answer user questions about countries. It dynamically identifies intents, queries the REST Countries API as its source of truth, and synthesizes accurate natural-language responses.

This service is designed with clean architecture, structured logging, rate limiting, caching, and exponential backoff, mimicking a production-ready environment built by a senior engineer.

## Architecture & System Flow

### System Diagram

```mermaid
flowchart TD
    Client([Client]) -->|POST /ask| FastAPI[FastAPI App]
    FastAPI -->|Rate Limiter Check| Cache{In-Memory Cache}
    Cache -->|Cache Hit| FastAPI
    Cache -->|Cache Miss| Orchestrator[Service Orchestrator]
    
    subgraph Agent Flow
    Orchestrator -->|Question| Graph((LangGraph StateGraph))
    Graph --> DetectIntent[1. Intent Node]
    DetectIntent -->|Extract: country, fields| InvokeTool[2. Tool Node]
    InvokeTool -->|HTTP GET| RESTAPI[(REST Countries API)]
    RESTAPI -.->|JSON Response| InvokeTool
    InvokeTool -->|Extract Requested Fields| Synthesize[3. Synthesis Node]
    Synthesize -->|Natural Language Answer| Graph
    end
    
    Graph -->|Return| Orchestrator
    Orchestrator -->|Update Cache| Cache
    Orchestrator --> FastAPI
    FastAPI -->|JSON Response| Client
```

### How LangGraph Works in the System

LangGraph is used to govern the flow of logic rather than replying purely on an untethered LLM call. The agent state (`AgentState`) is explicitly typed and flows through the following graph nodes:

1. **Intent Detection Node**: Analyzes the raw question and uses Structured Output from the LLM to extract a strict `CountryIntent` (containing `country` as a string, and `fields` as a list among allowed options like 'population', 'capital', 'currency', etc.).
2. **Tool Node**: Receives the output from the intent node and makes a synchronous deterministic HTTP call to the REST Countries API. It handles failures (404s, timeouts).
3. **Answer Synthesis Node**: Feeds the raw json context from the tool node into the LLM system prompt dictating that the answers *must exclusively* be scoped to the data provided, eliminating hallucination.

## Features Built for Production

* **Resiliency**: Integration with `tenacity` provides exponential backoff and retries when the LangGraph or API encounters transient errors.
* **Rate Limiting**: `slowapi` prevents abuse by enforcing a limit of `10 requests/minute/IP`.
* **Caching**: `cachetools` implements a fast, in-memory TTL cache to reduce repetitive API and LLM calls.
* **Observability**: `logging` has been completely overridden to output structured JSON logs, which can be readily ingested by observability tools like Datadog or ELK.
* **Schema Validation**: FastAPI uses standard Pydantic models for absolute strict request/response definition.

---

## Local Development Setup

### 1. Requirements

- Python 3.11+
- An OpenAI API Key

### 2. Installation

Clone down the repository and create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the root directory:

```bash
OPENAI_API_KEY=sk-your-openai-api-key
```

### 4. Running the Server

Run the development server using uvicorn:

```bash
uvicorn app.main:app --reload
```
The server will start at `http://localhost:8000`. Full OpenAPI documentation can be accessed at `/docs`.

---

## Usage Examples

### Standard Request

```bash
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the capital and population of Brazil?"}'
```

**Response:**
```json
{
  "answer": "The capital of Brazil is Brasília and the population is approximately 215,313,498."
}
```

### Invalid / Edge Case Handling (Not a Country Question)

```bash
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "How do I bake a cake?"}'
```

**Response:**
```json
{
  "answer": "I'm sorry, I couldn't answer your question. Could not determine the country from the question."
}
```

### Rate Limiting Example
If you exceed 10 requests within a minute:

**Response (HTTP 429 Too Many Requests):**
```json
{
  "error": "Rate limit exceeded: 10 per 1 minute"
}
```

---

## Deployment

The application container compiles easily for any Platform-as-a-Service (PaaS) like **Render**, **Railway**, or **Fly.io** using the provided `Dockerfile`.

### Example: Running with Docker Locally

```bash
docker build -t country-ai-agent .
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-your-key country-ai-agent
```

### Suggestion: Deploying to Render.com (Free Tier)

Render provides an excellent native Docker deployment interface. Since we already have a `Dockerfile` in the root:

1. Push this codebase to a new GitHub repository.
2. Log into [Render.com](https://render.com/) and click **New +** -> **Web Service**.
3. Connect your GitHub account and select your repository.
4. Render will automatically detect the `Dockerfile`. Select **Docker** as the Runtime if it doesn't.
5. In the **Environment Variables** section, add your secret:
   * Key: `OPENAI_API_KEY`
   * Value: `sk-your-openai-key`
6. Select the **Free** instance type (or a paid type if for production).
7. Click **Create Web Service**.

Render will build the image and assign you a live HTTPS URL (e.g., `https://country-agent.onrender.com`). You can then run your `curl` tests directly against the new endpoint.

---

### Suggestion: Deploying to Railway

1. Install the Railway CLI: `npm i -g @railway/cli`
2. Login to your Railway account: `railway login`
3. Initialize the directory: `railway init`
4. Set the API variable: `railway variables set OPENAI_API_KEY=sk-your-key`
5. Deploy: `railway up`

Railway will automatically detect the `Dockerfile` and spin up the FastAPI service instantly.
