# Country Information AI Agent Walkthrough Script
**Target Duration:** 2.5 Minutes

## Intro (0:00 - 0:15)
"Hi, I'm presenting the Country Information AI Agent. This is a production-grade microservice. The goal here is simple but strict: accurately answer natural language questions about countries, like 'What's the capital of Brazil?', using *only* the REST Countries API as the source of truth, completely eliminating LLM hallucination."

## Architecture & Agent Flow (0:15 - 0:45)
"To achieve this without standard RAG or embeddings, I built an Agentic workflow using LangGraph orchestrated within a FastAPI application. 

The flow looks like this:
1. **Intent Detection Node**: The raw question enters this node where an LLM forces a strict JSON output matching a Pydantic schema—specifically extracting the `country` string and targeted `fields`.
2. **Tool Invocation Node**: As a deterministic Python function, this takes that structured intent, pings the REST Countries API directly, and filters the payload.
3. **Answer Synthesis Node**: We drop the raw API response back into the LLM with a strict system prompt telling it to answer *only* based on the provided context."

## Look at the Code (0:45 - 1:15)
*(Show `app/agent/nodes.py` and `app/agent/graph.py`)*
"You can see how clean the graph compiles here. It's fully typed with `AgentState`. 
Instead of trusting the LLM to write a tool call mid-flight, LangGraph provides absolute observability over the transitions."

## Production Resiliency (1:15 - 1:45)
*(Show `app/services/country_service.py` and `app/utils/logger.py`)*
"To make this ready for a real-world edge environment, I didn't just stop at the agent. I built it like a senior engineer would approach a core service. 

First, we implemented structured JSON logging natively. Next, the agent execution happens within a service layer guarded by `Tenacity`—so if the LLM provider hiccups, it executes an exponential backoff retry. Third, I added an in-memory TTL caching mechanism using `cachetools`. If two users ask the same question within ten minutes, it hits cache bypassing the LLM and API completely, saving time and money."

*(Show `app/api/routes.py`)*
"At the boundary layer, the API enforces a strict rate limit of 10 requests per minute per IP using `slowapi`."

## Live Demo & Edge Cases (1:45 - 2:15)
*(Demonstrate Terminal/Postman)*
"Let's see it live."
*Run curl request for 'What is the capital and population of Brazil?'*
"Instantly answers."

*Run curl request with 'How do I bake a cake?'*
"Here is an edge case: the intent node understands this is out of domain, fails to extract a country, and fails gracefully returning a fallback error without executing the API request."

## Deployment & Limitations (2:15 - 2:30)
"This is fully Dockerized and optimized to be continuously deployed to PaaS environments like Railway or Render. 

As a known limitation: right now the tool relies exclusively on exact country name matching `/name/{country}` in the REST API. Since there is no embedding vector-search backup, heavy typos by the user will fail on the REST call. 

Thanks for watching!"
